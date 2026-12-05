"""Prespecified same-task paired analysis of later race-LFR test extensions."""
import numpy as np
import pandas as pd

from .controlled_analysis import aggregate
from .controlled_data import json_write, sha
from . import race_lfr_final_test as study

KEYS = ['task', 'split', 'feature_policy', 'method', 'model_seed']
METRICS = study.RATES + study.GAPS
GROUP_METRICS = study.GROUP_RATES


def collect(config):
    study.check_protocol(config)
    rows, groups = [], []
    for item in study.specifications():
        folder = study.run_folder(item)
        state = study.read(folder/'summary.json')
        assert state['completed']
        for name, expected in state['output_sha256'].items():
            assert sha(folder/name) == expected
        rows.append(pd.read_csv(folder/'metrics.csv'))
        groups.append(pd.read_csv(folder/'group_metrics.csv', dtype={'group': str}))
    for task in study.WEIGHTS:
        old = study.ROOT/study.OLD_TEST[task]/'aggregate'
        raw = pd.read_csv(old/'seed_metrics.csv')
        raw = raw.loc[raw.feature_policy.eq('raw') & raw.method.isin(study.METHODS) & raw.variant.eq('original')]
        rows.append(raw.assign(task=task, split='test'))
        raw_group = pd.read_csv(old/'group_seed_metrics.csv', dtype={'group': str})
        raw_group = raw_group.loc[raw_group.feature_policy.eq('raw') & raw_group.method.isin(study.METHODS) & raw_group.variant.eq('original')]
        groups.append(raw_group.assign(task=task, split='test'))
    parent = study.ROOT/'results/race_lfr_mlp/aggregate'
    rows.append(pd.read_csv(parent/'seed_metrics.csv').assign(split='development'))
    groups.append(pd.read_csv(parent/'group_seed_metrics.csv', dtype={'group': str}).assign(split='development'))
    frame = pd.concat(rows, ignore_index=True)
    group = pd.concat(groups, ignore_index=True)
    frame = frame[KEYS+['n', 'tp', 'tn', 'fp', 'fn', 'epsilon', 'delta']+METRICS].copy()
    group = group[KEYS+['attribute', 'group', 'n', 'tp', 'tn', 'fp', 'fn']+GROUP_METRICS].copy()
    for table in [frame, group]:
        table['actual_positives'], table['actual_negatives'] = table.tp+table.fn, table.tn+table.fp
        table['predicted_positives'], table['predicted_negatives'] = table.tp+table.fp, table.tn+table.fn
        table['any_denominator_below30'] = table[['actual_positives', 'actual_negatives', 'predicted_positives', 'predicted_negatives']].min(axis=1).lt(30)
    assert len(frame) == 180 and len(group) == 5220
    assert not frame.duplicated(KEYS).any() and not group.duplicated(KEYS+['attribute', 'group']).any()
    return frame, group


def match(left, right, columns, same_split=True):
    """Never mix tasks/seeds/groups or silently discard unmatched people."""
    keys = ['task', 'model_seed']+(['attribute', 'group'] if 'attribute' in left else [])
    if left.duplicated(keys).any() or right.duplicated(keys).any():
        raise ValueError('Unique task/seed/group pairs required')
    reference = right[keys+['split', 'feature_policy', 'method', 'n']+columns]
    joined = left.merge(reference, on=keys, suffixes=('', '_reference'), how='outer', indicator=True, validate='one_to_one')
    if len(joined) != len(left) or not joined._merge.eq('both').all():
        raise ValueError('Complete task/seed/group references required')
    if same_split and (not joined.n.eq(joined.n_reference).all() or not joined.split.eq(joined.split_reference).all()):
        raise ValueError('Within-split pairs must use the same population')
    result = joined[keys+['split', 'feature_policy', 'method', 'n']].copy()
    for field in ['split', 'feature_policy', 'method', 'n']:
        result['reference_'+field] = joined[field+'_reference']
    for field in columns:
        result[field+'_change_pp'] = 100*(joined[field]-joined[field+'_reference'])
    result['accuracy_loss_pp'] = -result.accuracy_change_pp
    return result


