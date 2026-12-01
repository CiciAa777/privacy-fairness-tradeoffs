"""Gated Income baselines using exactly the existing shared MLP/SGD/DP runner."""
import math

import numpy as np
import pandas as pd
from scipy import sparse
from opacus.accountants import RDPAccountant
from opacus.accountants.utils import get_noise_multiplier

from .baseline import ROOT
from .clipping_sensitivity import read
from .controlled_data import digest,json_write,sha
from .controlled_training import run_one
from .income_data import definition,eligibility,validate as validate_data
from .lfr_mlp import guard_private_attempt

OUTPUT='results/income_baselines'


def validate(config):
    validate_data(config)
    if not config['training_authorized']:raise ValueError('Income training grid needs approval')
    default=['sgd','poisson_unclipped','poisson_clipped','dp_epsilon_1']
    full=default+['dp_epsilon_4','dp_epsilon_8']
    if config['baseline_methods'] not in [default,full]:raise ValueError('Unreviewed Income method grid')
    fixed=dict(model_seeds=[42,123,285,2026,2027],hidden_sizes=[64,32],epochs=20,batch_size=512,
        learning_rate=.05,momentum=0.,threshold=.5,max_grad_norm=1.,accountant='rdp',
        delta_rule='1 / (10 * n_train)',secure_mode=False,cpu_threads=4,
        minimum_headline_race_n=500,minimum_conditional_n=30,test_evaluation_authorized=False)
    for key,value in fixed.items():
        if config.get(key)!=value:raise ValueError(f'Unreviewed Income training setting: {key}')
    assert config['expected_initial_models']==len(config['baseline_methods'])*5
    assert config['expected_initial_private_releases']==sum(m.startswith('dp_') for m in config['baseline_methods'])*5


def load_data(config):
    validate(config)
    folder=ROOT/'data/income/processed'
    manifest=read(folder/'manifest.json')
    assert manifest['definition_sha256']==digest(definition(config))
    assert manifest['target']=='Y = 1 if PINCP > 50000, else 0' and manifest['preprocessing_fitted_on']=='reference'
    local=read(folder/'local_validation.json')
    assert sha(ROOT/'data/raw/2018/1-Year/psam_p06.csv')==local['raw_source_sha256']
    for name,expected in local['files'].items():assert sha(folder/name)==expected
    arrays=[]
    for split in ['train','development']:
        x=sparse.load_npz(folder/f'X_{split}.npz').toarray().astype(np.float32)
        meta=pd.read_csv(folder/f'metadata_{split}.csv')
        assert x.shape==(len(meta),manifest['encoded_dimension']) and np.isfinite(x).all()
        arrays.extend([x,meta])
    assert set(arrays[1].row_id).isdisjoint(arrays[3].row_id)
    # Recheck only train/development outcomes against the original Census rows.
    # skiprows prevents parsing Income test/calibration/reference labels here.
    visible=pd.concat([arrays[1],arrays[3]],ignore_index=True)
    keep=set(visible.row_id)
    source=pd.read_csv(ROOT/'data/raw/2018/1-Year/psam_p06.csv',
        usecols=['AGEP','PINCP','WKHP','PWGTP','SEX','RAC1P','ESR'],
        skiprows=lambda line:line>0 and line-1 not in keep)
    source.index=sorted(keep)
    source=source.loc[visible.row_id]
    assert eligibility(source,config['extra_age_restriction']).all()
    np.testing.assert_array_equal(visible.Y,source.PINCP.gt(50000).astype(int))
    for column in ['SEX','RAC1P','ESR']:np.testing.assert_array_equal(visible[column],source[column])
    return (*arrays,manifest)


def privacy_bound(config,n,epsilon):
    steps_per_epoch=math.ceil(n/config['batch_size']);q=1/steps_per_epoch;steps=steps_per_epoch*config['epochs'];delta=1/(10*n)
    sigma=get_noise_multiplier(target_epsilon=epsilon,target_delta=delta,sample_rate=q,epochs=config['epochs'],
        accountant='rdp',epsilon_tolerance=.001)
    a=RDPAccountant();a.history=[(sigma,q,steps)]
    return dict(epsilon=a.get_epsilon(delta),target_epsilon=epsilon,delta=delta,noise_multiplier=sigma,
        sample_rate=q,steps=steps,expected_batch_normalizer=int(n*q),clipping_norm=config['max_grad_norm'],
        noise_std_on_clipped_sum=sigma*config['max_grad_norm'])


