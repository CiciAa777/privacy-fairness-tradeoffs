"""Add only the missing Income C=0.5 using the unchanged shared training core."""
import json
from pathlib import Path
import shutil

import numpy as np
import pandas as pd

from .baseline import ROOT
from .controlled_data import sha,json_write
from .controlled_training import run_one
from .income_training import load_data
from .income_clipping import bound
from .lfr_mlp import guard_private_attempt

CONFIG=ROOT/'configs/income_clipping_c0p5.json'
OUT=ROOT/'results/income_clipping/extension_c0p5'
SEEDS=[42,123,285,2026,2027]
METHODS=['poisson_clipped','dp_epsilon_1']
BASE=ROOT/'results/income_baselines/runs/include_sensitive'
CODE=['src/income_clipping_c0p5.py','scripts/run_income_clipping_c0p5.py','src/controlled_training.py',
      'src/income_training.py','src/income_clipping.py','src/baseline.py','src/metrics.py',
      'src/controlled_data.py','src/income_data.py','src/lfr_mlp.py']

def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))

def validate(config):
    fixed=dict(status='approved_Income_missing_C0p5_matched_extension',output_dir=OUT.relative_to(ROOT).as_posix(),
        base_config='configs/income.json',prior_privacy_ledger='results/compas_lfr_mlp/aggregate/privacy_composition.json',
        methods=METHODS,seeds=SEEDS,C=.5,epsilon=1.,expected_new_models=10,expected_new_private_releases=5,
        train_people=97789,development_people=19594,test_people=39144,input_dimension=771,threshold=.5,
        training_authorized=True,test_evaluation_authorized=True,test_selection_of_C_authorized=False,
        EO_or_LFR_fitting_authorized=False,bootstrap_replicates=10000,bootstrap_seed=285,private_rng_exported=False,
        bootstrap_unit='test_person;five_fixed_model_seed_outcomes_kept_together')
    for key,value in fixed.items():
        if config.get(key)!=value:raise ValueError('Outside approved missing-Income-C0.5 scope: '+key)
    return read(ROOT/config['base_config'])

def folder(method,seed):return OUT/'runs/include_sensitive'/method/f'seed_{seed}'

def freeze(config):
    base=validate(config)
    if (OUT/'protocol.json').exists():check(config);return
    from .income_clipping import check_protocol
    check_protocol(read(ROOT/'configs/income_clipping.json'))
    plan=bound(base,.5)
    paths={CONFIG,ROOT/config['base_config'],ROOT/config['prior_privacy_ledger']}|{ROOT/p for p in CODE}
    for role in ['train','development']:
        paths.update(ROOT/'data/income/processed'/p for p in [f'X_{role}.npz',f'metadata_{role}.csv'])
    paths.update(ROOT/'data/income/processed'/p for p in ['manifest.json','local_validation.json','preprocessor.joblib'])
    references=[]
    for c in [1.,2.,5.]:
        for method in METHODS+(['sgd','poisson_unclipped'] if c==1 else []):
            for seed in SEEDS:
                source=BASE/method/f'seed_{seed}' if c==1 else ROOT/'results/income_clipping'/f'c_{c:g}'/'runs/include_sensitive'/method/f'seed_{seed}'
                s=read(source/'summary.json')
                assert s['completed'] and s['selection']=='fixed final epoch' and s['n_train']==97789 and s['input_dimension']==771
                expected={k:base[k] for k in s['protocol']};expected['max_grad_norm']=c
                assert s['protocol']==expected
                if method=='dp_epsilon_1':
                    for key in ['epsilon','delta','sample_rate','steps','noise_multiplier','expected_batch_normalizer']:
                        np.testing.assert_allclose(s[key],plan[key],rtol=0,atol=1e-12)
                paths.update(source/p for p in ['model.pt','summary.json','group_metrics.csv','development_predictions.csv'])
                references.append(dict(C=c,method=method,model_seed=seed,source_folder=source.relative_to(ROOT).as_posix()))
    prior={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'results').rglob('*')
           if p.is_file() and not p.is_relative_to(OUT) and '__pycache__' not in p.parts}
    json_write(ROOT/'tmp/income_c0p5_prior_artifacts.json',prior)
    json_write(OUT/'protocol.json',dict(config=config,base_training_config=base,privacy_plan=plan,reused_references=references,
        config_sha256=sha(CONFIG),source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths)},
        prior_artifacts=len(prior),prior_privacy_ledger=read(ROOT/config['prior_privacy_ledger']),
        selection='fixed_final_epoch20;no_early_stopping;no_test_tuning',
        training_core='unchanged_src.controlled_training.run_one',C_is_only_changed_training_hyperparameter=True))
    print(f'FROZEN 10 matched C0.5 models / 5 private attempts; {len(prior)} older artifacts hashed.',flush=True)

