"""Separate clipping sweep using the unchanged controlled training implementation."""
import json
from pathlib import Path
import shutil

import numpy as np
import pandas as pd
import torch
from opacus.accountants import RDPAccountant

from .baseline import ROOT, make_model
from .controlled_data import digest, json_write, load_policy, sha
from .controlled_training import clean, gaps_from_frame, run_one
from .lfr_mlp import guard_private_attempt
from .income_training import load_data,privacy_bound


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def norm_name(c):
    return f'c_{c:g}'.replace('.', 'p')


def validate(config, approved=True):
    if approved and config['status'] != 'approved_Income_clipping_sensitivity':
        raise ValueError('Clipping settings need user approval before training')
    fixed = dict(output_dir='results/income_clipping', base_config='configs/income.json',
        base_results='results/income_baselines', feature_policy='include_sensitive', reuse_clipping_norm=1.,
        methods=['poisson_clipped', 'dp_epsilon_1'], seeds=[42,123,285,2026,2027], epsilon=1.,
        evaluation_split='development', test_access_authorized=False, private_rng_exported=False,
        headline_race_groups=[1,2,6,8,9])
    for key, value in fixed.items():
        if config.get(key) != value:
            raise ValueError(f'Changed clipping scope: {key}')
    if config['clipping_norms'] != [1.,2.,5.]:
        raise ValueError('Unreviewed clipping grid')
    count = (len(config['clipping_norms'])-1)*len(config['seeds'])
    assert config['expected_new_models'] == 2*count and config['expected_new_private_releases'] == count
    return read(ROOT/config['base_config'])


def bound(base, c):
    result = privacy_bound(base, 97789, 1.)
    result.update(clipping_norm=float(c), noise_std_on_clipped_sum=result['noise_multiplier']*c,
        noise_std_on_normalized_gradient=result['noise_multiplier']*c/result['expected_batch_normalizer'])
    return result


def prepare(config):
    base = validate(config)
    root = ROOT/config['output_dir']
    paths = [ROOT/config['base_config'], ROOT/'configs/income_clipping.json']
    paths += list((ROOT/'src').glob('*.py'))
    paths += [ROOT/'scripts/run_income_clipping.py']
    references = []
    for method in ['sgd', 'poisson_unclipped']+config['methods']:
        for seed in config['seeds']:
            folder = ROOT/config['base_results']/'runs'/config['feature_policy']/method/f'seed_{seed}'
            s = read(folder/'summary.json')
            assert s['completed'] and not s['is_smoke'] and s['selection'] == 'fixed final epoch'
            assert s['protocol']['max_grad_norm'] == 1. and s['n_train'] == 97789
            paths.extend(folder/name for name in ['summary.json', 'group_metrics.csv', 'model.pt', 'development_predictions.csv'])
            references.append(dict(method=method, model_seed=seed, folder=folder.relative_to(ROOT).as_posix()))
    protocol = dict(config=config, base_training_config=base, reused_references=references,
        source_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(set(paths))},
        privacy_plans=[bound(base,c) for c in config['clipping_norms'] if c != 1.],
        prior_composition=read(ROOT/'results/income_lfr/aggregate/privacy_composition.json'),
        source_final_tests=['results/final_test/frozen_protocol.json','results/income_final_test/frozen_protocol.json'],
        test_will_not_be_reopened=True)
    path = root/'protocol.json'
    if path.exists():
        if read(path) != protocol:
            raise ValueError('Existing clipping protocol/source differs')
        print('Existing clipping protocol matches.', flush=True)
        return
    json_write(path, protocol)
    snapshot = {p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'results').rglob('*')
        if p.is_file() and not p.is_relative_to(root) and not p.is_relative_to(ROOT/'results/employment_c5_eo') and '__pycache__' not in p.parts}
    json_write(ROOT/'tmp/income_clipping_prior_artifacts.json', snapshot)
    print(f'Prepared clipping study; {len(snapshot)} older artifacts fingerprinted; no training.', flush=True)


