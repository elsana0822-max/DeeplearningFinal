# 보고서 근거: 최종 선별 후보 2개 직접 입력 → REINVENT4 Mol2Mol 유사체 생성

> **최신 상태는 2026-12-07 기준:** Mol2Mol 유사체19/20개와 같은 실행의 부모2/2개가 실제 GNINA에 성공했다(준비실패1,105poses,미처리0). [최신 재개 안내](RESUME_CHECKPOINT_2026-12-07.md)와 [도킹 결과·해석](MOL2MOL_GNINA_RESULTS_2026-12-07.md)을 우선한다. 아래의 미도킹·결과 수신 전 설명은 이 문서 작성 당시의 이력이다.

**실제 실행·검산된 추가 실험:** `experiment/results/reinvent4_lead_mol2mol/mol2mol_generation_manifest.json`의 `status=ACTUAL_REINVENT4_MOL2MOL_TWO_SELECTED_LEADS_GENERATION_ONLY`.

## 이 실험의 과제상 의미

이 자료는 필수 보고 내용 중 **분자 구조 탐색 범위를 넓힌 방법의 추가 설명**에 사용한다. [필수 네 항목 지침](../skill/screening-report/references/mandatory_sections.md)에 따라 최종 두 구조와 생성 입력의 실제 연결, 필터, 후속 평가와 상충 결과까지 설명한다. 최신 소스 준비 검사는 [91/91 PASS](../experiment/results/final_submission_precheck/READINESS_STATUS.json)이며 Solar 최종 보고서·새 세션 재생 완료를 뜻하지 않는다.

교수님 공지의 REINVENT 목적은 기존 ChEMBL 리스트 밖 분자 구조 생성뿐 아니라 **virtual screening을 통해 선별한 구조를 출발점으로 다양한 구조를 만들어 추가 화학 공간을 탐색하는 것**이다. 기존 REINVENT4 비조건부 사전학습 RNN 생성 74개와 BRAF train-only 전이학습 RNN 생성 58개(두 집합 합계 132개)는 **최종 선정한 두 화합물을 직접 seed로 사용한 결과가 아니었다**.

이를 보완하기 위해 공식 REINVENT4 v4.8의 **입력 SMILES 조건부 Mol2Mol 모델**에 실제 우선 검토 후보 **CHEMBL7312와 CHEMBL266979**의 구조를 각각 입력하는 추가 실험을 수행했다. Mol2Mol은 일반 RNN prior sampling과 다른 **seed-to-analogue 조건부 생성 작업**이다. 공식 문서: https://github.com/MolecularAI/REINVENT4/blob/main/contrib/reinvent-doc/tutorials/sampling.md

## 실제 모델·시드·수치

| 파라미터 | 실제 수행 내용 |
|---|---|
| 실제 seed 화합물 | `CHEMBL7312`, `CHEMBL266979`; 기존 final 20 scorecard의 canonical SMILES와 ID 연결 |
| 모델 | **공식 REINVENT4 Mol2Mol prior**, v4.8 code commit `80a8d21aefd9c0d3ec806377522effb30cfca12a` |
| pretrained checkpoint | Zenodo 기록 **20701824**, `pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior` |
| 체크포인트 SHA256 | `3bdf03adb4e77f21a1d344adcb8b2e18f06004cf9b9f276e412c5a7c4468ea31` |
| 모드·장비 | `sampling`, CPU hosted GitHub Actions, seed42, `sample_strategy=multinomial`, temperature 1.0, `randomize_smiles=true` |
| 요청 | seed당 48개, 총 96개 |
| 실제 생성 결과 | **80개** (중복 제거 및 모델 unique 처리 후) |
| 필터 통과 | **20개 신규 유사체**, **14개 Murcko scaffold** |
| seed별 | CHEMBL7312에서 **13개**, CHEMBL266979에서 **7개** |

**후처리(실제 코드 `src/reinvent4_mol2mol_lead_cpu.py`):** RDKit 단일 유효 구조, strict BRAF 469·기존 독립 ChEMBL 1200·이전 REINVENT prior 생성74·BRAF TL 생성58·seed 2개와의 정확한 canonical SMILES 중복 제외; Lipinski Ro5 위반 최대1; 비어있지 않은 Bemis–Murcko scaffold; 원래 자기 seed 대비 Morgan radius2/2048bits Tanimoto **0.35 이상 1.0 미만**, 같은 scaffold에서 최대 2개. 실제 80개 중 12개는 유사도 창 밖, 48개는 scaffold 할당량 초과로 제외되어 20개가 남았다.

## REINVENT 전체 생성 결과와 혼동하지 않기

