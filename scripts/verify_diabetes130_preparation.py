"""Independently reconstruct approved Diabetes130 patients, roles and matrices."""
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
NUMERIC = ['time_in_hospital', 'num_lab_procedures', 'num_procedures', 'num_medications',
    'number_outpatient', 'number_emergency', 'number_inpatient', 'number_diagnoses']
CATEGORICAL = ['race', 'gender', 'age', 'admission_type_id', 'discharge_disposition_id',
    'admission_source_id', 'primary_diagnosis_group', 'max_glu_serum', 'A1Cresult', 'insulin', 'change', 'diabetesMed']


def clinical_group(code):
    """Scalar reading of fixed Strack Table 2; independent of the producer."""
    value = str(code).strip()
    if value in ['', '?']:
        return 'Unknown'
    if value.startswith(('E', 'V')):
        return 'Other'
    number = int(float(value))
    if 390 <= number <= 459 or number == 785:
        return 'Circulatory'
    if 460 <= number <= 519 or number == 786:
        return 'Respiratory'
    if 520 <= number <= 579 or number == 787:
        return 'Digestive'
    if number == 250:
        return 'Diabetes'
    if 800 <= number <= 999:
        return 'Injury'
    if 710 <= number <= 739:
        return 'Musculoskeletal'
    if 580 <= number <= 629 or number == 788:
        return 'Genitourinary'
    if 140 <= number <= 239:
        return 'Neoplasms'
    return 'Other'


