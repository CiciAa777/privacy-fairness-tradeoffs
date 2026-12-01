"""Prepare Income only after explicit approval of its definitions and preprocessing."""
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.income_data import prepare

if __name__=='__main__':
    prepare(json.loads((ROOT/'configs/income.json').read_text(encoding='utf-8')))
