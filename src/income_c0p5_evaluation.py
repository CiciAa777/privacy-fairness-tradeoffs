"""Development audit and additive fixed-test evaluation for missing Income C0.5."""
from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy import sparse
import torch
from opacus.accountants import RDPAccountant
from sklearn.metrics import roc_auc_score

from . import income_clipping_c0p5 as training
from . import census_clipping_test as census
from .census_clipping_analysis import groups,bootstrap,job_seed,CONTRASTS,RATES
from .controlled_analysis import aggregate
from .controlled_data import sha,json_write,digest
from .fairness_interventions import evaluate_expected
from .income_final_evaluation import score_model
from .metrics import binary_metrics

ROOT=training.ROOT
OUT=training.OUT
TEST=OUT/'test'
CODE=['src/income_c0p5_evaluation.py','scripts/evaluate_income_c0p5.py','scripts/verify_income_c0p5_delivery.py',
      'src/census_clipping_test.py','src/census_clipping_analysis.py','src/income_final_evaluation.py',
      'src/fairness_interventions.py','src/controlled_analysis.py','src/metrics.py']

def items():
    for method in training.METHODS:
        for seed in training.SEEDS:yield dict(task='income',method=method,C='0.5',model_seed=seed,
            source_folder=training.folder(method,seed).relative_to(ROOT).as_posix())

def test_folder(item):return TEST/'runs'/item['method']/f'seed_{item["model_seed"]}'

def row_metrics(meta,prediction):
    """Independent integer confusion/rate audit, including empty groups."""
    for attribute,group,mask in groups(meta):
        if attribute=='overall':continue
        yield dict(attribute=attribute,group=group,**binary_metrics(meta.Y.to_numpy()[mask],prediction[mask]))

