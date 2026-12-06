"""Frozen inference-only Census clipping extension with an exact C1 gate."""
import csv
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score

from .baseline import ROOT
from .controlled_data import sha, digest, json_write, feature_frame
from .controlled_analysis import aggregate
from .fairness_interventions import evaluate_expected
from . import final_evaluation as employment
from . import income_final_evaluation as income

CONFIG=ROOT/'configs/census_clipping_test.json'
OUT=ROOT/'results/census_clipping_test'
SEEDS=[42,123,285,2026,2027]
NORMS={'employment':[.5,1,2,5],'income':[1,2,5]}
OLD={'employment':'results/final_test','income':'results/income_final_test'}
BASE={'employment':'results/controlled_v2','income':'results/income_baselines'}
SWEEP={'employment':'results/clipping_sensitivity','income':'results/income_clipping'}
DATA={'employment':'data/processed','income':'data/income/processed'}
METHODS=['sgd','poisson_unclipped','poisson_clipped','dp_epsilon_1']
CODE=['src/census_clipping_test.py','src/census_clipping_analysis.py','scripts/run_census_clipping_test.py',
      'scripts/verify_census_clipping_test.py','src/final_evaluation.py','src/income_final_evaluation.py',
      'src/controlled_analysis.py','src/controlled_data.py','src/controlled_training.py','src/baseline.py',
      'src/fairness_interventions.py','src/metrics.py','src/income_data.py']

def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def validate(config):
    required=dict(status='approved_inference_only_Census_clipping_test_extension',output_dir='results/census_clipping_test',
        norms=NORMS,seeds=SEEDS,methods=['poisson_clipped','dp_epsilon_1'],threshold=.5,original_features_only=True,
        expected_extension_models=50,expected_C1_reference_models=40,training_authorized=False,
        refitting_or_tuning_authorized=False,test_people={'employment':60528,'income':39144},
        input_dimension={'employment':87,'income':771},bootstrap_replicates=10000,bootstrap_seed=285,
        contrasts=['SGD - DP','SGD - clipped-only','DP - clipped-only'],new_private_training_releases=0,
        privacy_ledger='results/compas_lfr_mlp/aggregate/privacy_composition.json',test_selection_of_C_authorized=False,CPU_threads=4)
    for key,value in required.items():
        if config.get(key)!=value:raise ValueError(f'Outside authorized inference/bootstrap scope: {key}')

def specifications():
    for task in NORMS:
        for method in METHODS:
            for c in ([None] if method in METHODS[:2] else NORMS[task]):
                for seed in SEEDS:
                    folder=ROOT/BASE[task] if c in [None,1] else ROOT/SWEEP[task]/('c_'+f'{c:g}'.replace('.','p'))
                    folder=folder/'runs/include_sensitive'/method/f'seed_{seed}'
                    yield dict(task=task,method=method,C='none' if c is None else f'{c:g}',model_seed=seed,
                        source_folder=folder.relative_to(ROOT).as_posix(),stage='gate' if c in [None,1] else 'extension')

def missing_files(items):
    return [dict(item,missing_file=name) for item in items for name in ['model.pt','summary.json']
            if not (ROOT/item['source_folder']/name).exists()]

def exact(actual,expected,context):
    a,b=np.asarray(actual,dtype=float),np.asarray(expected,dtype=float)
    if a.shape!=b.shape or not np.array_equal(a,b,equal_nan=True):
        raise AssertionError(f'C1 exact parity failed: {context}; no extension scoring allowed')

