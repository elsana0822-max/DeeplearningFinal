# ESOL reporting evidence
Read solubility_mlp_metrics.json directly for raw/QC counts, train/validation/test sizes, six named RDKit descriptors, architecture, activation, best epoch, test MAE/RMSE/R² and train-mean baseline on the same test set. Explain why solubility complements activity and docking. Compare baseline MAE with MLP MAE; do not compare logS MAE with pIC50 MAE as if same task. ESOL performance is not a validated uncertainty bound for BRAF predictions.

The QC total is a development pool, not the number of weight-training examples. Report the actual subset counts from metrics; the ESOL test set is not a BRAF-labelled solubility test.
