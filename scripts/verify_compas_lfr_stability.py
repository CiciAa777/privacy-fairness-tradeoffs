"""Independent public LFR map/count/quality/paired/three-seed-SD audit."""
import argparse
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.controlled_data import digest, json_write, sha
from src.compas_lfr_pilot import read, load_reference
from src.compas_lfr_stability import CONFIG, OUT, KS, SEEDS, WEIGHTS, METRICS, RATES, check_protocol, cell_folder
from src.race_lfr_reference import Objective
from verify_compas_lfr_pilot import close, map_independently, manual_gaps
from verify_compas_eo import expected


def audit_statistics(source, saved, keys, fields):
    checks = 0
    assert not source.duplicated(keys+['source_seed']).any()
    expected_rows = 0
    for key, block in source.groupby(keys, dropna=False):
        assert set(block.source_seed) == {42, 123, 285} and len(block) == 3
        if not isinstance(key, tuple):
            key = (key,)
        selected = saved
        for name, value in zip(keys, key):
            selected = selected.loc[selected[name].isna() if pd.isna(value) else selected[name].eq(value)]
        assert set(selected.metric) == set(fields) and len(selected) == len(fields)
        for field in fields:
            row = selected.loc[selected.metric.eq(field)].iloc[0]
            values = block[field].to_numpy(dtype=float)
            valid = values[np.isfinite(values)]
            mean = valid.sum()/len(valid) if len(valid) else np.nan
            sd = np.sqrt(np.sum((valid-mean)**2)/(len(valid)-1)) if len(valid) > 1 else np.nan
            close(row['mean'], mean)
            close(row['std'], sd)
            assert row.valid_initializations == len(valid) and row.completed_initializations == 3
            checks += 4
        expected_rows += len(fields)
    assert len(saved) == expected_rows
    return checks


