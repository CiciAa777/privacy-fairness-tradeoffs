"""All-C group summaries and paired, person-bootstrap clipping contrasts."""
import hashlib
import numpy as np
import pandas as pd

from . import census_clipping_test as study
from .controlled_analysis import aggregate
from .controlled_data import sha, digest, json_write

RATES=['accuracy','balanced_accuracy','selection_rate','tpr','fpr','ppv','npv']
IDENTITY=['task','C','method','model_seed']
CONTRASTS=['SGD - DP','SGD - clipped-only','DP - clipped-only']

def groups(meta):
    yield 'overall','all',np.ones(len(meta),dtype=bool)
    for attr,values in [('SEX',[1,2]),('RAC1P',range(1,10))]:
        for value in values:yield attr,str(value),meta[attr].eq(value).to_numpy()
    for race in range(1,10):
        for sex in [1,2]:yield 'RAC1P_SEX',f'{race}_{sex}',(meta.RAC1P.eq(race)&meta.SEX.eq(sex)).to_numpy()

def job_seed(config,identity):
    return int.from_bytes(hashlib.sha256((str(config['bootstrap_seed'])+digest(identity)).encode()).digest()[:8],'little')

def bootstrap(values,replicates,seed):
    """Rows are people; all five paired seed losses travel with each person.

    Multinomial weights of identical row vectors are exactly the distribution
    induced by drawing n person records with replacement, without class
    stratification. This retains within-person correlation between seeds.
    """
    values=np.asarray(values)
    if values.ndim!=2 or values.shape[1]!=5 or not np.isin(values,[-1,0,1]).all():
        raise ValueError('One row per person, five paired correctness differences required')
    n=len(values)
    if not n:return dict(point=np.full(5,np.nan),draws=np.full((replicates,5),np.nan),
        seed_ci=np.full((2,5),np.nan),mean_ci=np.full(2,np.nan),patterns=np.empty((0,5)),counts=np.empty(0))
    patterns,counts=np.unique(values,axis=0,return_counts=True)
    weights=np.random.default_rng(seed).multinomial(n,counts/counts.sum(),size=replicates)
    draws=100*(weights@patterns)/n
    return dict(point=100*values.mean(axis=0),draws=draws,
        seed_ci=np.quantile(draws,[.025,.975],axis=0,method='linear'),
        mean_ci=np.quantile(draws.mean(axis=1),[.025,.975],method='linear'),patterns=patterns,counts=counts)

