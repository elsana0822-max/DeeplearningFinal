#!/usr/bin/env python3
"""Verifies user-supplied *actual* experiment outputs. Does not train models."""
from pathlib import Path
import hashlib, json, csv, sys, math
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from rdkit import Chem
from rdkit.Chem import rdMolAlign
ROOT=Path(__file__).resolve().parents[1]
results=ROOT/'experiment'/'results'
checks={}
def ok(name,val):
    assert val, 'FAILED: '+name
    checks[name]='PASS'

rf=pd.read_csv(results/'strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv')
gnn=pd.read_csv(results/'gnn_strict_v600e/predictions.csv')
mlp=pd.read_csv(results/'solubility_mlp/braf469_predicted_logS.csv')
admet=pd.read_csv(results/'admet_ai/braf469_mlp_plus_admet_predictions.csv')
rfm=json.loads((results/'strict_v600e_rf/rf_baseline_metrics.json').read_text())
gm=json.loads((results/'gnn_strict_v600e/gnn_metrics.json').read_text())
em=json.loads((results/'solubility_mlp/solubility_mlp_metrics.json').read_text())
am=json.loads((results/'admet_ai/admet_run_manifest.json').read_text())

ok('RF count 469 and SMILES unique',len(rf)==469 and rf.smiles.is_unique)
ok('GNN count 469 and SMILES unique',len(gnn)==469 and gnn.smiles.is_unique)
ok('ESOL-MLP BRAF count 469',len(mlp)==469 and mlp.smiles.is_unique)
ok('ADMET count 469',len(admet)==469 and admet.smiles.is_unique)
ok('strict 469 SMILES aligned RF-GNN-MLP-ADMET',set(rf.smiles)==set(gnn.smiles)==set(mlp.smiles)==set(admet.smiles))
for key in ['train','validation','test']:
    a=set(rf.loc[rf.split==key,'smiles']);b=set(gnn.loc[gnn.split==key,'smiles'])
    ok(f'RF-GNN {key} compound IDs aligned',a==b)
    y=rf.loc[rf.split==key,'pIC50'].to_numpy(dtype=float)
    pred=rf.loc[rf.split==key,'rf_prediction_pIC50'].to_numpy(dtype=float)
    ok(f'RF {key} MAE matches JSON',abs(float(mean_absolute_error(y,pred))-rfm['metrics'][f'RF_{key}']['MAE'])<1e-8)
    g=gnn.loc[gnn.split==key]
    yg=g.actual_pIC50.to_numpy(dtype=float);pg=g.prediction_pIC50.to_numpy(dtype=float)
    ok(f'GNN {key} MAE matches JSON',abs(float(mean_absolute_error(yg,pg))-gm['metrics'][key]['mae'])<1e-8)
    ok(f'GNN {key} RMSE matches JSON',abs(float(np.sqrt(mean_squared_error(yg,pg)))-gm['metrics'][key]['rmse'])<1e-8)
    ok(f'GNN {key} R2 matches JSON',abs(float(r2_score(yg,pg))-gm['metrics'][key]['r2'])<1e-8)

ok('ESOL MLP 469 finite predicted logS',np.isfinite(mlp.predicted_logS).all())
ok('MLP source tracks 469 BRAF',em['braf_structures_predicted']==469)
ok('ADMET no missing values',not admet.isna().any().any())
ok('ADMET manifest count',am['input_molecules']==469 and am['output_molecules']==469)
ok('ADMET MLP predicted-logS equality',np.allclose(admet.sort_values('smiles')['predicted_logS'],mlp.sort_values('smiles')['predicted_logS']))

orig=Chem.SDMolSupplier(str(results/'gnina_redocking/5i4_bound_B_801.sdf'),removeHs=True)[0]
docked=[m for m in Chem.SDMolSupplier(str(results/'gnina_redocking/5i4_redocked.sdf'),removeHs=True) if m is not None]
manifest=json.loads((results/'gnina_redocking/redocking_manifest.json').read_text())
ok('GNINA 5 poses',len(docked)==5)
for i,m in enumerate(docked):
    rmsd=float(rdMolAlign.CalcRMS(m,orig,maxMatches=10000))
    ok(f'GNINA pose {i+1} RMSD matches',abs(rmsd-manifest['pose_rmsd_angstrom'][i])<1e-5)
ok('GNINA top1 RMSD below configured threshold',manifest['top_pose_rmsd_angstrom']<=2.0)

manifest_path=ROOT/'ARTIFACT_MANIFEST.csv'
with manifest_path.open(encoding='utf-8',newline='') as f:
    original=list(csv.DictReader(f))
for item in original:
    dest=ROOT/item['stored_path']
    ok('manifest bytes SHA256: '+item['stored_path'],dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()==item['sha256'])

report={'status':'VERIFIED_EXPERIMENT_ARTIFACT_INTEGRITY','checks_total':len(checks),'passed':len(checks),'checks':checks,
        'warning':'Passing these file-integrity tests does not prove experimental drug efficacy or model generalization.'}
p=ROOT/'experiment'/'verification_summary.json'
p.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'status':report['status'],'checks_total':len(checks),'passed':len(checks)},indent=2))