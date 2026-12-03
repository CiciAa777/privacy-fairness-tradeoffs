"""Approved COMPAS cohort/splits and reference-only encoding; no model fitting."""
from itertools import combinations
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .controlled_data import digest, json_write, sha

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'configs/compas.json'
PROCESSED = ROOT/'data/compas/processed'
AUDIT = ROOT/'results/compas/data_audit'
FEATURES = ['age', 'sex', 'race', 'juv_fel_count', 'juv_misd_count', 'juv_other_count', 'priors_count', 'c_charge_degree']
NUMERIC = ['age', 'juv_fel_count', 'juv_misd_count', 'juv_other_count', 'priors_count']
CATEGORICAL = [c for c in FEATURES if c not in NUMERIC]
ROLES = ['reference', 'train', 'development', 'calibration', 'test']
RACES = ['African-American', 'Asian', 'Caucasian', 'Hispanic', 'Native American', 'Other']
SEXES = ['Female', 'Male']
SOURCE_SHA = 'c451db85908b2f7fef1d83203bedf6b71ecda0d5af468d82ae62178f91d0cc7d'


def validate(config):
    if config.get('status') != 'approved_compas_data_preparation' or config.get('preparation_authorized') is not True:
        raise ValueError('Explicit COMPAS preprocessing approval is required before preparation.')
    required = dict(cohort='standard_ProPublica_filters', expected_cohort_rows=6172, extra_age_restriction=None,
        favorable_label=0, population_races='all six original categories retained without merging',
        protected_attributes=['sex', 'race'], headline_race_groups=['African-American', 'Caucasian'],
        features=FEATURES, numeric_features=NUMERIC, protected_attributes_included_as_predictors=True,
        weighted_training_or_metrics=False, split_seed=285, split_policy='label_stratified_shuffling',
        split_ratios=dict(zip(ROLES, [.1, .5, .1, .1, .2])),
        numeric_encoding='standardize_using_reference_only',
        categorical_encoding='one_hot_using_reference_only; retain_missing_as_UNKNOWN; ignore_unseen_categories',
        target='Y = original two_year_recid; 1=recorded recidivism, 0=no recorded recidivism in the follow-up window',
        filters=['-30 <= days_b_screening_arrest <= 30', 'is_recid != -1', 'c_charge_degree != O', 'score_text is available'],
        split_integer_policy='floor first four role sizes; test gets remaining rows; largest-remainder positive-label quotas; ties use listed role order',
        split_shuffle_policy='numpy default_rng(285), shuffle label0 then label1, allocate quotas by listed role, shuffle rows inside each role')
    for name, value in required.items():
        if config.get(name) != value:
            raise ValueError(f'Unapproved COMPAS definition change: {name}')
    if any(config.get(key) is not False for key in ['training_authorized', 'calibration_fitting_authorized', 'test_evaluation_authorized']):
        raise ValueError('This preparation config must not authorize model or EO fitting/evaluation.')


def source(config):
    receipt = json.loads((ROOT/config['source_receipt']).read_text(encoding='utf-8'))
    path = ROOT/receipt['raw_path']
    if sha(path) != receipt['sha256'] or receipt['sha256'] != SOURCE_SHA:
        raise ValueError('Original pinned COMPAS source is changed; do not regenerate data.')
    return path, receipt


def cohort_from_raw(raw):
    days = pd.to_numeric(raw.days_b_screening_arrest, errors='coerce')
    score_ok = ~raw.score_text.astype('string').str.strip().isin(['', '?', 'N/A', 'NA', 'NULL', 'NaN'])
    mask = days.between(-30, 30) & pd.to_numeric(raw.is_recid).ne(-1) & raw.c_charge_degree.ne('O') & score_ok
    chosen = raw.loc[mask].copy()
    assert len(chosen) == 6172 and chosen.id.is_unique and set(chosen.race) == set(RACES)
    assert set(chosen.sex) == set(SEXES) and chosen.two_year_recid.isin([0, 1]).all()
    cohort = chosen[['id', 'two_year_recid']+FEATURES].rename(columns={'id': 'row_id'}).copy()
    cohort.insert(1, 'Y', pd.to_numeric(cohort.two_year_recid, errors='raise').astype('int8'))
    return cohort.reset_index(drop=True)


def model_frame(cohort):
    if set(FEATURES) & {'row_id', 'id', 'Y', 'two_year_recid', 'is_recid', 'decile_score', 'score_text'}:
        raise ValueError('Identifier, risk-score or target leakage in predictors.')
    frame = cohort[FEATURES].copy()
    for col in NUMERIC:
        frame[col] = pd.to_numeric(frame[col], errors='raise')
    if not np.isfinite(frame[NUMERIC].to_numpy(dtype=float)).all():
        raise ValueError('Unexpected numeric missingness; stop instead of imputing.')
    for col in CATEGORICAL:
        values = frame[col].astype('string').str.strip()
        frame[col] = values.mask(values.isna() | values.isin(['', '?', 'N/A', 'NA', 'NULL', 'NaN']), 'UNKNOWN')
    return frame


