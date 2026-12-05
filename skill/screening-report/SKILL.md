---
name: screening-report
description: Reproduce and verify the actual BRAF V600E drug-screening evidence and generate a concise, source-grounded Korean final report using Solar Pro4 only; stop instead of inventing missing results.
---



**최신 재검산(2026-12-05):** `47530764455`번 GitHub Actions의 `final_submission_preflight.py`에서 **71개/71개 통과**, ChEMBL API 편의표본 규칙·선별 리드 2개 출발 Mol2Mol(20개 유사체)·새 유사체 GNN/MLP/ADMET(104특성·결측0)까지 검사. 이 검증은 **Solar Pro4 최종 보고서 작성·새 Solar 세션 재생 시험을 대신하지 않음**. https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47530764455

## ChEMBL API 3,000-sample methodology and nonrepresentativeness — mandatory

**Critical report correction: do not call the source 3,000 a random/representative ChEMBL sample.** Verified direct code: `src/build_candidate_library.py` used `offsets=0,500,1000,1500,2000,2500`, page size 500, six *contiguous API pages* in default API ordering (no seed, randomization, `order_by` or chemical stratification). Approximately 2,921,148 ChEMBL molecules were reported by that API snapshot, but only the first 3,000 contiguous entries (~0.103%) were considered. This 3,000 upper bound was chosen for remote API, RDKit and downstream model/docking resource/time constraints of a 16-GB Windows laptop; it is **not a statistically justified representative sample** and not a number mandated by the professor.

Actual code filters: exclude 47 non-small molecules; 134 invalid/multicomponent/unsupported-element structures; 6 previously BRAF-measured by CHEMBL5145 ID or RDKit canonical SMILES; 243 structures with **>1** Lipinski Ro5 violations (MW>500, logP>5, HBD>5, HBA>10); 29 acyclic/no Murcko scaffold. Remaining 2,541 eligible. Sort `(ro5_violations, molecule_chembl_id)`, max **2 per Murcko scaffold**, cap **1,200 input molecules / 912 scaffolds**. This last sorting is not a model-based activity rank. Historical BRAF exclusion data were a pinned ChEMBL37 snapshot whereas general ChEMBL molecule API was live; their version snapshots may differ. Input provenance: `experiment/screening/independent_chembl/library_manifest.json` and URLs; full discussion and ready-to-use Korean methodology paragraph: **`docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md`**. An entire ChEMBL 2.9M screen or unbiased representative sample MUST NOT be claimed. Lowered computational scope and selection bias are honest study limitations.


**최종 pre-Solar 검산 71/71 통과 (2026-12-05):** 새 GitHub Actions checkout에서 원본 모델·원본 도킹 SDF·ID·예측 지표·REINVENT4 공식 RNN prior 및 BRAF train-only TL checkpoint·생성 물질 74/58개 모델 예측·ADMET 생성74개·실제 그림을 검산했으며, `experiment/results/final_submission_precheck/READINESS_STATUS.json`의 `status`는 `READY_FOR_SOLAR_SOURCE_EVIDENCE_NOT_FINAL_SUBMISSION`, `tests=passed=71`. **유일한 현재 경고는 Solar Pro4 최종 보고서 미생성**이다. 다만 이 검산은 새 환경에서 모든 GNINA 후보를 새로 도킹했다는 증거는 아니며, Solar 새 세션 재생 시험도 아직 미실시다. [성공한 실행](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47523414559).

# BRAF V600E 심층학습 기말프로젝트 — Solar Pro4 최종 보고서 재생 스킬

> **현재 유효 상태는 이 문서의 아래 내용 하나로 확정한다.** 초기 GNINA 실패·13/20 성공 및 12/2 인수인계 기록은 역사를 설명하는 자료이고 최종 상태를 덮어쓰지 않는다. 변경된 데이터가 있으면 반드시 재검산한 후 이 Skill을 갱신한다.

## 반드시 지킬 상위 규칙

