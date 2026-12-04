"""Single-initialization public-pilot tables/plots; no downstream data access."""
import numpy as np
import pandas as pd

from .baseline import ROOT
from .controlled_data import json_write, sha
from .compas_lfr_pilot import OUT, TARGETS, KS, WEIGHTS, check_protocol, read

ID = ['target', 'k', 'weight', 'source_seed']
FAIRNESS = ['accuracy_gap', 'independence', 'separation', 'sufficiency']
RATES = ['accuracy', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']


def collect(config):
    check_protocol(config)
    states, metrics, groups, members = [], [], [], []
    for target in TARGETS:
        for k in KS:
            for weight in WEIGHTS:
                folder = OUT/'runs'/target/f'k_{k}'/f'az_{weight:g}'
                state = read(folder/'summary.json')
                assert state['completed'] and state['new_private_training_releases'] == 0
                assert not state['MLP_training'] and not state['development_calibration_or_test_evaluated']
                for name, checksum in state['output_sha256'].items():
                    assert sha(folder/name) == checksum, name
                states.append(state)
                identity = {name: state[name] for name in ID}
                for filename, destination in [('metrics.csv', metrics), ('group_metrics.csv', groups), ('membership.csv', members)]:
                    destination.append(pd.read_csv(folder/filename).assign(**identity))
    return states, pd.concat(metrics, ignore_index=True), pd.concat(groups, ignore_index=True), pd.concat(members, ignore_index=True)


def paired(frame, fields):
    keys = ['target', 'k', 'source_seed', 'split']
    if 'attribute' in frame:
        keys += ['attribute', 'group']
    if frame.duplicated(keys+['weight']).any():
        raise ValueError('Duplicate public pilot observations')
    controls = frame.loc[frame.weight.eq(0), keys+fields]
    left = frame.loc[frame.weight.ne(0)]
    joined = left.merge(controls, on=keys, how='outer', suffixes=('', '_control'), indicator=True, validate='many_to_one')
    if not joined._merge.eq('both').all():
        raise ValueError('Missing matched public weight-0 control')
    result = joined[keys+['weight']].copy()
    for field in fields:
        result[field+'_change_pp'] = 100*(joined[field]-joined[field+'_control'])
    return result


def summarize(config):
    states, metrics, groups, members = collect(config)
    assert len(states) == 12 and len(metrics) == 48 and len(groups) == 960 and len(members) == 2880
    aggregate = OUT/'aggregate'
    aggregate.mkdir(exist_ok=True)
    metrics.to_csv(aggregate/'metrics.csv', index=False)
    groups.to_csv(aggregate/'group_metrics.csv', index=False)
    members.to_csv(aggregate/'membership.csv', index=False)
    state_fields = ID+['fit_n', 'holdout_n', 'optimizer_success', 'optimizer_message', 'iterations',
        'function_evaluations', 'projected_gradient_inf', 'gradient_tolerance_met',
        'iteration_cap_reached', 'function_cap_reached', 'quality_passed', 'seconds']
    pd.DataFrame([{name: state[name] for name in state_fields} for state in states]).to_csv(aggregate/'optimization.csv', index=False)
    checks = [dict(**{name: state[name] for name in ID}, check=check, passed=passed)
        for state in states for check, passed in state['quality_checks'].items()]
    pd.DataFrame(checks).to_csv(aggregate/'quality_checks.csv', index=False)
    fair_fields = [scope+'_'+metric for scope in ['sex', 'race_headline'] for metric in FAIRNESS]
    paired(metrics, RATES+fair_fields).to_csv(aggregate/'paired_changes.csv', index=False)
    paired(groups, RATES).to_csv(aggregate/'paired_group_changes.csv', index=False)
    prior = read(ROOT/config['prior_privacy_ledger'])
    json_write(aggregate/'privacy_accounting.json', dict(new_private_training_releases=0,
        reference_is_fixed_public_auxiliary=True, prior_ledger=config['prior_privacy_ledger'],
        prior_ledger_sha256=sha(ROOT/config['prior_privacy_ledger']), unchanged_composition=prior,
        MLP_training=False, development_calibration_or_test_evaluated=False,
        whole_repository_private=False))
    print(f'Aggregated 12 public fits: {sum(state["quality_passed"] for state in states)}/12 pass all quality checks.', flush=True)


def report(config):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    states, metrics, groups, _ = collect(config)
    destination = OUT/'report_assets'
    destination.mkdir(exist_ok=True)
    rows = []
    for state in states:
        target, k, weight = state['target'], state['k'], state['weight']
        for population in ['target', 'all']:
            row = metrics.loc[metrics.target.eq(target) & metrics.k.eq(k) & metrics.weight.eq(weight)
                & metrics.split.eq('reference_holdout_'+population)].iloc[0]
            item = dict(target=target, k=k, weight=weight, population=population,
                n=int(row['n']), quality_passed=state['quality_passed'],
                failed_checks=';'.join(name for name, passed in state['quality_checks'].items() if not passed),
                auc=row.roc_auc, bce=row.overall_bce, score_std=row.score_std, variance_ratio=row.variance_ratio,
                projected_gradient_inf=state['projected_gradient_inf'],
                gradient_tolerance_met=state['gradient_tolerance_met'])
            item.update({name+'_pct': 100*row[name] for name in RATES})
            for scope in ['sex', 'race_headline']:
                for metric in FAIRNESS:
                    item[scope+'_'+metric+'_pp'] = 100*row[scope+'_'+metric]
            rows.append(item)
    table = pd.DataFrame(rows)
    table.to_csv(destination/'pilot_summary.csv', index=False)
    selected_groups = groups.loc[groups.split.eq('reference_holdout_all')].copy()
    for rate in RATES:
        selected_groups[rate+'_pct'] = 100*selected_groups[rate]
    selected_groups.to_csv(destination/'absolute_group_rates.csv', index=False)
    names = [f'K{k}\nw{weight:g}' for k in KS for weight in WEIGHTS]
    colors = ['#2274a5', '#d45b28']
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
    for j, target in enumerate(TARGETS):
        subset = table.loc[table.target.eq(target) & table.population.eq('target')].sort_values(['k', 'weight'])
        x = np.arange(6)
        axes[0, j].plot(x, subset.accuracy_pct, 'o-', label='Accuracy', color=colors[0])
        axes[0, j].plot(x, 100*subset.auc, 's--', label='ROC-AUC ×100', color=colors[1])
        scope = 'sex' if target == 'sex' else 'race_headline'
        for metric, marker, color in [('independence', 'o', colors[0]), ('separation', 's', colors[1])]:
            axes[1, j].plot(x, subset[scope+'_'+metric+'_pp'], marker+'-', label=metric.capitalize(), color=color)
        axes[0, j].set_title(f'{target.capitalize()}-targeted LFR | target holdout n={int(subset.n.iloc[0])}')
        axes[0, j].set_ylabel('Percent / AUC ×100')
        axes[1, j].set_ylabel('Fairness gap (pp; smaller = closer parity)')
        for i in [0, 1]:
            axes[i, j].set_xticks(x, names)
            axes[i, j].grid(axis='y', alpha=.25)
            axes[i, j].legend(fontsize=8)
    fig.suptitle('COMPAS public LFR pilot: one initialization, fixed reference holdout\nInternal LFR head; no downstream MLP or DP training; no uncertainty bars')
    fig.savefig(destination/'pilot_utility_fairness.png', dpi=170)
    plt.close(fig)
    fig, axes = plt.subplots(2, 3, figsize=(13, 7), constrained_layout=True)
    for i, target in enumerate(TARGETS):
        for j, rate in enumerate(['selection_rate', 'tpr', 'fpr']):
            for label, color in zip(TARGETS[target], colors):
                subset = selected_groups.loc[selected_groups.target.eq(target) & selected_groups.attribute.eq(target)
                    & selected_groups.group.eq(label)].sort_values(['k', 'weight'])
                axes[i, j].plot(np.arange(6), subset[rate+'_pct'], 'o-', label=label, color=color)
            axes[i, j].set_title(f'{target.capitalize()} LFR: '+dict(selection_rate='Positive prediction', tpr='TPR', fpr='FPR')[rate])
            axes[i, j].set_xticks(np.arange(6), names)
            axes[i, j].set_ylim(-3, 103)
            axes[i, j].set_ylabel('Rate (%)')
            axes[i, j].grid(axis='y', alpha=.25)
            axes[i, j].legend(fontsize=8)
    fig.suptitle('Named-group rates on the shared reference holdout\nSmall class denominators: exploratory; Y=1 means recorded recidivism')
    fig.savefig(destination/'pilot_group_rates.png', dpi=170)
    plt.close(fig)
    files = ['pilot_summary.csv', 'absolute_group_rates.csv', 'pilot_utility_fairness.png', 'pilot_group_rates.png']
    json_write(destination/'provenance.json', dict(protocol_sha256=sha(OUT/'protocol.json'),
        predictor='LFR_internal_head_only', initialization_seeds=[42], error_bars=False,
        output_sha256={name: sha(destination/name) for name in files}))
    print('Wrote 24 compact rows, all-group rates and two pilot figures.', flush=True)
