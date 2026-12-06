"""Public-reference fixed-SGD diagnostics; no retraining or test scoring stage."""
import argparse
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
if __name__=='__main__':
    from src.reference_gradient_groups import CONFIG,read,freeze,run
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--stage',required=True,choices=['freeze','run'])
    args=parser.parse_args();{'freeze':freeze,'run':run}[args.stage](read(CONFIG))
