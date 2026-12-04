"""Approved one-patient Diabetes130 preparation, with reference-only fitting."""
from itertools import combinations
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .compas_data import fixed_splits, ROLES
from .controlled_data import digest, json_write, sha

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'configs/diabetes130.json'
OUT = ROOT/'data/diabetes130/processed'
AUDIT = ROOT/'results/diabetes130/data_audit'
NUMERIC = ['time_in_hospital', 'num_lab_procedures', 'num_procedures', 'num_medications',
    'number_outpatient', 'number_emergency', 'number_inpatient', 'number_diagnoses']
FEATURES = ['race', 'gender', 'age', 'admission_type_id', 'discharge_disposition_id', 'admission_source_id',
    'time_in_hospital', 'num_lab_procedures', 'num_procedures', 'num_medications', 'number_outpatient',
    'number_emergency', 'number_inpatient', 'number_diagnoses', 'primary_diagnosis_group',
    'max_glu_serum', 'A1Cresult', 'insulin', 'change', 'diabetesMed']
RAW_FEATURES = ['diag_1' if col == 'primary_diagnosis_group' else col for col in FEATURES]
CATEGORICAL = [col for col in FEATURES if col not in NUMERIC]
RACES = ['AfricanAmerican', 'Asian', 'Caucasian', 'Hispanic', 'Other', 'Unknown']
GENDERS = ['Female', 'Male']
END_OF_LIFE = [11, 13, 14, 19, 20, 21]
SOURCE_SHA = '0689e7ec031237dc63031b938805c48377748761a3b26acab621567afa24df97'
DIAGNOSIS_RULES = dict(source='Strack et al. 2014 Table 2, doi:10.1155/2014/781670',
    policy='fixed published groups; do not learn groups from cohort frequencies',
    Circulatory='390-459 or 785', Respiratory='460-519 or 786', Digestive='520-579 or 787',
    Diabetes='250.xx', Injury='800-999', Musculoskeletal='710-739', Genitourinary='580-629 or 788',
    Neoplasms='140-239', Other='remaining observed codes including E/V codes', Unknown='question mark or blank only')


def validate(config):
    if config.get('status') != 'approved_diabetes130_data_preparation' or config.get('preparation_authorized') is not True:
        raise ValueError('Explicit Diabetes130 preprocessing approval is required.')
    required = dict(prediction_time='at discharge from the selected index encounter',
        patient_unit='one first available source encounter per patient', exclude_discharge_codes=END_OF_LIFE,
        valid_gender_categories=GENDERS, expected_cohort_rows=69970, extra_age_restriction=None,
        target='Y = 1 iff readmitted == <30; Y = 0 for >30 or NO', favorable_label=0,
        protected_attributes=['race', 'gender'], population_races='all five known original race categories plus explicit Unknown',
        headline_race_groups=['AfricanAmerican', 'Caucasian'], protected_attributes_included_as_predictors=True,
        features=FEATURES, raw_feature_sources=RAW_FEATURES, numeric_features=NUMERIC,
        age_encoding='retain all ten original categorical bands', primary_diagnosis=DIAGNOSIS_RULES,
        missing_categories='true question-mark/blank values become Unknown; do not infer race or drop patients for missing diagnosis',
        lab_None='keep as Not_measured in max_glu_serum/A1Cresult; never numeric-impute it',
        numeric_encoding='standardize_using_reference_only', categorical_encoding='one_hot_using_reference_only; ignore_unseen_categories',
        weighted_training_or_metrics=False, resampling_or_class_rebalancing=False,
        split_policy='label_stratified_independent_patients', split_seed=285,
        split_ratios=dict(zip(ROLES, [.1, .5, .1, .1, .2])),
        split_integer_policy='floor first four role sizes; test gets remaining rows; largest-remainder positive-label quotas; ties use listed role order')
    for key, value in required.items():
        if config.get(key) != value:
            raise ValueError(f'Unapproved Diabetes130 definition change: {key}')
    if any(config.get(k) is not False for k in ['training_authorized', 'calibration_fitting_authorized', 'test_evaluation_authorized']):
        raise ValueError('This config authorizes data preparation only; review model settings separately.')


