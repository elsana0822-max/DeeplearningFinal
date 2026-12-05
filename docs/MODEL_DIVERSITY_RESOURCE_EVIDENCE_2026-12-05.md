# 모델 활용 다양성 30점 — 실제 사용 모델 및 계산 자원 선택 근거 (2026-12-05)

> 교수님의 강의 `W13_기말프로젝트_실습_개선판2.pdf` **29쪽 배점: 모델 활용 다양성 30, 가독성 30, Skill 재현성 20, 추가 점수 20**. 아래는 *현재 실제 사용 증거*에 대한 설명이며 **예상 점수나 30점 만점을 보장하지 않는다**.

## 1. 실제 실행된 독립 모델 계열과 무엇을 검증했나

| 기능 | 실제 모델 / 알고리즘 | 계열 | 근거와 계산 상태 | 재현성·한계 |
|---|---|---|---|---|
| BRAF V600E IC50 기준 | scikit-learn RandomForest, Morgan 2048 bits/radius 2, 300 trees | **고전 머신러닝, 딥러닝 아님** | strict 469, scaffold-held-out test 45 MAE 0.831796, RMSE 0.995891, R² 0.344664 | `experiment/results/strict_v600e_rf/` 및 `colab/05_...` |
| BRAF V600E 활성 | PyTorch Geometric 2-layer GCNConv 64 channels, graph mean pooling | **그래프 신경망(GNN/GCN)** | 같은 테스트 45 MAE 0.840512, RMSE 1.067663, R² 0.246802. RF보다 나쁨 | `experiment/results/gnn_strict_v600e/`, `colab/06_...`; 469가 적고 assay heterogeneity 존재 |
| 용해도 | PyTorch 6→32→16→1 MLP, six RDKit descriptors | **완전연결 신경망(MLP)** | measured ESOL post-QC 1116; test MAE 0.872921 logS, R² 0.760617; BRAF 및 신규 1,200 logS는 *예측값* | `experiment/results/solubility_mlp/`, `colab/07_...`; ESOL→BRAF domain shift |
| 다중 물성 | ADMET-AI v2.0.1 pretrained property predictors | **외부 사전학습 ADMET 예측 시스템** | BRAF 469와 신규 1200에 실제 실행, 속성 104개 출력/결측 0 | **104개 독립 모델 아님**: 52 성질/분류·회귀 출력 + 52 DrugBank percentile. endpoint별 의미 다름 |
| 결합 평가 | GNINA v1.3.3, empirical docking search + CNN pose rescoring | **물리/경험적 점수 결합 + CNN 포즈 평가** | PDB7P3V chain B/5I4 redocking top1 RMSD 0.407596 Å; 신규 20/20 후보 100 poses | `experiment/results/gnina_redocking/`, `experiment/results/gnina_candidates_20/`; 점수는 실제 IC50·결합 ΔG가 아님 |

**현재 점검 가능한 핵심:** 서로 다른 목적에 단순 같은 GNN을 여러 번 호출한 것이 아니라 RF vs GNN **동일 45개 테스트 비교**, 별도 **MLP**, 외부 **다중 property 예측**, **GNINA CNN 포즈 검증**을 조합했음. GNN보다 RF가 조금 낫다는 부정적 결과도 그대로 제시해야 함.

## 2. REINVENT4: 성공한 실행일 때만 계열 추가

REINVENT4는 **RNN 또는 Transformer 생성형 모델**의 독립 계열이며 화학 공간 확장을 위한 선택 사항. 실제 조건:
- 공식 `MolecularAI/REINVENT4` 소스, 특정 Git commit 및 **공식 pretrained prior 가중치 파일 해시** 고정.
- 실행 모드 `sampling`이면 **RNN prior 기반 신물질 SMILES 생성**일 뿐, BRAF 타겟 맞춤 RL/finetuning이 아니다. SMILES 유효성·중복·scaffold·Ro5·실측 이력 배제를 검증해야 한다.
- **완료 판단:** `experiment/results/reinvent4_cpu/raw_reinvent4_samples.csv`, `generation_qc_manifest.json`에 실제 모형 출력과 체크포인트 해시가 존재하고 생성 valid 수 확인. 실패 로그만 있으면 **미실행/실패 기록이지 REINVENT 활용 성과가 아님**.
- 모델이 생성한 구조에 GNN/MLP/ADMET/GNINA를 적용하지 않았다면 'REINVENT 생성물의 활성/도킹 평가까지 끝남'으로 표현하지 않는다.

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
