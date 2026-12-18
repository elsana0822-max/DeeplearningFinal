# ESOL reporting evidence
Read solubility_mlp_metrics.json directly for raw/QC counts, train/validation/test sizes, six named RDKit descriptors, architecture, activation, best epoch, test MAE/RMSE/R² and train-mean baseline on the same test set. Explain why solubility complements activity and docking. Compare baseline MAE with MLP MAE; do not compare logS MAE with pIC50 MAE as if same task. ESOL performance is not a validated uncertainty bound for BRAF predictions.

The QC total is a development pool, not the number of weight-training examples. Report the actual subset counts from metrics; the ESOL test set is not a BRAF-labelled solubility test.

- 실제 개발 풀은 ESOL 원본1128 → QC 후1116이며, 학습1020 / validation60 / 독립 test36이다. RF·GCN의 BRAF469 개발 풀(train403 / validation21 / test45)과 별개이다. 각 모델의 목적과 학습 분할을 모델 절에서 명시하고 결론에서도 두 자료의 차이를 유지한다. ESOL logS를 독립 후보에서 추론했으며 용해도 실측·BRAF 활성 학습이 아니다.
