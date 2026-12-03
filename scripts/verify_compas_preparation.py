"""Reconstruct approved COMPAS rows, splits and all encoded matrices independently."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.controlled_data import digest, json_write, sha

ROLES = ['reference', 'train', 'development', 'calibration', 'test']
NUMERIC = ['age', 'juv_fel_count', 'juv_misd_count', 'juv_other_count', 'priors_count']
CATEGORICAL = ['sex', 'race', 'c_charge_degree']
FEATURES = ['age', 'sex', 'race', 'juv_fel_count', 'juv_misd_count', 'juv_other_count', 'priors_count', 'c_charge_degree']


def main(prior_snapshot=None):
    config = json.loads((ROOT/'configs/compas.json').read_text())
    receipt = json.loads((ROOT/config['source_receipt']).read_text())
    out = ROOT/'data/compas/processed'
    audit = ROOT/'results/compas/data_audit'
    manifest = json.loads((out/'manifest.json').read_text())
    assert config['preparation_authorized'] and config['status'] == 'approved_compas_data_preparation'
    assert not any(config[k] for k in ['training_authorized', 'calibration_fitting_authorized', 'test_evaluation_authorized'])
    assert manifest['approved_definition'] == config
    for name, checksum in manifest['code_sha256'].items():
        assert sha(ROOT/name) == checksum
    assert sha(ROOT/receipt['raw_path']) == receipt['sha256'] == manifest['source_sha256']
    for name, checksum in json.loads((out/'local_validation.json').read_text())['file_sha256'].items():
        assert sha(out/name) == checksum
    original = pd.read_csv(ROOT/receipt['raw_path'])
    selected = original.loc[original.days_b_screening_arrest.ge(-30) & original.days_b_screening_arrest.le(30)
        & original.is_recid.ne(-1) & original.c_charge_degree.ne('O')
        & original.score_text.notna() & original.score_text.ne('N/A')].copy()
    assert original.shape == (7214, 53) and len(selected) == 6172 and selected.id.is_unique
    cohort = pd.read_csv(out/'cohort.csv')
    pd.testing.assert_frame_equal(cohort[['row_id', 'two_year_recid']+FEATURES].reset_index(drop=True),
        selected[['id', 'two_year_recid']+FEATURES].rename(columns={'id': 'row_id'}).reset_index(drop=True), check_dtype=False)
    np.testing.assert_array_equal(cohort.Y, selected.two_year_recid)
    assert set(cohort.race) == set(selected.race) and len(set(cohort.race)) == 6
    assert cohort.row_id.is_unique and set(cohort.split) == set(ROLES)
    y = selected.two_year_recid.to_numpy()
    sizes = [617, 3086, 617, 617, 1235]
    fractions = [n*int(y.sum())/len(y) for n in sizes]
    positive_counts = [int(v) for v in fractions]
    for i in sorted(range(5), key=lambda i: (-(fractions[i]-positive_counts[i]), i))[:int(y.sum())-sum(positive_counts)]:
        positive_counts[i] += 1
    rng = np.random.default_rng(285)
    pools = [rng.permutation(np.flatnonzero(y == value)) for value in [0, 1]]
    offsets = [0, 0]
    expected_ids = {}
    for i, role in enumerate(ROLES):
        counts = [sizes[i]-positive_counts[i], positive_counts[i]]
        row_positions = np.r_[pools[0][offsets[0]:offsets[0]+counts[0]], pools[1][offsets[1]:offsets[1]+counts[1]]]
        offsets = [offsets[j]+counts[j] for j in [0, 1]]
        expected_ids[role] = selected.iloc[rng.permutation(row_positions)].id.to_numpy()
    data = {}
    for i, role in enumerate(ROLES):
        meta = pd.read_csv(out/f'metadata_{role}.csv')
        np.testing.assert_array_equal(meta.row_id, expected_ids[role])
        assert (len(meta), int(meta.Y.sum())) == (sizes[i], positive_counts[i])
        raw_rows = selected.set_index('id').loc[meta.row_id]
        np.testing.assert_array_equal(meta[['Y', 'sex', 'race']], raw_rows[['two_year_recid', 'sex', 'race']])
        assert cohort.set_index('row_id').loc[meta.row_id, 'split'].eq(role).all()
        data[role] = (meta, raw_rows)
    sets = {role: set(meta.row_id) for role, (meta, _) in data.items()}
    assert all(sets[a].isdisjoint(sets[b]) for a, b in combinations(ROLES, 2))
    assert set.union(*sets.values()) == set(selected.id)
    transformer = joblib.load(out/'preprocessor.joblib')
    assert transformer.feature_names_in_.tolist() == FEATURES
    numeric = data['reference'][1][NUMERIC].to_numpy(dtype=float)
    means, scales = numeric.mean(axis=0), numeric.std(axis=0, ddof=0)
    scales[scales == 0] = 1
    scaler = transformer.named_transformers_['numeric']
    np.testing.assert_allclose(scaler.mean_, means, atol=1e-12)
    np.testing.assert_allclose(scaler.scale_, scales, atol=1e-12)
    assert scaler.n_samples_seen_ == 617
    categories = {col: sorted(data['reference'][1][col].unique().tolist()) for col in CATEGORICAL}
    assert categories == manifest['reference_categories']
    assert transformer.transformers_[0][2] == NUMERIC and transformer.transformers_[1][2] == CATEGORICAL
    for col, observed in zip(CATEGORICAL, transformer.named_transformers_['categories'].categories_):
        np.testing.assert_array_equal(observed, categories[col])
    expected_names = ['numeric__'+col for col in NUMERIC]+['categories__'+col+'_'+value for col in CATEGORICAL for value in categories[col]]
    assert expected_names == transformer.get_feature_names_out().tolist() == manifest['encoded_features']
    total_values = 0
    for role, (meta, rows) in data.items():
        numeric_part = (rows[NUMERIC].to_numpy(dtype=float)-means)/scales
        category_part = [np.column_stack([rows[col].eq(value).to_numpy(dtype=float) for value in categories[col]]) for col in CATEGORICAL]
        expected = np.column_stack([numeric_part]+category_part).astype(np.float32)
        actual = np.load(out/f'X_{role}.npy', allow_pickle=False)
        assert actual.dtype == np.float32 and actual.shape == expected.shape == (len(meta), manifest['encoded_dimension'])
        assert np.isfinite(actual).all()
        np.testing.assert_allclose(actual, expected, atol=1e-7, rtol=1e-6)
        total_values += actual.size
    support = pd.read_csv(audit/'split_group_support.csv')
    assert len(support) == 100
    for _, row in support.iterrows():
        meta = data[row.split][0]
        if row.attribute == 'race_sex':
            race, sex = row.group.split(' | ')
            mask = meta.race.eq(race) & meta.sex.eq(sex)
        else:
            mask = meta[row.attribute].eq(row.group)
        chosen = meta.loc[mask]
        positive, negative = int(chosen.Y.sum()), int((chosen.Y == 0).sum())
        assert [row.n, row.positives, row.negatives] == [len(chosen), positive, negative]
        assert bool(row.any_true_label_denominator_below_30) == (min(positive, negative) < 30)
        np.testing.assert_allclose(row.positive_rate, positive/len(chosen) if len(chosen) else np.nan, atol=1e-12, equal_nan=True)
    prior_count = None
    prior_digest = None
    if prior_snapshot:
        snapshot = Path(prior_snapshot)
        previous = json.loads(snapshot.read_text())
        for name, checksum in previous.items():
            assert sha(ROOT/name) == checksum, name
        prior_count, prior_digest = len(previous), sha(snapshot)
    assert not list((ROOT/'results/compas').rglob('model.pt'))
    assert not list((ROOT/'results/compas').rglob('private_attempt.json'))
    assert not manifest['model_training_started'] and not manifest['calibration_rule_fitted'] and not manifest['test_model_evaluation']
    assert not list(ROOT.glob('results/compas/**/*predictions.csv'))
    checks = dict(passed=True, raw_source_hash_verified=True, cohort_rows=6172, source_exclusions=1042,
        original_Y_and_protected_labels_preserved=True, all_six_races_retained=True,
        disjoint_complete_person_roles=True, split_seed=285, label_stratification_reproduced=True,
        split_counts=dict(zip(ROLES, sizes)), split_positive_counts=dict(zip(ROLES, positive_counts)),
        reference_only_numeric_means_and_scales_verified=True, reference_only_categorical_vocabularies_verified=True,
        independent_encoded_matrices=5, independent_encoded_values=total_values, encoded_dimension=manifest['encoded_dimension'],
        predictor_target_id_and_risk_score_leakage=False, group_support_rows_verified=100,
        prior_result_files_unchanged=prior_count, prior_snapshot_sha256=prior_digest,
        data_stratification_and_validation_only=True, model_training_started=False,
        calibration_rule_fitted=False, test_model_evaluation=False, new_private_training_releases=0)
    json_write(audit/'preparation_validation.json', checks)
    print(json.dumps(checks, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prior-snapshot', help='Optional locally captured result-file hash map from before preparation')
    main(parser.parse_args().prior_snapshot)
