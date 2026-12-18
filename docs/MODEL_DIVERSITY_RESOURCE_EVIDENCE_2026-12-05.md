# 모델 활용 다양성 30점 — 실제 사용 모델 및 계산 자원 선택 근거 (2026-12-05)

> **2026-12-07 현재 상태:** 아래 날짜별 성공 이력을 보존하며 최신 준비 검사는 [91/91 PASS](../experiment/results/final_submission_precheck/READINESS_STATUS.json)다. Mol2Mol 유사체19개와 같은 실행의 대조2개가 실제 GNINA에 성공했다(준비실패1, 미처리0, 105poses). prior74·TL58의 GNINA 미실시와 구분한다. [최신 결과·해석](MOL2MOL_GNINA_RESULTS_2026-12-07.md), [현재 상태](RESUME_STATE_2026-12-07.json)를 우선한다. Solar 최종 보고서와 새 세션 재생은 미완료다.

이 문서는 필수 보고 내용 중 **virtual screening에 포함된 모델 선정 이유**의 근거다. [필수 네 항목 지침](../skill/screening-report/references/mandatory_sections.md)에 따라 입력·출력·역할·선정 이유·평가 결과·외삽 한계를 설명한다. 모델 개수나 예정 점수로 선정 이유를 대신하지 않는다.

## 검증된 추가 성과: BRAF 분할만 활용한 공식 REINVENT4 RNN 전이학습

이 절은 아래의 **전이학습 조건부 안내를 최신 성공 사실로 갱신**한다. [실제로 완료한 전이학습 실행](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47522862489).

- 모델: REINVENT4 공식 **같은 RNN 아키텍처**를 PubChem prior에서 BRAF V600E strict assay **train 분할(469 중 403개)만** 이용해 조정. 구체적으로 **pIC50≥7인 train 293개로 가중치를 학습**, 별도 validation14개는 검증용으로 제공(actual_tl_config.toml의 validation_smiles_file), held-out test45개는 학습·검증 모두 제외. **2 epochs, batch size32, seed42**. `experiment/results/reinvent4_tl_cpu/prior_and_tl_provenance.json`, `actual_tl_config.toml`, `BRAF_train_adapted_agent.model`(SHA256 `76377b3a89c3e5170af99cde7ca2468488fd1eff9826050f67264964f2cf3dad`).
- 학습 모델에서 **80개 요청 → 77개 SMILES 출력 → 실제 58개 고유한 적격 생성 구조 / 56 scaffold**. `generated_qc_candidates.csv`, `generation_qc_manifest.json`(상태 `REAL_REINVENT4_BRAF_TL_SAMPLING_AND_RDKit_QC`). 나머지 제외는 Ro5 위반18, acyclic1. 임의로 만든 생성물 없음.
- **전이학습 생성 58개에도 기존 BRAF GNN과 ESOL MLP를 실제 실행**. `experiment/results/reinvent4_tl_cpu/generated_GNN_MLP_predictions.csv`, `generated_prediction_manifest.json`(상태 `REAL_REINVENT4_BRAF_TL_GENERATED_GNN_MLP_EXPLORATORY_INFERENCE`). 예측 pIC50 범위 **7.278–9.023**, logS **−6.831–−2.336**. 실제 BRAF 억제 능력 증명 아님.
- 이는 **기본 RNN + 같은 RNN의 transfer-learning** 두 실험이지 *서로 다른 딥러닝 생성 아키텍처 두 개*가 아니다. 다만 단순 생성과 BRAF train-only 유도 생성으로 **화학공간 확장 방법을 비교**한 점을 가산점 맥락에서 명확하게 설명한다.
- 원본 REINVENT prior 기본 74개에는 GNN/MLP 외 **ADMET-AI v2.0.1×104열/결측0**도 실제 계산. TL 58개에는 현재 GNN/MLP까지만 수행했고 **ADMET·GNINA 또는 wet-lab은 실행하지 않았다**고 보고. 생성형 RL/CL도 하지 않았다. `REINVENT4`의 출처와 train-only split 증거를 원본 manifest에서 확인한다.


## 최신 검증 업데이트 — REINVENT4 실제 성공·생성물 후속 추론 (2026-12-05)

> 앞의 조건부 설명을 **최신 실제 성공 상태로 갱신한다**. REINVENT4는 현재 ‘실험 미진행’이 아니다.