- prior de-novo 생성 **74개**, BRAF 활성 데이터 train-only TL 생성 **58개**, 최종 두 seed Mol2Mol 생성 **20개**. 서로 다른 입력·생성 작업이며 재현 파일과 ChEMBL ID의 연결을 보존한다.
- `lead_seeded_analogue_candidates.csv`는 **선별 구조에 직접 연결된 유사체 20개**임을 보여주는 원본 증거다. 이 단계만으로 ‘20개 신약 후보의 약효/안전성 검증’을 주장하지 않는다.
- 후속 GNN·MLP·ADMET은20개 모두 완료했고, 새 도킹은19유사체+2대조 성공·1개 준비실패다. `experiment/results/reinvent4_lead_mol2mol/generated_prediction_manifest.json`, `generated_ADMET_manifest.json`과 `experiment/results/mol2mol_gnina_22/validation/audit.json`을 각각 확인한다. 생성·모델 추론·도킹을 분리하여 보고하고 수치를 계산상 예측으로 서술한다.

## 보고서에 활용할 서술 예시

> ChEMBL 기반 virtual screening으로 우선 검토한 CHEMBL7312와 CHEMBL266979의 canonical SMILES를 직접 입력으로 사용하여, REINVENT4 Mol2Mol 사전학습 모델에서 유사체를 생성함으로써 **선정 구조 중심의 추가 화학 공간을 탐색**하였다. 공식 모델 가중치의 해시를 확인하고 각 화합물당 48개의 출력을 요청한 결과 총 80개의 구조가 생성되었다. 단일 유효 구조, 기존 학습·스크리닝·생성 화합물과의 중복 배제, Lipinski Ro5, 원래 구조와의 Morgan 유사도(0.35 이상), scaffold당 최대 2개 조건을 적용하여 **CHEMBL7312 유래 13개와 CHEMBL266979 유래 7개**, 총 **20개 고유 유사체(14개 scaffold)**를 확보하였다. 이는 일반 분자 생성 74개 및 BRAF 화합물 기반 전이학습 생성 58개와 별도의 *최종 선별 후보 출발형 구조 확장 실험*이다. 유사체의 BRAF 억제 활성이나 실제 생체 안전성은 측정되지 않았으므로, 생성 성공과 약효 검증을 구분한다.

**GitHub 재현 경로:** `src/reinvent4_mol2mol_lead_cpu.py`; `.github/workflows/reinvent4_mol2mol_two_leads.yml`; `experiment/results/reinvent4_lead_mol2mol/{seed_final_two_screening_leads.smi,raw_mol2mol_lead_analogues.csv,lead_seeded_analogue_candidates.csv,mol2mol_generation_manifest.json,actual_mol2mol_sampling.toml}`. 성공 실행: https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47528908018

## 2026-12-05 추가 후속 예측 완료 — 20개 유사체의 GNN·MLP·ADMET

**생성된 20개 화합물 전체에 실제 후속 모델 추론까지 완료했다.**

- `experiment/results/reinvent4_lead_mol2mol/generated_GNN_MLP_predictions.csv` 및 `generated_prediction_manifest.json`: 실제 저장된 BRAF GCN/GNN과 ESOL MLP checkpoint로 **20개 모두 예측**, GNN pIC50 **9.139–10.350**, MLP logS **−5.194~−1.971**. 신규 측정값 아님.
- `experiment/results/reinvent4_lead_mol2mol/generated_GNN_MLP_ADMET_predictions.csv` 및 `generated_ADMET_manifest.json`: **ADMET-AI v2.0.1, 20개×104 출력 속성, 결측 0** 실제 추론 성공. 104개 모델을 사용한 것이 아니다.
- `report_figures/mol2mol_20_vs_own_seed_predicted_deltas.csv` 및 `comparison_manifest.json`: 각 생성물에 실제 원본 seed `CHEMBL7312` 또는 `CHEMBL266979`의 예측값을 ID로 연결. **자신의 seed보다 GNN 예측 pIC50가 높은 9행**, MLP 예측 logS가 높은 **6행**, **두 지표 모두 예측값이 높은 4행**. 이 4행의 pIC50 예측차는 **0.032~0.096**이며 기존 GNN test MAE **약 0.84**는 전체 시험 집합 오차 크기의 참고값이다. **MAE는 개별 예측의 신뢰구간이나 두 예측차의 통계적 유의성 임계값이 아니다.** 차이에 대한 별도 불확실성 검정과 생물학적 검증을 하지 않았으므로 실제 약효 개선을 주장하지 않는다. 아래 연결성 검산에 따라 이 4행은 **3개 연결성**에 해당한다.
- `report_figures/`의 생성물 2D 구조 그림·Tanimoto 유사도–예측 차이 그래프·두 seed와 GNN–logS 비교 그래프도 실제 데이터 SHA에 근거해 작성. **2026-12-05 당시에는 신규 도킹 전이었다. 12/07 실제 결과는 유사체19개+대조2개 도킹 성공·1개 준비실패·105poses**이며 [별도 검산·해석](MOL2MOL_GNINA_RESULTS_2026-12-07.md)을 사용한다.

