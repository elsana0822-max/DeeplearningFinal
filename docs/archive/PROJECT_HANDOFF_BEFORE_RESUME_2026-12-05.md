# 보존된 과거 문서 — 현재 상태 판단에는 사용하지 않음

GitHub의 d99d05a 커밋까지 반영한 수정 전 전문이다. 최신 상태는 `docs/RESUME_CHECKPOINT_2026-12-05.md` 및 각 성공 매니페스트를 따른다.

---

# DeeplearningFinal | 딥러닝 기말 프로젝트 최신 통합 인수인계서


**최신 재검산(2026-12-05):** `47530764455`번 GitHub Actions의 `final_submission_preflight.py`에서 **71개/71개 통과**, ChEMBL API 편의표본 규칙·선별 리드 2개 출발 Mol2Mol(20개 유사체)·새 유사체 GNN/MLP/ADMET(104특성·결측0)까지 검사. 이 검증은 **Solar Pro4 최종 보고서 작성·새 Solar 세션 재생 시험을 대신하지 않음**. https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47530764455

## 2026-12-05 study-method clarification: actual first-3000 ChEMBL and direct-two-lead Mol2Mol

This update overrides inaccurate older shorthand elsewhere in this handoff.

**ChEMBL sampling:** Source `src/build_candidate_library.py` used six **contiguous** `molecule.json` API offsets `0,500,1000,1500,2000,2500`, page size500, no random sampling/no `order_by`—a resource-bounded **convenience subset**, not representative of 2,921,148 ChEMBL molecules. Exact exclusion counts (non-small47, structure invalid134, BRAF-record overlaps6, Ro5 violations>1=243, no Murcko scaffold29) produce 2541 eligible; sorting by (Ro5 violations, CHEMBL ID) and max2/scaffold then limits to 1200 / 912 scaffolds. The 3,000 upper limit came from API/CPU/memory/docking resource constraints, not a professor requirement; explicitly report bias. Source and ready-to-paste Korean text: `docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md`.

**REINVENT:** Initial pretrained RNN prior generation (74) and BRAF train-only RNN TL generation (58) **did not take the two final selected molecules as direct seed structures**. To correct this scientific gap, official v4.8 **Mol2Mol conditional generator** was actually run with CHEMBL7312 and CHEMBL266979 as seed SMILES (48 requested each, actual 80 model rows), with a pinned Zenodo prior (SHA256 `3bdf03adb4e77f21a1d344adcb8b2e18f06004cf9b9f276e412c5a7c4468ea31`). RDKit/Morgan similarity 0.35<=sim<1, Ro5<=1, scaffold max2, and project historical structure exclusion leaves **20 actual novel-within-project analogues, 14 scaffolds; origin split 13 and 7**. Total **152 distinct generated structures** across three generation experiments, but do not claim 152 verified BRAF hits or 152 docked structures. Real source `experiment/results/reinvent4_lead_mol2mol/`, report explanation `docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md`.

**GitHub ZIP scope:** GitHub contains a public/share handoff ZIP under `handoff/BRAF_V600E_2026-12-05_GitHub_인수인계_표본근거_보완.zip`, excluding the user's course lecture PDF. A separate complete downloadable ZIP retains the PDF. GitHub stores full experiment originals and latest docs separately; do not claim the private ZIP is the same binary.

**Current readiness caveat:** 114 + 78 + 61 source/model integrity checks previously PASS. New Mol2Mol branch is a new scientifically distinct extension and the report must confirm its actual manifest, downstream predictions if succeeded, and explicitly note missing GNINA data for new analogues. Solar-authored final report and fresh Solar session replay are still not executed.

---


**최종 pre-Solar 검산 71/71 통과 (2026-12-05):** 새 GitHub Actions checkout에서 원본 모델·원본 도킹 SDF·ID·예측 지표·REINVENT4 공식 RNN prior 및 BRAF train-only TL checkpoint·생성 물질 74/58개 모델 예측·ADMET 생성74개·실제 그림을 검산했으며, `experiment/results/final_submission_precheck/READINESS_STATUS.json`의 `status`는 `READY_FOR_SOLAR_SOURCE_EVIDENCE_NOT_FINAL_SUBMISSION`, `tests=passed=71`. **유일한 현재 경고는 Solar Pro4 최종 보고서 미생성**이다. 다만 이 검산은 새 환경에서 모든 GNINA 후보를 새로 도킹했다는 증거는 아니며, Solar 새 세션 재생 시험도 아직 미실시다. [성공한 실행](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47523414559).


## 12월 5일 최종 추가 성과 — REINVENT4 BRAF train-only TL 성공

> 인수인계서의 과거 "TL 실행 중/조건부"는 **이후 실제 성공으로 갱신**됨.

- 공식 REINVENT4 v4.8 pretrained RNN PubChem prior 기본 생성 실제 **91 raw → 74 qualified** (72 scaffold); 기존 BRAF 측정/strict469/ChEMBL독립1200 구조 중복 검사.
- 공식 RNN **BRAF V600E strict train-only 전이학습** 실제 완료: pIC50≥7 기준 train **293**개로 2 epochs, validation **14**개, test **45**개 완전 분리. 실제 저장된 fine-tuned checkpoint `experiment/results/reinvent4_tl_cpu/BRAF_train_adapted_agent.model` SHA256 `76377b3a89c3e5170af99cde7ca2468488fd1eff9826050f67264964f2cf3dad`. 성공한 GitHub Actions `47522862489`.
- 적응 RNN 실제 생성 **77개 SMILES → RDKit/Ro5/novelty/scaffold 검산 후 58개·56 Murcko scaffold**. `experiment/results/reinvent4_tl_cpu/{generation_qc_manifest.json,generated_qc_candidates.csv}`. 이 58개에 기존 GNN·ESOL MLP를 실제 실행한 `generated_GNN_MLP_predictions.csv`, `generated_prediction_manifest.json`, pIC50 예측 **7.278–9.023** / logS **−6.831–−2.336**. **예측값만** 있으며 새 생성물 실측 IC50·GNINA는 없음.
- 사전학습 RNN과 BRAF TL RNN은 **같은 모델 계열의 두 실험**이지 별도의 두 아키텍처가 아님. 다만 *비조건부 화학공간 확대*와 *BRAF 데이터 중심 전이학습*을 모두 수행한 실제 추가 실험.
- 원래 prior 생성 74개의 ADMET-AI v2.0.1 104열 출력(결측0)과 3장 RDKit·Matplotlib 증거 그림도 GitHub 보존 완료. 총 기초 분석의 model family 다양성: RF, GCN GNN, ESOL MLP, ADMET-AI, GNINA CNN, REINVENT4 생성형 RNN (동일한 family의 여러 작업을 중복 개수로 세지 않음).
- **남은 사용자 필수:** OpenCode+Solar Pro4로 `skill/screening-report/SKILL.md` 읽힌 최종 `report/final.docx` 생성, 11pt/20쪽 이하 확인, 새 clone과 새 Solar 세션에서 다시 생성해 후보 ID·계산 증거 재확인. 참조 `report/SOLAR_PRO4_EXECUTION_GUIDE.md`. 새로운 모든 모델 재훈련/모든 생성물 도킹을 수행했다고 과장 금지.


## 12월 5일 최종 제출 전 보강 업데이트 — REINVENT4 및 재학습

> 이 절은 앞부분에 있는 *당일 이전 시점*의 미진행 설명보다 우선하는 최신 검증 정보다. 단, 전체 연구의 모델 평가 한계·계산 실패 이력은 삭제하지 않는다.

