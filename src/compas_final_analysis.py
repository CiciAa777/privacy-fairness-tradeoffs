"""Prespecified test/development comparisons; no fitting or test selection."""
import numpy as np
import pandas as pd

from .baseline import ROOT
from .controlled_data import json_write, sha
from .compas_baselines import read, long_summary
from .compas_final_test import OUT, SEEDS, RATES, GAPS, METRICS, check_protocol, condition, pipeline_id
from .compas_lfr_mlp import POLICIES, METHODS


def identity(item, variant, split):
    return {**{name: item[name] for name in ['policy', 'method', 'norm', 'model_seed', 'model_condition']},
        'variant': variant, 'split': split, 'pipeline_id': item['model_condition']+'__'+variant}


def collect(config):
    frozen = check_protocol(config)
    flat, groups, score_rows = [], [], []
    for item in frozen['inventory']:
        source = ROOT/item['source_dir']
        path = OUT/'runs'/item['model_condition']/f'seed_{item["model_seed"]}'
        state = read(path/'summary.json')
        assert state['completed'] and not state['models_or_rules_refitted']
        for name, expected in state['output_sha256'].items(): assert sha(path/name) == expected
        flat.append(pd.read_csv(path/'pipeline_metrics.csv', dtype={'norm': str}))
        groups.append(pd.read_csv(path/'group_metrics.csv', dtype={'norm': str}))
        old = read(source/'summary.json')
        for split, metrics in [('test', state['base_score_metrics']), ('development', old['overall'])]:
            score_rows.append(dict(**identity(item, 'original', split), **{name: metrics[name] for name in ['roc_auc', 'average_precision', 'bce']}))
        for variant in item['variants']:
            keys = identity(item, variant, 'development')
            if variant == 'original':
                row = dict(**keys, **old['overall'])
                row.update({scope+'_'+metric: value for scope, block in old['gaps'].items() for metric, value in block.items()})
                group = pd.read_csv(source/'group_metrics.csv')
                for old_name, new_name in [('predicted_positives','expected_predicted_positives'), ('predicted_negatives','expected_predicted_negatives')]:
                    group = group.rename(columns={old_name:new_name})
            else:
                eo_source = ROOT/item['eo_source_dir']
                saved = pd.read_csv(eo_source/'pipeline_metrics.csv', dtype={'norm': str})
                found = saved.loc[saved.split.eq('development')&saved.variant.eq(variant)].iloc[0]
                row = found.to_dict()
                row.update(keys)
                group = pd.read_csv(eo_source/'group_metrics.csv', dtype={'norm': str})
                group = group.loc[group.split.eq('development')&group.variant.eq(variant)].copy()
            flat.append(pd.DataFrame([row]))
            groups.append(group.assign(**keys))
    flat, groups = pd.concat(flat, ignore_index=True), pd.concat(groups, ignore_index=True)
    assert len(flat) == 440 and len(groups) == 8800
    assert not flat.duplicated(['split','pipeline_id','model_seed']).any()
    return flat, groups, pd.DataFrame(score_rows)


