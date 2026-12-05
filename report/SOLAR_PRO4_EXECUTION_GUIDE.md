# Solar Pro4 최종 보고서 — 사용자가 마지막에 직접 실행할 단계

## 재개 시점의 필수 확인

`docs/RESUME_CHECKPOINT_2026-12-05.md`와 `experiment/results/reinvent4_lead_mol2mol/current_evidence/REPORT_NOTES.md`를 먼저 읽는다. Mol2Mol20개는 입체표기 포함 기준이며 연결성18개, 세 생성 실험152개는 연결성150개다. 원본CSV의 옛 미추론 상태문구와 후속예측 성공을 구별하고, 현재 scorecard의 ID·해시·endpoint별 비교를 사용한다. API 원본3000행 전체는 보존되지 않았지만 최종1200 입력은 보존됐다는 수집 재현성의 경계도 반드시 설명한다.

## Must report ChEMBL first 3,000 convenience sample and true Mol2Mol 2 leads

**Sampling correction:** `docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md` must be read; ChEMBL 3000 came from 6 contiguous API offsets 0,500,...2500 (500 each), not a random sample and not all 2.92M molecules. Explain resource limitations, filter 3000→2541→1200 (912 scaffolds), max2/scaffold and selection bias.

**Lead-centered REINVENT bonus:** A **new actual official Mol2Mol experiment** was run after prior RNN (74) and BRAF TL RNN (58). It used `CHEMBL7312` and `CHEMBL266979` directly as source SMILES, 80 model outputs→20 accepted project-novel analogues/14 Murcko scaffolds (13 and 7 by origin). Full `docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md` and `experiment/results/reinvent4_lead_mol2mol/`. Clearly separate from unconditional sampling and BRAF TL; 152 total project-distinct new generated structures, **not** 152 BRAF-validated inhibitors. Only describe GNN/MLP/ADMET analogue forecasts if actual success manifests exist. New GNINA docking was not yet performed for these generated analogues. This distinction directly addresses the professor's structural expansion criterion.

**Document/ZIP archive:** `handoff/BRAF_V600E_2026-12-05_Resume_Verified.zip` is a public handoff package. It excludes the privately supplied lecture PDF and two large TL weight files; the exact pinned weight URLs and SHA256 values are listed in EXTERNAL_MODEL_ARTIFACTS.csv. The original complete user-download ZIP includes the lecture PDF; they are not byte-identical.

---


**최종 pre-Solar 검산 71/71 통과 (2026-12-05):** 새 GitHub Actions checkout에서 원본 모델·원본 도킹 SDF·ID·예측 지표·REINVENT4 공식 RNN prior 및 BRAF train-only TL checkpoint·생성 물질 74/58개 모델 예측·ADMET 생성74개·실제 그림을 검산했으며, `experiment/results/final_submission_precheck/READINESS_STATUS.json`의 `status`는 `READY_FOR_SOLAR_SOURCE_EVIDENCE_NOT_FINAL_SUBMISSION`, `tests=passed=71`. **유일한 현재 경고는 Solar Pro4 최종 보고서 미생성**이다. 다만 이 검산은 새 환경에서 모든 GNINA 후보를 새로 도킹했다는 증거는 아니며, Solar 새 세션 재생 시험도 아직 미실시다. [성공한 실행](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47530764455).


## 2026-12-05 생성형 가산점 및 재학습 검증 최신 상태

기존 "REINVENT 실제 CSV가 있을 때만" 조건은 **다음 파일로 실제 성공 확인되었다**: (1) `experiment/results/reinvent4_cpu/generation_qc_manifest.json`: 공식 사전학습 RNN 샘플 91, 적격 구조74/72 scaffold; (2) `experiment/results/reinvent4_cpu/generated_prediction_manifest.json`, `generated_ADMET_manifest.json`: 생성74개에 원래 GNN/MLP/ADMET-AI 실행·결측0; (3) `experiment/results/reinvent4_tl_cpu/generation_qc_manifest.json`, `prior_and_tl_provenance.json`: 실제 BRAF **293 train / 14 validation / 45 test 제외**, 2-epoch 전이학습 RNN checkpoint, 생성 77 중 유효58/56 scaffold; (4) `experiment/results/reinvent4_tl_cpu/generated_prediction_manifest.json`: 58개 후속 GNN/MLP 예측. **REINVENT 강화학습(RL)과 신규 생성물 GNINA docking은 수행하지 않았다고 명시해야 한다.** 기본 RNN과 TL 모델을 서로 다른 생성 아키텍처 둘로 부풀리지 말 것.

