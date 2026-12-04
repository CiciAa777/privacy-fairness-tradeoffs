"""Prepare the explicitly approved one-patient Diabetes130 cohort; no training."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from src.diabetes130_data import CONFIG, prepare
    prepare(json.loads(CONFIG.read_text(encoding='utf-8')))
