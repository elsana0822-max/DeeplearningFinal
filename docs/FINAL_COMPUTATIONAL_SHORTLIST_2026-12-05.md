> **GNINA source archived — 2026-12-05 verified update:** 원본 ZIP 145,849바이트, SHA256 `4efab4bffc2ccc3d29329c2c14ae7042e7273e7575dbfe1fd333ba54dc87d2a0`, 98개 원본 자료/20개 도킹 SDF/100개 포즈 검산 완료. GitHub fresh-checkout의 원본 114개와 추가 78개 검증 통과. 전체 모델 재학습이나 Solar 보고서 재생성 테스트는 별도 단계임. [실제 성공한 검사](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47520567951).

# BRAF V600E — 다중 모델 통합 후보 선정 결과 (2026-12-05)

> **2026-12-07 후속 상태:** 이 문서는 기존20개에서 선정한 CHEMBL7312·CHEMBL266979의 근거다. 이후 두 구조를 직접 입력한 Mol2Mol 유사체19개+대조2개 도킹이 실제 성공했으며 1개는 준비실패다. [후속 결과](MOL2MOL_GNINA_RESULTS_2026-12-07.md)와 [최신 소스 준비91/91 PASS](../experiment/results/final_submission_precheck/READINESS_STATUS.json)를 함께 읽는다. 새 도킹만으로 기존 두 후보를 자동 교체하거나 실측 약효가 확인됐다고 표현하지 않는다.

> **상태: COMPUTATIONAL FOLLOW-UP PRIORITY, not experimentally validated hit.** 교수 과제의 모델 기반 Virtual Screening 단계에서 추려낸 **컴퓨터 계산상 우선 검토 후보**이며, 실측 BRAF V600E 저해 활성·임상 효능이나 독성 안전성을 입증하지 않는다. 아래의 기준은 **20개 시험군을 설명하기 위한 탐색적 기준**으로, 통계적으로 보정된 최적 절단값이나 절대 합격 조건이 아니다.

**ChEMBL 3,000개 표본에 대한 상세 방법론·선택 편향 설명:** [실제 API offset·Ro5·scaffold·자원 제약의 근거](CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md). 이 3,000개는 무작위 대표표본이 아닌 API 첫 6개 연속 페이지이고, 전체 292만 분자 전수조사가 아니다.

## 0. 어떤 계산이 실제로 완료됐나?

- ChEMBL BRAF V600E 실측 IC50 자료로 엄격 선별한 469개 구조 개발용 데이터; GNN 회귀(테스트 MAE **0.8405 pIC50**)와 RF(0.8318)를 동일한 45개 scaffold-held-out 테스트 구조로 비교함.
- ESOL 실측 logS 데이터로 MLP를 학습함(ESOL 테스트 MAE **0.8729 logS**). 신규 BRAF 화합물 logS는 **측정값이 아닌 예측값**임.
- ChEMBL 일반 분자 API 초기 3,000개 고정 구간에서 학습 화합물 및 기존 BRAF 측정 분자 ID·SMILES를 배제하고 Ro5/scaffold 다양성을 고려해 1,200개 독립 라이브러리 구성. **전체 ChEMBL 292만 개를 스크리닝한 것은 아님**.
- 신규 1,200개에 실제 기존 GNN, MLP, ADMET-AI v2.0.1을 적용. 20개 대표 골격의 구조를 선택해 7P3V BRAF V600E GNINA v1.3.3 도킹. 처음 13개 성공, RDKit MMFF 최적화 미수렴 7개를 maxIters=2000으로 재준비한 후 **최종 20/20 성공, 100개 실제 GNINA pose** 검증.
- 이제 이 20개 화합물의 서로 다른 모델 출력을 **원시값 그대로 합산하지 않고**, 항목별 표식과 조건 민감도로 비교하는 CPU-only 분석을 시행함.

## 1. 선택 기준과 실제 계산 수치

**사용한 비교 입력** `experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv`. 20개 화합물 각각의 ID·SMILES·scaffold·GNINA 첫 pose + GNN pIC50 + ESOL MLP logS + ADMET 특성 13개.

모델 간 척도가 다른 점을 고려해 다음 **7개 탐색적 flag**로 분류함. 모두 참이면 `BALANCED_FOLLOWUP_PRIORITY`; 하나만 만족하지 않으며 ADMET 네 위험 관련 점수의 최댓값이 0.70 미만일 때 `CONDITIONAL_FOLLOWUP`. 그 외는 `OTHER_REVIEW`. 해당 기준은 실험적으로 보정된 절대 통과선이 아니며, **저장된 결과에 적용한 탐색적 분류 규칙**이다. 사전등록하거나 임상 검증한 기준이 아니다. 1,200개에서 도킹 입력20개를 고른12/4/4 사전 선별과, 저장된20개 결과에 이 규칙을 적용해2개를 우선 분류한 단계를 구분한다.