또한 새 GitHub Actions CPU에서 **RF·GNN·ESOL MLP 직접 재학습** 후 원본 test MAE 대비 각각 0.000191, 0.000169, 0.000000044 차이로 확인됨. `experiment/results/fresh_model_training_replay/fresh_training_replay_manifest.json`을 인용하라. 검사 상태 `experiment/results/final_submission_precheck/READINESS_STATUS.json`을 확인하되, 아직 Solar가 만든 최종 DOCX·새 세션 재생은 완료되지 않았으므로 **실제 작성과 재생 시험은 학생이 Solar Pro4에서 수행**해야 한다.


**원칙:** 딥러닝 기말 프로젝트의 최종 제출용 보고서 전문은 **Solar Pro4가 GitHub의 Skill을 읽고 생성해야 한다.** 이 안내 문서는 보고서 본문이 아니며, 다른 AI가 Solar 대신 최종 보고서를 작성한 것으로 취급하지 않는다.

## 0. 준비

1. `https://github.com/elsana0822-max/DeeplearningFinal`의 최신 `main`을 새 빈 폴더에 clone하거나 내려받는다.
2. 프로젝트 최상위에 `experiment/`, `skill/`, `report/`, `opencode.json`가 있는지 확인한다. `opencode.json`의 `skills.paths=["./skill"]`가 정확한지 확인한다.
3. 처음에는 CPU 검증만 실행한다.
   ```bash
   python -m pip install rdkit pandas numpy scipy scikit-learn matplotlib
   python scripts/restore_and_verify.py
   python scripts/verify_all.py
   python scripts/restore_gnina_final.py
   python scripts/pre_solar_preflight.py
   python scripts/final_submission_preflight.py
   python scripts/build_mol2mol_current_evidence.py
   ```
   실제 결과 ID/SMILES가 맞지 않거나 파일 복원이 실패하면 **보고서 생성 중단**. 이것은 GPU 도킹·모든 모델 학습을 다시 하라는 뜻이 아니라, 원본 데이터가 일치하는지 확인하는 단계다.
4. `docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md`, `docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md`, `experiment/results/pre_solar_validation/pre_solar_validation.json`을 확인한다. REINVENT4에 최신 성공 manifest가 없다면 가산점 실험 미완료로 표시한다.

## 1. 교수님 권장 작성 환경 (강의자료 W13 pp.26–28)

- **OpenCode**를 프로젝트 루트에서 시작하고 `/skills`에서 `screening-report` 스킬이 검색되는지 확인한다.
- `/models`에서 **Solar Pro 4**를 선택한다. Upstage API Key는 `/connect`에서만 입력하고 코드·Skill·GitHub·공개 스크린샷에 남기지 않는다.
- Pi는 선택 사항. OpenCode를 기본 환경으로 사용한다.

## 2. Solar Pro4에게 붙여넣을 정확한 지시문

> `skill/screening-report/SKILL.md`를 가장 먼저 열어 그 지침을 준수해. `experiment/`에 저장된 **실제 측정 자료와 원본 모델 계산 결과**만 사용하고, `docs/PROJECT_HANDOFF_2026-12-05.md`, `docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md`, `docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md`를 함께 참고해. 모델별 입력, 출력, 평가 데이터, seed, 계산 자원 한계와 실패 이력을 설명해. 469 개발용 BRAF 측정 화합물, ChEMBL 일반 API 첫 3,000개에서 모은 독립 1,200개, 그중 선정된 20개 실제 도킹/100개 포즈, 우선 검토 후보 CHEMBL7312/CHEMBL266979를 **같은 집합처럼 섞지 마**. GNN이 RF보다 테스트 MAE가 높았다는 사실과 ESOL 용해도·ADMET·도킹의 모델 외삽 한계를 정확히 적어. 최신 GNINA 실제 성공 상태는 **20/20**이지만 초기 7개 준비 실패와 복구를 간결히 기록해. REINVENT4의 실제 생성 성공 CSV/manifest가 있을 때만 가산점 결과를 넣고, 없으면 미실시 또는 실패 이유를 명시해. 실제 Matplotlib 그림/최종 2D 화합물 구조를 출처 데이터에 맞게 삽입해. **최대 20쪽·본문 11pt의 짧고 읽기 쉬운 한국어 최종 보고서를 `report/final.docx`로 생성**해. 누락된 파일, 원본 불일치, ID·개수·해시 불일치가 있으면 수치나 SMILES를 만들어 대체하지 말고 작성 중단 후 원인을 알려줘.

