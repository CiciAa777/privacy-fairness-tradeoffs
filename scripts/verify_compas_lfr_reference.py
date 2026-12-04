"""Independent full-reference LFR reconstruction, quality and delivery audit."""
import argparse
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.controlled_data import digest, json_write, sha
from src.compas_lfr_pilot import read, load_reference
from src.compas_lfr_reference import CONFIG, OUT, KS, WEIGHTS, check_protocol, folder
from src.race_lfr_reference import Objective
from verify_compas_lfr_pilot import close, map_independently, manual_gaps
from verify_compas_eo import expected

RATES = ['accuracy', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
FAIRNESS = ['accuracy_gap', 'independence', 'separation', 'sufficiency']


def verify(prior_snapshot=None, reports=False):
    frozen = check_protocol(read(CONFIG))
    base = frozen['inherited_pilot_config']
    x, meta, _, identity = load_reference(base)
    assert identity == frozen['reference_identity'] and len(x) == 617
    assert digest(meta.row_id.tolist()) == frozen['full_reference_row_ids_sha256']
    counts = dict(parameter_maps=0, scores=0, group_confusions=0, memberships=0,
        objective_components=0, quality_checks=0, paired_values=0, aggregate_values=0, report_values=0)
    records, group_records, member_records = [], [], []
    states = []
    for target, k in KS.items():
        labels = base['targets'][target]
        selected = np.flatnonzero(meta[target].isin(labels).to_numpy())
        assert len(selected) == (617 if target == 'sex' else 528)
        assert digest(meta.iloc[selected].row_id.tolist()) == frozen['full_target_row_ids_sha256'][target]
        y = meta.iloc[selected].Y.to_numpy()
        prevalence = float(y.mean())
        constant_bce = float(-prevalence*np.log(prevalence)-(1-prevalence)*np.log1p(-prevalence))
        codes = np.where(meta.iloc[selected][target].to_numpy() == labels[0], 1, 2)
        populations = dict(full_reference_all=np.arange(617), full_reference_target=selected)
        for weight in WEIGHTS:
            path = folder(target, weight)
            state = read(path/'summary.json')
            assert state['completed'] and state['quality_passed'] and state['only_reference_loaded']
            assert state['fit_n'] == len(selected) and state['all_reference_n'] == 617
            assert state['new_private_training_releases'] == 0 and not state['MLP_training']
            assert not state['development_calibration_or_test_evaluated'] and state['fitting_metrics_are_in_sample']
            assert state['reference_row_ids_sha256'] == frozen['full_reference_row_ids_sha256']
            assert state['target_row_ids_sha256'] == frozen['full_target_row_ids_sha256'][target]
            assert state['reference_identity'] == identity
            for name, checksum in state['output_sha256'].items():
                assert sha(path/name) == checksum
            with np.load(path/'parameters.npz', allow_pickle=False) as saved:
                assert saved['prototypes'].shape == (k, 15) and saved['weights'].shape == (k,)
                packed = np.r_[saved['weights'], saved['prototypes'].ravel()]
            if weight == 0:
                initial = np.random.RandomState(42).uniform(size=16*k)
                origin = dict(kind='uniform_seed42_full_reference')
            else:
                control = folder(target, 0.)/'parameters.npz'
                with np.load(control, allow_pickle=False) as saved:
                    initial = np.r_[saved['weights'], saved['prototypes'].ravel()]
                origin = dict(kind='matched_full_reference_weight0', parameters_sha256=sha(control))
            assert origin == state['initialization'] and digest(initial.tolist()) == state['initial_parameters_sha256']
            signature = dict(protocol_sha256=sha(OUT/'protocol.json'), target=target, k=k,
                weight=weight, source_seed=42, initialization=origin)
            assert digest(signature) == state['run_signature']
            objective = Objective(x[selected], y.astype(float), codes, k, .01, 1., weight, groups=[1, 2])
            value, gradient = objective(packed)
            close(value, state['final_objective'])
            close(objective(initial)[0], state['initial_objective'])
            projected = gradient.copy()
            projected[:k][((packed[:k] <= 1e-10)&(projected[:k] > 0)) | ((packed[:k] >= 1-1e-10)&(projected[:k] < 0))] = 0
            close(np.abs(projected).max(), state['projected_gradient_inf'])
            assert state['gradient_tolerance_met'] == (np.abs(projected).max() <= 1e-5)
            history = pd.read_csv(path/'optimization_history.csv')
            close(history.objective.iloc[0], state['initial_objective'])
            close(history.objective.iloc[-1], state['final_objective'])
            assert history.iteration.tolist() == list(range(len(history)))
            close(constant_bce, state['constant_reference_bce'])
            metrics = pd.read_csv(path/'metrics.csv').set_index('split')
            groups, members = pd.read_csv(path/'group_metrics.csv'), pd.read_csv(path/'membership.csv')
            manual_rows = {}
            for split, indices in populations.items():
                subset, features = meta.iloc[indices], x[indices]
                membership, reconstructed, score = map_independently(packed, features, k)
                assert reconstructed.shape == features.shape and np.isfinite(reconstructed).all()
                actual_y, pred = subset.Y.to_numpy(), (score >= .5).astype(int)
                predictions = pd.read_csv(path/f'{split}_predictions.csv')
                pd.testing.assert_frame_equal(predictions[meta.columns], subset.reset_index(drop=True), check_dtype=False)
                close(predictions.score, score)
                np.testing.assert_array_equal(predictions.prediction, pred)
                counts['scores'] += len(indices)
                overall = expected(actual_y, pred)
                overall.update(roc_auc=roc_auc_score(actual_y, score),
                    overall_bce=float(-(actual_y*np.log(score)+(1-actual_y)*np.log1p(-score)).mean()),
                    score_std=float(score.std()), variance_ratio=float(reconstructed.var(axis=0).sum()/features.var(axis=0).sum()),
                    reconstruction_mse=float(((reconstructed-features)**2).mean()))
                sexes = ['Female', 'Male']
                races = ['African-American', 'Asian', 'Caucasian', 'Hispanic', 'Native American', 'Other']
                partitions = [('sex', [(g, subset.sex.eq(g).to_numpy()) for g in sexes]),
                    ('race', [(g, subset.race.eq(g).to_numpy()) for g in races]),
                    ('race_sex', [(r+' | '+s, (subset.race.eq(r)&subset.sex.eq(s)).to_numpy()) for r, s in product(races, sexes)])]
                manual_groups = []
                for attribute, masks in partitions:
                    for group, mask in masks:
                        gm = expected(actual_y[mask], pred[mask])
                        gm['min_conditional_count'] = min(gm['actual_positives'], gm['actual_negatives'], gm['expected_predicted_positives'], gm['expected_predicted_negatives'])
                        actual = groups.loc[groups.split.eq(split) & groups.attribute.eq(attribute) & groups.group.eq(group)].iloc[0]
                        for field in ['n', 'tp', 'tn', 'fp', 'fn', 'balanced_accuracy', 'positive_rate', 'min_conditional_count', 'actual_positives', 'actual_negatives']+RATES:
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
                for field, value in overall.items():
                    if field in metrics:
                        close(metrics.loc[split, field], value)
                chosen = subset[target].isin(labels).to_numpy()
                native = subset[target].to_numpy()[chosen]
                lx = sum(float(((reconstructed[chosen][native == label]-features[chosen][native == label])**2).mean()) for label in labels)
                ly = float(-(actual_y[chosen]*np.log(score[chosen])+(1-actual_y[chosen])*np.log1p(-score[chosen])).mean())
                delta = membership[chosen][native == labels[0]].mean(axis=0)-membership[chosen][native == labels[1]].mean(axis=0)
                lz = float(np.abs(delta).mean())
                for field, value in dict(objective=.01*lx+ly+weight*lz, reconstruction_loss=lx, prediction_bce=ly, fairness_loss=lz,
                        mean_pair_membership_tv=.5*np.abs(delta).sum(), max_pair_membership_tv=.5*np.abs(delta).sum()).items():
                    close(metrics.loc[split, field], value)
                    counts['objective_components'] += 1
                for row in members.loc[members.split.eq(split)].itertuples(index=False):
                    mask = subset[row.attribute].eq(row.group).to_numpy()
                    assert row.n == int(mask.sum())
                    close(row.mean_membership, membership[mask, row.prototype].mean() if mask.any() else np.nan)
                    counts['memberships'] += 1
                manual_rows[split] = overall
            checks = dict(optimizer_success=state['optimizer_success'], no_optimizer_cap=not(state['iteration_cap_reached'] or state['function_cap_reached']),
                target_fit_auc_above_chance=manual_rows['full_reference_target']['roc_auc'] > .5,
                target_fit_bce_beats_constant=manual_rows['full_reference_target']['overall_bce'] < constant_bce)
            for prefix, name in [('target', 'full_reference_target'), ('all_reference', 'full_reference_all')]:
                row = manual_rows[name]
                checks[prefix+'_noncollapsed_decisions'] = .01 <= row['selection_rate'] <= .99
                checks[prefix+'_informative_scores'] = row['score_std'] >= .0001
                checks[prefix+'_noncollapsed_features'] = row['variance_ratio'] >= .01
            if weight == 0:
                checks['control_gradient_tolerance'] = state['gradient_tolerance_met']
            checks = {key: bool(value) for key, value in checks.items()}
            assert checks == state['quality_checks'] and all(checks.values())
            counts['quality_checks'] += len(checks)
            counts['parameter_maps'] += 1
            identity_columns = dict(target=target, k=k, weight=weight, source_seed=42)
            records.append(metrics.reset_index().assign(**identity_columns))
            group_records.append(groups.assign(**identity_columns))
            member_records.append(members.assign(**identity_columns))
            states.append(state)
    gate = read(OUT/'reference_quality.json')
    assert gate['all_passed'] and gate['complete'] and gate['public_fits'] == 4 and not gate['downstream_training_authorized']
    for target in KS:
        for weight in WEIGHTS:
            path = folder(target, weight)
            assert gate['files'][f'{target}/weight{weight:g}'] == dict(summary_sha256=sha(path/'summary.json'), parameters_sha256=sha(path/'parameters.npz'))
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
            treated, control = source.loc[mask & source.weight.eq(1)], source.loc[mask & source.weight.eq(0)]
            assert len(treated) == len(control) == 1
            for field in saved.columns:
                if field.endswith('_change_pp'):
                    name = field[:-len('_change_pp')]
                    close(row[field], 100*(treated.iloc[0][name]-control.iloc[0][name]))
                    counts['paired_values'] += 1
    assert read(OUT/'aggregate/privacy_accounting.json')['unchanged_composition'] == frozen['prior_privacy_composition']
    if reports:
        table = pd.read_csv(OUT/'report_assets/reference_summary.csv')
        source = pd.concat(records, ignore_index=True)
        for _, row in table.iterrows():
            actual = source.loc[source.target.eq(row.target) & source.weight.eq(row.weight) & source.split.eq(row.split)].iloc[0]
            assert row.in_sample and row.quality_passed
            for field in RATES:
                close(row[field+'_pct'], 100*actual[field])
                counts['report_values'] += 1
            for scope in ['sex', 'race_headline']:
                for field in FAIRNESS:
                    close(row[scope+'_'+field+'_pp'], 100*actual[scope+'_'+field])
                    counts['report_values'] += 1
            for name, field in [('auc', 'roc_auc'), ('bce', 'overall_bce'), ('score_std', 'score_std'), ('variance_ratio', 'variance_ratio'), ('n', 'n')]:
                close(row[name], actual[field])
                counts['report_values'] += 1
        group = pd.read_csv(OUT/'report_assets/absolute_group_rates.csv')
        original = pd.concat(group_records, ignore_index=True)
        selected = original.loc[original.split.eq('full_reference_all')].reset_index(drop=True)
        pd.testing.assert_frame_equal(group[selected.columns], selected, check_dtype=False)
        for field in RATES:
            close(group[field+'_pct'], 100*selected[field])
            counts['report_values'] += len(group)
        for name, checksum in read(OUT/'report_assets/provenance.json')['output_sha256'].items():
            assert sha(OUT/'report_assets'/name) == checksum
    old = read(ROOT/prior_snapshot) if prior_snapshot else {}
    for name, checksum in old.items():
        assert sha(ROOT/name) == checksum, f'Preceding result changed: {name}'
    result = dict(passed=True, **counts, quality_passed=4, prior_artifacts_unchanged=len(old),
        only_reference_loaded=True, in_sample_diagnostics=True, new_private_training_releases=0,
        MLP_training=False, development_calibration_or_test_evaluated=False, reports_checked=reports)
    json_write(OUT/('delivery_validation.json' if reports else 'validation.json'), result)
    print(json.dumps(result, indent=2), flush=True)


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