1. **새 GitHub 체크아웃 source 검증 성공:** 기존 6개 실험 ZIP에서 원본 82개 파일 복원·114개 검증 통과 + 최종 GNINA ZIP에서 원본 98개 구조·로그 검증 + pre-Solar 추가 78개 검증 통과. `experiment/results/pre_solar_validation/pre_solar_validation.json`, [실제 성공한 workflow](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47520567951).
2. **RF·GCN GNN·ESOL MLP 모델을 새 원격 CPU 환경에서 실제 재학습 완료:** `experiment/results/fresh_model_training_replay/fresh_training_replay_manifest.json`, [성공한 GitHub Actions](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47522129116). 테스트 MAE 원본/재실행 차이 RF `0.831796→0.831605`, GNN `0.840512→0.840681`, MLP `0.872921→0.872921`; 정확한 패키지 버전과 seed는 manifest. 기존 결과를 새 결과로 덮어쓰지 않음. 모든 ADMET·GNINA를 새 학습부터 100% 다시 돌렸다는 뜻은 아님.
3. **REINVENT4 생성형 RNN(새 모델 계열) 실제 실행:** 공식 v4.8, 사전학습 PubChem prior SHA256 고정, GitHub Actions CPU에서 96개 생성 요청/91개 모델 출력, RDKit SMILES·Ro5·scaffold·BRAF historical/기존1,200 중복 검사 후 **74개 고유 생성 구조/72 scaffold**. `experiment/results/reinvent4_cpu/{raw_reinvent4_samples.csv,generated_qc_candidates.csv,generation_qc_manifest.json,prior_provenance.json}`, [성공 실행](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47521866258). 비조건부 sampling이며 **REINVENT RL·BRAF 검증된 활성 신물질**을 뜻하지 않음.
4. **생성 74개 후속 모델 평가도 실제 계산:** 원래 GNN+ESOL MLP 체크포인트를 새 분자에 적용한 `generated_GNN_MLP_predictions.csv` 및 `generated_prediction_manifest.json` [성공](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47522086968). ADMET-AI v2.0.1 **74분자×104 출력열/결측0** `generated_GNN_MLP_ADMET_predictions.csv`, `generated_ADMET_manifest.json` [성공](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47522603813). 이 생성 분자들에 **신규 GNINA 도킹은 아직 수행하지 않음**.
5. **그림 및 서류:** `experiment/results/reinvent4_cpu/figures/`에 실제 생성·예측값 기반 Matplotlib 그래프와 RDKit 2D 구조 그림 및 SHA provenance 저장. `docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md`에서 모델 다양성 30점과 자원제약 설명. `report/SOLAR_PRO4_EXECUTION_GUIDE.md`에 교수님 OpenCode/Solar Pro4 작성·새 세션 재생 지침.
6. **출처 기반 최종 제출 전 검산:** `scripts/final_submission_preflight.py` 및 `.github/workflows/final_pre_solar_submission_audit.yml`로 **기존 50개 항목 통과**([검증](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47522491391)). 이후 추가된 ADMET 생성 결과/그림도 검증 항목으로 확장한 상태; 이 새 버전 검증은 후속 실제 성공 기록을 따로 확인해야 함.
7. **REINVENT4 BRAF train-only 전이학습은 별도 가산점 확장:** `src/reinvent4_tl_cpu.py`, `.github/workflows/reinvent4_braf_tl_cpu.yml` 실제 실행 중. `experiment/results/reinvent4_tl_cpu/generation_qc_manifest.json`의 성공 상태가 존재하고 SHA/SMILES가 검증될 때만 'TL 완료'로 보고할 것. 시도 실패와 GitHub push 충돌은 성공과 구분. 사전학습 RNN 91/74 성과는 이 별도 TL의 성공 여부와 무관하게 검증됨.

**남은 필수 사용자 단계:** 실제 **Solar Pro4**에서 `skill/screening-report/SKILL.md`를 읽고 `report/final.docx`(본문11pt, 20쪽이하) 생성 및 새 빈 clone과 **새 Solar 세션**에서 재생 확인. 현재 어떤 GitHub source test도 Solar의 보고서 실제 생성/재생까지 대체하지 않음. REINVENT generated 74 분자는 기존 shortlist CHEMBL7312/CHEMBL266979와 별도 확장 세트이며, 실측 BRAF 억제 효능을 주장하지 않음.



### 2026-12-05 추가 검증 완료 — ZIP 원본·98개 SDF/로그·신선한 체크아웃

기존 이 문서의 초판에서는 GNINA 원본 ZIP·SDF GitHub 보존과 새 환경 검사가 **미완료**였으나, 같은 날 다음 작업이 실제로 완료되어 아래 표 및 P0 항목을 갱신함.

- 원본 `experiment/original_run_zips/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip` (145,849 bytes, SHA256 `4efab4bffc2ccc3d29329c2c14ae7042e7273e7575dbfe1fd333ba54dc87d2a0`) GitHub에 원본 바이트대로 커밋.
- 원본 98개 파일을 `experiment/results/gnina_candidates_20/final_original/`에 무손실 보관. 20개 도킹 SDF × 5 포즈 = 100개 점수 및 수용체/입력 리간드/로그 검증. `scripts/restore_gnina_final.py`로 재검산 가능.
- 원본 metric JSON 3개는 같은 의미의 재서식본 대신 원본 ZIP과 *바이트 동일한* 파일로 복구. 실험 성능 수치 변경 없음.
- GitHub Actions **fresh checkout** `47520567951` 성공: 기존 원본 **114개 검사 통과**, 추가 `pre_solar_preflight.py` **78개 검사 통과**, 실패 0. [원본 복원 매니페스트](../experiment/results/gnina_candidates_20/final_original/RESTORATION_MANIFEST.json), [검증 결과](../experiment/results/pre_solar_validation/pre_solar_validation.json).
- **검사의 한계:** 원본의 재생·무결성 및 계산 결과의 교차 검산이지, 신규 GNN/MLP/ADMET 학습부터 GNINA 전체 재도킹까지 다시 수행했다는 뜻이 아님. Solar Pro4 최종 보고서·새 Solar 세션 재생 시험은 아직 미실시.



**작성 기준:** 2026-12-05 (한국시간)  
**갱신 대상:** 기존 `PROJECT_HANDOFF_2026-12-02.md`를 토대로 12월 4~5일의 작업과 실측된 실행 결과를 반영한 통합 대체본  
**GitHub:** https://github.com/elsana0822-max/DeeplearningFinal (`main`)  
**프로젝트:** BRAF V600E 변이 양성 흑색종의 다중 모델 기반 virtual screening / 계산 기반 후속 검토 화합물 선정  
**문서 사용법:** 다른 AI·팀원·교수가 이 문서를 **먼저 읽고**, GitHub와 첨부 원본 ZIP의 해시·CSV·SDF를 확인하여 이어서 작업한다. 이전에 끝난 계산을 불필요하게 반복하지 않고, 아직 실행하지 않은 내용을 수행한 것처럼 쓰지 않는다.

> **2026-12-05 현재 핵심 상태:** 연구용 ChEMBL 데이터 정제, RF·GNN 활성 예측, ESOL MLP 용해도 예측, ADMET-AI, GNINA 7P3V/5I4 기준 리간드 재도킹, *독립 ChEMBL 입력* 1,200개에 대한 GNN·MLP·ADMET 예측, 선정 20개 화합물의 GNINA 도킹 **20/20 성공(100 pose)**, CPU 기반 다중 모델 비교 및 **우선 후속 검토 2개(CHEMBL7312·CHEMBL266979)**까지 **실제 완료**. 이것은 **실험적으로 입증된 BRAF 저해 신약 발굴 완료**가 아니다. 원본 도킹 3D 바이너리의 GitHub 완전 보존, 전면적인 fresh clone 재현성 실험, 선택적 REINVENT, **Solar Pro4의 최종 보고서 생성**은 아직 완료되지 않았다.

---

## 0. 새 담당자용 1분 요약·중요 주의사항

1. **같은 프로젝트를 계속 이어 온 것이다.** 이전 실험은 버린 게 아니라 후속 스크리닝 모델로 재사용했다. GitHub 저장소는 `elsana0822-max/DeeplearningFinal` 하나다.
2. **검증된 숫자와 임시 추론을 분리한다.** 측정 IC50/pIC50 학습 라벨과 신규 분자에 대한 예측 pIC50, ESOL 실측 logS와 신규 분자 예측 logS, GNINA 계산 도킹 score와 실제 결합 친화도/효능/독성은 서로 다르다.
3. **두 화합물은 확정 신약이 아니다.** `CHEMBL7312`, `CHEMBL266979`는 현 모델의 상충된 예측을 비교했을 때 *우선적으로 추가 검토할 후보* 두 개다. 사람에게 투여할 후보, 실험 검증된 저해제, 최종 승인 약물이 아니다.
4. **과거 실패가 현재 실패를 뜻하지 않는다.** GNINA 재도킹 초반 CUDA 문제와 후보 7개 RDKit 3D 최적화 실패는 원본 실패 기록을 남기고 이후 별도 실행으로 해결됐다. Github Actions 알림의 빨간 X 3개 역시 초기 실패 실행이며 후속 성공 실행이 있다.
5. **선정 기준은 탐색적이다.** 7개의 컷오프는 결과를 투명하게 비교하려는 *사후 정리된 분석 규칙*이며, 실험 전에 사전등록한 임상적 기준이나 검증된 최적 cutoff가 아니다. 임계값의 민감도 분석까지 보고해야 한다.
6. **재현성의 남은 공백을 숨기지 않는다.** GitHub에는 완료한 원래 여섯 실험 ZIP, 결과 CSV/요약, 재현 스크립트, 신규 스크리닝 결과가 있다. 신규 **GNINA `FinalAfterRetry.zip`의 전체 바이너리 및 그 안의 SDF·로그 원본 98개도 현재 GitHub에 커밋·검산되었다.** 원본 ZIP SHA256과 20×5 도킹 자세가 일치한다. `report/`에는 최종 보고서가 없다.
7. **사용자 장비 제약:** Windows 노트북 16GB RAM. 로컬 Docker/GNINA/CUDA/REINVENT 대형 설치 지양. 대형 작업은 **Colab 호스팅 런타임**(사용자 직접 실행)에서, 비교·RDKit·그림·검산은 **GitHub Actions CPU 또는 노트북 CPU**에서 한다. ChatGPT에 Google Drive 연결을 요구하지 않는다.

