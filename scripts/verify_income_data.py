"""Audit approved Income preparation; no models or final-test outcome summaries."""
from itertools import combinations,product
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import joblib
import numpy as np
import pandas as pd
from scipy import sparse
from folktables.acs import adult_filter

from src.controlled_data import digest,json_write,sha
from src.income_data import FEATURES,NUMERIC,definition,model_frame,validate

MEANINGS=dict(AGEP='Age in years',COW='Class of worker',SCHL='Educational attainment',
    MAR='Marital status',OCCP='Occupation code',POBP='Place of birth code',
    RELP='Relationship to household reference person',WKHP='Usual weekly hours worked in past12 months',
    SEX='Sex code',RAC1P='Race code')


def main():
    config=json.loads((ROOT/'configs/income.json').read_text());validate(config)
    folder=ROOT/'data/income/processed';out=ROOT/'results/income/data_audit'
    manifest=json.loads((folder/'manifest.json').read_text())
    local=json.loads((folder/'local_validation.json').read_text())
    source=ROOT/'data/raw/2018/1-Year/psam_p06.csv'
    assert sha(source)==local['raw_source_sha256']
    for name,expected in local['files'].items():assert sha(folder/name)==expected
    raw=pd.read_csv(source,usecols=FEATURES+['PINCP','PWGTP','ESR','SERIALNO','SPORDER'],dtype={'SERIALNO':str})
    # Independent pinned Folktables filter, then the approved age cap.
    expected=adult_filter(raw)
    expected=expected.loc[expected.AGEP.between(17,89)]
    cohort=pd.read_csv(folder/'cohort.csv',usecols=['row_id','split']+FEATURES)
    np.testing.assert_array_equal(cohort.row_id,expected.index)
    for column in FEATURES:np.testing.assert_array_equal(cohort[column],expected[column])
    old=pd.read_csv(ROOT/'data/processed/cohort.csv',usecols=['row_id','split']).set_index('row_id')
    np.testing.assert_array_equal(cohort.split,old.loc[cohort.row_id,'split'])
    assert manifest['definition_sha256']==digest(definition(config))
    encoder=joblib.load(folder/'preprocessor.joblib')
    names=encoder.get_feature_names_out().tolist()
    assert names==manifest['encoded_features'] and len(names)==771
    assert not any(name.startswith(tuple(prefix+'__' for prefix in ['PINCP','ESR','Y','PWGTP'])) for name in names)
    frames={}
    visible=[]
    checked_rows=0
    for split in ['reference','train','development','calibration','test']:
        # Test outcome values are deliberately excluded after their initial creation.
        columns=['row_id','SEX','RAC1P'] if split=='test' else ['row_id','Y','SEX','RAC1P','ESR']
        meta=pd.read_csv(folder/f'metadata_{split}.csv',usecols=columns)
        selected=cohort.loc[cohort.split.eq(split)]
        np.testing.assert_array_equal(meta.row_id,selected.row_id)
        for attribute in ['SEX','RAC1P']:np.testing.assert_array_equal(meta[attribute],selected[attribute])
        frames[split]=meta
        if split!='test':
            original=raw.loc[meta.row_id]
            np.testing.assert_array_equal(meta.Y,original.PINCP.gt(50000).astype(int))
            np.testing.assert_array_equal(meta.ESR,original.ESR)
            assert meta.Y.nunique()==2
            visible.append(selected)
            x=sparse.load_npz(folder/f'X_{split}.npz')
            expected_x=sparse.csr_matrix(encoder.transform(model_frame(selected)),dtype=np.float32)
            assert x.shape==expected_x.shape and (x!=expected_x).nnz==0
            checked_rows+=len(meta)
    assert all(set(frames[a].row_id).isdisjoint(frames[b].row_id) for a,b in combinations(frames,2))
    ref=cohort.loc[cohort.split.eq('reference')]
    scaler=encoder.named_transformers_['numeric']
    np.testing.assert_allclose(scaler.mean_,ref[NUMERIC].mean().to_numpy(),atol=1e-12)
    np.testing.assert_allclose(scaler.var_,ref[NUMERIC].var(ddof=0).to_numpy(),atol=1e-10)
    categories=[c for c in FEATURES if c not in NUMERIC]
    reference_frame=model_frame(ref)
    for column,levels in zip(categories,encoder.named_transformers_['categories'].categories_):
        assert set(levels)==set(reference_frame[column])
    public_visible=pd.concat(visible,ignore_index=True)
    assert cohort[FEATURES].isna().sum().sum()==0
    public_frame=model_frame(public_visible)
    column_rows=[];value_rows=[]
    for column in FEATURES:
        values=public_visible[column]
        category=column not in NUMERIC
        levels=sorted(values.dropna().unique().tolist())
        encoded_count=1 if not category else len(encoder.named_transformers_['categories'].categories_[categories.index(column)])
        unknown=0 if not category else int((~public_frame[column].isin(encoder.named_transformers_['categories'].categories_[categories.index(column)])).sum())
        column_rows.append(dict(feature=column,meaning=MEANINGS[column],encoding='one_hot' if category else 'standard_scaled',
            visible_people=len(values),missing=int(values.isna().sum()),distinct_values=len(levels),
            minimum=float(values.min()),maximum=float(values.max()),encoded_columns=encoded_count,
            unknown_to_reference=unknown,short_value_list=';'.join(str(int(v)) for v in levels) if len(levels)<=30 else 'see visible_value_counts.csv'))
        value_rows.extend(dict(feature=column,value=int(v),n=int(n)) for v,n in values.value_counts().sort_index().items())
    pd.DataFrame(column_rows).to_csv(out/'column_summary.csv',index=False)
    pd.DataFrame(value_rows).to_csv(out/'visible_value_counts.csv',index=False)
    intersections=[]
    for split,meta in frames.items():
        if split=='test':continue
        for race,sex in product(range(1,10),[1,2]):
            part=meta.loc[meta.RAC1P.eq(race)&meta.SEX.eq(sex)]
            intersections.append(dict(split=split,race=race,sex=sex,n=len(part),positives=int(part.Y.sum()),negatives=int((1-part.Y).sum())))
    pd.DataFrame(intersections).to_csv(out/'visible_intersection_support.csv',index=False)
    households=cohort[['row_id','split']].copy()
    households['household']=raw.loc[households.row_id,'SERIALNO'].to_numpy()
    sets={name:set(g.household) for name,g in households.groupby('split')}
    expected_households=pd.DataFrame([dict(split_a=a,split_b=b,shared_households=len(sets[a]&sets[b])) for a,b in combinations(sets,2)])
    actual=pd.read_csv(out/'household_overlap.csv')
    pd.testing.assert_frame_equal(actual.sort_values(['split_a','split_b']).reset_index(drop=True),
        expected_households.sort_values(['split_a','split_b']).reset_index(drop=True),check_dtype=False)
    stats=[]
    for split,meta in frames.items():
        if split=='test':continue
        stats.append(dict(split=split,n=len(meta),positives=int(meta.Y.sum()),positive_rate=float(meta.Y.mean())))
    pd.DataFrame(stats).to_csv(out/'visible_label_summary.csv',index=False)
    json_write(out/'validation.json',dict(passed=True,cohort_people=len(cohort),
        encoded_dimension=len(names),reconstructed_non_test_matrix_rows=checked_rows,
        all_person_roles_preserved=True,split_IDs_disjoint=True,labels_match_PINCP_50000=True,
        encoder_fitted_on_reference_only=True,all_predictor_missing_counts_zero=True,
        test_labels_summarized=False,test_model_evaluation=False,
        zero_support_development_race_groups=['4'],
        audit_sha256={p.name:sha(p) for p in out.glob('*.csv')}))
    print(json.dumps(dict(passed=True,cohort_people=len(cohort),encoded_dimension=len(names),
        split_counts=manifest['split_counts'],non_test_matrix_rows=checked_rows),indent=2),flush=True)


if __name__=='__main__':main()
