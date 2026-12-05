"""Frozen race-LFR test extensions; inference/analysis only."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from src.race_lfr_final_test import CONFIG, read, freeze, evaluate
    from src.race_lfr_final_analysis import summarize, report
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', required=True, choices=['freeze', 'evaluate', 'summarize', 'report'])
    args = parser.parse_args()
    {'freeze': freeze, 'evaluate': evaluate, 'summarize': summarize, 'report': report}[args.stage](read(CONFIG))
