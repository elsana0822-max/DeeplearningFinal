#!/usr/bin/env python3
"""Course-aligned pre-Solar source-of-truth integrity audit for DeeplearningFinal.

Expects checkout of main after executing scripts/restore_and_verify.py. This test
is intentionally limited to scientific provenance/integrity and does not claim
that a new Solar Pro4 session or the full public ChEMBL API reproduces identically.
"""
from __future__ import annotations
import csv, gzip, hashlib, io, json, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
from rdkit import Chem, rdBase
from rdkit.Chem import Crippen, Descriptors, Lipinski, rdMolDescriptors
from rdkit.Chem.Scaffolds import MurckoScaffold

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'experiment'
RESULT=EX/'results'
NEW=EX/'screening/independent_chembl'
GN=RESULT/'gnina_candidates_20'
OUT=RESULT/'pre_solar_validation'
OUT.mkdir(parents=True,exist_ok=True)
checks={};notes=[];errors=[]

def verify(name, condition, message=None):
    good=bool(condition)
    checks[name]={'passed':good}
    if message:checks[name]['detail']=str(message)
    if not good:errors.append(name+(": "+str(message) if message else ""))
    return good

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def need(path):
    path=ROOT/path
    verify('exists:'+str(path.relative_to(ROOT)),path.is_file())
    return path

required=[
 'README.md','opencode.json','skill/screening-report/SKILL.md',
 'experiment/results/strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv',
 'experiment/results/gnn_strict_v600e/model_checkpoint.pt',
 'experiment/results/gnn_strict_v600e/predictions.csv',
 'experiment/results/solubility_mlp/mlp_checkpoint.pt',
 'experiment/results/solubility_mlp/esol_scaffold_split_and_predictions.csv',
 'experiment/results/admet_ai/braf469_mlp_plus_admet_predictions.csv',
 'experiment/results/gnina_redocking/5i4_bound_B_801.sdf',
 'experiment/results/gnina_redocking/5i4_redocked.sdf',
 'experiment/screening/independent_chembl/candidate_library.csv',
 'experiment/screening/independent_chembl/predictions/candidate_GNN_MLP_predictions.csv',
 'experiment/screening/independent_chembl/predictions/admet_ai/independent_1200_with_activity_solubility_ADMET.csv',
 'experiment/screening/independent_chembl/gnina_pilot/docking_pilot_20_compounds.csv',
 'experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv',
 'experiment/screening/independent_chembl/gnina_pilot/final_selection/balanced_followup_shortlist.csv',
 'experiment/screening/independent_chembl/gnina_pilot/final_selection/shortlist_manifest.json',
 'experiment/results/gnina_candidates_20/candidate_docking_results_final_after_retry.csv',
 'experiment/results/gnina_candidates_20/all_docking_pose_scores_final_after_retry.csv',
 'experiment/original_run_zips/DeeplearningFinal_GNINA_20_Final.zip',
 'experiment/original_run_zips/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip',
 'docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md',
 'docs/PROJECT_HANDOFF_2026-12-05.md',
]
for p in required:need(p)
if errors:
    OUT.joinpath('pre_solar_validation.json').write_text(json.dumps({'status':'FAIL_MISSING_INPUTS','errors':errors},indent=2,ensure_ascii=False))
    raise SystemExit('Missing required files: '+str(errors))

cfg=json.loads((ROOT/'opencode.json').read_text(encoding='utf-8'))
verify('opencode_skill_search_path', './skill' in cfg.get('skills',{}).get('paths',[]))
skill=(ROOT/'skill/screening-report/SKILL.md').read_text(encoding='utf-8')
verify('skill_yaml_front_matter',skill.startswith('---\n') and '\nname: screening-report\n' in skill and '\ndescription:' in skill)
verify('skill_has_preflight_and_stop', all(t in skill.lower() for t in ('stop','469','1200','100','gnina','solar')))
verify('three_required_folders', all((ROOT/t).is_dir() for t in ('experiment','skill','report')))
verify('report_is_yet_to_be_written', not (ROOT/'report/final.docx').exists() and not (ROOT/'report/final.pdf').exists(), 'expected before Solar Pro4 stage')

rf=pd.read_csv(RESULT/'strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv')
gnn=pd.read_csv(RESULT/'gnn_strict_v600e/predictions.csv')
mlp=pd.read_csv(RESULT/'solubility_mlp/braf469_predicted_logS.csv')
trainSMI=set(rf.smiles)
verify('strict_469',len(rf)==469 and len(trainSMI)==469 and set(gnn.smiles)==trainSMI and set(mlp.smiles)==trainSMI)
verify('scaffold_disjoint_split',len(rf[rf.split=='train'])==403 and len(rf[rf.split=='validation'])==21 and len(rf[rf.split=='test'])==45)

