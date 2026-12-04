"""Run the separate, fixed COMPAS Phase 1 baseline protocol."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from src.compas_baselines import CONFIG, prepare, read, report, summarize, train
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', required=True, choices=['prepare', 'train', 'summarize', 'report'])
    args = parser.parse_args()
    {'prepare': prepare, 'train': train, 'summarize': summarize, 'report': report}[args.stage](read(CONFIG))
