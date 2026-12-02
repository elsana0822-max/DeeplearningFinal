# ADMET-AI v2 — uploaded Colab execution, independently verified (2026-12-02)

**Input source:** User-uploaded `DeeplearningFinal_ADMET_Result.zip`. The user actually ran `colab/08_admet_ai.ipynb`; this is not a synthetic example. Verified directly from the 469-row CSV, 15 batch CSVs, and model manifest.

## Verified source and output
- 469/469 unique SMILES; no missing SMILES, missing predictions, infinite numeric values or duplicate molecular structures.
- ADMET-AI **2.0.1**, PyTorch `2.14.1+cu130`; runtime reports CUDA **available** (does not prove every kernel ran on GPU). Manifest-reported runtime: **74.2 seconds**.
- 15 batches: fourteen of 32 and one of 21, total 469. Concatenating batch results reproduces the **entire final 469 × 116 CSV**, with no differences in the 104 ADMET-AI columns.
- 104 ADMET-AI columns comprise **52 descriptors / predicted properties and 52 DrugBank-approved percentile columns**. This is NOT 104 independent deep learning models.
- Original input `braf469_predicted_logS.csv` SHA-256: `030f45744f001f855e74b30297aae9a80e1f3ae6f0c0ebf91be51fa1359714e6`.
- Complete merged output CSV SHA-256: `bbedfa0936905704ab5415f6c45da086ad1e50c76c8352ab7a3e5023066ce1c1`.
- Complete manifest SHA-256: `2ba19ee88eb08f582423741c10abb4e6594f20fcd57ca7b499e9ee9d5a5c4e71`.
- Split identifiers preserved: train 403, validation 21, test 45.

## Example descriptive model signals (NOT experimental toxicity)
Percentiles are NOT probabilities. Raw values listed here have different endpoints and scales:
| Output name | 25th percentile | Median | 75th percentile | Output kind |
|---|---:|---:|---:|---|
| AMES | 0.1460 | 0.2490 | 0.4052 | binary classifier score |
| hERG | 0.6175 | 0.8397 | 0.9290 | binary classifier score |
| DILI | 0.9670 | 0.9832 | 0.9916 | binary classifier score |
| Solubility_AqSolDB | -5.6995 | -5.3885 | -4.7819 | regression |
| QED | 0.2656 | 0.3441 | 0.4292 | computed descriptor |

These predictions are not proof of mutagenicity, cardiotoxicity, hepatotoxicity or safety. **No arbitrary ADMET filter cutoffs were used to eliminate compounds.** Endpoint-level score directions and calibration need to be documented before candidate selection; domain shift may affect their validity.

## What is committed vs missing
Committed: `verified_run_summary.json`, `selected_endpoints_quantiles.csv`, this audit note.
Not yet committed: the **full** 469-row combined CSV, all 15 batch tables, missingness plot, and original complete run manifest. They remain in the user's uploaded original ZIP; keep that ZIP to reconstruct all results.

## Next scientific step
Run **7P3V / 5I4** reference-ligand redocking first, using GNINA standalone binary on Colab if compatible. Do NOT dock all 469 candidates or claim docking affinity before validating the native ligand pose and preparation. See official PDB: https://www.rcsb.org/structure/7P3V and GNINA: https://github.com/gnina/gnina