1. **최종 제출용 보고서 본문은 Solar Pro4가 이 SKILL.md를 읽고 생성해야 한다.** 다른 AI가 코드를 작성하고 통계·표·그림을 검산하거나 Skill을 고쳐도 되지만, 제출할 DOCX/PDF 보고서 전문을 대신 작성했다고 주장하지 않는다. 출력 경로 `report/final.docx` 또는 `report/final.pdf`; 본문 **11pt**, **20쪽 이내**, 가능하면 8~12쪽의 간결한 한국어 문장.
2. 임의의 화합물·IC50·pIC50·logS·ADMET값·도킹 점수·RMSD·모델 성능·REINVENT 분자를 만들어내거나 결측값으로 채우지 않는다. **실제 측정값과 모델 예측값을 구분한다.**
3. 스크리닝 대상은 `CHEMBL5145` *일반 BRAF parent target*의 모든 assay가 V600E mutant라고 가정해서는 안 된다. V600E strict 499 assay rows의 변이 근거를 별도로 확인했다. 표본 외삽·활성 선택성 미검증.
4. 작성 전 `python scripts/restore_and_verify.py`, `python scripts/verify_all.py`, `python scripts/restore_gnina_final.py`, `python scripts/pre_solar_preflight.py`가 새 clone에서 정상 실행되는지 검사. 최근 **원본 114 + 추가 78** 검사 PASS 기록이 있지만, **전모델 독립 재학습/전체 GNINA 재도킹 또는 새 Solar 보고서 재생 성공**으로 과장하지 않는다.
5. 결과가 없으면 모델명·단계·실제 오류·누락된 상대경로를 명시하고 **보고서 최종 생성을 중단**한다. 새 실행 결과가 도착한 후 검산하고 Skill 문구를 고친 다음 새로운 Solar 세션에서 보고서를 다시 생성한다. 보고서 본문 수작업 조작으로 결과를 맞추지 않는다.

## 프로젝트 정체와 제출 요구

- BRAF V600E 변이 양성 흑색종의 계산 기반 가상 스크리닝. 인간 BRAF `UniProt P15056`; 실험 자료 parent target `CHEMBL5145`; PDB **7P3V**, **chain B**, 공결정 리간드 **5I4**, auth seq ID 801. 제시하는 구조·사슬·변이를 PDB 근거로 확인한다. 3IDP도 WT 대조구조로 부르지 않는다.
- 평가 기준 (교수 강의 `W13_기말프로젝트_실습_개선판2.pdf` 29쪽): 모델 활용 다양성 **30**, 보고서 가독성 **30**, Skill 재현성 **20**, 추가 점수 **20**. 세 폴더 `experiment/`, `skill/`, `report/` 필수. 기본 작성 환경 OpenCode, `opencode.json`은 `skills.paths = ["./skill"]`; Solar Pro4 모델을 `/models`에서 선택한다.
- 최종 보고서는 그림·표·구조 ID·정확한 단계별 개수와 출처에 집중. 11pt/20쪽 이하가 상한이며 20쪽을 억지로 채우지 않는다.

## 첫 번째로 읽을 현재 검증 원본

- `docs/PROJECT_HANDOFF_2026-12-05.md` (12/2 대비 현재 상태 및 당초 오류)
- `docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md` (화합물 20개 → 우선 검토 2개, 지표와 한계)
- `docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md` (30점 항목 관련 서로 다른 아키텍처와 16 GB 자원 설계)
- `experiment/results/pre_solar_validation/pre_solar_validation.json` (새 GitHub Actions checkout의 추가 78 검산)
- `experiment/verification_summary.json` (원본 114 검산)
- `experiment/results/gnina_candidates_20/final_original/RESTORATION_MANIFEST.json` (원본 98개 도킹 SDF·로그 정확한 복원과 100포즈)
- 원본 ZIP `experiment/original_run_zips/`에는 이전 Codex, RF, GNN, ESOL MLP, ADMET, GNINA native redocking **6개**, 최초 13/20 GNINA 도킹 `DeeplearningFinal_GNINA_20_Final.zip` 및 **최종 20/20 성공** `DeeplearningFinal_GNINA_20_FinalAfterRetry.zip` 등이 함께 있어. 최신 SDF·로그는 `experiment/results/gnina_candidates_20/final_original/`에 이미 풀어 보존되어 있다.

## 1. 자료 수집·필터링 — 혼동하면 안 되는 숫자

