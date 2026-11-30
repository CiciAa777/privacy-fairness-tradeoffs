"""Run the approved 12-fit, reference-only LFR stability study."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from src.lfr_stability import run, summarize, verify
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=['run', 'summarize', 'verify'], required=True)
    parser.add_argument('--config', type=Path, default=ROOT/'configs/lfr_reference_stability.json')
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding='utf-8'))
    {'run': run, 'summarize': summarize, 'verify': verify}[args.stage](config)
