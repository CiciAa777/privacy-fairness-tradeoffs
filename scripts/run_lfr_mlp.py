"""Approved full-reference LFR refits and 30 matched downstream MLP runs."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

if __name__=='__main__':
    from src.lfr_mlp import prepare,train
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',choices=['prepare','train','summarize','verify'],required=True)
    parser.add_argument('--config',type=Path,default=ROOT/'configs/lfr_mlp.json')
    parser.add_argument('--policy',choices=['lfr_az0','lfr_az10'])
    args=parser.parse_args();config=json.loads(args.config.read_text(encoding='utf-8'))
    if args.stage=='prepare':prepare(config)
    elif args.stage=='train':train(config,args.policy)
    else:
        from src.lfr_mlp_analysis import summarize,verify
        {'summarize':summarize,'verify':verify}[args.stage](config)
