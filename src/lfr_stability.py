"""Orchestrate public LFR initialization checks without changing the frozen pilot.

All fitting and diagnostic mathematics are imported unchanged from lfr_reference.
This module adds the approved seed grid, paired summaries and independent checks.
It has no private-training or final-test stage.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from .baseline import ROOT
from .controlled_data import digest, json_write, sha
from .controlled_training import clean
from .lfr_reference import (
    Objective, diagnostics, initialize, load_reference, numpy_objective,
    projected_gradient, run_pilot,
)

RATE_METRICS = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate',
                'tpr', 'fpr', 'ppv', 'npv']
GROUP_COUNTS = ['n', 'tp', 'tn', 'fp', 'fn', 'min_conditional_count']


def validate(config):
    required = dict(study='approved_three_initialization_reference_stability',
                    output_dir='results/lfr_reference_stability',
                    preserved_pilot='results/lfr_reference_pilot',
                    preserved_pilot_config='configs/lfr_reference_pilot.json',
                    initialization_seeds=[42, 123, 285], prototype_counts=[5, 10],
                    fairness_weights=[0., 10.], private_training_authorized=False,
                    development_or_test_evaluation_authorized=False)
    for key, expected in required.items():
        if config.get(key) != expected:
            raise ValueError(f'Outside the approved reference stability protocol: {key}')
    pilot = json.loads((ROOT/config['preserved_pilot_config']).read_text(encoding='utf-8'))
    for key in ['status', 'reference_cache', 'protected_attribute', 'protected_groups',
                'reconstruction_weight', 'prediction_weight', 'reference_holdout_fraction',
                'reference_split_seed', 'stratify_reference_split_on', 'input_encoding',
                'prediction_threshold', 'original_Y_preserved', 'allowed_data_partition',
                'cpu_threads', 'implementation_note']:
        if config[key] != pilot[key]:
            raise ValueError(f'Original reference-only pilot setting changed: {key}')
    optimization = dict(pilot['optimization'], maxiter=2000, maxfun=10000)
    if config['optimization'] != optimization:
        raise ValueError('Only the approved uniform iteration/evaluation limits may change')
    if (ROOT/config['output_dir']).resolve() == (ROOT/config['preserved_pilot']).resolve():
        raise ValueError('The first pilot must remain untouched')


def seed_config(config, seed):
    validate(config)
    if seed not in config['initialization_seeds']:
        raise ValueError('Unapproved LFR initialization')
    child = deepcopy(config)
    child['initialization_seed'] = seed
    child['output_dir'] = f"{config['output_dir']}/seed_{seed}"
    child['orchestration_sha256'] = sha(Path(__file__))
    child['frozen_objective_sha256'] = sha(ROOT/'src/lfr_reference.py')
    return child


def run(config):
    validate(config)
    for seed in config['initialization_seeds']:
        print(f'PUBLIC REFERENCE INITIALIZATION {seed}: four fresh protocol-matched fits', flush=True)
        run_pilot(seed_config(config, seed))


def cells(config):
    for seed in config['initialization_seeds']:
        for k in config['prototype_counts']:
            for az in config['fairness_weights']:
                folder = ROOT/config['output_dir']/f'seed_{seed}'/'runs'/f'k_{k}'/f'az_{az:g}'
                yield seed, k, az, folder


def completed(config):
    validate(config)
    records, frames, groups = [], [], []
    for seed, k, az, folder in cells(config):
        summary = json.loads((folder/'summary.json').read_text(encoding='utf-8'))
        assert summary['completed'] and not summary['private_training_used']
        assert not summary['downstream_MLP_trained'] and not summary['development_or_test_used']
        assert (summary['initialization_seed'], summary['k'], summary['az']) == (seed, k, az)
        expected_signature = digest(dict(config=seed_config(config,seed),k=k,az=az,
            identity=summary['identity'],code=sha(ROOT/'src/lfr_reference.py'),environment=summary['environment']))
        assert summary['run_signature'] == expected_signature
        for name, checksum in summary['output_sha256'].items():
            assert sha(folder/name) == checksum
        identity = dict(initialization_seed=seed, k=k, az=az)
        frames.append(pd.read_csv(folder/'metrics.csv').assign(**identity))
        groups.append(pd.read_csv(folder/'group_metrics.csv', dtype={'group':str}).assign(**identity))
        records.append((folder, summary))
    frame, group = pd.concat(frames, ignore_index=True), pd.concat(groups, ignore_index=True)
    assert len(records) == 12 and len(frame) == 24 and len(group) == 696
    assert len({digest(summary['identity']) for _, summary in records}) == 1
    assert len({digest(summary['environment']) for _, summary in records}) == 1
    return records, frame, group


def seed_statistics(frame, keys, metrics):
    """No silent dropping of missing cells; retain valid counts for undefined rates."""
    if frame.duplicated(keys+['initialization_seed']).any():
        raise ValueError('Duplicate setting/group/initialization')
    if not frame.groupby(keys, dropna=False).initialization_seed.apply(
            lambda s: set(s) == {42, 123, 285}).all():
        raise ValueError('All three approved LFR initializations are required')
    long = frame.melt(id_vars=keys+['initialization_seed'], value_vars=metrics,
                      var_name='metric', value_name='value')
    long['value'] = pd.to_numeric(long.value)
    result = long.groupby(keys+['metric'], dropna=False).value.agg(
        mean='mean', std='std', valid_initializations='count').reset_index()
    result['completed_initializations'] = 3
    return result


def pair_weights(frame, metrics):
    keys = ['k', 'initialization_seed', 'split']
    if 'attribute' in frame:
        keys += ['attribute', 'group']
    if frame.duplicated(keys+['az']).any():
        raise ValueError('Duplicate fairness-weight comparison cell')
    if not set(frame.az) <= {0., 10.}:
        raise ValueError('Outside the approved fairness-weight comparison')
    ref = frame.loc[frame.az.eq(0), keys+metrics]
    joined = frame.loc[frame.az.eq(10)].merge(ref, on=keys, how='outer',
        suffixes=('', '_reference'), validate='one_to_one', indicator=True)
    if joined._merge.ne('both').any():
        raise ValueError('Missing same-K, same-group, same-initialization control')
    result = joined[keys].copy()
    result['az'], result['reference_az'] = 10., 0.
    for metric in metrics:
        result[metric+'_change_pp'] = 100*(joined[metric]-joined[metric+'_reference'])
    return result


def rates(frame):
    return RATE_METRICS+[c for c in frame if c.startswith(('SEX_', 'RAC1P_'))]


def summarize(config):
    records, frame, groups = completed(config)
    out = ROOT/config['output_dir']/'aggregate'; out.mkdir(parents=True, exist_ok=True)
    metrics = [c for c in frame if c not in ['split', 'initialization_seed', 'k', 'az']]
    frame.to_csv(out/'seed_metrics.csv', index=False)
    groups.to_csv(out/'group_seed_metrics.csv', index=False)
    seed_statistics(frame, ['k', 'az', 'split'], metrics).to_csv(out/'metrics_mean_std.csv', index=False)
    seed_statistics(groups, ['k', 'az', 'split', 'attribute', 'group'],
                    RATE_METRICS+GROUP_COUNTS).to_csv(out/'group_mean_std.csv', index=False)
    for source, columns, stem, keys in [
        (frame, rates(frame), 'paired_weight_changes', ['k','az','reference_az','split']),
        (groups, RATE_METRICS, 'paired_group_changes', ['k','az','reference_az','split','attribute','group'])]:
        pairs = pair_weights(source, columns)
        pairs.to_csv(out/f'{stem}_seed.csv', index=False)
        seed_statistics(pairs, keys, [c+'_change_pp' for c in columns]).to_csv(
            out/f'{stem}_mean_std.csv', index=False)
    state = pd.DataFrame([{key:s[key] for key in [
        'k','az','initialization_seed','optimizer_success','iterations','scipy_function_evaluations',
        'optimizer_message','projected_gradient_inf','gradient_tolerance_met','iteration_cap_reached',
        'function_cap_reached','seconds','holdout_decision_collapse','holdout_near_constant_scores',
        'initialization_sha256']} for _,s in records])
    state.to_csv(out/'optimization.csv', index=False)
    # Budget comparison only: same seed, unchanged objective/split, new cap.
    budget = []
    for folder,s in records:
        if s['initialization_seed'] != 42:
            continue
        old_folder = ROOT/config['preserved_pilot']/'runs'/f"k_{s['k']}"/f"az_{s['az']:g}"
        old = pd.read_csv(old_folder/'metrics.csv')
        current = frame.loc[frame.k.eq(s['k']) & frame.az.eq(s['az']) & frame.initialization_seed.eq(42)]
        joined = current.merge(old, on='split', suffixes=('', '_pilot'), validate='one_to_one')
        for _,row in joined.iterrows():
            item = dict(k=s['k'], az=s['az'], initialization_seed=42, split=row['split'])
            for metric in rates(frame):
                item[metric+'_stability_minus_pilot_pp'] = 100*(row[metric]-row[metric+'_pilot'])
            budget.append(item)
    pd.DataFrame(budget).to_csv(out/'seed42_budget_comparison.csv', index=False)
    json_write(out/'completion.json', dict(completed_reference_fits=12, expected_reference_fits=12,
        initialization_seeds=config['initialization_seeds'], prototype_counts=config['prototype_counts'],
        fairness_weights=config['fairness_weights'], optimizer_successes=int(state.optimizer_success.sum()),
        gradient_tolerance_successes=int(state.gradient_tolerance_met.sum()),
        iteration_caps=int(state.iteration_cap_reached.sum()), function_caps=int(state.function_cap_reached.sum()),
        holdout_decision_collapses=int(state.holdout_decision_collapse.sum()),
        seconds=float(state.seconds.sum()), private_MLP_runs=0, private_training_releases=0,
        development_or_test_used=False, original_Y_preserved=True,
        uncertainty='Mean/sample SD ddof1 over three LFR initializations on the same reference split; not MLP seeds or a confidence interval',
        next_stage='Review reference stability before full-reference refits or any private downstream training'))
    print(state[['k','az','initialization_seed','optimizer_success','iterations','projected_gradient_inf',
                 'holdout_decision_collapse','seconds']].to_string(index=False), flush=True)


def verify(config):
    records, frame, groups = completed(config)
    torch.set_num_threads(config['cpu_threads'])
    x, metadata, fit, holdout, identity = load_reference(config)
    np.testing.assert_array_equal(metadata.Y, metadata.ESR.eq(1).astype(int))
    counts = dict(split_metric_sets=0, group_statistics=0, independent_group_confusions=0,
                  aggregate_statistics=0, paired_statistics=0, pilot_prefixes=0)
    for folder,s in records:
        k, az, seed = s['k'], s['az'], s['initialization_seed']
        assert s['identity'] == identity
        parameters = np.load(folder/'parameters.npz', allow_pickle=False)
        packed = np.r_[parameters['weights'], parameters['prototypes'].ravel()]
        initial = initialize(k, x.shape[1], seed)
        assert s['initialization_sha256'] == hashlib.sha256(initial.tobytes()).hexdigest()
        assert np.isfinite(packed).all() and np.isin(metadata.Y, [0,1]).all()
        assert ((packed[:k]>=0) & (packed[:k]<=1)).all()
        obj = Objective(x[fit], metadata.iloc[fit].Y.to_numpy(dtype=float),
                        metadata.iloc[fit].SEX.to_numpy(), k, config['reconstruction_weight'],
                        config['prediction_weight'], az)
        final, gradient = obj(packed)
        independent = numpy_objective(packed,x[fit],metadata.iloc[fit].Y.to_numpy(),
            metadata.iloc[fit].SEX.to_numpy(),k,config['reconstruction_weight'],config['prediction_weight'],az)
        np.testing.assert_allclose([final, independent['objective']], s['final_objective'], atol=1e-10)
        projected = projected_gradient(packed, gradient, k)
        np.testing.assert_allclose(projected, s['projected_gradient_inf'], atol=1e-10)
        assert s['gradient_tolerance_met'] == (projected <= config['optimization']['gtol'])
        saved = pd.read_csv(folder/'metrics.csv')
        old_groups = pd.read_csv(folder/'group_metrics.csv', dtype={'group':str})
        for split,indices in [('reference_fit',fit),('reference_holdout',holdout)]:
            meta = metadata.iloc[indices]
            row, group, score, membership = diagnostics(packed,x[indices],meta,k,config)
            old = saved.loc[saved.split.eq(split)].iloc[0]
            for key,value in row.items():
                np.testing.assert_allclose(old[key],np.nan if value is None else value,atol=1e-10,equal_nan=True)
            counts['split_metric_sets'] += 1
            predicted = pd.read_csv(folder/f'{split}_predictions.csv',float_precision='round_trip')
            np.testing.assert_array_equal(predicted[['row_id','Y','SEX','RAC1P']],meta[['row_id','Y','SEX','RAC1P']])
            np.testing.assert_allclose(predicted.prototype_head_score,score,atol=1e-12)
            np.testing.assert_allclose(membership.sum(axis=1),1.,atol=1e-12)
            saved_group = old_groups.loc[old_groups.split.eq(split)].set_index(['attribute','group'])
            new_group = group.set_index(['attribute','group'])
            assert new_group.index.equals(saved_group.index)
            for key in new_group.columns:
                np.testing.assert_allclose(saved_group[key],new_group[key],atol=1e-10,equal_nan=True)
                counts['group_statistics'] += len(new_group)
            # Independent direct counts, without calling the project's evaluator.
            binary = score >= config['prediction_threshold']
            for _,g in group.iterrows():
                if g.attribute == 'RAC1P_SEX':
                    race, sex = map(int,g.group.split('_'))
                    mask = (meta.RAC1P.eq(race) & meta.SEX.eq(sex)).to_numpy()
                else:
                    mask = meta[g.attribute].eq(int(g.group)).to_numpy()
                y, p = meta.Y.to_numpy()[mask], binary[mask]
                expected = [len(y), np.sum((y==1)&p),np.sum((y==0)&~p),
                            np.sum((y==0)&p),np.sum((y==1)&~p)]
                np.testing.assert_array_equal(g[['n','tp','tn','fp','fn']].to_numpy(),expected)
                counts['independent_group_confusions'] += 1
        if seed == 42:
            old_folder = ROOT/config['preserved_pilot']/'runs'/f'k_{k}'/f'az_{az:g}'
            previous = pd.read_csv(old_folder/'optimization_history.csv')
            current = pd.read_csv(folder/'optimization_history.csv')
            common = min(len(previous),len(current))
            np.testing.assert_allclose(current.iloc[:common],previous.iloc[:common],atol=1e-10)
            counts['pilot_prefixes'] += 1
    out = ROOT/config['output_dir']/'aggregate'
    # Independently reconstruct each mean and sample SD, retaining NaNs/counts.
    for source, filename, keys in [
        (frame,'metrics_mean_std.csv',['k','az','split']),
        (groups,'group_mean_std.csv',['k','az','split','attribute','group'])]:
        stats = pd.read_csv(out/filename,dtype={'group':str})
        for _,row in stats.iterrows():
            selected = source
            for key in keys:
                selected = selected.loc[selected[key].eq(row[key])]
            values = selected[row.metric].dropna().to_numpy(dtype=float)
            expected = [np.mean(values) if len(values) else np.nan,
                        np.std(values,ddof=1) if len(values)>1 else np.nan]
            np.testing.assert_allclose(row[['mean','std']].to_numpy(dtype=float),expected,atol=1e-10,equal_nan=True)
            assert row.valid_initializations == len(values) and row.completed_initializations == 3
            counts['aggregate_statistics'] += 1
    for source, filename in [(frame,'paired_weight_changes_seed.csv'),(groups,'paired_group_changes_seed.csv')]:
        pairs = pd.read_csv(out/filename,dtype={'group':str})
        keys = ['k','initialization_seed','split']+(['attribute','group'] if 'attribute' in pairs else [])
        for _,row in pairs.iterrows():
            selected = source
            for key in keys:
                selected = selected.loc[selected[key].eq(row[key])]
            ref, current = selected.loc[selected.az.eq(0)].iloc[0],selected.loc[selected.az.eq(10)].iloc[0]
            for key in [c for c in pairs if c.endswith('_change_pp')]:
                metric = key.removesuffix('_change_pp')
                np.testing.assert_allclose(row[key],100*(current[metric]-ref[metric]),atol=1e-10,equal_nan=True)
                counts['paired_statistics'] += 1
    result = dict(reference_fits_checked=12,checks=counts,all_original_labels_preserved=True,
        fixed_disjoint_reference_fit_holdout=True,original_reference_only=True,
        frozen_pilot_implementation_reused=True,seed42_trajectory_prefixes_match_pilot=True,
        private_MLP_runs=0,private_training_releases=0,development_or_test_used=False)
    json_write(ROOT/config['output_dir']/'validation.json',result)
    print(json.dumps(result,indent=2),flush=True)