def pair_specs():
    """109 fixed comparisons, each with five seeds and both evaluation roles."""
    specs = []
    def add(family, comparison, policy, method, c, reference_policy, reference_method, reference_c,
            variant='original', reference_variant='original'):
        specs.append(dict(family=family, comparison=comparison,
            pipeline_id=pipeline_id(policy, method, c, variant),
            reference_pipeline=pipeline_id(reference_policy, reference_method, reference_c, reference_variant)))
    norm = lambda method: 2. if method in ['poisson_clipped','dp_epsilon_1'] else None
    for method in METHODS:
        for policy in POLICIES:
            add('lfr','vs_original_features',policy,method,norm(method),'original_features',method,norm(method))
        for target in ['sex','race']:
            add('lfr','fairness_vs_weight0',target+'_weight1',method,norm(method),target+'_weight0',method,norm(method))
    for policy in ['original_features']+POLICIES:
        for left,right,label in [('dp_epsilon_1','sgd','dp_vs_sgd'),('dp_epsilon_1','poisson_clipped','dp_vs_clipped'),
                ('poisson_clipped','poisson_unclipped','clipped_vs_unclipped'),('poisson_unclipped','sgd','unclipped_vs_sgd')]:
            add('lfr',label,policy,left,norm(left),policy,right,norm(right))
    for method in METHODS[1:]:
        for c in ([None] if method == 'poisson_unclipped' else [.5,1.,2.,5.]):
            add('clipping','vs_sgd','original_features',method,c,'original_features','sgd',None)
    for c in [.5,1.,2.,5.]:
        add('clipping','dp_vs_clipped','original_features','dp_epsilon_1',c,'original_features','poisson_clipped',c)
        if c != 1.:
            for method in ['poisson_clipped','dp_epsilon_1']:
                add('clipping','vs_C1','original_features',method,c,'original_features',method,1.)
    for method in METHODS:
        for c in ([None] if method in ['sgd','poisson_unclipped'] else [1.,2.]):
            for variant in ['global_threshold','eo_sex','eo_race']:
                add('eo','vs_original','original_features',method,c,'original_features',method,c,variant)
                if variant.startswith('eo_'):
                    add('eo','vs_global_threshold','original_features',method,c,'original_features',method,c,variant,'global_threshold')
    for method in ['poisson_clipped','dp_epsilon_1']:
        for variant in ['original','global_threshold','eo_sex','eo_race']:
            add('eo','C2_minus_C1','original_features',method,2.,'original_features',method,1.,variant,variant)
    for target in ['sex','race']:
        for method in METHODS:
            add('LFR_vs_EO','same_target',target+'_weight1',method,norm(method),'original_features',method,norm(method),'original','eo_'+target)
    assert len(specs) == 109
    return specs


def matched(left, right, fields, family, comparison, same_population=True):
    keys = ['model_seed']+(['attribute','group'] if 'attribute' in left else [])
    if len(left)!=len(right) or left.duplicated(keys).any() or right.duplicated(keys).any():
        raise ValueError('Complete unique same-seed/group pairs required')
    joined = left.merge(right[keys+['split','pipeline_id','n']+fields], on=keys,
        how='outer', suffixes=('','_reference'), validate='one_to_one', indicator=True)
    if not joined._merge.eq('both').all(): raise ValueError('Missing matched frozen pipeline')
    if same_population and (not joined.n.eq(joined.n_reference).all() or not joined.split.eq(joined.split_reference).all()):
        raise ValueError('Within-split comparisons must retain the same population')
    result = joined[['split','pipeline_id']+keys+['n']].copy()
    result['reference_split'], result['reference_pipeline'], result['reference_n'] = joined.split_reference, joined.pipeline_id_reference, joined.n_reference
    result['family'], result['comparison'] = family, comparison
    for field in fields: result[field+'_change_pp'] = 100*(joined[field]-joined[field+'_reference'])
    result['accuracy_loss_pp'] = -result.accuracy_change_pp
    return result


def paired(frame, fields):
    parts = []
    for split in ['development','test']:
        subset = frame.loc[frame.split.eq(split)]
        for spec in pair_specs():
            left = subset.loc[subset.pipeline_id.eq(spec['pipeline_id'])]
            right = subset.loc[subset.pipeline_id.eq(spec['reference_pipeline'])]
            parts.append(matched(left,right,fields,spec['family'],spec['comparison']))
    return pd.concat(parts, ignore_index=True)


