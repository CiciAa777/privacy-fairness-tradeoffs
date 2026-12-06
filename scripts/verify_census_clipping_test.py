"""Independent checkpoint/count audit and exact paired-person bootstrap replay."""
import argparse
from pathlib import Path
import sys
import hashlib

import numpy as np
import pandas as pd
import torch
from torch.nn import functional as F
from opacus.accountants import RDPAccountant

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src import census_clipping_test as study
from src.census_clipping_analysis import groups,CONTRASTS
from src.controlled_data import sha,digest,json_write

def close(a,b):np.testing.assert_allclose(np.asarray(a,dtype=float),np.asarray(b,dtype=float),atol=1e-9,rtol=1e-10,equal_nan=True)

def audit(prior_snapshot=None):
    config=study.read(study.CONFIG);frozen=study.check_protocol(config)
    assert study.read(study.OUT/'C1_parity.json')['passed']
    assert study.read(study.OUT/'completion.json')['extension_models']==50
    torch.set_num_threads(4)
    counts=dict(checkpoints=0,raw_scores=0,group_confusions=0,group_rates=0,accountants=0,bootstrap_jobs=0,bootstrap_draw_values=0,CI_fields=0,report_values=0)
    correctness={};metadata={}
    for task in study.NORMS:
        meta,x=study.load_test(task,config);metadata[task]=meta
        for item in [i for i in frozen['inventory'] if i['task']==task]:
            saved=torch.load(ROOT/item['source_folder']/'model.pt',map_location='cpu',weights_only=True)['state_dict']
            with torch.no_grad():
                values=torch.from_numpy(x)
                for k in [0,2]:values=F.relu(F.linear(values,saved[f'{k}.weight'],saved[f'{k}.bias']))
                scores=F.linear(values,saved['4.weight'],saved['4.bias']).squeeze(1).sigmoid().numpy()
            folder=study.folder_for(item)
            prediction=pd.read_csv(folder/'test_predictions.csv',float_precision='round_trip')
            np.testing.assert_array_equal(prediction[meta.columns],meta)
            np.testing.assert_array_equal(prediction.base_score.to_numpy(dtype=np.float32),scores)
            yhat=scores>=.5
            np.testing.assert_array_equal(prediction.original,yhat)
            correctness[task,item['method'],item['C'],item['model_seed']]=(yhat==meta.Y.to_numpy()).astype(np.int8)
            table=pd.read_csv(folder/'group_metrics.csv',dtype={'group':str})
            for attr,g,mask in groups(meta):
                if attr=='overall':continue
                row=table.loc[table.attribute.eq(attr)&table.group.eq(g)].iloc[0]
                y=meta.Y.to_numpy()[mask];p=yhat[mask]
                tp=int(((y==1)&p).sum());tn=int(((y==0)&~p).sum())
                fp=int(((y==0)&p).sum());fn=int(((y==1)&~p).sum());n=len(y)
                close(row[['n','tp','tn','fp','fn']].to_numpy(dtype=float),[n,tp,tn,fp,fn])
                def ratio(a,b):return a/b if b else np.nan
                rates=[ratio(tp+tn,n),ratio(tp+fp,n),ratio(tp,tp+fn),ratio(fp,fp+tn),ratio(tp,tp+fp),ratio(tn,tn+fn)]
                close(row[['accuracy','selection_rate','tpr','fpr','ppv','npv']].to_numpy(dtype=float),rates)
                counts['group_confusions']+=1;counts['group_rates']+=6
            if item['method']=='dp_epsilon_1':
                s=study.read(ROOT/item['source_folder']/'summary.json');accountant=RDPAccountant()
                accountant.history=[(s['noise_multiplier'],s['sample_rate'],s['steps'])]
                close(accountant.get_epsilon(delta=s['delta']),s['epsilon']);counts['accountants']+=1
            counts['checkpoints']+=1;counts['raw_scores']+=len(scores)
        print(f'AUDITED all {task} checkpoints, scores, decisions, groups and accountants.',flush=True)
    out=study.OUT/'aggregate'
    points=pd.read_csv(out/'paired_group_losses_mean_CI.csv',dtype={'C':str,'group':str})
    per_seed=pd.read_csv(out/'paired_group_losses_seed_CI.csv',dtype={'C':str,'group':str})
    point_index=points.set_index(['task','C','contrast','attribute','group'])
    seed_index=per_seed.set_index(['task','C','contrast','attribute','group','model_seed'])
    for job in study.read(out/'bootstrap_jobs.json')['jobs']:
        task,c,contrast,attr,g=[job[k] for k in ['task','C','contrast','attribute','group']]
        meta=metadata[task];mask=next(m for a,b,m in groups(meta) if (a,b)==(attr,g))
        left,right={'SGD - DP':('sgd','dp_epsilon_1'),'SGD - clipped-only':('sgd','poisson_clipped'),
                    'DP - clipped-only':('dp_epsilon_1','poisson_clipped')}[contrast]
        loss=np.stack([correctness[task,left,'none' if left=='sgd' else c,s]-correctness[task,right,c,s] for s in study.SEEDS],axis=1)[mask]
        identity={k:job[k] for k in ['task','C','contrast','attribute','group']}
        seed=int.from_bytes(hashlib.sha256((str(config['bootstrap_seed'])+digest(identity)).encode()).digest()[:8],'little')
        assert seed==job['seed'] and sha(ROOT/job['cache'])==job['cache_sha256']
        with np.load(ROOT/job['cache'],allow_pickle=False) as saved:
            if len(loss):
                patterns,numbers=np.unique(loss,axis=0,return_counts=True)
                np.testing.assert_array_equal(saved['patterns'],patterns);np.testing.assert_array_equal(saved['counts'],numbers)
                draws=100*(np.random.default_rng(seed).multinomial(len(loss),numbers/numbers.sum(),size=10000)@patterns)/len(loss)
                np.testing.assert_array_equal(saved['draws'],draws)
                exact_point=100*loss.mean(axis=0)
                intervals=np.quantile(draws,[.025,.975],axis=0,method='linear')
                interval=np.quantile(draws.mean(axis=1),[.025,.975],method='linear')
            else:
                exact_point=np.full(5,np.nan);interval=np.full(2,np.nan);intervals=np.full((2,5),np.nan)
                draws=np.full((10000,5),np.nan)
            close(saved['point'],exact_point);close(saved['mean_ci'],interval);close(saved['seed_ci'],intervals)
        row=point_index.loc[(task,c,contrast,attr,g)]
        close([row.mean_pp,row.seed_sd_pp,row.ci95_low_pp,row.ci95_high_pp],
              [np.mean(exact_point),np.std(exact_point,ddof=1),*interval])
        assert row.n==len(loss) and row.actual_positives==int(meta.loc[mask,'Y'].sum())
        for j,s in enumerate(study.SEEDS):
            row=seed_index.loc[(task,c,contrast,attr,g,s)]
            close([row.paired_difference_pp,row.ci95_low_pp,row.ci95_high_pp],
                  [exact_point[j],intervals[0,j],intervals[1,j]])
        counts['bootstrap_jobs']+=1;counts['bootstrap_draw_values']+=draws.size;counts['CI_fields']+=19
    groups_frame=pd.read_csv(out/'group_seed_metrics.csv',dtype={'C':str,'group':str})
    report=pd.read_csv(study.OUT/'report_assets/complete_group_rates.csv',dtype={'C':str,'group':str})
    group_index={key:frame for key,frame in groups_frame.groupby(['task','C','method','attribute','group'])}
    for _,row in report.iterrows():
        frame=group_index[tuple(row[k] for k in ['task','C','method','attribute','group'])]
        assert len(frame)==5 and row.n==frame.n.iloc[0]
        for name in ['accuracy','balanced_accuracy','selection_rate','tpr','fpr','ppv','npv']:
            values=frame[name].to_numpy(dtype=float)*100;values=values[np.isfinite(values)]
            close([row[name+'_mean_pct'],row[name+'_sd_pp']],
                  [values.mean() if len(values) else np.nan,values.std(ddof=1) if len(values)>1 else np.nan])
            assert row[name+'_valid_seeds']==len(values);counts['report_values']+=3
    preserved=0
    if prior_snapshot:
        prior=study.read(ROOT/prior_snapshot)
        for name,expected in prior.items():assert sha(ROOT/name)==expected,f'Older artifact changed: {name}'
        preserved=len(prior)
    study.check_protocol(config)
    assert study.read(ROOT/config['privacy_ledger'])==frozen['privacy_ledger']
    json_write(study.OUT/'delivery_validation.json',dict(passed=True,**counts,prior_artifacts_unchanged=preserved,
        exact_C1_gate_passed=True,bootstrap_unit='person',fixed_checkpoints_and_model_seeds=True,
        new_private_training_releases=0,privacy_ledger_unchanged=True,no_C_selected_from_test=True))
    print(f'PASS full independent inference/count/bootstrap/report/preservation audit: {counts}; preserved {preserved} files.',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--prior-snapshot')
    args=parser.parse_args();audit(args.prior_snapshot)