- Codex ChEMBL37 **BRAF parent activity 25,898 rows** → IC50 **11,017 rows** → 구조화된 V600E 근거 strict **499 rows / 472 unique structures** (74 assays, 57 documents) → assay-level 중재 490 rows, cross-assay pIC50 1 log 초과 이질 구조 3개 제외 → **469 unique training-development molecules / 188 Murcko scaffolds**. Scaffolds 분리한 train **403**, validation **21**, held-out test **45**.
- 초기에 완화된 필터로 얻은 **3,528 records / 2,755 unique structures**와 strict 자료를 절대로 섞지 않는다. Strict assay description 중 343/499의 'unknown origin' 등의 assay heterogeneous uncertainty를 보고한다.
- 후향적 BRAF 측정 구조 시범군 3,365개는 **BRAF에 대해 기존에 실험된 화합물**이라 신규 발굴 hit가 아니다.
- 신규 스크리닝 입력은 ChEMBL 일반 분자 API의 **고정 첫 6×500 = 3,000개 범위**에서 수집한 샘플이다. 기존 BRAF 실험 ID와 canonical 구조를 제외하고 RDKit 단일 유기 분자, **Lipinski Ro5 위반 ≤1**, Murcko scaffold 있으며 scaffold당 최대 2개로 **1,200개/912개 scaffold**를 선정했다. **전체 약 292만 ChEMBL 화합물을 완전 탐색한 것이 아니고 편향된 제한 표본**임을 쓴다.
- 기존 469 구조와 신규 1,200 후보는 **서로 다른 역할**(학습/스크리닝)이며 학습 데이터의 테스트 화합물을 '새로운 hit'라고 부르지 않는다.
- 근거: `experiment/source_codex37/` (원본 ZIP 복원), `experiment/results/strict_v600e_rf/`, `experiment/screening/independent_chembl/{candidate_library.csv,library_manifest.json}`.

## 2. 실제로 실행된 모델 계열 — 30점 항목

| 역할 | 실제 모델·출력 | 실측 기반 테스트 및 오류 | 근거 경로 |
|---|---|---|---|
| 활성 대조 | **Random Forest** (비딥러닝), Morgan radius2 2048비트, 300 tree | strict 469 분리 test45 **MAE 0.831796 pIC50, R² 0.344664** | `experiment/results/strict_v600e_rf/` |
| 타겟 활성 | **GNN GCNConv 2층**, 64 hidden/mean pooling, seed42/50 epochs | 동일 test45 **MAE 0.840512 pIC50, R² 0.246802**. RF보다 안 좋음 | `experiment/results/gnn_strict_v600e/` |
| 용해도 | **MLP** 6 RDKit 물성→32→16→1, ESOL logS | ESOL 1,116 QC 구조 test36 **MAE 0.872921 logS, R² 0.760617**. BRAF 후보 logS는 **예측값** | `experiment/results/solubility_mlp/` |
| ADMET | **ADMET-AI v2.0.1** pretrained 물성·독성·ADME | strict469 및 신규1200 실제 inference. **104개 출력 열 중 52개는 DrugBank percentile**; 104 독립 모델이 아니다 | `experiment/results/admet_ai/`, `experiment/screening/independent_chembl/predictions/admet_ai/` |
| 구조 도킹 | **GNINA v1.3.3**, 경험적 affinity + CNN pose score | 기준 리간드 5I4 재도킹 top1 **RMSD 0.407596 Å**. 후보 **20/20 실제 도킹, 100 poses** | `experiment/results/gnina_redocking/`, `experiment/results/gnina_candidates_20/` |

- 모델 선택의 계산 자원 이유: 사용자 노트북 **Windows 16 GB RAM**. RDKit·RF·MLP·시각화·검산은 CPU로 실행 가능. GNN·ADMET 대량 inference는 Colab/원격 GitHub CPU, GNINA 큰 CUDA Linux binary는 Colab 호스팅 GPU에서. 로컬 GNINA Docker 이미지(강의자료에서 약 22 GB) 설치 강요하지 않는다. 성능과 실제 실행 조건을 분명히 적는다.
- GNN 성능이 RF보다 나쁨을 숨기지 않고 단일 분할·작은 45개 test/assay 이질성·화학공간 외삽을 한계로 언급한다. ESOL 훈련 물성 범위와 BRAF 후보 간 **domain shift**가 커서 logS 경계만으로 기계적 탈락 금지.
- 외부 모델 ADMET score의 증가가 유해(class positive)인지 흡수인지 endpoint별로 구별. `hERG`, `AMES`, `DILI`, `ClinTox`는 독성 주의용 분류 예측이며 안전성 실측 증거가 아니다. **다른 모델들의 원시 점수를 합산하지 않는다.**

## 3. GNINA 계산 실제 내역과 재시도 이력

