"""Separate approved clipping-norm follow-up; never evaluate final test data."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',choices=['prepare','train','summarize','verify'],required=True)
    parser.add_argument('--config',type=Path,default=ROOT/'configs/income_clipping.json')
    parser.add_argument('--norm',type=float)
    args=parser.parse_args()
    config=json.loads(args.config.read_text(encoding='utf-8'))
    if args.stage in ['prepare','train']:
        from src.income_clipping import prepare,train
        if args.stage=='prepare':prepare(config)
        else:train(config,args.norm)
    else:
        from src.income_clipping_analysis import summarize,verify
        {'summarize':summarize,'verify':verify}[args.stage](config)
