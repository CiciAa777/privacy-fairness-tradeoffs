"""Independent fixed-map input, checkpoint, metric, accountant and report audit."""
import argparse
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import torch
from torch.nn import functional as F
from opacus.accountants import RDPAccountant
from sklearn.metrics import roc_auc_score, average_precision_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.baseline import make_model
from src.controlled_data import digest, json_write, sha
from src.controlled_training import state_hash
from src.compas_baselines import read
from src.compas_lfr_mlp import CONFIG, OUT, POLICIES, METHODS, SEEDS, check_protocol, policy_settings, raw_folder, run_folder
from src.compas_lfr_mlp_analysis import METRICS, PAIR_METRICS, RATES, FAIRNESS, ALL_POLICIES
from src.compas_lfr_reference import folder as reference_folder
from verify_compas_lfr_pilot import map_independently
from verify_compas_baselines import counts, gap, close


def verify_inputs(config):
    frozen = check_protocol(config)
    original_loop = (ROOT/'src/compas_clipping.py').read_text(encoding='utf-8')
    adapted_loop = (ROOT/'src/compas_lfr_training.py').read_text(encoding='utf-8')
    start, end = "        x, meta = arrays['train']", '        result = clean('
    original_core = original_loop[original_loop.index(start):original_loop.index(end)]
    adapted_core = adapted_loop[adapted_loop.index(start):adapted_loop.index(end)]
    assert original_core == adapted_core, 'Historical optimizer/sampling/noise/evaluation core changed'
    source = ROOT/'data/compas/processed'
    matrices = {}
    metadata = {}
    for role, n in [('train', 3086), ('development', 617)]:
        matrices[role] = np.load(source/f'X_{role}.npy', allow_pickle=False)
        metadata[role] = pd.read_csv(source/f'metadata_{role}.csv')
        assert matrices[role].shape == (n, 15) and len(metadata[role]) == n
    assert set(metadata['train'].row_id).isdisjoint(metadata['development'].row_id)
    checked = 0
    for policy in POLICIES:
        target, weight, k = policy_settings(policy)
        with np.load(reference_folder(target, weight)/'parameters.npz', allow_pickle=False) as saved:
            packed = np.r_[saved['weights'], saved['prototypes'].ravel()]
        path = OUT/'cache'/policy
        manifest, local = read(path/'manifest.json'), read(path/'local_validation.json')
        assert manifest['identity']['public_parameters_sha256'] == sha(reference_folder(target, weight)/'parameters.npz')
        assert manifest['feature_signature'] == digest(manifest['identity'])
        for role in matrices:
            expected = map_independently(packed, matrices[role].astype(float), k)[1].astype(np.float32)
            actual = np.load(path/f'X_{role}.npy', allow_pickle=False)
            assert actual.shape == expected.shape and actual.dtype == np.float32 and np.isfinite(actual).all()
            np.testing.assert_allclose(actual, expected, atol=2e-7, rtol=2e-6)
            assert (path/f'metadata_{role}.csv').read_bytes() == (source/f'metadata_{role}.csv').read_bytes()
            pd.testing.assert_frame_equal(pd.read_csv(path/f'metadata_{role}.csv'), metadata[role])
            checked += actual.size
        expected_signature = digest(dict(feature_signature=manifest['feature_signature'],
            output_arrays={role: sha(path/f'X_{role}.npy') for role in matrices},
            train_row_ids=digest(metadata['train'].row_id.tolist()), development_row_ids=digest(metadata['development'].row_id.tolist())))
        assert manifest['data_signature'] == expected_signature
        for name, checksum in local['output_sha256'].items():
            assert sha(path/name) == checksum
    assert checked == 222180
    result = dict(passed=True, matrices=8, reconstructed_values=checked, identical_metadata_files=8,
        n_train=3086, n_development=617, input_dimension=15, original_Y_and_all_people_preserved=True,
        full_reference_gates_checked_first=True, no_added_scaling=True, calibration_or_test_loaded=False,
        protocol_sha256=sha(OUT/'protocol.json'), unchanged_training_core=True,
        training_core_sha256=digest(original_core))
    json_write(OUT/'input_validation.json', result)
    print('PASS: 8 fixed-map matrices/222,180 values; original labels/people/roles preserved.', flush=True)
    return frozen, matrices, metadata