- `7P3V` chain B receptor, 5I4 기준 포켓, seed **42**, exhaustiveness **8**, num_modes **5**, cnn_scoring **rescore**, GNINA **v1.3.3**. 기준 5I4 redocking 성공 top1 RMSD **0.407596 Å**(프로젝트 규칙 ≤2 Å). 이 RMSD는 **기준 리간드에만 적용**; 다른 화합물과 5I4를 RMSD로 비교하지 않는다.
- 신규 1,200 중 GNINA pilot **20개 서로 다른 scaffold**: 높은 **GNN 예상활성 12**, 높은 **MLP 예상용해도 4**, **scaffold 다양성 대조군 4**. 전부 신규 구조의 타겟 활성 실측이 아니다.
- 최초 Colab10: **13개 도킹 성공, 7개 RDKit 3D MMFF/UFF 최대300회 미수렴**으로 GNINA 이전에 실패. Colab11에서 그 7개만 ETKDGv3 / **MMFF 2,000회** 재준비하여 7개 전부 GNINA 성공. **최종 20개 성공 / 0개 실패 / 100개 자세**. 초기 실패 기록은 없애지 않는다.
- 실제 rank1 affinity / CNNpose 예: CHEMBL6435 **-8.82084 / 0.45689**, CHEMBL266979 **-7.74104 / 0.82454**, CHEMBL7312 **-6.84746 / 0.72115**. 가장 음수 값(6435)은 높은 pose 점수나 좋은 물성을 뜻하지 않는다.
- 원본 `experiment/original_run_zips/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`, 정확한 98파일 `experiment/results/gnina_candidates_20/final_original/`, 검증 `experiment/results/gnina_candidates_20/validated_retry_2026-12-05.json`, 후속 점수표 `experiment/results/gnina_candidates_20/{candidate_docking_results_final_after_retry.csv,all_docking_pose_scores_final_after_retry.csv}`.
- Colab에서 CUDA `libcudart.so.12` 문제 후 **별도로 제안된 수동 수정 셀은 오히려 오류**, 나중에 그 추가 셀 없이 성공한 것으로 사용자가 보고. 정확한 성공 당시 노트북 revision/환경차이는 불명. 수동 수정 셀이 해결했다는 서술 금지.

## 4. 20개 → 우선 후속 검토 후보 2개 (분류값은 **탐색적**)

- 20개 ID/SMILES를 GNN pIC50, ESOL MLP logS, ADMET 13개 주요 칼럼, GNINA actual rank1 score 및 3D contact와 정확히 연결: `experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv`.
- `src/select_multimodel_shortlist.py`는 **미검증 경험적 통과 flag 7개**를 사용했다. Empirical affinity ≤**-6.5** kcal/mol, CNN pose ≥**0.70**, MLP logS ≥**-5.0**, AMES·hERG·DILI·ClinTox 점수 각 **<0.50**, 구조 PAINS=0·BRENK≤1, QED ≥**0.35**, Ro5 위반≤1. 임계값과 모델 확률은 임상 판정선이 아니다.
- 기본 기준 **2개**: **CHEMBL7312**(물성·QED·ADMET 예측 균형 우위), **CHEMBL266979**(GNINA affinity/CNN pose/5I4 기하학적 접촉 양상 우위). 엄격 기준 1개(266979) / 완화 기준 3개(7312, 266979, 6502) 민감도. **최종 임상 약물 후보로 확정한 게 아니라 추가 검토 우선순위**.
- 두 물질 모두 미지정 입체중심 **1개**; 개발용 BRAF 화합물과 Morgan 최고 유사도 약 0.15로 **GNN 외삽 매우 큼**. 독성 분류와 docking 점수는 실제 약효·안전성 증명 아님.
- 실제 7P3V 단백질 포켓 heavy-atom 4 Å 접촉 잔기: CHEMBL7312 **11개**(5I4 native 접촉과 공통 9개), CHEMBL266979 **15개**(공통 14개). 접촉 수는 실측 결합력·H-bond 확정이 아니다.
- 필수 표/그림: `experiment/screening/independent_chembl/gnina_pilot/final_selection/{20_compounds_evidence_flags.csv,balanced_followup_shortlist.csv,cutoff_sensitivity.csv,shortlist_manifest.json,priority_2D_structures.png,gnina_two_score_comparison.png,20_compound_evidence_matrix.png,gnina_top1_contact_geometry.csv}`. `src/analyze_gnina_contact_geometry.py`로 기하학적 접촉 재생 가능.

## 5. REINVENT4 RNN 가산점 — 사전학습 prior 생성과 BRAF train-only 전이학습 **실제 둘 다 성공**

