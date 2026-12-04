"""Freeze, fit or report the four approved full-reference COMPAS LFR maps."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from restore_compas_protocol_config import main as restore_config
    restore_config()
    from src.compas_lfr_pilot import read
    from src.compas_lfr_reference import CONFIG, prepare, run, summarize, report
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', required=True, choices=['prepare', 'run', 'summarize', 'report'])
    stage = parser.parse_args().stage
    {'prepare': prepare, 'run': run, 'summarize': summarize, 'report': report}[stage](read(CONFIG))