def check_protocol(config):
    validate(config)
    saved = read(ROOT/config['output_dir']/'protocol.json')
    if saved['config'] != config:
        raise ValueError('Grid changed after protocol freeze')
    for name, expected in saved['source_hashes'].items():
        if sha(ROOT/name) != expected:
            raise ValueError(f'Frozen source changed: {name}')
    return saved


def paths_for(config, c, method, seed):
    if c == 1. or method in ['sgd','poisson_unclipped']:
        return ROOT/config['base_results']/'runs'/config['feature_policy']/method/f'seed_{seed}'
    return ROOT/config['output_dir']/norm_name(c)/'runs'/config['feature_policy']/method/f'seed_{seed}'


def install_baseline_reference(config, c, seed):
    """Local lookup copies for frozen run_one; never train duplicate SGD models."""
    source = paths_for(config, 1., 'sgd', seed)
    target = ROOT/config['output_dir']/norm_name(c)/'runs'/config['feature_policy']/'sgd'/f'seed_{seed}'
    target.mkdir(parents=True, exist_ok=True)
    for name in ['summary.json','group_metrics.csv']:
        if not (target/name).exists():
            shutil.copyfile(source/name, target/name)
        assert sha(target/name) == sha(source/name)


def train(config, c=None):
    frozen = check_protocol(config)
    base = frozen['base_training_config']
    data = load_data(base)
    selected = [c] if c is not None else [v for v in config['clipping_norms'] if v != 1.]
    if any(value not in config['clipping_norms'] or value == 1 for value in selected):
        raise ValueError('Train only approved new norms; reuse C1')
    for value in selected:
        settings = dict(base, output_dir=f"{config['output_dir']}/{norm_name(value)}", max_grad_norm=value)
        planned = bound(base,value)
        for seed in config['seeds']:
            install_baseline_reference(config,value,seed)
            for method in config['methods']:
                folder = paths_for(config,value,method,seed)
                if method == 'dp_epsilon_1':
                    folder.mkdir(parents=True,exist_ok=True)
                    journal, summary = folder/'private_attempt.json',folder/'summary.json'
                    guard_private_attempt(journal,summary)
                    if not journal.exists():
                        if summary.exists():
                            raise ValueError('Completed private run has no attempt journal')
                        with journal.open('x',encoding='utf-8') as handle:
                            json.dump(dict(status='reserved',clipping_norm=value,model_seed=seed,
                                planned_full_schedule_bound=planned,private_rng_exported=False),handle,indent=2)
                    try:
                        result = run_one(settings,config['feature_policy'],method,seed,data)
                        for key in ['epsilon','delta','noise_multiplier','sample_rate','steps','expected_batch_normalizer','clipping_norm']:
                            np.testing.assert_allclose(result[key],planned[key],atol=1e-12)
                        record = read(journal)
                        record.update(status='completed',actual_epsilon=result['epsilon'],actual_delta=result['delta'],
                            completed_steps=result['steps'],summary_sha256=sha(summary))
                        json_write(journal,record)
                    except Exception:
                        record = read(journal)
                        record['status'] = 'interrupted_or_failed_no_silent_retry'
                        json_write(journal,record)
                        raise
                else:
                    run_one(settings,config['feature_policy'],method,seed,data)


def collect(config):
    check_protocol(config)
    records,rows,groups = [],[],[]
    for c in config['clipping_norms']:
        for method in config['methods']:
            for seed in config['seeds']:
                folder=paths_for(config,c,method,seed)
                s=read(folder/'summary.json')
                assert s['completed'] and not s['test_evaluated'] and s['clipping_norm']==c
                identity=dict(clipping_norm=c,method=method,model_seed=seed)
                row=dict(**identity,**s['overall'],epsilon=s['epsilon'],delta=s['delta'])
                for scope,values in s['gaps'].items():
                    row.update({f'{scope}_{key}':v for key,v in values.items()})
                assert s['headline_race_groups']==['1','2','6','8','9']
                row.update({f'RAC1P_n500_{key}':v for key,v in s['headline_race_gaps'].items()})
                rows.append(row)
                groups.append(pd.read_csv(folder/'group_metrics.csv',dtype={'group':str}).assign(**identity))
                records.append((folder,s))
    return records,pd.DataFrame(rows),pd.concat(groups,ignore_index=True)
