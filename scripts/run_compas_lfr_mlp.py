"""Freeze/prepare, train, summarize or report the approved COMPAS LFR C2 grid."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from restore_compas_protocol_config import main as restore_config
    restore_config()
    from src.compas_baselines import read
    from src.compas_lfr_mlp import CONFIG, prepare, train, privacy_composition
    from src.compas_lfr_mlp_analysis import summarize, report
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', required=True, choices=['prepare', 'train', 'privacy', 'summarize', 'report'])
    parser.add_argument('--policy', choices=['sex_weight0', 'sex_weight1', 'race_weight0', 'race_weight1'])
    args = parser.parse_args()
    if args.policy and args.stage != 'train':
        parser.error('--policy only selects an approved training subset')
    config = read(CONFIG)
    if args.stage == 'train':
        train(config, args.policy)
    else:
        {'prepare': prepare, 'privacy': privacy_composition, 'summarize': summarize, 'report': report}[args.stage](config)