library=pd.read_csv(NEW/'candidate_library.csv',dtype={'molecule_chembl_id':str})
pred=pd.read_csv(NEW/'predictions/candidate_GNN_MLP_predictions.csv',dtype={'molecule_chembl_id':str})
admet=pd.read_csv(NEW/'predictions/admet_ai/independent_1200_with_activity_solubility_ADMET.csv',dtype={'molecule_chembl_id':str})
manifest=json.loads((NEW/'library_manifest.json').read_text(encoding='utf-8'))
verify('library_unique_1200',len(library)==1200 and library.molecule_chembl_id.is_unique and library.canonical_smiles.is_unique)
verify('library_scaffolds_912',library.murcko_scaffold.nunique()==912)
verify('library_inference_same_ID_set',len(pred)==len(admet)==1200 and set(library.molecule_chembl_id)==set(pred.molecule_chembl_id)==set(admet.molecule_chembl_id))
verify('library_source_manifest_3000',manifest['counts']['api_molecule_records']==3000 and manifest['counts']['final_candidates']==1200)
verify('library_source_hash',sha(NEW/'candidate_library.csv')==manifest['candidate_file_sha256'])
verify('training_canonical_smiles_not_reused', not(set(library.canonical_smiles)&trainSMI))
with gzip.open(EX/'screening/braf_known_activity_ids.txt.gz','rt') as f:known_ids=set(line.strip() for line in f if line.strip())
known=pd.read_csv(EX/'screening/braf_known_activity_structures.csv.gz')
verify('historical_BRAF_ID_exclusion',not (set(library.molecule_chembl_id)&known_ids))
verify('historical_BRAF_smiles_exclusion',not(set(library.canonical_smiles)&set(known.canonical_smiles)))
verify('screening_scaffold_max_2',library.groupby('murcko_scaffold').size().max()<=2)
# Recalculate basic chemical constraints on every new molecule; source RDKit version recorded separately.
actual=[];scaff=[]
for smi in library.canonical_smiles:
    m=Chem.MolFromSmiles(smi)
    if m is None:actual.append(-99);scaff.append(None);continue
    violations=int(Descriptors.MolWt(m)>500)+int(Crippen.MolLogP(m)>5)+int(Lipinski.NumHDonors(m)>5)+int(Lipinski.NumHAcceptors(m)>10)
    actual.append(violations)
    scaff.append(Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(m),isomericSmiles=True))
verify('all_RDKIT_valid_1200',all(x>=0 for x in actual))
verify('all_Ro5_violations_le1',all(x<=1 for x in actual))
verify('stored_Ro5_matches_recalculation',np.array_equal(library.ro5_violations.to_numpy(dtype=int),np.asarray(actual)))
verify('scaffold_has_ring_for_all',all(bool(x) for x in scaff))

pilot=pd.read_csv(NEW/'gnina_pilot/docking_pilot_20_compounds.csv',dtype={'molecule_chembl_id':str})
score=pd.read_csv(NEW/'gnina_pilot/pilot_20_complete_multimodel_after_retry.csv',dtype={'molecule_chembl_id':str})
final=pd.read_csv(GN/'candidate_docking_results_final_after_retry.csv',dtype={'molecule_chembl_id':str})
pose=pd.read_csv(GN/'all_docking_pose_scores_final_after_retry.csv',dtype={'molecule_chembl_id':str})
verify('pilot_20_unique_and_20_scaffolds',len(pilot)==20 and pilot.molecule_chembl_id.is_unique and pilot.canonical_smiles.is_unique and pilot.murcko_scaffold.nunique()==20)
verify('pilot_part_of_1200',set(pilot.molecule_chembl_id).issubset(set(library.molecule_chembl_id)))
verify('final_docking_IDs_exactly_pilot',len(final)==20 and set(final.molecule_chembl_id)==set(pilot.molecule_chembl_id) and (final.status=='DOCK_SUCCESS').all())
verify('joint_scorecard_IDs_exactly_pilot',len(score)==20 and set(score.molecule_chembl_id)==set(pilot.molecule_chembl_id))
verify('scorecard_SMILES_exact_join',score.set_index('molecule_chembl_id').canonical_smiles.to_dict()==pilot.set_index('molecule_chembl_id').canonical_smiles.to_dict())
verify('100_scored_poses_5_per_ID',len(pose)==100 and pose.groupby('molecule_chembl_id').size().to_dict()=={c:5 for c in pilot.molecule_chembl_id})
verify('all_pose_index_1_to_5',all(set(g.pose_rank)=={1,2,3,4,5} for _,g in pose.groupby('molecule_chembl_id')))
verify('all_candidate_scores_finite',np.isfinite(final[['affinity_kcal_mol','cnn_pose_score','cnn_affinity']].to_numpy()).all())
verify('all_candidate_pose_scores_0_1',final.cnn_pose_score.between(0,1).all())
checkjoin=score.merge(final[['molecule_chembl_id','canonical_smiles','affinity_kcal_mol','cnn_pose_score']],on=['molecule_chembl_id','canonical_smiles'],validate='one_to_one',how='inner')
verify('jointGNINA20_energy_matches',len(checkjoin)==20 and np.allclose(checkjoin.gnina_rank1_affinity_kcal_mol,checkjoin.affinity_kcal_mol,atol=1e-6))
verify('jointGNINA20_pose_matches',len(checkjoin)==20 and np.allclose(checkjoin.gnina_rank1_cnn_pose_score,checkjoin.cnn_pose_score,atol=1e-6))

