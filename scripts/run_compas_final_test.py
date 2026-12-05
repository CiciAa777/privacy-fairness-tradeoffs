"""Freeze first, then evaluate/report the approved complete COMPAS test study."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

if __name__ == '__main__':
    from restore_compas_protocol_config import main as restore_config
    restore_config()
    from src.compas_baselines import read
    from src.compas_final_test import CONFIG,freeze,evaluate
    from src.compas_final_analysis import summarize,report
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',required=True,choices=['freeze','evaluate','summarize','report'])
    stage = parser.parse_args().stage
    {'freeze':freeze,'evaluate':evaluate,'summarize':summarize,'report':report}[stage](read(CONFIG))
