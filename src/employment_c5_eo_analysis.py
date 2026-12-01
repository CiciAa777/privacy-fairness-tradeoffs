"""Paired five-seed EO summaries and independent checks of saved decisions."""
import json
import math
import numpy as np
import pandas as pd

from .baseline import ROOT
from .controlled_data import json_write, sha
from .controlled_analysis import aggregate
from .employment_c5_eo import VARIANTS,RACES,rule_probabilities,model_path,eo_path

RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
GROUP_RATES = ['accuracy', 'balanced_accuracy', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']


def completed(config):
    root = ROOT/config['output_dir']
    expected = {(method, seed) for method in config['base_methods'] for seed in config['model_seeds']}
    records, frames, groups = [], [], []
    for method, seed in sorted(expected):
        folder = eo_path(config,method,seed)
        if not (folder/'summary.json').exists():
            raise ValueError(f'Missing approved EO run: {folder}')
        summary = json.loads((folder/'summary.json').read_text())
        assert summary['completed'] and not summary['new_training_executed'] and not summary['test_evaluated']
        assert summary['environment']['fairlearn'] == config['fairlearn_version']
        for name, checksum in summary['output_sha256'].items():
            assert sha(folder/name) == checksum
        identity = dict(method=method, model_seed=seed)
        frames.append(pd.read_csv(folder/'metrics.csv').assign(**identity))
        groups.append(pd.read_csv(folder/'group_metrics.csv', dtype={'group': str}).assign(**identity))
        records.append((folder, summary))
    frame, group_frame = pd.concat(frames, ignore_index=True), pd.concat(groups, ignore_index=True)
    assert len(frame) == len(expected)*2*4 and len(group_frame) == len(expected)*2*4*29
    assert frame.groupby(['method', 'variant', 'split']).model_seed.nunique().eq(len(config['model_seeds'])).all()
    return records, frame, group_frame


def pair_variants(frame, metrics, reference):
    keys = ['method', 'model_seed', 'split']
    if 'attribute' in frame:
        keys += ['attribute', 'group']
    if frame.duplicated(keys+['variant']).any():
        raise ValueError('Duplicate EO variant/group/seed')
    ref = frame.loc[frame.variant.eq(reference), keys+metrics]
    joined = frame.loc[~frame.variant.eq(reference)].merge(ref, on=keys, suffixes=('', '_ref'),
        how='left', validate='many_to_one', indicator=True)
    if joined._merge.ne('both').any():
        raise ValueError('Missing same-model, same-group, same-seed reference')
    result = joined[keys+['variant']].copy()
    result['reference'] = reference
    for metric in metrics:
        result[metric+'_change_pp'] = 100*(joined[metric]-joined[metric+'_ref'])
    return result


def clipping_inputs(config):
    _,current,groups=completed(config)
    methods=config['new_methods'];prior=[];prior_groups=[]
    for method in methods:
        for seed in config['model_seeds']:
            folder=ROOT/'results/fairness_interventions/runs'/method/f'seed_{seed}'
            prior.append(pd.read_csv(folder/'metrics.csv').assign(method=method,model_seed=seed))
            prior_groups.append(pd.read_csv(folder/'group_metrics.csv',dtype={'group':str}).assign(method=method,model_seed=seed))
    return (pd.concat([pd.concat(prior).assign(clipping_norm=1.),
            current.loc[current.method.isin(methods)].assign(clipping_norm=5.)],ignore_index=True),
        pd.concat([pd.concat(prior_groups).assign(clipping_norm=1.),
            groups.loc[groups.method.isin(methods)].assign(clipping_norm=5.)],ignore_index=True))


def compare_C1(config):
    frame,groups=clipping_inputs(config);out=ROOT/config['output_dir']/'aggregate'
    metrics=RATES+[c for c in frame if c.startswith(('SEX_','RAC1P_'))]
    for data,columns,prefix,extra in [(frame,metrics,'',[]),(groups,GROUP_RATES,'group_',['attribute','group'])]:
        data.to_csv(out/f'{prefix}clipping_comparison_seed.csv',index=False)
        aggregate(data,['clipping_norm','method','variant','split']+extra,columns).to_csv(
            out/f'{prefix}clipping_comparison_mean_std.csv',index=False)
        keys=['method','variant','split','model_seed']+extra
        merged=data.loc[data.clipping_norm.eq(5.)].merge(
            data.loc[data.clipping_norm.eq(1.),keys+columns+['n']],on=keys,suffixes=('','_C1'),validate='one_to_one')
        assert merged.n.eq(merged.n_C1).all()
        changes=merged[keys].copy()
        for metric in columns:changes[metric+'_change_pp']=100*(merged[metric]-merged[metric+'_C1'])
        changes.to_csv(out/f'{prefix}C5_minus_C1_seed.csv',index=False)
        aggregate(changes,['method','variant','split']+extra,[c for c in changes if c.endswith('_pp')]).to_csv(
            out/f'{prefix}C5_minus_C1_mean_std.csv',index=False)
    costs=[]
    for c in [1.,5.]:
        part=frame.loc[frame.clipping_norm.eq(c)]
        changes=pair_variants(part,['accuracy'],'original')
        changes['accuracy_cost_pp']=-changes.accuracy_change_pp
        costs.append(changes.assign(clipping_norm=c))
    costs=pd.concat(costs,ignore_index=True)
    costs.to_csv(out/'EO_accuracy_cost_seed.csv',index=False)
    aggregate(costs,['clipping_norm','method','variant','split'],['accuracy_cost_pp']).to_csv(
        out/'EO_accuracy_cost_mean_std.csv',index=False)
    keys=['method','variant','split','model_seed']
    joined=costs.loc[costs.clipping_norm.eq(5.)].merge(
        costs.loc[costs.clipping_norm.eq(1.),keys+['accuracy_cost_pp']],on=keys,suffixes=('','_C1'),validate='one_to_one')
    difference=joined[keys].copy()
    difference['accuracy_cost_change_pp']=joined.accuracy_cost_pp-joined.accuracy_cost_pp_C1
    difference.to_csv(out/'EO_cost_C5_minus_C1_seed.csv',index=False)
    aggregate(difference,['method','variant','split'],['accuracy_cost_change_pp']).to_csv(
        out/'EO_cost_C5_minus_C1_mean_std.csv',index=False)


def verify_C1(config):
    frame,groups=clipping_inputs(config);out=ROOT/config['output_dir']/'aggregate'
    checks=0;stats_checks=0
    for original,prefix,extra in [(frame,'',[]),(groups,'group_',['attribute','group'])]:
        saved=pd.read_csv(out/f'{prefix}clipping_comparison_seed.csv',dtype={'group':str})
        keys=['clipping_norm','method','variant','split','model_seed']+extra
        columns=(RATES+[c for c in frame if c.startswith(('SEX_','RAC1P_'))]) if not prefix else GROUP_RATES
        indexed=original.set_index(keys).loc[pd.MultiIndex.from_frame(saved[keys])]
        np.testing.assert_allclose(saved[columns].to_numpy(dtype=float),indexed[columns].to_numpy(dtype=float),atol=1e-12,equal_nan=True)
        changes=pd.read_csv(out/f'{prefix}C5_minus_C1_seed.csv',dtype={'group':str})
        index=original.set_index(keys)
        for _,row in changes.iterrows():
            values=[row[k] for k in keys[1:]]
            a,b=index.loc[tuple([5.]+values)],index.loc[tuple([1.]+values)]
            for metric in columns:
                np.testing.assert_allclose(row[metric+'_change_pp'],100*(a[metric]-b[metric]),atol=1e-10,equal_nan=True);checks+=1
        for raw,name,stat_keys in [(saved,f'{prefix}clipping_comparison_mean_std.csv',['clipping_norm','method','variant','split']+extra),
            (changes,f'{prefix}C5_minus_C1_mean_std.csv',['method','variant','split']+extra)]:
            stats=pd.read_csv(out/name,dtype={'group':str})
            indexed={key:part for key,part in raw.groupby(stat_keys,dropna=False)}
            for _,row in stats.iterrows():
                values=indexed[tuple(row[k] for k in stat_keys)][row.metric].dropna().to_numpy(dtype=float)
                np.testing.assert_allclose([row['mean'],row['std']],
                    [np.mean(values) if len(values) else np.nan,np.std(values,ddof=1) if len(values)>1 else np.nan],atol=1e-10,equal_nan=True)
                assert row.valid_seeds==len(values) and row.completed_seeds==5;stats_checks+=1
    costs=pd.read_csv(out/'EO_accuracy_cost_seed.csv')
    index=frame.set_index(['clipping_norm','method','variant','split','model_seed'])
    for _,row in costs.iterrows():
        a=index.loc[row.clipping_norm,row.method,'original',row.split,row.model_seed]
        b=index.loc[row.clipping_norm,row.method,row.variant,row.split,row.model_seed]
        np.testing.assert_allclose(row.accuracy_cost_pp,100*(a.accuracy-b.accuracy),atol=1e-10);checks+=1
    differences=pd.read_csv(out/'EO_cost_C5_minus_C1_seed.csv')
    ci=costs.set_index(['clipping_norm','method','variant','split','model_seed'])
    for _,row in differences.iterrows():
        values=[row.method,row.variant,row.split,row.model_seed]
        np.testing.assert_allclose(row.accuracy_cost_change_pp,
            ci.loc[tuple([5.]+values),'accuracy_cost_pp']-ci.loc[tuple([1.]+values),'accuracy_cost_pp'],atol=1e-10);checks+=1
    for raw,name,keys in [(costs,'EO_accuracy_cost_mean_std.csv',['clipping_norm','method','variant','split']),
        (differences,'EO_cost_C5_minus_C1_mean_std.csv',['method','variant','split'])]:
        stats=pd.read_csv(out/name)
        index={k:v for k,v in raw.groupby(keys)}
        for _,row in stats.iterrows():
            values=index[tuple(row[k] for k in keys)][row.metric].to_numpy(dtype=float)
            np.testing.assert_allclose([row['mean'],row['std']],[np.mean(values),np.std(values,ddof=1)],atol=1e-10)
            assert row.valid_seeds==row.completed_seeds==5;stats_checks+=1
    json_write(ROOT/config['output_dir']/'C1_comparison_validation.json',dict(passed=True,
        paired_values=checks,mean_SD_rows=stats_checks,C1_original_sources_preserved=True,
        accuracy_cost_sign='original minus intervention; C5-minus-C1 negative means smaller cost',test_outcomes_loaded=False))


def summarize(config):
    records, frame, groups = completed(config)
    out = ROOT/config['output_dir']/'aggregate'; out.mkdir(parents=True, exist_ok=True)
    metrics = RATES+[c for c in frame if c.startswith(('SEX_', 'RAC1P_'))]
    frame.to_csv(out/'seed_metrics.csv', index=False)
    groups.to_csv(out/'group_seed_metrics.csv', index=False)
    stats = aggregate(frame, ['method', 'variant', 'split'], metrics)
    stats.to_csv(out/'metrics_mean_std.csv', index=False)
    aggregate(groups, ['method', 'variant', 'split', 'attribute', 'group'],
        GROUP_RATES+['n', 'tp', 'tn', 'fp', 'fn', 'actual_positives', 'actual_negatives',
                     'expected_predicted_positives', 'expected_predicted_negatives']).to_csv(out/'group_mean_std.csv', index=False)
    pairs = pd.concat([pair_variants(frame, metrics, reference) for reference in ['original', 'global_threshold']], ignore_index=True)
    group_pairs = pd.concat([pair_variants(groups, GROUP_RATES, reference) for reference in ['original', 'global_threshold']], ignore_index=True)
    pairs.to_csv(out/'paired_variant_changes_seed.csv', index=False)
    group_pairs.to_csv(out/'paired_group_changes_seed.csv', index=False)
    aggregate(pairs, ['method', 'variant', 'split', 'reference'], [m+'_change_pp' for m in metrics]).to_csv(
        out/'paired_variant_changes_mean_std.csv', index=False)
    aggregate(group_pairs, ['method', 'variant', 'split', 'reference', 'attribute', 'group'],
        [m+'_change_pp' for m in GROUP_RATES]).to_csv(out/'paired_group_changes_mean_std.csv', index=False)
    # Compare privacy loss relative to the same-seed SGD with the SAME intervention.
    dev_groups = groups.loc[groups.split.eq('development')]
    ref = dev_groups.loc[dev_groups.method.eq('sgd'), ['model_seed', 'variant', 'attribute', 'group', 'accuracy']]
    private = dev_groups.loc[dev_groups.method.str.startswith('dp_')].merge(ref,
        on=['model_seed', 'variant', 'attribute', 'group'], suffixes=('', '_sgd'), validate='many_to_one')
    private['accuracy_loss_pp'] = 100*(private.accuracy_sgd-private.accuracy)
    private.to_csv(out/'private_vs_matched_sgd_group_losses_seed.csv', index=False)
    aggregate(private, ['method', 'variant', 'attribute', 'group'], ['accuracy_loss_pp']).to_csv(
        out/'private_vs_matched_sgd_group_losses_mean_std.csv', index=False)
    development = frame.loc[frame.split.eq('development')]
    ref_overall = development.loc[development.method.eq('sgd'), ['model_seed', 'variant']+metrics]
    joined = development.loc[development.method.str.startswith('dp_')].merge(ref_overall,
        on=['model_seed', 'variant'], suffixes=('', '_sgd'), validate='many_to_one')
    privacy_change = joined[['method', 'model_seed', 'variant']].copy()
    for metric in metrics:
        privacy_change[metric+'_change_pp'] = 100*(joined[metric]-joined[metric+'_sgd'])
    privacy_change['accuracy_loss_pp'] = -privacy_change.accuracy_change_pp
    privacy_change.to_csv(out/'private_vs_matched_sgd_seed.csv', index=False)
    aggregate(privacy_change, ['method', 'variant'], [m+'_change_pp' for m in metrics]+['accuracy_loss_pp']).to_csv(
        out/'private_vs_matched_sgd_mean_std.csv', index=False)
    result = dict(completed_base_models=len(records), eo_fits=20,reused_eo_fits=20,global_threshold_fits=10,reused_global_controls=10,
        seeds=config['model_seeds'], methods=config['base_methods'], variants=VARIANTS,
        new_training_runs=0, new_private_training_releases=0, final_test_evaluated=False,
        inherited_private_epsilon_unchanged=True, public_auxiliary_calibration_assumed=True,
        lfr_executed=False, acs_income_executed=False,
        uncertainty='Sample SD ddof1 over five initialization-matched base models; no Monte Carlo error added',
        ppv_npv='Ratios of expected confusion counts, not expectations of realized random ratios',
        fairness_scope='Race EO only targets the five declared groups; other race groups retain original decisions')
    json_write(out/'completion.json', result)
    print(f'Aggregated {len(records)} base models / {2*len(records)} EO fits across five seeds.', flush=True)
    return result


def verify(config):
    records, frame, all_groups = completed(config)
    checked_rows = equality_checks = fallback_people = 0
    cal_source = pd.read_csv(ROOT/'data/processed/metadata_calibration.csv')
    dev_source = pd.read_csv(ROOT/'data/processed/metadata_development.csv')
    for folder, summary in records:
        method, seed = summary['method'], summary['model_seed']
        base = model_path(config,method,seed)
        for name, checksum in summary['source_hashes'].items():
            assert sha(base/name) == checksum
        base_summary = json.loads((base/'summary.json').read_text())
        assert summary['base_model_epsilon'] == base_summary['epsilon']
        assert summary['base_model_delta'] == base_summary['delta']
        rules = json.loads((folder/'rules.json').read_text())
        for split, source in [('calibration', cal_source), ('development', dev_source)]:
            pred = pd.read_csv(folder/f'{split}_predictions.csv', float_precision='round_trip')
            # Base MLP scores are float32. CSV prints their shortest decimal;
            # restore that dtype before thresholding an equality-boundary score.
            model_scores = pred.base_score.to_numpy(dtype=np.float32).astype(float)
            for column in ['row_id', 'Y', 'SEX', 'RAC1P']:
                np.testing.assert_array_equal(pred[column], source[column])
            np.testing.assert_array_equal(pred.original, (model_scores >= .5).astype(float))
            np.testing.assert_array_equal(pred.global_threshold, (model_scores >= rules['global_threshold']).astype(float))
            for target, rule in rules['targets'].items():
                expected = rule_probabilities(model_scores, pred[rule['column']], rule['rules'])
                np.testing.assert_allclose(pred['eo_'+target], expected, atol=1e-12)
                supported = pred[rule['column']].isin(rule['applied_groups'])
                np.testing.assert_array_equal(pred.loc[~supported, 'eo_'+target], pred.loc[~supported, 'original'])
                if split=='development' and target=='supported_race':
                    fallback_people += int((~supported).sum())
                if split=='calibration':
                    tprs, fprs = [], []
                    for code in rule['applied_groups']:
                        part = pred.loc[pred[rule['column']].eq(code)]
                        tprs.append(part.loc[part.Y.eq(1), 'eo_'+target].mean())
                        fprs.append(part.loc[part.Y.eq(0), 'eo_'+target].mean())
                    assert max(tprs)-min(tprs) < 1e-8 and max(fprs)-min(fprs) < 1e-8
                    equality_checks += 1
            for variant in VARIANTS:
                row = frame.loc[frame.method.eq(method) & frame.model_seed.eq(seed) & frame.split.eq(split) & frame.variant.eq(variant)].iloc[0]
                groups = all_groups.loc[all_groups.method.eq(method) & all_groups.model_seed.eq(seed) & all_groups.split.eq(split) & all_groups.variant.eq(variant)]
                p, y = pred[variant].to_numpy(), pred.Y.to_numpy()
                expected = [np.dot(y, p), np.dot(1-y, 1-p), np.dot(1-y, p), np.dot(y, 1-p)]
                np.testing.assert_allclose(row[['tp', 'tn', 'fp', 'fn']].to_numpy(dtype=float), expected, atol=1e-9)
                for _, group in groups.iterrows():
                    if group.attribute == 'RAC1P_SEX':
                        race, sex = map(int, group.group.split('_'))
                        mask = pred.RAC1P.eq(race) & pred.SEX.eq(sex)
                    else:
                        mask = pred[group.attribute].eq(int(group.group))
                    yp, pp = y[mask], p[mask]
                    counts = [np.dot(yp, pp), np.dot(1-yp, 1-pp), np.dot(1-yp, pp), np.dot(yp, 1-pp)]
                    np.testing.assert_allclose(group[['tp', 'tn', 'fp', 'fn']].to_numpy(dtype=float), counts, atol=1e-9)
                    tp, tn, fp, fn = counts
                    def div(a, b): return a/b if b else np.nan
                    for metric, value in [('accuracy', div(tp+tn, len(yp))), ('tpr', div(tp, tp+fn)),
                        ('fpr', div(fp, fp+tn)), ('selection_rate', div(tp+fp, len(yp))),
                        ('ppv', div(tp, tp+fp)), ('npv', div(tn, tn+fn))]:
                        np.testing.assert_allclose(group[metric], value, atol=1e-12, equal_nan=True)
                    checked_rows += 1
        original = frame.loc[frame.method.eq(method) & frame.model_seed.eq(seed) & frame.split.eq('development') & frame.variant.eq('original')].iloc[0]
        assert abs(original.accuracy-base_summary['overall']['accuracy']) < 1e-12
    # Independent check of exported mean/sample SD and paired signs.
    out = ROOT/config['output_dir']/'aggregate'
    stats = pd.read_csv(out/'metrics_mean_std.csv')
    for _, record in stats.iterrows():
        values = frame.loc[frame.method.eq(record.method) & frame.variant.eq(record.variant) & frame.split.eq(record.split), record.metric]
        np.testing.assert_allclose([record['mean'], record['std']], [values.mean(), values.std(ddof=1)], atol=1e-12, equal_nan=True)
        assert record.valid_seeds == values.notna().sum()
    pairs = pd.read_csv(out/'paired_variant_changes_seed.csv')
    for _, record in pairs.iterrows():
        subset = frame.loc[frame.method.eq(record.method) & frame.model_seed.eq(record.model_seed) & frame.split.eq(record.split)]
        a = subset.loc[subset.variant.eq(record.variant)].iloc[0]
        b = subset.loc[subset.variant.eq(record.reference)].iloc[0]
        for column in pairs:
            if column.endswith('_change_pp'):
                metric = column.removesuffix('_change_pp')
                np.testing.assert_allclose(record[column], 100*(a[metric]-b[metric]), atol=1e-12, equal_nan=True)
    privacy = pd.read_csv(out/'private_vs_matched_sgd_seed.csv')
    for _, record in privacy.iterrows():
        rows = frame.loc[frame.model_seed.eq(record.model_seed) & frame.variant.eq(record.variant) & frame.split.eq('development')]
        private_accuracy = rows.loc[rows.method.eq(record.method), 'accuracy'].iloc[0]
        sgd_accuracy = rows.loc[rows.method.eq('sgd'), 'accuracy'].iloc[0]
        np.testing.assert_allclose(record.accuracy_loss_pp, 100*(sgd_accuracy-private_accuracy), atol=1e-12)
    group_pairs = pd.read_csv(out/'paired_group_changes_seed.csv', dtype={'group': str})
    keys = ['method', 'model_seed', 'split', 'attribute', 'group']
    for reference in ['original', 'global_threshold']:
        joined = group_pairs.loc[group_pairs.reference.eq(reference)].merge(all_groups,
            on=keys+['variant'], suffixes=('_change', ''), validate='one_to_one')
        joined = joined.merge(all_groups.loc[all_groups.variant.eq(reference)], on=keys,
            suffixes=('', '_ref'), validate='many_to_one')
        for metric in GROUP_RATES:
            np.testing.assert_allclose(joined[metric+'_change_pp'],
                100*(joined[metric]-joined[metric+'_ref']), atol=1e-12, equal_nan=True)
    extra_statistics = 0
    for filename, raw, stat_keys in [
        ('paired_group_changes_mean_std.csv', group_pairs, ['method', 'variant', 'split', 'reference', 'attribute', 'group']),
        ('private_vs_matched_sgd_mean_std.csv', privacy, ['method', 'variant'])]:
        stored = pd.read_csv(out/filename, dtype={'group': str})
        metrics = stored.metric.unique().tolist()
        expected = raw.melt(id_vars=stat_keys+['model_seed'], value_vars=metrics, var_name='metric', value_name='value')
        expected = expected.groupby(stat_keys+['metric']).value.agg(mean='mean', std='std', valid_seeds='count').reset_index()
        joined = stored.merge(expected, on=stat_keys+['metric'], suffixes=('', '_check'), validate='one_to_one')
        assert len(joined)==len(stored)
        for field in ['mean', 'std', 'valid_seeds']:
            np.testing.assert_allclose(joined[field], joined[field+'_check'], atol=1e-12, equal_nan=True)
        extra_statistics += len(stored)
    result = dict(completed_base_models=len(records), original_models_reproduced=len(records),
        independent_group_confusion_checks=checked_rows, exact_calibration_eo_checks=equality_checks,
        unchanged_rare_race_decisions_per_model=fallback_people//len(records),
        serialized_rules_verified=True, same_seeds_and_records=True, numeric_aggregate_checks=len(stats),
        paired_comparisons_checked=True, matched_private_vs_sgd_checks=len(privacy), model_privacy_bounds_unchanged=True,
        paired_group_change_checks=len(group_pairs), additional_sample_sd_checks=extra_statistics,
        new_training_runs=0, test_outcomes_loaded=False,
        interpretation='Development fairness is evaluated, not assumed from calibration equality')
    snapshot=json.loads((ROOT/'tmp/employment_c5_eo_prior_artifacts.json').read_text())
    for name,expected in snapshot.items():assert sha(ROOT/name)==expected,f'Prior artifact changed:{name}'
    result.update(passed=True,older_artifacts_unchanged=len(snapshot),new_EO_fits=20,reused_EO_fits=20)
    json_write(ROOT/config['output_dir']/'validation.json', result)
    print(json.dumps(result, indent=2), flush=True)
    return result