## 1. 교수님 과제 요건과 최종 제출 기준

### 1-1. 과제 맥락

기준 강의자료: `W13_기말프로젝트_실습_개선판2.pdf` (29쪽; 사용자가 이전에 제공함). 모델 개발과 Virtual Screening에서 실제 근거를 확보하고 AI Skill로 보고서 생성을 자동화하는 기말 프로젝트다.

| 평가 항목 | 배점 | 대응 전략과 현재 작업 |
|---|---:|---|
| 모델 활용 다양성 | 30 | RF(비딥러닝 기준선), GCN GNN, ESOL MLP, 사전학습 ADMET-AI, GNINA/CNN rescoring을 각기 다른 역할에 실제 사용 |
| 보고서 가독성·Matplotlib 그림 | 30 | 엄격 데이터 funnel, RF 대 GNN, ESOL 분포 차이, GNINA 재도킹·후보 도킹·최종 두 화합물 구조 그림 제작; **최종 보고서 작성은 미진행** |
| Skill 재현성 | 20 | `skill/screening-report/SKILL.md`, 실제 CSV·체크포인트·로그·해시, 실행 노트북과 GitHub Actions; **fresh clone 전체 재실행 아직 미검증** |
| 추가 항목 | 20 | BRAF V600E 타겟·PDB 근거, scaffold 다양성, 1,200개 별도 스크리닝 입력, concise report; REINVENT는 **선택적 미수행** |

**필수 디렉터리:** `experiment/`(원자료/실제 계산/그림/실패 내역), `skill/`(AI 작성 지침+재현 경로), `report/`(최종 DOCX/PDF). **최종 제출 보고서 본문 11pt, 20쪽 이하.** 보고서를 최종적으로 쓰는 모델은 **Solar Pro4**, 다른 모델은 코드 작성·실험·Skill 보완까지 사용할 수 있다. 교수는 GitHub와 Skill로 실험·보고서를 재현할 계획이다. **이 인수인계서는 제출용 최종 보고서가 아니다.**

### 1-2. 연구 목표를 어떻게 기술할 것인가

**연구 질문:** 엄격하게 정제한 BRAF V600E 저해 활성 데이터로 훈련한 그래프 모델을 외부 분자 공간에 적용하고, 용해도·ADMET·도킹을 교차 참고하면 후속 검토할 화합물을 어떻게 좁힐 수 있는가? **답의 범위:** in-silico 근거 기반 탐색과 모델 비교까지. 실제 효능·안전성·선택성 확증까지는 다루지 않았다.

## 2. 최신 완료 상태 — 단계별 표

| 순서 | 실제 작업 | 현재 상태 | 남아 있는 핵심 확인 |
|---|---|---|---|
| 1 | 질환/단백질/PDB 근거 검토 | 완료 | assay 설명·구조 아티팩트의 과학적 한계 보고 |
| 2 | ChEMBL37 BRAF V600E 엄격 데이터 정제 | **완료**, 469 구조 | assay `unknown origin` / 중복·선택 편향 검토 |
| 3 | RF 기준선과 GCN GNN 활성 회귀 | **실행 및 결과 확인 완료** | 단일 scaffold 분할, GNN 과소적합·외삽 불확실성 |
| 4 | ESOL MLP 로그 용해도, ADMET-AI | **완료** | ESOL→BRAF domain shift, ADMET endpoint 의미 |
| 5 | GNINA 7P3V/5I4 참조 리간드 재도킹 | **성공**, top1 RMSD 0.407596 Å | 초기 Colab 실행 오류의 정확한 환경 원인은 미상 |
| 6 | 별도 ChEMBL 분자 라이브러리 구성 | **완료**, 1,200 구조/912 scaffold | 첫 3,000 API 샘플의 편향·화학공간 제한 |
| 7 | 별도 1,200개 GNN·MLP·ADMET-AI 예측 | **완료** | 구조 외삽과 점수 해석에 대한 주의 |
| 8 | 독립 20개 GNINA 후보 도킹 | **20/20 성공**, 100 pose | 입체화학·protonation·원본 3D 파일 보존 |
| 9 | 후보 통합 비교·구조 접촉 분석 | **실행 완료**, 우선 검토 2개 | 선정 기준은 탐색적, 실험 검증 없음 |
| 10 | Matplotlib/RDKit 비교 시각화 및 Skill 갱신 | **완료된 부분 반영** | 최종 그림·각주·원자료 링크 종합 점검 |
| 11 | GNINA 최종 ZIP의 GitHub 완전 보관 | **완료·검산** | FinalAfterRetry ZIP SHA256 고정, 원본 98개와 도킹 SDF 20개 GitHub 저장 |
| 12 | 새 GitHub checkout 원본·결과 재현 검사 | **완료(범위 제한)** | 원본 114개 + 추가 78개 검사 통과. 모델 전체 재학습·GNINA 재실행은 별도 미검증 |
| 13 | REINVENT 분자 생성/확장 | **선택/미진행** | 가능하면 유효성/novelty 및 동일 파이프라인 평가 |
| 14 | Solar Pro4 최종 보고서·제출 파일 | **미진행** | 11pt/20쪽 이하, Skill 읽혀 생성 및 검산 |

**12/2 문서와의 중요한 차이:** 12/2에는 GNINA 재도킹이 실패 단계였고 독립 라이브러리·후보 도킹·후보 선정이 없었다. 현재는 모두 **실제 후속 실행 결과가 있다**. 따라서 이전 `PROJECT_HANDOFF_2026-12-02.md`의 'GNINA 실패/후보 없음' 문장은 **당시 상태에만 해당**하며 본 문서가 최신이다.

## 3. 단백질·구조·실험 데이터의 정확한 정의

- **질환:** BRAF V600E 변이 양성 흑색종, MAPK 경로 BRAF kinase.
- **사람 타겟:** UniProt **P15056**, ChEMBL **CHEMBL5145**. 이 ChEMBL ID는 일반 **BRAF 부모 타겟**이다. 이 ID의 전체 IC50를 모두 V600E 실험값으로 취급하지 않는다.
- **구조:** **PDB 7P3V**, X-ray **2.37 Å**, mutant V600E, receptor chain **B**. 공결정 리간드 **5I4**, author chain B residue **801**로 기준 포켓과 재도킹을 구성한다.
- **참고 PDB 3IDP:** V600E 변이 구조로 WT 대조가 **아니다**. 무심코 WT로 표기하지 않는다.
- **구조·실험 제한:** 구조의 일부 잔기 미관측/chain 매핑, assay construct 및 mutant 표기, 결합 포켓 전처리, 프로톤화와 유연성 등을 완전히 무시하면 안 된다.

### 3-1. 엄격 ChEMBL37 필터 (2026-12-02에 완료)

1. **CHEMBL5145 전체 activity 25,898행** 중 `standard_type=IC50` **11,017행**을 추출.
2. 사람 BRAF P15056 및 명시적으로 구조화된 **V600E 변이** evidence를 확인. 변이 미기재를 WT로 간주하지 않음.
3. Binding assay `assay_type=B`, target confidence **9**, single protein(`BAO`) 형식만 포함. 세포/기능 분석과 구분.
4. IC50의 수치 품질: 유효 양수, `standard_relation = '='`, `standard_flag=1`, nM, validity comment 및 `potential_duplicate` 문제 제외. `<`, `>` 등 censored 값은 회귀 라벨에서 제외.
5. RDKit 유효·단일 fragment·SMILES/ChEMBL ID를 확인. 동일 assay 중복은 정리하고 assay 사이 결과는 근거 없이 섞지 않음.
6. pIC50 변환: **pIC50 = 9 − log10(IC50[nM])**. 엄격 자료 **499 measurement rows**, **472 distinct structures**, **74 assays / 57 문헌**. Assay-level 집계 **490 group**. assay 간 pIC50 중앙값 차이가 1 log를 초과한 구조 **3개 제외**, 최종 **469개 구조 / 188 Murcko scaffolds**.
7. **scaffold-disjoint 분할 train/validation/test = 403/21/45 구조**, train-val-test scaffold 누수 없음.

| 확인용 주요 filter stage | 잔존 행 수 |
|---|---:|
| CHEMBL5145 전체 활성 | 25,898 |
| IC50 endpoint | 11,017 |
| Binding assay B | 10,930 |
| Confidence 9 직접 단일 타겟 | 5,215 |
| Single-protein format | 2,340 |
| relation `=` | 1,602 |
| quality 주석 제거 | 1,598 |
| ChEMBL potential duplicate 제외 | 1,280 |
| 유효 RDKit 단일 구조 | 1,268 |
| 구조화 V600E evidence만 | **499** |

