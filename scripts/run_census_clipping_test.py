"""Frozen C1 parity gate, Census clipping inference, and person-bootstrap reports."""
import argparse
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

if __name__=='__main__':
    from src.census_clipping_test import CONFIG,read,freeze,parity,evaluate
    from src.census_clipping_analysis import summarize,report
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',required=True,choices=['freeze','parity','evaluate','summarize','report'])
    args=parser.parse_args()
    dict(freeze=freeze,parity=parity,evaluate=evaluate,summarize=summarize,report=report)[args.stage](read(CONFIG))