def verify(prior_snapshot=None, reports=False):
    config = read(CONFIG)
    frozen = check_protocol(config)
    base = frozen['parent_config']
    x, meta, common, identity = load_reference(base)
    assert identity == frozen['reference_identity']
    records, group_records, membership_records, states = [], [], [], []
    counts = dict(parameter_maps=0, scores=0, group_confusions=0, memberships=0,
        objective_components=0, warm_starts=0, quality_checks=0, paired_values=0,
        statistics_checks=0, aggregate_values=0, report_values=0)
    for target, k in KS.items():
        labels = base['targets'][target]
        populations = {**{name+'_all': idx for name, idx in common.items()},
            **{name+'_target': idx[meta.iloc[idx][target].isin(labels).to_numpy()] for name, idx in common.items()}}
        fit, holdout = populations['reference_fit_target'], populations['reference_holdout_target']
        prior = meta.iloc[fit].Y.mean()
        yh = meta.iloc[holdout].Y.to_numpy()
        constant_bce = float(-(yh*np.log(prior)+(1-yh)*np.log1p(-prior)).mean())
        for seed in SEEDS:
            for weight in WEIGHTS:
                folder = cell_folder(target, seed, weight)
                state = read(folder/'summary.json')
                identity = dict(target=target, k=k, source_seed=seed, weight=weight)
                assert all(state[key] == value for key, value in identity.items())
                assert state['completed'] and state['new_private_training_releases'] == 0
                assert not state['MLP_training'] and not state['full_reference_refit']
                assert not state['development_calibration_or_test_evaluated']
                for name, checksum in state['output_sha256'].items():
                    assert sha(folder/name) == checksum
                with np.load(folder/'parameters.npz', allow_pickle=False) as saved:
                    assert saved['prototypes'].shape == (k, 15)
                    packed = np.r_[saved['weights'], saved['prototypes'].ravel()]
                assert np.isfinite(packed).all() and ((packed[:k] >= 0) & (packed[:k] <= 1)).all()
                control = cell_folder(target, seed, 0.)/'parameters.npz'
                if weight == 0:
                    initial = np.random.RandomState(seed).uniform(size=16*k)
                    origin = dict(kind=f'uniform_seed{seed}')
                else:
                    with np.load(control, allow_pickle=False) as saved:
                        initial = np.r_[saved['weights'], saved['prototypes'].ravel()]
                    origin = dict(kind='matched_weight0', parameters_sha256=sha(control))
                    counts['warm_starts'] += 1
                assert origin == state['initialization'] and digest(initial.tolist()) == state['initial_parameters_sha256']
                signature = dict(protocol_sha256=sha(ROOT/'results/compas_lfr_pilot/protocol.json') if seed == 42 else sha(OUT/'protocol.json'),
                    target=target, k=k, weight=weight, initialization=origin)
                if seed != 42:
                    signature['source_seed'] = seed
                assert digest(signature) == state['run_signature']
                codes = np.where(meta.iloc[fit][target].to_numpy() == labels[0], 1, 2)
                objective = Objective(x[fit], meta.iloc[fit].Y.to_numpy(dtype=float), codes, k, .01, 1., weight, groups=[1, 2])
                value, gradient = objective(packed)
                close(value, state['final_objective'])
                initial_value, _ = objective(initial)
                close(initial_value, state['initial_objective'])
                projected = gradient.copy()
                projected[:k][((packed[:k] <= 1e-10)&(projected[:k] > 0)) | ((packed[:k] >= 1-1e-10)&(projected[:k] < 0))] = 0
                close(np.abs(projected).max(), state['projected_gradient_inf'])
                assert state['gradient_tolerance_met'] == (np.abs(projected).max() <= 1e-5)
                history = pd.read_csv(folder/'optimization_history.csv')
                close(history.objective.iloc[0], state['initial_objective'])
                close(history.objective.iloc[-1], state['final_objective'])
                assert history.iteration.tolist() == list(range(len(history)))
                counts['parameter_maps'] += 1
                metrics = pd.read_csv(folder/'metrics.csv').set_index('split')
                groups, members = pd.read_csv(folder/'group_metrics.csv'), pd.read_csv(folder/'membership.csv')
                actual_rows = {}
                for split, indices in populations.items():
                    subset, features = meta.iloc[indices], x[indices]
                    membership, reconstructed, score = map_independently(packed, features, k)
                    y, pred = subset.Y.to_numpy(), (score >= .5).astype(int)
                    predictions = pd.read_csv(folder/f'{split}_predictions.csv')
                    pd.testing.assert_frame_equal(predictions[meta.columns], subset.reset_index(drop=True), check_dtype=False)
                    close(predictions.score, score)
                    np.testing.assert_array_equal(predictions.prediction, pred)
                    counts['scores'] += len(y)
                    overall = expected(y, pred)
                    overall.update(roc_auc=roc_auc_score(y, score), average_precision=average_precision_score(y, score),
                        overall_bce=float(-(y*np.log(score)+(1-y)*np.log1p(-score)).mean()), score_std=float(score.std()),
                        variance_ratio=float(reconstructed.var(axis=0).sum()/features.var(axis=0).sum()),
                        reconstruction_mse=float(((reconstructed-features)**2).mean()))
                    sexes = ['Female', 'Male']
                    races = ['African-American', 'Asian', 'Caucasian', 'Hispanic', 'Native American', 'Other']
                    partitions = [('sex', [(g, subset.sex.eq(g).to_numpy()) for g in sexes]),
                        ('race', [(g, subset.race.eq(g).to_numpy()) for g in races]),
                        ('race_sex', [(r+' | '+s, (subset.race.eq(r)&subset.sex.eq(s)).to_numpy()) for r, s in product(races, sexes)])]
                    manual_groups = []
                    for attribute, masks in partitions:
                        for group, mask in masks:
                            gm = expected(y[mask], pred[mask])
                            gm['min_conditional_count'] = min(gm['actual_positives'], gm['actual_negatives'], gm['expected_predicted_positives'], gm['expected_predicted_negatives'])
                            actual = groups.loc[groups.split.eq(split) & groups.attribute.eq(attribute) & groups.group.eq(group)].iloc[0]
                            for field in RATES+['n', 'tp', 'tn', 'fp', 'fn', 'min_conditional_count', 'actual_positives', 'actual_negatives']:
                                close(actual[field], gm[field])
                            assert actual.low_denominator == (gm['min_conditional_count'] < 30)
                            manual_groups.append(dict(attribute=attribute, group=group, **gm))
                            counts['group_confusions'] += 1
                    block = pd.DataFrame(manual_groups)
                    for scope in ['sex', 'race_headline']:
                        part = block.loc[block.attribute.eq('sex' if scope == 'sex' else 'race')]
                        if scope == 'race_headline':
                            part = part.loc[part.group.isin(['African-American', 'Caucasian'])]
                        for field, value in manual_gaps(part).items():
                            overall[scope+'_'+field] = value
                    for field in METRICS:
                        close(metrics.loc[split, field], overall[field])
                    chosen = subset[target].isin(labels).to_numpy()
                    native = subset[target].to_numpy()[chosen]
                    lx = sum(float(((reconstructed[chosen][native == label]-features[chosen][native == label])**2).mean()) for label in labels)
                    ly = float(-(y[chosen]*np.log(score[chosen])+(1-y[chosen])*np.log1p(-score[chosen])).mean())
                    delta = membership[chosen][native == labels[0]].mean(axis=0)-membership[chosen][native == labels[1]].mean(axis=0)
                    lz = np.abs(delta).mean()
                    for field, value in dict(objective=.01*lx+ly+weight*lz, reconstruction_loss=lx, prediction_bce=ly,
                            fairness_loss=lz, mean_pair_membership_tv=.5*np.abs(delta).sum(), max_pair_membership_tv=.5*np.abs(delta).sum()).items():
                        close(metrics.loc[split, field], value)
                        counts['objective_components'] += 1
                    for row in members.loc[members.split.eq(split)].itertuples(index=False):
                        mask = subset[row.attribute].eq(row.group).to_numpy()
                        assert row.n == int(mask.sum())
                        close(row.mean_membership, membership[mask, row.prototype].mean() if mask.any() else np.nan)
                        counts['memberships'] += 1
                    actual_rows[split] = overall
                checks = dict(optimizer_success=state['optimizer_success'],
                    no_optimizer_cap=not (state['iteration_cap_reached'] or state['function_cap_reached']),
                    holdout_auc_above_chance=actual_rows['reference_holdout_target']['roc_auc'] > .5,
                    holdout_bce_beats_fit_constant=actual_rows['reference_holdout_target']['overall_bce'] < constant_bce)
                for label, split in [('fit', 'reference_fit_target'), ('holdout', 'reference_holdout_target')]:
                    row = actual_rows[split]
                    checks[label+'_noncollapsed_decisions'] = .01 <= row['selection_rate'] <= .99
                    checks[label+'_informative_scores'] = row['score_std'] >= .0001
                    checks[label+'_noncollapsed_features'] = row['variance_ratio'] >= .01
                if weight == 0:
                    checks['control_gradient_tolerance'] = state['gradient_tolerance_met']
                checks = {name: bool(value) for name, value in checks.items()}
                assert checks == state['quality_checks'] and state['quality_passed'] == all(checks.values())
                counts['quality_checks'] += len(checks)
                states.append(state)
                records.append(metrics.reset_index().assign(**identity))
                group_records.append(groups.assign(**identity))
                membership_records.append(members.assign(**identity))
    for filename, blocks in [('seed_metrics.csv', records), ('group_seed_metrics.csv', group_records), ('membership.csv', membership_records)]:
        source, saved = pd.concat(blocks, ignore_index=True), pd.read_csv(OUT/'aggregate'/filename)
        pd.testing.assert_frame_equal(source, saved, check_dtype=False, atol=2e-10, rtol=2e-8)
        counts['aggregate_values'] += source.shape[0]*source.shape[1]
    for blocks, fields, stem, extra in [(records, METRICS, 'paired_changes', []), (group_records, RATES, 'paired_group_changes', ['attribute', 'group'])]:
        source = pd.concat(blocks, ignore_index=True)
        keys = ['target', 'k', 'weight', 'split']+extra
        saved = pd.read_csv(OUT/'aggregate'/('metrics_mean_std.csv' if not extra else 'group_mean_std.csv'))
        counts['statistics_checks'] += audit_statistics(source, saved, keys, fields)
        pairs = pd.read_csv(OUT/'aggregate'/(stem+'_seed.csv'))
        pair_fields = [field for field in pairs if field.endswith('_change_pp')]
        for _, row in pairs.iterrows():
            mask = np.ones(len(source), dtype=bool)
            for field in ['target', 'k', 'source_seed', 'split']+extra:
                mask &= source[field].eq(row[field]).to_numpy()
            treated, control = source.loc[mask & source.weight.eq(1)], source.loc[mask & source.weight.eq(0)]
            assert len(treated) == len(control) == 1
            for field in pair_fields:
                name = field[:-len('_change_pp')]
                close(row[field], 100*(treated.iloc[0][name]-control.iloc[0][name]))
                counts['paired_values'] += 1
        counts['statistics_checks'] += audit_statistics(pairs, pd.read_csv(OUT/'aggregate'/(stem+'_mean_std.csv')), keys, pair_fields)
    privacy = read(OUT/'aggregate/privacy_accounting.json')
    assert privacy['unchanged_composition'] == frozen['prior_privacy_composition'] and privacy['new_private_training_releases'] == 0
    if reports:
        compact = pd.read_csv(OUT/'report_assets/stability_summary.csv')
        source = pd.concat(records, ignore_index=True)
        for _, row in compact.iterrows():
            block = source.loc[source.target.eq(row.target) & source.weight.eq(row.weight) & source.split.eq('reference_holdout_'+row.population)]
            assert len(block) == 3 and set(block.source_seed) == {42, 123, 285} and set(block['n']) == {row.n}
            for field in METRICS:
                values = block[field].to_numpy(dtype=float)
                values = values[np.isfinite(values)]
                factor = 100 if field in RATES or field.startswith(('sex_', 'race_headline_')) else 1
                close(row[field+'_mean'], factor*values.mean() if len(values) else np.nan)
                close(row[field+'_sd'], factor*values.std(ddof=1) if len(values) > 1 else np.nan)
                assert row[field+'_valid'] == len(values)
                counts['report_values'] += 3
            assert row.quality_passed == sum(s['quality_passed'] for s in states if s['target'] == row.target and s['weight'] == row.weight)
        allgroups = pd.concat(group_records, ignore_index=True)
        groupseed = pd.read_csv(OUT/'report_assets/absolute_group_seed_rates.csv')
        pd.testing.assert_frame_equal(groupseed, allgroups.loc[allgroups.split.eq('reference_holdout_all')].reset_index(drop=True), check_dtype=False)
        gm = pd.read_csv(OUT/'report_assets/absolute_group_rates_mean_std.csv')
        counts['report_values'] += audit_statistics(groupseed, gm, ['target', 'k', 'weight', 'split', 'attribute', 'group'], RATES)
        for name, checksum in read(OUT/'report_assets/provenance.json')['output_sha256'].items():
            assert sha(OUT/'report_assets'/name) == checksum
    old = read(ROOT/prior_snapshot) if prior_snapshot else {}
    for name, checksum in old.items():
        assert sha(ROOT/name) == checksum, f'Preceding result changed: {name}'
    output = dict(passed=True, **counts, new_public_fits=8, reused_public_fits=4, combined_public_fits=12,
        quality_passed=sum(s['quality_passed'] for s in states), prior_artifacts_unchanged=len(old),
        new_private_training_releases=0, MLP_training=False, full_reference_refitting=False,
        development_calibration_or_test_evaluated=False, reports_checked=reports)
    json_write(OUT/('delivery_validation.json' if reports else 'validation.json'), output)
    print(json.dumps(output, indent=2), flush=True)


if __name__ == '__main__':
    from restore_compas_protocol_config import main as restore_config
    restore_config()
    import torch
    torch.set_num_threads(4)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prior-snapshot')
    parser.add_argument('--reports', action='store_true')
    args = parser.parse_args()
    verify(args.prior_snapshot, args.reports)
