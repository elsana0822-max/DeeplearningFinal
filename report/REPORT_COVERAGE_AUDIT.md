# REPORT_COVERAGE_AUDIT.md — Solar Pro4 최종 보고서 검증 기록

> **상태: 첫 작성 산출물 보존, 최신 파일 검수 및 새 세션 재생 미실행.**
> 이 파일은 `report/final.docx` 및 `report/final.pdf` 생성 후 작성된 커버리지 감사 기록이다.
> 새 세션 재생은 별도의 Solar Pro4 세션에서 동일한 Skill을 사용해 재생성 후 확인해야 한다.

## 기본 정보

| 항목 | 값 |
|---|---|
| 보고서 파일 | `report/final.docx` (973,420 바이트), `report/final.pdf` (1,387,823 바이트) |
| 작성 모델 | Solar Pro4 |
| 작성 세션 | 첫 작성 세션 (별도 새 세션 재생 미실행) |
| 본문 글자 크기 | 11pt 고정 (H1 12pt, H2 11pt 굵게, 표 9.5pt, 그림·표 출처 캡션 9pt, 참고문헌 9.5pt) |
| 전체 분량 | DOCX 기준 약 9~13쪽 추정 (본문 11pt, 그림 10개·표 17개 포함, 표지·참고문헌 포함 최대 20쪽 이내) |
| 언어 | 한국어 |
| 근거 저장소 | https://github.com/elsana0822-max/DeeplearningFinal (commit a6ccdab24c0d0b122d440578cee12b75fe99ae4a 기준) |

> **참고:** 실제 페이지 수는 PDF 렌더러에서 확인해야 정확한 값을 확정할 수 있다.
> 여기서는 DOCX 문단·그림·표 개수와 본문 문자 수로 추정한 값이며, 확정값으로 쓰지 않는다.
> PDF 파일은 보고서 레이아웃 참고용이다.

## 필수 네 항목 커버리지

### ① 질병 및 타겟 단백질 선정

| 항목 | 내용 |
|---|---|
| 실제 절 | §1. 질병 및 타겟 단백질 선정 (§1.1·§1.2·§1.3) |
| 추정 페이지 | 약 1~2쪽 (표지 다음 첫 본문 절) |
| 관련 그림·표 | 표 1 (질병·타겟·구조 기본 정보) |
| 근거 경로 | `skill/screening-report/references/target_profile.md`; `experiment/source_codex37/structure_chain_audit.csv`; `structure_audit.json`; `assay_variant_audit.csv`; `experiment/results/gnina_redocking/` (5I4 redocking RMSD) |
| 포함 내용 | BRAF V600E 변이 양성 흑색종 선정 이유, BRAF–MEK–MAPK 신호와 NCI 출처, 활성 자료(parent CHEMBL5145)와 공결정 구조 동시 활용 가능성, PDB 7P3V chain B·5I4 선택 근거, chain B residue 600 GLU 확인, 기준 리간드 재도킹 RMSD 0.407596 Å, 일반 BRAF parent ≠ V600E 특이 취급 금지 명시 |

### ② Virtual screening 모델 선정

| 항목 | 내용 |
|---|---|
| 실제 절 | §2. Virtual Screening 모델 선정과 실제 결과 (§2.1~§2.5) |
| 추정 페이지 | 약 3~4쪽 |
| 관련 그림·표 | 표 2·3·4·5, 그림 1 (RF vs GNN), 그림 3 (5I4 redocking RMSD) |
| 근거 경로 | `docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md`; `experiment/results/strict_v600e_rf/rf_baseline_metrics.json`; `experiment/results/gnn_strict_v600e/gnn_metrics.json`; `experiment/results/solubility_mlp/solubility_mlp_metrics.json`; `experiment/results/admet_ai/`; `experiment/results/gnina_redocking/`; `experiment/results/gnina_candidates_20/`; `experiment/results/reinvent4_cpu/generation_qc_manifest.json`; `experiment/results/reinvent4_tl_cpu/generation_qc_manifest.json` |
| 포함 내용 | RF·GCN GNN·ESOL MLP·ADMET-AI·GNINA·REINVENT4 6개 모델의 입력·출력·역할·선정 이유·보완 관계·계산 자원·실제 검증 결과. GNN test MAE(0.8405)가 RF(0.8318)보다 높았다는 결과 명시. ADMET 104열을 104개 독립 모델로 세지 않음. RF는 고전 ML 비교 모델로 구분. 16GB Windows·원격 CPU·Colab GPU 역할 분담 설명 |

### ③ 최종 후보 물질의 구조와 선정 과정

