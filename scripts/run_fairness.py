"""Run approved frozen-model EO or summarize its completed five-seed comparisons."""
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=['run', 'summarize', 'verify'], required=True)
    parser.add_argument('--config', type=Path, default=ROOT/'configs/fairness_interventions.json')
    parser.add_argument('--seeds', nargs='+', type=int)
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding='utf-8'))
    if args.seeds and not set(args.seeds) <= set(config['model_seeds']):
        parser.error('Prespecify seeds in the configuration first')
    if args.stage=='run':
        from src.fairness_interventions import run_study
        run_study(config, args.seeds)
    else:
        from src.fairness_analysis import summarize, verify
        (summarize if args.stage=='summarize' else verify)(config)
