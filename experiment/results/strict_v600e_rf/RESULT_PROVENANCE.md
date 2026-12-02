# Strict BRAF V600E RF baseline — actual Colab result

This directory is based on a **user-uploaded** `DeeplearningFinal_RF_Colab_Result.zip` (2026-12-02), not a fabricated run. The source ZIP was checked directly. Its metrics were recalculated from the contained 469-row prediction CSV.

- Status: `EXPLORATORY_RF_BASELINE_NOT_FINAL_TRAINING`
- Original input: Codex strict assay-level BRAF V600E preliminary set (`v600e_assay_level_preliminary.csv`, 490 assay-level records)
- Source SHA-256: `5d3880e2a34458a5ec34fd73f215577d0caf89f6d6232578f8e947a947d5db9e`
- Unique structures in fitted RF: 469; excluded structures for >1-log-unit cross-assay disagreement: 3
- Scaffold-disjoint train/validation/test = 403/21/45; 188 distinct Murcko scaffolds, **no overlaps between splits** checked from the CSV
- RF: Morgan fingerprint (radius 2, 2048 bits), 300 trees, seed 42
- Test MAE (pIC50): 0.831796; RMSE 0.995891; R² 0.344664
- Training-mean comparator test MAE: 1.013620

**Important storage detail:** `rf_baseline_metrics.json`, `RUN_SOURCE_COMMIT.txt` and `excluded_structures.csv` are committed here. **The full 469-row prediction CSV and PNG are in the user's original result ZIP and are not yet checked into this repository.** Reproduction is therefore **not complete from a fresh clone**. To restore all data, copy the corresponding files from the ZIP into this directory. Do not treat these metrics alone as a finished report-ready experiment.

**Scientific limits:** 21 validation and 45 test compounds are small; assay-level heterogeneity remains and 499 V600E activity rows / 472 structures are a preliminary curation, not proof of selectivity or drug efficacy. This baseline is not a deep learning model.
