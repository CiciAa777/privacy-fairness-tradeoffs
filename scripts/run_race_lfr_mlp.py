"""Approved four-reference/60-MLP race-LFR grid, with strict public gate."""
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from src.race_lfr_mlp import CONFIG, freeze, fit_reference, verify_reference, prepare, train, privacy_composition
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', required=True, choices=['freeze', 'reference', 'verify-reference', 'prepare', 'train', 'privacy'])
    parser.add_argument('--dataset', choices=['employment', 'income'])
    parser.add_argument('--policy', choices=['race_lfr_az0', 'race_lfr_az1', 'race_lfr_az10'])
    args = parser.parse_args()
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    if args.stage == 'freeze':
        freeze(config)
    elif args.stage == 'reference':
        for task in config['datasets']:
            fit_reference(config, task)
        verify_reference(config)
    elif args.stage == 'verify-reference':
        verify_reference(config)
    elif args.stage in ['prepare', 'train']:
        for task in ([args.dataset] if args.dataset else config['datasets']):
            prepare(config, task) if args.stage == 'prepare' else train(config, task, args.policy)
    elif args.stage == 'privacy':
        print(json.dumps(privacy_composition(config), indent=2))