def verify_development(config):
    p=training.check(config);assert training.read(OUT/'training_completion.json')['completed']
    torch.set_num_threads(p['base_training_config']['cpu_threads'])
    data=ROOT/'data/income/processed'
    x=sparse.load_npz(data/'X_development.npz').toarray().astype(np.float32)
    meta=pd.read_csv(data/'metadata_development.csv');assert x.shape==(19594,771)
    checks=dict(models=0,predictions=0,group_confusions=0,accountants=0)
    metrics=[];group_tables=[]
    for item in items():
        folder=ROOT/item['source_folder'];summary=training.read(folder/'summary.json')
        assert summary['completed'] and summary['epochs']==20 and summary['steps']==3820 and summary['selection']=='fixed final epoch'
        expected={k:p['base_training_config'][k] for k in summary['protocol']};expected['max_grad_norm']=.5
        assert summary['protocol']==expected and summary['n_train']==97789 and summary['n_development']==19594 and summary['input_dimension']==771
        baseline=training.read(training.BASE/'sgd'/f'seed_{item["model_seed"]}'/'summary.json')
        for key in ['initialization_sha256','feature_signature','data_signature']:assert summary[key]==baseline[key]
        scores,logits,_=score_model(dict(folder=item['source_folder'],model_seed=item['model_seed']),x)
        saved=pd.read_csv(folder/'development_predictions.csv',float_precision='round_trip')
        np.testing.assert_array_equal(saved[meta.columns],meta)
        np.testing.assert_array_equal(scores,saved.score.to_numpy(dtype=np.float32))
        pred=(scores>=.5).astype(int);np.testing.assert_array_equal(pred,saved.prediction)
        actual=pd.DataFrame(row_metrics(meta,pred)).set_index(['attribute','group'])
        old=pd.read_csv(folder/'group_metrics.csv',dtype={'group':str}).set_index(['attribute','group'])
        for key in actual.index:
            for field in ['n','tp','tn','fp','fn']+RATES:
                np.testing.assert_allclose(actual.loc[key,field],old.loc[key,field],rtol=0,atol=1e-12,equal_nan=True)
            checks['group_confusions']+=1
        flat,table=evaluate_expected(meta,pred)
        for metric in RATES:np.testing.assert_allclose(flat[metric],summary['overall'][metric],rtol=0,atol=1e-12,equal_nan=True)
        history=pd.read_csv(folder/'history.csv');np.testing.assert_array_equal(history.epoch,np.arange(1,21))
        np.testing.assert_allclose(history.iloc[-1].development_accuracy,flat['accuracy'],rtol=0,atol=1e-12)
        if item['method']=='dp_epsilon_1':
            saved_state=torch.load(folder/'model.pt',weights_only=True,map_location='cpu')
            accountant=RDPAccountant();accountant.load_state_dict(saved_state['accountant_state'])
            np.testing.assert_allclose(accountant.get_epsilon(summary['delta']),summary['epsilon'],rtol=0,atol=1e-12)
            assert sum(h[2] for h in accountant.history)==3820
            journal=training.read(folder/'private_attempt.json');assert journal['status']=='completed' and journal['summary_sha256']==sha(folder/'summary.json')
            for key in ['epsilon','delta','noise_multiplier','sample_rate','steps','expected_batch_normalizer','clipping_norm']:
                np.testing.assert_allclose(summary[key],p['privacy_plan'][key],rtol=0,atol=1e-12)
            checks['accountants']+=1
        else:assert not summary['private_training_mechanism'] and summary['noise_multiplier']==0
        metrics.append(dict(**flat,**item));group_tables.append(table.assign(**item))
        checks['models']+=1;checks['predictions']+=len(meta)
    out=OUT/'development';out.mkdir(exist_ok=True)
    pd.DataFrame(metrics).to_csv(out/'seed_metrics.csv',index=False)
    pd.concat(group_tables,ignore_index=True).to_csv(out/'group_seed_metrics.csv',index=False)
    aggregate(pd.DataFrame(metrics),['task','C','method'],census.employment.RATES+census.employment.GAPS).to_csv(out/'metrics_mean_std.csv',index=False)
    json_write(OUT/'development_validation.json',dict(passed=True,checks=checks,unchanged_training_core=True,
        all_initializations_features_splits_match=True,C_only_changed_hyperparameter=True,
        original_target_and_threshold_preserved=True,final_epoch_selection=True,
        test_not_evaluated_in_this_stage=True,source_sha256=sha(Path(__file__))))
    print('DEVELOPMENT VERIFIED',checks,flush=True)

def freeze_test(config):
    training.check(config);assert training.read(OUT/'development_validation.json')['passed']
    if (TEST/'protocol.json').exists():check_test(config);return
    census.check_protocol(census.read(census.CONFIG))
    paths={training.CONFIG,OUT/'protocol.json',OUT/'training_completion.json',OUT/'development_validation.json',
           OUT/'aggregate/privacy_composition.json'}|{ROOT/name for name in CODE}
    for item in items():paths.update(ROOT/item['source_folder']/n for n in ['model.pt','summary.json','private_attempt.json'] if (ROOT/item['source_folder']/n).exists())
    old=census.OUT
    paths.update(old/'aggregate'/name for name in ['seed_metrics.csv','group_seed_metrics.csv','paired_group_losses_mean_CI.csv','paired_group_losses_seed_CI.csv'])
    paths.add(old/'report_assets/complete_group_rates.csv')
    paths.add(ROOT/'results/reference_gradient_groups/aggregate/group_summary_CI.csv')
    for seed in training.SEEDS:
        for method in ['sgd','poisson_clipped','dp_epsilon_1']:
            old_item=dict(task='income',C='none' if method=='sgd' else '1',method=method,model_seed=seed)
            paths.update(census.folder_for(old_item)/name for name in ['summary.json','metrics.csv','group_metrics.csv','test_predictions.csv'])
    for name in ['cohort.csv','metadata_test.csv','preprocessor.joblib','manifest.json']:
        paths.add(ROOT/'data/income/processed'/name)
    json_write(TEST/'protocol.json',dict(config=config,inventory=list(items()),training_protocol_sha256=sha(OUT/'protocol.json'),
        source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths)},
        fixed_test_people=39144,threshold=.5,fixed_final_epoch=20,training_completed_before_test=True,
        evaluation='new_C0.5_only_after_exact_C1_parity;old_C1_2_5_outputs_reused',
        no_test_selection_or_tuning=True,test_history='later_extension_after_test_seen',new_private_training_releases_at_inference=0))
    print('TEST FROZEN: all 10 final checkpoints and fixed rules; no new test scoring.',flush=True)

