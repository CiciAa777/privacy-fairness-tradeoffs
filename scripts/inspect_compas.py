"""Aggregate raw COMPAS inspection and candidate previews; no split/fitting."""
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT/'data/compas/raw/compas-scores-two-years.csv'
OUT = ROOT/'results/compas/data_audit'
COMPACT = ['age', 'sex', 'race', 'juv_fel_count', 'juv_misd_count', 'juv_other_count', 'priors_count', 'c_charge_degree']
BENCHMARK = ['sex', 'age', 'age_cat', 'race', 'juv_fel_count', 'juv_misd_count', 'juv_other_count',
             'priors_count', 'c_charge_degree', 'c_charge_desc']


def missing(series):
    return series.astype('string').str.strip().isin(['', '?', 'N/A', 'NA', 'NULL', 'NaN'])


def main():
    receipt = json.loads((ROOT/'results/compas/data_acquisition.json').read_text(encoding='utf-8'))
    assert hashlib.sha256(RAW.read_bytes()).hexdigest() == receipt['sha256']
    # Preserve literal strings, notably N/A, when checking the original filter.
    raw = pd.read_csv(RAW, keep_default_na=False)
    assert set(COMPACT+BENCHMARK+['id', 'two_year_recid', 'is_recid', 'days_b_screening_arrest', 'score_text']).issubset(raw.columns)
    y = pd.to_numeric(raw.two_year_recid, errors='raise')
    assert y.isin([0, 1]).all()
    days = pd.to_numeric(raw.days_b_screening_arrest, errors='coerce')
    filters = [('screening within 30 days of arrest', days.between(-30, 30)),
        ('is_recid is not -1', pd.to_numeric(raw.is_recid, errors='raise').ne(-1)),
        ('charge degree is not O', raw.c_charge_degree.ne('O')),
        ('score_text is available', ~missing(raw.score_text))]
    mask = pd.Series(True, index=raw.index)
    flow = [dict(step='original two-year file', rows=len(raw), removed_this_step=0)]
    for name, criterion in filters:
        before = int(mask.sum())
        mask &= criterion
        flow.append(dict(step=name, rows=int(mask.sum()), removed_this_step=before-int(mask.sum())))
    benchmark = raw.loc[mask].copy()
    two = benchmark.race.isin(['African-American', 'Caucasian'])
    cohorts = {'raw_original': raw, 'standard_filter_candidate': benchmark,
        'standard_Black_White_only_candidate': benchmark.loc[two]}
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(flow).to_csv(OUT/'candidate_filter_flow.csv', index=False)
    miss = []
    for name in raw.columns:
        miss.append(dict(column=name, raw_missing=int(missing(raw[name]).sum()), raw_rows=len(raw),
            standard_candidate_missing=int(missing(benchmark[name]).sum()),
            standard_candidate_rows=len(benchmark), compact_predictor=name in COMPACT,
            benchmark_predictor=name in BENCHMARK))
    pd.DataFrame(miss).to_csv(OUT/'column_missingness.csv', index=False)
    rates, cross, numeric, sizes = [], [], [], []
    for name, frame in cohorts.items():
        label = pd.to_numeric(frame.two_year_recid, errors='raise')
        sizes.append(dict(candidate=name, rows=len(frame), positive=int(label.sum()),
            negative=int((label == 0).sum()), positive_rate=float(label.mean()), age_min=int(frame.age.min()), age_max=int(frame.age.max())))
        for attr in ['race', 'sex']:
            for group, selected in frame.groupby(attr, dropna=False):
                actual = pd.to_numeric(selected.two_year_recid)
                rates.append(dict(candidate=name, attribute=attr, group=group, n=len(selected),
                    positive=int(actual.sum()), negative=int((actual == 0).sum()), positive_rate=float(actual.mean())))
        for (race, sex), selected in frame.groupby(['race', 'sex'], dropna=False):
            actual = pd.to_numeric(selected.two_year_recid)
            cross.append(dict(candidate=name, race=race, sex=sex, n=len(selected),
                positive=int(actual.sum()), negative=int((actual == 0).sum()), positive_rate=float(actual.mean())))
        for col in ['age', 'juv_fel_count', 'juv_misd_count', 'juv_other_count', 'priors_count']:
            values = pd.to_numeric(frame[col], errors='coerce')
            numeric.append(dict(candidate=name, column=col, missing_or_invalid=int(values.isna().sum()),
                minimum=float(values.min()), median=float(values.median()), maximum=float(values.max())))
    pd.DataFrame(sizes).to_csv(OUT/'candidate_cohort_counts.csv', index=False)
    pd.DataFrame(rates).to_csv(OUT/'candidate_group_counts.csv', index=False)
    pd.DataFrame(cross).to_csv(OUT/'candidate_intersection_counts.csv', index=False)
    pd.DataFrame(numeric).to_csv(OUT/'numeric_ranges.csv', index=False)
    ids = ['id', 'name', 'dob']
    config_path = ROOT/'configs/compas.json'
    approved = config_path.exists() and json.loads(config_path.read_text(encoding='utf-8')).get('preparation_authorized') is True
    prepared = (ROOT/'data/compas/processed/manifest.json').exists()
    summary = dict(raw_rows=len(raw), raw_columns=len(raw.columns), raw_id_unique=bool(raw.id.is_unique),
        exact_duplicate_rows=int(raw.duplicated().sum()), duplicate_id_rows=int(raw.duplicated('id', keep=False).sum()),
        duplicate_name_dob_rows=int(raw.duplicated(['name', 'dob'], keep=False).sum()) if set(ids).issubset(raw) else None,
        candidate_cohorts=sizes, compact_predictors=COMPACT, benchmark_predictors=BENCHMARK,
        raw_sha256=receipt['sha256'], source_commit=receipt['source_commit'],
        inspection_only=True, candidate_filtering_in_memory_only=True, no_person_level_rows_exported=True,
        preprocessing_approval_pending=not approved, processed_dataset_created=prepared, splits_assigned=prepared,
        encoder_or_scaler_fitted=prepared, model_training_started=False,
        state_note='Local data existence at inspection time; this inspection command itself never prepares data or trains models.')
    (OUT/'inspection.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))
    print('\nSTANDARD CANDIDATE GROUP COUNTS\n'+pd.DataFrame(rates).query("candidate == 'standard_filter_candidate'").to_string(index=False))
    print('\nPREDICTOR MISSINGNESS\n'+pd.DataFrame(miss).query('compact_predictor or benchmark_predictor').to_string(index=False))


if __name__ == '__main__':
    main()