def source(config):
    receipt = json.loads((ROOT/config['source_receipt']).read_text())
    assert sha(ROOT/receipt['archive_path']) == receipt['archive_sha256']
    for record in receipt['files'].values():
        assert sha(ROOT/record['path']) == record['sha256']
    assert receipt['files']['diabetic_data.csv']['sha256'] == SOURCE_SHA
    return ROOT/receipt['files']['diabetic_data.csv']['path'], receipt


def diagnosis_groups(values):
    """Fixed Table-2 ICD9 categories; no frequencies or outcomes enter recoding."""
    values = values.astype('string').str.strip()
    missing = values.isna() | values.isin(['', '?'])
    valid = values.str.fullmatch(r'(?:[EV]?\d{1,3})(?:\.\d+)?', na=False)
    if (~missing & ~valid).any():
        raise ValueError('Unexpected primary-diagnosis syntax; inspect instead of silently grouping it.')
    integer = np.floor(pd.to_numeric(values, errors='coerce').fillna(-1).to_numpy(dtype=float)).astype(int)
    result = np.full(len(values), 'Other', dtype=object)
    for label, low, high, extra in [('Circulatory', 390, 459, 785), ('Respiratory', 460, 519, 786),
            ('Digestive', 520, 579, 787), ('Diabetes', 250, 250, -2), ('Injury', 800, 999, -2),
            ('Musculoskeletal', 710, 739, -2), ('Genitourinary', 580, 629, 788), ('Neoplasms', 140, 239, -2)]:
        result[((integer >= low) & (integer <= high)) | (integer == extra)] = label
    result[missing.to_numpy(dtype=bool)] = 'Unknown'
    return pd.Series(result, index=values.index, dtype='string')


def approved_cohort(raw):
    assert raw.shape == (101766, 50) and raw.encounter_id.is_unique and raw.patient_nbr.nunique() == 71518
    assert set(raw.readmitted) == {'NO', '>30', '<30'}
    first = raw.drop_duplicates('patient_nbr', keep='first')
    minima = raw.groupby('patient_nbr').encounter_id.min()
    np.testing.assert_array_equal(first.encounter_id, minima.loc[first.patient_nbr])
    selected = first.loc[~first.discharge_disposition_id.isin(END_OF_LIFE) & first.gender.isin(GENDERS)].copy()
    assert len(selected) == selected.patient_nbr.nunique() == 69970
    assert int(selected.readmitted.eq('<30').sum()) == 6277
    cohort = selected[['patient_nbr', 'encounter_id', 'readmitted']+RAW_FEATURES].rename(columns={'patient_nbr': 'row_id'}).copy()
    cohort.insert(2, 'Y', cohort.readmitted.eq('<30').astype('int8'))
    cohort['primary_diagnosis_group'] = diagnosis_groups(cohort.diag_1)
    for col in CATEGORICAL:
        values = cohort[col].astype('string').str.strip()
        if col in ['max_glu_serum', 'A1Cresult']:
            values = values.replace({'None': 'Not_measured'})
        cohort[col] = values.mask(values.isna() | values.isin(['', '?']), 'Unknown')
    for col in NUMERIC:
        cohort[col] = pd.to_numeric(cohort[col], errors='raise')
    assert np.isfinite(cohort[NUMERIC].to_numpy(dtype=float)).all()
    assert set(cohort.race) == set(RACES) and set(cohort.gender) == set(GENDERS)
    assert set(cohort.age) == {f'[{i}-{i+10})' for i in range(0, 100, 10)}
    assert int(cohort.race.eq('Unknown').sum()) == 1916
    assert not cohort[FEATURES].isna().any().any()
    return cohort.reset_index(drop=True)


def code_identity():
    return {name: sha(ROOT/name) for name in ['src/diabetes130_data.py', 'src/compas_data.py',
        'src/controlled_data.py', 'scripts/prepare_diabetes130.py']}