def check_test(config):
    training.check(config);p=training.read(TEST/'protocol.json');assert p['config']==config and p['inventory']==list(items())
    for name,expected in p['source_sha256'].items():assert sha(ROOT/name)==expected,name
    return p

def parity(config):
    check_test(config);torch.set_num_threads(4)
    if (TEST/'C1_parity.json').exists():assert training.read(TEST/'C1_parity.json')['passed'];return
    meta,x=census.load_test('income',census.read(census.CONFIG));fields=0
    for method in training.METHODS:
        for seed in training.SEEDS:
            item=dict(task='income',C='1',method=method,model_seed=seed)
            old=census.folder_for(item)
            source=training.BASE/method/f'seed_{seed}'
            scores,_,_=score_model(dict(folder=source.relative_to(ROOT).as_posix(),model_seed=seed),x)
            before=pd.read_csv(old/'test_predictions.csv',float_precision='round_trip')
            np.testing.assert_array_equal(before[meta.columns],meta)
            census.exact(scores,before.base_score.to_numpy(dtype=np.float32),'Income C1 scores')
            census.exact(scores>=.5,before.original,'Income C1 decisions')
            flat,g=evaluate_expected(meta,(scores>=.5).astype(float))
            old_flat=census.raw_csv(old/'metrics.csv')[0]
            columns=[k for k,v in flat.items() if k!='low_denominator']
            census.exact([flat[k] for k in columns],census.numeric(old_flat,columns),'Income C1 overall/gaps')
            for row in g.to_dict('records'):
                target=next(r for r in census.raw_csv(old/'group_metrics.csv') if r['attribute']==row['attribute'] and r['group']==row['group'])
                columns=[k for k in row if k not in ['attribute','group','low_denominator']]
                census.exact([row[k] for k in columns],census.numeric(target,columns),'Income C1 group rates/counts');fields+=len(columns)
    json_write(TEST/'C1_parity.json',dict(passed=True,models=10,scores_exact=391440,decisions_exact=391440,
        group_fields_exact=fields,no_tolerance_used=True,source_sha256=sha(Path(__file__))))
    print('EXACT Income C1 parity: 10 checkpoints / 391,440 scores and decisions.',flush=True)

