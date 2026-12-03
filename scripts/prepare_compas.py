"""Prepare COMPAS only under the explicitly approved data definitions."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from src.compas_data import CONFIG, prepare
    prepare(json.loads(CONFIG.read_text(encoding='utf-8')))
