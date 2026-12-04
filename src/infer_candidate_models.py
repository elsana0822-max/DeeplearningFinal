#!/usr/bin/env python3
"""Apply previously trained GCN/ESOL MLP to independent candidate structures.

No training occurs. Outputs are computational estimates, not measured pIC50,
logS, BRAF target selectivity, drug safety or clinical effect.
"""
from __future__ import annotations
import argparse,hashlib,json,datetime
from pathlib import Path
import numpy as np,pandas as pd
import torch
from torch import nn
from torch_geometric.data import Data
from torch_geometric.nn import GCNConv,global_mean_pool
from torch_geometric.loader import DataLoader
from rdkit import Chem,DataStructs,rdBase
from rdkit.Chem import Descriptors,Crippen,Lipinski,rdMolDescriptors,rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

class GCNRegressor(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1=GCNConv(7,64)
        self.conv2=GCNConv(64,64)
        self.head=nn.Sequential(nn.Linear(64,32),nn.ReLU(),nn.Linear(32,1))
    def forward(self,graph):
        x=torch.relu(self.conv1(graph.x,graph.edge_index))
        x=torch.relu(self.conv2(x,graph.edge_index))
        return self.head(global_mean_pool(x,graph.batch)).view(-1)

class ESOLMLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers=nn.Sequential(nn.Linear(6,32),nn.ReLU(),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,1))
    def forward(self,x):return self.layers(x).view(-1)

def to_graph(mol,i):
    x=[[a.GetAtomicNum()/100.,a.GetDegree()/6.,a.GetFormalCharge()/4.,
        int(a.GetHybridization())/6.,float(a.GetIsAromatic()),float(a.IsInRing()),
        a.GetTotalNumHs()/4.] for a in mol.GetAtoms()]
    edges=[]
    for b in mol.GetBonds():
        j,k=b.GetBeginAtomIdx(),b.GetEndAtomIdx()
        edges.extend([(j,k),(k,j)])
    edge=torch.tensor(edges,dtype=torch.long).t().contiguous() if edges else torch.empty((2,0),dtype=torch.long)
    return Data(x=torch.tensor(x,dtype=torch.float32),edge_index=edge,idx=torch.tensor([i],dtype=torch.long))

def features(m):
    return [Descriptors.MolWt(m),Crippen.MolLogP(m),Lipinski.NumHDonors(m),
            Lipinski.NumHAcceptors(m),rdMolDescriptors.CalcTPSA(m),Lipinski.NumRotatableBonds(m)]