def evaluate(config):
    check_test(config)
    if not (TEST/'C1_parity.json').exists() or not training.read(TEST/'C1_parity.json')['passed']:
        raise RuntimeError('C1 parity must pass before missing-C scoring')
    pending=[]
    for item in items():
        dest=test_folder(item)
        if (dest/'summary.json').exists():
            s=training.read(dest/'summary.json');assert s['completed'] and s['protocol_sha256']==sha(TEST/'protocol.json')
            for name,expected in s['outputs'].items():assert sha(dest/name)==expected
        else:pending.append(item)
    if not pending:
        json_write(TEST/'completion.json',dict(completed=True,models=10,people_per_model=39144,threshold=.5,no_C_selection=True,
            new_training_runs=0,new_private_training_releases=0,protocol_sha256=sha(TEST/'protocol.json')))
        print('SKIP all 10 completed test outcomes; no feature loading or inference.',flush=True);return
    torch.set_num_threads(4);meta,x=census.load_test('income',census.read(census.CONFIG))
    for item in pending:
        folder=test_folder(item);folder.mkdir(parents=True,exist_ok=True)
        scores,logits,state=score_model(dict(folder=item['source_folder'],model_seed=item['model_seed']),x)
        pred=(scores>=.5).astype(float);flat,g=evaluate_expected(meta,pred)
        flat.update(**{k:item[k] for k in ['task','C','method','model_seed']},epsilon=state['epsilon'],delta=state['delta'],
            base_score_roc_auc=float(roc_auc_score(meta.Y,scores)),
            base_score_bce=float(torch.nn.functional.binary_cross_entropy_with_logits(logits,torch.tensor(meta.Y.to_numpy(),dtype=torch.float32))))
        pd.DataFrame([flat]).to_csv(folder/'metrics.csv',index=False)
        g.assign(**{k:item[k] for k in ['task','C','method','model_seed']}).to_csv(folder/'group_metrics.csv',index=False)
        meta.assign(base_score=scores,original=pred).to_csv(folder/'test_predictions.csv',index=False)
        json_write(folder/'summary.json',dict(completed=True,identity=item,protocol_sha256=sha(TEST/'protocol.json'),
            source_checkpoint_sha256=sha(ROOT/item['source_folder']/'model.pt'),
            outputs={name:sha(folder/name) for name in ['metrics.csv','group_metrics.csv','test_predictions.csv']},
            no_fitting_or_tuning=True,new_private_training_releases=0))
        print(f'SCORED Income C0.5/{item["method"]}/seed{item["model_seed"]}',flush=True)
    json_write(TEST/'completion.json',dict(completed=True,models=10,people_per_model=39144,threshold=.5,no_C_selection=True,
        new_training_runs=0,new_private_training_releases=0,protocol_sha256=sha(TEST/'protocol.json')))

def rate_table(frame):
    rows=[]
    for key,b in frame.groupby(['task','C','method','attribute','group']):
        assert len(b)==5 and b.model_seed.nunique()==5
        row=dict(zip(['task','C','method','attribute','group'],key))
        for name,v in [('n',b.n),('actual_positives',b.tp+b.fn),('actual_negatives',b.tn+b.fp)]:
            assert v.nunique()==1;row[name]=int(v.iloc[0])
        row.update(min_predicted_positives=float((b.tp+b.fp).min()),min_predicted_negatives=float((b.tn+b.fn).min()))
        row['low_denominator']=min(row[k] for k in ['actual_positives','actual_negatives','min_predicted_positives','min_predicted_negatives'])<30
        for metric in RATES:
            v=b[metric].dropna().to_numpy(float)*100
            row.update({metric+'_mean_pct':v.mean() if len(v) else np.nan,metric+'_sd_pp':v.std(ddof=1) if len(v)>1 else np.nan,metric+'_valid_seeds':len(v)})
        rows.append(row)
    return pd.DataFrame(rows)

