"""Approved 12-fit public race-LFR stability stage; no downstream training."""
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from src.race_lfr_stability import CONFIG, freeze, run_cell, summarize, verify
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', required=True, choices=['freeze', 'run', 'summarize', 'verify'])
    parser.add_argument('--dataset', choices=['employment', 'income'])
    parser.add_argument('--seed', type=int, choices=[123, 285])
    args = parser.parse_args()
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    if args.stage == 'freeze':
        freeze(config)
    elif args.stage == 'run':
        for task in ([args.dataset] if args.dataset else config['datasets']):
            for seed in ([args.seed] if args.seed else config['new_initialization_seeds']):
                run_cell(config, task, seed)
    elif args.stage == 'summarize':
        summarize(config)
    else:
        verify(config)