def statistics(source, saved, keys):
    checks = 0
    expected_rows = 0
    for key, block in source.groupby(keys, dropna=False):
        assert len(block) == 5 and set(block.model_seed) == set(SEEDS)
        if not isinstance(key, tuple): key = (key,)
        rows = saved
        for name, value in zip(keys, key):
            rows = rows.loc[rows[name].isna() if pd.isna(value) else rows[name].eq(value)]
        assert not rows.metric.duplicated().any()
        for _, row in rows.iterrows():
            values = block[row.metric].to_numpy(dtype=float)
            valid = values[np.isfinite(values)]
            mean = valid.sum()/len(valid) if len(valid) else np.nan
            sd = np.sqrt(np.sum((valid-mean)**2)/(len(valid)-1)) if len(valid) > 1 else np.nan
            close(row['mean'], mean)
            close(row['std'], sd)
            assert row['count'] == len(valid)
            checks += 3
        expected_rows += len(rows)
    assert len(saved) == expected_rows
    return checks


def audit(prior_snapshot=None, reports=False):
    config = read(CONFIG)
    frozen, matrices, metadata = verify_inputs(config)
    meta = metadata['development']
    initialization = {}
    for seed in SEEDS:
        torch.manual_seed(seed)
        initialization[seed] = state_hash(make_model(15, [64, 32]))
    counters = dict(checkpoints=0, scores=0, group_confusions=0, accountants=0, paired_values=0,
        interaction_values=0, statistics_checks=0, report_values=0)
    actual_seeds, actual_groups = [], []
    for policy in ALL_POLICIES:
        if policy == 'original_features':
            x = matrices['development']
            manifest = frozen['original_manifest']
        else:
            x = np.load(OUT/'cache'/policy/'X_development.npy', allow_pickle=False)
            manifest = read(OUT/'cache'/policy/'manifest.json')
        for method in METHODS:
            for seed in SEEDS:
                path = raw_folder(method, seed) if policy == 'original_features' else run_folder(policy, method, seed)
                saved = read(path/'summary.json')
                assert saved['completed'] and not saved['test_evaluated'] and saved['selection'] == 'fixed_final_epoch'
                assert (saved['n_train'], saved['n_development'], saved['epochs'], saved['steps'], saved['input_dimension']) == (3086, 617, 20, 500, 15)
                assert saved['initialization_sha256'] == initialization[seed]
                assert saved['feature_signature'] == manifest['feature_signature'] and saved['data_signature'] == manifest['data_signature']
                if policy != 'original_features':
                    assert saved['representation'] == policy
                    signature = digest(dict(protocol_sha256=sha(OUT/'protocol.json'), method=method, seed=seed, clipping_norm=2., representation=policy))
                    assert saved['run_signature'] == signature
                for name, checksum in saved['output_sha256'].items():
                    assert sha(path/name) == checksum
                checkpoint = torch.load(path/'model.pt', map_location='cpu', weights_only=True)
                assert set(checkpoint) == {'state_dict', 'initialization_sha256', 'model_seed', 'feature_signature', 'accountant_state'}
                assert checkpoint['initialization_sha256'] == initialization[seed] and checkpoint['feature_signature'] == manifest['feature_signature']
                state = checkpoint['state_dict']
                assert list(state) == ['0.weight', '0.bias', '2.weight', '2.bias', '4.weight', '4.bias']
                with torch.no_grad():
                    logits = torch.from_numpy(x)
                    for index in [0, 2, 4]:
                        logits = F.linear(logits, state[f'{index}.weight'], state[f'{index}.bias'])
                        if index != 4: logits = F.relu(logits)
                    scores = logits.sigmoid().squeeze(1).numpy()
                    bce = F.binary_cross_entropy_with_logits(logits.squeeze(1), torch.tensor(meta.Y.to_numpy(), dtype=torch.float32)).item()
                predictions = pd.read_csv(path/'development_predictions.csv')
                pd.testing.assert_frame_equal(predictions[meta.columns], meta, check_dtype=False)
                close(predictions.score, scores)
                np.testing.assert_array_equal(predictions.prediction, scores >= .5)
                overall = counts(meta.Y.to_numpy(), scores >= .5)
                overall.update(roc_auc=roc_auc_score(meta.Y, scores), average_precision=average_precision_score(meta.Y, scores), bce=bce)
                for field, value in overall.items(): close(saved['overall'][field], value)
                groups = pd.read_csv(path/'group_metrics.csv')
                assert len(groups) == 20
                for _, row in groups.iterrows():
                    if row.attribute == 'race_sex':
                        race, sex = row.group.split(' | ')
                        mask = meta.race.eq(race)&meta.sex.eq(sex)
                    else:
                        mask = meta[row.attribute].eq(row.group)
                    expected = counts(meta.loc[mask, 'Y'].to_numpy(), scores[mask] >= .5)
                    for field, value in expected.items(): close(row[field], value)
                    assert row.actual_positives == expected['tp']+expected['fn']
                    assert row.actual_negatives == expected['tn']+expected['fp']
                    assert row.low_denominator == (expected['min_conditional_count'] < 30)
                    counters['group_confusions'] += 1
                gaps = {scope: gap(block) for scope, block in groups.groupby('attribute')}
                gaps['race_headline'] = gap(groups.loc[groups.attribute.eq('race') & groups.group.isin(['African-American', 'Caucasian'])])
                for scope, values in gaps.items():
                    for field, value in values.items(): close(saved['gaps'][scope][field], value)
                identity = dict(policy=policy, method=method, model_seed=seed)
                actual_seeds.append(dict(**identity, **overall, **{scope+'_'+field: value for scope, values in gaps.items() for field, value in values.items()}))
                actual_groups.append(groups.assign(**identity))
                history = pd.read_csv(path/'history.csv')
                assert history.epoch.tolist() == list(range(1, 21)) and history.steps.tolist() == list(range(25, 501, 25))
                close(history.iloc[-1].development_accuracy, overall['accuracy'])
                close(history.iloc[-1].development_bce, bce)
                private = method == 'dp_epsilon_1'
                assert saved['private_training_mechanism'] == private
                if method != 'sgd':
                    assert saved['sample_rate'] == .04 and saved['expected_batch_normalizer'] == 123
                if method in ['poisson_clipped', 'dp_epsilon_1']:
                    assert saved['clipping_norm'] == 2. and saved['accounted_steps'] == 500
                if private:
                    accountant = RDPAccountant()
                    accountant.load_state_dict(checkpoint['accountant_state'])
                    assert accountant.history == [(3.5302734375, .04, 500)]
                    close(saved['epsilon'], accountant.get_epsilon(1/30860))
                    assert abs(saved['epsilon']-1.) <= .001 and saved['delta'] == 1/30860
                    assert saved['noise_multiplier'] == 3.5302734375 and history.epsilon.is_monotonic_increasing
                    journal = read(path/'private_attempt.json')
                    assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(path/'summary.json')
                    assert journal['planned_full_schedule_bound'] == frozen['privacy_plans']['2']
                    assert journal['completed_steps'] == 500 and not journal['private_rng_exported']
                    counters['accountants'] += 1
                else:
                    assert checkpoint['accountant_state'] is None and saved['epsilon'] is None and saved['noise_multiplier'] == 0.
                counters['checkpoints'] += 1
                counters['scores'] += 617
    actual_seeds, actual_groups = pd.DataFrame(actual_seeds), pd.concat(actual_groups, ignore_index=True)
    seeds = pd.read_csv(OUT/'aggregate/seed_metrics.csv')
    groups = pd.read_csv(OUT/'aggregate/group_seed_metrics.csv')
    for actual, saved, keys in [(actual_seeds, seeds, ['policy', 'method', 'model_seed']), (actual_groups, groups, ['policy', 'method', 'model_seed', 'attribute', 'group'])]:
        left = actual.set_index(keys).sort_index()
        right = saved.set_index(keys).sort_index()
        for field in left:
            if field in right and pd.api.types.is_numeric_dtype(left[field]): close(left[field], right[field])
    assert len(seeds) == 100 and len(groups) == 2000
    for source, fields, prefix, extra in [(seeds, PAIR_METRICS, 'overall', []), (groups, RATES, 'group', ['attribute', 'group'])]:
        stats_path = 'metrics_mean_std.csv' if prefix == 'overall' else 'group_mean_std.csv'
        counters['statistics_checks'] += statistics(source, pd.read_csv(OUT/'aggregate'/stats_path), ['policy', 'method']+extra)
        paired = pd.read_csv(OUT/'aggregate'/(prefix+'_paired_seed.csv'))
        expected_rows = (220 if prefix == 'overall' else 4400)
        assert len(paired) == expected_rows
        for _, row in paired.iterrows():
            keys = ['model_seed']+extra
            mask = np.ones(len(source), dtype=bool)
            for field in keys: mask &= source[field].eq(row[field]).to_numpy()
            left = source.loc[mask & source.policy.eq(row.policy)&source.method.eq(row.method)]
            right = source.loc[mask & source.policy.eq(row.reference_policy)&source.method.eq(row.reference_method)]
            assert len(left) == len(right) == 1 and left.iloc[0]['n'] == right.iloc[0]['n']
            for field in fields:
                close(row[field+'_change_pp'], 100*(left.iloc[0][field]-right.iloc[0][field]))
                counters['paired_values'] += 1
            close(row.accuracy_loss_pp, -row.accuracy_change_pp)
        pairkeys = ['policy', 'method', 'reference_policy', 'reference_method', 'comparison']+extra
        counters['statistics_checks'] += statistics(paired, pd.read_csv(OUT/'aggregate'/(prefix+'_paired_mean_std.csv')), pairkeys)
        effects = pd.read_csv(OUT/'aggregate'/(prefix+'_dp_interactions_seed.csv'))
        assert len(effects) == (30 if prefix == 'overall' else 600)
        for _, row in effects.iterrows():
            mask = source.model_seed.eq(row.model_seed)
            for field in extra: mask &= source[field].eq(row[field])
            def cell(policy, method):
                block = source.loc[mask & source.policy.eq(policy)&source.method.eq(method)]
                assert len(block) == 1
                return block.iloc[0]
            fair_dp, fair_sgd = cell(row.policy, 'dp_epsilon_1'), cell(row.policy, 'sgd')
            ref_dp, ref_sgd = cell(row.reference_policy, 'dp_epsilon_1'), cell(row.reference_policy, 'sgd')
            for field in fields:
                value = 100*((fair_dp[field]-fair_sgd[field])-(ref_dp[field]-ref_sgd[field]))
                close(row[field+'_dp_penalty_change_pp'], value)
                counters['interaction_values'] += 1
            close(row.accuracy_loss_change_pp, -row.accuracy_dp_penalty_change_pp)
        counters['statistics_checks'] += statistics(effects, pd.read_csv(OUT/'aggregate'/(prefix+'_dp_interactions_mean_std.csv')), pairkeys)
    journals = list((OUT/'runs').glob('*/dp_epsilon_1/seed_*/private_attempt.json'))
    assert len(journals) == 20 and len(list((OUT/'runs').glob('*/*/seed_*/summary.json'))) == 80
    assert not list((OUT/'runs').rglob('failure.json')) and not list((OUT/'runs').rglob('.running'))
    ledger = read(OUT/'aggregate/privacy_composition.json')
    assert ledger['new_private_attempts'] == ledger['new_completed_private_models'] == 20
    assert ledger['prior_private_models'] == 123 and ledger['total_private_models_or_attempts'] == 143
    epsilon, delta = 20*frozen['privacy_plans']['2']['epsilon'], 20/30860
    close(ledger['new_basic_composition_epsilon'], epsilon)
    close(ledger['new_basic_composition_delta'], delta)
    close(ledger['with_all_prior_training_epsilon'], frozen['prior_composition']['with_all_prior_training_epsilon']+epsilon)
    close(ledger['with_all_prior_training_delta'], frozen['prior_composition']['with_all_prior_training_delta']+delta)
    if reports:
        compact = pd.read_csv(OUT/'report_assets/comparison_summary.csv')
        assert len(compact) == 20
        for _, row in compact.iterrows():
            block = seeds.loc[seeds.policy.eq(row.policy)&seeds.method.eq(row.method)]
            for field in METRICS:
                factor = 100 if field in RATES or field.startswith(('sex_', 'race_headline_')) else 1
                close(row[field+'_mean'], factor*block[field].mean())
                close(row[field+'_sd'], factor*block[field].std(ddof=1))
                assert row[field+'_valid'] == block[field].notna().sum()
                counters['report_values'] += 3
        absolute = pd.read_csv(OUT/'report_assets/absolute_group_rates.csv')
        assert len(absolute) == 400
        for _, row in absolute.iterrows():
            block = groups.loc[groups.policy.eq(row.policy)&groups.method.eq(row.method)&groups.attribute.eq(row.attribute)&groups.group.eq(row.group)]
            assert len(block) == 5 and set(block['n']) == {row.n}
            assert set(block.actual_positives) == {row.actual_positives} and set(block.actual_negatives) == {row.actual_negatives}
            assert row.any_low_denominator == block.low_denominator.any()
            for field in RATES:
                close(row[field+'_mean'], 100*block[field].mean())
                close(row[field+'_sd'], 100*block[field].std(ddof=1))
                assert row[field+'_valid'] == block[field].notna().sum()
                counters['report_values'] += 3
        for name, checksum in read(OUT/'report_assets/provenance.json')['output_sha256'].items():
            assert sha(OUT/'report_assets'/name) == checksum
    prior = read(ROOT/prior_snapshot) if prior_snapshot else {}
    for name, checksum in prior.items(): assert sha(ROOT/name) == checksum, f'Preceding artifact changed: {name}'
    result = dict(passed=True, **counters, new_models=80, reused_models=20, new_private_models=20,
        prior_artifacts_unchanged=len(prior), original_Y_people_and_roles_preserved=True,
        private_rng_exported=False, calibration_or_test_evaluated=False, reports_checked=reports)
    json_write(OUT/('delivery_validation.json' if reports else 'validation.json'), result)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    from restore_compas_protocol_config import main as restore_config
    restore_config()
    torch.set_num_threads(4)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs-only', action='store_true')
    parser.add_argument('--prior-snapshot')
    parser.add_argument('--reports', action='store_true')
    args = parser.parse_args()
    if args.inputs_only:
        verify_inputs(read(CONFIG))
    else:
        audit(args.prior_snapshot, args.reports)
