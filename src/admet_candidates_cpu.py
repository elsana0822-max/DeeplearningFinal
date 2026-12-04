#!/usr/bin/env python3
"""Run ADMET-AI v2 on real non-BRAF-tested ChEMBL screened compounds, CPU-only.

No experimental endpoint label is generated. Strict count+SMILES/provenance checks.
"""
from pathlib import Path
from importlib import metadata
import hashlib,json,datetime,sys,time,traceback,argparse
import numpy as np
import pandas as pd

def run(root: Path, batch_size: int=32, cap: int=1500):
    folder=root/'experiment/screening/independent_chembl'
    base=folder/'predictions'
    library=folder/'candidate_library.csv'
    candidate_manifest=folder/'library_manifest.json'
    prediction_csv=base/'candidate_GNN_MLP_predictions.csv'
    prediction_manifest=base/'prediction_manifest.json'
    for p in [library,candidate_manifest,prediction_csv,prediction_manifest]:
        if not p.is_file():raise RuntimeError('Missing mandatory input: '+str(p))
    lib_meta=json.loads(candidate_manifest.read_text())
    pred_meta=json.loads(prediction_manifest.read_text())
    if lib_meta['status']!='COMPLETE_LIBRARY_CONSTRUCTION_NOT_ACTIVITY_SCREENING':
        raise RuntimeError('Candidate library is not complete')
    if pred_meta['status']!='INDEPENDENT_CHEMBL_GNN_MLP_INFERENCE_ONLY_NOT_DOCKED':
        raise RuntimeError('GNN/MLP inference is incomplete')
    library_sha=hashlib.sha256(library.read_bytes()).hexdigest()
    if lib_meta['candidate_file_sha256']!=library_sha or pred_meta['source_candidate_sha256']!=library_sha:
        raise RuntimeError('Provenance SHA256 mismatch')
    source=prediction_csv.read_bytes();source_sha=hashlib.sha256(source).hexdigest()
    inputs=pd.read_csv(prediction_csv,encoding='utf-8-sig')
    raw=pd.read_csv(library,encoding='utf-8-sig')
    required={'molecule_chembl_id','canonical_smiles','GNN_predicted_pIC50','ESOL_MLP_predicted_logS'}
    if not required.issubset(inputs):raise RuntimeError('Missing candidate identifier or model prediction column')
    if not(len(inputs)==len(raw)==pred_meta['candidate_records']==lib_meta['counts']['final_candidates']):
        raise RuntimeError('Inconsistent screening compound counts')
    if not (1<=len(inputs)<=cap):raise RuntimeError('Candidate count limit exceeded')
    if not(inputs.molecule_chembl_id.is_unique and inputs.canonical_smiles.is_unique):
        raise RuntimeError('Duplicates in candidate list')
    if inputs.molecule_chembl_id.tolist()!=raw.molecule_chembl_id.tolist() or inputs.canonical_smiles.tolist()!=raw.canonical_smiles.tolist():
        raise RuntimeError('Candidate order and structure provenance differ')
    import torch
    from admet_ai import ADMETModel
    torch.set_num_threads(2)
    version=metadata.version('admet-ai')
    if version!='2.0.1':raise RuntimeError('ADMET-AI version mismatch: '+version)
    started=time.monotonic()
    model=ADMETModel(num_workers=0)
    smiles=inputs.canonical_smiles.astype(str).tolist()
    field_names=None;blocks=[]
    for i in range(0,len(smiles),batch_size):
        batch=smiles[i:i+batch_size]
        predicted=model.predict(smiles=batch)
        if not isinstance(predicted,pd.DataFrame) or len(predicted)!=len(batch):
            raise RuntimeError(f'ADMET batch {i} returned wrong size or type')
        if predicted.index.astype(str).tolist()!=batch:
            raise RuntimeError(f'ADMET batch {i} SMILES misaligned')
        fields=list(map(str,predicted.columns))
        if field_names is None:field_names=fields
        if fields!=field_names:raise RuntimeError('ADMET schema changed across batches')
        predicted=predicted.copy();predicted.insert(0,'canonical_smiles',batch)
        blocks.append(predicted)
        print(f'ADMET completed {min(i+batch_size,len(smiles))}/{len(smiles)}',flush=True)
    all_predictions=pd.concat(blocks,ignore_index=True)
    if all_predictions.canonical_smiles.tolist()!=smiles:
        raise RuntimeError('ADMET candidate mapping changed after concat')
    assert field_names is not None
    renamed=all_predictions.rename(columns={x:'ADMET_AI__'+x for x in field_names})
    merged=inputs.merge(renamed,on='canonical_smiles',validate='one_to_one',sort=False)
    if len(merged)!=len(inputs) or merged.molecule_chembl_id.tolist()!=inputs.molecule_chembl_id.tolist():
        raise RuntimeError('Output merged differently than input')
    admet_columns=['ADMET_AI__'+x for x in field_names]
    # Some endpoints have NaNs; record rather than invent values.
    missing=merged[admet_columns].isna().sum().to_dict()
    count_inf=sum(int(np.isinf(pd.to_numeric(merged[col],errors='coerce')).sum()) for col in admet_columns)
    if count_inf:raise RuntimeError('Nonfinite numeric ADMET outputs')
    dst=base/'admet_ai';dst.mkdir(parents=True,exist_ok=True)
    merged.to_csv(dst/'independent_1200_with_activity_solubility_ADMET.csv',index=False)
    summary={
      'status':'INDEPENDENT_CHEMBL_ADMET_PREDICTIONS_ONLY_NOT_DOCKED',
      'admet_ai_version':version,'torch_version':torch.__version__,
      'candidate_records':len(merged),'admet_property_columns':len(admet_columns),
      'admet_property_names':field_names,
      'admet_missing_by_property':{col:int(n) for col,n in missing.items()},
      'admet_missing_total':int(sum(missing.values())),
      'candidate_model_predictions_source_sha256':source_sha,
      'candidate_library_source_sha256':library_sha,
      'elapsed_seconds':round(time.monotonic()-started,1),
      'limitations':['All values are in-silico predictions; none prove BRAF potency or ADMET safety',
        'Output columns differ in units, signs, meanings and calibration',
        'No GNINA candidate docking, experimental validation, or final medicinal candidate decision done']}
    (dst/'admet_candidate_manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:summary[k] for k in ['status','candidate_records','admet_property_columns','admet_missing_total','elapsed_seconds']},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',default='.');p.add_argument('--batch-size',type=int,default=32)
    args=p.parse_args();run(Path(args.root).resolve(),batch_size=args.batch_size)