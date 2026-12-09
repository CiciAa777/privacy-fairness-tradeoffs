"""Missing Income C=0.5 only; immutable old studies and unchanged training core."""
import argparse
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
if __name__=='__main__':
    from src.income_clipping_c0p5 import CONFIG,read,freeze,train,privacy
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stage',required=True,choices=['freeze','train','privacy'])
    p.add_argument('--seed',type=int);p.add_argument('--method',choices=['poisson_clipped','dp_epsilon_1'])
    args=p.parse_args();config=read(CONFIG)
    if args.stage=='train':train(config,args.seed,args.method)
    else:{'freeze':freeze,'privacy':privacy}[args.stage](config)