def prepare(config):
    """Freeze the approved data identity and model grid before private training."""
    validate(config)
    manifest=read(ROOT/'data/income/processed/manifest.json')
    assert manifest['definition_sha256']==digest(definition(config))
    audit=read(ROOT/'results/income/data_audit/validation.json')
    assert audit['passed'] and audit['all_person_roles_preserved'] and audit['encoder_fitted_on_reference_only']
    assert not audit['test_labels_summarized'] and not audit['test_model_evaluation']
    n=manifest['split_counts']['train']
    plans={m:privacy_bound(config,n,float(m.removeprefix('dp_epsilon_')))
        for m in config['baseline_methods'] if m.startswith('dp_')}
    paths=[ROOT/'configs/income.json',ROOT/'scripts/run_income.py',ROOT/'scripts/prepare_income.py',
        ROOT/'scripts/verify_income_data.py',ROOT/'results/income/data_audit/validation.json']+list((ROOT/'src').glob('*.py'))
    protocol=dict(config=config,task='ACSIncome',manifest=manifest,privacy_plans=plans,
        source_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths},
        prior_composition=read(ROOT/'results/clipping_sensitivity/aggregate/privacy_composition.json'),
        evaluation='development_only',Income_test_outcomes_not_summarized=True,
        ESR_metadata_is_not_the_target=True)
    root=ROOT/OUTPUT
    if (root/'protocol.json').exists():
        if read(root/'protocol.json')!=protocol:raise ValueError('Income protocol changed')
        print('Existing Income baseline protocol matches.',flush=True);return
    json_write(root/'protocol.json',protocol)
    snapshot={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'results').rglob('*')
        if p.is_file() and not p.is_relative_to(root) and '__pycache__' not in p.parts}
    json_write(ROOT/'tmp/income_prior_artifacts.json',snapshot)
    print(f'Prepared {config["expected_initial_models"]} Income models/{config["expected_initial_private_releases"]} DP releases; no training yet.',flush=True)


def check_protocol(config):
    validate(config)
    protocol=read(ROOT/OUTPUT/'protocol.json')
    assert protocol['config']==config
    for name,expected in protocol['source_hashes'].items():
        if sha(ROOT/name)!=expected:raise ValueError(f'Income source changed: {name}')
    return protocol


def train(config,seeds=None):
    protocol=check_protocol(config)
    selected=config['model_seeds'] if seeds is None else seeds
    if any(seed not in config['model_seeds'] for seed in selected):raise ValueError('Unreviewed Income seed')
    data=load_data(config)
    settings=dict(config,output_dir=OUTPUT)
    for seed in selected:
        for method in config['baseline_methods']:
            folder=ROOT/OUTPUT/'runs/include_sensitive'/method/f'seed_{seed}'
            if method.startswith('dp_'):
                folder.mkdir(parents=True,exist_ok=True)
                journal,summary=folder/'private_attempt.json',folder/'summary.json'
                guard_private_attempt(journal,summary)
                if not journal.exists():
                    if summary.exists():raise ValueError('Income private summary lacks journal')
                    with journal.open('x',encoding='utf-8') as handle:
                        import json
                        json.dump(dict(status='reserved',task='ACSIncome',model_seed=seed,method=method,
                            planned_full_schedule_bound=protocol['privacy_plans'][method],private_rng_exported=False),handle,indent=2)
                try:
                    result=run_one(settings,'include_sensitive',method,seed,data)
                    plan=protocol['privacy_plans'][method]
                    for key in ['epsilon','delta','noise_multiplier','sample_rate','steps','expected_batch_normalizer','clipping_norm']:
                        np.testing.assert_allclose(result[key],plan[key],atol=1e-12)
                    record=read(journal)
                    record.update(status='completed',actual_epsilon=result['epsilon'],actual_delta=result['delta'],
                        completed_steps=result['steps'],summary_sha256=sha(summary))
                    json_write(journal,record)
                except Exception:
                    record=read(journal);record['status']='interrupted_or_failed_no_silent_retry';json_write(journal,record);raise
            else:run_one(settings,'include_sensitive',method,seed,data)