def paired(frame, columns):
    parts = []
    for (task, split), source in frame.groupby(['task', 'split']):
        control, fair = [study.parent.policy_name(w) for w in study.WEIGHTS[task]]
        for method in study.METHODS:
            for policy, reference in [(control, 'raw'), (fair, 'raw'), (fair, control)]:
                parts.append(match(source.loc[source.method.eq(method)&source.feature_policy.eq(policy)],
                    source.loc[source.method.eq(method)&source.feature_policy.eq(reference)], columns).assign(comparison='policy'))
        for policy in ['raw', control, fair]:
            for method, reference in [('poisson_clipped', 'sgd'), ('dp_epsilon_1', 'sgd'), ('dp_epsilon_1', 'poisson_clipped')]:
                parts.append(match(source.loc[source.feature_policy.eq(policy)&source.method.eq(method)],
                    source.loc[source.feature_policy.eq(policy)&source.method.eq(reference)], columns).assign(comparison='method'))
    return pd.concat(parts, ignore_index=True)


def interactions(pairs):
    source = pairs.loc[pairs.comparison.eq('method')&pairs.method.eq('dp_epsilon_1')&pairs.reference_method.eq('sgd')]
    keys = ['task', 'split', 'model_seed']+(['attribute', 'group'] if 'attribute' in pairs else [])
    parts = []
    for task, subset in source.groupby('task'):
        control, fair = [study.parent.policy_name(w) for w in study.WEIGHTS[task]]
        for policy, reference in [(control, 'raw'), (fair, 'raw'), (fair, control)]:
            left = subset.loc[subset.feature_policy.eq(policy)]
            right = subset.loc[subset.feature_policy.eq(reference)]
            if left.duplicated(keys).any() or right.duplicated(keys).any():
                raise ValueError('Unique paired DP costs required')
            joined = left.merge(right[keys+['accuracy_loss_pp']], on=keys, how='outer', suffixes=('', '_reference'),
                                validate='one_to_one', indicator=True)
            if not joined._merge.eq('both').all():
                raise ValueError('Missing task/seed-matched DP cost')
            result = joined[keys+['feature_policy']].copy()
            result['reference_policy'] = reference
            result['accuracy_loss_pp'] = joined.accuracy_loss_pp
            result['reference_accuracy_loss_pp'] = joined.accuracy_loss_pp_reference
            result['change_in_DP_accuracy_cost_pp'] = joined.accuracy_loss_pp-joined.accuracy_loss_pp_reference
            parts.append(result)
    return pd.concat(parts, ignore_index=True)


def context(frame):
    """Reuse DP original/global/sexEO/raceEO and sex-LFR results, never refit."""
    parts = []
    for task in study.WEIGHTS:
        old = study.ROOT/study.OLD_TEST[task]/'aggregate'
        for split, filename in [('test', 'seed_metrics.csv'), ('development', 'development_seed_metrics.csv')]:
            saved = pd.read_csv(old/filename)
            saved = saved.loc[saved.method.eq('dp_epsilon_1')].copy()
            def label(row):
                if row.feature_policy == 'raw':
                    return {'original': 'raw', 'global_threshold': 'global_threshold', 'eo_sex': 'sex_EO', 'eo_supported_race': 'race_EO'}[row.variant]
                return 'sex_'+row.feature_policy
            saved['pipeline'] = saved.apply(label, axis=1)
            parts.append(saved.assign(task=task, split=split))
        new = frame.loc[frame.task.eq(task)&frame.method.eq('dp_epsilon_1')&frame.feature_policy.ne('raw')].copy()
        new['pipeline'] = new.feature_policy
        parts.append(new)
    result = pd.concat(parts, ignore_index=True)[['task', 'split', 'pipeline', 'model_seed']+METRICS]
    assert len(result) == 160 and not result.duplicated(['task', 'split', 'pipeline', 'model_seed']).any()
    return result