**사전학습 공식 RNN 실제 생성:** `experiment/results/reinvent4_cpu/{prior_provenance.json,raw_reinvent4_samples.csv,generation_qc_manifest.json,generated_qc_candidates.csv}`에서 REINVENT4 공식 v4.8 git SHA `80a8d21aefd9c0d3ec806377522effb30cfca12a`, 공식 PubChem pretrained prior SHA256 `fe8cd1678452ad292a8f93e97cb19a85959b729e17113e157180d5e69ae89ef3`, seed42, CPU sampling을 확인. **96 요청→91 실제 출력→RDKit·Ro5·Murcko·기존 BRAF/1,200 중복 제외 후 74개 고유 구조/72 scaffold**; 성공 manifest `REAL_REINVENT4_PRIOR_SAMPLING_AND_RDKit_QC_ONLY`. **생성은 비조건부이고 학습 데이터 BRAF 전이학습이 아니다.**

**생성물 74개 모델 평가도 실제 완료:** `experiment/results/reinvent4_cpu/{generated_GNN_MLP_predictions.csv,generated_prediction_manifest.json,generated_GNN_MLP_ADMET_predictions.csv,generated_ADMET_manifest.json}`. 기존 BRAF GCN와 ESOL MLP 재사용으로 74개 활동·logS 예측, ADMET-AI v2.0.1 **74개×104 특성/결측0**. 104열 중 약 절반은 DrugBank percentiles이므로 104개 모델로 세지 않는다. **이 74개에 실제 GNINA docking은 아직 없다.** 예측은 실측 IC50/logS/독성이 아니다. 실제 Matplotlib/RDKit 구조 그림 `experiment/results/reinvent4_cpu/figures/`의 provenance CSV 참조.

**BRAF V600E train-only REINVENT4 전이학습도 실제 성공:** 공식 prior에서 **strict469 dataset의 train 분할 안 pIC50≥7**인 **293개 SMILES로 2 epochs (batch32, seed42)** 학습, 별도 validation14, heldout test45 **학습·validation에 사용하지 않음**. 결과 RNN 가중치 `experiment/results/reinvent4_tl_cpu/BRAF_train_adapted_agent.model`, 해시 `76377b3a89c3e5170af99cde7ca2468488fd1eff9826050f67264964f2cf3dad`; `prior_and_tl_provenance.json`, `actual_tl_config.toml`, `sampled_from_BRAF_TL_agent.csv`, `generation_qc_manifest.json`, `generated_qc_candidates.csv`. 실제 **80 요청→77 원본 생성→58개 구조·56 scaffold** 필터 통과; success `REAL_REINVENT4_BRAF_TL_SAMPLING_AND_RDKit_QC`. **강화학습(RL), 표적 결합 효능 확인, 임상 검증이나 새 생성물 도킹을 수행했다는 뜻이 아님**. 전이학습은 소량의 활성 관련 분자 구조 분포에 편향을 줬을 뿐이며, 생성한 58개가 활성을 갖는다는 확인은 없다.

`src/score_reinvent4_tl_generated.py`의 결과 `experiment/results/reinvent4_tl_cpu/generated_prediction_manifest.json`가 `REAL_REINVENT4_BRAF_TL_GENERATED_GNN_MLP_EXPLORATORY_INFERENCE`으로 실제 저장됐을 때에만 TL 생성 58개에 대한 후속 GNN·MLP 점수를 보고한다. 파일이 없거나 실패라면 **TL 생성 성공까지만** 보고한다. 우선 선정된 ChEMBL 두 구조 CHEMBL7312/CHEMBL266979와 REINVENT에서 생성된 구조를 같은 집합으로 혼합하지 마라.

모든 분자는 시험관에서 확인된 BRAF 저해제라는 주장을 금지. 시험군 20개와 생성형 74/58개 세트는 출처와 선택 기준이 다르다. 생성형 prior의 성능을 다양한 구조 생성으로 설명하고 신규 화합물에 대한 BRAF 저해 활성·선택성·실험 안전성을 외삽 과장하지 않는다.

## 2026-12-05 lead-seeded REINVENT4 Mol2Mol bonus — actually completed generation

**Course alignment:** The original prior RNN de-novo 74 molecules and train-only BRAF adapted RNN 58 molecules were exploratory structure generation, **NOT directly derived from the final two screened leads**. To follow the professor's REINVENT extension idea more directly, the project **actually ran official REINVENT4 Mol2Mol** using `CHEMBL7312` and `CHEMBL266979` from the exact 20-compound final scorecard as its two `Input_SMILES` seeds. Official pretrained Mol2Mol file from Zenodo 20701824: `pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior`, SHA256 `3bdf03adb4e77f21a1d344adcb8b2e18f06004cf9b9f276e412c5a7c4468ea31`; REINVENT4 v4.8 git SHA `80a8d21aefd9c0d3ec806377522effb30cfca12a`. CPU, seed42, 48 requested/seed, multinomial, temp 1.0, randomized input SMILES.

