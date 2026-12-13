# 중단 후 재개 — Mol2Mol 실제 도킹 수신·검산 완료

**최신 유효 상태: 2026-12-07.** 사용자 Colab에서 새 유사체 20개와 출발 구조 대조 2개를 모두 시도했다. 실제 도킹은 **유사체 19개+대조 2개 성공, 유사체 1개 준비 실패, GNINA 단계 실패 0개, 미처리 0개, 총 105 poses**다. 이번 근거의 복원·검산·기존 예측 통합이 완료됐으며 같은 결과를 얻으려고 Colab을 처음부터 다시 돌릴 필요는 없다. 이 문서는 지원용 인수인계이며 Solar 최종 보고서가 아니다.

## 먼저 읽을 자료

**보고서 필수 네 항목 보완:** `skill/screening-report/SKILL.md` 첫 부분과 `references/mandatory_sections.md`를 읽는다. 질병·타겟과 모델의 선정 이유, 두 최종 후보의 고리·작용기·입체화학, 구조 탐색 확장 방법을 필수 본문으로 요구한다. 실제 구조 설명 근거는 `experiment/screening/independent_chembl/gnina_pilot/final_selection/structure_evidence/`이며 `python scripts/build_final_candidate_structure_evidence.py`로 원본 SMILES에서 재생한다. Solar 보고서가 나온 뒤 실제 절·페이지·그림과 대응한 `report/REPORT_COVERAGE_AUDIT.md`를 작성해야 하며 아직 생성 전이다.

1. [현재 상태 JSON](RESUME_STATE_2026-12-07.json): 완료 범위·분모·출처·남은 작업.
2. [새 Mol2Mol GNINA 결과](MOL2MOL_GNINA_RESULTS_2026-12-07.md): 수신 ZIP 관계, 실제 실행 조건, 실패와 자기 출발 구조 비교.
3. [도킹 감사](../experiment/results/mol2mol_gnina_22/validation/audit.json)와 [20행 통합표](../experiment/results/mol2mol_gnina_22/analysis/integrated_20_analogue_scorecard.csv): 원본 SDF·CSV 검산과 GNN·MLP·ADMET 결합.
4. [ChEMBL 표본 근거](CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md)와 [Mol2Mol 생성 근거](REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md): 연구 설계와 제한.
5. [보고서 작성 스킬](../skill/screening-report/SKILL.md)과 [Solar 실행 안내](../report/SOLAR_PRO4_EXECUTION_GUIDE.md).

## 완료 결과와 구분할 이력

| 단계 | 현재 확인된 상태 |
|---|---|
| BRAF 개발·모델 | 469분자, train/validation/test 403/21/45. RF test MAE 0.831796, GNN 0.840512 pIC50. ESOL MLP test MAE 0.872921 logS. |
| 독립 ChEMBL 조사 | API 첫 연속 3,000건 → 적격 2,541 → 입력 1,200·scaffold 912. 무작위 표본이 아니며 당시 원본 3,000행 전체는 미보존. |
| 기존 후보 도킹 | 20개·100 poses. 선별 구조는 CHEMBL7312·CHEMBL266979. |
| 일반 생성 | prior 74개, BRAF train-only TL 58개. 이 두 집합의 GNINA는 미실시. |
| 두 선별 구조 출발 Mol2Mol | 20개 입체표기·18개 연결성·14개 scaffold. GNN·MLP·104열 ADMET 완료. |
| Mol2Mol 후속 도킹 | 생성 20개 중 19개와 새 대조 2개 성공. 0011 준비 실패를 포함해 모두 처리. 성공 유사체의 연결성은 17개. |
| 보고서·재생 | Solar Pro4 최종 보고서와 별도 새 Solar 세션 재생은 미완료. |

성공 유사체 19행 중 자기 출발 구조보다 rank1 affinity가 더 음수인 8행, CNN pose가 높은 3행, 두 방향 모두 해당하는 3행을 확인했다. 세 사례 모두 GNN 예측 pIC50는 낮다. 기존 GNN·logS 동시 상승 4행과 도킹 두 방향 동시 3행의 교집합은 0이다. 0002의 BRENK 2개, 0010의 높은 hERG 예측, 0008의 양수 rank1, 0011의 준비 실패를 결과에서 지우지 않는다.

## 다시 검산하는 순서

기존 원본·모델 근거 검산은 Solar 안내의 전체 절차를 따른다. 새 결과는 저장소 루트에서 다음 순서로 복원·검산한다.

```bash
python scripts/verify_mol2mol_gnina_results.py
python scripts/build_mol2mol_current_evidence.py
python scripts/analyze_mol2mol_gnina_results.py
```

원본 생성 CSV의 `NOT_DOCKED` 등은 당시 상태를 보존한 값이다. 현재 판단은 [current_evidence](../experiment/results/reinvent4_lead_mol2mol/current_evidence/)와 실제 도킹 감사를 함께 사용한다. **최신 소스 준비 검사는 91/91 PASS**이며 [READINESS_STATUS.json](../experiment/results/final_submission_precheck/READINESS_STATUS.json)의 상태는 `READY_FOR_SOLAR_SOURCE_EVIDENCE_NOT_FINAL_SUBMISSION`이다. 기존 원본 114개·추가 78개 검사와 새 Mol2Mol 감사 25개도 통과했다. 과거 71개 검사는 당시 범위이고, 파일 검산을 모든 모델·GPU 계산의 독립 재실행이나 최종 보고서 제출 완료라고 표현하지 않는다.

## 인수인계와 다음 실제 작업

현재 최신 전체 인수인계 경로는 [BRAF_V600E_2026-12-07_Report_Skill_Ready.zip](../handoff/BRAF_V600E_2026-12-07_Report_Skill_Ready.zip)이다. 포함 범위·체크섬은 패키지 매니페스트를 확인하며, 이전12/07 Mol2Mol_Docking_Verified ZIP에는 이번 필수 네 항목 보완 전 Skill이 있다. 이전12/06 ZIP은 도킹 실행 준비 당시 자료다. [handoff 안내](../handoff/README.md)를 함께 읽는다. 기존 도킹 결과 게시 커밋은 `9d09f13394bb35c0cb23b00b5fd251c29a7678fc`이며 새 Skill과 패키지의 게시 식별자는 별도 매니페스트를 따른다.

남은 필수 작업은 **Solar Pro4가 스킬과 검산된 실제 근거를 읽고 한국어 최종 보고서를 직접 생성하는 것(본문 11pt, 총 20쪽 이내)**과 **별도의 새 Solar 세션·새 clone에서 보고서 재생을 확인하는 것**이다. 새 도킹 결과가 있어도 실측 약효·안전성 검증 완료로 쓰지 않는다. 문서화된 준비 실패는 결과로 보고하고, 원본·ID·해시 불일치나 필수 근거 누락은 해결한 뒤 최종 보고서를 생성한다.


## Latest verified update 2026-12-14 (supersedes older status)
{
  "audit_run": 49130116880,
  "original_files": 82,
  "integrity_checks": 114,
  "pre_solar_checks": 78,
  "mol2mol_checks": 25,
  "gnina_files": 98,
  "archive_conflicts_resolved": 20,
  "submission_format": "DOCX",
  "revised_solar_report": "pending",
  "fresh_solar_replay": "pending",
  "historical_3000_raw": "not preserved",
  "new_figure": "report/figures/independent_screening_flow.png"
}
Read current SKILL and execution guide. Historical report builders are not the official Solar authoring path.
