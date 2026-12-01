"""Freeze, evaluate, summarize or verify existing final-test pipelines; no training."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=['freeze', 'run', 'summarize', 'verify'], required=True)
    parser.add_argument('--config', type=Path, default=ROOT/'configs/income_final_test.json')
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding='utf-8'))
    if args.stage in ['freeze', 'run']:
        from src.income_final_evaluation import freeze, run
        {'freeze': freeze, 'run': run}[args.stage](config)
    else:
        from src.income_final_analysis import summarize, verify
        {'summarize': summarize, 'verify': verify}[args.stage](config)