selected=pd.read_csv(NEW/'gnina_pilot/final_selection/balanced_followup_shortlist.csv')
shortlist=json.loads((NEW/'gnina_pilot/final_selection/shortlist_manifest.json').read_text(encoding='utf-8'))
verify('actual_shortlist_two',len(selected)==2 and set(selected.molecule_chembl_id)=={'CHEMBL7312','CHEMBL266979'})
verify('shortlist_manifest_matches_20',shortlist['source_n']==20 and shortlist['pose_count_verified']==100 and set(shortlist['balanced_followup_ids'])==set(selected.molecule_chembl_id))
for rel,expected in shortlist['input_sha256'].items():
    verify('shortlist_input_hash:'+rel,sha(ROOT/rel)==expected)

ziproot=EX/'original_run_zips'
initial=ziproot/'DeeplearningFinal_GNINA_20_Final.zip'
finalzip=ziproot/'DeeplearningFinal_GNINA_20_FinalAfterRetry.zip'
verify('GNINA_original_first_run_zip_sha',sha(initial)=='75b83e1a4f669d490513bcd124237d1b4e8c85c905f57f816e58d82a4097e345')
verify('GNINA_final_after_retry_zip_sha',sha(finalzip)=='4efab4bffc2ccc3d29329c2c14ae7042e7273e7575dbfe1fd333ba54dc87d2a0')
prefix='experiment/results/gnina_candidates_20/'
with ZipFile(initial) as old,ZipFile(finalzip) as z:
    verify('first_run_ZIP_crc',old.testzip() is None)
    verify('final_run_ZIP_crc',z.testzip() is None)
    manifest=json.loads(z.read(prefix+'docking_manifest.json'))
    verify('final_zip_manifest_all_20',manifest['counts']=={'success':20,'failed':0,'not_run':0})
    source_csv=pd.read_csv(io.BytesIO(z.read(prefix+'candidate_docking_results.csv')))
    sourceposes=pd.read_csv(io.BytesIO(z.read(prefix+'all_docking_pose_scores.csv')))
    compare=final.merge(source_csv,on=['molecule_chembl_id','canonical_smiles'],suffixes=('_github','_original'),validate='one_to_one')
    verify('original_ZIP_summary_matches_GitHub',len(compare)==20 and np.allclose(compare.affinity_kcal_mol_github,compare.affinity_kcal_mol_original,atol=1e-6) and np.allclose(compare.cnn_pose_score_github,compare.cnn_pose_score_original,atol=1e-6))
    cmp=pose.merge(sourceposes,on=['molecule_chembl_id','pose_rank'],suffixes=('_github','_original'),validate='one_to_one')
    verify('original_ZIP_100_pose_table_matches_GitHub',len(cmp)==100 and all(np.allclose(cmp[f'{k}_github'],cmp[f'{k}_original'],atol=1e-6) for k in ['minimizedAffinity','CNNscore','CNNaffinity']))
    orig_manifest=json.loads(old.read(prefix+'docking_manifest.json'))
    old_success=set(orig_manifest['success_ids']);new_success=set(manifest['success_ids'])
    verify('initial_13_success_7_failed_recorded',len(old_success)==13 and len(orig_manifest['failed_ids'])==7 and len(new_success)==20)
    verify('retry_7_previous_failures_become_successes',set(orig_manifest['failed_ids']).issubset(new_success))
    # SDF files are the original source of docking energies; test each pose, not just summaries.
    all_mol_ok=True;all_sdf_agree=True;all_sdf_counts=True;stereo={}
    for row in final.itertuples():
        cid=row.molecule_chembl_id
        entry=prefix+'docked_poses/'+cid+'.sdf'
        if entry not in z.namelist():all_sdf_counts=False;continue
        mols=[m for m in Chem.ForwardSDMolSupplier(io.BytesIO(z.read(entry)),removeHs=False) if m is not None]
        if len(mols)!=5:all_sdf_counts=False;continue
        target=sourceposes.loc[sourceposes.molecule_chembl_id==cid].sort_values('pose_rank')
        for j,(m,(_,pr)) in enumerate(zip(mols,target.iterrows())):
            if m.GetNumConformers()!=1:all_mol_ok=False
            for prop,key in [('minimizedAffinity','minimizedAffinity'),('CNNscore','CNNscore'),('CNNaffinity','CNNaffinity')]:
                if not m.HasProp(prop) or abs(float(m.GetProp(prop))-float(pr[key]))>1e-6:all_sdf_agree=False
        if cid in old_success:
            for kind in ['docked_poses','prepared_ligands']:
                p=prefix+kind+'/'+cid+'.sdf'
                if z.read(p)!=old.read(p):all_mol_ok=False
            for ending in ('.stdout.txt','.stderr.txt'):
                p=prefix+'logs/'+cid+ending
                if z.read(p)!=old.read(p):all_mol_ok=False
    verify('all_20_molecules_5_SDF_poses',all_sdf_counts)
    verify('all_100_SDF_scores_match_tables',all_sdf_agree)
    verify('original_13_SDF_logs_byte_identical',all_mol_ok)
    retries=json.loads(z.read(prefix+'retry_preparation_attempts.json'))['retry_attempts']
    verify('all_7_MMFF2000_converged',set(retries)==set(orig_manifest['failed_ids']) and all(any(t.get('status_code')==0 for t in v) for v in retries.values()))

