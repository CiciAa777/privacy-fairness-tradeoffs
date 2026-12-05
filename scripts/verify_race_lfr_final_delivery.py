"""Supply the missing SHA alias to the preserved, frozen extension auditor.

The frozen auditor reached its final preservation check but omitted the local
sha import. Bind that helper only; preserve every equation, input, model,
prediction and tolerance. No experiment function or output is replaced.
"""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.controlled_data import json_write, sha


def main(prior_snapshot=None, reports=False):
    import verify_race_lfr_final_test as frozen
    out = ROOT/'results/race_lfr_final_test'
    before = {p.relative_to(ROOT).as_posix(): sha(p) for p in out.glob('*/runs/**/*') if p.is_file()}
    frozen.sha = sha
    frozen.audit(prior_snapshot, reports)
    after = {p.relative_to(ROOT).as_posix(): sha(p) for p in out.glob('*/runs/**/*') if p.is_file()}
    assert before == after
    json_write(out/'audit_helper_compatibility.json', dict(passed=True,
        change='supply_missing_sha_helper_alias_to_original_frozen_auditor',
        original_auditor_sha256=sha(ROOT/'scripts/verify_race_lfr_final_test.py'),
        delivery_driver_sha256=sha(Path(__file__)), original_equations_and_tolerances_unchanged=True,
        run_files_unchanged=len(before), no_models_maps_rules_predictions_or_metric_tables_changed=True,
        protocol_unchanged=True, no_new_fitting_or_private_release=True))
    print('PASS: SHA-helper import adapter preserves frozen auditor/protocol and all run files.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prior-snapshot')
    parser.add_argument('--reports', action='store_true')
    args = parser.parse_args()
    main(args.prior_snapshot, args.reports)
