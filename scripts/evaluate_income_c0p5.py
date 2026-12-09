"""Inference/audit only for the completed, matched Income C=0.5 grid."""
import argparse
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
if __name__=='__main__':
    from src.income_clipping_c0p5 import CONFIG,read
    from src.income_c0p5_evaluation import verify_development,freeze_test,parity,evaluate,summarize
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stage',required=True,choices=['verify-development','freeze-test','parity','evaluate','summarize'])
    args=p.parse_args();{'verify-development':verify_development,'freeze-test':freeze_test,'parity':parity,
        'evaluate':evaluate,'summarize':summarize}[args.stage](read(CONFIG))