- **실제 공식 모델:** `MolecularAI/REINVENT4` **v4.8** RNN pretrained PubChem prior `reinvent_pubchem.prior`, upstream git `80a8d21aefd9c0d3ec806377522effb30cfca12a`, prior SHA256 `fe8cd1678452ad292a8f93e97cb19a85959b729e17113e157180d5e69ae89ef3`. GitHub-hosted **CPU** 사용. [성공한 재현 실행](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47521866258).
- **실제 생성 출력:** 96개 요청 중 REINVENT4가 **91개 SMILES**를 출력했고, RDKit 유효성·중복·이력 겹침·Ro5·Murcko scaffold 제한 후 **74개 고유 화합물, 72개 scaffold**가 남았다. `experiment/results/reinvent4_cpu/{raw_reinvent4_samples.csv,generated_qc_candidates.csv,generation_qc_manifest.json,prior_provenance.json}`.
- **진짜 BRAF GNN 및 ESOL MLP 후속 예측:** 생성물 **74개** 전부 체크포인트 기반 추론 성공, 탐색적 pIC50 범위 **7.2845–10.4511**, logS **−6.8941–−1.4107**. [실행 성공](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47522086968), `experiment/results/reinvent4_cpu/generated_GNN_MLP_predictions.csv`.
- **중요한 해석:** 이것은 **RNN 기반 신규 구조의 비조건부 사전학습 샘플링 + 독립 예측 모델 적용**임. 생성물의 **실측 BRAF V600E 저해 효능, 표적 조건부 RL, GNINA 신규 도킹**을 했다는 뜻이 아니다. 새 구조 SMILES가 기존 BRAF 개발/측정 또는 1,200개 고정 라이브러리와 중복되지 않았다는 검증이지, 문헌·전 세계 화학공간 전체에서 미발견된 신물질이라는 의미도 아님.
- **모델 활용 계열 다양성 현재:** RF(고전 ML 기준), GCN(GNN), ESOL MLP, ADMET-AI pretrained property predictor, GNINA+CNN, **REINVENT4 RNN generator**. 독립적인 6개 기능/모델 구성요소가 존재하나, GNN·MLP·ADMET/GNINA 산출물을 모델 숫자나 학습 알고리즘 다양성으로 무제한 중복 집계하지 말 것.
- **재현성 강화:** 별도 GitHub Actions 새 CPU 환경에서 RF·GNN·MLP **재학습 실제 성공** (원본 대비 테스트 MAE 차이 약 0.000191, 0.000169, 0.000000044). [재학습 성공](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47522129116). 당시 제출 전 50개 검사는 과거 범위다. 현재 원본114·추가78·새 Mol2Mol 원본25개와 **최신 소스 준비91개**를 각각 검산했다([readiness manifest](../experiment/results/final_submission_precheck/READINESS_STATUS.json)). 이 수를 합쳐 독립 실험 횟수로 세지 않는다.
- BRAF 학습 분할만 사용하는 REINVENT4 **전이학습**은 별도 실험으로, **성공한 `generation_qc_manifest.json`을 확인했을 때만 TL 추가 성과로 주장**할 것. TL 여부와 관계없이 위 기본 생성 실험은 진짜 실행 성공이다.



> 교수님의 강의 `W13_기말프로젝트_실습_개선판2.pdf` **29쪽 배점: 모델 활용 다양성 30, 가독성 30, Skill 재현성 20, 추가 점수 20**. 아래는 *현재 실제 사용 증거*에 대한 설명이며 **예상 점수나 30점 만점을 보장하지 않는다**.

## 1. 실제 실행된 독립 모델 계열과 무엇을 검증했나

| 기능 | 실제 모델 / 알고리즘 | 계열 | 근거와 계산 상태 | 재현성·한계 |
|---|---|---|---|---|
| BRAF V600E IC50 기준 | scikit-learn RandomForest, Morgan 2048 bits/radius 2, 300 trees | **고전 머신러닝, 딥러닝 아님** | strict 469, scaffold-held-out test 45 MAE 0.831796, RMSE 0.995891, R² 0.344664 | `experiment/results/strict_v600e_rf/` 및 `colab/05_...` |
| BRAF V600E 활성 | PyTorch Geometric 2-layer GCNConv 64 channels, graph mean pooling | **그래프 신경망(GNN/GCN)** | 같은 테스트 45 MAE 0.840512, RMSE 1.067663, R² 0.246802. RF보다 나쁨 | `experiment/results/gnn_strict_v600e/`, `colab/06_...`; 469가 적고 assay heterogeneity 존재 |
| 용해도 | PyTorch 6→32→16→1 MLP, six RDKit descriptors | **완전연결 신경망(MLP)** | measured ESOL post-QC 1116 (train1020/validation60/test36); test MAE 0.872921 logS, R² 0.760617; BRAF 및 신규 1,200 logS는 *예측값* | `experiment/results/solubility_mlp/`, `colab/07_...`; ESOL→BRAF domain shift |
| 다중 물성 | ADMET-AI v2.0.1 pretrained property predictors | **외부 사전학습 ADMET 예측 시스템** | BRAF 469와 신규 1200에 실제 실행, 속성 104개 출력/결측 0 | **104개 독립 모델 아님**: 52 성질/분류·회귀 출력 + 52 DrugBank percentile. endpoint별 의미 다름 |
| 결합 평가 | GNINA v1.3.3, empirical docking search + CNN pose rescoring | **물리/경험적 점수 결합 + CNN 포즈 평가** | PDB7P3V chain B/5I4 과거 redocking top1 RMSD 0.407596 Å; 기존20후보100poses 및 새 Mol2Mol19유사체+2대조105poses | `experiment/results/gnina_redocking/`, `experiment/results/gnina_candidates_20/`; 점수는 실제 IC50·결합 ΔG가 아님 |

