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

def verify_actual_mol2mol_gnina(analogs):
    """Bind the completed analogue run, current evidence and analysis to raw bytes."""
    rel='experiment/results/mol2mol_gnina_22'
    base=ROOT/rel
    rawdir=base/'final_original'
    audit=load(rel+'/validation/audit.json')
    verify('Mol2Mol-GNINA-original-audit-25-of-25',
        audit['status']=='PASS_MOL2MOL_GNINA_RESULTS'
        and audit['checks_passed']==25 and audit['checks_failed']==0)
    verify('Mol2Mol-GNINA-auditor-and-runner-source-hashes',
        audit['verifier_source_sha256']==sha(ROOT/'scripts/verify_mol2mol_gnina_results.py')
        and audit['runner_source_sha256']==sha(ROOT/'src/run_mol2mol_gnina.py'))
    canonical=ROOT/'experiment/original_run_zips/mol2mol_gnina_22/Mol2Mol_GNINA_22_Result.zip'
    expected_zip='607597f024b01b728f379258ba25c1c7dae20bd103b13ed9bcf9787b837bd7f6'
    verify('Mol2Mol-GNINA-canonical-result-ZIP-hash',
        canonical.is_file() and sha(canonical)==expected_zip==audit['final_archive']['sha256'])
    with ZipFile(canonical) as z:
        names=z.namelist()
        archive_inventory=json.loads(z.read('archive_manifest.json'))
        exact_names=set(archive_inventory['files'])|{'archive_manifest.json'}
        actual_files={str(p.relative_to(rawdir)) for p in rawdir.rglob('*') if p.is_file()}
        all_bytes=(len(names)==len(set(names))==139 and set(names)==exact_names==actual_files
            and z.testzip() is None
            and all((rawdir/name).read_bytes()==z.read(name) for name in names)
            and all((rawdir/name).stat().st_size==record['size_bytes']
                and sha(rawdir/name)==record['sha256'] for name,record in archive_inventory['files'].items()))
    verify('Mol2Mol-GNINA-139-original-files-byte-exact-to-canonical-ZIP',all_bytes)
    protocol=load(rel+'/final_original/protocol.json')
    protocol_hash=hashlib.sha256(json.dumps(protocol,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    runmeta=load(rel+'/final_original/run_manifest.json')
    verify('Mol2Mol-GNINA-nine-locked-source-files-and-protocol',
        len(protocol['source_sha256'])==9
        and all(sha(ROOT/path)==digest for path,digest in protocol['source_sha256'].items())
        and protocol_hash==audit['protocol_sha256']==runmeta['protocol_sha256']==archive_inventory['protocol_sha256'])
    raw=pd.read_csv(rawdir/'candidate_results.csv')
    raw_by_id=raw.set_index('compound_id')
    generated_ids=analogs.generated_id.tolist()
    seed_ids=['CHEMBL7312','CHEMBL266979']
    verify('Mol2Mol-GNINA-22-exact-input-identities-and-roles',
        len(raw)==22 and raw.compound_id.is_unique and raw.compound_id.tolist()==seed_ids+generated_ids
        and raw.loc[raw.role=='SEED_CONTROL','compound_id'].tolist()==seed_ids
        and raw.loc[raw.role=='MOL2MOL_ANALOGUE','compound_id'].tolist()==generated_ids
        and raw_by_id.loc[generated_ids,'canonical_smiles'].tolist()==analogs.canonical_smiles.tolist()
        and raw_by_id.loc[generated_ids,'seed_chembl_id'].tolist()==analogs.seed_chembl_id.tolist())
    counts=runmeta['counts']
    verify('Mol2Mol-GNINA-19-analogue-plus-two-seed-success-one-preparation-failure',
        runmeta['mode']=='actual_GNINA' and runmeta['status']=='DOCKING_ATTEMPTED_ALL_WITH_FAILURES'
        and counts==audit['counts']
        and counts['total']==counts['attempted']==22 and counts['success']==21
        and counts['preparation_failed']==1
        and counts['docking_failed']==counts['not_run']==counts['prepared_not_docked']==counts['interrupted']==0
        and (raw_by_id.loc[generated_ids,'status']=='DOCK_SUCCESS').sum()==19
        and (raw_by_id.loc[seed_ids,'status']=='DOCK_SUCCESS').all()
        and (raw.status=='PREPARATION_FAILED').sum()==1)
    raw_poses=pd.read_csv(rawdir/'all_pose_scores.csv')
    successful_ids=raw.loc[raw.status=='DOCK_SUCCESS','compound_id'].tolist()
    verify('Mol2Mol-GNINA-105-actual-pose-rows-95-analogues-10-seeds',
        len(raw_poses)==counts['actual_pose_rows']==105
        and set(raw_poses.compound_id)==set(successful_ids)
        and not raw_poses.duplicated(['compound_id','pose_rank']).any()
        and raw_poses.groupby('compound_id').size().between(1,5).all()
        and (raw_poses.role=='MOL2MOL_ANALOGUE').sum()==95
        and (raw_poses.role=='SEED_CONTROL').sum()==10
        and np.isfinite(raw_poses[['minimizedAffinity','CNNscore','CNNaffinity']].to_numpy()).all())
    failed=raw_by_id.loc['M2M_CHEMBL7312_0011']
    preparation=load(rel+'/final_original/preparation/M2M_CHEMBL7312_0011.attempt001.json')
    verify('Mol2Mol-GNINA-failed-0011-retains-six-embedding-failures-and-no-docking-score',
        failed['status']=='PREPARATION_FAILED'
        and failed[['rank1_affinity_kcal_mol','rank1_cnn_pose_score','rank1_cnn_affinity','num_poses']].isna().all()
        and len(preparation['attempts'])==6
        and all(a['embed_return_code']==-1 for a in preparation['attempts'])
        and preparation['original_smiles']==failed['canonical_smiles'])

    currel='experiment/results/reinvent4_lead_mol2mol/current_evidence'
    current=pd.read_csv(ROOT/currel/'scorecard.csv')
    current_audit=load(currel+'/audit.json')
    verify('Mol2Mol-GNINA-current-evidence-source-code-and-output-hashes',
        current_audit['code_sha256']['scripts/build_mol2mol_current_evidence.py']==sha(ROOT/'scripts/build_mol2mol_current_evidence.py')
        and current_audit['inputs'][rel+'/validation/audit.json']['sha256']==sha(base/'validation/audit.json')
        and current_audit['inputs'][rel+'/final_original/candidate_results.csv']['sha256']==sha(rawdir/'candidate_results.csv')
        and all(sha(ROOT/path)==digest for path,digest in current_audit['output_sha256'].items()))
    verify('Mol2Mol-GNINA-current-20-identities-and-statuses',
        len(current)==20 and current.generated_id.is_unique and current.generated_id.tolist()==generated_ids
        and current.current_GNINA_status.tolist()==raw_by_id.loc[generated_ids,'status'].tolist()
        and (current.legacy_source_GNINA_status=='NOT_DOCKED').all()
        and (current.legacy_source_protein_docking_status=='NOT_DOCKED').all())
    score_fields=[('current_GNINA_rank1_affinity_kcal_mol','rank1_affinity_kcal_mol'),
                  ('current_GNINA_rank1_CNNscore','rank1_cnn_pose_score'),
                  ('current_GNINA_rank1_CNNaffinity','rank1_cnn_affinity')]
    verify('Mol2Mol-GNINA-current-actual-scores-match-original-with-failure-blank',
        all(np.allclose(current[c].to_numpy(dtype=float),raw_by_id.loc[generated_ids,b].to_numpy(dtype=float),
                        rtol=0,atol=1e-12,equal_nan=True) for c,b in score_fields))

    analysis=base/'analysis'
    summary=load(rel+'/analysis/summary.json')
    verify('Mol2Mol-GNINA-analysis-source-and-code-SHA-integrity',
        summary['status']=='ACTUAL_MOL2MOL_GNINA_AND_STORED_MODEL_PREDICTIONS_JOINED'
        and summary['GNINA_reexecuted_for_this_analysis'] is False
        and summary['original_GNN_MLP_ADMET_predictions_recomputed'] is False
        and summary['code_sha256']==sha(ROOT/'scripts/analyze_mol2mol_gnina_results.py')
        and all(sha(ROOT/path)==record['sha256'] and (ROOT/path).stat().st_size==record['size_bytes']
                for path,record in summary['source_files'].items()))
    verify('Mol2Mol-GNINA-analysis-output-SHA-integrity',
        all(sha(analysis/path)==record['sha256'] and (analysis/path).stat().st_size==record['size_bytes']
                for path,record in summary['output_files'].items()))
    integrated=pd.read_csv(analysis/'integrated_20_analogue_scorecard.csv')
    verify('Mol2Mol-GNINA-integrated-20-identities-and-current-statuses',
        len(integrated)==20 and integrated.generated_id.is_unique
        and integrated.generated_id.tolist()==generated_ids
        and integrated.canonical_isomeric_smiles.tolist()==analogs.canonical_smiles.tolist()
        and integrated.seed_chembl_id.tolist()==analogs.seed_chembl_id.tolist()
        and integrated.current_GNINA_status.tolist()==raw_by_id.loc[generated_ids,'status'].tolist()
        and integrated.source_current_evidence_GNINA_status.tolist()==current.current_GNINA_status.tolist())
    actual_score_fields=[('actual_GNINA_rank1_affinity_kcal_mol','rank1_affinity_kcal_mol'),
                         ('actual_GNINA_rank1_cnn_pose_score','rank1_cnn_pose_score'),
                         ('actual_GNINA_rank1_cnn_affinity','rank1_cnn_affinity'),
                         ('actual_GNINA_best_affinity_kcal_mol','best_affinity_kcal_mol'),
                         ('actual_GNINA_best_affinity_pose_rank','best_affinity_pose_rank')]
    verify('Mol2Mol-GNINA-integrated-rank1-and-best-scores-match-original',
        all(np.allclose(integrated[c].to_numpy(dtype=float),raw_by_id.loc[generated_ids,b].to_numpy(dtype=float),
                        rtol=0,atol=1e-12,equal_nan=True) for c,b in actual_score_fields))
    evaluated=integrated[integrated.current_GNINA_status=='DOCK_SUCCESS'].copy()
    parent_aff=np.array([raw_by_id.loc[cid,'rank1_affinity_kcal_mol'] for cid in evaluated.seed_chembl_id])
    parent_cnn=np.array([raw_by_id.loc[cid,'rank1_cnn_pose_score'] for cid in evaluated.seed_chembl_id])
    delta_aff=evaluated.actual_GNINA_rank1_affinity_kcal_mol.to_numpy()-parent_aff
    delta_cnn=evaluated.actual_GNINA_rank1_cnn_pose_score.to_numpy()-parent_cnn
    verify('Mol2Mol-GNINA-comparison-uses-own-seed-from-same-new-run',
        len(evaluated)==19
        and np.allclose(evaluated.current_seed_rank1_affinity_kcal_mol,parent_aff,rtol=0,atol=1e-12)
        and np.allclose(evaluated.current_seed_rank1_cnn_pose_score,parent_cnn,rtol=0,atol=1e-12)
        and np.allclose(evaluated.delta_rank1_affinity_kcal_mol_vs_current_seed,delta_aff,rtol=0,atol=1e-12)
        and np.allclose(evaluated.delta_rank1_CNNpose_vs_current_seed,delta_cnn,rtol=0,atol=1e-12))
    affinity_ids=evaluated.loc[delta_aff<0,'generated_id'].tolist()
    cnn_ids=evaluated.loc[delta_cnn>0,'generated_id'].tolist()
    both_ids=evaluated.loc[(delta_aff<0)&(delta_cnn>0),'generated_id'].tolist()
    expected_both=['M2M_CHEMBL7312_0001','M2M_CHEMBL266979_0002','M2M_CHEMBL7312_0010']
    comparison=summary['same_run_rank1_comparison']
    verify('Mol2Mol-GNINA-recount-eight-affinity-three-CNN-three-both',
        len(affinity_ids)==8 and len(cnn_ids)==3 and both_ids==expected_both
        and comparison['evaluated_records']==19
        and comparison['rank1_affinity_more_negative']['record_count']==8
        and comparison['rank1_affinity_more_negative']['ids']==affinity_ids
        and comparison['rank1_CNNpose_higher']['record_count']==3
        and comparison['rank1_CNNpose_higher']['ids']==cnn_ids
        and comparison['both_rank1_affinity_and_CNNpose_directionally_better']['record_count']==3
        and comparison['both_rank1_affinity_and_CNNpose_directionally_better']['ids']==both_ids)
    earlier_ids=current.loc[(current.delta_predicted_GNN_pIC50>0)&(current.delta_predicted_logS>0),'generated_id'].tolist()
    verify('Mol2Mol-GNINA-no-overlap-with-four-GNN-and-logS-direction-improvements',
        len(earlier_ids)==4 and set(earlier_ids).isdisjoint(both_ids)
        and summary['prior_GNN_and_logS_both_higher']['ids']==earlier_ids
        and summary['prior_GNN_and_logS_both_higher']['also_both_rank1_docking_directions_better_count']==0)
    positive=integrated.set_index('generated_id').loc['M2M_CHEMBL7312_0008']
    verify('Mol2Mol-GNINA-positive-rank1-0008-preserved-separately-from-pose2-minimum',
        positive['actual_GNINA_rank1_affinity_kcal_mol']==raw_by_id.loc['M2M_CHEMBL7312_0008','rank1_affinity_kcal_mol']==6.64231
        and positive['actual_GNINA_best_affinity_kcal_mol']==raw_by_id.loc['M2M_CHEMBL7312_0008','best_affinity_kcal_mol']==-7.57984
        and positive['actual_GNINA_best_affinity_pose_rank']==raw_by_id.loc['M2M_CHEMBL7312_0008','best_affinity_pose_rank']==2
        and str(positive['rank1_affinity_positive_review_flag']).lower()=='true'
        and positive['actual_GNINA_rank1_affinity_kcal_mol']!=positive['actual_GNINA_best_affinity_kcal_mol'])
    return {'input_records':22,'analogue_success':19,'seed_control_success':2,'preparation_failed':1,
            'docking_failed':0,'not_run':0,'actual_pose_rows':105,'rank1_affinity_direction_better':8,
            'rank1_CNNpose_direction_better':3,'both_docking_directions_better':3,
            'overlap_with_prior_four_GNN_and_logS_direction_improvements':0}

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
    mol2mol_gnina=verify_actual_mol2mol_gnina(analogs)
    report=ROOT/'report/final.docx'
    if not report.exists():warnings.append('Solar Pro4 final report NOT GENERATED: this is a PRE-SOLAR readiness audit, not final submission.')
    else:warnings.append('Solar report exists; still require 11pt/pages and independent new-Solar-session replay verification.')
    data={'status':'READY_FOR_SOLAR_SOURCE_EVIDENCE_NOT_FINAL_SUBMISSION',
          'tests':len(checks),'passed':len(checks),'warnings':warnings,'checks':checks,
          'verified_actual_Mol2Mol_GNINA':mol2mol_gnina,
          'scientific_limitations':['No experimental proof of BRAF inhibition/ADMET safety',
             'Molecules derived from biased first fixed ChEMBL API 3000; 1200 sampling not comprehensive',
             'GNINA docking values are computational, not binding-free energy',
             'REINVENT4 prior sampling is not BRAF-target RL or experimental assay',
             'No full 20-molecule fresh GNINA redocking across independent GPU environment, but verified raw SDFs and original input scripts exist.',
             'The new Mol2Mol run has 19 analogue and 2 seed-control docking successes plus 1 preparation failure; it is one Colab run, not an independent repeated uncertainty experiment.',
             'Solar report generation plus second new Solar session reproduction remains a required student action']}
    (O/'READINESS_STATUS.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':data['status'],'checks':len(checks),'warnings':warnings},indent=2,ensure_ascii=False))

if __name__=='__main__':
    try:run()
    except Exception as e:
        (O/'FAILURE_STATUS.json').write_text(json.dumps({'status':'NOT_READY_FOR_SOLAR','error':f'{type(e).__name__}: {e}','traceback':traceback.format_exc()[-3000:]},indent=2,ensure_ascii=False)+'\n')
        print('NOT_READY_FOR_SOLAR:',e,file=sys.stderr)
        sys.exit(1)