for p in ['experiment/figures/chembl_strict_filter_funnel.png',
          'experiment/figures/rf_vs_gnn_pIC50_mae.png',
          'experiment/figures/gnina_redocking_pose_rmsd.png',
          'experiment/screening/independent_chembl/gnina_pilot/final_selection/20_compound_evidence_matrix.png',
          'experiment/screening/independent_chembl/gnina_pilot/final_selection/priority_2D_structures.png']:
    verify('figure_exists_and_nonempty:'+p,(ROOT/p).is_file() and (ROOT/p).stat().st_size>10000)

summary={
 'status':'PASS_PRE_SOLAR_SOURCE_INTEGRITY' if not errors else 'FAIL_PRE_SOLAR_SOURCE_INTEGRITY',
 'date_utc':datetime.now(timezone.utc).isoformat(),
 'purpose':'Project/source reproducibility preflight BEFORE the final Solar Pro4 report; NOT full model retraining or Solar replay',
 'rdkit_version':rdBase.rdkitVersion,
 'tests':len(checks),'passed':sum(x['passed'] for x in checks.values()),
 'failures':errors,'source_counts':{'model_dev':469,'independent_screen':1200,'candidate_docked':20,'pose_scores':100,'computational_followup':2},
 'scientific_caveats':['Chemical library is first 3,000 molecules from fixed ChEMBL API offsets, not 2.9 million exhaustive screening',
 'ChEMBL parent target CHEMBL5145 does not imply every activity was BRAF V600E; strict assay annotation was used',
 'GNN test MAE 0.84 pIC50, ESOL MLP domain shift and candidate out-of-distribution extrapolation',
 'ADMET class prediction scores are not measured toxicities or calibrated clinical risk',
 'GNINA affinity/CNN pose are docking model outputs, not wet-lab inhibition',
 'Selection flags and thresholds are exploratory, not validated clinical cutoffs',
 'All screen molecules are historical ChEMBL molecules; new-to-BRAF is not de novo novel chemical entity'],
 'expected_next_stage':'Only Solar Pro4 final report authoring and new Solar replay are outside this pre-Solar checklist.',
 'checks':checks}
(OUT/'pre_solar_validation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:summary[k] for k in ('status','tests','passed','failures')},ensure_ascii=False,indent=2))
if errors:sys.exit(1)