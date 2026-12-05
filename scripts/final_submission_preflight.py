#!/usr/bin/env python3
"""Check whether the GitHub evidence package is READY FOR SOLAR, not final submitted.

This audit does NOT generate the Solar-authored report, train models, run new
GNINA or claim experimental drug activity. It checks evidence provenance.
"""
from pathlib import Path
from zipfile import ZipFile
import hashlib,json,sys,traceback
import numpy as np,pandas as pd
from rdkit import Chem
ROOT=Path(__file__).resolve().parents[1]
O=ROOT/'experiment/results/final_submission_precheck';O.mkdir(parents=True,exist_ok=True)
checks={};warnings=[]

def verify(name,condition):
    if not condition:raise AssertionError('FAILED: '+name)
    checks[name]='PASS'

def sha(file):return hashlib.sha256(Path(file).read_bytes()).hexdigest()

def load(rel):
    p=ROOT/rel
    if not p.is_file():raise FileNotFoundError(rel)
    return json.loads(p.read_text())

def run():
    for directory in ('experiment','skill','report'):
        verify('required-folder-'+directory,(ROOT/directory).is_dir())
    config=load('opencode.json')
    verify('OpenCode-registered-Skill',config.get('skills',{}).get('paths')==['./skill'])
    skill=(ROOT/'skill/screening-report/SKILL.md').read_text()
    verify('Skill-is-unified-and-nonempty',skill.startswith('---\nname: screening-report') and 'REINVENT4' in skill and 'Solar Pro4' in skill)
    for path in ('report/SOLAR_PRO4_EXECUTION_GUIDE.md','docs/PROJECT_HANDOFF_2026-12-05.md',
       'docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md',
       'docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md'):
        verify('document-'+path,(ROOT/path).is_file())
    orig=load('experiment/verification_summary.json')
    verify('original-experiment-114',orig['status']=='VERIFIED_EXPERIMENT_ARTIFACT_INTEGRITY' and orig['checks_total']==orig['passed']==114)
    fresh=load('experiment/results/pre_solar_validation/pre_solar_validation.json')
    verify('fresh-78-cross-stage',fresh['status']=='PASS_PRE_SOLAR_SOURCE_INTEGRITY' and fresh['tests']==fresh['passed']==78)
    raw=load('experiment/results/gnina_candidates_20/final_original/RESTORATION_MANIFEST.json')
    verify('real-gnina-98-source',raw['status']=='PASS_RAW_GNINA_RESTORED_ALL_98_FILES_AND_100_POSES' and raw['restored_original_files']==98 and raw['pose_sdfs_scored']==100)
    verify('final-gnina-zip-exists',(ROOT/'experiment/original_run_zips/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip').is_file())
    zip_path=ROOT/'experiment/original_run_zips/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip'
    verify('final-gnina-zip-hash',sha(zip_path)=='4efab4bffc2ccc3d29329c2c14ae7042e7273e7575dbfe1fd333ba54dc87d2a0')
    d=ROOT/'experiment/results/gnina_candidates_20/final_original/docked_poses'
    verify('20-actual-docked-sdf-files',len(list(d.glob('*.sdf')))==20)
    for file in d.glob('*.sdf'):
        poses=[mol for mol in Chem.SDMolSupplier(str(file),removeHs=False) if mol is not None]
        verify('five-real-poses-'+file.stem,len(poses)==5)
    rf=pd.read_csv(ROOT/'experiment/results/strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv')
    verify('strict-BRAF-469',len(rf)==469 and rf.smiles.is_unique and {n:int((rf.split==n).sum()) for n in ('train','validation','test')}=={'train':403,'validation':21,'test':45})
    lib=pd.read_csv(ROOT/'experiment/screening/independent_chembl/candidate_library.csv')
    verify('independent-library-1200',len(lib)==1200 and lib.canonical_smiles.is_unique and lib.murcko_scaffold.nunique()==912)
    combined=pd.read_csv(ROOT/'experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv')
    verify('twenty-multimodel-compounds',len(combined)==20 and combined.molecule_chembl_id.is_unique and (combined.gnina_dock_status=='DOCK_SUCCESS').all())
    dock=pd.read_csv(ROOT/'experiment/results/gnina_candidates_20/candidate_docking_results_final_after_retry.csv')
    verify('twenty-actual-docking-rows',len(dock)==20 and (dock.status=='DOCK_SUCCESS').all())
    verify('all-identifiers-match',set(combined.molecule_chembl_id)==set(dock.molecule_chembl_id))
    pose=pd.read_csv(ROOT/'experiment/results/gnina_candidates_20/all_docking_pose_scores_final_after_retry.csv')
    verify('one-hundred-pose-rows',len(pose)==100 and pose.groupby('molecule_chembl_id').size().eq(5).all())
    select=load('experiment/screening/independent_chembl/gnina_pilot/final_selection/shortlist_manifest.json')
    verify('two-priorities',select['balanced_followup_ids']==['CHEMBL7312','CHEMBL266979'])
    for file in ('gnina_two_score_comparison.png','priority_2D_structures.png','20_compound_evidence_matrix.png'):
        verify('actual-figure-'+file,(ROOT/'experiment/screening/independent_chembl/gnina_pilot/final_selection'/file).stat().st_size>1000)
    replay=load('experiment/results/fresh_model_training_replay/fresh_training_replay_manifest.json')
    verify('fresh-RF-GNN-MLP-trained',replay['status']=='SUCCESS_FRESH_CPU_RF_GNN_MLP_RETRAINING' and set(replay['new_retraining_test_metrics'])=={'rf','gnn','esol_mlp'})
    verify('CPU-retraining-test-differences-documented',all(replay['absolute_differences'][x]['mae_absolute_delta']<0.02 for x in ('rf','gnn','esol_mlp')))
    reinvent=load('experiment/results/reinvent4_cpu/generation_qc_manifest.json')
    verify('actual-REINVENT4-prior-generated',reinvent['status']=='REAL_REINVENT4_PRIOR_SAMPLING_AND_RDKit_QC_ONLY' and reinvent['raw_samples']>=80 and reinvent['filtered_candidates']>=1)
    truegen=pd.read_csv(ROOT/'experiment/results/reinvent4_cpu/generated_qc_candidates.csv')
    verify('REINVENT4-generated-original-IDs',len(truegen)==reinvent['filtered_candidates'] and truegen.generated_id.is_unique and truegen.canonical_smiles.is_unique)
    gp=load('experiment/results/reinvent4_cpu/generated_prediction_manifest.json')
    verify('REINVENT4-GNN-MLP-inferred',gp['status']=='REAL_REINVENT4_GENERATED_GNN_MLP_EXPLORATORY_INFERENCE' and gp['molecules']==len(truegen))
    admet_gen=load('experiment/results/reinvent4_cpu/generated_ADMET_manifest.json')
    verify('REINVENT4-generated-real-ADMET-74',admet_gen['status']=='REAL_REINVENT4_74_GENERATED_GNN_MLP_ADMET_INFERENCE'
        and admet_gen['molecules']==len(truegen) and admet_gen['admet_columns']==104 and admet_gen['missing_total']==0)
    admet_csv=ROOT/'experiment/results/reinvent4_cpu/generated_GNN_MLP_ADMET_predictions.csv'
    admet_df=pd.read_csv(admet_csv)
    verify('REINVENT4-generated-ADMET-ID-SMILES-and-hash',
        len(admet_df)==len(truegen) and admet_df.generated_id.tolist()==truegen.generated_id.tolist()
        and admet_df.canonical_smiles.tolist()==truegen.canonical_smiles.tolist()
        and sha(admet_csv)==admet_gen['output_SHA256'])
    figures=ROOT/'experiment/results/reinvent4_cpu/figures'
    for name in ('reinvent4_real_sampling_counts.png','reinvent4_generated_activity_solubility.png',
                 'reinvent4_eight_diverse_generated_2D.png','REINVENT_FIGURE_PROVENANCE.csv'):
        verify('real-REINVENT4-figure-'+name,(figures/name).is_file() and (figures/name).stat().st_size>100)
    tl_file=ROOT/'experiment/results/reinvent4_tl_cpu/generation_qc_manifest.json'
    if tl_file.exists():
        tl=load('experiment/results/reinvent4_tl_cpu/generation_qc_manifest.json')
        verify('real-BRAF-train-only-REINVENT4-TL',tl['status']=='REAL_REINVENT4_BRAF_TL_SAMPLING_AND_RDKit_QC')
        details=tl['transfer_learning_details']
        verify('REINVENT4-TL-no-test-training',details['no_test_smiles_used_in_training'] is True
            and details['train_molecule_count']==293 and details['validation_molecule_count']==14
            and details['holdout_test_count_excluded']==45 and details['epoch_count']==2)
        agent=ROOT/'experiment/results/reinvent4_tl_cpu/BRAF_train_adapted_agent.model'
        verify('REINVENT4-TL-real-agent-checkpoint-sha256',agent.is_file() and sha(agent)==tl['adapted_agent_sha256'])
        generated_tl=pd.read_csv(ROOT/'experiment/results/reinvent4_tl_cpu/generated_qc_candidates.csv')
        verify('REINVENT4-TL-real-58-unique-structure-generation',
               tl['raw_samples']==77 and tl['filtered_candidates']==58 and tl['scaffolds']==56
               and len(generated_tl)==58 and generated_tl.generated_id.is_unique and generated_tl.canonical_smiles.is_unique)
        tl_pred=load('experiment/results/reinvent4_tl_cpu/generated_prediction_manifest.json')
        verify('REINVENT4-TL-58-real-GNN-MLP-inference',
               tl_pred['status']=='REAL_REINVENT4_BRAF_TL_GENERATED_GNN_MLP_EXPLORATORY_INFERENCE'
               and tl_pred['molecules']==58)
    else:
        warnings.append('Optional REINVENT4 transfer learning still unverified; do not claim TL completion.')
    library_meta=load('experiment/screening/independent_chembl/library_manifest.json')
    urls=library_meta['source_metadata']['molecule_api_urls']
    offsets=[int(url.split('offset=')[1].split('&')[0]) for url in urls]
    verify('first-3000-NOT-random-API-6x500',
           len(urls)==6 and offsets==[0,500,1000,1500,2000,2500]
           and library_meta['counts']['api_molecule_records']==3000)
    verify('ChEMBL-first-3000-2541-Ro5-to-1200-912',
           library_meta['counts']['eligible_after_structure_and_ro5']==2541
           and library_meta['counts']['final_candidates']==1200
           and library_meta['counts']['final_scaffolds']==912
           and sum(library_meta['counts'].get(k,0) for k in
               ['not_small_molecule','invalid_or_multicomponent_or_nonorganic',
                'known_braf_tested_exclusion','ro5_gt_1',
                'acyclic_without_murcko_scaffold'])==459)
    verify('report-methodology-explains-nonrandom-first-3000',
           (ROOT/'docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md').is_file())
    m2mdir=ROOT/'experiment/results/reinvent4_lead_mol2mol'
    m2m=load('experiment/results/reinvent4_lead_mol2mol/mol2mol_generation_manifest.json')
    verify('REINVENT4-authentic-two-lead-Mol2Mol-20',
        m2m['status']=='ACTUAL_REINVENT4_MOL2MOL_TWO_SELECTED_LEADS_GENERATION_ONLY'
        and m2m['raw_model_rows']==80 and m2m['filtered_analogues']==20
        and m2m['distinct_scaffolds']==14)
    verify('REINVENT4-Mol2Mol-exact-seeds-and-origin-counts',
        m2m['original_seed_ids']==['CHEMBL7312','CHEMBL266979']
        and m2m['by_seed']=={'CHEMBL7312':13,'CHEMBL266979':7})
    analogs=pd.read_csv(m2mdir/'lead_seeded_analogue_candidates.csv')
    verify('REINVENT4-Mol2Mol-20-analogs-and-14-scaffolds',
        len(analogs)==20 and analogs.generated_id.is_unique
        and analogs.canonical_smiles.is_unique
        and analogs.Murcko_scaffold.nunique()==14)
    verify('REINVENT4-Mol2Mol-source-checksum',
        sha(m2mdir/'lead_seeded_analogue_candidates.csv')==m2m['candidate_csv_sha256'])
    m2mp=load('experiment/results/reinvent4_lead_mol2mol/generated_prediction_manifest.json')
    verify('REINVENT4-Mol2Mol-20-original-GNN-MLP-predicted',
        m2mp['status']=='REAL_REINVENT4_LEAD_MOL2MOL_GNN_MLP_EXPLORATORY_INFERENCE'
        and m2mp['molecules']==20)
    m2mf=load('experiment/results/reinvent4_lead_mol2mol/report_figures/comparison_manifest.json')
    verify('REINVENT4-Mol2Mol-comparison-figures-from-real-data',
        m2mf['status']=='ACTUAL_MOL2MOL_ANALOGUE_TO_SEED_MODEL_COMPARISON_NOT_EXPERIMENTAL_POTENCY'
        and m2mf['n_analogues']==20 and m2mf['n_seed_leads']==2)
    m2madmet=m2mdir/'generated_ADMET_manifest.json'
    if m2madmet.exists():
        a=load('experiment/results/reinvent4_lead_mol2mol/generated_ADMET_manifest.json')
        verify('REINVENT4-Mol2Mol-20-ADMET-real-inference',
            a['status']=='REAL_REINVENT4_LEAD_MOL2MOL_GNN_MLP_ADMET_INFERENCE'
            and a['molecules']==20 and a['missing_total']==0)
    else:
        warnings.append('No verified generated Mol2Mol analogue ADMET-AI in this checkout; do not claim it.')
    report=ROOT/'report/final.docx'
    if not report.exists():warnings.append('Solar Pro4 final report NOT GENERATED: this is a PRE-SOLAR readiness audit, not final submission.')
    else:warnings.append('Solar report exists; still require 11pt/pages and independent new-Solar-session replay verification.')
    data={'status':'READY_FOR_SOLAR_SOURCE_EVIDENCE_NOT_FINAL_SUBMISSION',
          'tests':len(checks),'passed':len(checks),'warnings':warnings,'checks':checks,
          'scientific_limitations':['No experimental proof of BRAF inhibition/ADMET safety',
             'Molecules derived from biased first fixed ChEMBL API 3000; 1200 sampling not comprehensive',
             'GNINA docking values are computational, not binding-free energy',
             'REINVENT4 prior sampling is not BRAF-target RL or experimental assay',
             'No full 20-molecule fresh GNINA redocking across independent GPU environment, but verified raw SDFs and original input scripts exist.',
             'Solar report generation plus second new Solar session reproduction remains a required student action']}
    (O/'READINESS_STATUS.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':data['status'],'checks':len(checks),'warnings':warnings},indent=2,ensure_ascii=False))

if __name__=='__main__':
    try:run()
    except Exception as e:
        (O/'FAILURE_STATUS.json').write_text(json.dumps({'status':'NOT_READY_FOR_SOLAR','error':f'{type(e).__name__}: {e}','traceback':traceback.format_exc()[-3000:]},indent=2,ensure_ascii=False)+'\n')
        print('NOT_READY_FOR_SOLAR:',e,file=sys.stderr)
        sys.exit(1)