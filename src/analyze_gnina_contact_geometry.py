#!/usr/bin/env python3
"""Distance-only protein/ligand contacts from an ACTUAL GNINA FinalAfterRetry ZIP.

No energy, H-bond assignment, or therapeutic binding conclusion. Requires the
student's original ZIP; fails rather than silently using invented coordinates.
"""
import argparse,io,json,hashlib
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
import numpy as np
from rdkit import Chem
from scipy.spatial import cKDTree

PREFIX='experiment/results/gnina_candidates_20/'

def load_sdf(z,name):
    molecules=[m for m in Chem.ForwardSDMolSupplier(io.BytesIO(z.read(PREFIX+name)),removeHs=False) if m is not None]
    if not molecules:raise ValueError("No valid SDF molecule: "+name)
    return molecules

def run(archive,output):
    archive=Path(archive);output=Path(output)
    if not archive.exists():raise FileNotFoundError("Real original ZIP is required: "+str(archive))
    with ZipFile(archive) as z:
        names=set(z.namelist())
        required={PREFIX+'reference/receptor_B.pdb',PREFIX+'reference/5i4_bound_B_801.sdf',
                  PREFIX+'docking_manifest.json'}
        if required-names:raise ValueError("Missing source entries: "+str(required-names))
        manifest=json.loads(z.read(PREFIX+'docking_manifest.json'))
        if manifest.get('counts',{})!={'success':20,'failed':0,'not_run':0}:
            raise ValueError("Not the 20/20 successful docking ZIP")
        receptor=z.read(PREFIX+'reference/receptor_B.pdb').decode('utf-8')
        xyz,atom_res=[],[]
        for line in receptor.splitlines():
            if not line.startswith('ATOM  '):continue
            atom=line[12:16].strip();element=line[76:78].strip().upper()
            if element in ('H','D') or atom.startswith('H'):continue
            xyz.append([float(line[a:b]) for a,b in ((30,38),(38,46),(46,54))])
            atom_res.append(line[17:20].strip()+line[22:26].strip())
        xyz=np.asarray(xyz,dtype=float)
        if len(xyz)<1000:raise ValueError("Too few receptor heavy atoms")
        tree=cKDTree(xyz)
        def analyze(m):
            points=m.GetConformer().GetPositions()
            ix=[a.GetIdx() for a in m.GetAtoms() if a.GetAtomicNum()>1]
            points=np.asarray(points[ix],dtype=float)
            distances,nearest=tree.query(points,k=1)
            neighbors=tree.query_ball_point(points,r=4.0)
            touched={atom_res[j] for group in neighbors for j in group}
            contacts={x:sum(atom_res[j]==x for group in neighbors for j in group) for x in touched}
            close=tree.query_ball_point(points,r=1.8)
            return {
                'heavy_atoms':len(ix), 'nearest_protein_heavy_A':float(distances.min()),
                'ligand_heavy_atoms_within_4A':sum(bool(ns) for ns in neighbors),
                'contact_residue_count_4A':len(touched),
                'contact_heavy_atom_pairs_4A':sum(len(ns) for ns in neighbors),
                'very_close_heavy_pairs_below_1_8A':sum(len(ns) for ns in close),
                'top_contact_residues':'|'.join(x for x,_ in sorted(contacts.items(),key=lambda x:(-x[1],x[0]))[:8]),
                '_contacts':touched
            }
        ref=analyze(load_sdf(z,'reference/5i4_bound_B_801.sdf')[0])
        allids=sorted(p.split('/')[-1][:-4] for p in names if p.startswith(PREFIX+'docked_poses/') and p.endswith('.sdf'))
        if len(allids)!=20:raise ValueError("Expected 20 docked ligand SDF files")
        rows=[]
        for cid in allids:
            mols=load_sdf(z,'docked_poses/'+cid+'.sdf')
            if len(mols)!=5:raise ValueError(cid+' poses != 5')
            m=analyze(mols[0])
            intersections=m['_contacts']&ref['_contacts']
            unions=m['_contacts']|ref['_contacts']
            m.pop('_contacts')
            m.update({'molecule_chembl_id':cid,
                      'native_5i4_shared_contact_residues':len(intersections),
                      'native_5i4_contact_jaccard':len(intersections)/len(unions) if unions else 0})
            rows.append(m)
    output.parent.mkdir(parents=True,exist_ok=True)
    result=pd.DataFrame(rows).set_index('molecule_chembl_id')
    result.to_csv(output)
    print(json.dumps({'status':'GEOMETRY_ONLY_NOT_EXPERIMENTAL_BINDING',
        'source_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
        'n_candidate_rows':len(result),
        'n_native_5i4_contact_residues':len(ref['_contacts']),
        'n_1_8A_close_heavy_pairs':int(result.very_close_heavy_pairs_below_1_8A.sum()),
        'output':str(output),
        'warning':'4A contact overlap is a geometric descriptor, not measured affinity or H-bond evidence.'},
        indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--zip',required=True,help='Original user GNINA FinalAfterRetry ZIP')
    ap.add_argument('--output',default='experiment/screening/independent_chembl/gnina_pilot/final_selection/gnina_top1_contact_geometry.csv')
    opts=ap.parse_args();run(opts.zip,opts.output)