**보고서 표현:** “선별 구조를 직접 입력한 REINVENT Mol2Mol 조건부 생성으로 20개의 프로젝트 내부 신규 유사체를 확보하고, 기존 활성·용해도·ADMET 모델로 탐색적 예측을 비교하였다. 일부 유사체의 예측값은 출발 구조보다 높았지만, 차이는 모델 일반화 오차 및 화학공간 외삽을 고려할 때 실제 활성이 개선됐다는 증거가 아니며, 후속 도킹은19유사체와 같은 실행의 출발 구조2개에서 성공하고1유사체는 준비 실패했다. 생물학적 실험 검증은 수행하지 않았다.”

## 복구 후 추가 검산 — 현재 상태, 구조 개수의 정의, ADMET 비교

`scripts/build_mol2mol_current_evidence.py`가 원본 생성·추론·ADMET·비교 CSV, 각 manifest의 입력/출력 SHA256, 원본 가중치 bytes, ID·SMILES·자기 seed 연결을 다시 검증했다. **원래 실험 파일은 수정하지 않았고 새로운 모델 계산을 수행한 것이 아니다.** 별도 파생 결과는 `experiment/results/reinvent4_lead_mol2mol/current_evidence/{scorecard.csv,audit.json,REPORT_NOTES.md}`에 있다.

### 현재 계산 상태와 과거 상태 열의 구분

기존 합본 CSV에는 생성 시점의 `BRAF_GNN_prediction=NOT_INFERRED`, `ADMET_status=NOT_COMPUTED`, `admet_status=NOT_COMPUTED` 문자열이 복사되어 남아 있다. 이는 실제 수치와 성공 manifest를 부정하는 최신 상태가 아니다. 새 scorecard는 이 값을 `legacy_source_*`로 보존하고, 검증한 저장 결과의 현재 상태를 `current_GNN_status`, `current_MLP_status`, `current_ADMET_status`로 구분한다. 세 모델 모두20행의 저장 추론이 확인된다. 2026-12-07 갱신된 current evidence는 **19개 DOCK_SUCCESS·1개 PREPARATION_FAILED**를 실제 도킹 감사와 연결한다. 원본 CSV의 `NOT_DOCKED`는 당시 상태를 보존한 열이다. 같은 실행의 대조2개도 성공했으며 합계105poses다. Solar는 전체20개가 모두 도킹 성공했다고 쓰지 않는다.

### 입체표기와 분자 연결성의 개수

원본 실행과 동일한 **RDKit 2026.09.3**으로 재계산했다. Mol2Mol 결과는 **입체표기 포함 canonical SMILES 20개, 입체표기를 제거한 연결성 18개, Murcko scaffold 14개**다. `0003/0012`는 같은 연결성에서 반대 입체표기이고, `0015/0016`는 같은 연결성에서 입체 미지정/지정 차이이다. 따라서 “20개 서로 다른 골격”으로 쓰면 안 된다. 이전 prior 74개와 TL 58개까지 합친 전체는 **입체표기 기준 152개 / 연결성 기준 150개**다. 이 신규성은 프로젝트 내 비교 집합에 한정되며 전 세계 문헌·특허의 신규성 검증이 아니다.

GNN·MLP 예측이 동시에 높은 **4행은 연결성 3개**이며, `M2M_CHEMBL7312_0015`와 `0016`는 두 모델의 예측값이 각각 같다. 예측값이 높은 행 수, 연결성 개수, scaffold 개수를 구별하여 보고한다.

### 자기 seed와 ADMET 양성 점수 비교

새 scorecard에는 생성물과 자기 seed의 AMES·hERG·DILI·ClinTox 원시 예측 양성 점수 및 `생성물−seed` 차이가 있다. 20행 기준 결과는 다음과 같다.

| endpoint | 자기 seed보다 양성 점수가 낮은 행 | 높은 행 | Δ점수 최솟값 | 최댓값 |
|---|---:|---:|---:|---:|
| AMES | 10 | 10 | −0.188295 | +0.177135 |
| hERG | 7 | 13 | −0.273022 | +0.490307 |
| DILI | 8 | 12 | −0.039711 | +0.223429 |
| ClinTox | 6 | 14 | −0.036954 | +0.089969 |

이는 일부 생성물에서 특정 모델 점수가 낮아지고 다른 생성물에서는 높아졌음을 보여준다. **양성 점수 감소를 실제 독성 감소나 안전성 입증으로 해석하지 않는다.** 서로 다른 endpoint의 점수를 합산해 검증되지 않은 안전성 종합점수를 만들지 않는다. 출발 구조에 비해 모든 측면이 개선되었다는 결론은 자료가 지지하지 않는다.

가산점에 제시할 의미는 **실제 선별 구조를 생성 모델 입력으로 연결하여 새로운 구조를 탐색하고, 출발 구조와 모델별 결과를 비교하며 한계를 분석했다는 점**이다. 연구 설계·실행·분석의 근거이며 약효 개선 또는 배점의 보장을 뜻하지 않는다.

