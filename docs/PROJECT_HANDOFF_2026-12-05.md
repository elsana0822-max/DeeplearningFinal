# 최신 인수인계 — BRAF V600E 딥러닝 기말프로젝트

> **최신 상태는 2026-12-07 기준:** Mol2Mol 유사체19/20개와 같은 실행의 부모2/2개가 실제 GNINA에 성공했다(준비실패1,105poses,미처리0). [최신 재개 안내](RESUME_CHECKPOINT_2026-12-07.md)와 [도킹 결과·해석](MOL2MOL_GNINA_RESULTS_2026-12-07.md)을 우선한다. 아래의 미도킹·결과 수신 전 설명은 이 문서 작성 당시의 이력이다.

**최신 작업 상태는 [중단 후 재개 확인](RESUME_CHECKPOINT_2026-12-05.md)과 [상태 JSON](RESUME_STATE_2026-12-05.json)을 먼저 읽는다.** 이전 문서의 누적 갱신 중 남아 있던 “REINVENT 미실행”, “GNINA 원본 미보존”, “61/61이 최신” 문장을 현재 상태로 오인하지 않도록 이 진입점을 정리했다. 수정 전 전문은 [과거 인수인계 기록](archive/PROJECT_HANDOFF_BEFORE_RESUME_2026-12-05.md)에 보존했다.

## 과제와 실제 완료 상태

질환·표적은 BRAF V600E 변이 양성 흑색종이다. ChEMBL parent target CHEMBL5145는 V600E 전용 ID가 아니므로 assay 변이 근거를 확인한 엄격 데이터로 모델을 학습했다. 제출 폴더는 `experiment/`, `skill/`, `report/`; 최종 제출 보고서는 **Solar Pro4**가 Skill을 읽어 작성하며 본문11pt·20쪽 이내다.

| 집합·실험 | 현재 상태 | 근거 |
|---|---|---|
| ChEMBL37 실측 개발자료 | BRAF activity25,898 → IC50 11,017 → strict499행/472구조 → 교차assay 불일치3구조 제외 →469구조; split403/21/45 | `experiment/original_run_zips/`, `experiment/results/strict_v600e_rf/` |
| RF/GCN GNN | test45 MAE 각각0.831796/0.840512 pIC50 | `experiment/results/strict_v600e_rf/`, `experiment/results/gnn_strict_v600e/` |
| ESOL MLP | QC1116, test36 MAE0.872921 logS | `experiment/results/solubility_mlp/` |
| 독립 ChEMBL 라이브러리 | 첫3000 →2541 →1200/912scaffold; GNN·MLP·ADMET 완료 | `experiment/screening/independent_chembl/` |
| 실제 후보 도킹 |20/20 성공,100poses; 초기7개 리간드 준비 실패 후 재시도 성공 | `experiment/results/gnina_candidates_20/final_original/` |
| 계산상 우선 후보 | CHEMBL7312, CHEMBL266979 | `experiment/screening/independent_chembl/gnina_pilot/final_selection/` |
| REINVENT prior/TL/Mol2Mol | 적격74/58/20; 서로 다른 세 생성 작업 | `experiment/results/reinvent4_cpu/`, `reinvent4_tl_cpu/`, `reinvent4_lead_mol2mol/` |
| 최종 준비 검사 |71/71 PASS;114개 원본/78개 추가 검사 별도 | `experiment/results/final_submission_precheck/READINESS_STATUS.json` |
| 최종 보고서·새Solar 재생 | 미완료 | `report/SOLAR_PRO4_EXECUTION_GUIDE.md` |

## 사용자가 요청한 방법론·가산점 설명

[ChEMBL 표본 근거](CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md)는 최초 계산범위의 이유, 정확한 API offset, 무작위 추출이 아닌 점, 실제 필터459개 제외, 2541→1200의 순서·상한, 원본3000행 미보존과 저장1200행 재현 범위를 별도로 설명한다.

[REINVENT 구조 확장 근거](REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md)는 최종 두 구조를 실제 Mol2Mol seed로 사용한 결과와 후속 예측을 설명한다. 기존 prior74/TL58과 최종 seed Mol2Mol20은 입력과 실험 목적이 다르다. Mol2Mol20 모두 GNN·MLP·ADMET가 완료됐으며, 현재 상태·입체표기/연결성 기준·출발 구조 대비 ADMET 변화는 `experiment/results/reinvent4_lead_mol2mol/current_evidence/`에서 대조한다. 실제 개선이나 임상 안전성을 주장하지 않는다.

## 보존·재현 범위

원본 실험 ZIP8개와 GNINA98개 원본 파일,20개SDF/100poses, RF/GNN/MLP 실학습 결과와 BRAF TL 가중치는 GitHub에 있다. 새 CPU의 RF/GNN/MLP 재학습도 기록되어 있지만 모든 ADMET·REINVENT·GNINA를 새 환경에서 전부 반복한 것은 아니다. [세부 모델·자원 근거](MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md)와 [원래 후보 선정 기준](FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md)을 함께 읽는다.

전달용 ZIP은 최신 공개 근거와 원본ZIP을 포함하되 두 대형TL 가중치는 제외하며 정확한 커밋·해시·URL을 별도 목록으로 제공한다. 개인용 수업PDF 포함 ZIP과 공개용 ZIP은 동일한 파일이 아니다. [패키지 안내](../handoff/README.md).

## 재개 순서

1. 최신 clone 또는 검증된 ZIP에서 `docs/RESUME_CHECKPOINT_2026-12-05.md`와 `skill/screening-report/SKILL.md`를 읽는다.
2. 저장된 실험 결과와 최신 성공 매니페스트를 검산한다. 원본CSV의 생성 당시 미추론 상태문구와 실제 후속 예측 성공을 구분한다.
3. Solar Pro4에서 한국어 보고서를 작성하고, 새Solar 세션·새clone에서 주요 수치·분자ID·그림 출처가 일치하는지 재생 검증한다.
4. 누락이나 불일치가 있으면 해당 스킬·입력을 수정하고 재생성한다. 값을 임의로 채우지 않는다.
