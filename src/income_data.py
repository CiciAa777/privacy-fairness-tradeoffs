"""Income preparation draft; execution stays behind the user's definition gate."""
from itertools import combinations
import json

import joblib
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder,StandardScaler

from .baseline import ROOT
from .controlled_data import digest,json_write,sha
from .clipping_sensitivity import read

FEATURES=['AGEP','COW','SCHL','MAR','OCCP','POBP','RELP','WKHP','SEX','RAC1P']
NUMERIC=['AGEP','WKHP']
SPLITS=[('reference',.1),('train',.5),('development',.1),('calibration',.1),('test',.2)]


def validate(config):
    if not config['preparation_authorized'] or config['status']!='approved_Income_preparation_and_initial_baselines':
        raise ValueError('Income definitions/preprocessing must be approved before preparation')
    required=dict(state='CA',year='2018',horizon='1-Year',survey='person',task='ACSIncome',
        standard_filters=['AGEP > 16','PINCP > 100','WKHP > 0','PWGTP >= 1'],split_ratios=dict(SPLITS),
        target='Y = 1 if PINCP > 50000, else 0',features=FEATURES,numeric_features=NUMERIC,
        protected_attributes=['SEX','RAC1P'],protected_attributes_included_as_predictors=True,
        weighted_training_or_metrics=False,split_seed=285,
        split_policy='inherit_Employment_person_roles_extend_to_remaining_raw_people_before_Income_filtering',
        test_evaluation_authorized=False)
    for key,value in required.items():
        if config.get(key)!=value:raise ValueError(f'Unreviewed Income definition: {key}')
    if config['extra_age_restriction'] not in [None,[18,64],[17,89]]:
        raise ValueError('Unreviewed additional Income age restriction')


def eligibility(raw,age_restriction=None):
    mask=raw.AGEP.gt(16)&raw.PINCP.gt(100)&raw.WKHP.gt(0)&raw.PWGTP.ge(1)
    if age_restriction is not None:mask &= raw.AGEP.between(*age_restriction)
    return mask


def definition(config):
    """Training-grid edits must not silently regenerate an approved cohort/split."""
    keys=['state','year','horizon','survey','task','standard_filters','extra_age_restriction','target',
        'features','numeric_features','protected_attributes','protected_attributes_included_as_predictors',
        'categorical_encoding','numeric_encoding','weighted_training_or_metrics','split_policy','split_seed','split_ratios']
    return {key:config[key] for key in keys}


def shared_roles(raw_rows,employment_roles,seed=285):
    """Assign before Income filtering; never move an existing person to a new role."""
    assert employment_roles.row_id.is_unique and employment_roles.split.isin([s for s,_ in SPLITS]).all()
    result=pd.DataFrame({'row_id':np.arange(raw_rows)})
    result=result.merge(employment_roles[['row_id','split']],on='row_id',how='left',validate='one_to_one')
    extra=np.flatnonzero(result.split.isna())
    order=np.random.default_rng(seed).permutation(extra)
    start=0
    for i,(name,fraction) in enumerate(SPLITS):
        stop=len(order) if i==len(SPLITS)-1 else start+int(len(order)*fraction)
        result.loc[order[start:stop],'split']=name
        start=stop
    assert result.split.notna().all()
    preserved=result.set_index('row_id').loc[employment_roles.row_id,'split']
    np.testing.assert_array_equal(preserved,employment_roles.split)
    return result


def model_frame(frame):
    result=frame[FEATURES].copy()
    for column in set(FEATURES)-set(NUMERIC):
        result[column]=pd.to_numeric(result[column],errors='raise').astype('Int64').astype('string').fillna('NOT_APPLICABLE')
    if not np.isfinite(result[NUMERIC].to_numpy(dtype=float)).all():
        raise ValueError('Unexpected numeric missingness; stop for review instead of silently imputing')
    return result


