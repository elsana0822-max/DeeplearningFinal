#!/usr/bin/env python3
"""Predict BRAF GCN pIC50 and ESOL MLP logS for REAL Mol2Mol lead-seeded analogues.

The analogues were generated from the two selected BRAF virtual-screening leads, but activity is not experimentally measured.
"""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np,pandas as pd,torch
from rdkit import Chem,DataStructs,rdBase
from rdkit.Chem import rdFingerprintGenerator
from torch_geometric.loader import DataLoader
from infer_candidate_models import GCNRegressor,ESOLMLP,to_graph,features
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main(root):
    root=Path(root)
    dst=root/'experiment/results/reinvent4_lead_mol2mol'
    qc=dst/'lead_seeded_analogue_candidates.csv';mani=dst/'mol2mol_generation_manifest.json'
    if not qc.exists() or not mani.exists():raise RuntimeError('No real verified REINVENT4 sampling. Refusing to predict synthetic placeholder molecules.')
    meta=json.loads(mani.read_text())
    if meta.get('status')!='ACTUAL_REINVENT4_MOL2MOL_TWO_SELECTED_LEADS_GENERATION_ONLY':raise RuntimeError('REINVENT4 generation manifest did not pass')
    inp=pd.read_csv(qc)
    if not (1<=len(inp)<=500) or inp.canonical_smiles.duplicated().any() or inp.generated_id.duplicated().any():raise RuntimeError('Invalid generated compound ID/SMILES count')
    rf=root/'experiment/results/strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv'
    gnn=root/'experiment/results/gnn_strict_v600e/model_checkpoint.pt'
    mlp=root/'experiment/results/solubility_mlp/mlp_checkpoint.pt'
    lib=root/'experiment/screening/independent_chembl/candidate_library.csv'
    for p in [rf,gnn,mlp,lib]:
        if not p.is_file():raise FileNotFoundError('Missing real archived model or reference dataset: '+str(p))
    old=pd.read_csv(rf);other=pd.read_csv(lib)
    existing=set(old.smiles)|set(other.canonical_smiles)
    mols=[];graphs=[];feat=[]
    for i,row in inp.iterrows():
        smi=row.canonical_smiles
        m=Chem.MolFromSmiles(smi)
        if m is None or Chem.MolToSmiles(m,isomericSmiles=True)!=smi or smi in existing:raise RuntimeError('Unvalidated REINVENT generated structure at index '+str(i))
        mols.append(m);graphs.append(to_graph(m,i));feat.append(features(m))
    gck=torch.load(gnn,map_location='cpu',weights_only=True)
    mck=torch.load(mlp,map_location='cpu',weights_only=True)
    gmodel=GCNRegressor().eval();gmodel.load_state_dict(gck['state_dict']);
    mlmodel=ESOLMLP().eval();mlmodel.load_state_dict(mck['state_dict']);
    values=np.full(len(inp),np.nan,dtype=np.float64)
    with torch.no_grad():
        for batch in DataLoader(graphs,batch_size=48,shuffle=False):
            v=gmodel(batch).numpy()*float(gck['label_std'])+float(gck['label_mean']);values[batch.idx.numpy().astype(int)]=v
        xx=(np.array(feat,dtype=np.float64)-np.array(mck['scaler_mean']))/np.array(mck['scaler_scale'])
        logS=mlmodel(torch.tensor(xx,dtype=torch.float32)).numpy()*float(mck['label_std'])+float(mck['label_mean'])
    if not (np.isfinite(values).all() and np.isfinite(logS).all()):raise RuntimeError('Nonfinite generated molecule prediction')
    fp=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=2048)
    known_fps=[fp.GetFingerprint(Chem.MolFromSmiles(s)) for s in old.smiles]
    chembl_fps=[fp.GetFingerprint(Chem.MolFromSmiles(s)) for s in other.canonical_smiles]
    max_old=[];max_ch=[]
    for m in mols:
        x=fp.GetFingerprint(m)
        max_old.append(max(DataStructs.BulkTanimotoSimilarity(x,known_fps)))
        max_ch.append(max(DataStructs.BulkTanimotoSimilarity(x,chembl_fps)))
    pred=inp.copy()
    pred['GNN_predicted_pIC50_NOT_MEASURED']=values
    pred['ESOL_MLP_predicted_logS_NOT_MEASURED']=logS
    pred['max_Tanimoto_to_training_469']=max_old
    pred['max_Tanimoto_to_independent_chEMBL_1200']=max_ch
    pred['protein_docking_status']='NOT_DOCKED'
    pred['admet_status']='NOT_COMPUTED'
    pred.to_csv(dst/'generated_GNN_MLP_predictions.csv',index=False)
    fig,ax=plt.subplots(figsize=(7,4.6));ax.scatter(values,logS,s=20,alpha=.7)
    ax.set(xlabel='BRAF GNN predicted pIC50 (not measured)',ylabel='ESOL MLP predicted logS (not measured)',title='CHEMBL7312 / CHEMBL266979 Mol2Mol analogues: predicted only')
    fig.tight_layout();fig.savefig(dst/'generated_model_predictions.png',dpi=190);plt.close(fig)
    out={'status':'REAL_REINVENT4_LEAD_MOL2MOL_GNN_MLP_EXPLORATORY_INFERENCE','source_sample_sha256':sha(qc),
     'gnn_checkpoint_sha256':sha(gnn),'mlp_checkpoint_sha256':sha(mlp),
     'molecules':len(pred),'unique_scaffolds':pred.Murcko_scaffold.nunique(),
     'gnn_predicted_range':[float(values.min()),float(values.max())],
     'mlp_predicted_logS_range':[float(logS.min()),float(logS.max())],
     'max_tanimoto_to_training_469_range':[min(max_old),max(max_old)],
     'torch_version':torch.__version__,'rdkit_version':rdBase.rdkitVersion,
     'limitations':['Genuine Mol2Mol conditional sampling from two actual shortlisted lead SMILES, not experimental activity or Reinvent RL',
       'BRAF GNN predicted pIC50 suffers out-of-domain extrapolation; no biological activity measured',
       'ESOL logS prediction not a measured assay',
       'No GNINA docking or ADMET-AI executed on these new molecules by this script']}
    (dst/'generated_prediction_manifest.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',default='.');args=parser.parse_args();main(args.root)