def freeze(config):
    validate(config)
    if (OUT/'protocol.json').exists():check_protocol(config);return
    items=list(specifications());missing=missing_files(items)
    json_write(OUT/'inventory.json',dict(checkpoints=len(items),C1_references=40,new_evaluations=50,missing=missing))
    if missing:raise FileNotFoundError(f'Missing saved checkpoints; never retrain: {missing}')
    paths={ROOT/p for p in CODE}|{CONFIG,ROOT/config['privacy_ledger']}
    for task,module in [('employment',employment),('income',income)]:
        old_config=read(ROOT/('configs/final_test.json' if task=='employment' else 'configs/income_final_test.json'))
        module.check_frozen(old_config)
        old=ROOT/OLD[task];data=ROOT/DATA[task]
        paths.update(old/p for p in ['frozen_protocol.json','validation.json','completion.json'])
        paths.update(old/'aggregate'/p for p in ['seed_metrics.csv','group_seed_metrics.csv','metrics_mean_std.csv','group_metrics_mean_std.csv'])
        paths.update(old/'cache'/p for p in ['X_raw.npy','metadata_test.csv','local_validation.json'])
        paths.update(data/p for p in ['cohort.csv','metadata_test.csv','manifest.json'])
        encoder=ROOT/'results/controlled_v2/cache/include_sensitive' if task=='employment' else data
        paths.update(encoder/p for p in ['preprocessor.joblib','manifest.json'])
        for role in ['reference','train','development','calibration']:paths.add(data/f'metadata_{role}.csv')
    for item in items:
        folder=ROOT/item['source_folder'];s=read(folder/'summary.json')
        assert s['completed'] and not s['is_smoke'] and s['selection']=='fixed final epoch'
        assert s['model_seed']==item['model_seed'] and s['method']==item['method']
        assert s['input_dimension']==config['input_dimension'][item['task']]
        assert s['protocol']['threshold']==.5
        if item['C']!='none':assert s['protocol']['max_grad_norm']==float(item['C'])
        paths.update(folder/p for p in ['model.pt','summary.json'])
        if item['stage']=='gate':
            paths.add(ROOT/OLD[item['task']]/'runs/raw'/item['method']/f'seed_{item["model_seed"]}'/'test_predictions.csv')
        if item['method']=='dp_epsilon_1':
            journal=folder/'private_attempt.json'
            if journal.exists():assert read(journal)['status']=='completed';paths.add(journal)
    prior={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'results').rglob('*')
           if p.is_file() and not p.is_relative_to(OUT) and '__pycache__' not in p.parts}
    json_write(ROOT/'tmp/census_clipping_test_prior_artifacts.json',prior)
    json_write(OUT/'protocol.json',dict(config=config,inventory=items,config_sha256=sha(CONFIG),
        source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths)},
        prior_artifacts=len(prior),privacy_ledger=read(ROOT/config['privacy_ledger']),
        test_history='later_extension_on_existing_frozen_test_roles;no_test_selection_of_C',new_private_training_releases=0))
    print(f'FROZEN 40 C1 references, 50 extension models; {len(prior)} older artifacts; no test scoring.',flush=True)

def check_protocol(config):
    validate(config);frozen=read(OUT/'protocol.json')
    assert frozen['config']==config and frozen['config_sha256']==sha(CONFIG)
    assert frozen['inventory']==list(specifications())
    for name,expected in frozen['source_sha256'].items():
        if sha(ROOT/name)!=expected:raise ValueError(f'Frozen source changed: {name}')
    return frozen

def load_test(task,config):
    data,old=ROOT/DATA[task],ROOT/OLD[task]
    meta=pd.read_csv(data/'metadata_test.csv')
    np.testing.assert_array_equal(meta,pd.read_csv(old/'cache/metadata_test.csv'))
    assert len(meta)==config['test_people'][task] and meta.row_id.is_unique
    receipt=read(old/'cache/local_validation.json')
    assert sha(data/'metadata_test.csv')==receipt['test_metadata_sha256']
    assert digest(meta.row_id.tolist())==receipt['test_row_ids_sha256']
    for role in ['reference','train','development','calibration']:
        assert set(meta.row_id).isdisjoint(pd.read_csv(data/f'metadata_{role}.csv',usecols=['row_id']).row_id)
    encoder_folder=ROOT/'results/controlled_v2/cache/include_sensitive' if task=='employment' else data
    manifest=read(encoder_folder/'manifest.json');inputs=manifest['model_inputs']
    ids=pd.read_csv(data/'cohort.csv',usecols=['row_id'])
    keep=set(np.flatnonzero(ids.row_id.isin(set(meta.row_id))))
    target='ESR' if task=='employment' else 'PINCP'
    fields=list(dict.fromkeys(['row_id','Y',target]+inputs))
    original=pd.read_csv(data/'cohort.csv',usecols=fields,skiprows=lambda line:line>0 and line-1 not in keep).set_index('row_id').loc[meta.row_id]
    for field in ['Y','SEX','RAC1P']:np.testing.assert_array_equal(meta[field],original[field])
    np.testing.assert_array_equal(meta.Y,original[target].eq(1) if task=='employment' else original[target].gt(50000))
    if task=='employment':features=feature_frame(original,inputs)
    else:
        from .income_data import model_frame
        features=model_frame(original)
    encoded=joblib.load(encoder_folder/'preprocessor.joblib').transform(features)
    x=np.asarray(encoded.toarray() if hasattr(encoded,'toarray') else encoded,dtype=np.float32)
    np.testing.assert_array_equal(x,np.load(old/'cache/X_raw.npy',allow_pickle=False))
    assert x.shape==(len(meta),config['input_dimension'][task]) and np.isfinite(x).all()
    return meta,x