def prepare(config):
    validate(config)
    acquisition=read(ROOT/'results/income/data_acquisition.json')
    source=ROOT/acquisition['raw_source']
    assert sha(source)==acquisition['raw_source_sha256']
    out=ROOT/'data/income/processed';audit=ROOT/'results/income/data_audit'
    if (out/'manifest.json').exists():
        previous=read(out/'manifest.json')
        if previous['definition_sha256']!=digest(definition(config)):raise ValueError('Existing Income definition differs; do not overwrite saved splits')
        print('Existing approved Income preparation matches; no data regenerated.',flush=True)
        return previous
    raw=pd.read_csv(source,usecols=FEATURES+['PINCP','PWGTP','ESR','SERIALNO','SPORDER'],dtype={'SERIALNO':str})
    assert len(raw)==acquisition['raw_rows'] and not raw.duplicated(['SERIALNO','SPORDER']).any()
    old=pd.read_csv(ROOT/'data/processed/cohort.csv',usecols=['row_id','split'])
    assignments=shared_roles(len(raw),old,config['split_seed'])
    mask=eligibility(raw,config['extra_age_restriction'])
    cohort=raw.loc[mask,FEATURES+['PINCP','PWGTP','ESR']].copy()
    cohort.insert(0,'row_id',cohort.index.to_numpy())
    cohort['Y']=cohort.PINCP.gt(50000).astype('int8')
    cohort['split']=assignments.set_index('row_id').loc[cohort.row_id,'split'].to_numpy()
    assert cohort.row_id.is_unique and cohort.SEX.isin([1,2]).all() and cohort.RAC1P.isin(range(1,10)).all()
    # ESR is metadata for the unchanged shared runner's supplementary audit,
    # never the Income target or an Income predictor.
    if not cohort.ESR.isin(range(1,7)).all():
        raise ValueError('Unexpected ESR metadata; review instead of dropping Income rows')
    visible=cohort.loc[cohort.split.ne('test')]
    for name,_ in SPLITS:
        if name!='test' and visible.loc[visible.split.eq(name),'Y'].nunique()!=2:
            raise ValueError(f'Both Income labels required in {name}')
    ids={name:set(cohort.loc[cohort.split.eq(name),'row_id']) for name,_ in SPLITS}
    assert all(ids[a].isdisjoint(ids[b]) for a,b in combinations(ids,2))
    frame=model_frame(cohort)
    transformer=ColumnTransformer([
        ('numeric',StandardScaler(),NUMERIC),
        ('categories',OneHotEncoder(handle_unknown='ignore',dtype=np.float32),[c for c in FEATURES if c not in NUMERIC])
    ],sparse_threshold=1.)
    transformer.fit(frame.loc[cohort.split.eq('reference')])
    encoded=sparse.csr_matrix(transformer.transform(frame),dtype=np.float32)
    assert np.isfinite(encoded.data).all()
    out.mkdir(parents=True,exist_ok=True);audit.mkdir(parents=True,exist_ok=True)
    assignments.to_csv(ROOT/'data/shared_person_roles.csv',index=False)
    joblib.dump(transformer,out/'preprocessor.joblib')
    for name,_ in SPLITS:
        selected=cohort.split.eq(name).to_numpy()
        sparse.save_npz(out/f'X_{name}.npz',encoded[selected])
        cohort.loc[selected,['row_id','Y','SEX','RAC1P','ESR']].to_csv(out/f'metadata_{name}.csv',index=False)
    cohort.to_csv(out/'cohort.csv',index=False)
    pd.DataFrame(dict(feature=FEATURES,raw_missing=raw[FEATURES].isna().sum(),
        cohort_missing=cohort[FEATURES].isna().sum(),cohort_missing_fraction=cohort[FEATURES].isna().mean())).to_csv(audit/'missingness.csv',index=False)
    support=[]
    for attribute,values in [('SEX',[1,2]),('RAC1P',list(range(1,10)))]:
        for split in ['reference','train','development','calibration']:
            for value in values:
                group=visible.loc[visible.split.eq(split)&visible[attribute].eq(value)]
                support.append(dict(split=split,attribute=attribute,group=value,n=len(group),
                    positives=int(group.Y.sum()),negatives=int((1-group.Y).sum())))
    pd.DataFrame(support).to_csv(audit/'visible_group_support.csv',index=False)
    household=cohort[['row_id','split']].copy()
    household['household']=raw.loc[household.row_id,'SERIALNO'].to_numpy()
    sets={name:set(g.household) for name,g in household.groupby('split')}
    pd.DataFrame([dict(split_a=a,split_b=b,shared_households=len(sets[a]&sets[b]))
        for a,b in combinations(sets,2)]).to_csv(audit/'household_overlap.csv',index=False)
    names=transformer.get_feature_names_out().tolist()
    identity=dict(task='ACSIncome',target=config['target'],standard_filters=config['standard_filters'],
        extra_age_restriction=config['extra_age_restriction'],split_row_ids_sha256={name:digest(sorted(v)) for name,v in ids.items()},
        person_roles_preserved_from_Employment=True)
    manifest=dict(task='ACSIncome',config_sha256=digest(config),definition_sha256=digest(definition(config)),data_signature=digest(identity),
        feature_signature=digest(dict(identity=identity,features=FEATURES,encoded_features=names)),
        data_identity=identity,target=config['target'],model_inputs=FEATURES,encoded_features=names,
        encoded_dimension=len(names),preprocessing_fitted_on='reference',weighted_training_or_metrics=False,
        raw_rows=len(raw),eligible_rows=len(cohort),excluded_rows=len(raw)-len(cohort),
        split_counts=cohort.split.value_counts().to_dict(),original_labels_preserved=True,
        original_Employment_files_modified=False,test_model_evaluation=False)
    counts=visible.loc[visible.split.eq('development')].RAC1P.value_counts()
    manifest['headline_race_groups']=[str(code) for code in range(1,10) if counts.get(code,0)>=config['minimum_headline_race_n']]
    manifest['headline_race_rule']='Own development support n>=500; fixed before training; all races/intersections audited'
    json_write(out/'manifest.json',manifest)
    json_write(out/'local_validation.json',dict(raw_source_sha256=sha(source),
        files={p.name:sha(p) for p in out.iterdir() if p.name!='local_validation.json'}))
    json_write(audit/'preparation.json',manifest)
    print(json.dumps({k:manifest[k] for k in ['eligible_rows','excluded_rows','split_counts','encoded_dimension']},indent=2),flush=True)
    return manifest