def check(config):
    validate(config);p=read(OUT/'protocol.json')
    assert p['config']==config and p['config_sha256']==sha(CONFIG)
    for name,expected in p['source_sha256'].items():assert sha(ROOT/name)==expected,name
    return p

def privacy(config):
    p=check(config);rows=[]
    for seed in SEEDS:
        path=folder('dp_epsilon_1',seed)/'private_attempt.json'
        if not path.exists():continue
        journal=read(path);done=journal['status']=='completed';plan=journal['planned_full_schedule_bound']
        rows.append(dict(model_seed=seed,status=journal['status'],epsilon_bound=journal['actual_epsilon'] if done else plan['epsilon'],
                         delta_bound=journal['actual_delta'] if done else plan['delta'],includes_reserved_or_failed_full_schedule=True))
    old=p['prior_privacy_ledger'];epsilon=sum(r['epsilon_bound'] for r in rows);delta=sum(r['delta_bound'] for r in rows)
    result=dict(new_private_attempts=len(rows),new_completed_private_models=sum(r['status']=='completed' for r in rows),
        prior_private_models=old['total_private_models_or_attempts'],total_private_models_or_attempts=old['total_private_models_or_attempts']+len(rows),
        new_basic_composition_epsilon=epsilon,new_basic_composition_delta=delta,
        with_all_prior_training_epsilon=old['with_all_prior_training_epsilon']+epsilon,
        with_all_prior_training_delta=old['with_all_prior_training_delta']+delta,
        all_reserved_or_failed_attempts_included=True,reused_models_not_charged_again=True,whole_repository_private=False,
        public_auxiliary_assumption=True,private_rng_exported=False,
        interpretation='Conservative joint-release sum across datasets;not each person cost;historical 143-model ledger unchanged')
    json_write(OUT/'aggregate/privacy_composition.json',result)
    pd.DataFrame(rows).to_csv(OUT/'aggregate/new_private_attempts.csv',index=False)
    return result

def train(config,selected_seed=None,selected_method=None):
    p=check(config);base=p['base_training_config']
    if selected_seed is not None and selected_seed not in SEEDS:raise ValueError('Unapproved seed')
    if selected_method is not None and selected_method not in METHODS:raise ValueError('Unapproved method')
    data=load_data(base)
    assert data[0].shape==(97789,771) and data[2].shape==(19594,771)
    settings=dict(base,output_dir=config['output_dir'],max_grad_norm=.5)
    for seed in SEEDS if selected_seed is None else [selected_seed]:
        source=BASE/'sgd'/f'seed_{seed}';target=folder('sgd',seed);target.mkdir(parents=True,exist_ok=True)
        for name in ['summary.json','group_metrics.csv']:
            if not (target/name).exists():shutil.copyfile(source/name,target/name)
            assert sha(target/name)==sha(source/name)
        for method in METHODS if selected_method is None else [selected_method]:
            dest=folder(method,seed)
            if method=='poisson_clipped':
                result=run_one(settings,'include_sensitive',method,seed,data)
            else:
                dest.mkdir(parents=True,exist_ok=True);journal=dest/'private_attempt.json';summary=dest/'summary.json'
                guard_private_attempt(journal,summary)
                if not journal.exists():
                    if summary.exists():raise ValueError('Completed private checkpoint lacks attempt record')
                    with journal.open('x',encoding='utf-8') as handle:
                        json.dump(dict(status='reserved',task='ACSIncome',model_seed=seed,C=.5,private_rng_exported=False,
                                       planned_full_schedule_bound=p['privacy_plan']),handle,indent=2)
                    privacy(config)
                try:
                    result=run_one(settings,'include_sensitive',method,seed,data)
                    for key in ['epsilon','delta','noise_multiplier','sample_rate','steps','expected_batch_normalizer','clipping_norm']:
                        np.testing.assert_allclose(result[key],p['privacy_plan'][key],rtol=0,atol=1e-12)
                    record=read(journal);record.update(status='completed',actual_epsilon=result['epsilon'],actual_delta=result['delta'],
                        completed_steps=result['steps'],summary_sha256=sha(summary));json_write(journal,record)
                    privacy(config)
                except Exception:
                    record=read(journal);record['status']='interrupted_or_failed_no_silent_retry';json_write(journal,record);privacy(config);raise
            original=read(BASE/'sgd'/f'seed_{seed}'/'summary.json')
            assert result['initialization_sha256']==original['initialization_sha256']
            assert result['feature_signature']==original['feature_signature'] and result['data_signature']==original['data_signature']
    completed=all((folder(m,s)/'summary.json').exists() for m in METHODS for s in SEEDS)
    if completed:json_write(OUT/'training_completion.json',dict(completed=True,models=10,new_private_models=5,
        fixed_final_epoch=20,development_only_at_training=True,test_evaluated=False,protocol_sha256=sha(OUT/'protocol.json')))
    privacy(config)
