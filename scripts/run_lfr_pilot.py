"""Run/inspect only the approved public-reference LFR pilot; no private MLP stage."""
from pathlib import Path
import argparse
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

if __name__=='__main__':
    from src.lfr_reference import run_pilot,summarize,verify
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',choices=['run','summarize','verify'],required=True)
    parser.add_argument('--config',type=Path,default=ROOT/'configs/lfr_reference_pilot.json')
    parser.add_argument('--k',nargs='+',type=int)
    parser.add_argument('--az',nargs='+',type=float)
    args=parser.parse_args();config=json.loads(args.config.read_text())
    if args.k and not set(args.k)<=set(config['prototype_counts']):parser.error('Prototype count is outside the approved pilot')
    if args.az and not set(args.az)<=set(config['fairness_weights']):parser.error('Fairness weight is outside the approved pilot')
    if args.stage=='run':run_pilot(config,args.k,args.az)
    elif args.stage=='summarize':summarize(config)
    else:verify(config)
