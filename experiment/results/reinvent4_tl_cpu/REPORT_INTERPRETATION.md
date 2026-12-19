# REINVENT4 전이학습 분할과 실제 평가 범위

원본: actual_tl_config.toml, generation_qc_manifest.json, prior_and_tl_provenance.json, tl_train_BRAF_V600E_pIC50_ge7.smi, tl_validation_BRAF_V600E_pIC50_ge7.smi.

- 같은 PubChem RNN prior의 가중치 조정에 BRAF strict train403 중 pIC50≥7인 293개를 사용했다. 별도 validation21 중 같은 조건의 14개는 validation_smiles_file에 명시되어 검증용으로 제공됐다. 가중치 학습용 293개, 검증용 14개, 학습과 검증에서 모두 제외한 held-out test45를 구분한다. 14개도 미사용이었다고 설명하면 잘못이다. 2 epochs, batch32; RNN 가중치 조정은 실제 수행된 학습이며, 별도 Transformer 학습과 강화학습·보상 최적화는 미수행. QC에서 기존 BRAF 측정 스냅샷 전체와 독립 1,200개를 canonical SMILES로 제외했다(generation_qc_manifest.json).
- 80개 요청 / 77개 출력 / QC 후 58개 / 골격56. GNN·MLP 예측만 수행, ADMET·GNINA 미실시. 비교 대상 prior는 96 요청 / 91 출력 / 74 적격 / 골격72, GNN·MLP·ADMET 수행, GNINA 미실시. 같은 RNN의 사전학습 샘플링과 전이학습 샘플링을 별개 아키텍처로 세지 않는다.
- 별도 Mol2Mol 조건부 생성은 두 최종 ChEMBL seed에서 20개 적격 유사체를 확보하고 20개 전부 GNN·MLP·ADMET 평가, 이 20개와 같은 실행 대조2개를 도킹에 투입하였다. 도킹 성공 21행은 생성 수가 아니다(19 유사체+2 대조). 세 생성 집합의 평가 범위를 구분한다.
