"""Analyze/verify the completed development grid without fitting any model."""
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from src.race_lfr_mlp import CONFIG
    from src.race_lfr_mlp_analysis import summarize, verify
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=['summarize', 'verify'], required=True)
    args = parser.parse_args()
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    {'summarize': summarize, 'verify': verify}[args.stage](config)
