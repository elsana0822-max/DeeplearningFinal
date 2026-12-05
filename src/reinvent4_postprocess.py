#!/usr/bin/env python3
"""Analyse GENUINE REINVENT4 prior samples, never substitute fake molecules."""
import argparse, hashlib, json, math, csv
from pathlib import Path
import pandas as pd
from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, Lipinski, Crippen, QED, rdMolDescriptors
from rdkit.Chem.Scaffolds import MurckoScaffold


def checksum(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()


def standardize(smiles):
    m=Chem.MolFromSmiles(str(smiles))
    if not m or len(Chem.GetMolFrags(m))!=1: return None
    if any(a.GetAtomicNum() not in (1,6,7,8,9,15,16,17,35,53) for a in m.GetAtoms()): return None
    return Chem.MolToSmiles(m,canonical=True,isomericSmiles=True),m


def known(path,column):
    df=pd.read_csv(path, usecols=[column])
    ans=set()
    for smi in df[column].dropna().astype(str):
        x=standardize(smi)
        if x: ans.add(x[0])
    return ans


def main(root,raw,metadata,outdir):
    root,raw,metadata,outdir=map(Path,[root,raw,metadata,outdir])
    outdir.mkdir(parents=True,exist_ok=True)
    if not raw.is_file() or not metadata.is_file(): raise FileNotFoundError('Real raw sampling output and checkpoint metadata required')
    meta=json.loads(metadata.read_text())
    if not meta.get('checkpoint_verified') or meta.get('model_family')!='REINVENT4_Reinvent_RNN':
        raise RuntimeError('Official REINVENT4 prior identity not verified; no valid generation claim')
    original=pd.read_csv(raw)
    if 'SMILES' not in original.columns or not len(original):raise ValueError('Real generator did not produce usable SMILES CSV')
    braf=known(root/'experiment/screening/braf_known_activity_structures.csv.gz','canonical_smiles')
    strict=known(root/'experiment/results/strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv','smiles')
    existing=known(root/'experiment/screening/independent_chembl/candidate_library.csv','canonical_smiles')
    old_ids=braf|strict|existing
    seen=set();per_scaffold={};res=[];counters={}
    def bump(k):counters[k]=counters.get(k,0)+1
    for i,row in original.iterrows():
        x=standardize(row.SMILES)
        if not x:bump('invalid_or_unsuitable_structure');continue
        smi,m=x
        if smi in seen:bump('duplicate_in_sampling');continue
        seen.add(smi)
        if smi in old_ids:bump('duplicate_existing_or_historical');continue
        mw=Descriptors.MolWt(m); logp=Crippen.MolLogP(m)
        hbd=Lipinski.NumHDonors(m);hba=Lipinski.NumHAcceptors(m)
        violations=sum([mw>500,logp>5,hbd>5,hba>10])
        if violations>1:bump('Ro5_gt1');continue
        scaffold=MurckoScaffold.MurckoScaffoldSmiles(mol=m,includeChirality=False)
        if not scaffold:bump('empty_scaffold');continue
        if per_scaffold.get(scaffold,0)>=2:bump('scaffold_quota_exceeded');continue
        per_scaffold[scaffold]=per_scaffold.get(scaffold,0)+1
        nll=row.get('NLL',None)
        res.append({'generated_id':f'REINVENT4_{len(res)+1:04d}','canonical_smiles':smi,
            'source_sample_index':int(i),'NLL':float(nll) if pd.notna(nll) else None,
            'MW_Da':round(mw,5),'logP':round(logp,5),'HBD':hbd,'HBA':hba,
            'Ro5_violations':violations,'QED':round(QED.qed(m),7),
            'Murcko_scaffold':scaffold,'experimental_BRAF_activity':'NOT_MEASURED',
            'BRAF_GNN_activity':'NOT_INFERRED','GNINA_docking':'NOT_RUN'})
    ans=pd.DataFrame(res)
    if ans.empty:
        ans=pd.DataFrame(columns=['generated_id','canonical_smiles','source_sample_index','NLL','MW_Da','logP','HBD','HBA','Ro5_violations','QED','Murcko_scaffold','experimental_BRAF_activity','BRAF_GNN_activity','GNINA_docking'])
    ans.to_csv(outdir/'generated_qc_candidates.csv',index=False)
    manifest={'status':'REAL_REINVENT4_PRIOR_SAMPLING_AND_RDKit_QC_ONLY','model_family':meta['model_family'],
     'official_reinvent4_git_commit':meta.get('upstream_git_sha'), 'checkpoint_url':meta['checkpoint_url'],
     'checkpoint_md5':meta['checkpoint_md5'], 'seed':meta['seed'], 'raw_samples':len(original),
     'raw_sample_file_sha256':checksum(raw),'filtered_candidates':len(ans),
     'scaffolds':ans.Murcko_scaffold.nunique(),'removed_breakdown':counters,
     'exclude_all_known_braf_and_current_1200_by_canonical_smiles':True,
     'note':'No REINVENT transfer learning or reinforcement learning was done. Prior sampled without target-specific conditioning; output is NOT a BRAF inhibitor or a proposed drug. All activity/docking must be independently predicted before lead claims.',
     'rdkit_version':rdBase.rdkitVersion,'sources':{'raw':str(raw),'metadata':str(metadata)}}
    if meta.get('mode')=='BRAF_train_split_transfer_learning':
        manifest['status']='REAL_REINVENT4_BRAF_TL_SAMPLING_AND_RDKit_QC'
        manifest['note']='Real REINVENT4 prior adapted by transfer learning on only high-pIC50 BRAF V600E TRAIN split molecules, with validation-only split. No RL, no experimental validation or new docking; this is chemistry-distribution transfer, not verified target activity.'
        manifest['transfer_learning_details']=meta.get('transfer_learning_details',{})
        manifest['adapted_agent_sha256']=meta.get('adapted_agent_sha256')
    (outdir/'generation_qc_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':manifest['status'],'raw':len(original),'filtered':len(ans),'scaffolds':manifest['scaffolds']},indent=2))
    if len(ans)==0:raise RuntimeError('REINVENT4 emitted samples but no molecules passed valid/novel/QC filters; record real failure.')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',default='.');p.add_argument('--raw',required=True);p.add_argument('--metadata',required=True);p.add_argument('--outdir',default='experiment/results/reinvent4_cpu');a=p.parse_args();main(a.root,a.raw,a.metadata,a.outdir)