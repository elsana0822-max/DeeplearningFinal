# Codex 1단계 ZIP 검토 / 2026-12-02

이 문서는 사용자가 업로드한 `딥러닝기말프로젝트.zip`의 **실제 CSV·JSON을 별도로 열어 검산한 결과**이다. 기존 `experiment/results/`의 넓은 예비 BRAF 선별 결과와 섞지 않는다. 이 문서는 최종 Solar Pro4 보고서가 아니다.

## 확인된 수치
| 항목 | 실제 ZIP 자료 | 근거 |
|---|---:|---|
| CHEMBL5145 전체 활성 기록 | 25,898 | `activities_raw.csv` |
| IC50 endpoint 기록 | 11,017 | `ic50_row_audit.csv` |
| 엄격 V600E(동일 인간 단백질·신뢰도 9·binding B·single protein·= nM·RDKit 유효 등) | 499 | `ic50_v600e_candidates.csv` |
| 엄격 V600E 고유 분자 ID / RDKit 구조 | 472 / 472 | `ic50_v600e_candidates.csv`, `v600e_compound_audit.csv` |
| 엄격 V600E assay / 문헌 | 74 / 57 | `ic50_v600e_candidates.csv` |
| assay 내 반복 집계 | 490개 그룹 | `v600e_assay_level_preliminary.csv` |
| 비어 있지 않은 Murcko 골격 | 189 | `audit_summary.json` |
| 원본 검증 결과 | 24개 검사 passed=true | `verification_summary.json` |

자체 검산으로 확인된 공통 특성: 499행 모두 `V600E`, `P15056`, confidence `9`, `single protein format`, IC50 `=` `nM`. 다만 499행 중 **343행의 assay 설명에는 'unknown origin'**이라는 표현이 있어 실제 단백질 구성·실험 조건을 추가 확인해야 한다.

## 중요한 데이터셋 차이
- 기존 GitHub `experiment/results/audit_summary.json`의 **3,528행/2,755 고유 화합물**은 더 느슨한 *예비 선별* 결과다.
- 이번 Codex ZIP의 **499행/472 구조**는 신뢰도 9, 명시적 V600E 단백질 변이, single-protein 실험 형식 및 엄격한 데이터 품질 검사를 거친 **별도 데이터셋**이다.
- 두 숫자는 모순이 아니라 적용한 필터가 다르다. GNN을 실험할 때 하나의 정의를 선택하고 계산 입력 출처를 고정해야 한다.
- 490개 assay 단위 데이터에는 동일 구조의 assay 간 불일치가 있을 수 있다. ZIP 분석에 따르면 1 log 이상 차이 나는 구조는 3개이므로 해당 구조를 별도로 검토하거나 보수적으로 제외한다.
- `7P3V`의 B 체인에는 V600E 잔기 좌표가 관측되지만, A 체인은 598–614 미관측. `3IDP`도 V600E 구조이므로 WT 대조로 사용하면 안 된다.

## 완료 vs 미완료
**완료:** ChEMBL_37 타겟 데이터 수집, variant/endpoint/단위 감사, ID 집계, RDKit 구조 점검, PDB 7P3V·3IDP 메타데이터 조사, 캐시 오프라인 재검증.

**아직 없음:** 최종 assay 원문 표준화, 엄격 데이터셋의 외부 성능 검증, 용해도 MLP, GNN 학습, ADMET-AI, GNINA 재도킹, REINVENT, 최종 후보 선정, Solar Pro4 최종 보고서.

## 재현 자료 전달
업로드 ZIP은 `.venv-feasibility/` Windows 바이너리 환경과 대용량 API 원본·로그를 포함한다. **GitHub에 ZIP을 통째로 커밋하지 않는다.** 원본을 보존하면서 새 코드와 관련 데이터만 선택적으로 통합해야 한다. 동일한 이름의 기존 `src/audit_chembl.py` 등을 덮어쓰면 서로 다른 데이터 정책이 충돌할 수 있다.

프로젝트 진행을 위해 Codex 1단계 자료를 `DeeplearningFinal_Codex_stage1_compact.zip`으로 별도 정리했다(사용자가 이 대화에서 다운로드 가능). Colab의 **엄격 데이터용** 노트북은 이 ZIP에 담긴 `v600e_assay_level_preliminary.csv`를 사용한다.

## 재현 기준과 해석의 한계
- ZIP의 원본 수치 확인과 최종 생물학적 타당성 검증은 다르다.
- pIC50은 기록된 IC50로부터 계산한 수치이다. 도킹 에너지, 실제 효능, 안전성, 변이 선택성을 직접 의미하지 않는다.
- 소규모 구조 472개로 학습한 신규 GNN의 일반화 능력은 아직 검증되지 않았다. assay·문헌 단위 편향과 화학 scaffold 누출 모두 검토해야 한다.
- 최종 보고서는 **Solar Pro4**가 skill을 읽고 생성한다. 현재 `report/stage1_validation_summary.md`는 Codex 1단계 요약이며 최종 보고서가 아니다.
