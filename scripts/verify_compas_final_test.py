"""Independent frozen test maps/NN/rules/counts, paired statistics and audit."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import torch
from torch.nn import functional as F
from opacus.accountants import RDPAccountant
from sklearn.metrics import roc_auc_score,average_precision_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.controlled_data import json_write,sha,digest
from src.compas_baselines import read
from src.compas_final_test import CONFIG,OUT,SEEDS,RATES,METRICS,check_protocol
from src.compas_final_analysis import collect,pipeline_id
from src.compas_lfr_mlp import POLICIES,policy_settings
from src.compas_lfr_reference import folder as public_folder
from verify_compas_lfr_pilot import map_independently
from verify_compas_baselines import close,gap
from verify_compas_eo import decode,expected,check_statistics


def audit(prior_snapshot=None,reports=False):
    frozen = check_protocol(read(CONFIG))
    assert read(OUT/'evaluation.json')['completed'],'Evaluate the frozen study before auditing test records'
    source = ROOT/'data/compas/processed'
    raw_x = np.load(source/'X_test.npy',allow_pickle=False)
    meta = pd.read_csv(source/'metadata_test.csv')
    assert raw_x.shape==(1235,15) and len(meta)==1235 and meta.row_id.is_unique
    features = {'original_features':raw_x}
    for policy in POLICIES:
        target,weight,k = policy_settings(policy)
        with np.load(public_folder(target,weight)/'parameters.npz',allow_pickle=False) as saved:
            packed = np.r_[saved['weights'],saved['prototypes'].ravel()]
        transformed = map_independently(packed,raw_x.astype(float),k)[1].astype(np.float32)
        actual = np.load(OUT/'cache'/f'X_test_{policy}.npy',allow_pickle=False)
        np.testing.assert_allclose(actual,transformed,atol=2e-7,rtol=2e-6)
        features[policy] = actual
    counters = dict(checkpoints=0,raw_scores=0,decision_probabilities=0,test_group_confusions=0,
        RDP_accountants=0,unsupported_race_decisions=0,paired_values=0,DP_interaction_values=0,
        statistics_checks=0,report_values=0)
    test_rows,group_rows,score_rows = [],[],[]
    for item in frozen['inventory']:
        path = OUT/'runs'/item['model_condition']/f'seed_{item["model_seed"]}'
        summary = read(path/'summary.json')
        assert summary['completed'] and not summary['models_or_rules_refitted'] and summary['new_private_training_releases']==0
        assert summary['frozen_model']==item and summary['test_row_ids_sha256']==digest(meta.row_id.tolist())
        assert summary['run_signature']==digest(dict(protocol_sha256=sha(OUT/'protocol.json'),frozen_model=item))
        for name,checksum in summary['output_sha256'].items(): assert sha(path/name)==checksum
        checkpoint = torch.load(ROOT/item['source_dir']/'model.pt',map_location='cpu',weights_only=True)
        state = checkpoint['state_dict']
        with torch.no_grad():
            logits = torch.from_numpy(features[item['policy']])
            for layer in [0,2,4]:
                logits = F.linear(logits,state[f'{layer}.weight'],state[f'{layer}.bias'])
                if layer!=4: logits=F.relu(logits)
            score = logits.sigmoid().squeeze(1).numpy()
            bce = F.binary_cross_entropy_with_logits(logits.squeeze(1),torch.tensor(meta.Y.to_numpy(),dtype=torch.float32)).item()
        predictions = pd.read_csv(path/'test_predictions.csv')
        pd.testing.assert_frame_equal(predictions[meta.columns],meta,check_dtype=False)
        close(predictions.score,score)
        base = dict(roc_auc=roc_auc_score(meta.Y,score),average_precision=average_precision_score(meta.Y,score),bce=bce)
        for name,value in base.items(): close(summary['base_score_metrics'][name],value)
        score_rows.append(dict(split='test',model_condition=item['model_condition'],model_seed=item['model_seed'],**base))
        decisions = dict(original=(score>=.5).astype(float))
        if item['eo_source_dir']:
            rules = read(ROOT/item['eo_source_dir']/'rules.json')
            decisions['global_threshold'] = (score.astype(np.float64)>=float(rules['global_threshold'])).astype(float)
            for target in ['sex','race']:
                decisions['eo_'+target] = decode(score.astype(float),meta[target].to_numpy(),rules['targets'][target]['rules'])
            unsupported = ~meta.race.isin(['African-American','Caucasian']).to_numpy()
            np.testing.assert_array_equal(decisions['eo_race'][unsupported],decisions['original'][unsupported])
            counters['unsupported_race_decisions'] += int(unsupported.sum())
        assert set(decisions)==set(item['variants'])
        metrics = pd.read_csv(path/'pipeline_metrics.csv',dtype={'norm':str}).set_index('variant')
        groups = pd.read_csv(path/'group_metrics.csv',dtype={'norm':str})
        for variant,p in decisions.items():
            close(predictions[variant+'_probability'],p)
            row = expected(meta.Y.to_numpy(),p)
            block = groups.loc[groups.variant.eq(variant)]
            assert len(block)==20
            expected_groups={('sex',g) for g in ['Female','Male']}
            races=['African-American','Asian','Caucasian','Hispanic','Native American','Other']
            expected_groups|={('race',g) for g in races}
            expected_groups|={('race_sex',r+' | '+s) for r in races for s in ['Female','Male']}
            assert set(zip(block.attribute,block.group))==expected_groups
            for _,group in block.iterrows():
                if group.attribute=='race_sex':
                    race,sex = group.group.split(' | ')
                    mask = meta.race.eq(race)&meta.sex.eq(sex)
                else: mask=meta[group.attribute].eq(group.group)
                actual = expected(meta.loc[mask,'Y'].to_numpy(),p[mask])
                for field,value in actual.items():
                    if field=='low_denominator': assert bool(group[field])==bool(value)
                    else: close(group[field],value)
                counters['test_group_confusions'] += 1
            for scope in ['sex','race','race_sex','race_headline']:
                selected = block.loc[block.attribute.eq('race' if scope=='race_headline' else scope)]
                if scope=='race_headline': selected=selected.loc[selected.group.isin(['African-American','Caucasian'])]
                for field,value in gap(selected).items(): row[scope+'_'+field]=value
            for field,value in row.items():
                if field=='low_denominator': assert metrics.loc[variant,field]==value
                else: close(metrics.loc[variant,field],value)
            actual = metrics.loc[variant].to_dict()
            actual['variant']=variant
            test_rows.append(actual)
            counters['decision_probabilities'] += len(p)
        group_rows.append(groups)
        if item['method']=='dp_epsilon_1':
            accountant=RDPAccountant()
            accountant.load_state_dict(checkpoint['accountant_state'])
            assert accountant.history==[(3.5302734375,.04,500)]
            trained=read(ROOT/item['source_dir']/'summary.json')
            close(trained['epsilon'],accountant.get_epsilon(1/30860))
            assert trained['delta']==1/30860 and trained['clipping_norm']==float(item['norm'])
            counters['RDP_accountants'] += 1
        counters['checkpoints'] += 1
        counters['raw_scores'] += len(score)
    assert counters['checkpoints']==130 and counters['decision_probabilities']==271700 and counters['test_group_confusions']==4400
    assert counters['RDP_accountants']==40
    flat,groups,scores = collect(read(CONFIG))
    saved_scores=pd.read_csv(OUT/'aggregate/base_score_metrics.csv',dtype={'norm':str})
    score_keys=['split','model_condition','model_seed']
    left=scores.set_index(score_keys).sort_index()
    right=saved_scores.set_index(score_keys).sort_index()
    pd.testing.assert_index_equal(left.index,right.index)
    close(left[['roc_auc','average_precision','bce']],right[['roc_auc','average_precision','bce']])
    counters['statistics_checks']+=check_statistics(scores,pd.read_csv(OUT/'aggregate/base_score_mean_std.csv'),
        ['split','model_condition'],['roc_auc','average_precision','bce'])
    actual_test=pd.DataFrame(test_rows).set_index(['pipeline_id','model_seed']).sort_index()
    saved_test=flat.loc[flat.split.eq('test')].set_index(['pipeline_id','model_seed']).sort_index()
    pd.testing.assert_index_equal(actual_test.index,saved_test.index)
    close(actual_test[METRICS],saved_test[METRICS])
    for name,source_frame,keys in [('seed_metrics.csv',flat,['split','pipeline_id','model_seed']),
            ('group_seed_metrics.csv',groups,['split','pipeline_id','model_seed','attribute','group'])]:
        saved=pd.read_csv(OUT/'aggregate'/name,dtype={'norm':str})
        left,right=source_frame.set_index(keys).sort_index(),saved.set_index(keys).sort_index()
        pd.testing.assert_index_equal(left.index,right.index)
        close(left[METRICS if name=='seed_metrics.csv' else RATES],right[METRICS if name=='seed_metrics.csv' else RATES])
    for frame,fields,stem,extra in [(flat,METRICS,'overall',[]),(groups,RATES,'group',['attribute','group'])]:
        main='metrics_mean_std.csv' if stem=='overall' else 'group_mean_std.csv'
        counters['statistics_checks'] += check_statistics(frame,pd.read_csv(OUT/'aggregate'/main),['split','pipeline_id']+extra,fields)
        index=['split','pipeline_id','model_seed']+extra
        canonical=frame.set_index(index).sort_index()
        assert canonical.index.is_unique
        for suffix,expected_rows,keys in [('_paired',1090 if stem=='overall' else 21800,['split','pipeline_id','reference_pipeline','family','comparison']+extra),
                ('_test_development',220 if stem=='overall' else 4400,['pipeline_id']+extra)]:
            pairs=pd.read_csv(OUT/'aggregate'/(stem+suffix+'_seed.csv'))
            assert len(pairs)==expected_rows
            lk=[tuple(row) for row in pairs[index].itertuples(index=False,name=None)]
            right_keys=pairs[['reference_split','reference_pipeline','model_seed']+extra]
            rk=[tuple(row) for row in right_keys.itertuples(index=False,name=None)]
            left=canonical.loc[lk].reset_index(drop=True)
            right=canonical.loc[rk].reset_index(drop=True)
            close(pairs['n'],left['n'])
            close(pairs.reference_n,right['n'])
            for field in fields:
                close(pairs[field+'_change_pp'],100*(left[field]-right[field]))
                counters['paired_values'] += len(pairs)
            close(pairs.accuracy_loss_pp,-pairs.accuracy_change_pp)
            changes=[field for field in pairs if field.endswith('_change_pp') or field=='accuracy_loss_pp']
            counters['statistics_checks'] += check_statistics(pairs,pd.read_csv(OUT/'aggregate'/(stem+suffix+'_mean_std.csv')),keys,changes)
        effects=pd.read_csv(OUT/'aggregate'/(stem+'_dp_interactions_seed.csv'))
        assert len(effects)==(60 if stem=='overall' else 1200)
        for _,row in effects.iterrows():
            def cell(policy,method,c):
                key=(row['split'],pipeline_id(policy,method,c),row.model_seed)+tuple(row[name] for name in extra)
                return canonical.loc[key]
            a,b,c,d=[cell(policy,method,norm) for policy,method,norm in [(row.policy,'sgd',None),(row.policy,'dp_epsilon_1',2.),
                (row.reference_policy,'sgd',None),(row.reference_policy,'dp_epsilon_1',2.)]]
            for field in fields:
                close(row[field+'_dp_penalty_change_pp'],100*((b[field]-a[field])-(d[field]-c[field])))
                counters['DP_interaction_values'] += 1
            close(row.accuracy_loss_change_pp,-row.accuracy_dp_penalty_change_pp)
        changes=[field for field in effects if field.endswith('_dp_penalty_change_pp') or field=='accuracy_loss_change_pp']
        counters['statistics_checks'] += check_statistics(effects,pd.read_csv(OUT/'aggregate'/(stem+'_dp_interactions_mean_std.csv')),
            ['split','policy','reference_policy','comparison']+extra,changes)
    privacy=read(OUT/'aggregate/privacy_accounting.json')
    assert privacy['new_private_training_releases']==0 and privacy['unchanged_composition']==frozen['prior_composition']
    if reports:
        compact=pd.read_csv(OUT/'report_assets/test_development_summary.csv',dtype={'norm':str})
        assert len(compact)==88
        for _,row in compact.iterrows():
            block=flat.loc[flat.split.eq(row['split'])&flat.pipeline_id.eq(row.pipeline_id)]
            assert len(block)==5 and set(block.model_seed)==set(SEEDS)
            for field in METRICS:
                close(row[field+'_mean'],100*block[field].mean())
                close(row[field+'_sd'],100*block[field].std(ddof=1))
                assert row[field+'_valid']==block[field].notna().sum()
                counters['report_values'] += 3
        absolute=pd.read_csv(OUT/'report_assets/absolute_group_rates.csv')
        assert len(absolute)==1760
        for _,row in absolute.iterrows():
            block=groups.loc[groups.split.eq(row['split'])&groups.pipeline_id.eq(row.pipeline_id)&groups.attribute.eq(row.attribute)&groups.group.eq(row.group)]
            assert len(block)==5 and set(block['n'])=={row.n}
            assert set(block.actual_positives)=={row.actual_positives} and set(block.actual_negatives)=={row.actual_negatives}
            assert row.any_low_denominator==block.low_denominator.any()
            for field in RATES:
                close(row[field+'_mean'],100*block[field].mean())
                close(row[field+'_sd'],100*block[field].std(ddof=1))
                assert row[field+'_valid']==block[field].notna().sum()
                counters['report_values'] += 3
        for name,checksum in read(OUT/'report_assets/provenance.json')['output_sha256'].items(): assert sha(OUT/'report_assets'/name)==checksum
    old=read(ROOT/prior_snapshot) if prior_snapshot else {}
    for name,checksum in old.items(): assert sha(ROOT/name)==checksum,f'Preceding artifact changed: {name}'
    result=dict(passed=True,**counters,transformed_test_values=74100,frozen_test_people=1235,test_outcomes=220,
        development_counterparts=220,prior_artifacts_unchanged=len(old),models_rules_or_maps_refitted=0,
        new_private_training_releases=0,privacy_ledger_unchanged=True,reports_checked=reports)
    json_write(OUT/('delivery_validation.json' if reports else 'validation.json'),result)
    print(json.dumps(result,indent=2),flush=True)


if __name__=='__main__':
    from restore_compas_protocol_config import main as restore_config
    restore_config()
    torch.set_num_threads(4)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prior-snapshot')
    parser.add_argument('--reports',action='store_true')
    args=parser.parse_args()
    audit(args.prior_snapshot,args.reports)