**데이터셋 혼동 금지:** 앞선 넓은 BRAF 예비 필터의 **3,528행/2,755개 화합물**과 위 엄격 데이터는 별개. RF·GNN의 기준은 **엄격한 469개**. 엄격 499행 중 **343행** assay description에 `unknown origin`이 포함되어 있어 구조·실험 단백질 출처 검토가 남아 있다. 모델 결과 품질 검증이 이 과학적 데이터 불확실성의 해결을 의미하지는 않는다.

## 4. 이미 학습·예측한 모델 — 구조, 조건, 실측 결과

### 4-1. 공통 원칙

모델 학습은 실제 파일이 있는 Colab/원격 환경에서 수행됐고, 이후 실행 결과 ZIP을 사용자가 내려받아 제공했다. RF와 GNN은 동일한 **469개**와 같은 scaffold holdout 테스트 **45개**에서 비교한다. ESOL MLP test **36개**는 *다른 데이터셋·다른 수치 단위*라 RF/GNN MAE와 직접 비교하지 않는다.

| 모델·노트북 | 실제 알고리즘·입력 | 테스트 지표/결과 | 정확한 한계 |
|---|---|---|---|
| **RF**, `colab/05_codex_strict_rf_baseline.ipynb` | RandomForestRegressor 300 trees, Morgan radius 2/2,048bit, 469개, seed42 | pIC50 MAE **0.831796**, RMSE **0.995891**, R² **0.344664** | **비딥러닝** 비교 기준 |
| **GCN GNN**, `colab/06_strict_gnn_vs_rf.ipynb` | 2 GCNConv, hidden64, 7 atom features, mean pooling, batch32, Adam 0.001, 50 epoch(best50), seed42 | pIC50 MAE **0.840512**, RMSE **1.067663**, R² **0.246802** | RF보다 test MAE **0.008716 더 큼**, 외삽·과소적합 우려 |
| **ESOL MLP**, `colab/07_esol_solubility_mlp.ipynb` | ESOL 실측 1,128→QC 1,116 구조, 1,020/60/36 scaffold split, RDKit 6 특성, MLP 6→32→16→1, best epoch11 | **ESOL 실측 test** logS MAE **0.872921**, RMSE **1.078115**, R² **0.760617** | BRAF 화합물 logS는 실제 실측값 **아님** |
| **ADMET-AI 2.0.1**, `colab/08_admet_ai.ipynb` | BRAF 개발 세트 469 SMILES, 배치15개, 결과 104 속성 | 469/469 예측, 결측 **0** | 104열 ≠ 딥러닝 모델 104개; 대략 52 endpoint + 52 DrugBank percentile |

추가 모델 설정은 원본 ZIP의 `metrics.json`, `run_manifest.json`, 체크포인트와 GitHub 노트북을 우선한다. RF train/val MAE **0.416270/0.706882**, GNN train/val MAE **0.804218/0.913549**. GNN은 RF보다 더 우수하다고 주장하지 않는다. ESOL 1,116개와 BRAF 469개의 분자량 중앙값 약 **182 vs 493 Da** 차이, 동일 SMILES 0개 등 **domain shift**가 커서 MLP 예측을 절대 배제 cutoff로 쓰지 않는다.

**이전 469 구조에 대한 MLP logS 분포:** 예측 중앙값 약 −5.903; `logS ≥ −4` 예측 4/469개만 해당. 그러나 **465개를 MLP 하나로 무조건 탈락시키지 않았다**. ADMET-AI에서도 class probability·회귀 결과·DrugBank percentiles를 단순 합산하지 않았다.

### 4-2. 기준 리간드 GNINA 재도킹 (12/4 성공)

- 출처: **7P3V chain B / 5I4 auth B:801**, GNINA **v1.3.3**, Linux 자산 `gnina.cuda12.8.static`, seed42, `exhaustiveness 8`, `num_modes 5`, `cnn_scoring rescore`, 5개 pose.
- **결과:** GNINA 종료 코드 **0**, 최상위 5I4 pose heavy-atom **RMSD 0.407596 Å**, 프로젝트가 정한 **2 Å 이하**의 재도킹 기준 통과. 첫 pose affinity **−12.48 kcal/mol**, CNN pose score **0.9948**. 5개 pose의 RMSD: **0.407596, 1.994537, 2.724202, 2.847226, 8.370263 Å**.
- **무슨 뜻인가?** 알려진 **같은 5I4**의 결정 pose를 재현하는 프로토콜 검증에 성공했다는 의미. 새 후보 20개와 참조 5I4의 RMSD를 비교하면 안 된다. BRAF 저해 활성이 입증됐다는 의미도 아니다.
- 파일: `DeeplearningFinal_GNINA_Redocking_Result.zip`, `experiment/results/gnina_redocking/{verified_redocking_summary.json,SUCCESS_NOTE_2026-12-04.md,FAILURE_NOTE.md}`, `colab/09_gnina_reference_redocking.ipynb`.

**환경 실패 이력과 불확실성:** 최초 GNINA 바이너리 검사에 `libcudart.so.12` 누락 오류 발생. 사용자 진술상 추가로 붙여 넣은 수정 셀도 오류가 났고 GPU/세션 할당 문제가 이어졌으며, 다음 날 그 **추가 수정 셀을 사용하지 않고 기존 코드로 다시 실행해 성공**했다. 대화 흐름으로 볼 때 09번 노트북이라고 추정되지만, **사용자는 노트북 번호를 기억하지 못했고 성공할 당시의 정확한 커밋·셀 및 CUDA 환경은 확인되지 않았다**. *추가 코드가 오류를 해결했다*, *CUDA 환경이 바뀌어서 해결됐다*고 확정 기재하지 말 것. 원래 실패와 나중 성공을 모두 기록한다.

## 5. 12월 4~5일: 별도 화합물 1,200개 Virtual Screening 입력과 CPU 예측

### 5-1. 학습 데이터와 구분되는 라이브러리 수집

- 데이터 소스: **공개 ChEMBL 일반 molecule API**의 **고정된 첫 offset 6개×500 = 3,000 records**. ChEMBL 전체 약 2.92백만개 분자를 무작위로 다 조사한 게 **아니다**. 초기 offset 표본이라 **표본 편향**이 크다.
- 기존 Codex ChEMBL37 BRAF 활성 이력의 **8,864개 알려진 ChEMBL ID / 8,731개 canonical structures**를 **ID와 구조 모두 기준**으로 제외. *BRAF 활성이 측정되지 않았다고 증명된 분자*가 아니라 **사용된 과거 ChEMBL37 BRAF 스냅샷에 매칭되지 않았던 분자**다. ChEMBL 최신 release와 원래 snapshot 차이 가능성 및 scaffold overlap은 별도로 명시.
- RDKit single component/유기 소분자, **Lipinski Ro5 위반 ≤1**, Bemis–Murcko scaffold 존재, scaffold당 최대 2개. **2,541개 기본 적격 → 최종 1,200개 구조, 912 scaffolds** (목표 상한 1,200개).
- 원자료: `experiment/screening/independent_chembl/candidate_library.csv`, `library_manifest.json`, `library_funnel.png`; 원본 채취 URL과 counts, 데이터 해시 기록.
- 부연: 과거 **3,365개** BRAF 기록 기반 retrospective scaffolds pilot는 **이미 BRAF 측정 이력이 있는 물질**이므로 본 신규 virtual screening과 **혼합하지 않는다**. 검산/필터 스모크테스트로만 보고.

### 5-2. 실제 새 라이브러리의 모델 실행

| 모델/실행 경로 | 입력 | 실제 저장한 출력 | 한계 |
|---|---|---|---|
| `src/infer_candidate_models.py`, GitHub Actions | 1,200 고유 SMILES, 기존 학습 GNN/MLP 체크포인트 | `predictions/candidate_GNN_MLP_predictions.csv`, GNN 예측 pIC50 **7.275–10.790**, MLP 예측 logS **−7.754–0.331** | **신규 ChEMBL 예측값**; 새로운 실측 IC50/logS 아님 |
| `src/admet_candidates_cpu.py`, GitHub Actions | 같은 1,200 구조 | `predictions/admet_ai/independent_1200_with_activity_solubility_ADMET.csv`, **1,200 × 104 ADMET 속성**, 결측 0 | classifier/regression/percentile 방향 다름 |
| 구조 분포 검증 | 1,200 구조 vs ESOL/엄격 469 | ESOL 분자량 범위 밖 **97개**, strict469와 동일 Murcko scaffold **3개** | 새 ID/SMILES라 하더라도 완전히 새로운 scaffold는 아닐 수 있음 |

