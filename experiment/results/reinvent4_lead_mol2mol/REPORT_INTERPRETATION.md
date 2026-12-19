# 생성 모델 아키텍처 및 실제 수행 범위

원본 실행 로그 `../reinvent4_cpu/sampling.log`에는 3층 LSTM이, 이 폴더의 `mol2mol_runtime.log`에는 EncoderDecoder와 MultiHeadedAttention, 17,713,863개 네트워크 파라미터가 기록되어 있다. 공식 원저 [8] (https://doi.org/10.1186/s13321-024-00812-5)의 분자 최적화 모델 설명과 일치한다.

- PubChem prior 비조건부 생성과 BRAF train-only 전이학습 생성은 같은 **RNN(LSTM)** 계열이다. TL은 고활성 train 자료의 분포에 적응한 RNN 가중치에서 샘플링하며, 개별 출발 구조 조건을 입력하는 Mol2Mol과 다르다. 새로운 아키텍처가 아니다.
- 두 선별 화합물을 입력으로 한 **Mol2Mol은 Transformer 기반 조건부 encoder–decoder** 모델이며, RNN과 다른 아키텍처이다. 동일한 REINVENT4 프레임워크 안에서 두 생성 모델 아키텍처 계열(RNN, Transformer)로 세 생성 실험(prior, TL, Mol2Mol)을 수행했다. prior와 TL은 동일 LSTM 아키텍처를 공유하므로 실험 수와 아키텍처 수는 다르다. Mol2Mol은 사전학습 가중치로 샘플링했으며 이번 프로젝트에서 별도 Transformer 학습·강화학습을 수행하지 않았다.
- 입력 조건·생성/필터 집계·후속 평가 범위는 mol2mol_generation_manifest.json, actual_mol2mol_sampling.toml 및 최신 후속 분석을 읽는다. 매니페스트 생성 당시의 미실행 상태는 최신 도킹/예측 결과로 갱신하여 해석한다.

## 생성 실험의 필수 결과·출처

- REINVENT4 v4.8에서 Zenodo record 20701824(https://zenodo.org/records/20701824)의 공식 PubChem RNN prior(`reinvent_pubchem.prior`)와 별도의 공식 사전학습 Mol2Mol prior(`pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior`)를 사용했다. 원본: ../reinvent4_cpu/prior_provenance.json 및 mol2mol_generation_manifest.json의 prior. 각각의 가중치 파일 해시는 프로젝트 provenance와 manifest에 기록된 별개 검증값이다. Mol2Mol은 두 출발 구조를 조건으로 별도의 가중치를 사용한 샘플링이다. 세 실험은 GitHub 호스팅 CPU에서 소규모 설정으로 수행되었으며, 비조건부 화학공간 탐색 → BRAF 고활성 분포에 적응 → 선별 구조 중심 탐색이라는 서로 다른 연구 목적을 갖는다.
- prior 96→91→74(72골격), BRAF TL 80→77→58(56골격), Mol2Mol 96→80→20(14골격). Mol2Mol의 실제 출력 80행 중 자기 출발 구조와의 Morgan ECFP4 Tanimoto 유사도 범위(0.35 이상 1 미만) 밖 12행, 골격당 최대 2개 정원 초과 48행이 제외되어 20개가 남았다(원본 manifest의 exclusion_counts). 입체표기 기준 Mol2Mol20 / 연결성18; 전체 세 생성 집합 합계 입체표기 기준152 / 연결성 기준150. 근거: current_evidence/audit.json의 counts 및 원본 생성 manifest. prior 및 TL의 QC는 기존 BRAF 측정 스냅샷 전체 및 독립 1,200개와 canonical SMILES가 중복되는 구조를 배제하였다(각 generation_qc_manifest.json의 exclude_all_known_braf_and_current_1200_by_canonical_smiles=true). strict 개발 469개만의 배제가 아니다. 이후 생성한 TL 58개 또는 prior 자신의 최종 74개를 prior QC의 배제 대상으로 소급하지 않는다. Mol2Mol에서는 이전 두 생성 집합(74+58), 개발469·독립1200·두 seed와 중복을 배제했다. 프로젝트 내부 중복 제거이며 전 세계 신규성 검증이 아니다.
- 후속 평가 범위와 자기 seed 비교는 별도 분석 근거(../mol2mol_gnina_22/analysis/REPORT_INTERPRETATION.md)를 사용한다.

- 각 생성 집합의 QC 제외 집계는 해당 집합의 원본 manifest에서 별도로 확인한다. `../reinvent4_cpu/generation_qc_manifest.json`의 prior 91→74: 제외 17행 = Ro5 위반 1개 초과 8 + 빈 Murcko 골격 7 + 골격 정원 초과 1 + 유효하지 않거나 부적합한 구조 1. 별도 TL 77→58의 제외 19행은 Ro5 위반 1개 초과 18 + 빈 골격 1이다(../reinvent4_tl_cpu/generation_qc_manifest.json). 따라서 18/1은 prior가 아닌 TL 결과이다. Mol2Mol 제외 수와도 혼합하지 않는다. 자동 표의 prior/TL 제외 개수는 본문에서 모두 재나열할 필요가 없다. Mol2Mol 제외 12/48 및 전체 입체표기 152/연결성 150은 자동 표에 없는 핵심 집계이므로 evidence.md에서 추출된 원값을 본문에서 한 번 밝힌다. 생성 실험 자체의 기록은 [16], 방법의 원저는 [8]이다.

- 모델 계열은 두 가지(RNN prior와 TL, 별도 Transformer Mol2Mol)이며 생성 실험의 목적은 세 가지다. TL의 샘플 QC에서도 기존 BRAF 측정 스냅샷 전체와 독립 1,200개 canonical SMILES 중복을 제외했다(prior와 각각 적용). Mol2Mol의 469개 기준과는 별개이다. 두 공식 prior 파일의 정확한 이름·출처·별도 해시 검증 기록은 위 원본에 근거한다.

- 가중치 근거: RNN prior 원본 검증은 `../reinvent4_cpu/prior_provenance.json`, Mol2Mol prior 원본 검증은 `mol2mol_generation_manifest.json`에 각각 기록되어 있다. 보고서에서 두 가중치의 별도 파일과 해시 무결성 검증 사실을 구분하며 실제 해시 문자열 자체는 저장소 기록에 둔다.

- 총 입체표기 포함 구조 152개만 prior 74 + TL 58 + Mol2Mol 20의 합이다. 연결성 기준 150개는 입체표기 제거 후 전체 중복 연결성을 집계한 별도 값이다. 사전학습 RNN 구조 예시 그림은 전체 생성 수를 증명하는 자료가 아니다.

- 실제 sampling manifest의 prior seed와 Mol2Mol seed는 각각 42이다. TL seed도 42이나 별도 학습 실험이다. 입체표기 152는 세 집합의 합(74+58+20), 연결성 150은 중복 제거한 전체 연결성의 개수이다. 각각의 가중치 무결성을 원본 검증 기록으로 확인했다는 사실만 기술한다.

- `actual_mol2mol_sampling.toml`의 실제 실행 설정은 CPU, multinomial 샘플링, temperature 1.0, randomize_smiles=true이다. 공식 원저 [8]과 프로젝트 실행 [16]을 구별한다. 0010의 고리는 비방향족 7원자 탄소 고리(탄소환)로, 탄산고리가 아니다.