def summarize(config):
    frame, groups = collect(config)
    out = study.OUT/'aggregate'
    out.mkdir(exist_ok=True)
    frame.to_csv(out/'seed_metrics.csv', index=False)
    groups.to_csv(out/'group_seed_metrics.csv', index=False)
    for source, fields, prefix, extra in [(frame, METRICS, '', []), (groups, GROUP_METRICS, 'group_', ['attribute', 'group'])]:
        aggregate(source, KEYS[:-1]+extra, fields).to_csv(out/(prefix+'metrics_mean_std.csv'), index=False)
        pairs = paired(source, fields)
        pairs.to_csv(out/(prefix+'paired_seed.csv'), index=False)
        columns = [c for c in pairs if c.endswith('_change_pp') or c == 'accuracy_loss_pp']
        pkeys = ['task', 'split', 'feature_policy', 'method', 'reference_feature_policy', 'reference_method', 'comparison']+extra
        aggregate(pairs, pkeys, columns).to_csv(out/(prefix+'paired_mean_std.csv'), index=False)
        effects = interactions(pairs)
        effects.to_csv(out/(prefix+'DP_cost_seed.csv'), index=False)
        aggregate(effects, ['task', 'split', 'feature_policy', 'reference_policy']+extra,
                  ['accuracy_loss_pp', 'reference_accuracy_loss_pp', 'change_in_DP_accuracy_cost_pp']).to_csv(out/(prefix+'DP_cost_mean_std.csv'), index=False)
        changes = []
        for (task, policy, method), subset in source.groupby(['task', 'feature_policy', 'method']):
            changes.append(match(subset.loc[subset.split.eq('test')], subset.loc[subset.split.eq('development')], fields, same_split=False))
        changes = pd.concat(changes, ignore_index=True)
        changes.to_csv(out/(prefix+'test_minus_development_seed.csv'), index=False)
        aggregate(changes, ['task', 'feature_policy', 'method']+extra, columns).to_csv(out/(prefix+'test_minus_development_mean_std.csv'), index=False)
    comparison = context(frame)
    comparison.to_csv(out/'intervention_comparison_seed.csv', index=False)
    aggregate(comparison, ['task', 'split', 'pipeline'], METRICS).to_csv(out/'intervention_comparison_mean_std.csv', index=False)
    frozen = study.check_protocol(config)
    json_write(out/'privacy_accounting.json', dict(new_private_training_releases=0, models_retrained=0,
        maps_or_rules_refitted=0, unchanged_ledger=frozen['privacy_ledger'],
        ledger_sha256=frozen['source_sha256'][config['privacy_ledger']], whole_repository_private=False,
        public_auxiliary_assumption=True, later_test_extension=True))
    print('SUMMARIZED 60 new/30 reused test outcomes and saved development/context results.', flush=True)


def wide_summary(source, keys, fields, group=False):
    rows = []
    for identity, block in source.groupby(keys, dropna=False):
        row = dict(zip(keys, identity if isinstance(identity, tuple) else [identity]))
        assert len(block) == 5 and set(block.model_seed) == set(study.SEEDS)
        for field in fields:
            values = pd.to_numeric(block[field]).to_numpy(dtype=float)*100
            valid = values[np.isfinite(values)]
            row[field+'_mean_pct'] = valid.mean() if len(valid) else np.nan
            row[field+'_sd_pp'] = valid.std(ddof=1) if len(valid)>1 else np.nan
            row[field+'_valid_seeds'] = len(valid)
        if group:
            for field in ['n', 'actual_positives', 'actual_negatives']:
                assert block[field].nunique() == 1
                row[field] = block[field].iloc[0]
            row['min_predicted_positives'] = block.predicted_positives.min()
            row['min_predicted_negatives'] = block.predicted_negatives.min()
            row['any_denominator_below30'] = block.any_denominator_below30.any()
        rows.append(row)
    return pd.DataFrame(rows)