def folder_for(item):return OUT/'runs'/item['task']/('C_'+item['C'])/item['method']/f'seed_{item["model_seed"]}'

def score(item,x):
    module=employment if item['task']=='employment' else income
    return module.score_model(dict(folder=item['source_folder'],model_seed=item['model_seed']),x)

def evaluate_item(item,meta,x):
    folder=folder_for(item)
    if (folder/'summary.json').exists():
        s=read(folder/'summary.json');assert s['completed'] and s['protocol_sha256']==sha(OUT/'protocol.json')
        for name,expected in s['outputs'].items():assert sha(folder/name)==expected
        return
    if (folder/'failure.json').exists():raise RuntimeError('Saved evaluation failure requires review')
    scores,logits,state=score(item,x)
    decisions=(scores>=.5).astype(float)
    flat,groups=evaluate_expected(meta,decisions)
    identity={k:item[k] for k in ['task','method','C','model_seed']}
    flat.update(**identity,base_score_roc_auc=float(roc_auc_score(meta.Y,scores)),
        base_score_bce=float(torch.nn.functional.binary_cross_entropy_with_logits(logits,torch.tensor(meta.Y.to_numpy(),dtype=torch.float32))),
        epsilon=state['epsilon'],delta=state['delta'])
    folder.mkdir(parents=True,exist_ok=True)
    pd.DataFrame([flat]).to_csv(folder/'metrics.csv',index=False)
    groups.assign(**identity).to_csv(folder/'group_metrics.csv',index=False)
    meta.assign(base_score=scores,original=decisions).to_csv(folder/'test_predictions.csv',index=False)
    json_write(folder/'summary.json',dict(completed=True,identity=identity,protocol_sha256=sha(OUT/'protocol.json'),
        n_test=len(meta),source_model_sha256=sha(ROOT/item['source_folder']/'model.pt'),
        source_summary_sha256=sha(ROOT/item['source_folder']/'summary.json'),new_private_training_releases=0,
        outputs={name:sha(folder/name) for name in ['metrics.csv','group_metrics.csv','test_predictions.csv']}))
    print(f'SCORED {item["task"]}/C{item["C"]}/{item["method"]}/seed{item["model_seed"]}',flush=True)

def raw_csv(path):
    with Path(path).open(encoding='utf-8',newline='') as handle:return list(csv.DictReader(handle))
def numeric(record,fields):return [float(record[k]) if record[k] not in ['',None,'None','nan'] else np.nan for k in fields]

