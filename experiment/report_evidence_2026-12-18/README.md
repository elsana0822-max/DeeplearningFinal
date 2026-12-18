# 2026-12-18 report evidence (derived, independently checked)

Actual successful GitHub Actions run: https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/50258566981. The original experiment ZIPs and raw data remain unchanged. Run from repo root: python scripts/build_report_evidence_2026_12_18.py (requires RDKit, numpy, pandas, scipy, scikit-learn, matplotlib, pillow). No model retraining or new docking. Audit status PASS_DERIVED_EVIDENCE_NOT_NEW_EXPERIMENT, 111 checks. Original archive entries checked against ARTIFACT_MANIFEST.csv; candidate SDF/receptor checked against RESTORATION_MANIFEST.json.

| Artifact | Use / provenance |
|---|---|
| audit.json | Actual source and figure SHA256, validation checks, recomputed RF/GCN metrics, RMSD |
| matched_test45_predictions.csv | RF/GCN same SMILES and measured pIC50, original verified archive rows |
| figures/rf_gcn_measured_vs_predicted.png | Measured-vs-predicted comparison, n=45 each, original source values |
| figures/gcn_training_history.png | Actual stored epoch history (not generated values); gcn_training_history.csv |
| figures/esol_training_history.png | Actual stored MLP history; esol_training_history.csv |
| figures/esol_test_mae_baseline.png | ESOL held-out n36 MLP vs train mean, metrics JSON |
| figures/esol_test_scatter_original.png | Byte-identical original ESOL scatter extracted from original ZIP |
| independent_structure_audit.json | RDKit independent SMILES parsing of two leads and three analogues, formula, HBD/HBA, rings, functional groups and stereo |
| three_analogue_comparisons.csv | Actual paired seed-relative delta columns; negative affinity and positive CNN pose are favorable |
| figures/M2M_CHEMBL7312_0001_seed_comparison.png | Actual seed vs analogue RDKit drawings |
| figures/M2M_CHEMBL266979_0002_seed_comparison.png | Actual seed vs analogue RDKit drawings |
| figures/M2M_CHEMBL7312_0010_seed_comparison.png | Actual seed vs analogue RDKit drawings |
| figures/reference_redocking_3d_pocket.png | Original bound 5I4 and GNINA rank1 re-docked 5I4 in original receptor frame, no alignment, RMSD 0.407596 Å |
| figures/CHEMBL7312_3d_pocket.png | Original receptor and actual candidate rank1 pose, with original bound 5I4 for context |
| figures/CHEMBL266979_3d_pocket.png | Same representation, same camera and scale |
| VERIFIED_REFERENCES.md | Ten verified bibliographic records with DOI and publisher/index links |

3D figures show actual heavy-atom coordinates, approximate Cα backbone trace and nearby receptor atoms; not protein surface or evidence of experimental binding. First run failed on stereo enum representation; corrected to count RDKit E/Z and cis/trans equivalent encodings, reran and passed. Report generation and fresh Solar replay are separate. Use the latest Skill with the actual PNGs and corresponding source records; preserve the existing report and original experiment files.
