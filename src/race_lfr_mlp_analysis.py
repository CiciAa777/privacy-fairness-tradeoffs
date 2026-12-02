"""Paired development analysis of the approved race-LFR downstream grid."""
import json

import numpy as np
import pandas as pd
import torch
from opacus.accountants import RDPAccountant
from sklearn.metrics import roc_auc_score

from .baseline import ROOT, make_model
from .controlled_analysis import aggregate
from .controlled_data import json_write, sha
from .controlled_training import gaps_from_frame
from .income_lfr_analysis import paired
from . import race_lfr_mlp as study

RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
GROUP_RATES = ['accuracy', 'balanced_accuracy', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
RAW_ROOTS = {'employment': 'results/controlled_v2', 'income': 'results/income_baselines'}


def collect(config):
    study.check_protocol(config)
    study.require_all_reference_passed(config)
    records, frames, groups = [], [], []
    for task in study.WEIGHTS:
        policies = ['raw']+[study.policy_name(a) for a in study.WEIGHTS[task]]
        for policy in policies:
            source = ROOT/RAW_ROOTS[task] if policy == 'raw' else ROOT/config['output_dir']/task
            folder_policy = 'include_sensitive' if policy == 'raw' else policy
            for method in study.METHODS:
                for seed in config['seeds']:
                    folder = source/'runs'/folder_policy/method/f'seed_{seed}'
                    if not (folder/'summary.json').exists():
                        raise RuntimeError(f'Downstream grid is incomplete; missing {task}/{policy}/{method}/{seed}')
                    state = json.loads((folder/'summary.json').read_text())
                    assert state['completed'] and not state['is_smoke'] and not state['test_evaluated']
                    assert state['input_dimension'] == study.SIZES[task]['dimension']
                    assert state['n_train'] == study.SIZES[task]['train'] and state['n_development'] == study.SIZES[task]['development']
                    assert (state['model_seed'], state['method']) == (seed, method)
                    identity = dict(task=task, feature_policy=policy, method=method, model_seed=seed)
                    row = dict(identity, **state['overall'])
                    for attr, values in state['gaps'].items():
                        row.update({attr+'_'+name: value for name, value in values.items()})
                    row.update({'RAC1P_n500_'+name: value for name, value in state['headline_race_gaps'].items()})
                    row.update(epsilon=state['epsilon'], delta=state['delta'],
                        decision_collapse=float(state['overall']['selection_rate'] < .01 or state['overall']['selection_rate'] > .99))
                    frames.append(row)
                    groups.append(pd.read_csv(folder/'group_metrics.csv', dtype={'group': str}).assign(**identity))
                    records.append((folder, state, task, policy))
        for seed in config['seeds']:
            states = [s for _, s, t, _ in records if t == task and s['model_seed'] == seed]
            assert len(states) == 9 and len({s['initialization_sha256'] for s in states}) == 1
            assert len({s['data_signature'] for s in states}) == 1
    frame, group = pd.DataFrame(frames), pd.concat(groups, ignore_index=True)
    for name in rate_columns(frame)+['bce', 'roc_auc']:
        frame[name] = pd.to_numeric(frame[name], errors='raise')
    assert len(frame) == 90 and len(group) == 2610
    return records, frame, group


def rate_columns(frame):
    return RATES+[name for name in frame if name.startswith(('SEX_', 'RAC1P_'))]


def task_pairs(frame, axis, reference, targets, columns):
    """Never join people/models across different task cohorts."""
    output = []
    for task, subset in frame.groupby('task'):
        chosen = targets[task] if isinstance(targets, dict) else targets
        output.append(paired(subset, axis, reference, chosen, columns).assign(task=task))
    return pd.concat(output, ignore_index=True)


def privacy_loss_change(method_pairs):
    chosen = method_pairs.loc[method_pairs.method.eq('dp_epsilon_1') & method_pairs.reference_method.eq('sgd')]
    keys = ['task', 'model_seed']+(['attribute', 'group'] if 'attribute' in chosen else [])
    if chosen.duplicated(keys+['feature_policy']).any():
        raise ValueError('Duplicate privacy-loss source')
    original = chosen.loc[chosen.feature_policy.eq('raw'), keys+['accuracy_loss_pp']]
    candidates = chosen.loc[chosen.feature_policy.ne('raw'), keys+['feature_policy', 'accuracy_loss_pp']]
    joined = candidates.merge(original, on=keys, how='left', suffixes=('', '_raw'), validate='many_to_one', indicator=True)
    if joined._merge.ne('both').any():
        raise ValueError('Missing task/source-matched raw privacy loss')
    result = joined[keys+['feature_policy']].copy()
    result['raw_accuracy_loss_pp'] = joined.accuracy_loss_pp_raw
    result['transformed_accuracy_loss_pp'] = joined.accuracy_loss_pp
    result['change_in_privacy_accuracy_loss_pp'] = joined.accuracy_loss_pp-joined.accuracy_loss_pp_raw
    return result


def summarize(config):
    records, frame, groups = collect(config)
    out = ROOT/config['output_dir']/'aggregate'
    out.mkdir(exist_ok=True)
    rates = rate_columns(frame)
    frame.to_csv(out/'seed_metrics.csv', index=False)
    groups.to_csv(out/'group_seed_metrics.csv', index=False)
    aggregate(frame, ['task', 'feature_policy', 'method'], rates+['bce', 'roc_auc', 'decision_collapse']).to_csv(out/'metrics_mean_std.csv', index=False)
    aggregate(groups, ['task', 'feature_policy', 'method', 'attribute', 'group'],
        GROUP_RATES+['n', 'tp', 'tn', 'fp', 'fn']).to_csv(out/'group_mean_std.csv', index=False)
    policies = {task: [study.policy_name(a) for a in weights] for task, weights in study.WEIGHTS.items()}
    fair = {task: [study.policy_name(weights[1])] for task, weights in study.WEIGHTS.items()}
    for source, columns, prefix, group_keys in [(frame, rates, '', []), (groups, GROUP_RATES, 'group_', ['attribute', 'group'])]:
        policy_pairs = pd.concat([task_pairs(source, 'feature_policy', 'raw', policies, columns),
            task_pairs(source, 'feature_policy', 'race_lfr_az0', fair, columns)], ignore_index=True)
        policy_pairs.to_csv(out/(prefix+'policy_changes_seed.csv'), index=False)
        aggregate(policy_pairs, ['task', 'feature_policy', 'method', 'reference_policy']+group_keys,
            [c+'_change_pp' for c in columns]).to_csv(out/(prefix+'policy_changes_mean_std.csv'), index=False)
        method_pairs = pd.concat([task_pairs(source, 'method', 'sgd', ['poisson_clipped', 'dp_epsilon_1'], columns),
            task_pairs(source, 'method', 'poisson_clipped', ['dp_epsilon_1'], columns)], ignore_index=True)
        method_pairs.to_csv(out/(prefix+'method_changes_seed.csv'), index=False)
        aggregate(method_pairs, ['task', 'feature_policy', 'method', 'reference_method']+group_keys,
            [c+'_change_pp' for c in columns]+['accuracy_loss_pp']).to_csv(out/(prefix+'method_changes_mean_std.csv'), index=False)
        differences = privacy_loss_change(method_pairs)
        differences.to_csv(out/(prefix+'privacy_loss_difference_seed.csv'), index=False)
        aggregate(differences, ['task', 'feature_policy']+group_keys,
            ['raw_accuracy_loss_pp', 'transformed_accuracy_loss_pp', 'change_in_privacy_accuracy_loss_pp']).to_csv(
            out/(prefix+'privacy_loss_difference_mean_std.csv'), index=False)
    composition = study.privacy_composition(config)
    assert composition['new_private_attempts'] == composition['new_completed_private_models'] == 20
    new = [s for _, s, _, p in records if p != 'raw']
    assert len(new) == 60
    json_write(out/'completion.json', dict(new_MLP_runs=60, reused_raw_models=30, new_private_models=20,
        seeds=config['seeds'], fair_weights={'employment': 1, 'income': 10}, clipping_norm=1,
        public_source_seed=42, final_epoch_selection=True, calibration_or_test_used=False,
        decision_collapses=sum(s['overall']['selection_rate'] < .01 or s['overall']['selection_rate'] > .99 for s in new),
        uncertainty='sample_SD_over_five_MLP_initializations; public_transform_fixed; DP_sampling_noise_fresh',
        original_Y_and_population_preserved=True))
    print('SUMMARIZED 60 new MLPs and 30 reused raw models with all 20 private attempts.', flush=True)


def verify(config):
    records, frame, groups = collect(config)
    root = ROOT/config['output_dir']
    torch.set_num_threads(config['cpu_threads'])
    counts = dict(transformed_splits=0, models_reconstructed=0, independent_overall_values=0, independent_group_confusions=0,
        group_rate_values=0, accountant_checks=0, aggregate_checks=0, paired_checks=0)
    cached = {}
    for task in study.WEIGHTS:
        for az in study.WEIGHTS[task]:
            policy = study.policy_name(az)
            data = study.load_data(config, task, policy)
            cached[(task, policy)] = data
            parameters = study.pack(study.reference_folder(config, task, az)/'parameters.npz')
            for name, actual, meta in [('train', data[0], data[1]), ('development', data[2], data[3])]:
                raw, original, _ = study.read_split(task, name)
                np.testing.assert_allclose(actual, study.apply_transform(parameters, raw, config['transform_batch_size']), atol=1e-7)
                np.testing.assert_array_equal(meta, original)
                counts['transformed_splits'] += 1
    for folder, state, task, policy in records:
        if policy == 'raw':
            continue
        data = cached[(task, policy)]
        x, meta, manifest = data[2], data[3], data[4]
        assert state['feature_signature'] == manifest['feature_signature']
        checkpoint = torch.load(folder/'model.pt', weights_only=True, map_location='cpu')
        assert set(checkpoint) == {'state_dict', 'initialization_sha256', 'model_seed', 'feature_signature', 'accountant_state'}
        assert checkpoint['initialization_sha256'] == state['initialization_sha256']
        model = make_model(x.shape[1], config['hidden_sizes'])
        model.load_state_dict(checkpoint['state_dict'])
        model.eval()
        with torch.no_grad():
            logits = model(torch.from_numpy(x).float()).squeeze(1)
            score = logits.sigmoid().numpy()
        prediction = score >= .5
        y = meta.Y.to_numpy()
        tp, tn = int(((y == 1) & prediction).sum()), int(((y == 0) & ~prediction).sum())
        fp, fn = int(((y == 0) & prediction).sum()), int(((y == 1) & ~prediction).sum())
        expected_overall = dict(n=len(y), tp=tp, tn=tn, fp=fp, fn=fn,
            accuracy=(tp+tn)/len(y), balanced_accuracy=(tp/(tp+fn)+tn/(tn+fp))/2,
            positive_rate=(tp+fn)/len(y), selection_rate=(tp+fp)/len(y),
            tpr=tp/(tp+fn), fpr=fp/(fp+tn), ppv=tp/(tp+fp) if tp+fp else np.nan,
            npv=tn/(tn+fn) if tn+fn else np.nan,
            min_conditional_count=min(tp+fn, fp+tn, tp+fp, tn+fn))
        for name, expected in expected_overall.items():
            actual = state['overall'][name]
            np.testing.assert_allclose(np.nan if actual is None else actual, expected, atol=1e-12, equal_nan=True)
            counts['independent_overall_values'] += 1
        saved = pd.read_csv(folder/'development_predictions.csv', float_precision='round_trip')
        np.testing.assert_array_equal(saved[['row_id', 'Y', 'SEX', 'RAC1P', 'ESR']], meta[['row_id', 'Y', 'SEX', 'RAC1P', 'ESR']])
        np.testing.assert_allclose(saved.score.to_numpy(dtype=np.float32), score, atol=1e-7, rtol=1e-6)
        np.testing.assert_allclose((prediction == meta.Y).mean(), state['overall']['accuracy'], atol=1e-12)
        np.testing.assert_allclose(roc_auc_score(meta.Y, score), state['overall']['roc_auc'], atol=1e-12)
        bce = torch.nn.functional.binary_cross_entropy_with_logits(logits, torch.tensor(meta.Y.to_numpy(), dtype=torch.float32)).item()
        np.testing.assert_allclose(bce, state['overall']['bce'], atol=1e-7)
        g = pd.read_csv(folder/'group_metrics.csv', dtype={'group': str})
        assert len(g) == 29
        for _, row in g.iterrows():
            if row.attribute == 'RAC1P_SEX':
                race, sex = map(int, row.group.split('_'))
                mask = (meta.RAC1P.eq(race) & meta.SEX.eq(sex)).to_numpy()
            else:
                mask = meta[row.attribute].eq(int(row.group)).to_numpy()
            y, pred = meta.Y.to_numpy()[mask], prediction[mask]
            expected = [len(y), ((y == 1) & pred).sum(), ((y == 0) & ~pred).sum(),
                        ((y == 0) & pred).sum(), ((y == 1) & ~pred).sum()]
            np.testing.assert_array_equal(row[['n', 'tp', 'tn', 'fp', 'fn']].to_numpy(), expected)
            counts['independent_group_confusions'] += 1
        for name, numerator, denominator in [('accuracy', g.tp+g.tn, g.n), ('selection_rate', g.tp+g.fp, g.n),
                ('tpr', g.tp, g.tp+g.fn), ('fpr', g.fp, g.fp+g.tn), ('ppv', g.tp, g.tp+g.fp), ('npv', g.tn, g.tn+g.fn)]:
            expected = np.divide(numerator.to_numpy(dtype=float), denominator.to_numpy(dtype=float),
                out=np.full(len(g), np.nan), where=denominator.to_numpy() > 0)
            np.testing.assert_allclose(g[name], expected, atol=1e-12, equal_nan=True)
            counts['group_rate_values'] += len(g)
        np.testing.assert_allclose(g.balanced_accuracy, (g.tpr+1-g.fpr)/2, atol=1e-12, equal_nan=True)
        counts['group_rate_values'] += len(g)
        for attr in ['SEX', 'RAC1P', 'RAC1P_SEX']:
            for name, value in gaps_from_frame(g.loc[g.attribute.eq(attr)]).items():
                np.testing.assert_allclose(np.nan if value is None else value,
                    np.nan if state['gaps'][attr][name] is None else state['gaps'][attr][name], atol=1e-12, equal_nan=True)
        headline = g.loc[g.attribute.eq('RAC1P') & g.n.ge(500)]
        assert headline.group.tolist() == state['headline_race_groups'] == ['1', '2', '6', '8', '9']
        for name, value in gaps_from_frame(headline).items():
            prior = state['headline_race_gaps'][name]
            np.testing.assert_allclose(np.nan if value is None else value, np.nan if prior is None else prior, atol=1e-12, equal_nan=True)
        steps_per_epoch = int(np.ceil(study.SIZES[task]['train']/512))
        history = pd.read_csv(folder/'history.csv')
        assert history.epoch.tolist() == list(range(1, 21)) and history.steps.tolist() == [steps_per_epoch*e for e in range(1, 21)]
        assert state['steps'] == 20*steps_per_epoch and state['selection'] == 'fixed final epoch'
        if state['private_training_mechanism']:
            bound = study.planned_privacy(config, study.SIZES[task]['train'])
            for name in ['epsilon', 'delta', 'noise_multiplier', 'sample_rate', 'steps', 'expected_batch_normalizer']:
                np.testing.assert_allclose(state[name], bound[name], atol=1e-12)
            accountant = RDPAccountant()
            accountant.load_state_dict(checkpoint['accountant_state'])
            assert sum(item[2] for item in accountant.history) == state['accounted_steps'] == state['steps']
            np.testing.assert_allclose(accountant.get_epsilon(state['delta']), state['epsilon'], atol=1e-12)
            assert history.epsilon.is_monotonic_increasing and not state['private_sampling_noise_rng_exported']
            journal = json.loads((folder/'private_attempt.json').read_text())
            assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(folder/'summary.json')
            counts['accountant_checks'] += 1
        else:
            assert state['epsilon'] is None and checkpoint['accountant_state'] is None
        counts['models_reconstructed'] += 1
    out = root/'aggregate'
    specs = [(frame, 'metrics_mean_std.csv', ['task', 'feature_policy', 'method']),
        (groups, 'group_mean_std.csv', ['task', 'feature_policy', 'method', 'attribute', 'group'])]
    for prefix, source in [('', frame), ('group_', groups)]:
        for kind, extra in [('policy', ['method', 'reference_policy']), ('method', ['method', 'reference_method'])]:
            pairs = pd.read_csv(out/(prefix+kind+'_changes_seed.csv'), dtype={'group': str})
            specs.append((pairs, prefix+kind+'_changes_mean_std.csv', ['task', 'feature_policy']+extra+(['attribute', 'group'] if prefix else [])))
            for _, row in pairs.iterrows():
                chosen = source.loc[source.task.eq(row.task) & source.model_seed.eq(row.model_seed)]
                if kind == 'policy':
                    chosen = chosen.loc[chosen.method.eq(row.method)]
                    a, b = chosen.loc[chosen.feature_policy.eq(row.feature_policy)], chosen.loc[chosen.feature_policy.eq(row.reference_policy)]
                else:
                    chosen = chosen.loc[chosen.feature_policy.eq(row.feature_policy)]
                    a, b = chosen.loc[chosen.method.eq(row.method)], chosen.loc[chosen.method.eq(row.reference_method)]
                if prefix:
                    a = a.loc[a.attribute.eq(row.attribute) & a.group.eq(row.group)]
                    b = b.loc[b.attribute.eq(row.attribute) & b.group.eq(row.group)]
                assert len(a) == len(b) == 1
                for name in [c for c in pairs if c.endswith('_change_pp')]:
                    metric = name.removesuffix('_change_pp')
                    np.testing.assert_allclose(row[name], 100*(a.iloc[0][metric]-b.iloc[0][metric]), atol=1e-10, equal_nan=True)
                    counts['paired_checks'] += 1
        differences = pd.read_csv(out/(prefix+'privacy_loss_difference_seed.csv'), dtype={'group': str})
        np.testing.assert_allclose(differences.change_in_privacy_accuracy_loss_pp,
            differences.transformed_accuracy_loss_pp-differences.raw_accuracy_loss_pp, atol=1e-12, equal_nan=True)
        specs.append((differences, prefix+'privacy_loss_difference_mean_std.csv', ['task', 'feature_policy']+(['attribute', 'group'] if prefix else [])))
    for source, filename, keys in specs:
        result = pd.read_csv(out/filename, dtype={'group': str})
        for _, row in result.iterrows():
            chosen = source
            for key in keys:
                chosen = chosen.loc[chosen[key].eq(row[key])]
            assert set(chosen.model_seed) == set(config['seeds'])
            values = chosen[row.metric].dropna().to_numpy(dtype=float)
            mean = values.mean() if len(values) else np.nan
            sd = values.std(ddof=1) if len(values) > 1 else np.nan
            np.testing.assert_allclose([row['mean'], row['std']], [mean, sd], atol=1e-10, equal_nan=True)
            assert row.valid_seeds == len(values) and row.completed_seeds == 5
            counts['aggregate_checks'] += 1
    prior = json.loads((root/'preserved_prior_artifacts.json').read_text())
    for name, checksum in prior.items():
        assert sha(ROOT/name) == checksum, name
    composition = study.privacy_composition(config)
    assert composition['new_private_attempts'] == composition['new_completed_private_models'] == 20
    assert composition['prior_private_models'] == 83
    json_write(root/'validation.json', dict(passed=True, **counts, prior_artifacts_unchanged=len(prior),
        new_private_models=20, total_private_models=103, original_targets_and_people_preserved=True,
        both_test_studies_unchanged=True, private_rng_exported=False, aggregate_variability='five_MLP_seeds_not_public_initializations'))
    print(f'VERIFIED 60 MLPs, 20 private attempts and {len(prior)} unchanged prior artifacts.', flush=True)
