"""Run only the approved race LFR public pilot, then stop for review."""
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from src.race_lfr_reference import CONFIG, freeze, run_task, summarize, verify
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', required=True, choices=['freeze', 'run', 'summarize', 'verify'])
    parser.add_argument('--dataset', choices=['employment', 'income'])
    args = parser.parse_args()
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    if args.stage == 'freeze':
        freeze(config)
    elif args.stage == 'run':
        for task in ([args.dataset] if args.dataset else config['datasets']):
            run_task(config, task)
    elif args.stage == 'summarize':
        summarize(config)
    else:
        verify(config)