def prepare(config):
    validate(config)
    path, receipt = source(config)
    request = digest(dict(approved_definition=config, source_sha256=SOURCE_SHA, code_sha256=code_identity()))
    if (OUT/'manifest.json').exists():
        previous = json.loads((OUT/'manifest.json').read_text())
        assert previous['preparation_request_sha256'] == request, 'Existing Diabetes130 definitions differ; do not overwrite saved roles.'
        for name, checksum in json.loads((OUT/'local_validation.json').read_text())['file_sha256'].items():
            assert sha(OUT/name) == checksum, name
        print('SKIP approved Diabetes130 preparation: saved files/definitions match.', flush=True)
        return previous
    if OUT.exists() and any(OUT.iterdir()):
        raise RuntimeError('Partial/unreceipted Diabetes130 preparation exists; inspect before regeneration.')
    raw = pd.read_csv(path, keep_default_na=False)
    cohort = approved_cohort(raw)
    frame = cohort[FEATURES].copy()
    forbidden = {'row_id', 'patient_nbr', 'encounter_id', 'Y', 'readmitted', 'readmit_binary', 'readmit_30_days', 'diag_1'}
    assert not (set(FEATURES) & forbidden)
    order = fixed_splits(cohort.Y, config['split_ratios'], config['split_seed'])
    assigned = np.full(len(cohort), '', dtype=object)
    for role, indices in order.items():
        assigned[indices] = role
    cohort.insert(1, 'split', assigned)
    sets = {role: set(cohort.iloc[indices].row_id) for role, indices in order.items()}
    assert all(sets[a].isdisjoint(sets[b]) for a, b in combinations(ROLES, 2))
    transformer = ColumnTransformer([
        ('numeric', StandardScaler(), NUMERIC),
        ('categories', OneHotEncoder(handle_unknown='ignore', sparse_output=False, dtype=np.float32), CATEGORICAL)
    ], sparse_threshold=0)
    transformer.fit(frame.iloc[order['reference']])
    names = transformer.get_feature_names_out().tolist()
    categories = {col: values.tolist() for col, values in zip(CATEGORICAL, transformer.named_transformers_['categories'].categories_)}
    OUT.mkdir(parents=True, exist_ok=True)
    AUDIT.mkdir(parents=True, exist_ok=True)
    cohort.to_csv(OUT/'cohort.csv', index=False)
    joblib.dump(transformer, OUT/'preprocessor.joblib')
    totals, support, unseen = [], [], []
    for role, indices in order.items():
        selected = cohort.iloc[indices]
        matrix = np.asarray(transformer.transform(frame.iloc[indices]), dtype=np.float32)
        assert np.isfinite(matrix).all() and matrix.shape == (len(indices), len(names))
        np.save(OUT/f'X_{role}.npy', matrix, allow_pickle=False)
        selected[['row_id', 'encounter_id', 'Y', 'race', 'gender']].to_csv(OUT/f'metadata_{role}.csv', index=False)
        totals.append(dict(split=role, n=len(selected), positives=int(selected.Y.sum()),
            negatives=int((selected.Y == 0).sum()), positive_rate=float(selected.Y.mean())))
        for col in CATEGORICAL:
            values = frame.iloc[indices][col]
            for value, count in values.loc[~values.isin(categories[col])].value_counts().items():
                unseen.append(dict(split=role, feature=col, value=str(value), n=int(count)))
        partitions = [('gender', [(g, selected.gender.eq(g)) for g in GENDERS]),
            ('race', [(r, selected.race.eq(r)) for r in RACES]),
            ('race_gender', [(r+' | '+g, selected.race.eq(r) & selected.gender.eq(g)) for r in RACES for g in GENDERS])]
        for attribute, groups in partitions:
            for group, mask in groups:
                rows = selected.loc[mask]
                positive, negative = int(rows.Y.sum()), int((rows.Y == 0).sum())
                support.append(dict(split=role, attribute=attribute, group=group, n=len(rows), positives=positive,
                    negatives=negative, positive_rate=float(rows.Y.mean()) if len(rows) else None,
                    any_true_label_denominator_below_30=min(positive, negative) < 30,
                    headline_group=(attribute == 'gender' or attribute == 'race' and group in config['headline_race_groups'])))
    pd.DataFrame(totals).to_csv(AUDIT/'split_counts.csv', index=False)
    pd.DataFrame(support).to_csv(AUDIT/'split_group_support.csv', index=False)
    pd.DataFrame(unseen, columns=['split', 'feature', 'value', 'n']).to_csv(AUDIT/'reference_unseen_categories.csv', index=False)
    pd.DataFrame([dict(feature=col, source_feature='diag_1' if col == 'primary_diagnosis_group' else col,
        encoding='reference_z_score' if col in NUMERIC else 'reference_one_hot',
        pre_encoding_Unknown=int(frame[col].astype('string').eq('Unknown').sum()),
        pre_encoding_Not_measured=int(frame[col].astype('string').eq('Not_measured').sum())) for col in FEATURES]).to_csv(AUDIT/'approved_predictors.csv', index=False)
    identity = dict(dataset='Diabetes130', source_sha256=SOURCE_SHA, patient_unit=config['patient_unit'],
        exclusions=END_OF_LIFE, target=config['target'], split_seed=285, split_policy=config['split_policy'],
        ordered_role_id_hashes={role: digest(cohort.iloc[indices].row_id.tolist()) for role, indices in order.items()})
    manifest = dict(dataset='Diabetes130', preparation_request_sha256=request, approved_definition=config,
        source_sha256=SOURCE_SHA, archive_sha256=receipt['archive_sha256'], code_sha256=code_identity(),
        data_identity=identity, data_signature=digest(identity),
        feature_signature=digest(dict(data_identity=identity, features=FEATURES, encoded_features=names,
            diagnosis_rules=DIAGNOSIS_RULES, reference_categories=categories)),
        original_encounters=101766, original_unique_patients=71518, cohort_rows=len(cohort), unique_cohort_patients=cohort.row_id.nunique(),
        discarded_repeat_encounters=30248, excluded_death_hospice_first_records=1545,
        excluded_invalid_gender_first_records=3, total_excluded_first_records=1548,
        target=config['target'], positive_rows=int(cohort.Y.sum()), positive_rate=float(cohort.Y.mean()), favorable_label=0,
        all_known_race_categories_retained=True, unknown_race_rows=1916, unknown_primary_diagnosis_rows=int(cohort.primary_diagnosis_group.eq('Unknown').sum()),
        lab_Not_measured_counts={col: int(cohort[col].eq('Not_measured').sum()) for col in ['max_glu_serum', 'A1Cresult']},
        split_counts={row['split']: row['n'] for row in totals}, model_inputs=FEATURES, numeric_features=NUMERIC,
        encoded_dimension=len(names), encoded_features=names, matrix_dtype='float32', preprocessing_fitted_on='reference_only',
        reference_categories=categories, numeric_scaler_mean=transformer.named_transformers_['numeric'].mean_.tolist(),
        numeric_scaler_scale=transformer.named_transformers_['numeric'].scale_.tolist(),
        actual_dates_not_available=True, first_available_source_record_only=True, source_labels_preserved_by_approved_mapping=True,
        no_oversampling_or_class_rebalancing=True, test_labels_used_only_for_stratification_and_data_checks=True,
        model_training_started=False, calibration_rule_fitted=False, test_model_evaluation=False)
    json_write(OUT/'manifest.json', manifest)
    json_write(OUT/'local_validation.json', dict(file_sha256={p.name: sha(p) for p in OUT.iterdir() if p.name != 'local_validation.json'}))
    json_write(AUDIT/'preparation.json', manifest)
    print(json.dumps(dict(cohort_rows=len(cohort), positives=int(cohort.Y.sum()), encoded_dimension=len(names),
        split_counts=manifest['split_counts'], reference_unseen_categories=unseen, model_training_started=False), indent=2), flush=True)
    return manifest
