"""Independently reconstruct frozen inputs, neural outputs, counts and statistics."""
import argparse
from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from scipy.special import softmax
import torch
from torch.nn import functional as F
from sklearn.metrics import roc_auc_score, average_precision_score
from opacus.accountants import RDPAccountant

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import race_lfr_final_test as study
from src.race_lfr_final_analysis import METRICS, GROUP_METRICS, KEYS
from src.controlled_data import feature_frame
from src.income_data import model_frame


def close(left, right, atol=1e-9):
    def array(value):
        if isinstance(value, (pd.DataFrame, pd.Series)):
            return value.to_numpy(dtype=np.float64, na_value=np.nan)
        return np.asarray(value, dtype=float)
    np.testing.assert_allclose(array(left), array(right), atol=atol, rtol=1e-7, equal_nan=True)


def counts(y, p):
    y, p = np.asarray(y), np.asarray(p)
    return np.array([len(y), ((y==1)&(p==1)).sum(), ((y==0)&(p==0)).sum(),
                     ((y==0)&(p==1)).sum(), ((y==1)&(p==0)).sum()], dtype=float)


def rates(table):
    def ratio(a, b):
        a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
        return np.divide(a, b, out=np.full(a.shape, np.nan), where=b>0)
    expected = dict(accuracy=ratio(table.tp+table.tn, table.n), selection_rate=ratio(table.tp+table.fp, table.n),
        tpr=ratio(table.tp, table.tp+table.fn), fpr=ratio(table.fp, table.fp+table.tn),
        ppv=ratio(table.tp, table.tp+table.fp), npv=ratio(table.tn, table.tn+table.fn))
    expected['balanced_accuracy'] = (expected['tpr']+1-expected['fpr'])/2
    for field, target in expected.items():
        close(table[field], target)
    return len(table)*len(expected)


def reconstruct(task, config):
    data = ROOT/study.DATA[task]
    x, meta = study.load_test(task, config)
    folder = ROOT/'results/controlled_v2/cache/include_sensitive' if task == 'employment' else data
    manifest = study.read(folder/'manifest.json')
    inputs = manifest['model_inputs']
    positions = pd.read_csv(data/'cohort.csv', usecols=['row_id'])
    keep = set(np.flatnonzero(positions.row_id.isin(set(meta.row_id))))
    target = 'ESR' if task == 'employment' else 'PINCP'
    columns = list(dict.fromkeys(['row_id', 'Y', target]+inputs))
    original = pd.read_csv(data/'cohort.csv', usecols=columns,
        skiprows=lambda line: line>0 and line-1 not in keep).set_index('row_id').loc[meta.row_id]
    for field in ['Y', 'SEX', 'RAC1P']:
        np.testing.assert_array_equal(original[field], meta[field])
    np.testing.assert_array_equal(meta.Y, original[target].eq(1) if task == 'employment' else original[target].gt(50000))
    encoder = joblib.load(folder/'preprocessor.joblib')
    prepared = feature_frame(original, inputs) if task == 'employment' else model_frame(original)
    encoded = encoder.transform(prepared)
    encoded = encoded.toarray() if hasattr(encoded, 'toarray') else encoded
    np.testing.assert_array_equal(x, np.asarray(encoded, dtype=np.float32))
    return x, meta


def audit_statistics(out):
    numeric_checks = 0
    files = [p for p in out.glob('*mean_std.csv')]
    for path in files:
        source_name = path.name.replace('mean_std.csv', 'seed.csv')
        if path.name in ['metrics_mean_std.csv', 'group_metrics_mean_std.csv']:
            source_name = path.name.replace('metrics_mean_std.csv', 'seed_metrics.csv')
        source = pd.read_csv(out/source_name, dtype={'group': str})
        table = pd.read_csv(path, dtype={'group': str})
        keys = [c for c in table if c not in ['metric', 'mean', 'std', 'valid_seeds', 'completed_seeds']]
        buckets = {key if isinstance(key, tuple) else (key,): block for key, block in source.groupby(keys, dropna=False)}
        for _, row in table.iterrows():
            values = buckets[tuple(row[k] for k in keys)][row.metric].to_numpy(dtype=float)
            finite = values[np.isfinite(values)]
            close([row['mean'], row['std']], [finite.mean() if len(finite) else np.nan,
                finite.std(ddof=1) if len(finite)>1 else np.nan])
            assert row.valid_seeds == len(finite) and row.completed_seeds == 5
            numeric_checks += 4
    return numeric_checks