| 기준 | 우선 검토 표식 조건 | 결과 해석 주의 |
|---|---|---|
| GNINA 경험적 도킹 점수 | minimizedAffinity ≤ −6.5 kcal/mol | Vina 계열 추정 점수, 실측 결합 에너지 아님 |
| CNN pose score | ≥ 0.70 | GNINA가 예측하는 자세의 품질 지표, 측정값 아님 |
| ESOL MLP predicted logS | ≥ −5.0 | BRAF 영역의 실제 용해도 오차 보정 안 됨 |
| ADMET-AI AMES·hERG·DILI·ClinTox | 각각 0.50 미만 | 모델의 해당 positive class 점수, 실제 독성 판정 아님 |
| 구조 경고 | PAINS alert=0, BRENK alert≤1 | 구조적 주의 표시만으로 탈락을 확정하지 않음 |
| QED | ≥0.35 | RDKit 기반 약물 유사성 기술자, 약물 효능이 아님 |
| Ro5 위반 | ≤1 | 약물 유사성 참고 규칙, 예외 존재 |

**기본 조건에서는 정확히 2개가 모든 기준 충족**: `CHEMBL7312`, `CHEMBL266979`.

**임계값 민감도 시험(동일한 20개, 원본 데이터 그대로):**
- 엄격 조건(affinity ≤−7.0, pose ≥0.75, logS ≥−4.5, 위험 분류 점수 각각 <0.45): **1개** (`CHEMBL266979`).
- 기본 조건: **2개** (`CHEMBL7312`, `CHEMBL266979`).
- 완화 조건(affinity ≤−6.0, pose ≥0.65, logS ≥−5.5, 위험 분류 점수 각각 <0.55): **3개** (`CHEMBL266979`, `CHEMBL7312`, `CHEMBL6502`).
- 위 보정은 **임계값 민감도를 보여주는 계산이지, 임상 기준을 새로 발견했다는 주장이 아니다**.

## 2. 우선 검토 화합물의 상충하는 장점

| 지표 | CHEMBL7312 | CHEMBL266979 |
|---|---:|---:|
| SMILES | `CC(C)(C)NCC(O)COC(=O)C1CCCC1` | `CCCCC(C)(O)C/C=C/[C@H]1[C@H](O)CC(=O)[C@@H]1CC/C=C\CCC(=O)OC` |
| 분자량 (Da) | 243.347 | 380.525 |
| GNN 예측 pIC50 | 10.14251 | 10.21705 |
| ESOL MLP 예측 logS | **−2.20648** | −4.26474 |
| GNINA 첫 pose affinity (kcal/mol) | −6.84746 | **−7.74104** |
| GNINA 첫 pose CNNscore | 0.72115 | **0.82454** |
| ADMET-AI hERG 분류점수 | **0.24933** | 0.38159 |
| ADMET-AI DILI 분류점수 | **0.02189** | 0.09745 |
| ADMET-AI AMES 분류점수 | **0.07089** | 0.33121 |
| QED | **0.71791** | 0.39805 |
| PAINS / BRENK alerts | 0 / **0** | 0 / 1 |
| 미지정 입체중심 수 | 1 | 1 |
| 최대 Morgan similarity (469개 개발 세트 대비) | 0.14943 | 0.14141 |
| 5I4 reference와 4 Å 단백질 접촉 잔기 공통 수 | 9 | **14** |
| 참조 5I4 접촉 잔기 Jaccard | 0.4286 | **0.7000** |

**실용적인 잠정 해석:**
- `CHEMBL7312`를 **물성·ADMET 균형 측면의 1차 후속 검토 후보**로 표기. 도킹 포즈 신뢰도 CNNscore는 0.721, Affinity −6.847로 중간 정도의 결과. BRENK/PAINS 경고가 없고 logS/QED 및 hERG/DILI 예측이 상대적으로 유리함.
- `CHEMBL266979`를 **구조적 포켓 결합 가능성 관점의 대안 후보**로 표기. 두 지표에서 상대적으로 유리한 GNINA 결과를 보이고, 5I4 native 19개 접촉 잔기 중 14개와 4 Å 기하학적 접촉이 겹침. 반면 QED/예측 용해도는 낮고 BRENK 경고 1개 존재.
- **하나를 임상적으로 '최종 신약'이라고 선언하지 않는다.** 강한 GNN pIC50는 실측과 무관하고 개발 세트와 구조적 유사도가 매우 낮아 외삽 위험이 큼.
- `CHEMBL6435`는 도킹 affinity가 −8.82084로 가장 음수지만 CNNscore 0.45689, MLP logS −5.8196, hERG 0.7664, QED 0.2407로 여러 지표 사이 상충을 보여 주는 비교 사례다. **Vina 점수가 가장 낮은 물질을 자동 채택하지 않는다.**

### 최종 두 후보의 구조 설명에 사용할 검증 자료

