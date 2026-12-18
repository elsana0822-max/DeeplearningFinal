# 모델 역할과 계산 자원 선택 근거

원본 근거: docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md 및 저장된 각 model metrics/실행 매니페스트. 모델 선정 이유는 아키텍처 이름의 나열이 아니라 입력·출력·역할·검증과 실제 수행 환경을 연결해서 설명한다.

- Windows 16GB RAM 환경은 계산 자원 선택 배경이다. RDKit·RF·MLP·그림·검산 등의 CPU 처리 가능 작업(CPU 가능성과 실제 로컬 실행 여부는 별개이며 실행 환경은 각 로그로 확인), GCN 학습 및 ADMET 추론의 Colab/호스팅 CPU, GNINA의 Colab 호스팅 GPU Linux 실행, REINVENT4 샘플링/전이학습의 호스팅 CPU를 구분한다. GNINA는 로컬 대형 Docker/CUDA 설치 대신 호스팅 GPU에서 포켓 재도킹 후 후보를 단계별로 처리했다. 계산은 로컬 및 호스팅 환경에 분담되었다.
- RF는 fingerprint 기반 비교 기준, GCN은 원자·결합 그래프 기반 활성 회귀, MLP는 별도 ESOL 기술자 기반 용해도 회귀이다. RF와 GCN은 동일 BRAF test45에서 비교하며 RF가 더 양호했다. ADMET-AI는 사전학습 추론, GNINA는 경험적 도킹과 CNN 평가, REINVENT4는 RNN 및 Transformer 기반 분자 생성으로 역할을 보완한다. 연구의 여섯 구성 요소는 예측(RF·GCN·MLP·ADMET-AI), 구조 기반 평가(GNINA), 분자 생성(REINVENT4)의 세 역할로 나뉜다.
- 16GB가 3,000개 표본의 물리적 상한이라는 증거는 없다. 실제 데이터 수집은 원격 CPU였고, 최초 계산 범위를 한정한 편의 표본이다. 자원 선택과 데이터 표본 선택을 별개의 연구 판단으로 설명한다.

- RF는 동일 scaffold test45에서 GCN보다 양호했다. 실제 기록상 GCN은 그래프 구조에서 BRAF pIC50를 예측하도록 학습되어 독립 후보의 탐색적 활성 순위화에 사용되었다. GCN은 그래프 기반 활성 회귀값을 독립 후보 순위화의 탐색 지표로 제공했다. 소규모 개발 자료와 골격 분리 평가의 외삽 문제는 가능한 설명이지만 RF/GCN 성능 차이를 일으킨 요인이라는 인과 검증은 수행하지 않았다.

- RF·GCN은 BRAF 실측 활성 기록, ESOL MLP는 별도 ESOL 실측 용해도 기록으로 개발 및 테스트되었다. 독립 스크리닝 및 생성 유사체에 대한 활성·용해도·ADMET·도킹 점수는 예측 또는 계산값이다. 실험 학습 자료까지 전부 미측정이라는 의미는 아니다.
