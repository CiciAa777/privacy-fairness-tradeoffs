"""Approved Income model grid only; all execution remains gated until user review."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',choices=['prepare','train','summarize','verify'],required=True)
    parser.add_argument('--seeds',type=int,nargs='+')
    args=parser.parse_args()
    config=json.loads((ROOT/'configs/income.json').read_text(encoding='utf-8'))
    if args.stage in ['prepare','train']:
        from src.income_training import prepare,train
        if args.stage=='prepare':prepare(config)
        else:train(config,args.seeds)
    else:
        from src.income_analysis import summarize,verify
        {'summarize':summarize,'verify':verify}[args.stage](config)