def report(config):
    study.check_protocol(config)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    out, assets = study.OUT/'aggregate', study.OUT/'report_assets'
    assets.mkdir(exist_ok=True)
    frame = pd.read_csv(out/'seed_metrics.csv')
    group = pd.read_csv(out/'group_seed_metrics.csv', dtype={'group': str})
    comparison = pd.read_csv(out/'intervention_comparison_seed.csv')
    wide_summary(frame, KEYS[:-1], METRICS).to_csv(assets/'pipeline_summary.csv', index=False)
    wide_summary(group, KEYS[:-1]+['attribute', 'group'], GROUP_METRICS, group=True).to_csv(assets/'absolute_group_rates.csv', index=False)
    wide_summary(comparison, ['task', 'split', 'pipeline'], METRICS).to_csv(assets/'intervention_comparison.csv', index=False)
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    figures = []
    def save(fig, name):
        fig.savefig(assets/(name+'.png'), dpi=160, bbox_inches='tight')
        fig.savefig(assets/(name+'.pdf'), bbox_inches='tight')
        plt.close(fig)
        figures.append(name)
    def values(block, field):
        return [100*block.loc[block.feature_policy.eq(policy), field].mean() for policy in policies], [100*block.loc[block.feature_policy.eq(policy), field].std(ddof=1) for policy in policies]
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.5))
    for j, task in enumerate(study.WEIGHTS):
        policies = ['raw']+[study.parent.policy_name(w) for w in study.WEIGHTS[task]]
        labels = ['Original', 'Race LFR w0', 'Race LFR fair']
        for k, (field, title) in enumerate([('accuracy', 'Accuracy (%)'), ('RAC1P_n500_independence', 'Race independence (pp)'), ('RAC1P_n500_separation', 'Race separation (pp)')]):
            ax = axes[j, k]
            for split, color, offset in [('development', '#8796a5', -.17), ('test', '#247d9b', .17)]:
                block = frame.loc[frame.task.eq(task)&frame.split.eq(split)&frame.method.eq('dp_epsilon_1')]
                means, stds = values(block, field)
                ax.bar(np.arange(3)+offset, means, .32, yerr=stds, color=color, capsize=3, label=split)
            ax.set(xticks=np.arange(3), xticklabels=labels, title=task.capitalize()+': '+title)
            if k == 0: ax.legend()
    fig.suptitle('Race LFR under DP epsilon approximately 1, C=1: mean +/- seed SD\nLater extensions on existing test roles; no refitting', fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, .93))
    save(fig, 'race_LFR_test_development')
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fields = ['accuracy', 'selection_rate', 'tpr', 'fpr']
    colors = ['#2d718e', '#bf873a', '#52966b', '#b15062']
    names = ['White', 'Black', 'Asian', 'Other race', 'Two+ races']
    for j, task in enumerate(study.WEIGHTS):
        fair = study.parent.policy_name(study.WEIGHTS[task][1])
        block = group.loc[group.task.eq(task)&group.split.eq('test')&group.method.eq('dp_epsilon_1')&group.attribute.eq('RAC1P')]
        for k, selected in enumerate([fields[:2], fields[2:]]):
            ax = axes[j, k]
            for f, color, offset in zip(selected, colors[k*2:k*2+2], [-.16, .16]):
                change, error = [], []
                for race in ['1', '2', '6', '8', '9']:
                    original = block.loc[block.feature_policy.eq('race_lfr_az0')&block.group.eq(race)].set_index('model_seed')[f]
                    target = block.loc[block.feature_policy.eq(fair)&block.group.eq(race)].set_index('model_seed')[f]
                    difference = 100*(target-original)
                    change.append(difference.mean()); error.append(difference.std(ddof=1))
                ax.bar(np.arange(5)+offset, change, .3, yerr=error, capsize=3, color=color, label=f)
            ax.axhline(0, color='#333333', linewidth=.6)
            ax.set(xticks=np.arange(5), xticklabels=names, ylabel='Fair minus w0 (pp)', title=task.capitalize())
            ax.tick_params(axis='x', rotation=18)
            ax.legend()
    fig.suptitle('Test group changes under race LFR: DP epsilon approximately 1, C=1\nPaired seed means +/- sample SD; original groups remain separate', fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, .92))
    save(fig, 'race_LFR_test_group_changes')
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for ax, task in zip(axes, study.WEIGHTS):
        fair = study.parent.policy_name(study.WEIGHTS[task][1])
        order = ['raw', 'global_threshold', 'sex_EO', 'race_EO', 'sex_lfr_az10', 'race_lfr_az0', fair]
        for pipeline in order:
            block = comparison.loc[comparison.task.eq(task)&comparison.split.eq('test')&comparison.pipeline.eq(pipeline)]
            ax.errorbar(100*block.RAC1P_n500_separation.mean(), 100*block.accuracy.mean(),
                        xerr=100*block.RAC1P_n500_separation.std(ddof=1), yerr=100*block.accuracy.std(ddof=1),
                        fmt='o', capsize=3, label=pipeline)
        ax.set(title=task.capitalize(), xlabel='Race separation (pp; lower is closer parity)', ylabel='Test accuracy (%)')
    axes[1].legend(loc='center left', bbox_to_anchor=(1, .5), fontsize=8)
    fig.suptitle('Existing and extended DP test pipelines: fixed C=1, five seeds', fontsize=13)
    fig.tight_layout()
    save(fig, 'test_intervention_tradeoffs')
    json_write(assets/'provenance.json', dict(no_fitting=True, new_private_training_releases=0,
        later_test_extension=True, source_sha256={p.relative_to(study.ROOT).as_posix(): sha(p) for p in out.glob('*.csv')},
        builder_sha256=sha(study.ROOT/'src/race_lfr_final_analysis.py'), figures=figures,
        output_sha256={p.name: sha(p) for p in assets.iterdir() if p.is_file() and p.name != 'provenance.json'}))
    print('BUILT three figures and complete pipeline/group/context tables.', flush=True)
