"""Run the separately approved COMPAS clipping sweep."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from restore_compas_protocol_config import main as restore_config
    restore_config()
    from src.compas_clipping import CONFIG, prepare, read, train
    from src.compas_clipping_analysis import report, summarize
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=['prepare', 'train', 'summarize', 'report'], required=True)
    stage = parser.parse_args().stage
    {'prepare': prepare, 'train': train, 'summarize': summarize, 'report': report}[stage](read(CONFIG))
