# ESOL-trained MLP solubility — verified Colab results (2026-12-02)

The student uploaded **DeeplearningFinal_ESOL_MLP_Result.zip**, which was opened and verified against the underlying ESOL and BRAF prediction CSVs. No MLP test/prediction number below was invented.

## Execution and integrity
- Model: MLP, input RDKit six descriptors (MW, logP, HBD, HBA, TPSA, rotatable bonds); 6→32→16→1 with ReLU, seed 42. Best validation epoch **11** (training history has 36 epochs, 25 epochs patience).
- Source: DeepChem Delaney ESOL processed CSV; raw **1,128** records; chemically curated **1,116 distinct molecules**. Scaffold-disjoint split **1,020 train / 60 validation / 36 test**; no scaffolds shared across splits.
- Input measurements: **measured ESOL logS**; test evaluation is **ESOL**, not experimentally measured BRAF solubility.
- Test MAE **0.872921**, RMSE **1.078115**, R² **0.760617**; validation MAE **0.784583**, train MAE **0.631483**. These metrics were recalculated from per-row CSV values and matched to rounding.
- Exactly **469 unique BRAF molecules** received a finite predicted logS; there are **0 overlapping exact SMILES** with ESOL training/evaluation molecules. Their IDs are linked via SMILES and original GNN split.
- BRAF predicted logS distribution: median **−5.902705**, min **−11.926408**, max **−3.623920**; 4 compounds at logS ≥ −4, another 61 at −5 ≤ logS < −4, 404 at logS < −5. These are **predictions, not observations**.
- Significant dataset shift: BRAF median molecular weight **492.586 Da** vs ESOL **182.168 Da**. **283/469 BRAF structures** have MW outside the central 1st–99th percentile range of the ESOL compounds, so the ESOL test MAE does not quantify BRAF prediction uncertainty. Do not discard 465 compounds solely via an uncalibrated predicted −4 cutoff.

## Original uploaded ZIP contents
- `experiment/results/solubility_mlp/solubility_mlp_metrics.json`: SHA256 `f565bc72e10bab95c81480950c8cfebcabb9aae5fb39243cce444ab8c12c8a7c`
- `braf469_predicted_logS.csv`: SHA256 `030f45744f001f855e74b30297aae9a80e1f3ae6f0c0ebf91be51fa1359714e6`
- `esol_scaffold_split_and_predictions.csv`: SHA256 `fc52a59d749e07dbb2663f9ac44f73192c8f0a23e789cccea88f390936711518`
- `training_history.csv`: SHA256 `9200b3a462d7a15dabfd63cd57bf6e45d6f36a44a72fa559fae5fb37c62c6957`
- `mlp_checkpoint.pt`: SHA256 `ed7916976dc5524ed75dc75baf35427c4f3f182e972ebfb8fdc7cf415f73842f`
- `esol_test_scatter.png`: SHA256 `6f7174bcf5fcd3e1361d8be969150ad8e174f44122de5a0a1b56ebee9a137b68`
- `braf_logS_hist.png`: SHA256 `1f32145857fc4418593a9cab4884634a728696e7694ad8201558548ea99633a3`

The full CSVs, trained checkpoint and PNG files remain in the user's **original uploaded ZIP** and have **not yet been committed to GitHub**, so a fresh clone cannot fully reproduce the complete output without rerunning Colab and/or importing these files. This document and the summary JSON are reviewable metadata only.

## Limitations
1. The test size is only 36 compounds; GroupShuffleSplit targets fractions of scaffold groups, not exact compound counts, causing a train-heavy 1,020/60/36 split.
2. GNN activity (pIC50) and MLP solubility (logS) are **different tasks**; their numerical values must not be added or interchanged.
3. Neither model's output proves BRAF V600E biological selectivity, in-vivo efficacy, safety or clinical utility.
4. Actual ADMET-AI endpoints and GNINA pose evaluation have **not** been performed in this result.