def parity(config):
    frozen=check_protocol(config);torch.set_num_threads(config['CPU_threads'])
    if (OUT/'C1_parity.json').exists():
        assert read(OUT/'C1_parity.json')['passed'];print('SKIP completed exact C1 parity gate.',flush=True);return
    count=0;numeric_fields=0;aggregate_fields=0;score_count=0
    for task in NORMS:
        meta,x=load_test(task,config)
        old=ROOT/OLD[task];overall=raw_csv(old/'aggregate/seed_metrics.csv');groups=raw_csv(old/'aggregate/group_seed_metrics.csv')
        old_groups={(r['method'],r['model_seed'],r['attribute'],r['group']):r for r in groups if r['feature_policy']=='raw' and r['variant']=='original'}
        for item in [i for i in frozen['inventory'] if i['task']==task and i['stage']=='gate']:
            evaluate_item(item,meta,x)
            folder=folder_for(item)
            old_path=old/'runs/raw'/item['method']/f'seed_{item["model_seed"]}'/'test_predictions.csv'
            a=pd.read_csv(folder/'test_predictions.csv',float_precision='round_trip')
            b=pd.read_csv(old_path,float_precision='round_trip')
            np.testing.assert_array_equal(a[meta.columns],meta)
            np.testing.assert_array_equal(b[meta.columns],meta)
            exact(a.base_score.to_numpy(dtype=np.float32),b.base_score.to_numpy(dtype=np.float32),'scores')
            exact(a.original,b.original,'decisions');score_count+=len(meta)
            expected=next(r for r in overall if r['feature_policy']=='raw' and r['variant']=='original' and r['method']==item['method'] and int(r['model_seed'])==item['model_seed'])
            actual=raw_csv(folder/'metrics.csv')[0]
            fields=[k for k in expected if k not in ['feature_policy','variant','method','model_seed','low_denominator']]
            exact(numeric(actual,fields),numeric(expected,fields),'overall/gaps/AUC/BCE/epsilon/delta');numeric_fields+=len(fields)
            for row in raw_csv(folder/'group_metrics.csv'):
                expected=old_groups[item['method'],str(item['model_seed']),row['attribute'],row['group']]
                fields=[k for k in expected if k not in ['feature_policy','variant','method','model_seed','attribute','group','low_denominator']]
                exact(numeric(row,fields),numeric(expected,fields),'native group rates and counts');numeric_fields+=len(fields)
                assert row['low_denominator']==expected['low_denominator']
            count+=1
        # Reproduce the original parser/groupby path and demand bit-exact mean/SD tables.
        for name,metrics,extra in [('seed_metrics.csv',employment.RATES+employment.GAPS+['base_score_roc_auc','base_score_bce'],[]),
                                    ('group_seed_metrics.csv',employment.GROUP_RATES+['n','tp','tn','fp','fn'],['attribute','group'])]:
            frame=pd.read_csv(old/'aggregate'/name,dtype={'group':str})
            frame=frame.loc[frame.feature_policy.eq('raw')&frame.variant.eq('original')&frame.method.isin(METHODS)]
            # Replace every numeric cell with the exactly reproduced evaluation cell,
            # then serialize/read as the frozen aggregation code did.
            pieces=[]
            for item in [i for i in frozen['inventory'] if i['task']==task and i['stage']=='gate']:
                p=folder_for(item)/('metrics.csv' if not extra else 'group_metrics.csv')
                pieces.append(pd.read_csv(p,dtype={'group':str}).assign(feature_policy='raw',variant='original'))
            reproduced=pd.concat(pieces,ignore_index=True)[frame.columns]
            keys=['feature_policy','method','variant']+extra
            calculated=aggregate(reproduced,keys,metrics)
            filename='group_metrics_mean_std.csv' if extra else 'metrics_mean_std.csv'
            reference={tuple(r[k] for k in keys+['metric']):r for r in raw_csv(old/'aggregate'/filename)}
            for _,row in calculated.iterrows():
                target=reference[tuple(str(row[k]) for k in keys+['metric'])]
                exact([row['mean'],row['std']],[float(target['mean']) if target['mean'] else np.nan,float(target['std']) if target['std'] else np.nan],'aggregate mean/SD')
                assert row.valid_seeds==int(target['valid_seeds']) and row.completed_seeds==int(target['completed_seeds'])
                aggregate_fields+=4
        print(f'EXACT C1 score/decision/rate/count/gap/aggregate parity passed: {task}.',flush=True)
    assert count==40
    json_write(OUT/'C1_parity.json',dict(passed=True,checkpoints=count,scores_exact=score_count,decisions_exact=score_count,
        per_seed_numeric_fields_exact=numeric_fields,aggregate_fields_exact=aggregate_fields,
        no_tolerance_used=True,new_C_models_scored_before_gate_passed=0,protocol_sha256=sha(OUT/'protocol.json')))

def evaluate(config):
    frozen=check_protocol(config)
    if not (OUT/'C1_parity.json').exists() or not read(OUT/'C1_parity.json')['passed']:
        raise RuntimeError('Exact C1 parity must pass before any extension model scoring')
    torch.set_num_threads(config['CPU_threads'])
    for task in NORMS:
        items=[i for i in frozen['inventory'] if i['task']==task and i['stage']=='extension']
        pending=[i for i in items if not (folder_for(i)/'summary.json').exists()]
        if pending:
            meta,x=load_test(task,config)
            for item in items:evaluate_item(item,meta,x)
    for item in frozen['inventory']:
        state=read(folder_for(item)/'summary.json')
        for name,expected in state['outputs'].items():assert sha(folder_for(item)/name)==expected
    if not (OUT/'completion.json').exists():json_write(OUT/'completion.json',dict(completed=True,checkpoints=90,
        C1_references=40,extension_models=50,expected_new_private_training_releases=0,
        privacy_ledger_sha256=sha(ROOT/config['privacy_ledger']),no_C_selected_from_test=True))
    print('COMPLETE: 40 exact C1 references and 50 extension evaluations; no fitting.',flush=True)