def summarize(config):
    study.check_protocol(config);assert study.read(study.OUT/'completion.json')['completed']
    overall=[];group=[]
    for item in study.specifications():
        folder=study.folder_for(item);state=study.read(folder/'summary.json')
        for name,expected in state['outputs'].items():assert sha(folder/name)==expected
        overall.append(pd.read_csv(folder/'metrics.csv',dtype={'C':str}))
        group.append(pd.read_csv(folder/'group_metrics.csv',dtype={'group':str,'C':str}))
    overall,group=pd.concat(overall,ignore_index=True),pd.concat(group,ignore_index=True)
    assert len(overall)==90 and len(group)==2610
    out=study.OUT/'aggregate';out.mkdir(exist_ok=True)
    overall.to_csv(out/'seed_metrics.csv',index=False);group.to_csv(out/'group_seed_metrics.csv',index=False)
    aggregate(overall,IDENTITY[:-1],study.employment.RATES+study.employment.GAPS).to_csv(out/'metrics_mean_std.csv',index=False)
    aggregate(group,IDENTITY[:-1]+['attribute','group'],RATES+['n','tp','tn','fp','fn']).to_csv(out/'group_metrics_mean_std.csv',index=False)
    points=[];seed_rows=[];jobs=[]
    for task,norms in study.NORMS.items():
        meta=pd.read_csv(study.ROOT/study.DATA[task]/'metadata_test.csv')
        correct={}
        for item in [i for i in study.specifications() if i['task']==task]:
            prediction=pd.read_csv(study.folder_for(item)/'test_predictions.csv',usecols=['row_id','Y','original'])
            np.testing.assert_array_equal(prediction.row_id,meta.row_id)
            np.testing.assert_array_equal(prediction.Y,meta.Y)
            correct[item['method'],item['C'],item['model_seed']]=prediction.original.to_numpy().astype(int)==meta.Y.to_numpy()
        a=np.stack([correct['sgd','none',s] for s in study.SEEDS]).astype(np.int8)
        for c in norms:
            norm=f'{c:g}'
            d=np.stack([correct['dp_epsilon_1',norm,s] for s in study.SEEDS]).astype(np.int8)
            b=np.stack([correct['poisson_clipped',norm,s] for s in study.SEEDS]).astype(np.int8)
            for contrast,difference in zip(CONTRASTS,[a-d,a-b,d-b]):
                for attribute,group_name,mask in groups(meta):
                    values=difference[:,mask].T
                    identity=dict(task=task,C=norm,contrast=contrast,attribute=attribute,group=group_name)
                    seed=job_seed(config,identity);signature=digest(dict(identity=identity,
                        protocol=sha(study.OUT/'protocol.json'),values=hashlib.sha256(values.tobytes()).hexdigest()))
                    cache=study.OUT/'cache/bootstrap'/task/norm/str(CONTRASTS.index(contrast))/attribute/(group_name+'.npz')
                    cache.parent.mkdir(parents=True,exist_ok=True)
                    if cache.exists():
                        with np.load(cache,allow_pickle=False) as saved:
                            assert str(saved['signature'])==signature
                            result={key:saved[key] for key in ['point','draws','seed_ci','mean_ci','patterns','counts']}
                    else:
                        result=bootstrap(values,config['bootstrap_replicates'],seed)
                        np.savez_compressed(cache,signature=signature,**result)
                    n=int(mask.sum());positive=int(meta.loc[mask,'Y'].sum());negative=n-positive
                    valid=result['point'][np.isfinite(result['point'])]
                    base=dict(**identity,n=n,actual_positives=positive,actual_negatives=negative,
                        small_n=n<30,small_class_support=min(positive,negative)<30,bootstrap_seed=seed,
                        bootstrap_replicates=config['bootstrap_replicates'],bootstrap_unit='test_person',
                        fixed_checkpoints=True,seed_resampling=False)
                    points.append(dict(**base,mean_pp=valid.mean() if len(valid) else np.nan,
                        seed_sd_pp=valid.std(ddof=1) if len(valid)>1 else np.nan,valid_seeds=len(valid),
                        ci95_low_pp=result['mean_ci'][0],ci95_high_pp=result['mean_ci'][1]))
                    for j,s in enumerate(study.SEEDS):
                        seed_rows.append(dict(**base,model_seed=s,paired_difference_pp=result['point'][j],
                            ci95_low_pp=result['seed_ci'][0,j],ci95_high_pp=result['seed_ci'][1,j]))
                    jobs.append(dict(**identity,seed=seed,signature=signature,cache=cache.relative_to(study.ROOT).as_posix(),
                        cache_sha256=sha(cache),person_count=n,unique_joint_loss_vectors=len(result['counts'])))
                print(f'BOOTSTRAP {task}/C{norm}/{contrast}: all people, sexes, races and intersections.',flush=True)
    pd.DataFrame(points).to_csv(out/'paired_group_losses_mean_CI.csv',index=False)
    pd.DataFrame(seed_rows).to_csv(out/'paired_group_losses_seed_CI.csv',index=False)
    assert len(points)==630 and len(seed_rows)==3150
    json_write(out/'bootstrap_jobs.json',dict(jobs=jobs,unit=config['bootstrap_unit'],method=config['bootstrap_method'],
        interpretation=config['bootstrap_intervals'],replicates=10000,confusion='first_named_model_accuracy_minus_second_named_model_accuracy'))
    frozen=study.check_protocol(config)
    json_write(out/'privacy_accounting.json',dict(new_private_training_releases=0,models_retrained=0,
        maps_rules_or_thresholds_refitted=0,ledger_sha256=sha(study.ROOT/config['privacy_ledger']),
        unchanged_ledger=frozen['privacy_ledger'],test_people_bootstrap_not_training_release=True,
        whole_repository_private=False,public_auxiliary_assumption=True))
    print('SUMMARIZED all norms; 630 person-bootstrap group/overall contrasts and 3150 per-seed CIs.',flush=True)

def report(config):
    study.check_protocol(config)
    out=study.OUT/'aggregate';assets=study.OUT/'report_assets';assets.mkdir(exist_ok=True)
    frame=pd.read_csv(out/'group_seed_metrics.csv',dtype={'C':str,'group':str})
    rows=[]
    for key,b in frame.groupby(['task','C','method','attribute','group']):
        assert len(b)==5 and b.model_seed.nunique()==5
        row=dict(zip(['task','C','method','attribute','group'],key))
        for name,values in [('n',b.n),('actual_positives',b.tp+b.fn),('actual_negatives',b.tn+b.fp)]:
            assert values.nunique()==1;row[name]=int(round(values.iloc[0]))
        row.update(min_predicted_positives=float((b.tp+b.fp).min()),min_predicted_negatives=float((b.tn+b.fn).min()))
        row['low_denominator']=min(row[k] for k in ['actual_positives','actual_negatives','min_predicted_positives','min_predicted_negatives'])<30
        for name in RATES:
            a=b[name].to_numpy(dtype=float)*100;a=a[np.isfinite(a)]
            row[name+'_mean_pct']=a.mean() if len(a) else np.nan
            row[name+'_sd_pp']=a.std(ddof=1) if len(a)>1 else np.nan
            row[name+'_valid_seeds']=len(a)
        rows.append(row)
    rates=pd.DataFrame(rows);rates.to_csv(assets/'complete_group_rates.csv',index=False)
    rates[['task','C','method','attribute','group','n','actual_positives','actual_negatives','accuracy_mean_pct','accuracy_sd_pp','accuracy_valid_seeds']].to_csv(assets/'group_accuracy_by_C.csv',index=False)
    losses=pd.read_csv(out/'paired_group_losses_mean_CI.csv',dtype={'C':str,'group':str})
    losses.to_csv(assets/'paired_group_losses_95CI.csv',index=False)
    json_write(assets/'provenance.json',dict(builder_sha256=sha(study.ROOT/'src/census_clipping_analysis.py'),
        source_sha256={p.relative_to(study.ROOT).as_posix():sha(p) for p in out.glob('*') if p.is_file()},
        output_sha256={p.name:sha(p) for p in assets.glob('*.csv')},
        all_norms_prespecified=True,C_selected_from_test=False,new_private_training_releases=0))
    print('REPORTED complete group rates, group accuracy by C and paired bootstrap CIs.',flush=True)