def fixed_splits(y, ratios, seed):
    """Exact role sizes; target-only stratification; no protected-group balancing."""
    y = np.asarray(y)
    assert np.isin(y, [0, 1]).all() and list(ratios) == ROLES
    n = len(y)
    sizes = np.array([int(n*ratios[name]) for name in ROLES], dtype=int)
    sizes[-1] = n-int(sizes[:-1].sum())
    ideal = sizes*int(y.sum())/n
    positives = np.floor(ideal).astype(int)
    extra = int(y.sum())-int(positives.sum())
    positives[np.argsort(-(ideal-positives), kind='stable')[:extra]] += 1
    quotas = {0: sizes-positives, 1: positives}
    if any((q <= 0).any() for q in quotas.values()):
        raise ValueError('Both original target labels are required in every role.')
    rng = np.random.default_rng(seed)
    pools = {value: rng.permutation(np.flatnonzero(y == value)) for value in [0, 1]}
    offsets = {0: 0, 1: 0}
    order = {}
    for i, role in enumerate(ROLES):
        parts = []
        for value in [0, 1]:
            start, count = offsets[value], int(quotas[value][i])
            parts.append(pools[value][start:start+count])
            offsets[value] += count
        order[role] = rng.permutation(np.concatenate(parts))
    union = np.concatenate(list(order.values()))
    assert len(union) == n and len(np.unique(union)) == n
    return order


def code_identity():
    return {name: sha(ROOT/name) for name in ['src/compas_data.py', 'scripts/prepare_compas.py']}


