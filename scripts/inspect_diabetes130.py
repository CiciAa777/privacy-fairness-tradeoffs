"""Aggregate original Diabetes130 inspection and candidate previews; no preparation."""
import csv
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/diabetes130/data_audit'
COMPACT = ['race', 'gender', 'age', 'admission_type_id', 'discharge_disposition_id', 'admission_source_id',
    'time_in_hospital', 'num_lab_procedures', 'num_procedures', 'num_medications', 'number_outpatient',
    'number_emergency', 'number_inpatient', 'number_diagnoses', 'diag_1', 'max_glu_serum',
    'A1Cresult', 'insulin', 'change', 'diabetesMed']
NUMERIC = ['time_in_hospital', 'num_lab_procedures', 'num_procedures', 'num_medications',
    'number_outpatient', 'number_emergency', 'number_inpatient', 'number_diagnoses']
END_OF_LIFE = [11, 13, 14, 19, 20, 21]


def missing(column):
    # None means a test was not measured, not a missing CSV cell.
    return column.astype('string').str.strip().isin(['', '?'])


def main():
    receipt = json.loads((ROOT/'results/diabetes130/data_acquisition.json').read_text())
    for record in receipt['files'].values():
        assert hashlib.sha256((ROOT/record['path']).read_bytes()).hexdigest() == record['sha256']
    frame = pd.read_csv(ROOT/receipt['files']['diabetic_data.csv']['path'], keep_default_na=False)
    assert frame.shape == (101766, 50) and frame.encounter_id.is_unique
    assert set(frame.readmitted) == {'NO', '>30', '<30'}
    first = frame.drop_duplicates('patient_nbr', keep='first')
    lowest = frame.sort_values('encounter_id', kind='stable').drop_duplicates('patient_nbr', keep='first')
    by_patient = first.set_index('patient_nbr').encounter_id
    matching_first = bool(by_patient.eq(lowest.set_index('patient_nbr').encounter_id).all())
    no_core = first.loc[~first.discharge_disposition_id.isin([11, 13, 14])]
    clinical = first.loc[~first.discharge_disposition_id.isin(END_OF_LIFE)]
    proposed = clinical.loc[clinical.gender.isin(['Female', 'Male'])]
    candidates = {'original_encounters': frame, 'one_first_record_per_patient': first,
        'one_first_record_no_core_death_hospice': no_core,
        'one_first_record_no_all_mapped_death_hospice': clinical,
        'recommended_patient_cohort': proposed}
    OUT.mkdir(parents=True, exist_ok=True)
    sizes, groups, intersections, miss, numeric = [], [], [], [], []
    for name, selected in candidates.items():
        p30, pany = selected.readmitted.eq('<30'), selected.readmitted.ne('NO')
        sizes.append(dict(candidate=name, rows=len(selected), unique_patients=selected.patient_nbr.nunique(),
            positive_30_days=int(p30.sum()), positive_any_readmission=int(pany.sum()),
            positive_30_days_rate=float(p30.mean()), positive_any_rate=float(pany.mean()),
            always_negative_accuracy_30_days=float(1-p30.mean())))
        for attr in ['race', 'gender', 'age']:
            for value, rows in selected.groupby(attr, dropna=False):
                groups.append(dict(candidate=name, attribute=attr, group=value, n=len(rows),
                    positive_30_days=int(rows.readmitted.eq('<30').sum()),
                    negative_30_days=int(rows.readmitted.ne('<30').sum()),
                    positive_30_days_rate=float(rows.readmitted.eq('<30').mean())))
        for (race, gender), rows in selected.groupby(['race', 'gender'], dropna=False):
            intersections.append(dict(candidate=name, race=race, gender=gender, n=len(rows),
                positive_30_days=int(rows.readmitted.eq('<30').sum()), negative_30_days=int(rows.readmitted.ne('<30').sum())))
    for col in frame.columns:
        miss.append(dict(feature=col, raw_missing=int(missing(frame[col]).sum()), raw_rows=len(frame),
            proposed_missing=int(missing(proposed[col]).sum()), proposed_rows=len(proposed),
            raw_literal_None=int(frame[col].astype('string').eq('None').sum()),
            proposed_literal_None=int(proposed[col].astype('string').eq('None').sum()),
            compact_predictor=col in COMPACT,
            proposed_nonmissing_categories=int(proposed.loc[~missing(proposed[col]), col].nunique())))
    for col in NUMERIC:
        values = pd.to_numeric(proposed[col], errors='coerce')
        numeric.append(dict(feature=col, missing_or_invalid=int(values.isna().sum()), minimum=float(values.min()),
            median=float(values.median()), maximum=float(values.max())))
    mappings = {}
    section = None
    with (ROOT/receipt['files']['IDS_mapping.csv']['path']).open(newline='', encoding='utf-8') as handle:
        for row in csv.reader(handle):
            if len(row) < 2:
                continue
            if row[0].endswith('_id'):
                section = row[0]
                mappings[section] = {}
            elif section and row[0].isdigit():
                mappings[section][int(row[0])] = row[1].strip()
    exits = [dict(code=code, meaning=mappings['discharge_disposition_id'][code],
        original_encounters=int(frame.discharge_disposition_id.eq(code).sum()),
        first_records=int(first.discharge_disposition_id.eq(code).sum())) for code in END_OF_LIFE]
    pd.DataFrame(sizes).to_csv(OUT/'candidate_cohort_counts.csv', index=False)
    pd.DataFrame(groups).to_csv(OUT/'candidate_group_support.csv', index=False)
    pd.DataFrame(intersections).to_csv(OUT/'candidate_intersection_support.csv', index=False)
    pd.DataFrame(miss).to_csv(OUT/'column_missingness.csv', index=False)
    pd.DataFrame(numeric).to_csv(OUT/'proposed_numeric_ranges.csv', index=False)
    pd.DataFrame(exits).to_csv(OUT/'mapped_death_hospice_codes.csv', index=False)
    pd.DataFrame([dict(step='original visits', rows=len(frame)),
        dict(step='one first record per patient', rows=len(first)),
        dict(step='exclude all six mapped death/hospice codes', rows=len(clinical)),
        dict(step='exclude Unknown/Invalid gender', rows=len(proposed))]).to_csv(OUT/'proposed_cohort_flow.csv', index=False)
    visits = frame.groupby('patient_nbr').size()
    config_path = ROOT/'configs/diabetes130.json'
    approved = config_path.exists() and json.loads(config_path.read_text()).get('preparation_authorized') is True
    prepared = (ROOT/'data/diabetes130/processed/manifest.json').exists()
    summary = dict(original_encounters=len(frame), original_columns=len(frame.columns), unique_patients=int(visits.size),
        patients_with_multiple_encounters=int(visits.gt(1).sum()), maximum_encounters_per_patient=int(visits.max()),
        duplicate_encounter_ids=int(frame.duplicated('encounter_id').sum()), exact_duplicate_rows=int(frame.duplicated().sum()),
        first_in_file_matches_lowest_encounter_id=matching_first,
        first_record_note='First available source record per patient, not a verified first lifetime admission; dates are not provided.',
        recommended_candidate_rows=len(proposed), candidate_cohorts=sizes,
        compact_predictors=COMPACT, numeric_predictors=NUMERIC, excluded_identifier_or_outcome_columns=['encounter_id', 'patient_nbr', 'readmitted'],
        literal_None_lab_meaning='not measured; preserve as a valid categorical level instead of imputing or dropping it',
        raw_source_sha256=receipt['files']['diabetic_data.csv']['sha256'],
        preprocessing_authorized=approved, candidate_cohorts_in_memory_only=True, processed_dataset_created=prepared,
        splits_assigned=prepared, preprocessor_fitted=prepared, model_training_started=False,
        state_note='State at inspection time; this inspection command itself never prepares data or trains models.')
    (OUT/'inspection.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))
    print('\nPROPOSED COHORT GROUPS\n'+pd.DataFrame(groups).query("candidate == 'recommended_patient_cohort' and attribute in ['race','gender']").to_string(index=False))
    print('\nMISSINGNESS AND LAB MARKERS\n'+pd.DataFrame(miss).query('raw_missing > 0 or raw_literal_None > 0').to_string(index=False))


if __name__ == '__main__':
    main()