| 항목 | 내용 |
|---|---|
| 실제 절 | §3 + §4 (§3.1~§3.4, §4.1~§4.3) |
| 추정 페이지 | 약 3~4쪽 |
| 관련 그림·표 | 표 6·7·8·9·10·11, 그림 2 (ChEMBL funnel), 그림 4 (두 후보 2D 구조), 그림 5 (GNINA 두 점수 비교) |
| 근거 경로 | `docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md`; `experiment/screening/independent_chembl/gnina_pilot/final_selection/balanced_followup_shortlist.csv`; `pilot_20_complete_multimodel_after_retry.csv`; `20_compounds_evidence_flags.csv`; `cutoff_sensitivity.csv`; `gnina_top1_contact_geometry.csv`; `experiment/screening/independent_chembl/gnina_pilot/final_selection/structure_evidence/README.md`, `structure_descriptors.csv`, `structure_details.json`, `manifest.json`; `priority_2D_structures.png`; `gnina_two_score_comparison.png` |
| 포함 내용 | ChEMBL 3,000 → 적격 2,541 → 1,200/912 scaffold → 도킹 대상 20개 → 우선 검토 2개로 좁힌 과정과 기준. 1,200→20의 12/4/4 선정과 7개 탐색적 flag 구분. 엄격·기본·완화 민감도(1/2/3개). CHEMBL7312·CHEMBL266979의 실제 SMILES·2D 구조·작용기·입체화학·예측 지표 비교표·접촉 분석. 두 구조의 고리·에스터/아민/알코올·cyclopentanone·methyl ester·C=C·지정/미지정 입체중심 설명. 계산상 우선 검토 후보로 표현, 약효·안전성 주장 금지 |

### ④ 분자 구조 탐색 범위를 넓힌 방법 (REINVENT4)

| 항목 | 내용 |
|---|---|
| 실제 절 | §5 (§5.1~§5.6) |
| 추정 페이지 | 약 3~4쪽 |
| 관련 그림·표 | 표 12·13·14·15·16·17, 그림 6 (prior 생성 2D), 그림 7 (prior GNN·logS 산포), 그림 8 (Mol2Mol seed+유사체 2D), 그림 9 (Mol2Mol 도킹 delta), 그림 10 (3개 사례 지표 상충) |
| 근거 경로 | `docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md`; `docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md`; `experiment/results/reinvent4_cpu/generation_qc_manifest.json`, `generated_qc_candidates.csv`, figures/; `experiment/results/reinvent4_tl_cpu/generation_qc_manifest.json`, `generated_qc_candidates.csv`; `experiment/results/reinvent4_lead_mol2mol/mol2mol_generation_manifest.json`, `lead_seeded_analogue_candidates.csv`, `current_evidence/audit.json`, `report_figures/`; `experiment/results/mol2mol_gnina_22/validation/audit.json`, `analysis/summary.json`, `analysis/integrated_20_analogue_scorecard.csv`, `analysis/three_docking_improved_tradeoffs.csv`, `analysis/figures/` |
| 포함 내용 | prior 74개(비조건부, 공식 checkpoint SHA, 72 scaffold, GNN·MLP·ADMET 완료, GNINA 미실시); BRAF train-only TL 58개(같은 RNN, 293 SMILES train, 2 epochs, 56 scaffold, GNN·MLP 완료, ADMET·GNINA 미실시); Mol2Mol 20개(두 후보 직접 입력, 80출력→20유사체/14scaffold, 7312유래13·266979유래7, 18연결성·20입체표기, GNN·MLP·ADMET 완료, GNINA 19유사체+2대조 성공·1준비실패·105poses); 자기 seed 대비 도킹 비교 8/3/3, 두 방향 동시 3개, GNN·logS 동시상승 4행과의 교집합 0, 지표 상충(0001·0002·0010), M2M_CHEMBL7312_0008 양수 rank-1, M2M_CHEMBL7312_0011 준비실패, prior·TL·Mol2Mol 구분, 152/150개 해석의 한계 명시 |

## 누락된 항목 및 주의점

- **새 Solar Pro4 세션 재생:** 미실행. 첫 작성 세션 결과이며, 별도 새 세션에서 동일 Skill로 재생성 후 일치 확인이 필요하다.
- **REPORT_COVERAGE_AUDIT.md 작성 시점:** 첫 보고서 생성 후 작성되었으며, 새 세션 재생 완료 후 갱신해야 한다.
- **PDF 렌더링 확정 페이지 수:** 현재 PDF 뷰어에서 확인하지 않았으므로 추정값으로만 표기한다. 렌더링 후 실제 페이지 수·본문 11pt·그림 잘림을 확인해 갱신한다.
- **수치 범위:** 이전 작성 세션의 검토 기록이다. 최신 DOCX/PDF의 원본 수치 대조는 독립적으로 재검증해야 한다.