**현재 점검 가능한 핵심:** 서로 다른 목적에 단순 같은 GNN을 여러 번 호출한 것이 아니라 RF vs GNN **동일 45개 테스트 비교**, 별도 **MLP**, 외부 **다중 property 예측**, **GNINA CNN 포즈 검증**을 조합했음. GNN보다 RF가 조금 낫다는 부정적 결과도 그대로 제시해야 함.

## 2. REINVENT4: 실제 실행 증거로 생성 작업을 구분

REINVENT4는 **RNN 또는 Transformer 생성형 모델**의 독립 계열이며 화학 공간 확장을 위한 선택 사항. 실제 조건:
- 공식 `MolecularAI/REINVENT4` 소스, 특정 Git commit 및 **공식 pretrained prior 가중치 파일 해시** 고정.
- 기본 RNN prior sampling, BRAF train-only 전이학습 RNN sampling, 두 선별 구조를 직접 입력한 Mol2Mol 조건부 생성을 구분한다. `sampling`이라는 실행 모드만으로 전이학습 여부나 모델 아키텍처를 판정하지 않는다. 실제 checkpoint·설정·입력 manifest를 확인하고 SMILES 유효성·중복·scaffold·Ro5·이력 배제를 검증한다. 표적 맞춤 RL은 수행하지 않았다.
- **완료 판단:** `experiment/results/reinvent4_cpu/raw_reinvent4_samples.csv`, `generation_qc_manifest.json`에 실제 모형 출력과 체크포인트 해시가 존재하고 생성 valid 수 확인. 실패 로그만 있으면 **미실행/실패 기록이지 REINVENT 활용 성과가 아님**.
- 후속 계산은 집합별로 구분한다. prior74는 GNN·MLP·ADMET, TL58은 GNN·MLP, Mol2Mol20은 GNN·MLP·ADMET을 완료했다. Mol2Mol 도킹은 입력20유사체+2대조 중19유사체+2대조 성공·1준비실패다. 성공한 계산을 생성 집합 전체의 약효·안전성 검증으로 확대하지 않는다.

## 3. 계산 자원 제약을 이용해 합리적으로 도구 선정

개인 **Windows RAM 16 GB** 환경에서 Docker GNINA 이미지(강의자료 16쪽 약 22 GB)와 CUDA 스택을 강제하지 않았음. 실험별 적절한 수행 위치:
- 저부하 ChEMBL 처리·RDKit Ro5/scaffold·RF·MLP·그림·Skill 검산 → 호스팅 GitHub Actions CPU 또는 일반 노트북 CPU.
- GNN 학습 → Colab 또는 호스팅 CPU(중간 규모), 모델 체크포인트·seed 기록.
- GNINA → Colab 호스팅 GPU에서 공식 Linux 실행파일, 레퍼런스 5I4 redocking 검증 후 20개 후보 소규모 단계별 도킹. 로컬 Docker 불필요.
- 외부 ADMET-AI → GitHub Actions CPU 원격 실행, 15배치/원본 지표.
- 생성형 REINVENT4 → 공식 checkpoint 제공 여부·설치 제약 확인 후 GitHub 호스팅 CPU에서 **작게 사전시험**. GPU 미사용의 시간 한계를 숫자와 함께 기록.

**점수 작성 원칙:** 모델 다양성은 모델 수를 부풀리는 것이 아니라 **아키텍처, 학습 데이터, 역할, 계산 자원, 출력 해석과 검증 실패**를 모두 기록해 평가한다. 신약 저해 효과·임상성능을 결론내지 않는다.

## 4. 기존 과제·검증 결과와의 연결

- 교수 강의: `W13_기말프로젝트_실습_개선판2.pdf` 페이지 13(모델 입력·출력·판정), 14(ESOL MLP scaffold 분할 및 MAE), 17(리간드/수용체·redocking), 18(GNINA 두 점수), 19(성공+실패 ID), 28(보고서 새 Solar 세션 재생 시험), 29(배점·네 종류의 증거).
- 원본 6개 ZIP GitHub 보존, 82개 파일 114개 검사 PASS; GNINA 최종 ZIP 원본과 98개 파일 GitHub 보존, 20/20 후보·100 poses 검사; 추가 pre-Solar 원본+결과 검증 78개 PASS. 이것은 모델 **전체 재학습** 또는 새 Solar 보고서 생성 성공을 의미하지 않음.
- 최종 비교대상은 탐색적 `CHEMBL7312`(물성·ADMET 상대 균형)와 `CHEMBL266979`(도킹/포즈 양호). GNN 예측 외삽과 낮은 기존 BRAF 케미컬 유사성을 반드시 기재.

## 공식 참고
- https://github.com/MolecularAI/REINVENT4
- https://github.com/MolecularAI/REINVENT4/blob/main/contrib/reinvent-doc/tutorials/sampling.md
- https://github.com/gnina/gnina
- https://admet.ai.greenstonebio.com/