**실제 GitHub Actions 성공 로그:** 12/4 독립 라이브러리 생성 run `47316559688`, GNN/MLP inference `47317856566`, ADMET `47318223362` — `https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/<번호>`. 초기 실패 실행 알림(#1, #2 등)은 후속 성공으로 해결. 이전 실패 run 자체는 지워지지 않는다.

### 5-3. 20개 도킹 시험군 선별

- 출처: 위 1,200개 중 학습 scaffold 겹침·Tanimoto 유사도(**strict469에 대한 최대 Morgan similarity ≤0.6**) 기준으로 시험 대상 적격 **1,197개 / 910 scaffolds**를 확보. 이 중 **서로 다른 20 scaffolds**에서 1개씩 선택(구조 다양성).
- 구성: **GNN 예측 활성 상위 12개**, **ESOL MLP 용해도 예측 상위 4개**, **scaffold-diverse 무작위 대조 4개**, seed **42**. 이는 모델 비교를 위한 계획된 도킹 시험군으로, **20개 모두 신약 후보라서 고른 게 아니다**.
- 소스: `src/select_gnina_pilot.py`, `experiment/screening/independent_chembl/gnina_pilot/docking_pilot_20_compounds.csv`, `pilot_manifest.json`, `pilot_20_pre_docking_multimodel_scorecard.csv`.
- 예측 점수·물성의 편향을 고려할 때 **GNN 상위 그룹에 비정상적으로 높은 pIC50 예측이 다수 존재**한다는 것을 설명해야 한다. 모델 개발 구조와 유사성이 매우 낮아(out-of-domain) 실험적 극강 효능이라 주장하지 않는다.

## 6. 12월 5일: 실제 20개 GNINA 후보 도킹과 7개 재시도

### 6-1. 실행 조건

- **Colab 10번**: `colab/10_gnina_20_candidate_docking.ipynb`. 사용자 Google Colab **호스팅 GPU**에서 실행, 로컬 Docker 없음. 기존 성공 재도킹 `receptor_B.pdb`와 참조 ligand `5i4_bound_B_801.sdf`를 GitHub의 원본 GNINA ZIP에서 추출, SMILES 20개 자동 읽음.
- 화합물 준비: RDKit `ETKDGv3`로 초기 **3D conformer 1개**를 생성, MMFF/UFF 에너지 최적화 `maxIters=300`; 가능한 ligand protonation/tautomer/미지정 stereocenter 상태를 전수 탐색하진 않았다.
- GNINA: **v1.3.3**, 같은 BRAF chain B/5I4 pocket, `--autobox_ligand 5I4`, `--seed 42`, `--exhaustiveness 8`, `--num_modes 5`, `--cnn_scoring rescore`, 성공 시 화합물별 rank1 affinity(kcal/mol), CNN score, 5개 포즈 SDF·로그 저장.

### 6-2. 10번 실행 결과: 13 성공, 7 준비 실패

| 다운로드 시점 | 누적 도킹 성공 | 누적 3D 준비 실패 | 아직 미시도 | GNINA pose 수 |
|---|---:|---:|---:|---:|
| Pilot3 | 2 | 1 | 17 | 10 |
| Checkpoint5 | 4 | 1 | 15 | 20 |
| Checkpoint10 | 5 | 5 | 10 | 25 |
| Checkpoint15 | 8 | 7 | 5 | 40 |
| 최초 Final | **13** | **7** | **0** | **65** |

**정확한 실패 7개 ID:** `CHEMBL269319`, `CHEMBL267190`, `CHEMBL6502`, `CHEMBL6422`, `CHEMBL6418`, `CHEMBL6435`, `CHEMBL267041`. **GNINA 결합 실패가 아니라 RDKit 구조 최적화 300회 내 미수렴**으로 GNINA 실행 전에 멈춘 것. 이 시점에는 7개의 affinity/CNNscore가 없었고 0으로 채우지 않았다.

### 6-3. 11번 실패 7개만 재시도: 최종 20 성공

- **Colab 11번**: `colab/11_retry_7_gnina_ligand_preparation.ipynb`. 사용자 업로드 원본 `DeeplearningFinal_GNINA_20_Final.zip`에 포함된 **기존 성공 13개 구조·점수·로그는 유지**, 최초 실패 7개만 RDKit **ETKDG 다시 생성 + MMFF(UFF fallback) 최대 2,000 iterations**로 구조를 재준비하여 다시 도킹. 이전 오류 로그는 `original_failures`로 보존.
- 사용자 제공: `DeeplearningFinal_GNINA_20_RetryPilot.zip`과 최종 `DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`.
- **재시도 중간:** 성공 **16**, 실패 **4**, 80 pose. **재시도 최종:** **20/20 성공**, **0 실패**, **100 pose** (20분자 × 5). 일곱 신규 준비 결과는 MMFF 최적화 상태 **0(converged)** 기록. 20개 SDF·100개 pose score·candidate CSV 일치. 최초 성공 13개의 SDF/점수/로그 변경 없음. ZIP CRC 확인.
- **최종 ZIP SHA256:** `4efab4bffc2ccc3d29329c2c14ae7042e7273e7575dbfe1fd333ba54dc87d2a0`.
- **CSV 원본 SHA256:** `candidate_docking_results.csv` = `ee75b024d70932c5c1aa78a0769ad78ad8c641714b7e3f112c497b583536847c`; `all_docking_pose_scores.csv` = `23382263900f76646ae3f796b4ff9ef0299432ea2692728510db4a57f280b6e1`.
- 현재 GitHub의 `experiment/results/gnina_candidates_20/`에는 초기 결과, **최종 20개 점수/100개 pose 점수 CSV 및 검산 manifest**가 있다. **최종 원본 ZIP·20개 도킹 SDF·20개 준비 SDF·GNINA 로그의 원본이 GitHub에 완전히 업로드되어 있음.** 이 인수인계 패키지의 `source_zips/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`에서 재검증·보관 가능.

### 6-4. 후보 도킹 점수 중 예시 (rank1)

| 화합물 | GNINA affinity (kcal/mol, 낮은 편 선호) | CNN pose score (높은 편 선호) | 주의점 |
|---|---:|---:|---|
| CHEMBL6435 | **−8.82084** | 0.45689 | 에너지만 가장 유리; 포즈·용해도·hERG·QED는 불리 |
| CHEMBL6422 | −8.39359 | 0.58266 | 용해도 예측 낮고 pose 점수 제한적 |
| CHEMBL7639 | −8.07292 | 0.37587 | hERG/DILI 예측에서 주의 신호 |
| **CHEMBL266979** | −7.74104 | **0.82454** | 후보 비교에서 포즈/도킹 상대적으로 유리 |
| **CHEMBL7312** | −6.84746 | 0.72115 | 물성·ADMET 측면의 상대적인 균형 |

**GNINA affinity는 실험 결합 에너지나 활성 IC50가 아니다.** `cnn_pose_score`는 구조 자세 점수이므로 다른 모델의 원시값에 더하지 않는다. 서로 다른 후보물질과 5I4를 RMSD로 비교하는 것도 무의미하다.

## 7. 12월 5일: GPU 없이 다중 모델 결과 종합과 우선 검토 화합물 2개

### 7-1. 실제 실행 경로

- 입력: `experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv` — 20개 정확한 ID·SMILES로 GNN 예측 pIC50, ESOL MLP 예측 logS, ADMET-AI 주요 13 endpoint, GNINA 첫 pose 점수를 결합한 실제 표.
- 코드: `src/select_multimodel_shortlist.py`, `tests/test_select_multimodel_shortlist.py`, `.github/workflows/compute_final_shortlist.yml`.
- CPU-only **GitHub Actions 성공**: run **47517080100** — https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47517080100. 사용자 노트북에 Docker/CUDA 설치 없이 실행. 입력 20 ID, 20 GNINA 실제 기록, 100 pose 스코어 교차 검산 포함.
- 결과: `experiment/screening/independent_chembl/gnina_pilot/final_selection/`의 `20_compounds_evidence_flags.csv`, `balanced_followup_shortlist.csv`, `cutoff_sensitivity.csv`, `shortlist_manifest.json`, GNINA 이축 plot, 20개 flag matrix, 우선 검토 구조 2D 그림.

### 7-2. 적용한 **탐색적** 7개 평가 flag

| Flag | 기본 분석 조건 | 해석 주의 |
|---|---|---|
| GNINA affinity | `≤ −6.5 kcal/mol` | GNINA 계산값, *측정 결합력 아님* |
| CNN pose score | `≥ 0.70` | 도킹 포즈 평가 모델값 |
| ESOL MLP 예측 logS | `≥ −5.0` | BRAF 영역에서 검증되지 않은 외삽 예측 |
| ADMET-AI 위험 관련 분류 | `AMES`, `hERG`, `DILI`, `ClinTox` 각각 `<0.50` | 네 항목의 positive class 의미 구분, **임상 위험 문턱값 아님** |
| 구조 경고 | PAINS 0개, BRENK ≤1개 | 구조 경고는 절대적 약효/독성 판정이 아님 |
| QED | `≥0.35` | Drug-likeness 기술자, 효과 증명 아님 |
| Ro5 위반 | `≤1` | 경험적 물성 규칙, 필수 약물 조건 아님 |

**이 컷오프들은 모델 예측 결과를 비교한 뒤 작성한 설명 가능한 탐색적 기준이며, 실험/스크리닝 이전에 사전등록한 생물학적 검증 cutoff가 아니다.** 임의 숫자를 과학적 절대 기준처럼 보고하지 않는다. 7개 모두 충족하면 `BALANCED_FOLLOWUP_PRIORITY`; 한 항목만 불충족하면서 위험 분류 4개 최대값 <0.70이면 `CONDITIONAL_FOLLOWUP`; 나머지 `OTHER_REVIEW`. 모델 raw score를 무분별하게 합산한 종합점수는 만들지 않았다.

**실제 기본 기준 통과 2개:** `CHEMBL7312`와 `CHEMBL266979`.

**민감도 확인:** 더 엄격한 조건(affinity ≤−7.0, pose ≥0.75, logS ≥−4.5, 네 위험 분류 `<0.45`)에서는 **CHEMBL266979 1개**, 기본 **2개**, 완화(affinity ≤−6.0, pose ≥0.65, logS ≥−5.5, 위험 분류 `<0.55`)에서는 **3개**(`CHEMBL266979`, `CHEMBL7312`, `CHEMBL6502`). 기준 바꾸면 결과가 달라진다는 것 자체가 중요한 한계다.

### 7-3. 핵심 후보 2개 실제 예측치 비교

| 지표 | **CHEMBL7312** | **CHEMBL266979** |
|---|---:|---:|
| Molecular weight (Da) | 243.347 | 380.525 |
| GNN predicted pIC50 | 10.14251 | 10.21705 |
| ESOL MLP predicted logS | **−2.20648** | −4.26474 |
| GNINA rank1 affinity kcal/mol | −6.84746 | **−7.74104** |
| GNINA CNN pose score | 0.72115 | **0.82454** |
| ADMET-AI AMES 관련 출력 | **0.07089** | 0.33121 |
| ADMET-AI hERG 관련 출력 | **0.24933** | 0.38159 |
| ADMET-AI DILI 관련 출력 | **0.02189** | 0.09745 |
| ADMET-AI QED | **0.71791** | 0.39805 |
| PAINS alert / BRENK alert | 0 / **0** | 0 / 1 |
| 미지정 stereocenter(기록된 수) | **1** | **1** |
| strict469 대비 max Morgan similarity | 0.14943 | 0.14141 |

**우선 검토 구분:** `CHEMBL7312`는 logS/QED와 일부 ADMET 출력이 유리한 *물성·균형형*, `CHEMBL266979`는 affinity/CNN과 포켓 접촉이 유리한 *도킹·구조형*. **둘 사이 확정적 생물학적 우열을 주장하지 않는다.** 강한 GNN predicted pIC50는 저유사도 out-of-distribution 구조에서 오차가 훨씬 커질 수 있다. 두 구조 모두 **미지정 입체중심 1개**를 가지므로 실제 물질의 입체화학과 도킹 구조가 일치하는지 확인 필요.

### 7-4. 실제 GNINA SDF 기반 기하학적 단백질 접촉 분석

- 추가 입력: 사용자가 다운로드한 실제 **`FinalAfterRetry.zip`의 receptor_B.pdb, 5I4 기준 ligand, 도킹된 20개 rank-1 SDF**. 4Å 이내의 단백질/리간드 heavy atom 기하학적 근접 잔기와 5I4 접촉 집합 간 교집합을 계산.
- **CHEMBL7312:** 단백질과 4Å 이내 **11개** 잔기 접촉, 5I4의 접촉 잔기 중 공통 **9개**, Jaccard 약 **0.429**.
- **CHEMBL266979:** 4Å 이내 **15개** 잔기 접촉, 공통 **14개**, Jaccard **0.700**. 두 화합물의 기록상 1.8Å 미만 protein-ligand heavy atom 매우 근접 쌍은 0.
- 산출물 `final_selection/gnina_top1_contact_geometry.csv`, 재현 스크립트 `src/analyze_gnina_contact_geometry.py`. **4Å contact overlap은 수소결합 확인·자유에너지·효능·선택성의 입증이 아니다.**

## 8. GitHub 저장 경로·재현 파일·원본 자료 (가장 중요)

### 8-1. 저장소를 볼 때 첫 번째로 열 문서

1. `README.md` — 저장소 최신 상태 최상단 요약.
2. **이 최신 인수인계서** `docs/PROJECT_HANDOFF_2026-12-05.md` (GitHub에 새로 저장할 것).
3. `docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md` — 2개 검토 후보 기준·실제 점수·결합 포켓·제약.
4. `docs/GNINA_20_RESULTS_2026-12-05.md`, `experiment/results/gnina_candidates_20/validated_retry_2026-12-05.json` — GNINA 원래 13+7 → 최종 20/20 검증.
5. `docs/CPU_COMPLETION_HANDOFF_2026-12-04.md` — GitHub Actions 1,200개 라이브러리·모델 추론 이력.
6. `skill/screening-report/SKILL.md` — Solar Pro4 작성/사전 검증 지침.
7. `colab/README.md` — Colab 05~11 실행 파일 안내.

**주의:** `docs/NEXT_ACTIONS.md`, 12/2 문서 또는 일부 노트북 주석에는 이전 시점의 '미진행' 설명이 남아 있을 수 있다. **그 당시에 대한 이력이지 현재 단계의 결론은 아님.** 최신 원본·결과·manifest가 우선이다.

### 8-2. 대표 GitHub 데이터/코드 경로

| 파일 또는 디렉터리 | 역할과 상태 |
|---|---|
| `experiment/original_run_zips/` | Codex, RF, GNN, ESOL MLP, ADMET-AI, GNINA native redocking 등 **원본 6개 ZIP**이 GitHub 커밋됨 |
| `ARTIFACT_MANIFEST.csv` | 그 6개 ZIP 속 파일의 bytes/SHA256, 저장 위치 기록 |
| `scripts/restore_and_verify.py` | clone 후 ZIP에서 원자료 복원, 내용 해시 비교 |
| `scripts/verify_all.py` | 469 SMILES·split·지표·GNINA reference RMSD·원본 파일 SHA **114개 검증 항목** (과거 성공 기록) |
| `experiment/verification_summary.json` | 114/114 무결성 검산 성공 기록; 모델의 외부 예측 성능 보증은 아님 |
| `experiment/results/strict_v600e_rf/`, `gnn_strict_v600e/`, `solubility_mlp/`, `admet_ai/` | 469 모델 개발 실험·원본 복구 대상 |
| `experiment/results/gnina_redocking/` | 5I4 native ligand GNINA 성공 원본 및 오류·성공 메타데이터 |
| `experiment/screening/independent_chembl/candidate_library.csv` | 일반 ChEMBL fixed-offset 라이브러리 1,200개 실제 입력 |
| `experiment/screening/independent_chembl/predictions/` | 1,200개 GNN/MLP·ADMET-AI 실제 예측 CSV와 manifest |
| `experiment/screening/independent_chembl/gnina_pilot/` | GNINA 시험군 20개, ADMET/기존 예측 결합 표, 개별 결과 |
| `experiment/results/gnina_candidates_20/candidate_docking_results_final_after_retry.csv` | 최종 20개 GNINA affinity·CNN 점수(초기 실패 재시도 후) |
| `experiment/results/gnina_candidates_20/all_docking_pose_scores_final_after_retry.csv` | 20개×5 = **100개** pose 별 score |
| `experiment/results/gnina_candidates_20/validated_retry_2026-12-05.json` | 원본 ZIP hashes와 20/20 재도킹 검증 요약 |
| `experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv` | 같은 20개의 실제 GNN/MLP/ADMET/GNINA 연결 데이터 |
| `experiment/screening/independent_chembl/gnina_pilot/final_selection/` | 20개 flag, 우선 검토 2개, 민감도, RDKit 2D, Matplotlib 플롯, 접촉 CSV |
| `src/select_multimodel_shortlist.py` + `tests/test_select_multimodel_shortlist.py` | CPU-only 7 flag·검산·민감도·그림 재생성 |
| `.github/workflows/compute_final_shortlist.yml` | 원격 GitHub Actions에서 CPU 위 분석 재현 |
| `src/analyze_gnina_contact_geometry.py` | GNINA **원본 FinalAfterRetry ZIP을 입력으로** 4Å heavy-atom contact 재계산 |
| `skill/screening-report/SKILL.md` | 2026-12-05까지의 결과와 Solar Pro4 보고서 중단/성공 규칙 |
| `report/README.md` | 최종 보고서 **대기**; 현재 `final.docx`/`final.pdf` **없음** |

### 8-3. 꼭 보관할 원본 ZIP과 SHA256

| 원본 ZIP | 의미 | SHA256 |
|---|---|---|
| `DeeplearningFinal_Codex_stage1_compact.zip` | 엄격 ChEMBL37 원자료·분석 코드 | `46a64c7829d2ac29e7ce2dd1bde10c86f1029fa0b19f099b2cd834990369a212` |
| `DeeplearningFinal_RF_Colab_Result.zip` | RF 469 예측·지표 | `77a48e20d82eed92d60543e0a1043711c5871824f3b18bbc62d5afab02c80d34` |
| `DeeplearningFinal_Strict_GNN_Result.zip` | GNN 예측·체크포인트 | `e7e58b2038844682bb4480bceb089ea2e94be1b7a6e42dfacf1805f0d9c4b09f` |
| `DeeplearningFinal_ESOL_MLP_Result.zip` | ESOL MLP 실측/예측·체크포인트 | `933f0011ef7c70049bbbba6ebe2214eeb8412a86332fc20b2c8d37a08ced5a7f` |
| `DeeplearningFinal_ADMET_Result.zip` | 기존 469개 ADMET-AI 출력·배치 로그 | `172cce899a189774920ddbcb9552eec54aeafb2a40faf1183ff4a0be07d0af9a` |
| `DeeplearningFinal_GNINA_Redocking_Result.zip` | 7P3V/5I4 기준 재도킹 구조·원본 로그 | `709173c6149ae80a12861588642cbce4e719ff62487858ba9383270a65976ef0` |
| `DeeplearningFinal_GNINA_20_Final.zip` | 20개 최초 시도: 13 성공/7 준비 실패 | `75b83e1a4f669d490513bcd124237d1b4e8c85c905f57f816e58d82a4097e345` |
| **`DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`** | **최종 20/20 도킹 성공**, SDF/로그 100 pose | **`4efab4bffc2ccc3d29329c2c14ae7042e7273e7575dbfe1fd333ba54dc87d2a0`** |

**이 새 인수인계 ZIP에는 위 원본 ZIP 8개를 동봉한다.** GitHub에는 위 8개 원본 ZIP 전부가 있으며, FinalAfterRetry 원본 98개 파일도 무손실 복원되어 있다. 12/2 인수인계 ZIP은 역사적 기록으로만 보존.

### 8-4. 실행·검산 명령 (새 담당자 참고)

```bash
# GitHub 저장소 복제, 가벼운 CPU 검증 환경 설치 (예시; 버전은 원본 manifest 확인)
git clone https://github.com/elsana0822-max/DeeplearningFinal.git
cd DeeplearningFinal
python -m pip install rdkit pandas numpy scikit-learn matplotlib

# 원본 6개 ZIP에서 실제 이전 실험 파일 복원
python scripts/restore_and_verify.py
python scripts/verify_all.py

# 신규 화합물 20개 ID/점수·100 pose 및 최종 후보 7 flag, 그림 재생성
python src/select_multimodel_shortlist.py --root .

# (별도) FinalAfterRetry.zip을 전달받아 20개 실제 SDF의 기하학적 근접 재계산
python -m pip install scipy
python src/analyze_gnina_contact_geometry.py \
  --zip /path/to/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip \
  --output experiment/screening/independent_chembl/gnina_pilot/final_selection/gnina_top1_contact_geometry.csv
```

**주의:** 위의 `verify_all.py` 114개는 **이전 실험 원본에 대한 무결성 검사**다. 20개 후보 도킹 전 과정의 완전 재실행, GPU 코드·패키지 충돌, 최신 ChEMBL API 재현까지 자동 증명하지 않는다. 이미 성공한 GitHub Actions는 `compute_final_shortlist.yml` run **47517080100**, 독립 라이브러리·모델 실행 run은 5-2절 참조.

## 9. 오류·수정·실행 환경 기록 (보고서에 적절히 반영)

| 시점/단계 | 실제 오류 또는 제약 | 검증된 후속 상태/미확인 사항 |
|---|---|---|
| 초기 코드/Colab 권한·세션 | 학교/개인 환경 제약, Colab 세션 과다·GPU 배정 어려움 | 사용자가 직접 Colab에서 ZIP 다운로드, 로컬에는 무거운 설치하지 않음 |
| GNINA 7P3V 재도킹 초기 | 공식 실행 파일 `libcudart.so.12` shared-library preflight 오류 | 재도킹은 **12/4 실제 성공**. 사용자 추가 셀의 성공 기여는 확인되지 않음 |
| GNINA 재도킹 시 셀 수정 안내 | 사용자가 별도 붙여 넣은 수정 셀도 오류라고 보고 | **어느 노트북 번호/수정 버전으로 실제 성공했는지는 확정하지 않는다**. 09번 관련으로 대화상 추정만 가능 |
| GitHub Actions ChEMBL 수집 | 독립 후보 라이브러리 첫 실행 실패(HTTP 500 등 기록) | 후속 `build_independent_library` 성공 run 47316559688 |
| GitHub Actions GNN·MLP 추론 | 처음 2개 run 실패(빨간 X 알림 보존) | 3번째 run **47317856566 성공**; 과거 실패 알림 삭제 불필요 |
| Colab 10 후보 도킹 | 7/20 RDKit 3D force-field optimize max300 미수렴 | 초기 13 성공 보존, Colab 11에서 2,000회 최적화로 7개 추가 성공, 최종 20/20 |
| Colab 11 도킹 재시도 | 수정된 3D 구조의 protonation·stereo 상태 한계 | 20개 GNINA 실행은 성공이나 화학적 정확성·실험 약효 보증하지 않음 |
| 모델 학습·예측 | 단일 scaffold split, GNN 외삽/ESOL 분포 변화, ADMET 출력 불확실성 | 데이터·모델 한계 문서화, 추가 wet-lab/교차검증은 미수행 |

**내부 작업 규칙:** 실패 사실·오류 코드·실행 단계·선택에서 제외된 이유를 삭제하거나 임의 수치로 채우지 않는다. **나중에 성공해도 실패 로그는 그 당시의 사실로 보존**하고 최신 상태를 분명하게 갱신한다.

## 10. 남은 일 — 우선순위와 통과 조건

### P0. 제출 전에 반드시 막아야 하는 재현성 공백

1. **완료 — 최종 GNINA 원본 ZIP/SDF GitHub 보존:** `experiment/original_run_zips/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`와 `experiment/results/gnina_candidates_20/final_original/`에 원본 ZIP·SDF·로그 저장. `scripts/restore_gnina_final.py`로 98개 파일 및 100개 pose 검산 완료. 이전 `Final.zip`은 13/7 오류 이력으로 별도 유지.
2. **완료(범위 제한) — fresh checkout 검산:** GitHub Actions 실행 `47520567951`에서 원본 ZIP 복원·114개 검사와 추가 78개 검사 통과. 1,200/20 ID, 100 pose, 최종 2개 우선 검토와 입력 해시 일치 확인. **전체 모델 재학습·GNINA 신규 재실행·Solar 새 세션 재생 시험까지 완료한 것은 아님.** 이 범위 밖 시험은 추후 별도 실행 또는 한계 명시.
3. **최종 기준 문서 정합성:** 구버전 12/2/12/4의 미진행 문구와 최신 우선순위가 혼동되지 않게 `README.md`, `colab/README.md`, `skill/`, `docs/` 최신 파일 경로를 안내하고, GNINA original 13/7 → final 20/20 이력 유지.
4. **과학적 의심 검토:** `CHEMBL7312`, `CHEMBL266979`의 미지정 입체중심, 한정된 3D conformer, 가능한 tautomer/protomer, 결합 포즈 접촉의 기하학적 한계, 실제 독성/효능 실험 부재를 명시한다. 필요하면 stereochemistry·protonation variant를 다시 도킹하여 강건성 분석을 수행하되 결과를 실제로 만들기 전에는 주장하지 말 것.

### P1. 최종 보고서 완성 (필수)

1. 보고서 구조: **배경/타겟·구조 근거 → 엄격한 ChEMBL 필터 funnel → RF/GNN 성능 비교 → ESOL MLP 분포 이동 → 독립 1,200 화합물 데이터 흐름 → ADMET-AI 의미 → 5I4 reference GNINA RMSD → 20개 후보 도킹 및 7개 재시도 → 7 flag 선정/민감도/2D 구조·접촉 비교 → 한계·결론**.
2. 실제 그래프와 생성 입력 파일의 경로/해시를 명시하고, **RF 기준선 비딥러닝**, GNN 상대적 약점, 1,200개 고정 표본의 편향, 모든 예측과 실측 차이, cutoff 사후 탐색성 및 부정 결과를 빠뜨리지 않는다.
3. `skill/screening-report/SKILL.md`의 최종 근거·경로·생성 제한을 보완. **Solar Pro4만** 최종 보고서 DOCX/PDF를 작성해야 한다. 본문 11pt/≤20쪽. 수정이 필요하면 Skill 수정 → Solar Pro4 **새 세션에서 재생성**.
4. 보고서에 기재된 수치·이름·분자 그림·도킹 SDF·모델별 도표와 GitHub 실제 파일을 1:1 대조하고, 교수 재현의 최소 명령·환경을 README에 기록.

### P2. 선택적 가산점·학술적 품질 개선

- **REINVENT 또는 다른 구조 생성:** 현재 **아직 미실행**. 추가 점수를 노리려면 유효 SMILES 비율, 유사도·novelty, scaffold 다양성, 신규 후보의 예측/도킹까지 동일 기준으로 **실제 계산**해 비교. 실행하지 못한 실험은 보고서에서 '미실시'로 표기.
- GNN 개선: bond feature, repeated scaffold splitting, 다른 architecture, out-of-domain 적합도/불확실성. **새로운 결과는 실험 후에만 보고**하고 기존 결과는 삭제하지 않음.
- 분자 공간 평가: 원래 3,000 fixed-offset API sampling 편향을 완화하는 샘플링 및 독립 화합물 탐색. 현재 2개 우선 화합물 자체가 새로운 화학물질이라는 주장은 금지.

### 이 시점에 사용자에게 시킬 필요가 **없는** 일

- 이미 실제 도킹 20/20·100 pose가 있으므로 10번/11번 Colab을 무작정 처음부터 다시 실행할 이유가 없다.
- 다중 지표 후보 선택은 **GitHub Actions CPU에서 이미 성공**했다. 개인 16GB 노트북에 Docker/GPU 라이브러리를 설치하지 않는다.
- Google Drive/ChatGPT 계정 연동을 요청하지 않는다. 사용자는 Colab 산출물 ZIP을 직접 다운로드·제공하는 방식을 사용해 왔다.

## 11. 다른 사람/AI에게 그대로 복사해 줄 후속 작업 지시문

> 나는 BRAF V600E 변이 양성 흑색종을 대상으로 진행하는 딥러닝 기말 프로젝트 `https://github.com/elsana0822-max/DeeplearningFinal`를 이어서 진행하려 한다. **가장 먼저 이 문서 `PROJECT_HANDOFF_2026-12-05.md`, GitHub의 `docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md`, `experiment/results/gnina_candidates_20/validated_retry_2026-12-05.json`, `skill/screening-report/SKILL.md`, `README.md`를 확인해라.** 2026-12-05 현재 strict ChEMBL V600E 데이터 469개(403/21/45 split), RF MAE 0.831796, GCN GNN MAE 0.840512, ESOL MLP MAE 0.872921, ADMET-AI 469개 및 별도 ChEMBL 1,200개 실제 GNN/MLP/ADMET 예측이 완료되었다. GNINA native 5I4 redocking RMSD 0.407596 Å 성공, 독립 20개 화합물 도킹은 최초 13 성공/7 RDKit 전처리 실패 후 최종 재시도 **20/20 성공·100 pose**다. CPU 후보 선정 run 47517080100에서 7개의 **탐색적** flag로 **CHEMBL7312·CHEMBL266979**을 *추가 검토 우선 화합물*로 분류했다. 이 값은 실험으로 검증된 BRAF 저해 활성이나 안전성의 증거가 아니다. **지금 해야 할 일은** (1) 신규 GNINA 원본 `DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`의 SDF/로그를 GitHub에서 재현 가능하도록 보존, (2) 깨끗한 clone에서 469/1,200/20/100/2 수치·ID·모델·그림 검산, (3) 두 화합물의 stereochemistry·ADMET 불확실성과 탐색 기준의 민감도를 검토, (4) 선택적 REINVENT는 실제 자원이 허락할 때만 실시, (5) `SKILL.md`를 기반으로 **Solar Pro4**가 본문 11pt/20쪽 이하 최종 DOCX/PDF 보고서를 작성하도록 하는 것이다. 기존 12/2 인수인계서의 'GNINA 미완료'는 오래된 상태다. 모든 오류 로그와 실패 → 성공 이력을 보존하고 임의 수치·가공 실험결과를 생성하지 말아라. 사용자의 16GB Windows 노트북에 무거운 Docker/GNINA 설치를 요구하지 말며, 필수인 추가 고부하 계산만 Colab **호스팅** 환경에서 진행한다.

## 12. 무결성·문서 작성 근거 / 업데이트 로그

- **12/2:** 엄격 ChEMBL37, RF, GNN, ESOL MLP, ADMET 완료. GNINA native redocking 당시 실패, 별도 라이브러리·최종 후보 미실시. `PROJECT_HANDOFF_2026-12-02.md` 작성.
- **12/4:** 원래 모델 ZIP 6개 GitHub 보존/82개 원본 파일 복구, **114/114 무결성 검사 기록**. GNINA native 5I4 redocking 성공. 과거 BRAF 측정 기반 retrospective filter pilot와 **독립 1,200 화합물** 선별 및 GNN/MLP/ADMET 예측 완료. 20개 도킹 입력 선정.
- **12/5:** Colab 10 20개 GNINA 첫 시도 13/20, RDKit 전처리 실패 7개; Colab 11 MMFF 2,000회 재시도 후 20/20, 총 100 pose·원본 구조/점수 검증. CPU GitHub Actions에서 7 flag·민감도·20개 구조 비교로 **CHEMBL7312·CHEMBL266979** 우선 검토, 포켓 contact geometry 및 Matplotlib/RDKit 그림 생성. 과거 CUDA workaround 셀의 성공 여부를 추정과 사실로 구분하여 문서 수정.
- **이 문서 편집 원칙:** 업로드한 **실제 원본 ZIP**, 12/2 원본 인수인계서, GitHub 최신 `main` 파일 트리/Actions 기록, 최신 연구 요약 문서를 대조했다. 원본 ZIP의 해시는 이번 인수인계 패키지의 `HANDOFF_SOURCE_CHECKSUMS_2026-12-05.csv`에 기록한다. 본 문서는 최종 보고서가 아니라 **작업 이어받기 위한 재현성·상태 기록**이다.

---

**수령자가 프로젝트를 이어받기 위한 최소 체크:** (1) 두 '최신 상태' 문서와 구버전의 차이를 이해, (2) 469 개발/1,200 외부/20 도킹/100 pose/2 우선 검토가 어떤 *서로 다른 데이터 집합*인지 구분, (3) 6개 기존 원본 + `FinalAfterRetry` ZIP의 존재와 SHA256 확인, (4) 남은 원본 GitHub 보존·재현성 확인·Solar 보고서 작업부터 이어감, (5) 예측을 실험적 효능이라고 쓰지 않음.


## 2026-12-05 추가 후속 예측 완료 — 두 후보 seed Mol2Mol

**생성된 20개 화합물 전체에 실제 후속 모델 추론까지 완료했다.**

- `experiment/results/reinvent4_lead_mol2mol/generated_GNN_MLP_predictions.csv` 및 `generated_prediction_manifest.json`: 실제 저장된 BRAF GCN/GNN과 ESOL MLP checkpoint로 **20개 모두 예측**, GNN pIC50 **9.139–10.350**, MLP logS **−5.194~−1.971**. 신규 측정값 아님.
- `experiment/results/reinvent4_lead_mol2mol/generated_GNN_MLP_ADMET_predictions.csv` 및 `generated_ADMET_manifest.json`: **ADMET-AI v2.0.1, 20개×104 출력 속성, 결측 0** 실제 추론 성공. 104개 모델을 사용한 것이 아니다.
- `report_figures/mol2mol_20_vs_own_seed_predicted_deltas.csv` 및 `comparison_manifest.json`: 각 생성물에 실제 원본 seed `CHEMBL7312` 또는 `CHEMBL266979`의 예측값을 ID로 연결. **자신의 seed보다 GNN 예측 pIC50가 높은 9개**, MLP 예측 logS가 높은 **6개**, **두 지표 모두 예측값이 높은 4개**. 이 4개의 pIC50 예측차는 **0.032~0.096** 수준으로 기존 GNN test MAE **약 0.84**보다 훨씬 작으므로 실제 약효 개선의 과학적 증거로 해석할 수 없음.
- `report_figures/`의 생성물 2D 구조 그림·Tanimoto 유사도–예측 차이 그래프·두 seed와 GNN–logS 비교 그래프도 실제 데이터 SHA에 근거해 작성. **신규 유사체의 GNINA 도킹은 수행하지 않았다.**

**보고서 표현:** “선별 구조를 직접 입력한 REINVENT Mol2Mol 조건부 생성으로 20개의 프로젝트 내부 신규 유사체를 확보하고, 기존 활성·용해도·ADMET 모델로 탐색적 예측을 비교하였다. 일부 유사체의 예측값은 출발 구조보다 높았지만, 차이는 모델 일반화 오차 및 화학공간 외삽을 고려할 때 실제 활성이 개선됐다는 증거가 아니며, 후속 도킹·실험 검증을 수행하지 않았다.”