def dp_interactions(frame, fields):
    keys = ['model_seed']+(['attribute','group'] if 'attribute' in frame else [])
    parts = []
    for split in ['development','test']:
        source = frame.loc[frame.split.eq(split)]
        for policy in POLICIES:
            references = [('original_features','dp_cost_vs_original')]
            if policy.endswith('weight1'): references.append((policy.replace('weight1','weight0'),'fairness_effect_on_dp_cost'))
            for reference,label in references:
                blocks = []
                for p,m,c in [(policy,'sgd',None),(policy,'dp_epsilon_1',2.),(reference,'sgd',None),(reference,'dp_epsilon_1',2.)]:
                    block = source.loc[source.pipeline_id.eq(pipeline_id(p,m,c))].set_index(keys).sort_index()
                    blocks.append(block)
                assert all(block.index.equals(blocks[0].index) for block in blocks)
                a,b,c,d = blocks
                result = pd.DataFrame(index=a.index)
                for field in fields: result[field+'_dp_penalty_change_pp'] = 100*((b[field]-a[field])-(d[field]-c[field]))
                result['accuracy_loss_change_pp'] = -result.accuracy_dp_penalty_change_pp
                result = result.reset_index()
                result['split'], result['policy'], result['reference_policy'], result['comparison'] = split,policy,reference,label
                parts.append(result)
    return pd.concat(parts, ignore_index=True)


def summarize(config):
    frozen = check_protocol(config)
    flat, groups, scores = collect(config)
    out = OUT/'aggregate'
    out.mkdir(exist_ok=True)
    flat.to_csv(out/'seed_metrics.csv', index=False)
    groups.to_csv(out/'group_seed_metrics.csv', index=False)
    scores.to_csv(out/'base_score_metrics.csv', index=False)
    long_summary(scores,['split','model_condition'],['roc_auc','average_precision','bce']).to_csv(out/'base_score_mean_std.csv',index=False)
    long_summary(flat,['split','pipeline_id'],METRICS).to_csv(out/'metrics_mean_std.csv',index=False)
    long_summary(groups,['split','pipeline_id','attribute','group'],RATES).to_csv(out/'group_mean_std.csv',index=False)
    for frame,fields,stem,extra in [(flat,METRICS,'overall',[]),(groups,RATES,'group',['attribute','group'])]:
        pairs = paired(frame,fields)
        pairs.to_csv(out/(stem+'_paired_seed.csv'),index=False)
        keys = ['split','pipeline_id','reference_pipeline','family','comparison']+extra
        changes = [field for field in pairs if field.endswith('_change_pp') or field=='accuracy_loss_pp']
        long_summary(pairs,keys,changes).to_csv(out/(stem+'_paired_mean_std.csv'),index=False)
        differences = []
        for pipeline in flat.pipeline_id.unique():
            differences.append(matched(frame.loc[frame.split.eq('test')&frame.pipeline_id.eq(pipeline)],
                frame.loc[frame.split.eq('development')&frame.pipeline_id.eq(pipeline)],fields,'generalization','test_minus_development',same_population=False))
        differences = pd.concat(differences,ignore_index=True)
        differences.to_csv(out/(stem+'_test_development_seed.csv'),index=False)
        long_summary(differences,['pipeline_id']+extra,[field for field in differences if field.endswith('_change_pp') or field=='accuracy_loss_pp']).to_csv(out/(stem+'_test_development_mean_std.csv'),index=False)
        effects = dp_interactions(frame,fields)
        effects.to_csv(out/(stem+'_dp_interactions_seed.csv'),index=False)
        long_summary(effects,['split','policy','reference_policy','comparison']+extra,[field for field in effects if field.endswith('_dp_penalty_change_pp') or field=='accuracy_loss_change_pp']).to_csv(out/(stem+'_dp_interactions_mean_std.csv'),index=False)
    json_write(out/'privacy_accounting.json',dict(new_private_training_releases=0,models_retrained=0,rules_or_maps_refitted=0,
        prior_ledger=config['prior_privacy_ledger'], prior_ledger_sha256=frozen['prior_privacy_ledger_sha256'],
        unchanged_composition=frozen['prior_composition'],public_auxiliary_assumption=True,whole_repository_private=False))
    print('Summarized220 test outcomes and frozen development counterparts; no privacy cost added.',flush=True)


def focused_pipelines():
    raw = [pipeline_id('original_features','dp_epsilon_1',2.,v) for v in ['original','global_threshold','eo_sex','eo_race']]
    return raw+[pipeline_id(policy,'dp_epsilon_1',2.) for policy in POLICIES]