**Actual results:** 80 model output SMILES; RDKit validity, Ro5<=1, nonempty Murcko scaffold, similarity to own seed Morgan radius2/2048bits between **0.35 and <1**, max2/scaffold, exclude exact source SMILES from BRAF469, ChEMBL independent1200, prior RNN generated74, BRAF-TL RNN generated58, and two seed molecules, leaves **20 novel-within-project analogues from 14 scaffolds**: CHEMBL7312-origin 13, CHEMBL266979-origin 7. Thus 74 prior + 58 BRAF TL + 20 seed-directed analogues = **152 project-nonduplicated generated structures**, but not automatically 152 proven BRAF inhibitors or all-target-docked structures. The Mol2Mol mode is conditional generation and does not prove optimized BRAF activity or reinforcement learning. Model status `ACTUAL_REINVENT4_MOL2MOL_TWO_SELECTED_LEADS_GENERATION_ONLY`, `experiment/results/reinvent4_lead_mol2mol/mol2mol_generation_manifest.json`. Full inputs and raw outputs `seed_final_two_screening_leads.smi`, `raw_mol2mol_lead_analogues.csv`, `lead_seeded_analogue_candidates.csv`. Ready-to-use Korean text and cautions `docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md`.

**Only if verified:** To claim follow-up GNN/MLP or ADMET results for these 20 analogues, require the separate `generated_prediction_manifest.json` / `generated_ADMET_manifest.json` to be present with successful status and exact 20 SMILES mapping. Otherwise state that these **20 analogue structures were generated, but their protein docking is NOT performed**. Never invent GNINA affinity for them. Original ChEMBL final two leads and newly generated analogues must remain separate in all result tables.

## 6. 세 폴더와 최종 보고서용 권장 구성

- `experiment/`: `source_codex37` 원본, RF/GNN/MLP/ADMET/GNINA 실험, 모든 ID별 예측 CSV·행 수, 실패 이력, 생성형 (실제로 성공한 경우), 2D 분자 및 Matplotlib 그림.
- `skill/`: 본 SKILL.md 및 정확한 상대경로. `opencode.json`에서 인식되는지 새 세션 확인.
- `report/`: Solar가 결과를 실제로 작성하는 위치. 아직 `report/final.docx`가 없으면 '최종 제출 완료'라고 쓰지 않는다.

**보고서 목차 권장(짧게):** (1) 질병/타겟/구조 근거, (2) ChEMBL strict 필터 25,898→11,017→499→469 및 독립 3,000→1,200의 한계, (3) 모델 다양성·선정 이유·CPU/GPU 자원 분담, (4) RF 대 GNN test45 실측 비교, (5) ESOL MLP/ADMET 지표 뜻, (6) reference redocking 0.408 Å와 독립 20/100 pose GNINA 결과 및 7 실패→복구, (7) 탐색적 7 flag/민감도/2개 구조·결합 포켓 분석, (8) REINVENT **성공했을 때만**, (9) 과학적 한계와 결론, (10) 출처.

**보고서에 유용한 그래프:** `experiment/figures/chembl_strict_filter_funnel.png`, `rf_vs_gnn_pIC50_mae.png`, `esol_braf_mw_domain_shift.png`, `gnina_redocking_pose_rmsd.png` 및 `experiment/screening/independent_chembl/gnina_pilot/final_selection/*.png`. 그림 출처는 `experiment/figures/FIGURE_PROVENANCE.csv`와 생성용 코드에서 확인할 것. 실제 구조 그림 사용·ID 오배치 금지.

**최종 검산:** 새 clone → 모든 source restore/ID·hash·pose tests → Solar 새 세션에서 SKILL 인식 → `report/final.docx` 생성(11pt, 최대20쪽) → 별도 새 Solar 세션에서 다시 생성하여 **최종 후보 2개와 ChEMBL 분리 단계·20/100·성능 값·그림의 데이터 근거가 동일한지** 비교. 문장 완전 일치는 필요 없다. 실패 시 생성물 수정이 아니라 **Skill 또는 입력 코드**를 고치고 재생성하라.