## 3. 결과 검사

- Word 본문 11pt, 전체 20쪽 이내, 제목·본문·그림·참고문헌 읽기 좋은지 확인.
- 보고서의 수치와 GitHub 결과표를 다시 비교: ChEMBL 25,898→11,017→499→469(403/21/45), ESOL 1116, 신규 3000→1200/912 scaffold, 도킹 20/20·100 poses, 우선 후보 **2개**.
- 모델: RF(고전 ML) vs GNN, MLP, ADMET-AI(104 output columns≠104 independent models), GNINA(CNN pose 포함), REINVENT4(성공했을 때만).
- 대표 2개 화합물의 SMILES, 구조 그림, 최종 docking/MLP/GNN/ADMET 수치, 단위, 출처 ID 일치.
- 7개 기준의 임계값은 **탐색적**이며 실험적으로 검증된 효능/임상 안전성의 증거가 아님을 표현.
- GNINA 기준 공결정 리간드 5I4 재도킹 RMSD 0.407596Å는 다른 후보 20개 RMSD로 전용하지 말 것.

## 4. 재생 시험(교수님 권장, 아직 사용자 진행 필요)

- 첫 Solar 보고서를 받은 다음 **새로운 빈 clone 폴더, 새로운 Solar Pro4 세션**에서 같은 Skill만 사용해 보고서를 다시 생성.
- 문장은 달라도 상관없지만 **타겟·모델 성능·이 단계 숫자·두 후보 ID·구조/그림의 근거**가 일치해야 성공.
- 불일치 시 보고서를 직접 고쳐 점수를 맞추는 대신 **Skill 또는 검산 코드**를 보완하고 새 Solar 세션에서 다시 생성.

> 이 마지막 생성/재생 시험은 Solar Pro4를 실제로 연결해 실행해야만 가능하다. 기존 GitHub Actions의 114+78 source 검산이 이 단계를 대신한다고 주장하지 않는다.

## Lead Mol2Mol 20-analogue actual generated GNN MLP ADMET

**생성된 20개 화합물 전체에 실제 후속 모델 추론까지 완료했다.**

- `experiment/results/reinvent4_lead_mol2mol/generated_GNN_MLP_predictions.csv` 및 `generated_prediction_manifest.json`: 실제 저장된 BRAF GCN/GNN과 ESOL MLP checkpoint로 **20개 모두 예측**, GNN pIC50 **9.139–10.350**, MLP logS **−5.194~−1.971**. 신규 측정값 아님.
- `experiment/results/reinvent4_lead_mol2mol/generated_GNN_MLP_ADMET_predictions.csv` 및 `generated_ADMET_manifest.json`: **ADMET-AI v2.0.1, 20개×104 출력 속성, 결측 0** 실제 추론 성공. 104개 모델을 사용한 것이 아니다.
- `report_figures/mol2mol_20_vs_own_seed_predicted_deltas.csv` 및 `comparison_manifest.json`: 각 생성물에 실제 원본 seed `CHEMBL7312` 또는 `CHEMBL266979`의 예측값을 ID로 연결. **자신의 seed보다 GNN 예측 pIC50가 높은 9개**, MLP 예측 logS가 높은 **6개**, **두 지표 모두 예측값이 높은 4개**. 이 4개의 pIC50 예측차는 **0.032~0.096** 수준으로 기존 GNN test MAE **약 0.84**보다 훨씬 작으므로 실제 약효 개선의 과학적 증거로 해석할 수 없음.
- `report_figures/`의 생성물 2D 구조 그림·Tanimoto 유사도–예측 차이 그래프·두 seed와 GNN–logS 비교 그래프도 실제 데이터 SHA에 근거해 작성. **신규 유사체의 GNINA 도킹은 수행하지 않았다.**

**보고서 표현:** “선별 구조를 직접 입력한 REINVENT Mol2Mol 조건부 생성으로 20개의 프로젝트 내부 신규 유사체를 확보하고, 기존 활성·용해도·ADMET 모델로 탐색적 예측을 비교하였다. 일부 유사체의 예측값은 출발 구조보다 높았지만, 차이는 모델 일반화 오차 및 화학공간 외삽을 고려할 때 실제 활성이 개선됐다는 증거가 아니며, 후속 도킹·실험 검증을 수행하지 않았다.”