## 수치 대조 확인 목록

| 확인 항목 | 실제 값 (저장소 근거) | 보고서 반영 여부 |
|---|---|---|
| RF test MAE | 0.831796 pIC50 | 반영 (표 3: 0.8318) |
| GNN test MAE | 0.840512 pIC50 | 반영 (표 3: 0.8405) |
| ESOL MLP test MAE | 0.872921 logS | 반영 (표 4: 0.8729) |
| 5I4 redocking RMSD | 0.407596 Å | 반영 (§1.3, 그림 3) |
| ChEMBL API 3,000 → 적격 2,541 → 1,200/912 | 3,000·2,541·1,200·912 | 반영 (표 7) |
| 기존 도킹 20개/100poses | 20/20 성공·100poses | 반영 (§3.3) |
| Mol2Mol 도킹 22입력·21성공·1실패·105poses | 22·21·1·0·0·105 | 반영 (표 15) |
| prior 74개/72scaffold, TL 58개/56scaffold, Mol2Mol 20개/14scaffold | 74/72·58/56·20/14 | 반영 (표 12) |
| 전체 생성 합계 152개(입체표기)/150개(연결성) | 152·150 | 반영 (§5.4) |
| Mol2Mol 자기 seed 대비 도킹 8/3/3·교집합 0 | 8·3·3·0 | 반영 (§5.6, 표 16) |
| M2M_CHEMBL7312_0008 rank-1 +6.64231 | +6.64231 | 반영 (§5.6) |
| M2M_CHEMBL7312_0011 준비 실패 | 6회 ETKDG 실패 | 반영 (§5.6) |
| CHEMBL7312 SMILES | CC(C)(C)NCC(O)COC(=O)C1CCCC1 | 반영 (표 11, §4.2) |
| CHEMBL266979 SMILES | CCCCC(C)(O)C/C=C/[C@H]1[C@H](O)CC(=O)[C@@H]1CC/C=C\CCC(=O)OC | 반영 (표 11, §4.3) |

## 기존 자료 보존 확인

- 기존 실험 파일은 기준 커밋 05aea840 대비 수정·삭제되지 않았고 source_codex37 자료 20개가 추가되었다. SKILL.md는 서식 및 재현성 지침이 갱신되었다.
- 새로 생성된 파일: `report/final.docx`, `report/final.pdf`, `report/REPORT_COVERAGE_AUDIT.md`, `report/figures_split/` (그림 분할 보조 파일).
- DOCX와 PDF는 별도 생성 코드가 존재하므로 최신 두 파일의 내용 일치는 미확인이다.

## 남은 작업

1. **PDF 렌더링 확인:** PDF 뷰어에서 실제 페이지 수·본문 11pt·그림/표 잘림·가독성 확인 후 필요 시 DOCX 조정.
2. **새 Solar Pro4 세션 재생:** 별도 새 clone + 새 Solar Pro4 세션에서 `skill/screening-report/SKILL.md`를 읽고 `report/final.docx` 재생성 → 핵심 수치·구조·그림 근거 일치 확인 → 불일치 시 Skill 또는 검산 코드 수정 후 재생성.
3. **GitHub 반영:** DOCX/PDF 및 감사 기록은 이미 업로드되었다. 최종 검수 후 갱신 필요.

## 2026-12-13 갱신 주의
위 절별 페이지·그림 번호·파일 크기는 이전 작성 세션 기록으로, 최신 파일의 확정 감사 결과가 아니다. 별도 표지 금지 지침과 실제 레이아웃 일치 여부, 분할 그림의 실제 삽입 여부를 렌더링 후 확인한다. Solar 사용 한도로 독립 재생은 보류 중이다.

## 2026-12-13 실물 보고서 검토 후속 조치
`report/REPORT_REVISION_REVIEW_2026-12-13.md`와 SKILL.md의 최신 재생성 규칙을 반드시 확인한다. 사용자 제공 15쪽 DOCX에서 그림1 데이터-캡션 불일치, REINVENT 도킹 표기 오류, 분할 그림 미적용을 확인했다. 기존 final 파일은 보존된 초안이며 수정 완료본이 아니다. 수정 보고서 생성과 실제 렌더링, 원본 대조, DOCX/PDF 일치 및 독립 Solar 재생은 미완료다.
