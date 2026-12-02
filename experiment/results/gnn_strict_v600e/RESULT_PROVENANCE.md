# BRAF V600E — verified GNN vs RF run (2026-12-02)

The student uploaded `DeeplearningFinal_Strict_GNN_Result.zip`. The actual ZIP's `predictions.csv` (469 rows) was independently checked against `gnn_metrics.json`. All three split metrics (MAE, RMSE, R²) matched the data. `absolute_error` matched the calculated errors, all SMILES were unique, and all outputs were finite.

| Split | n | RF MAE | GNN MAE | GNN RMSE | GNN R² |
|---|---:|---:|---:|---:|---:|
| train | 403 | 0.416270 | 0.804218 | 1.018667 | 0.081547 |
| validation | 21 | 0.706882 | 0.913549 | 1.136821 | 0.221113 |
| test | 45 | 0.831796 | 0.840512 | 1.067663 | 0.246802 |

RF test RMSE: 0.995891; RF test R²: 0.344664.
The same RF test rows and labels were included in the GNN result; RF and GNN are comparable on this one held-out split.

## Input, method, and checks
- Inputs: original strict V600E 469-compound assay-aggregated dataset after structural QC, based on ChEMBL, **NOT** the broader 2,755-compound preliminary dataset.
- Source code: `colab/06_strict_gnn_vs_rf.ipynb`, source commit `6a5b65a43673672025eb3ecb11e3e9ed0e974fab`.
- RF source SHA-256: `5d3880e2a34458a5ec34fd73f215577d0caf89f6d6232578f8e947a947d5db9e`.
- Model: 2-layer GCNConv, 64 channels, mean pooling, graph-level regression; seed 42.
- Training: 50 epochs, best validation epoch = 50. No early stop occurred before max epochs.
- Compute: **CPU** (`torch=2.14.1+cpu`, `torch_geometric=2.8.1`, `rdkit=2026.09.3`). GPU was not used in this result.
- Prediction distribution on test: GNN predictions have std ~0.333 vs measured pIC50 std ~1.244; output is compressed toward the center. Current model likely underfits but causes require ablation/experiment, not assumption.

## Artifact hashes from the actual uploaded ZIP
- `predictions.csv` SHA256: `de2183d17827432f3157f90263ddb8aec40f3612c2897d4e3552450c692cf8c9`
- `gnn_metrics.json` SHA256: `5e0faafff0ee3564488f16eb8f97441403ff4a79554c5317dcf43ba63d1cac2c`
- `training_history.csv` SHA256: `c4c2baeee62cbb57d6636ac8d351768b593f6f497aaa1823c8c6e5752b806816`
- `rf_vs_gnn_test.png` SHA256: `8c35c633288eedd16c573d23cc584d7d790236a3f0043f70a729759e09f11557`
- `model_checkpoint.pt` SHA256: `d4faf0e54b60032004a04cc51ab8cb10b49cb99c7c0bbfdfaf509159618b7ca7`

## Scientific limitations and missing materials
- RF slightly outperforms GNN (test MAE 0.831796 vs 0.840512); no reliable claim that one family dominates from a single 45-compound holdout.
- This is **exploratory**: assay provenance and WT/mutant selectivity are not fully verified. Predicted IC50 is not biochemical binding confirmation, safety, or clinical efficacy.
- GitHub contains the checked `gnn_metrics.json` and this provenance note. The original ZIP still contains the **complete predictions CSV, training history, PNG, and binary checkpoint**. Those binaries/large results **have not yet been uploaded to GitHub** and should be preserved and later imported for professor's reproducibility test.
- Model predictions are used only after actual computation, never filled with estimates.