def report(config):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    flat, groups, _ = collect(config)
    means = pd.read_csv(OUT/'aggregate/metrics_mean_std.csv')
    gmeans = pd.read_csv(OUT/'aggregate/group_mean_std.csv')
    out = OUT/'report_assets'
    out.mkdir(exist_ok=True)
    rows = []
    for (split,pipeline), block in means.groupby(['split','pipeline_id'],sort=False):
        source = flat.loc[flat.split.eq(split)&flat.pipeline_id.eq(pipeline)].iloc[0]
        entry = {name:source[name] for name in ['policy','method','norm','variant','model_condition']}
        entry.update(split=split,pipeline_id=pipeline,n=int(source['n']),completed_seeds=5)
        for row in block.itertuples(index=False):
            entry[row.metric+'_mean'] = 100*row.mean
            entry[row.metric+'_sd'] = 100*row.std
            entry[row.metric+'_valid'] = row.count
        rows.append(entry)
    compact = pd.DataFrame(rows)
    compact.to_csv(out/'test_development_summary.csv',index=False)
    compact.loc[compact.split.eq('test')].to_csv(out/'test_summary.csv',index=False)
    grows = []
    for (split,pipeline,attribute,group),block in gmeans.groupby(['split','pipeline_id','attribute','group'],sort=False):
        original = groups.loc[groups.split.eq(split)&groups.pipeline_id.eq(pipeline)&groups.attribute.eq(attribute)&groups.group.eq(group)]
        first = original.iloc[0]
        entry = dict(split=split,pipeline_id=pipeline,attribute=attribute,group=group,n=int(first.n),
            actual_positives=int(first.actual_positives),actual_negatives=int(first.actual_negatives),
            any_low_denominator=bool(original.low_denominator.any()),completed_seeds=5)
        for row in block.itertuples(index=False):
            entry[row.metric+'_mean'],entry[row.metric+'_sd'],entry[row.metric+'_valid'] = 100*row.mean,100*row.std,row.count
        grows.append(entry)
    absolute = pd.DataFrame(grows)
    absolute.to_csv(out/'absolute_group_rates.csv',index=False)
    test = compact.loc[compact.split.eq('test')].set_index('pipeline_id')
    focus = focused_pipelines()
    labels = ['Original','Global','Sex EO','Race EO','Sex w0','Sex w1','Race w0','Race w1']
    fig,axes = plt.subplots(2,3,figsize=(15,8),constrained_layout=True)
    fields = ['accuracy','sex_independence','sex_separation','race_headline_independence','race_headline_separation','race_headline_sufficiency']
    titles = ['Accuracy (%)','Sex independence (pp)','Sex separation (pp)','Race independence (pp)','Race separation (pp)','Race sufficiency (pp)']
    part = test.loc[focus]
    for axis,field,title in zip(axes.ravel(),fields,titles):
        axis.errorbar(np.arange(8),part[field+'_mean'],yerr=part[field+'_sd'],fmt='o-',capsize=4,color='#2274a5')
        axis.set_xticks(np.arange(8),labels,rotation=25,ha='right')
        axis.set_title(title)
        axis.grid(axis='y',alpha=.25)
    fig.suptitle('COMPAS held-out test: DP epsilon1, C=2, frozen interventions\nMean ± five-seed SD; smaller fairness gaps = closer parity; EO uses expected randomized decisions')
    fig.savefig(out/'test_DP_interventions.png',dpi=170)
    plt.close(fig)
    fig,axes = plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
    for axis,field,title in zip(axes.ravel(),['accuracy','selection_rate','sex_separation','race_headline_separation'],['Accuracy (%)','Positive prediction (%)','Sex separation (pp)','Race separation (pp)']):
        for method,color,name in [('poisson_clipped','#2274a5','Clipping-only'),('dp_epsilon_1','#d45b28','DP epsilon1')]:
            pipelines = [pipeline_id('original_features',method,c) for c in [.5,1.,2.,5.]]
            block = test.loc[pipelines]
            axis.errorbar(np.arange(4),block[field+'_mean'],yerr=block[field+'_sd'],fmt='o-',capsize=4,color=color,label=name)
        reference = test.loc[pipeline_id('original_features','sgd')]
        axis.axhline(reference[field+'_mean'],color='black',linestyle='--',linewidth=.8,label='SGD mean')
        axis.set_xticks(np.arange(4),['0.5','1','2','5'])
        axis.set_xlabel('Clipping norm C')
        axis.set_title(title)
        axis.grid(axis='y',alpha=.25)
    axes[0,0].legend(fontsize=8)
    fig.suptitle('COMPAS held-out clipping sweep: original features\nFive-seed mean ± sample SD; epsilon fixed near1; absolute noise scales with C')
    fig.savefig(out/'test_clipping_sweep.png',dpi=170)
    plt.close(fig)
    fig,axes = plt.subplots(2,2,figsize=(12,7),constrained_layout=True)
    selected = [focus[i] for i in [0,2,3,5,7]]
    selected_labels = ['Original','Sex EO','Race EO','Sex LFR','Race LFR']
    for axis,field,title in zip(axes.ravel(),['accuracy','tpr','fpr','ppv'],['Accuracy (%)','TPR (%)','FPR (%)','PPV (%)']):
        for attribute,group in [('sex','Female'),('sex','Male'),('race','African-American'),('race','Caucasian')]:
            block = absolute.loc[absolute.split.eq('test')&absolute.attribute.eq(attribute)&absolute.group.eq(group)].set_index('pipeline_id').loc[selected]
            axis.errorbar(np.arange(5),block[field+'_mean'],yerr=block[field+'_sd'],fmt='o-',capsize=3,label=group)
        axis.set_xticks(np.arange(5),selected_labels)
        axis.set_title(title)
        axis.grid(axis='y',alpha=.25)
    axes[0,0].legend(fontsize=8)
    fig.suptitle('Held-out named-group outcomes: DP epsilon1, C=2\nMean ± five-seed SD; Y=1 means recorded recidivism; all groups remain in the audit')
    fig.savefig(out/'test_DP_group_rates.png',dpi=170)
    plt.close(fig)
    fig,axes = plt.subplots(1,3,figsize=(14,4.5),constrained_layout=True)
    dev = compact.loc[compact.split.eq('development')].set_index('pipeline_id').loc[focus]
    selected_test = test.loc[focus]
    palette = plt.get_cmap('tab10').colors
    for axis,field,title in zip(axes,['accuracy','sex_separation','race_headline_separation'],['Accuracy (%)','Sex separation (pp)','Race separation (pp)']):
        for i,label in enumerate(labels):
            axis.errorbar(dev.iloc[i][field+'_mean'],selected_test.iloc[i][field+'_mean'],xerr=dev.iloc[i][field+'_sd'],
                yerr=selected_test.iloc[i][field+'_sd'],fmt='o',capsize=2,color=palette[i],label=label)
        low = min(dev[field+'_mean'].min(),selected_test[field+'_mean'].min())-2
        high = max(dev[field+'_mean'].max(),selected_test[field+'_mean'].max())+2
        axis.plot([low,high],[low,high],'k--',linewidth=.8)
        axis.set_xlabel('Development')
        axis.set_ylabel('Held-out test')
        axis.set_title(title)
        axis.grid(alpha=.2)
    axes[0].legend(fontsize=7)
    fig.suptitle('Frozen DP C=2 pipelines: development versus held-out test\nSame models/rules, different people; error bars are five-seed SD, not population CI')
    fig.savefig(out/'test_development_comparison.png',dpi=170)
    plt.close(fig)
    names = ['test_summary.csv','test_development_summary.csv','absolute_group_rates.csv','test_DP_interventions.png',
        'test_clipping_sweep.png','test_DP_group_rates.png','test_development_comparison.png']
    json_write(out/'provenance.json',dict(protocol_sha256=sha(OUT/'protocol.json'),
        all44_test_pipeline_conditions_retained=True,focus_fixed_before_evaluation=True,
        output_sha256={name:sha(out/name) for name in names}))
    print('Wrote44 test/88 test-development rows,1760 group rows and four held-out figures.',flush=True)
