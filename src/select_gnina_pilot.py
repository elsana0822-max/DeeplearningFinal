#!/usr/bin/env python3
"""Select diverse *trial docking inputs* from actual new-to-BRAF ChEMBL predictions.

No docking run, no measured efficacy, no final drug-candidate ranking here.
Three independently tagged sampling strata: 12 GNN-high, 4 logS-high, 4 random.
"""
from pathlib import Path
import argparse,hashlib,json,random,datetime
import pandas as pd,numpy as np
from rdkit import Chem,rdBase
from rdkit.Chem import Draw
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def select(df,seed=42):
    required={'molecule_chembl_id','canonical_smiles','ro5_violations','murcko_scaffold',
      'max_Morgan_similarity_to_strict469','murcko_scaffold_seen_in_strict469',
      'GNN_predicted_pIC50','ESOL_MLP_predicted_logS','biological_activity'}
    if not required.issubset(df.columns):raise ValueError('Missing library columns: '+str(required-set(df.columns)))
    if len(df)<100 or not df.molecule_chembl_id.is_unique or not df.canonical_smiles.is_unique:
        raise ValueError('Invalid source library size or duplicate identifiers')
    if not (df['biological_activity']=='UNMEASURED_IN_THIS_PIPELINE').all():
        raise ValueError('Unexpected measured BRAF activity source; must be candidate exploration')
    for field in ['GNN_predicted_pIC50','ESOL_MLP_predicted_logS','max_Morgan_similarity_to_strict469']:
        df[field]=pd.to_numeric(df[field],errors='raise')
        if not np.isfinite(df[field]).all():raise ValueError('Invalid numeric predictor: '+field)
    scold=df['murcko_scaffold_seen_in_strict469'].astype(str).str.lower().eq('true')
    eligible=df.loc[(~scold)&(df.ro5_violations<=1)&(df.max_Morgan_similarity_to_strict469<=0.6)&
      (df.murcko_scaffold.astype(str).str.len()>0)].copy()
    if eligible.murcko_scaffold.nunique()<40:raise ValueError('Insufficient distinct scaffolds after screening filters')
    chosen=[];seen=set()
    def take(rows,target,label):
        for _,r in rows.iterrows():
            core=r.murcko_scaffold
            if core in seen:continue
            chosen.append({**r.to_dict(),'selection_reason':label})
            seen.add(core)
            if len(chosen)==target:return
        raise ValueError('Not enough scaffold-diverse options for '+label)
    take(eligible.sort_values(['GNN_predicted_pIC50','molecule_chembl_id'],ascending=[False,True]),12,'TOP_PREDICTED_GNN_ACTIVITY_EXPLORATORY')
    take(eligible.sort_values(['ESOL_MLP_predicted_logS','molecule_chembl_id'],ascending=[False,True]),16,'TOP_PREDICTED_ESOL_LOGS_EXPLORATORY')
    remain=eligible.loc[~eligible.murcko_scaffold.isin(seen)].copy()
    if remain.empty:raise ValueError('No remaining scaffolds for random controls')
    order=list(remain.index)
    random.Random(seed).shuffle(order)
    take(remain.loc[order],20,'RANDOM_SCAFFOLD_DIVERSE_CONTROL')
    output=pd.DataFrame(chosen)
    if len(output)!=20 or output.murcko_scaffold.duplicated().any():
        raise AssertionError('Pilot diversity invariant failed')
    assert output.molecule_chembl_id.is_unique
    return output,{'source_n':len(df),'eligible_n':len(eligible),'eligible_scaffolds':int(eligible.murcko_scaffold.nunique()),
        'pilot_n':len(output),'pilot_scaffolds':int(output.murcko_scaffold.nunique()),
        'strata':output.selection_reason.value_counts().to_dict(),'similarity_threshold':0.6,'seed':seed}

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',default='.');a=p.parse_args()
    root=Path(a.root).resolve()
    src=root/'experiment/screening/independent_chembl/predictions/candidate_GNN_MLP_predictions.csv'
    predmanifest=root/'experiment/screening/independent_chembl/predictions/prediction_manifest.json'
    if not src.is_file() or not predmanifest.is_file():raise SystemExit('No actual independent GNN/MLP results')
    meta=json.loads(predmanifest.read_text())
    if meta['status']!='INDEPENDENT_CHEMBL_GNN_MLP_INFERENCE_ONLY_NOT_DOCKED':raise RuntimeError('Wrong predictor source')
    df=pd.read_csv(src)
    if len(df)!=meta['candidate_records']:raise RuntimeError('Source candidate count mismatch')
    selection,summary=select(df)
    out=root/'experiment/screening/independent_chembl/gnina_pilot'
    out.mkdir(parents=True,exist_ok=True)
    selection.to_csv(out/'docking_pilot_20_compounds.csv',index=False)
    molecules=[Chem.MolFromSmiles(smiles) for smiles in selection.canonical_smiles]
    if any(m is None for m in molecules):raise RuntimeError('Invalid selected SMILES')
    legends=[f'{r.molecule_chembl_id} | {r.selection_reason.split("_")[0]}\nGNN pIC50={r.GNN_predicted_pIC50:.2f}; logS={r.ESOL_MLP_predicted_logS:.2f}' for r in selection.itertuples(index=False)]
    image=Draw.MolsToGridImage(molecules,molsPerRow=4,subImgSize=(300,240),legends=legends)
    image.save(out/'docking_pilot_20_structures.png')
    fig,ax=plt.subplots(figsize=(7,5))
    ax.scatter(df.GNN_predicted_pIC50,df.ESOL_MLP_predicted_logS,s=12,alpha=.3,label='1,200 independently sampled structures')
    ax.scatter(selection.GNN_predicted_pIC50,selection.ESOL_MLP_predicted_logS,s=60,marker='x',label='20 pilot docking inputs')
    ax.set(xlabel='GNN predicted pIC50 (not measured)',ylabel='ESOL MLP predicted logS (not measured)',title='Small diverse GNINA docking pilot selection')
    ax.legend();fig.tight_layout();fig.savefig(out/'docking_pilot_vs_library.png',dpi=180);plt.close(fig)
    summary.update({'status':'INPUTS_FOR_PROSPECTIVE_GNINA_PILOT_NOT_DOCKED','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'source_prediction_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
      'rdkit_version':rdBase.rdkitVersion,
      'limitations':['Selection groups were chosen before GNINA or ADMET; no actual docking affinity is present.',
       'MLP/GNN predictions are uncertain out of domain and may be biased.',
       'Only 3,000 fixed-offset ChEMBL records were sampled initially; no claim to represent all ChEMBL.']})
    (out/'pilot_manifest.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(summary,indent=2,ensure_ascii=False))

if __name__=='__main__':main()