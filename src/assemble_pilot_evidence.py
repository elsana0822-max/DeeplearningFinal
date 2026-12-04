#!/usr/bin/env python3
"""Join real GNN/MLP/ADMET predictions onto 20 scaffold-diverse GNINA trial inputs.

Output is a pre-docking descriptive scorecard, NOT a safety decision or final hit.
"""
from pathlib import Path
import argparse,hashlib,json,datetime
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ENDPOINTS=['AMES','hERG','DILI','ClinTox','Bioavailability_Ma',
           'HIA_Hou','Pgp_Broccatelli','CYP3A4_Veith','Caco2_Wang',
           'Solubility_AqSolDB','QED','PAINS_alert','BRENK_alert']

def run(root):
    root=Path(root).resolve()
    base=root/'experiment/screening/independent_chembl'
    source=base/'gnina_pilot/docking_pilot_20_compounds.csv'
    selectmanifest=base/'gnina_pilot/pilot_manifest.json'
    admet=base/'predictions/admet_ai/independent_1200_with_activity_solubility_ADMET.csv'
    admetmanifest=base/'predictions/admet_ai/admet_candidate_manifest.json'
    for p in [source,selectmanifest,admet,admetmanifest]:
        if not p.exists():raise RuntimeError('Required real screening input absent: '+str(p))
    sm=json.loads(selectmanifest.read_text())
    am=json.loads(admetmanifest.read_text())
    if sm.get('status')!='INPUTS_FOR_PROSPECTIVE_GNINA_PILOT_NOT_DOCKED' or am.get('status')!='INDEPENDENT_CHEMBL_ADMET_PREDICTIONS_ONLY_NOT_DOCKED':
        raise RuntimeError('The pilot selection or ADMET predictions are not complete')
    pilot=pd.read_csv(source)
    preds=pd.read_csv(admet)
    if len(pilot)!=20 or len(preds)!=am['candidate_records'] or len(preds)!=1200:raise RuntimeError('Unexpected row counts')
    if pilot.molecule_chembl_id.duplicated().any() or preds.molecule_chembl_id.duplicated().any():raise RuntimeError('Duplicate IDs')
    for name in ENDPOINTS:
        if 'ADMET_AI__'+name not in preds.columns:raise RuntimeError('Missing named endpoint: '+name)
    selected_cols=['molecule_chembl_id','canonical_smiles']+['ADMET_AI__'+x for x in ENDPOINTS]
    selected=preds[selected_cols].copy()
    merged=pilot.merge(selected,on=['molecule_chembl_id','canonical_smiles'],how='left',validate='one_to_one',sort=False)
    if len(merged)!=20 or merged.molecule_chembl_id.tolist()!=pilot.molecule_chembl_id.tolist():
        raise RuntimeError('Pilot compound order is not preserved')
    if merged[['ADMET_AI__'+x for x in ENDPOINTS]].isna().any().any():
        raise RuntimeError('Missing selected ADMET predictions; no values filled')
    out=base/'gnina_pilot'
    merged.to_csv(out/'pilot_20_pre_docking_multimodel_scorecard.csv',index=False)
    info={'status':'MULTIMODEL_SCORECARD_INPUT_FOR_GNINA_NOT_DOCKED',
      'pilot_count':len(merged),'distinct_murcko_scaffolds':int(merged.murcko_scaffold.nunique()),
      'selection_reason_counts':merged.selection_reason.value_counts().to_dict(),
      'admet_ai_version':am['admet_ai_version'],'endpoint_fields_in_scorecard':ENDPOINTS,
      'input_pilot_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
      'input_admet_sha256':hashlib.sha256(admet.read_bytes()).hexdigest(),
      'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'warnings':['20 molecules are trial docking INPUTS not experimentally validated hits',
                  'No candidate GNINA affinity or RMSD exists yet',
                  'Raw ADMET classifier outputs, regression outputs, percentile outputs and predicted pIC50/logS must not be added or treated as a calibrated total score',
                  'No safety/clinical efficacy conclusions are supported']}
    (out/'pilot_20_scorecard_manifest.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    fig,ax=plt.subplots(figsize=(8,5.5))
    symbol_map={'TOP_PREDICTED_GNN_ACTIVITY_EXPLORATORY':'o','TOP_PREDICTED_ESOL_LOGS_EXPLORATORY':'s','RANDOM_SCAFFOLD_DIVERSE_CONTROL':'^'}
    for cat,group in merged.groupby('selection_reason'):
        ax.scatter(group.GNN_predicted_pIC50,group.ESOL_MLP_predicted_logS,
                   label=cat.replace('_EXPLORATORY','').replace('_',' ').title(),marker=symbol_map.get(cat,'o'),s=70,alpha=.8)
    for row in merged.itertuples(index=False):
        ax.annotate(row.molecule_chembl_id.replace('CHEMBL',''),(row.GNN_predicted_pIC50,row.ESOL_MLP_predicted_logS),fontsize=6,xytext=(4,3),textcoords='offset points')
    ax.set(xlabel='Predicted GNN pIC50 (not measured)',ylabel='Predicted ESOL MLP logS (not measured)',title='20 structurally diverse trial docking inputs, ADMET evaluated')
    ax.legend(fontsize=7);fig.tight_layout();fig.savefig(out/'pilot_20_pre_docking_model_scatter.png',dpi=180);plt.close(fig)
    print(json.dumps({'status':info['status'],'pilot_count':info['pilot_count'],'selected_admet_endpoints':len(ENDPOINTS)},ensure_ascii=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',default='.');a=p.parse_args();run(a.root)