def run(root:Path,max_count:int=2500):
    folder=root/'experiment/screening/independent_chembl'
    library=folder/'candidate_library.csv'
    manifest=folder/'library_manifest.json'
    if not library.exists() or not manifest.exists():
        raise RuntimeError('Independent candidate_library.csv/library_manifest.json absent. Run real ChEMBL CPU collection first.')
    src_meta=json.loads(manifest.read_text())
    if src_meta.get('status')!='COMPLETE_LIBRARY_CONSTRUCTION_NOT_ACTIVITY_SCREENING':
        raise RuntimeError('ChEMBL independent candidate data incomplete')
    expected=src_meta.get('candidate_file_sha256')
    if hashlib.sha256(library.read_bytes()).hexdigest()!=expected:
        raise RuntimeError('Independent candidate source SHA256 does not match manifest')
    raw=pd.read_csv(library,encoding='utf-8-sig')
    needed={'molecule_chembl_id','canonical_smiles','murcko_scaffold','mw','logp'}
    if len(raw)<1 or len(raw)>max_count or not needed.issubset(raw.columns):
        raise RuntimeError('Invalid candidate library data size or schema')
    if not raw.molecule_chembl_id.is_unique or not raw.canonical_smiles.is_unique:raise RuntimeError('Duplicate candidates')

    rf_source=root/'experiment/results/strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv'
    gnn_ck=root/'experiment/results/gnn_strict_v600e/model_checkpoint.pt'
    mlp_ck=root/'experiment/results/solubility_mlp/mlp_checkpoint.pt'
    esol_source=root/'experiment/results/solubility_mlp/esol_scaffold_split_and_predictions.csv'
    for p in (rf_source,gnn_ck,mlp_ck,esol_source):
        if not p.exists():raise RuntimeError(f'Missing verified source file: {p}. Run scripts/restore_and_verify.py.')
    rf=pd.read_csv(rf_source)
    known=set(rf.smiles)
    if any(s in known for s in raw.canonical_smiles):raise RuntimeError('Known strict BRAF training structure slipped into new library')
    known_scaffolds=set(rf.scaffold)
    mols=[];graphs=[];features_arr=[];smiles_canon=[]
    for i,s in enumerate(raw.canonical_smiles):
        mol=Chem.MolFromSmiles(s)
        if mol is None or len(Chem.GetMolFrags(mol))!=1:raise RuntimeError(f'Invalid candidate at row {i}')
        canon=Chem.MolToSmiles(mol,isomericSmiles=True)
        if canon!=s:raise RuntimeError(f'Canonical mismatch at row {i}')
        desc=features(mol)
        if abs(desc[0]-raw.iloc[i].mw)>0.01 or abs(desc[1]-raw.iloc[i].logp)>0.01:
            raise RuntimeError(f'RDKit fingerprint/descriptor discrepancy at row {i}')
        mols.append(mol);graphs.append(to_graph(mol,i));features_arr.append(desc);smiles_canon.append(canon)
    gck=torch.load(gnn_ck,map_location='cpu',weights_only=True)
    mck=torch.load(mlp_ck,map_location='cpu',weights_only=True)
    if gck['input_features']!=7 or gck['hidden_size']!=64 or mck['features']!=['MolWt','MolLogP','HBD','HBA','TPSA','RotBonds']:
        raise RuntimeError('Stored model architecture/feature names do not match inference implementation')
    gnn=GCNRegressor().eval();gnn.load_state_dict(gck['state_dict'])
    pred=np.full(len(raw),np.nan,dtype=float)
    with torch.no_grad():
        for batch in DataLoader(graphs,batch_size=64,shuffle=False):
            rawval=gnn(batch).numpy()*float(gck['label_std'])+float(gck['label_mean'])
            idx=batch.idx.numpy().astype(int)
            pred[idx]=rawval
    mlp=ESOLMLP().eval();mlp.load_state_dict(mck['state_dict'])
    ff=np.array(features_arr,dtype=float)
    scaled=(ff-np.array(mck['scaler_mean']))/np.array(mck['scaler_scale'])
    with torch.no_grad():
        logS=mlp(torch.tensor(scaled,dtype=torch.float32)).numpy()*float(mck['label_std'])+float(mck['label_mean'])
    if not(np.isfinite(pred).all() and np.isfinite(logS).all()):raise RuntimeError('Nonfinite model outputs')

    refmols=[Chem.MolFromSmiles(s) for s in rf.smiles]
    mf=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=2048)
    trainfps=[mf.GetFingerprint(m) for m in refmols]
    max_similarity=[]
    for mol in mols:
        sims=DataStructs.BulkTanimotoSimilarity(mf.GetFingerprint(mol),trainfps)
        max_similarity.append(float(max(sims)) if sims else 0.)
    esol=pd.read_csv(esol_source)
    train_mw=esol.loc[esol.split=='train','MolWt'].to_numpy(dtype=float)
    lo,hi=np.quantile(train_mw,[.01,.99])
    out=raw.copy()
    out['GNN_predicted_pIC50']=pred
    out['ESOL_MLP_predicted_logS']=logS
    out['max_Morgan_similarity_to_strict469']=max_similarity
    out['murcko_scaffold_seen_in_strict469']=out.murcko_scaffold.isin(known_scaffolds)
    out['ESOL_train_MW_outside_1st_99th_percentiles']=(ff[:,0]<lo)|(ff[:,0]>hi)
    out['score_status']='PREDICTED_NOT_MEASURED'
    outdir=folder/'predictions'
    outdir.mkdir(parents=True,exist_ok=True)
    out.to_csv(outdir/'candidate_GNN_MLP_predictions.csv',index=False)
    summary={'status':'INDEPENDENT_CHEMBL_GNN_MLP_INFERENCE_ONLY_NOT_DOCKED',
        'candidate_records':len(out),'source_candidate_sha256':expected,
        'source_model_GNN_sha256':hashlib.sha256(gnn_ck.read_bytes()).hexdigest(),
        'source_model_MLP_sha256':hashlib.sha256(mlp_ck.read_bytes()).hexdigest(),
        'count_ESOL_MW_out_of_range':int(out['ESOL_train_MW_outside_1st_99th_percentiles'].sum()),
        'count_scaffold_seen_in_strict469':int(out['murcko_scaffold_seen_in_strict469'].sum()),
        'prediction_ranges':{'pIC50':[float(pred.min()),float(pred.max())], 'logS':[float(logS.min()),float(logS.max())]},
        'software_versions':{'torch':torch.__version__,'rdkit':rdBase.rdkitVersion},
        'scientific_limitations':['No GNINA candidate docking or ADMET-AI evaluation performed in this script.',
            'GNN/MLP predictions are exploratory, not experimental proof of target selectivity or safety.',
            'Reported model test MAE does not directly quantify out-of-domain candidate uncertainty.',
            'Do not generate final candidate ranks from activity and solubility alone.']}
    (outdir/'prediction_manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    fig,ax=plt.subplots(figsize=(6.5,5))
    ax.scatter(out['GNN_predicted_pIC50'],out['ESOL_MLP_predicted_logS'],s=13,alpha=.6)
    ax.set(xlabel='GNN predicted pIC50 (BRAF V600E)',ylabel='MLP predicted logS (ESOL)',
           title='Independent ChEMBL library, preliminary model predictions')
    fig.tight_layout();fig.savefig(outdir/'candidate_GNN_MLP_scatter.png',dpi=180);plt.close(fig)
    print(json.dumps({'status':summary['status'],'candidate_records':len(out),'outdir':str(outdir)},indent=2))
    return summary

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',default='.');p.add_argument('--max-count',type=int,default=2500)
    args=p.parse_args();run(Path(args.root).resolve(),args.max_count)
if __name__=='__main__':main()