def prepare(config):
    validate(config)
    path, receipt = source(config)
    identity = dict(config=config, source_sha256=receipt['sha256'], code_sha256=code_identity())
    request_sha = digest(identity)
    if (PROCESSED/'manifest.json').exists():
        previous = json.loads((PROCESSED/'manifest.json').read_text(encoding='utf-8'))
        assert previous['preparation_request_sha256'] == request_sha, 'Saved COMPAS preparation differs; do not overwrite splits.'
        for name, checksum in json.loads((PROCESSED/'local_validation.json').read_text())['file_sha256'].items():
            assert sha(PROCESSED/name) == checksum, name
        print('SKIP approved COMPAS preparation: all saved files and definitions match.', flush=True)
        return previous
    if PROCESSED.exists() and any(PROCESSED.iterdir()):
        raise RuntimeError('Partial/unreceipted COMPAS preparation exists; inspect before regeneration.')
    raw = pd.read_csv(path, keep_default_na=False)
    assert raw.shape == (7214, 53) and raw.id.is_unique and not raw.duplicated(['name', 'dob']).any()
    cohort = cohort_from_raw(raw)
    frame = model_frame(cohort)
    assert not frame.isna().any().any()
    order = fixed_splits(cohort.Y, config['split_ratios'], config['split_seed'])
    assignment = np.full(len(cohort), '', dtype=object)
    for role, indices in order.items():
        assignment[indices] = role
    cohort.insert(1, 'split', assignment)
    assert all(cohort.iloc[order[r]].Y.nunique() == 2 for r in ROLES)
    ids = {role: set(cohort.iloc[idx].row_id) for role, idx in order.items()}
    assert all(ids[a].isdisjoint(ids[b]) for a, b in combinations(ROLES, 2))
    transformer = ColumnTransformer([
        ('numeric', StandardScaler(), NUMERIC),
        ('categories', OneHotEncoder(handle_unknown='ignore', sparse_output=False, dtype=np.float32), CATEGORICAL)
    ], sparse_threshold=0)
    transformer.fit(frame.iloc[order['reference']])
    names = transformer.get_feature_names_out().tolist()
    categories = {col: values.tolist() for col, values in zip(CATEGORICAL, transformer.named_transformers_['categories'].categories_)}
    unseen = []
    for role, indices in order.items():
        for col in CATEGORICAL:
            rows = frame.iloc[indices][col]
            for value, count in rows.loc[~rows.isin(categories[col])].value_counts().items():
                unseen.append(dict(split=role, feature=col, value=str(value), n=int(count)))
    PROCESSED.mkdir(parents=True, exist_ok=True)
    AUDIT.mkdir(parents=True, exist_ok=True)
    joblib.dump(transformer, PROCESSED/'preprocessor.joblib')
    cohort.to_csv(PROCESSED/'cohort.csv', index=False)
    for role, indices in order.items():
        matrix = np.asarray(transformer.transform(frame.iloc[indices]), dtype=np.float32)
        assert matrix.shape == (len(indices), len(names)) and np.isfinite(matrix).all()
        np.save(PROCESSED/f'X_{role}.npy', matrix, allow_pickle=False)
        cohort.iloc[indices][['row_id', 'Y', 'sex', 'race']].to_csv(PROCESSED/f'metadata_{role}.csv', index=False)
    counts = []
    support = []
    for role, indices in order.items():
        selected = cohort.iloc[indices]
        counts.append(dict(split=role, n=len(selected), positives=int(selected.Y.sum()), negatives=int((selected.Y == 0).sum()), positive_rate=float(selected.Y.mean())))
        groupings = [('sex', [(value, selected.sex.eq(value)) for value in SEXES]),
            ('race', [(value, selected.race.eq(value)) for value in RACES]),
            ('race_sex', [(race+' | '+sex, selected.race.eq(race) & selected.sex.eq(sex)) for race in RACES for sex in SEXES])]
        for attribute, groups in groupings:
            for value, mask in groups:
                g = selected.loc[mask]
                positives, negatives = int(g.Y.sum()), int((g.Y == 0).sum())
                support.append(dict(split=role, attribute=attribute, group=value, n=len(g), positives=positives,
                    negatives=negatives, positive_rate=float(g.Y.mean()) if len(g) else None,
                    any_true_label_denominator_below_30=min(positives, negatives) < 30,
                    headline_group=(attribute == 'sex' or attribute == 'race' and value in config['headline_race_groups'])))
    pd.DataFrame(counts).to_csv(AUDIT/'split_counts.csv', index=False)
    pd.DataFrame(support).to_csv(AUDIT/'split_group_support.csv', index=False)
    pd.DataFrame(unseen, columns=['split', 'feature', 'value', 'n']).to_csv(AUDIT/'reference_unseen_categories.csv', index=False)
    pd.DataFrame([dict(feature=c, missing_in_approved_cohort=int(frame[c].isna().sum()),
        encoding='reference_z_score' if c in NUMERIC else 'reference_one_hot') for c in FEATURES]).to_csv(AUDIT/'approved_predictors.csv', index=False)
    data_identity = dict(dataset='COMPAS', source_sha256=receipt['sha256'], cohort='standard_ProPublica_filters',
        target=config['target'], row_id='original ProPublica id', split_policy=config['split_policy'],
        split_seed=config['split_seed'], ordered_role_id_hashes={r: digest(cohort.iloc[idx].row_id.tolist()) for r, idx in order.items()})
    manifest = dict(dataset='COMPAS', preparation_request_sha256=request_sha, approved_definition=config,
        source_sha256=receipt['sha256'], source_commit=receipt['source_commit'], code_sha256=code_identity(),
        data_signature=digest(data_identity), data_identity=data_identity,
        feature_signature=digest(dict(data_identity=data_identity, features=FEATURES, encoded_features=names, reference_categories=categories)),
        raw_rows=len(raw), cohort_rows=len(cohort), excluded_rows=len(raw)-len(cohort), target=config['target'], favorable_label=0,
        original_labels_preserved=True, all_six_races_retained=True, protected_attributes=['sex', 'race'],
        headline_race_groups=config['headline_race_groups'], split_counts={row['split']: row['n'] for row in counts},
        raw_predictors=FEATURES, numeric_features=NUMERIC, encoded_dimension=len(names), encoded_features=names,
        numeric_scaler_mean=transformer.named_transformers_['numeric'].mean_.tolist(),
        numeric_scaler_scale=transformer.named_transformers_['numeric'].scale_.tolist(), reference_categories=categories,
        preprocessing_fitted_on='reference_only', matrix_dtype='float32', categorical_unknown_policy='all_zero_block',
        original_person_identifiers_not_model_inputs=True, risk_scores_and_followup_fields_not_model_inputs=True,
        test_labels_used_only_for_stratification_and_data_checks=True, model_training_started=False,
        calibration_rule_fitted=False, test_model_evaluation=False, prior_datasets_or_models_modified=False)
    json_write(PROCESSED/'manifest.json', manifest)
    json_write(PROCESSED/'local_validation.json', dict(file_sha256={p.name: sha(p) for p in PROCESSED.iterdir() if p.name != 'local_validation.json'}))
    json_write(AUDIT/'preparation.json', manifest)
    print(json.dumps(dict(cohort_rows=len(cohort), encoded_dimension=len(names), split_counts=manifest['split_counts'],
        reference_unseen_categories=unseen, model_training_started=False), indent=2), flush=True)
    return manifest
