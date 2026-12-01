"""Acquire/reuse official ACS source only; do not prepare or summarize Income labels."""
import json
from pathlib import Path
import sys
from importlib.metadata import version

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from folktables import ACSDataSource,ACSIncome
from src.controlled_data import json_write,sha


if __name__=='__main__':
    completed=ROOT/'results/clipping_sensitivity/completion.json'
    if not completed.exists() or not json.loads(completed.read_text())['completed']:
        raise RuntimeError('User requested raw Income acquisition after the clipping sweep; complete that first')
    raw_path=ROOT/'data/raw/2018/1-Year/psam_p06.csv'
    cached=raw_path.exists()
    before=sha(raw_path) if cached else None
    raw=ACSDataSource(survey_year='2018',horizon='1-Year',survey='person',
        root_dir=str(ROOT/'data/raw')).get_data(states=['CA'],download=True)
    required=list(ACSIncome.features)+['PINCP','PWGTP','SERIALNO','SPORDER']
    missing=sorted(set(required)-set(raw.columns))
    if missing:raise ValueError(f'Raw data lacks required Income columns: {missing}')
    assert not raw.duplicated(['SERIALNO','SPORDER']).any()
    after=sha(raw_path)
    if cached:assert before==after,'Existing Employment raw source changed'
    record=dict(status='raw_ready_awaiting_Income_preprocessing_approval',state='CA',year='2018',
        horizon='1-Year',survey='person',folktables_version=version('folktables'),raw_rows=len(raw),
        raw_columns=len(raw.columns),required_columns_present=True,duplicate_person_identifiers=0,
        reused_existing_Census_download=cached,new_network_download_needed=not cached,
        raw_source='data/raw/2018/1-Year/psam_p06.csv',raw_source_sha256=after,
        standard_task_features=list(ACSIncome.features),target_source_column='PINCP',
        source_reference='https://github.com/socialfoundations/folktables/blob/main/folktables/acs.py',
        Income_cohort_prepared=False,Income_splits_created=False,Income_models_trained=0,
        Income_label_statistics_computed=False)
    json_write(ROOT/'results/income/data_acquisition.json',record)
    print(json.dumps(record,indent=2),flush=True)
