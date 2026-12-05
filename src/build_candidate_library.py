#!/usr/bin/env python3
"""Reproducible CPU-only ChEMBL structure-library builder, NOT a docking or hit finder.

API mode downloads a bounded, systematic set of ChEMBL molecule-record windows,
and uses the pinned historical ChEMBL37 parent BRAF (CHEMBL5145) activity
snapshot to exclude known BRAF-tested IDs and exact overlapping canonical SMILES.
No target IC50/pIC50 is imported into the new candidate list; it is not a
prospective validation, a random universe sample, or a discovered BRAF hit.
"""
from __future__ import annotations
import argparse, csv, gzip, hashlib, json, os, sys, time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, Crippen, Lipinski
from rdkit.Chem.Scaffolds import MurckoScaffold
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

API = 'https://www.ebi.ac.uk/chembl/api/data'
REQUIRED_ELEMENTS = {1, 5, 6, 7, 8, 9, 14, 15, 16, 17, 35, 53}
DEFAULT_OFFSETS = '0,500,1000,1500,2000,2500'

def canonicalize(smiles):
    if not smiles or not isinstance(smiles,str): return None
    try:
        mol=Chem.MolFromSmiles(smiles)
        if mol is None or len(Chem.GetMolFrags(mol))!=1:return None
        if any(a.GetAtomicNum() not in REQUIRED_ELEMENTS for a in mol.GetAtoms()):return None
        can=Chem.MolToSmiles(mol,isomericSmiles=True)
        if not can:return None
        return mol,can
    except Exception: return None

def props(mol):
    mw=Descriptors.MolWt(mol); logp=Crippen.MolLogP(mol)
    hbd=Lipinski.NumHDonors(mol); hba=Lipinski.NumHAcceptors(mol)
    violations=int(sum([mw>500,logp>5,hbd>5,hba>10]))
    scaffold=Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(mol),isomericSmiles=True)
    return {'mw':round(mw,3),'logp':round(logp,3),'hbd':int(hbd),'hba':int(hba),
            'ro5_violations':violations,'murcko_scaffold':scaffold}

def session():
    s=requests.Session()
    r=Retry(total=4,backoff_factor=1.2,status_forcelist=(429,500,502,503,504),allowed_methods=['GET'])
    s.mount('https://',HTTPAdapter(max_retries=r))
    s.headers['User-Agent']='DeeplearningFinal-reproducible-virtual-screening/1.0'
    return s

def page(s,resource,params):
    resp=s.get(f'{API}/{resource}.json',params=params,timeout=(20,90))
    resp.raise_for_status()
    obj=resp.json()
    if not isinstance(obj,dict) or not isinstance(obj.get('page_meta'),dict):raise RuntimeError(f'Bad paginated ChEMBL response: {resp.url}')
    return obj,resp.url

def collect_api(offsets,page_size,per_window,s,known_structures_gz,known_ids_gz):
    # The BRAF reference is sourced from the user's previously executed Codex ChEMBL37
    # run, not re-downloaded via an unreliable 25k-activity API pagination endpoint.
    for file in (known_structures_gz,known_ids_gz):
        if not Path(file).exists():
            raise RuntimeError('Missing ChEMBL37 BRAF-known exclusion snapshot: '+str(file))
    braf_ids=set(); braf_smiles=set(); braf_pairs=0
    with gzip.open(known_ids_gz,'rt',encoding='utf-8') as fp:
        for line in fp:
            if line.strip():braf_ids.add(line.strip())
    with gzip.open(known_structures_gz,'rt',encoding='utf-8',newline='') as fp:
        for row in csv.DictReader(fp):
            braf_pairs+=1
            item=canonicalize(row.get('canonical_smiles'))
            if item:braf_smiles.add(item[1])
    if len(braf_ids)<8000 or len(braf_smiles)<8000:
        raise RuntimeError('BRAF-known exclusion snapshot unexpectedly small; refusing incomplete reference')

    candidates=[]; urls=[]; mol_total=None
    for offset in offsets:
        for k in range(per_window):
            pos=offset+k*page_size
            obj,url=page(s,'molecule',{'limit':page_size,'offset':pos,
                       'only':'molecule_chembl_id,molecule_type,molecule_structures'})
            total=obj['page_meta'].get('total_count')
            if mol_total is None:mol_total=total
            if total!=mol_total:raise RuntimeError('Molecule list version changed during collection')
            if pos>=total:raise RuntimeError(f'Configured offset {pos} beyond total {total}')
            records=obj.get('molecules')
            if not isinstance(records,list):raise RuntimeError('Bad molecule API data')
            if len(records)!=min(page_size,total-pos):raise RuntimeError('Missing molecule page records')
            candidates.extend(records);urls.append(url)
            time.sleep(.08)
    return candidates,braf_ids,braf_smiles,{
      'known_braf_source':'User Codex run, ChEMBL37 2026-12-02 historical CHEMBL5145 activity snapshot',
      'known_braf_ids_file_sha256':hashlib.sha256(Path(known_ids_gz).read_bytes()).hexdigest(),
      'known_braf_structures_file_sha256':hashlib.sha256(Path(known_structures_gz).read_bytes()).hexdigest(),
      'known_braf_source_activity_rows':25898,
      'known_braf_reference_pairs':braf_pairs,'known_braf_ids':len(braf_ids),
      'known_braf_structures':len(braf_smiles),
      'molecule_api_urls':urls,'total_molecules_reported':mol_total,
      'note':'Excluded BRAF-known structures come from a pinned earlier ChEMBL37 snapshot, while general candidate molecules are sampled from the current public ChEMBL API.'}