def audit(prior_snapshot=None, reports=False):
    config = study.read(study.CONFIG)
    frozen = study.check_protocol(config)
    torch.set_num_threads(4)
    out = study.OUT/'aggregate'
    seed = pd.read_csv(out/'seed_metrics.csv')
    group = pd.read_csv(out/'group_seed_metrics.csv', dtype={'group': str})
    assert len(seed) == 180 and len(group) == 5220
    assert not seed.duplicated(KEYS).any()
    totals = dict(checkpoints=0, raw_scores=0, encoded_test_values=0, transformed_test_values=0,
                  group_confusions=0, rate_checks=0, gap_checks=0, RDP_accountants=0,
                  paired_numeric_checks=0, DP_cost_numeric_checks=0, statistics_checks=0, report_checks=0)
    for task in study.WEIGHTS:
        x, meta = reconstruct(task, config)
        totals['encoded_test_values'] += x.size
        for weight in study.WEIGHTS[task]:
            policy = study.parent.policy_name(weight)
            path = ROOT/f'results/race_lfr_mlp/{task}/reference_models/az_{weight}/parameters.npz'
            with np.load(path, allow_pickle=False) as parameters:
                prototypes = parameters['prototypes']
            reconstructed = np.empty(x.shape, dtype=np.float32)
            for start in range(0, len(x), 2048):
                values = x[start:start+2048].astype(np.float64)
                membership = softmax(-cdist(values, prototypes), axis=1)
                reconstructed[start:start+2048] = (membership@prototypes).astype(np.float32)
            cached = np.load(study.OUT/'cache'/task/f'X_{policy}.npy', allow_pickle=False)
            np.testing.assert_array_equal(cached, reconstructed)
            totals['transformed_test_values'] += reconstructed.size
            for item in [i for i in frozen['inventory'] if i['task']==task and i['weight']==weight]:
                source = ROOT/item['folder']
                state = study.read(source/'summary.json')
                saved = torch.load(source/'model.pt', map_location='cpu', weights_only=True)['state_dict']
                with torch.no_grad():
                    values = torch.from_numpy(reconstructed)
                    for number in [0, 2]:
                        values = F.relu(F.linear(values, saved[f'{number}.weight'], saved[f'{number}.bias']))
                    logits = F.linear(values, saved['4.weight'], saved['4.bias']).squeeze(1)
                    score = logits.sigmoid().numpy()
                folder = study.run_folder(item)
                prediction = pd.read_csv(folder/'test_predictions.csv', float_precision='round_trip')
                np.testing.assert_array_equal(prediction[meta.columns], meta)
                np.testing.assert_array_equal(prediction.score.to_numpy(dtype=np.float32), score)
                yhat = score>=.5
                np.testing.assert_array_equal(prediction.prediction, yhat)
                values = seed.loc[seed.task.eq(task)&seed.split.eq('test')&seed.feature_policy.eq(policy)&
                                  seed.method.eq(item['method'])&seed.model_seed.eq(item['model_seed'])]
                gs = group.loc[group.task.eq(task)&group.split.eq('test')&group.feature_policy.eq(policy)&
                               group.method.eq(item['method'])&group.model_seed.eq(item['model_seed'])]
                assert len(values)==1 and len(gs)==29
                close(values[['n','tp','tn','fp','fn']], counts(meta.Y, yhat)[None, :])
                for _, row in gs.iterrows():
                    if row.attribute=='RAC1P_SEX':
                        race, sex = map(int, row.group.split('_'))
                        mask = meta.RAC1P.eq(race)&meta.SEX.eq(sex)
                    else:
                        mask = meta[row.attribute].eq(int(row.group))
                    close(row[['n','tp','tn','fp','fn']], counts(meta.Y[mask], yhat[mask]))
                    totals['group_confusions'] += 1
                totals['rate_checks'] += rates(values)+rates(gs)
                for scope in ['SEX','RAC1P','RAC1P_SEX','RAC1P_n500']:
                    subset = gs.loc[gs.attribute.eq('RAC1P' if scope=='RAC1P_n500' else scope)]
                    if scope=='RAC1P_n500':
                        subset = subset.loc[subset.group.isin(['1','2','6','8','9'])]
                    def spread(field):
                        array = subset[field].to_numpy(dtype=float)
                        return np.max(array)-np.min(array) if np.isfinite(array).all() else np.nan
                    gap = dict(accuracy_gap=spread('accuracy'), independence=spread('selection_rate'),
                        tpr_gap=spread('tpr'), fpr_gap=spread('fpr'), ppv_gap=spread('ppv'), npv_gap=spread('npv'))
                    gap.update(separation=np.maximum(gap['tpr_gap'],gap['fpr_gap']), sufficiency=np.maximum(gap['ppv_gap'],gap['npv_gap']))
                    for name, expected in gap.items():
                        close(values[scope+'_'+name], [expected])
                        totals['gap_checks'] += 1
                metrics = pd.read_csv(folder/'metrics.csv').iloc[0]
                close([metrics.base_score_roc_auc, metrics.base_score_average_precision, metrics.base_score_bce],
                      [roc_auc_score(meta.Y, score), average_precision_score(meta.Y, score),
                       float(F.binary_cross_entropy_with_logits(logits, torch.tensor(meta.Y.to_numpy(), dtype=torch.float32)))])
                if item['method']=='dp_epsilon_1':
                    accountant = RDPAccountant()
                    accountant.history = [(state['noise_multiplier'], state['sample_rate'], state['steps'])]
                    close([metrics.epsilon, metrics.delta], [accountant.get_epsilon(delta=state['delta']), state['delta']])
                    totals['RDP_accountants'] += 1
                else:
                    assert pd.isna(metrics.epsilon) and pd.isna(metrics.delta)
                totals['checkpoints'] += 1
                totals['raw_scores'] += len(score)
            print(f'VERIFIED {task}/{policy} inputs, checkpoints, native group rates and bounds.', flush=True)
    # Independently identify original records and differences, never reusing pair code.
    for source, fields, prefix, extra in [(seed,METRICS,'',[]),(group,GROUP_METRICS,'group_',['attribute','group'])]:
        index = source.set_index(KEYS+extra)
        for filename in [prefix+'paired_seed.csv', prefix+'test_minus_development_seed.csv']:
            pairs = pd.read_csv(out/filename, dtype={'group':str})
            for _, row in pairs.iterrows():
                left = index.loc[tuple(row[k] for k in KEYS+extra)]
                reference = dict(row)
                reference.update(split=row.reference_split, feature_policy=row.reference_feature_policy, method=row.reference_method)
                right = index.loc[tuple(reference[k] for k in KEYS+extra)]
                close(row[[f+'_change_pp' for f in fields]], 100*(left[fields]-right[fields]))
                close(row.accuracy_loss_pp, 100*(right.accuracy-left.accuracy))
                assert row.n==left.n and row.reference_n==right.n
                totals['paired_numeric_checks'] += len(fields)+1
        costs = pd.read_csv(out/(prefix+'DP_cost_seed.csv'), dtype={'group':str})
        for _, row in costs.iterrows():
            def cost(policy):
                keys = dict(row)
                keys.update(feature_policy=policy, method='sgd')
                a = index.loc[tuple(keys[k] for k in KEYS+extra)].accuracy
                keys['method']='dp_epsilon_1'
                b = index.loc[tuple(keys[k] for k in KEYS+extra)].accuracy
                return 100*(a-b)
            a, b = cost(row.feature_policy), cost(row.reference_policy)
            close([row.accuracy_loss_pp, row.reference_accuracy_loss_pp, row.change_in_DP_accuracy_cost_pp], [a,b,a-b])
            totals['DP_cost_numeric_checks'] += 3
    totals['statistics_checks'] = audit_statistics(out)
    # Check copied core/context values against the original saved histories.
    context = pd.read_csv(out/'intervention_comparison_seed.csv')
    assert len(context)==160
    for task in study.WEIGHTS:
        old = ROOT/study.OLD_TEST[task]/'aggregate'
        for split, filename in [('test','seed_metrics.csv'),('development','development_seed_metrics.csv')]:
            original = pd.read_csv(old/filename)
            for _, row in original.loc[original.method.eq('dp_epsilon_1')].iterrows():
                if row.feature_policy=='raw':
                    pipeline = {'original':'raw','global_threshold':'global_threshold','eo_sex':'sex_EO','eo_supported_race':'race_EO'}[row.variant]
                else:
                    pipeline = 'sex_'+row.feature_policy
                selected = context.loc[context.task.eq(task)&context.split.eq(split)&context.pipeline.eq(pipeline)&context.model_seed.eq(row.model_seed)]
                assert len(selected)==1
                close(selected[METRICS].iloc[0], row[METRICS])
            originals = original.loc[original.feature_policy.eq('raw')&original.method.isin(study.METHODS)&original.variant.eq('original')]
            if split=='test':
                for _, row in originals.iterrows():
                    selected = seed.loc[seed.task.eq(task)&seed.split.eq('test')&seed.feature_policy.eq('raw')&seed.method.eq(row.method)&seed.model_seed.eq(row.model_seed)]
                    close(selected[METRICS].iloc[0], row[METRICS])
        parent = pd.read_csv(ROOT/'results/race_lfr_mlp/aggregate/seed_metrics.csv')
        for _, row in parent.loc[parent.task.eq(task)].iterrows():
            selected = seed.loc[seed.task.eq(task)&seed.split.eq('development')&seed.feature_policy.eq(row.feature_policy)&seed.method.eq(row.method)&seed.model_seed.eq(row.model_seed)]
            close(selected[METRICS].iloc[0], row[METRICS])
        for policy in [study.parent.policy_name(w) for w in study.WEIGHTS[task]]:
            for split in ['development','test']:
                core = seed.loc[seed.task.eq(task)&seed.split.eq(split)&seed.feature_policy.eq(policy)&seed.method.eq('dp_epsilon_1')].sort_values('model_seed')
                saved = context.loc[context.task.eq(task)&context.split.eq(split)&context.pipeline.eq(policy)].sort_values('model_seed')
                close(core[METRICS],saved[METRICS])
    if reports:
        assets = study.OUT/'report_assets'
        provenance = study.read(assets/'provenance.json')
        assert sha(ROOT/'src/race_lfr_final_analysis.py')==provenance['builder_sha256']
        for name, checksum in provenance['source_sha256'].items(): assert sha(ROOT/name)==checksum
        for name, checksum in provenance['output_sha256'].items(): assert sha(assets/name)==checksum
        comparison = pd.read_csv(out/'intervention_comparison_seed.csv')
        for filename, data, keys, fields in [
            ('pipeline_summary.csv', seed, KEYS[:-1], METRICS),
            ('absolute_group_rates.csv', group, KEYS[:-1]+['attribute','group'], GROUP_METRICS),
            ('intervention_comparison.csv', comparison, ['task','split','pipeline'], METRICS)]:
            table = pd.read_csv(assets/filename, dtype={'group':str})
            buckets = {key: block for key, block in data.groupby(keys)}
            for _, row in table.iterrows():
                block = buckets[tuple(row[k] for k in keys)]
                for field in fields:
                    values = block[field].to_numpy(dtype=float)*100
                    finite = values[np.isfinite(values)]
                    close([row[field+'_mean_pct'],row[field+'_sd_pp']], [finite.mean() if len(finite) else np.nan, finite.std(ddof=1) if len(finite)>1 else np.nan])
                    assert row[field+'_valid_seeds']==len(finite)
                    totals['report_checks'] += 3
                if filename=='absolute_group_rates.csv':
                    close([row.n,row.actual_positives,row.actual_negatives,row.min_predicted_positives,row.min_predicted_negatives],
                          [block.n.iloc[0],block.actual_positives.iloc[0],block.actual_negatives.iloc[0],block.predicted_positives.min(),block.predicted_negatives.min()])
                    assert bool(row.any_denominator_below30)==bool(block.any_denominator_below30.any())
                    totals['report_checks'] += 6
    preserved = 0
    if prior_snapshot:
        prior = study.read(ROOT/prior_snapshot)
        for name, checksum in prior.items():
            assert sha(ROOT/name)==checksum, f'Previous artifact changed: {name}'
        preserved = len(prior)
    study.check_protocol(config)
    assert study.read(ROOT/config['privacy_ledger'])==frozen['privacy_ledger']
    study.json_write(study.OUT/('delivery_validation.json' if reports else 'validation.json'), dict(passed=True,
        **totals, prior_artifacts_unchanged=preserved, new_private_training_releases=0, models_maps_rules_refitted=0,
        old_test_histories_unchanged=True, privacy_ledger_unchanged=True, reports_checked=reports,
        later_test_extension=True))
    print(f'PASS independent race-LFR test extension audit: {totals}; preserved {preserved} earlier files.', flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prior-snapshot')
    parser.add_argument('--reports', action='store_true')
    args = parser.parse_args()
    audit(args.prior_snapshot, args.reports)
