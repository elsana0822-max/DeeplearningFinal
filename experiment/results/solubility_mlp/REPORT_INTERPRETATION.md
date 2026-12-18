# ESOL 모델 평가 근거

원본: `solubility_mlp_metrics.json`. ESOL 원본 1,128행 → QC 후 1,116개 개발 구조, 학습 1,020 / validation 60 / 독립 test 36이다. RF·GCN의 BRAF469 개발 풀(train403 / validation21 / test45)과 별개의 용해도 회귀 자료다.

- 입력은 MolWt, MolLogP, HBD, HBA, TPSA, RotBonds의 여섯 RDKit 기술자이며 MLP 구조는 6-32-16-1 ReLU, best epoch 11이다.
- 기준 모델은 **학습 세트 logS 평균을 모든 테스트 구조에 대한 상수 예측값으로 사용하는 모델**이다. 동일 test36에서 기준 MAE 1.6374, MLP MAE 0.8729, RMSE 1.0781, R² 0.7606이다. 테스트 세트 평균을 계산해 예측한 기준 모델이 아니다. 원본 키: metrics.test.train_mean_baseline_mae.
- 용해도 예측은 활성 및 도킹 평가에 물성 정보를 보완한다. BRAF 후보에 대한 logS는 ESOL 영역 밖 추론이며 실측 용해도 또는 BRAF 활성 학습이 아니다. ESOL test MAE는 BRAF 후보 예측의 검증된 불확실성 한계가 아니고 pIC50 MAE와 직접 비교할 수 없다.
