# 생성 모델 아키텍처 및 실제 수행 범위

원본 실행 로그 `../reinvent4_cpu/sampling.log`에는 3층 LSTM이, 이 폴더의 `mol2mol_runtime.log`에는 EncoderDecoder와 MultiHeadedAttention, 17,713,863개 네트워크 파라미터가 기록되어 있다. 공식 원저 [8] (https://doi.org/10.1186/s13321-024-00812-5)의 분자 최적화 모델 설명과 일치한다.

- PubChem prior 비조건부 생성과 BRAF train-only 전이학습 생성은 같은 **RNN(LSTM)** 계열이다. TL은 가중치 조정이지 새로운 아키텍처가 아니다.
- 두 선별 화합물을 입력으로 한 **Mol2Mol은 Transformer 기반 조건부 encoder–decoder** 모델이며, RNN과 다른 아키텍처이다. 동일한 REINVENT4 프레임워크 안에서 두 생성 모델 계열·세 생성 실험을 수행했다. Mol2Mol은 사전학습 가중치로 샘플링했으며 이번 프로젝트에서 별도 Transformer 학습·강화학습을 수행하지 않았다.
- 입력 조건·생성/필터 집계·후속 평가 범위는 mol2mol_generation_manifest.json, actual_mol2mol_sampling.toml 및 최신 후속 분석을 읽는다. 매니페스트 생성 당시의 미실행 상태는 최신 도킹/예측 결과로 갱신하여 해석한다.