def collect_offline(input_jsonl,known_csv):
    records=[]
    with open(input_jsonl,encoding='utf-8') as f:
        for line in f:
            if line.strip():records.append(json.loads(line))
    ids=set();smiles=set();rowcount=0
    with open(known_csv,encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            rowcount+=1
            if row.get('molecule_chembl_id'):ids.add(row['molecule_chembl_id'])
            canon=canonicalize(row.get('canonical_smiles'))
            if canon:smiles.add(canon[1])
    return records,ids,smiles,{'mode':'offline_fixture','input_jsonl':str(input_jsonl),'braf_activity_csv':str(known_csv),
                              'activity_records':rowcount,'known_braf_ids':len(ids),'known_braf_structures':len(smiles)}

def screen_records(records,braf_ids,braf_structures,max_representatives=2,max_candidates=1200):
    if max_representatives<1 or max_candidates<1:raise ValueError('Bad selection caps')
    counts=Counter();eligible=[];seenids=set();seencan=set()
    rejected=[]
    for rec in records:
        counts['api_molecule_records']+=1
        cid=rec.get('molecule_chembl_id')
        if not cid or cid in seenids:
            counts['missing_or_duplicate_id']+=1;continue
        seenids.add(cid)
        if rec.get('molecule_type') not in (None,'Small molecule'):
            counts['not_small_molecule']+=1;continue
        structs=rec.get('molecule_structures') or {}
        can_rec=canonicalize(structs.get('canonical_smiles'))
        if can_rec is None:
            counts['invalid_or_multicomponent_or_nonorganic']+=1;continue
        mol,smiles=can_rec
        if cid in braf_ids or smiles in braf_structures:
            counts['known_braf_tested_exclusion']+=1;continue
        if smiles in seencan:
            counts['duplicate_canonical_structure']+=1;continue
        seencan.add(smiles)
        desc=props(mol)
        if desc['ro5_violations']>1:
            counts['ro5_gt_1']+=1;continue
        if not desc['murcko_scaffold']:
            counts['acyclic_without_murcko_scaffold']+=1;continue
        eligible.append({'molecule_chembl_id':cid,'canonical_smiles':smiles,**desc,
                         'source':'ChEMBL molecule endpoint: bounded offset sampling',
                         'biological_activity':'UNMEASURED_IN_THIS_PIPELINE'})
    counts['eligible_after_structure_and_ro5']=len(eligible)
    eligible.sort(key=lambda x:(x['ro5_violations'],x['molecule_chembl_id']))
    scaffold_counter=Counter();output=[]
    for mol in eligible:
        sc=mol['murcko_scaffold']
        if scaffold_counter[sc]>=max_representatives:continue
        if len(output)>=max_candidates:break
        output.append(mol);scaffold_counter[sc]+=1
    counts['final_candidates']=len(output)
    counts['final_scaffolds']=len(scaffold_counter)
    if any(x['molecule_chembl_id'] in braf_ids or x['canonical_smiles'] in braf_structures for x in output):
        raise RuntimeError('Leaked previously BRAF-tested molecule')
    if len({x['canonical_smiles'] for x in output})!=len(output):raise RuntimeError('Duplicate candidate structure')
    return output,dict(counts)

def write_outputs(dest,candidates,counts,source_info):
    dest.mkdir(parents=True,exist_ok=True)
    fieldnames=['molecule_chembl_id','canonical_smiles','mw','logp','hbd','hba','ro5_violations','murcko_scaffold','source','biological_activity']
    out=dest/'candidate_library.csv'
    with out.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fieldnames)
        w.writeheader();w.writerows(candidates)
    result={'status':'COMPLETE_LIBRARY_CONSTRUCTION_NOT_ACTIVITY_SCREENING',
           'timestamp_utc':datetime.now(timezone.utc).isoformat(),
           'rdkit_version':rdBase.rdkitVersion,
           'source':'ChEMBL molecule API; sampled fixed offsets, not an exhaustive or unbiased ChEMBL sample',
           'target_reference':'Pinned Codex ChEMBL37 CHEMBL5145 historical activities excluded by ID and RDKit-canonical SMILES',
           'candidate_file_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
           'screening_conditions':'single-component organic small molecules, Lipinski Ro5 <=1, nonempty Murcko scaffold, at most 2 per scaffold',
           'source_metadata':source_info,'counts':counts,
           'limitations':['No target-activity GNN, ADMET, MLP, GNINA predictions performed on these candidates.',
                           'Excluded BRAF-tested molecules are not evidence that remaining compounds inhibit BRAF V600E.',
                           'Fixed offset windows may introduce chemical sampling bias; not the full 2.9 million universe.',
                           'Scaffold representative ordering is deterministic but not an efficacy ranking.']}
    (dest/'library_manifest.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    (dest/'failure.json').unlink(missing_ok=True)
    steps=[('Sampled ChEMBL',counts.get('api_molecule_records',0)),
           ('Structure+Ro5 eligible',counts.get('eligible_after_structure_and_ro5',0)),
           ('Scaffold representatives',counts.get('final_candidates',0))]
    fig,ax=plt.subplots(figsize=(7.5,3.7))
    ax.barh([x[0] for x in steps][::-1],[x[1] for x in steps][::-1])
    for i,(_,v) in enumerate(steps[::-1]):ax.text(v,i,' '+str(v),va='center')
    ax.set(xlabel='Molecules',title='ChEMBL independent-from-known-BRAF screening library')
    fig.tight_layout();fig.savefig(dest/'library_funnel.png',dpi=170);plt.close(fig)
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',default='experiment/screening/independent_chembl')
    parser.add_argument('--offsets',default=DEFAULT_OFFSETS)
    parser.add_argument('--page-size',type=int,default=500)
    parser.add_argument('--pages-per-window',type=int,default=1)
    parser.add_argument('--per-scaffold',type=int,default=2)
    parser.add_argument('--max-candidates',type=int,default=1200)
    parser.add_argument('--known-braf-structures-gz',default='experiment/screening/braf_known_activity_structures.csv.gz')
    parser.add_argument('--known-braf-ids-gz',default='experiment/screening/braf_known_activity_ids.txt.gz')
    parser.add_argument('--offline-molecules-jsonl')
    parser.add_argument('--offline-braf-activities-csv')
    args=parser.parse_args()
    dest=Path(args.out)
    try:
        if args.offline_molecules_jsonl or args.offline_braf_activities_csv:
            if not (args.offline_molecules_jsonl and args.offline_braf_activities_csv):raise ValueError('Both offline inputs are required')
            data,ids,structures,source=collect_offline(args.offline_molecules_jsonl,args.offline_braf_activities_csv)
        else:
            offsets=[int(s.strip()) for s in args.offsets.split(',')]
            if not offsets or any(x<0 for x in offsets) or args.pages_per_window<1 or not(1<=args.page_size<=1000):raise ValueError('Invalid API paging')
            data,ids,structures,source=collect_api(offsets,args.page_size,args.pages_per_window,session(),
                args.known_braf_structures_gz,args.known_braf_ids_gz)
        selected,counts=screen_records(data,ids,structures,args.per_scaffold,args.max_candidates)
        if not selected:raise RuntimeError('No candidates survived selection; no data generated')
        result=write_outputs(dest,selected,counts,source)
        print(json.dumps({'status':result['status'],'counts':result['counts']},indent=2))
    except Exception as exc:
        dest.mkdir(parents=True,exist_ok=True)
        (dest/'failure.json').write_text(json.dumps({'status':'FAILED','error_type':type(exc).__name__,
               'error_message':str(exc),'timestamp_utc':datetime.now(timezone.utc).isoformat()},indent=2),encoding='utf-8')
        # A previous successful table would be misleading when this run fails.
        for filename in ('candidate_library.csv','library_manifest.json','library_funnel.png'):
            (dest/filename).unlink(missing_ok=True)
        raise

if __name__=='__main__':main()