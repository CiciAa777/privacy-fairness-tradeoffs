"""Hypothetical clipping of saved SGD gradients on PUBLIC REFERENCE people only.

These are fixed final-model diagnostics, not private training gradients and not
per-step clipping rates. No row-level gradients or sampler/noise state are saved.
"""
from itertools import product
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch

from src.baseline import make_model
from src.clipping_sensitivity import check_protocol,paths_for,read
from src.controlled_analysis import aggregate
from src.controlled_data import json_write,sha


def per_example_norms(model,x,y,batch_size=128):
    parameters={name:p.detach() for name,p in model.named_parameters()}
    def loss(params,one_x,one_y):
        logit=torch.func.functional_call(model,params,(one_x[None],)).squeeze()
        return torch.nn.functional.binary_cross_entropy_with_logits(logit,one_y)
    batch_grad=torch.func.vmap(torch.func.grad(loss),in_dims=(None,0,0))
    result=[]
    for start in range(0,len(x),batch_size):
        values=batch_grad(parameters,torch.as_tensor(x[start:start+batch_size]),torch.as_tensor(y[start:start+batch_size]))
        norm=torch.stack([g.flatten(1).square().sum(1) for g in values.values()]).sum(0).sqrt()
        result.append(norm.detach().numpy())
    return np.concatenate(result)


def main():
    config=read(ROOT/'configs/clipping_sensitivity.json');check_protocol(config)
    torch.set_num_threads(1)
    cache=ROOT/'results/controlled_v2/cache/include_sensitive'
    # Deliberately no configurable train/development/test data path.
    x=np.load(cache/'X_reference.npy')
    meta=pd.read_csv(cache/'metadata_reference.csv')
    assert len(meta)==30264 and x.shape==(30264,87)
    out=ROOT/config['output_dir']/'reference_diagnostics';out.mkdir(exist_ok=True)
    protocol=dict(partition='public_reference_only',people=30264,model_method='saved_final_epoch_raw_SGD',
        model_seeds=config['seeds'],clipping_norms=config['clipping_norms'],cpu_threads=1,
        algorithm='Float32 functional per-example BCE gradients; joint L2 norm over all MLP parameters',
        private_training_data_loaded=False,new_training_runs=0,new_private_releases=0,
        row_level_gradients_saved=False,script_sha256=sha(Path(__file__)),
        limitation='Fixed final-model public diagnostic; not per-step private clipping frequencies or causal proof')
    json_write(out/'protocol.json',protocol)
    rows=[]
    for seed in config['seeds']:
        source=paths_for(config,1.,'sgd',seed)
        saved=torch.load(source/'model.pt',weights_only=True,map_location='cpu')
        model=make_model(87,[64,32]);model.load_state_dict(saved['state_dict']);model.eval()
        norms=per_example_norms(model,x,meta.Y.to_numpy(dtype=np.float32))
        assert len(norms)==len(meta) and np.isfinite(norms).all()
        masks=[('overall','all',np.ones(len(meta),dtype=bool))]
        masks += [(attribute,str(code),meta[attribute].eq(code).to_numpy())
            for attribute,codes in [('SEX',[1,2]),('RAC1P',range(1,10))] for code in codes]
        masks += [('RAC1P_SEX',f'{r}_{s}',(meta.RAC1P.eq(r)&meta.SEX.eq(s)).to_numpy())
                  for r,s in product(range(1,10),[1,2])]
        for attribute,group,mask in masks:
            for label in ['all','0','1']:
                selected=mask if label=='all' else mask&meta.Y.eq(int(label)).to_numpy()
                values=norms[selected]
                rows.append(dict(model_seed=seed,attribute=attribute,group=group,label=label,n=len(values),
                    low_support=len(values)<30,norm_mean=float(values.mean()) if len(values) else np.nan,
                    norm_median=float(np.median(values)) if len(values) else np.nan,
                    norm_p90=float(np.quantile(values,.9)) if len(values) else np.nan,
                    **{f'fraction_above_C{c:g}':float((values>c).mean()) if len(values) else np.nan
                       for c in config['clipping_norms']}))
        print(f'Public-reference gradient diagnostic seed{seed} complete.',flush=True)
    frame=pd.DataFrame(rows);frame.to_csv(out/'seed_metrics.csv',index=False)
    metrics=['norm_mean','norm_median','norm_p90']+[f'fraction_above_C{c:g}' for c in config['clipping_norms']]
    aggregate(frame,['attribute','group','label'],metrics).to_csv(out/'mean_std.csv',index=False)
    json_write(out/'completion.json',dict(completed=True,public_reference_people=30264,models=5,
        private_gradients_accessed=False,per_example_norms_exported=False,
        source_model_hashes={str(seed):sha(paths_for(config,1.,'sgd',seed)/'model.pt') for seed in config['seeds']},
        output_sha256={p.name:sha(p) for p in out.glob('*.csv')}))


if __name__=='__main__':main()