def main(prior_snapshot=None):
    config = json.loads((ROOT/'configs/diabetes130.json').read_text())
    receipt = json.loads((ROOT/config['source_receipt']).read_text())
    out, audit = ROOT/'data/diabetes130/processed', ROOT/'results/diabetes130/data_audit'
    manifest = json.loads((out/'manifest.json').read_text())
    assert config['preparation_authorized'] and config['status'] == 'approved_diabetes130_data_preparation'
    assert not any(config[k] for k in ['training_authorized', 'calibration_fitting_authorized', 'test_evaluation_authorized'])
    assert manifest['approved_definition'] == config
    for name, checksum in manifest['code_sha256'].items():
        assert sha(ROOT/name) == checksum
    assert sha(ROOT/receipt['archive_path']) == receipt['archive_sha256'] == manifest['archive_sha256']
    for record in receipt['files'].values():
        assert sha(ROOT/record['path']) == record['sha256']
    assert receipt['files']['diabetic_data.csv']['sha256'] == manifest['source_sha256']
    expected_request = digest(dict(approved_definition=config, source_sha256=manifest['source_sha256'], code_sha256=manifest['code_sha256']))
    assert manifest['preparation_request_sha256'] == expected_request
    files = json.loads((out/'local_validation.json').read_text())['file_sha256']
    assert len(files) == 13 and len(list(out.iterdir())) == 14
    for name, checksum in files.items():
        assert sha(out/name) == checksum
    raw = pd.read_csv(ROOT/receipt['files']['diabetic_data.csv']['path'], keep_default_na=False)
    assert raw.shape == (101766, 50) and raw.encounter_id.is_unique and raw.patient_nbr.nunique() == 71518
    first = raw.loc[raw.encounter_id.eq(raw.groupby('patient_nbr').encounter_id.transform('min'))]
    np.testing.assert_array_equal(first.patient_nbr, raw.patient_nbr.drop_duplicates())
    alive = first.loc[~first.discharge_disposition_id.isin([11, 13, 14, 19, 20, 21])]
    selected = alive.loc[alive.gender.isin(['Female', 'Male'])].copy().reset_index(drop=True)
    assert (len(first), len(alive), len(selected)) == (71518, 69973, 69970)
    assert manifest['discarded_repeat_encounters'] == len(raw)-len(first) == 30248
    assert manifest['excluded_death_hospice_first_records'] == len(first)-len(alive) == 1545
    assert manifest['excluded_invalid_gender_first_records'] == len(alive)-len(selected) == 3
    assert manifest['total_excluded_first_records'] == len(first)-len(selected) == 1548
    cohort = pd.read_csv(out/'cohort.csv', keep_default_na=False, dtype={col: str for col in CATEGORICAL})
    np.testing.assert_array_equal(cohort.row_id, selected.patient_nbr)
    np.testing.assert_array_equal(cohort.encounter_id, selected.encounter_id)
    np.testing.assert_array_equal(cohort.readmitted, selected.readmitted)
    np.testing.assert_array_equal(cohort.Y, selected.readmitted.eq('<30').astype(int))
    assert cohort.row_id.is_unique and int(cohort.Y.sum()) == 6277 and set(cohort.split) == set(ROLES)
    assert len(config['features']) == 20 and set(config['features']) == set(NUMERIC+CATEGORICAL)
    assert not set(config['features']) & {'patient_nbr', 'row_id', 'encounter_id', 'Y', 'readmitted', 'readmit_binary', 'readmit_30_days', 'diag_1'}
    # Original diag_1 remains traceable outside the model matrix.
    np.testing.assert_array_equal(cohort.diag_1.astype(str), selected.diag_1.astype(str))
    expected_frame = selected[config['raw_feature_sources']].copy()
    expected_frame['primary_diagnosis_group'] = selected.diag_1.map(clinical_group)
    for col in CATEGORICAL:
        values = expected_frame[col].astype(str).str.strip().replace({'?': 'Unknown', '': 'Unknown'})
        if col in ['max_glu_serum', 'A1Cresult']:
            values = values.replace({'None': 'Not_measured'})
        expected_frame[col] = values
    expected_frame = expected_frame[config['features']]
    pd.testing.assert_frame_equal(cohort[config['features']], expected_frame, check_dtype=False)
    assert set(cohort.race) == {'AfricanAmerican', 'Asian', 'Caucasian', 'Hispanic', 'Other', 'Unknown'}
    assert int(cohort.race.eq('Unknown').sum()) == 1916
    assert int(cohort.primary_diagnosis_group.eq('Unknown').sum()) == 10
    assert set(cohort.age) == {f'[{a}-{a+10})' for a in range(0, 100, 10)}
    lab_counts = {col: int(cohort[col].eq('Not_measured').sum()) for col in ['max_glu_serum', 'A1Cresult']}
    assert lab_counts == manifest['lab_Not_measured_counts'] == {'max_glu_serum': 66622, 'A1Cresult': 57125}
    y = cohort.Y.to_numpy()
    sizes = [6997, 34985, 6997, 6997, 13994]
    fractions = [size*int(y.sum())/len(y) for size in sizes]
    positives = [int(value) for value in fractions]
    for i in sorted(range(5), key=lambda i: (-(fractions[i]-positives[i]), i))[:int(y.sum())-sum(positives)]:
        positives[i] += 1
    assert positives == [628, 3138, 628, 628, 1255]
    rng = np.random.default_rng(285)
    pools = [rng.permutation(np.flatnonzero(y == label)) for label in [0, 1]]
    offsets = [0, 0]
    data = {}
    for i, role in enumerate(ROLES):
        counts = [sizes[i]-positives[i], positives[i]]
        indices = np.r_[pools[0][offsets[0]:offsets[0]+counts[0]], pools[1][offsets[1]:offsets[1]+counts[1]]]
        offsets = [offsets[j]+counts[j] for j in [0, 1]]
        rows = cohort.iloc[rng.permutation(indices)]
        meta = pd.read_csv(out/f'metadata_{role}.csv')
        pd.testing.assert_frame_equal(meta, rows[['row_id', 'encounter_id', 'Y', 'race', 'gender']].reset_index(drop=True), check_dtype=False)
        assert rows.split.eq(role).all() and (len(rows), int(rows.Y.sum())) == (sizes[i], positives[i])
        data[role] = rows
    sets = {role: set(rows.row_id) for role, rows in data.items()}
    assert all(sets[a].isdisjoint(sets[b]) for a, b in combinations(ROLES, 2))
    assert set.union(*sets.values()) == set(selected.patient_nbr)
    transformer = joblib.load(out/'preprocessor.joblib')
    assert transformer.feature_names_in_.tolist() == config['features']
    reference = data['reference']
    means, scales = reference[NUMERIC].mean().to_numpy(), reference[NUMERIC].std(ddof=0).to_numpy(copy=True)
    scales[scales == 0] = 1
    scaler = transformer.named_transformers_['numeric']
    np.testing.assert_allclose(scaler.mean_, means, atol=1e-12)
    np.testing.assert_allclose(scaler.scale_, scales, atol=1e-12)
    np.testing.assert_allclose(manifest['numeric_scaler_mean'], means, atol=1e-12)
    np.testing.assert_allclose(manifest['numeric_scaler_scale'], scales, atol=1e-12)
    assert scaler.n_samples_seen_ == 6997
    categories = {col: sorted(reference[col].astype(str).unique().tolist()) for col in CATEGORICAL}
    assert categories == manifest['reference_categories']
    assert transformer.transformers_[0][2] == NUMERIC and transformer.transformers_[1][2] == CATEGORICAL
    for col, values in zip(CATEGORICAL, transformer.named_transformers_['categories'].categories_):
        np.testing.assert_array_equal(values, categories[col])
    expected_names = ['numeric__'+col for col in NUMERIC]+['categories__'+col+'_'+value for col in CATEGORICAL for value in categories[col]]
    assert expected_names == transformer.get_feature_names_out().tolist() == manifest['encoded_features']
    assert len(expected_names) == manifest['encoded_dimension'] == 88
    total_values, unseen = 0, []
    for role, rows in data.items():
        numeric = (rows[NUMERIC].to_numpy(dtype=float)-means)/scales
        categorical = [np.column_stack([rows[col].astype(str).eq(value).to_numpy(dtype=float) for value in categories[col]]) for col in CATEGORICAL]
        expected = np.column_stack([numeric]+categorical).astype(np.float32)
        actual = np.load(out/f'X_{role}.npy', allow_pickle=False)
        assert actual.dtype == np.float32 and actual.shape == expected.shape == (len(rows), 88)
        assert np.isfinite(actual).all()
        np.testing.assert_allclose(actual, expected, atol=1e-7, rtol=1e-6)
        total_values += actual.size
        for col in CATEGORICAL:
            observed = rows[col].astype(str)
            for value, count in observed.loc[~observed.isin(categories[col])].value_counts().items():
                unseen.append(dict(split=role, feature=col, value=value, n=int(count)))
    unseen_table = pd.read_csv(audit/'reference_unseen_categories.csv', dtype={'value': str})
    pd.testing.assert_frame_equal(unseen_table, pd.DataFrame(unseen, columns=['split', 'feature', 'value', 'n']))
    split_counts = pd.read_csv(audit/'split_counts.csv')
    assert split_counts.split.tolist() == ROLES and split_counts.n.tolist() == sizes and split_counts.positives.tolist() == positives
    np.testing.assert_allclose(split_counts.positive_rate, np.array(positives)/sizes, atol=1e-12)
    support = pd.read_csv(audit/'split_group_support.csv')
    assert len(support) == 100 and not support.duplicated(['split', 'attribute', 'group']).any()
    for _, row in support.iterrows():
        rows = data[row.split]
        if row.attribute == 'race_gender':
            race, gender = row.group.split(' | ')
            rows = rows.loc[rows.race.eq(race) & rows.gender.eq(gender)]
        else:
            rows = rows.loc[rows[row.attribute].eq(row.group)]
        positive, negative = int(rows.Y.sum()), int(rows.Y.eq(0).sum())
        assert [row.n, row.positives, row.negatives] == [len(rows), positive, negative]
        assert bool(row.any_true_label_denominator_below_30) == (min(positive, negative) < 30)
        assert bool(row.headline_group) == (row.attribute == 'gender' or row.attribute == 'race' and row.group in ['AfricanAmerican', 'Caucasian'])
        np.testing.assert_allclose(row.positive_rate, positive/len(rows) if len(rows) else np.nan, atol=1e-12, equal_nan=True)
    prior_count, prior_digest = None, None
    if prior_snapshot:
        snapshot = Path(prior_snapshot)
        previous = json.loads(snapshot.read_text())
        for name, checksum in previous.items():
            assert sha(ROOT/name) == checksum, name
        prior_count, prior_digest = len(previous), sha(snapshot)
    assert not list((ROOT/'results/diabetes130').rglob('model.pt'))
    assert not list((ROOT/'results/diabetes130').rglob('private_attempt.json'))
    assert not list(ROOT.glob('results/diabetes130/**/*predictions.csv'))
    assert not any(manifest[k] for k in ['model_training_started', 'calibration_rule_fitted', 'test_model_evaluation'])
    checks = dict(passed=True, original_archive_and_csv_hashes_verified=True, cohort_rows=69970, unique_patients=69970,
        first_source_record_and_minimum_encounter_id_verified=True, repeat_encounters_removed=30248,
        excluded_death_hospice_first_records=1545, excluded_invalid_gender_first_records=3,
        original_outcome_and_protected_values_preserved_by_approved_mapping=True, early_readmission_positives=6277,
        original_age_bands_retained=10, known_races_retained=5, unknown_race_rows=1916, fixed_diagnosis_groups_verified=True,
        lab_Not_measured_counts=lab_counts, disjoint_complete_patient_roles=True, split_seed=285,
        exact_label_stratification_and_order_verified=True, split_counts=dict(zip(ROLES, sizes)),
        split_positive_counts=dict(zip(ROLES, positives)), reference_only_scaling_and_categories_verified=True,
        independent_encoded_matrices=5, independent_encoded_values=total_values, encoded_dimension=88,
        reference_unseen_category_rows_verified=len(unseen), group_support_rows_verified=100,
        predictor_target_or_identifier_leakage=False, oversampling_or_rebalancing=False,
        prior_result_files_unchanged=prior_count, prior_snapshot_sha256=prior_digest,
        data_preparation_and_checks_only=True, model_training_started=False, calibration_rule_fitted=False,
        test_model_evaluation=False, new_private_training_releases=0)
    json_write(audit/'preparation_validation.json', checks)
    print(json.dumps(checks, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prior-snapshot', help='Optional locally captured result-file hashes from before preparation')
    main(parser.parse_args().prior_snapshot)
