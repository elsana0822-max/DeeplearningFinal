## UPDATE 2026-12-05 — GNINA raw archived and fresh-checkout PASS

**This update supersedes the older 2026-12-04 pending-status paragraphs below.** Completed: all 20 independent selected compounds docked with GNINA, all 100 poses independently checked; **exact FinalAfterRetry ZIP** archived and **98 original source files** extracted to `experiment/results/gnina_candidates_20/final_original/` (original SHA256 pinned). The fresh GitHub checkout succeeded for original **114 integrity tests plus 78 additional pre-Solar tests**, workflow run `47520567951`. Exploratory shortlist CHEMBL7312/CHEMBL266979 is supported by true GNN/MLP/ADMET/GNINA outputs and 20/100 poses, not experimental pharmacology.

**Still outside checked scope:** complete independent model retraining and GNINA redocking, optional de novo REINVENT experiment, any new external sample assay validation, and **Solar Pro4 final DOCX/PDF generation plus a new Solar replay**. These are not to be marked completed. Review the archived raw data, `skill/screening-report/SKILL.md` and current `docs/PROJECT_HANDOFF_2026-12-05.md` before writing the report.

---

# 무엇이 실제로 끝났는가 — 2026-12-04

- **완료:** Codex ChEMBL BRAF 활성 데이터 수집, strict V600E 499 records/472 unique structures, conflict filtering to 469 distinct structures; 403/21/45 scaffold split; RF and GNN pIC50 tests; ESOL MLP logS training + 469 BRAF predictions; ADMET-AI 469 × 104 output properties; GNINA `7P3V/5I4` reference-ligand redocking with top1 RMSD 0.407596 Å.
- **이번에 추가 완료:** 원본 결과 ZIP 6개가 가진 실제 CSV/모델 체크포인트/PNG/SDF/PDB를 추출·SHA256 검산, `scripts/verify_all.py` 총 114개 무결성 검사 통과, 기존 BRAF activity 기반 *retrospective smoke test* 3,365개 구조(188 아닌 2,616 Murcko scaffolds; Ro5<=1, 학습 SMILES 중복0) 생성. 후자는 새로운 BRAF 미측정 후보군이 아니라는 점 명시.
- **남음(필수):** (A) BRAF에 대해 실험된 기록이 없는, 독립적인 일반 ChEMBL 화합물 라이브러리 확보, 후보 구조 선별; (B) 후보에 실제 GNN/MLP/ADMET 추론, GNINA 도킹; (C) 사전 정의된 선택 기준으로 후보 ID·분자 그림과 결과를 남기기; (D) 기존 실험 파일과 재현 지침 GitHub 완전 반영; (E) Solar Pro4로만 최종 11pt, 20쪽 이하 문서 생성 및 새 clone 검증.
- **선택(가산점 가능):** REINVENT 등으로 새로운 구조를 만들고 기존 후보와 비교. 자원·실행 실패 시 숨기지 말고 기록.
- **추가 CPU 코드:** `src/build_candidate_library.py`는 ChEMBL 공개 API에서 여러 고정 offset 구간의 *전체 ChEMBL 일반 분자* 목록을 가져와, 해당 ChEMBL release의 **CHEMBL5145 측정 이력이 있는 분자를 전부 ID/구조 기준으로 제외**하고, RDKit Ro5 <=1, nonempty Murcko scaffold, 최대 2개/골격으로 남김. 아직 현재 컨테이너가 인터넷 DNS를 사용하지 못해 **실제 일반 ChEMBL 라이브러리의 API 실행 결과는 없음**. GitHub Actions/온라인 Colab에서 실행하고 오류가 나면 실패 기록 그대로 보존해야 함.

## 보관 원칙
- `experiment/original_run_zips/`는 원본 사용자 제출 결과의 정확한 아카이브. `ARTIFACT_MANIFEST.csv`에 SHA256 기록.
- 전체 raw Codex ZIP (`딥러닝기말프로젝트.zip`, 수십 MB, Windows `.venv-feasibility` 수천 파일)은 보관하되 **GitHub에 통째로 업로드하지 말 것**. 모델 코드/메타데이터와 중요 원본 CSV만 추려 넣는다.
- GPU를 개인 노트북(16GB)에 강제로 설치하지 않는다. CPU 필터링/시각화/Skill은 노트북이나 GitHub Actions, GNN·GNINA·REINVENT는 Colab hosted 혹은 학교 컴퓨터.
- 어떤 보고서도 이 파일만을 근거로 **선정 완료**라고 적지 않는다. 아직 신규 독립 화합물 도킹과 최종 선정이 없다.