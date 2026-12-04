"""Independently reconstruct public COMPAS LFR maps, counts and comparisons."""
import argparse
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.controlled_data import digest, json_write, sha
from src.compas_lfr_pilot import CONFIG, OUT, TARGETS, KS, WEIGHTS, check_protocol, read
from src.race_lfr_reference import Objective
from verify_compas_eo import expected

RATES = ['accuracy', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
FAIRNESS = ['accuracy_gap', 'independence', 'separation', 'sufficiency']


def close(a, b):
    np.testing.assert_allclose(a, b, atol=2e-10, rtol=2e-8, equal_nan=True)


def map_independently(packed, x, k):
    w, prototypes = packed[:k], packed[k:].reshape(k, x.shape[1])
    distances = np.sqrt(((x[:, None, :]-prototypes[None, :, :])**2).sum(axis=2))
    z = -distances
    m = np.exp(z-z.max(axis=1, keepdims=True))
    m /= m.sum(axis=1, keepdims=True)
    return m, m@prototypes, np.clip(m@w, np.finfo(float).eps, 1-np.finfo(float).eps)


def gap(block, field):
    values = block[field].to_numpy(dtype=float)
    return float(values.max()-values.min()) if len(values) and np.isfinite(values).all() else np.nan


def manual_gaps(block):
    return dict(accuracy_gap=gap(block, 'accuracy'), independence=gap(block, 'selection_rate'),
        separation=np.maximum(gap(block, 'tpr'), gap(block, 'fpr')),
        sufficiency=np.maximum(gap(block, 'ppv'), gap(block, 'npv')))


def verify(prior_snapshot=None, reports=False):
    config = read(CONFIG)
    protocol = check_protocol(config)
    cache = ROOT/'data/compas/processed'
    x = np.load(cache/'X_reference.npy', allow_pickle=False).astype(float)
    meta = pd.read_csv(cache/'metadata_reference.csv')
    fit, holdout = train_test_split(np.arange(len(meta)), test_size=.2, random_state=285,
        stratify=meta.sex.astype(str)+'|'+meta.Y.astype(str))
    common = dict(reference_fit=np.sort(fit), reference_holdout=np.sort(holdout))
    assert len(fit) == 493 and len(holdout) == 124 and not set(fit)&set(holdout)
    assert digest(meta.iloc[np.sort(fit)].row_id.tolist()) == protocol['reference_identity']['fit_row_ids_sha256']
    assert digest(meta.iloc[np.sort(holdout)].row_id.tolist()) == protocol['reference_identity']['holdout_row_ids_sha256']
    support = pd.read_csv(OUT/'reference_support.csv')
    for row in support.itertuples(index=False):
        y = meta.iloc[common[row.split]].loc[lambda m: m[row.attribute].eq(row.group), 'Y']
        assert (row.n, row.positives, row.negatives) == (len(y), int(y.sum()), int(y.eq(0).sum()))
        assert row.low_actual_class_support == (min(int(y.sum()), int(y.eq(0).sum())) < 30)
    states, records, group_records, member_records = [], [], [], []
    counts = dict(parameter_maps=0, scores=0, group_confusions=0, memberships=0, objective_components=0,
        warm_starts=0, quality_checks=0, paired_values=0, aggregate_values=0, report_values=0)
    sexes = ['Female', 'Male']
    races = ['African-American', 'Asian', 'Caucasian', 'Hispanic', 'Native American', 'Other']
    for target, labels in TARGETS.items():
        populations = {**{name+'_all': idx for name, idx in common.items()},
            **{name+'_target': idx[meta.iloc[idx][target].isin(labels).to_numpy()] for name, idx in common.items()}}
        fitting = populations['reference_fit_target']
        codes = np.where(meta.iloc[fitting][target].to_numpy() == labels[0], 1, 2)
        prior = meta.iloc[fitting].Y.mean()
        yh = meta.iloc[populations['reference_holdout_target']].Y.to_numpy()
        constant_bce = float(-(yh*np.log(prior)+(1-yh)*np.log1p(-prior)).mean())
        for k in KS:
            for weight in WEIGHTS:
                folder = OUT/'runs'/target/f'k_{k}'/f'az_{weight:g}'
                state = read(folder/'summary.json')
                identity = dict(target=target, k=k, weight=weight, source_seed=42)
                assert all(state[name] == value for name, value in identity.items())
                assert state['new_private_training_releases'] == 0 and not state['MLP_training']
                assert not state['development_calibration_or_test_evaluated'] and not state['full_reference_refit']
                with np.load(folder/'parameters.npz', allow_pickle=False) as saved:
                    assert saved['prototypes'].shape == (k, 15) and saved['weights'].shape == (k,)
                    packed = np.r_[saved['weights'], saved['prototypes'].ravel()]
                assert np.isfinite(packed).all() and ((packed[:k] >= 0) & (packed[:k] <= 1)).all()
                control = OUT/'runs'/target/f'k_{k}'/'az_0/parameters.npz'
                if weight == 0:
                    initial = np.random.RandomState(42).uniform(size=k+k*15)
                    assert state['initialization'] == dict(kind='uniform_seed42')
                else:
                    with np.load(control, allow_pickle=False) as saved:
                        initial = np.r_[saved['weights'], saved['prototypes'].ravel()]
                    assert state['initialization'] == dict(kind='matched_weight0', parameters_sha256=sha(control))
                    counts['warm_starts'] += 1
                assert digest(initial.tolist()) == state['initial_parameters_sha256']
                history = pd.read_csv(folder/'optimization_history.csv')
                assert history.iteration.tolist() == list(range(len(history)))
                close(history.objective.iloc[0], state['initial_objective'])
                close(history.objective.iloc[-1], state['final_objective'])
                objective = Objective(x[fitting], meta.iloc[fitting].Y.to_numpy(dtype=float), codes, k, .01, 1., weight, groups=[1, 2])
                final, gradient = objective(packed)
                close(final, state['final_objective'])
                initial_objective, _ = objective(initial)
                close(initial_objective, state['initial_objective'])
                projected = gradient.copy()
                projected[:k][((packed[:k] <= 1e-10) & (projected[:k] > 0)) | ((packed[:k] >= 1-1e-10) & (projected[:k] < 0))] = 0
                close(np.abs(projected).max(), state['projected_gradient_inf'])
                assert state['gradient_tolerance_met'] == (np.abs(projected).max() <= 1e-5)
                counts['parameter_maps'] += 1
                metrics = pd.read_csv(folder/'metrics.csv').set_index('split')
                groups = pd.read_csv(folder/'group_metrics.csv')
                members = pd.read_csv(folder/'membership.csv')
                manual_rows = {}
                for split, indices in populations.items():
                    subset = meta.iloc[indices]
                    membership, reconstructed, score = map_independently(packed, x[indices], k)
                    pred, y = (score >= .5).astype(int), subset.Y.to_numpy()
                    saved = pd.read_csv(folder/f'{split}_predictions.csv')
                    pd.testing.assert_frame_equal(saved[meta.columns], subset.reset_index(drop=True), check_dtype=False)
                    close(saved.score, score)
                    np.testing.assert_array_equal(saved.prediction, pred)
                    counts['scores'] += len(y)
                    overall = expected(y, pred)
                    overall.update(roc_auc=roc_auc_score(y, score), average_precision=average_precision_score(y, score),
                        overall_bce=float(-(y*np.log(score)+(1-y)*np.log1p(-score)).mean()), score_std=float(score.std()),
                        variance_ratio=float(reconstructed.var(axis=0).sum()/x[indices].var(axis=0).sum()),
                        reconstruction_mse=float(((reconstructed-x[indices])**2).mean()))
                    calculated_groups = []
                    partitions = [('sex', [(g, subset.sex.eq(g).to_numpy()) for g in sexes]),
                        ('race', [(g, subset.race.eq(g).to_numpy()) for g in races]),
                        ('race_sex', [(r+' | '+s, (subset.race.eq(r)&subset.sex.eq(s)).to_numpy()) for r, s in product(races, sexes)])]
                    for attribute, masks in partitions:
                        for group, mask in masks:
                            gm = expected(y[mask], pred[mask])
                            gm['min_conditional_count'] = min(gm['actual_positives'], gm['actual_negatives'], gm['expected_predicted_positives'], gm['expected_predicted_negatives'])
                            actual = groups.loc[groups.split.eq(split) & groups.attribute.eq(attribute) & groups.group.eq(group)].iloc[0]
                            for name in ['n', 'tp', 'tn', 'fp', 'fn', 'accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv', 'min_conditional_count', 'actual_positives', 'actual_negatives']:
                                close(actual[name], gm[name])
                            assert actual.low_denominator == (gm['min_conditional_count'] < 30)
                            calculated_groups.append(dict(attribute=attribute, group=group, **gm))
                            counts['group_confusions'] += 1
                    block = pd.DataFrame(calculated_groups)
                    for scope in ['sex', 'race', 'race_sex', 'race_headline']:
                        part = block.loc[block.attribute.eq('race' if scope == 'race_headline' else scope)]
                        if scope == 'race_headline':
                            part = part.loc[part.group.isin(['African-American', 'Caucasian'])]
                        for name, value in manual_gaps(part).items():
                            overall[scope+'_'+name] = value
                    for name, value in overall.items():
                        if name in metrics.columns:
                            close(metrics.loc[split, name], value)
                    mask = subset[target].isin(labels).to_numpy()
                    group_vector = subset[target].to_numpy()[mask]
                    ly = float(-(y[mask]*np.log(score[mask])+(1-y[mask])*np.log1p(-score[mask])).mean())
                    lx = sum(float(((reconstructed[mask][group_vector == label]-x[indices][mask][group_vector == label])**2).mean()) for label in labels)
                    delta = membership[mask][group_vector == labels[0]].mean(axis=0)-membership[mask][group_vector == labels[1]].mean(axis=0)
                    lz = float(np.abs(delta).mean())
                    for name, value in dict(objective=.01*lx+ly+weight*lz, reconstruction_loss=lx,
                            prediction_bce=ly, fairness_loss=lz, mean_pair_membership_tv=.5*np.abs(delta).sum(),
                            max_pair_membership_tv=.5*np.abs(delta).sum()).items():
                        close(metrics.loc[split, name], value)
                        counts['objective_components'] += 1
                    for row in members.loc[members.split.eq(split)].itertuples(index=False):
                        mask = subset[row.attribute].eq(row.group).to_numpy()
                        assert row.n == int(mask.sum())
                        close(row.mean_membership, membership[mask, row.prototype].mean() if mask.any() else np.nan)
                        counts['memberships'] += 1
                    manual_rows[split] = overall
                checks = dict(optimizer_success=state['optimizer_success'],
                    no_optimizer_cap=not (state['iteration_cap_reached'] or state['function_cap_reached']),
                    holdout_auc_above_chance=manual_rows['reference_holdout_target']['roc_auc'] > .5,
                    holdout_bce_beats_fit_constant=manual_rows['reference_holdout_target']['overall_bce'] < constant_bce)
                for label, split in [('fit', 'reference_fit_target'), ('holdout', 'reference_holdout_target')]:
                    row = manual_rows[split]
                    checks[label+'_noncollapsed_decisions'] = .01 <= row['selection_rate'] <= .99
                    checks[label+'_informative_scores'] = row['score_std'] >= .0001
                    checks[label+'_noncollapsed_features'] = row['variance_ratio'] >= .01
                if weight == 0:
                    checks['control_gradient_tolerance'] = state['gradient_tolerance_met']
                checks = {name: bool(value) for name, value in checks.items()}
                assert checks == state['quality_checks'] and state['quality_passed'] == all(checks.values())
                counts['quality_checks'] += len(checks)
                close(constant_bce, state['constant_holdout_bce'])
                states.append(state)
                records.append(metrics.reset_index().assign(**identity))
                group_records.append(groups.assign(**identity))
                member_records.append(members.assign(**identity))
    for name, blocks in [('metrics.csv', records), ('group_metrics.csv', group_records), ('membership.csv', member_records)]:
        source, saved = pd.concat(blocks, ignore_index=True), pd.read_csv(OUT/'aggregate'/name)
        pd.testing.assert_frame_equal(source, saved, check_dtype=False, atol=2e-10, rtol=2e-8)
        counts['aggregate_values'] += source.shape[0]*source.shape[1]
    for name, blocks in [('paired_changes.csv', records), ('paired_group_changes.csv', group_records)]:
        source, saved = pd.concat(blocks, ignore_index=True), pd.read_csv(OUT/'aggregate'/name)
        for _, row in saved.iterrows():
            keys = ['target', 'k', 'source_seed', 'split']+(['attribute', 'group'] if 'attribute' in source else [])
            mask = np.ones(len(source), dtype=bool)
            for key in keys:
                mask &= source[key].eq(row[key]).to_numpy()
            treated, control = source.loc[mask & source.weight.eq(row.weight)], source.loc[mask & source.weight.eq(0)]
            assert len(treated) == len(control) == 1
            for field in saved.columns:
                if field.endswith('_change_pp'):
                    base = field[:-len('_change_pp')]
                    close(row[field], 100*(treated.iloc[0][base]-control.iloc[0][base]))
                    counts['paired_values'] += 1
    privacy = read(OUT/'aggregate/privacy_accounting.json')
    assert privacy['unchanged_composition'] == protocol['prior_privacy_composition']
    assert privacy['new_private_training_releases'] == 0
    if reports:
        table = pd.read_csv(OUT/'report_assets/pilot_summary.csv')
        allmetrics = pd.concat(records, ignore_index=True)
        for _, row in table.iterrows():
            source = allmetrics.loc[allmetrics.target.eq(row.target) & allmetrics.k.eq(row.k) & allmetrics.weight.eq(row.weight)
                & allmetrics.split.eq('reference_holdout_'+row.population)].iloc[0]
            for field in RATES:
                close(row[field+'_pct'], 100*source[field])
                counts['report_values'] += 1
            for scope in ['sex', 'race_headline']:
                for field in FAIRNESS:
                    close(row[scope+'_'+field+'_pp'], 100*source[scope+'_'+field])
                    counts['report_values'] += 1
            for destination, origin in [('auc', 'roc_auc'), ('bce', 'overall_bce'), ('score_std', 'score_std'), ('variance_ratio', 'variance_ratio'), ('n', 'n')]:
                close(row[destination], source[origin])
                counts['report_values'] += 1
        absolute = pd.read_csv(OUT/'report_assets/absolute_group_rates.csv')
        original_groups = pd.concat(group_records, ignore_index=True)
        selected = original_groups.loc[original_groups.split.eq('reference_holdout_all')].reset_index(drop=True)
        pd.testing.assert_frame_equal(absolute[selected.columns], selected, check_dtype=False)
        for field in RATES:
            close(absolute[field+'_pct'], 100*selected[field])
            counts['report_values'] += len(selected)
        provenance = read(OUT/'report_assets/provenance.json')
        for name, checksum in provenance['output_sha256'].items():
            assert sha(OUT/'report_assets'/name) == checksum
    old = read(ROOT/prior_snapshot) if prior_snapshot else {}
    for name, checksum in old.items():
        assert sha(ROOT/name) == checksum, f'Older result changed: {name}'
    result = dict(passed=True, **counts, public_fits=12, quality_passed=sum(s['quality_passed'] for s in states),
        prior_artifacts_unchanged=len(old), new_private_training_releases=0, MLP_training=False,
        development_calibration_or_test_evaluated=False, reports_checked=reports)
    json_write(OUT/('delivery_validation.json' if reports else 'validation.json'), result)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    from restore_compas_protocol_config import main as restore_config
    restore_config()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prior-snapshot')
    parser.add_argument('--reports', action='store_true')
    args = parser.parse_args()
    verify(args.prior_snapshot, args.reports)