def summarize(config):
    check_test(config);assert training.read(TEST/'completion.json')['completed']
    out=OUT/'aggregate';assets=OUT/'report_assets';assets.mkdir(exist_ok=True)
    old=census.OUT;newflat=[];newgroups=[]
    for item in items():
        folder=test_folder(item);newflat.append(pd.read_csv(folder/'metrics.csv',dtype={'C':str}))
        newgroups.append(pd.read_csv(folder/'group_metrics.csv',dtype={'group':str,'C':str}))
    newflat=pd.concat(newflat,ignore_index=True);newgroups=pd.concat(newgroups,ignore_index=True)
    old_flat=pd.read_csv(old/'aggregate/seed_metrics.csv',dtype={'C':str});old_group=pd.read_csv(old/'aggregate/group_seed_metrics.csv',dtype={'C':str,'group':str})
    combined=pd.concat([old_flat.loc[old_flat.task.eq('income')],newflat],ignore_index=True)
    combined_group=pd.concat([old_group.loc[old_group.task.eq('income')],newgroups],ignore_index=True)
    assert len(combined)==50 and len(combined_group)==1450
    combined.to_csv(out/'test_seed_metrics.csv',index=False);combined_group.to_csv(out/'test_group_seed_metrics.csv',index=False)
    aggregate(combined,['task','C','method'],census.employment.RATES+census.employment.GAPS).to_csv(out/'test_metrics_mean_std.csv',index=False)
    aggregate(combined_group,['task','C','method','attribute','group'],RATES+['n','tp','tn','fp','fn']).to_csv(out/'test_group_metrics_mean_std.csv',index=False)
    old_rates=pd.read_csv(old/'report_assets/complete_group_rates.csv',dtype={'C':str,'group':str},float_precision='round_trip')
    combined_rates=pd.concat([old_rates.loc[old_rates.task.eq('income')],rate_table(newgroups)],ignore_index=True)
    assert len(combined_rates)==290
    combined_rates.to_csv(assets/'complete_group_rates.csv',index=False)
    combined_rates[['task','C','method','attribute','group','n','actual_positives','actual_negatives','accuracy_mean_pct','accuracy_sd_pp','accuracy_valid_seeds']].to_csv(assets/'group_accuracy_by_C.csv',index=False)
    dev=pd.read_csv(OUT/'development/group_seed_metrics.csv',dtype={'C':str,'group':str})
    rate_table(dev).to_csv(assets/'development_C0p5_group_rates.csv',index=False)
    # Matched development context for every old and new setting; no model fitting.
    dev_meta=pd.read_csv(ROOT/'data/income/processed/metadata_development.csv')
    dev_rows=[];dev_groups=[]
    sources=training.check(config)['reused_references']+list(items())
    for item in sources:
        source=ROOT/item['source_folder'];saved=pd.read_csv(source/'development_predictions.csv')
        np.testing.assert_array_equal(saved.row_id,dev_meta.row_id);np.testing.assert_array_equal(saved.Y,dev_meta.Y)
        flat,g=evaluate_expected(dev_meta,saved.prediction.to_numpy())
        identity=dict(task='income',C='none' if item['method'] in ['sgd','poisson_unclipped'] else f'{float(item["C"]):g}',method=item['method'],model_seed=item['model_seed'])
        dev_rows.append(dict(**flat,**identity));dev_groups.append(g.assign(**identity))
    dev_rows=pd.DataFrame(dev_rows);dev_groups=pd.concat(dev_groups,ignore_index=True)
    assert len(dev_rows)==50 and len(dev_groups)==1450
    dev_rows.to_csv(OUT/'development/all_C_seed_metrics.csv',index=False)
    dev_groups.to_csv(OUT/'development/all_C_group_seed_metrics.csv',index=False)
    aggregate(dev_rows,['task','C','method'],census.employment.RATES+census.employment.GAPS).to_csv(OUT/'development/all_C_metrics_mean_std.csv',index=False)
    rate_table(dev_groups).to_csv(assets/'development_all_C_group_rates.csv',index=False)
    meta=pd.read_csv(ROOT/'data/income/processed/metadata_test.csv');correct={}
    for method in ['sgd']+training.METHODS:
        for seed in training.SEEDS:
            if method=='sgd':source=census.folder_for(dict(task='income',C='none',method=method,model_seed=seed))
            else:source=test_folder(dict(method=method,model_seed=seed))
            saved=pd.read_csv(source/'test_predictions.csv',usecols=['row_id','Y','original'])
            np.testing.assert_array_equal(saved.row_id,meta.row_id);np.testing.assert_array_equal(saved.Y,meta.Y)
            correct[method,seed]=(saved.original.to_numpy()==meta.Y.to_numpy()).astype(np.int8)
    a=np.stack([correct['sgd',s] for s in training.SEEDS]);b=np.stack([correct['poisson_clipped',s] for s in training.SEEDS]);d=np.stack([correct['dp_epsilon_1',s] for s in training.SEEDS])
    points=[];perseed=[];jobs=[]
    for contrast,difference in zip(CONTRASTS,[a-d,a-b,d-b]):
        for attribute,group_name,mask in groups(meta):
            values=difference[:,mask].T;identity=dict(task='income',C='0.5',contrast=contrast,attribute=attribute,group=group_name)
            seed=job_seed(config,identity);signature=digest(dict(identity=identity,protocol=sha(TEST/'protocol.json'),values=__import__('hashlib').sha256(values.tobytes()).hexdigest()))
            cache=OUT/'cache/bootstrap'/str(CONTRASTS.index(contrast))/attribute/(group_name+'.npz');cache.parent.mkdir(parents=True,exist_ok=True)
            if cache.exists():
                with np.load(cache,allow_pickle=False) as saved:
                    assert str(saved['signature'])==signature
                    result={k:saved[k] for k in ['point','draws','seed_ci','mean_ci','patterns','counts']}
            else:
                result=bootstrap(values,10000,seed);np.savez_compressed(cache,signature=signature,**result)
            n=int(mask.sum());positive=int(meta.loc[mask,'Y'].sum());valid=result['point'][np.isfinite(result['point'])]
            base=dict(**identity,n=n,actual_positives=positive,actual_negatives=n-positive,small_n=n<30,
                small_class_support=min(positive,n-positive)<30,bootstrap_seed=seed,bootstrap_replicates=10000,
                bootstrap_unit='test_person',fixed_checkpoints=True,seed_resampling=False)
            points.append(dict(**base,mean_pp=valid.mean() if len(valid) else np.nan,seed_sd_pp=valid.std(ddof=1) if len(valid)>1 else np.nan,
                valid_seeds=len(valid),ci95_low_pp=result['mean_ci'][0],ci95_high_pp=result['mean_ci'][1]))
            for j,s in enumerate(training.SEEDS):perseed.append(dict(**base,model_seed=s,paired_difference_pp=result['point'][j],ci95_low_pp=result['seed_ci'][0,j],ci95_high_pp=result['seed_ci'][1,j]))
            jobs.append(dict(**identity,seed=seed,cache=cache.relative_to(ROOT).as_posix(),cache_sha256=sha(cache),person_count=n,signature=signature))
        print('BOOTSTRAP Income C0.5: '+contrast,flush=True)
    pd.DataFrame(points).to_csv(out/'new_paired_group_losses_mean_CI.csv',index=False)
    pd.DataFrame(perseed).to_csv(out/'new_paired_group_losses_seed_CI.csv',index=False)
    for name,new in [('paired_group_losses_mean_CI.csv',points),('paired_group_losses_seed_CI.csv',perseed)]:
        prior=pd.read_csv(old/'aggregate'/name,dtype={'C':str,'group':str})
        pd.concat([prior.loc[prior.task.eq('income')],pd.DataFrame(new)],ignore_index=True).to_csv(out/name,index=False)
    json_write(out/'bootstrap_jobs.json',dict(jobs=jobs,replicates=10000,unit=config['bootstrap_unit'],method='paired_person_percentile95;fixed_five_models;not_seed_or_household_resampling'))
    assert len(points)==90 and len(perseed)==450
    json_write(OUT/'analysis_completion.json',dict(completed=True,new_test_models=10,reused_test_models=40,
        combined_test_models=50,group_rows=1450,new_bootstrap_jobs=90,paired_bootstrap_replicates=10000,
        source_test_protocol_sha256=sha(TEST/'protocol.json'),output_sha256={p.relative_to(OUT).as_posix():sha(p) for p in list(out.glob('*.csv'))+list(assets.glob('*.csv'))}))
    print('COMPLETED Income C0.5: combined all-C tables, 90 new paired mean-CIs and 450 per-seed CIs.',flush=True)