필수 보고 항목인 구조 설명은 위 수치표와 그림을 제시하는 데서 끝나지 않는다. `scripts/build_final_candidate_structure_evidence.py`와 [구조 근거 README](../experiment/screening/independent_chembl/gnina_pilot/final_selection/structure_evidence/README.md), 같은 폴더의 `structure_descriptors.csv`·`structure_details.json`·`manifest.json`으로 두 ID와 SMILES를 대조하고, 실제 기능기·고리·입체표기·물성 차이를 설명한다. 2D 그림은 [priority_2D_structures.png](../experiment/screening/independent_chembl/gnina_pilot/final_selection/priority_2D_structures.png)를 사용하며 원본과 그림의 해시는 매니페스트에서 확인한다. 미지정 입체중심은 그대로 밝히고 이름이나 기능기를 추측해 붙이지 않는다. [필수 네 항목 지침](../skill/screening-report/references/mandatory_sections.md)을 따른다. 구조에서 관찰한 특징이나 기하학적 접촉을 실제 BRAF 저해 기전의 증명으로 해석하지 않는다.

## 3. 결합 포켓의 기하학적 확인 (GPU 불필요)

실제 사용자 업로드 `DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`의 수용체 `receptor_B.pdb`와 각 화합물의 **rank-1 `docked_poses/*.sdf`**를 읽고, heavy atom 사이 **4 Å 이내** 접촉 잔기를 계산함. 20개 중 형상 충돌 의심(heavy atom 거리 1.8 Å 미만) 0개. `CHEMBL7312`는 단백질 잔기 11개와, `CHEMBL266979`는 15개와 4Å 이내 접촉. 공결정 리간드 5I4의 접촉 잔기 19개 중 중복되는 잔기는 각각 9, 14개.

이것은 **실제 수소결합 확인, 결합 자유에너지, 활성/선택성의 증거가 아니다.** 단백질 고정·프로톤화 선택·입체화학 미지정 등 구조 조건에 한계가 있음. `src/analyze_gnina_contact_geometry.py`로 원본 ZIP에서 재계산 가능.

## 4. 과학적/재현성 제약

- **최우선:** 독립 스크리닝 라이브러리는 ChEMBL 분자의 고정 첫 3,000개 표본 중 1,200개를 택했으므로 화학 공간의 편향을 설명해야 함. 생성형 REINVENT4 **사전학습 RNN sampling 및 BRAF strict train-only 전이학습은 이후 실제 실행·성공**했고, 기존 스크리닝 최종 후보 2개와는 **별도의 생성 분자 집합**으로 분석했다. 기존 후보를 직접 입력으로 한 Mol2Mol20 생성·GNN/MLP/ADMET과 후속19유사체+2대조 도킹 성공은 별도 실험으로 검산됐다. 생성·예측·도킹 성공과 생물학적 검증을 구분한다.
- **GNN 외삽:** 원래 469개 개발 셋의 GNN 테스트 MAE ≈0.84 pIC50. 20개 새로운 구조와 모델 학습 분자들의 Tanimoto similarity가 0.1~0.3으로 낮음. 높은 예측 pIC50를 실험 활성으로 표현하면 과장이다.
- **MLP 외삽:** ESOL에서의 logS 정확도는 BRAF 후보에서의 정확도를 보장하지 않음.
- **안전성:** hERG/AMES/DILI/ClinTox 값은 ADMET-AI 분류 모델 출력이지 실측 유해성의 확인이 아님. 임계값 0.50은 참조용 기준일 뿐 이 샘플에서 성능이 교정된 것은 아님.
- **원본 보존:** `experiment/results/gnina_candidates_20/`에는 FinalAfterRetry 결과의 요약 CSV 및 모든 pose score가 있음. **GNINA 재시도 원본 ZIP과 실제 도킹 SDF 20개·준비 SDF 20개·GNINA 로그 원본이 GitHub에 완전 보존되었다.** 원본 ZIP은 `experiment/original_run_zips/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`, 무손실 복원본은 `experiment/results/gnina_candidates_20/final_original/`에 있다. 이 보존·검산은 저장된 원본의 재현 근거이며, 모든 모델의 독립 재학습이나 GPU 도킹 재실행을 대신하지 않는다.
- **보고서:** `skill/screening-report/SKILL.md`를 읽힌 **Solar Pro4**에서만 최종 보고서 생성(11pt, 20페이지 이하). 문체 수정은 Skill 조정 후 재생성.

## 5. 실행과 산출물

```bash
python -m pip install rdkit pandas numpy scikit-learn matplotlib
python src/select_multimodel_shortlist.py --root .
```

출력:
- `experiment/screening/independent_chembl/gnina_pilot/final_selection/20_compounds_evidence_flags.csv`
- `balanced_followup_shortlist.csv` (2개)
- `cutoff_sensitivity.csv`, `shortlist_manifest.json` (기준·입력 해시)
- `gnina_two_score_comparison.png`, `20_compound_evidence_matrix.png`, `priority_2D_structures.png`
- `gnina_top1_contact_geometry.csv` (원본 SDF에서 별도로 재계산)
- GitHub Actions `compute_final_shortlist.yml`을 원격 CPU에서 실행한 **성공 기록**.

### 방법 관련 공식 링크
- GNINA 도킹 점수/pose rescoring: https://github.com/gnina/gnina
- GNINA CNNscore/CNNaffinity 정의: https://github.com/gnina/gnina/issues/259
- ADMET-AI 출력의 분류/회귀/백분위 설명: https://admet.ai.greenstonebio.com/
