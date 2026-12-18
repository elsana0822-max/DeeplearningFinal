---
name: screening-report
description: Reproduce and verify the actual BRAF V600E drug-screening evidence and generate a concise, source-grounded Korean final report using Solar Pro4 only; stop instead of inventing missing results.
---

# BRAF V600E 심층학습 기말프로젝트 — Solar Pro4 최종 보고서 재생 스킬

> **현재 유효 상태는 이 문서의 아래 내용 하나로 확정한다.** 초기 GNINA 실패·13/20 성공 및 12/2 인수인계 기록은 역사를 설명하는 자료이고 최종 상태를 덮어쓰지 않는다. 변경된 데이터가 있으면 반드시 재검산한 후 이 Skill을 갱신한다.

## 2026-12-18 독립 검산 완료: 보고서에 반드시 사용할 추가 근거

`experiment/report_evidence_2026-12-18/`의 [README](../../experiment/report_evidence_2026-12-18/README.md), `audit.json`, `independent_structure_audit.json`, `three_analogue_comparisons.csv`, `VERIFIED_REFERENCES.md`를 먼저 읽는다. 실제 검산 실행은 https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/50258566981 이며 111개 검사 PASS, 실제 좌표 및 원본 예측 행 기반 그림 11개 확보(10개 신규 생성, 1개 원본 복사)다. 재생 코드는 `scripts/build_report_evidence_2026_12_18.py`이다. 재훈련/재도킹/임상 검증이 아니다.
- 모델 평가: `figures/rf_gcn_measured_vs_predicted.png`, `figures/gcn_training_history.png`, `figures/esol_test_mae_baseline.png`, `figures/esol_test_scatter_original.png`, `figures/esol_training_history.png` 중 본문 목적에 맞는 그림을 선택한다. 동일 test45의 실제 예측 쌍과 지표를 읽는다.
- 구조 및 도킹: `figures/reference_redocking_3d_pocket.png`, `figures/CHEMBL7312_3d_pocket.png`, `figures/CHEMBL266979_3d_pocket.png`를 활용한다. 공결정 5I4와 실제 rank1 좌표, 수용체 Cα trace/포켓 원자를 원래 좌표계에서 시각화한 것이며 단백질 표면·실측 결합 검증은 아니다.
- 구조 확장: 각 `figures/M2M_*_seed_comparison.png`의 세 쌍 및 CSV와 RDKit 독립 구조 검산을 사용해 변화와 지표 상충을 설명한다.
- 참고문헌: `VERIFIED_REFERENCES.md`에서 확인한 실제 제목·저자·DOI를 사용한다. 예전 잘못된 Schneider 제목이나 Bentley/MURKSO 인용을 복사하지 않는다.
- 새 근거의 수치와 화학 구조는 해당 실험 폴더를 권위로 사용한다. 최종 DOCX 작성 전에 파일 존재 및 audit 상태/해시를 검증하며, 실제 그림을 삽입하고 캡션을 대조한다.

## 최우선 품질 게이트 — 2026-12-18 (이전 작성 지침보다 우선)

작성 전에 다음 최신 검토 및 실험 해석 파일을 모두 실제로 읽고 연결된 원본 CSV/JSON/그림을 대조한다. 이 파일들은 제출 본문이 아니라 작성 근거다.
- `report/REPORT_REVISION_REVIEW_2026-12-18.md` (14개 수정 항목 전수 확인)
- `experiment/screening/independent_chembl/gnina_pilot/final_selection/structure_evidence/REPORT_INTERPRETATION.md`
- `experiment/results/mol2mol_gnina_22/analysis/REPORT_INTERPRETATION.md`
- `experiment/results/solubility_mlp/REPORT_INTERPRETATION.md`

수치의 권위는 원본 실험 CSV/JSON 및 검산 결과에 있다. 해석 파일과 불일치하면 원본을 확인하고 중단/갱신한다. 화학 구조 설명은 원본 SMILES, atom/bond JSON, 실제 2D 그림과 세 방향 대조한다. 그림 캡션의 delta 정의와 부호는 분석 CSV와 대조한다. 독립 스크리닝 흐름도는 `report/figures/independent_screening_flow.png` 및 JSON을 사용한다. 모든 그림 경로를 실제 확인하고 누락 표시나 로컬 절대경로가 본문에 남으면 완료 금지. 모델별 실제 평가와 최종 후보의 선정 지표를 빠짐없이 압축 제시한다. 유사체 구조 변화와 지표 상충을 원본과 연결한다.

작성 지시문을 보고서 본문에 복사하지 않는다. 문헌은 실제 원전의 저자·제목·연도·DOI를 확인하고 확인 불가 서지는 만들지 않는다. 실제 좌표 기반 도킹 그림과 모델 평가 그림을 우선 활용하며, 미생성 그림을 존재한다고 쓰지 않는다. DOCX 렌더링 후 표 행 분리, 머리글, 캡션, 그림 크기, 본문 11pt 및 20쪽 제한을 검사한다. 최신 검토 14항목 각각의 근거·실제 페이지·판정을 coverage audit에 남긴다. 미완료 항목을 숨기거나 최종 PASS로 처리하지 않는다. 기존 보고서와 실험 원본은 보존한다.

## 최우선 실행 계약 — 2026-12-16 (간단한 요청에도 자동 적용)

이 Skill은 독립 실행 가능한 보고서 작성 지침이다. 사용자 프롬프트에 세부 조건이 없어도 아래 전체 절차를 수행한다. 계획·목차·기존 보고서 복사로 종료하지 않는다. 최신 지침이 과거 이력 및 예시보다 우선한다.

1. **읽기:** 프로젝트 루트에서 이 SKILL.md 전체와 [필수 작성 계약](references/report_authoring_contract.md), [필수 항목](references/mandatory_sections.md), [표적 근거](references/target_profile.md), [최신 검토 명세](../../report/REPORT_REVISION_REVIEW_2026-12-18.md), [최신 상태](../../docs/RESUME_STATE_2026-12-14.json), [실행 안내](../../report/SOLAR_PRO4_EXECUTION_GUIDE.md)를 실제로 읽는다. 계약은 선택적 참고자료가 아니라 필수 규칙이다. 파일 경로는 저장소 루트 기준으로 해석한다.
2. **검산:** 아래 원본 복원·검산 순서를 실행한다. 원본 충돌 시 reconcile 스크립트의 의미 동일성 검증 및 백업 규칙을 따른다. 불일치 시 중단한다. 저장 PASS와 이번 실행 PASS를 구분한다. 전체 재학습/GPU 재도킹은 요구하지 않는다.
3. **근거 매핑:** 네 필수 항목별 실제 CSV/JSON/SDF/그림 및 문헌을 확인하고 수치·단위·분모·ID를 대조한다. 기존 초안과 최신 14쪽 초안의 오류 목록을 수정 완료 체크리스트로 사용한다. 그림은 실제 이미지 내용까지 확인한다.
4. **작성:** Solar Pro4가 새 한국어 본문을 작성한다. 기존 root 생성 스크립트는 이력이며 실행하여 본문을 대신하지 않는다. 모델 비교표에는 RF/GNN/MLP/ADMET/GNINA/REINVENT4의 입력·출력·선정 이유·보완 관계·자원·검증·한계를 포함한다. 후보 각각 3~5문장 구조 설명과 실제 2D/SMILES/지표 비교를 포함한다. 본문 11pt, 참고문헌 포함 최대20쪽, 12~15쪽 권장(강제 아님). DOCX만 필수. PDF 생성은 별도 요청 시에만 한다.
5. **검사 및 수정:** 실제 DOCX 생성 후 페이지 렌더링과 모든 필수 항목, 수치, 그림-캡션, ID, 글자 크기, 표 잘림을 확인한다. 렌더링 불가 시 실제 페이지 수를 추정으로 대체하지 않는다. 발견한 내용·문체 문제는 Skill에도 반영하고 재생성한다. 기존 제출본과 원본 실험은 보존한다.
6. **종료 조건:** report/final.docx와 REPORT_COVERAGE_AUDIT.md를 실제 생성하고 검사 결과를 기록한다. 감사에는 필수 항목/절/실제 페이지/그림·표/근거 경로/판정, 모델과 reasoning 설정(확인 가능한 경우), 미검증 사항을 기록한다. 별도 새 세션 시험 전에는 재현 PASS 금지. 최종 응답은 파일, 검사 결과, 남은 문제만 간결히 전달한다. GitHub push는 사용자 요청 및 권한이 있을 때만 한다.

**재현 시험:** 상세 프롬프트 없이 이 Skill을 사용한다. Medium과 Max는 각각 별도 새 세션/checkout에서 실행하고 제출본을 덮어쓰지 않는다. 핵심 수치·ID·구조·해석·필수 항목·그림 근거·서식 일치를 비교한다. 문장 동일성은 요구하지 않는다. 높은 reasoning 설정만으로 성공을 가정하지 않는다.

## 보고서의 필수 네 항목 — 본문에서 빠지면 작성 미완료

작성 전에 [필수 항목별 근거·작성 기준](references/mandatory_sections.md)과 [질병·타겟 선정 근거](references/target_profile.md)를 읽는다. 다음 네 항목을 **최종 보고서 본문의 식별 가능한 절**로 작성한다. 제목이나 모델명·화합물 ID 목록만 적는 것으로 충족했다고 판단하지 않는다.

| 교수님 필수 항목 | 본문에 반드시 들어갈 설명 | 확인할 근거 |
|---|---|---|
| 1. 질병·타겟 단백질 선정 | 왜 BRAF V600E 변이 양성 흑색종인가 → 질병과 표적의 관계 → 활성 자료와 공결정 구조를 활용할 수 있는 이유 → 왜 7P3V chain B·5I4인가 | `references/target_profile.md`, 원본 구조·변이 감사, NCI·RCSB 출처 |
| 2. Virtual screening 모델 선정 | 모델마다 입력·출력·선정 이유·다른 모델과의 보완 관계·계산 자원·실제 검증 결과를 설명. RF는 비교용 고전 ML로 구분 | 아래 모델 표, 코드·평가 manifest, 모델 다양성 근거 문서 |
| 3. 최종 후보 물질의 구조 | 두 후보의 ID와 정확한 2D 구조를 함께 제시하고 고리 골격·주요 작용기·연결 순서·입체화학을 설명. 구조적 특징과 실제 예측 지표의 장단점을 구분해 선정 이유를 연결 | `final_selection/structure_evidence/`의 구조 검산 자료, 원본 SMILES·선정표·2D 그림 |
| 4. 분자 구조 탐색 범위 확장 | prior·전이학습·Mol2Mol의 차이, 두 출발 구조의 직접 입력, 생성·필터·유사도 조건·중복 기준, 같은 모델 및 자기 출발 구조와의 비교를 설명 | REINVENT 원본과 Mol2Mol 생성·후속 예측·실제 도킹 감사 |

위 표의 `final_selection/`은 `experiment/screening/independent_chembl/gnina_pilot/final_selection/`을 뜻한다. 구조 설명 자료는 `python scripts/build_final_candidate_structure_evidence.py`로 실제 원본 SMILES에서 재생한다. 후보 구조를 보고 검증되지 않은 결합기전·구조활성관계·신규성을 만들어내지 않는다.

보고서 생성 후 **`report/REPORT_COVERAGE_AUDIT.md`**에 네 항목의 실제 절·페이지·그림/표 번호·근거 경로를 기록한다. 아직 생성하지 않은 보고서에 대해 PASS나 페이지 번호를 미리 채우지 않는다. 본문 11pt·전체 20쪽 이내·Solar Pro4 작성과 새 세션 재생 여부도 실제 확인 범위대로 기록한다. 파일 해시 검사 PASS만으로 이 네 항목의 설명 품질이나 보고서 재현성이 검증됐다고 쓰지 않는다.

## 재개 후 우선 확인할 현재 근거

`docs/RESUME_CHECKPOINT_2026-12-14.md`와 `docs/RESUME_STATE_2026-12-14.json`에서 현재 상태를 확인하고, `docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md`와 `experiment/results/mol2mol_gnina_22/validation/audit.json`을 읽는다. 날짜가 이전인 이력 문서의 “미실행”이나 원본 CSV에서 복사된 오래된 상태 열을 현재 결과로 해석하지 않는다. **2026-12-05 당시 71/71 검사의 근거는 [당시 성공 실행](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47530764455)**이다. 현재 `experiment/results/final_submission_precheck/READINESS_STATUS.json`은 새 도킹 근거 검사를 포함한 **91/91** 기록이며 과거 검사 수와 구분한다. 새 Mol2Mol 도킹은 별도 `PASS_MOL2MOL_GNINA_RESULTS` 감사를 확인한다. 이 검사들은 Solar 보고서 생성·새 세션 재생 완료를 뜻하지 않는다.

**ChEMBL 선정 방법은 보고서 연구방법과 한계에 반드시 쓴다.** `docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md`와 `src/build_candidate_library.py`를 대조한다. 당시 API 총2,921,148건 중 첫 연속6페이지×500건(offset0/500/1000/1500/2000/2500)만 조사했다. 무작위·층화·활성순 표본도 아니며 표본선정에 seed42를 사용하지 않았다. 3,000은 최초 계산범위 설정으로 교수님 지정값이나 16GB의 물리적 처리 한계가 아니다. 실제 수집은 원격CPU에서 수행했다. 명시된 비소분자 유형47, 구조문제134, 기존BRAF중복6, Ro5위반>1인243, 빈scaffold29를 제외해2541개를 남기고, Ro5위반수/ChEMBL ID 문자열 정렬·scaffold당최대2·전체1200 상한을 적용했다. 최종1200개/912scaffold를 전체ChEMBL의 대표표본으로 표현하지 않는다.

**수집 재현성의 경계를 명시한다.** 저장된 최종1200 CSV와 당시3000 API 원본행은 다르다. 당시 원본3000행 전체는 보존되지 않았고 API 기본정렬·시점도 고정되지 않아 재호출로 동일3000행을 보장하지 못한다. 적격2541→1200의 차이1341개를 scaffold 정원과 전체상한으로 세분한 로그는 없으므로 임의 분해하지 않는다. 유형필터는 `None`도 허용하고 그 뒤 구조필터를 적용한 사실을 유지한다.

**Mol2Mol 후속 예측과 현재 상태:** `experiment/results/reinvent4_lead_mol2mol/current_evidence/audit.json`, `scorecard.csv`, `REPORT_NOTES.md`를 읽고 원본 성공 매니페스트·해시·분자ID와 대조한다. 원본의 `NOT_INFERRED`/`NOT_COMPUTED`/`NOT_DOCKED`는 입력에서 복사된 과거 상태문구이며, 현재는20개 모두 실제GNN·MLP·ADMET 예측이 있고 새 GNINA는19개 성공·1개 준비실패다. 최신 current_evidence와 새 Mol2Mol 도킹 감사·통합표를 함께 읽는다. 생성20개는 입체표기 포함canonical SMILES 기준이고 연결성 기준은18개, 저장Murcko scaffold 기준14개다. 세 생성 실험 합계는 입체표기 기준152개/연결성 기준150개다. 전 세계 신규성이나152개의 서로 다른 골격을 뜻하지 않는다.

**구조 확장 가산점의 근거와 해석:** 실제 선별 구조CHEMBL7312·CHEMBL266979→Mol2Mol 유사체→동일활성/용해도/ADMET 모델→새 GNINA 평가→자기seed와 비교하는 설계를 설명한다. 자기seed 대비 활성예측상승9행, 용해도예측상승6행, 동시상승4행을 실제 약효 개선으로 쓰지 않는다. 동시상승4행 중2행은 동일연결성의 입체표기 차이이고 예측도 같다. ΔpIC50 약0.032–0.096과 testMAE 약0.84의 크기 비교는 참고이며 유의성검정이나 pairwise 불확실성 구간이 아니다. ADMET 원시 endpoint별 방향·변화를 함께 설명하고 서로 다른 모델 점수를 가중합하지 않는다. **Mol2Mol 유사체19개에는 실제 GNINA 결과가 생겼지만 실측활성은 여전히 없다.**

## 반드시 지킬 상위 규칙

새 Mol2Mol 결과를 설명하는 아래의 축약 경로 `analysis/`, `validation/`, `final_original/`는 모두 저장소 루트의 `experiment/results/mol2mol_gnina_22/`를 기준으로 한다. `analysis/` 안에서 열거한 CSV·JSON 파일명도 같은 분석 폴더에 있다.

**최신 소스 준비 검사는 91/91 PASS**다. `experiment/results/final_submission_precheck/READINESS_STATUS.json`의 상태는 `READY_FOR_SOLAR_SOURCE_EVIDENCE_NOT_FINAL_SUBMISSION`이며 과거 71개 검사에 새 실제 도킹 근거 검사 20개를 추가한 범위다. 원본 114개·추가 78개·새 Mol2Mol 25개 감사와 범위를 구분하며 Solar 보고서와 새 세션 재생은 아직 미완료다.

**2026-12-07 Mol2Mol 실제 도킹 결과:** 사용자 Colab의 최종 ZIP은 **총22입력 모두 시도, 실제 도킹성공21개(유사체19/20, 대조2/2), 준비실패1개, 도킹실패0개, 미시도0개, 실제105poses**를 기록한다. 새 결과의 원본은 `experiment/results/mol2mol_gnina_22/final_original/`, 검산은 `validation/audit.json`을 확인하고 검산 실패 시 그 값을 최종 보고서에 확정하지 않는다. `M2M_CHEMBL7312_0011`은 지정 입체화학을 보존한 여섯 번의 ETKDG 시도에서 준비 실패했다. 입력22개 분모와 실패 행을 유지하고, 점수 공란을 0점으로 바꾸거나 입체표기를 고쳐 다른 물질의 점수를 채우지 않는다. 화학적 불가능성을 확정하는 증거도 아니다. 이전 `experiment/results/mol2mol_gnina_preparation_check/`는 도킹성공0·pose0의 **12/06 CPU 사전점검**이며, 새 실제 도킹 결과와 구별한다. 비교는 같은 새 실행의 seed 점수로 하고 과거20개 도킹값을 새 계산값으로 복사하지 않는다. num_modes5는 상한이며105는 실제SDF에서 확인한 수다. 교수 공지·강의자료는 생성구조의 평가 기준을 요구하지만 생성물 전부의 도킹을 명시적 필수사항으로 단정하지 않는다.

1. **최종 제출용 보고서 본문은 Solar Pro4가 이 SKILL.md를 읽고 생성해야 한다.** 다른 AI가 코드를 작성하고 통계·표·그림을 검산하거나 Skill을 고쳐도 되지만, 제출할 DOCX/PDF 보고서 전문을 대신 작성했다고 주장하지 않는다. 출력 경로 `report/final.docx` (PDF 불필요); 본문 **11pt**, **20쪽 이내**, 가능하면 12~15쪽의 간결한 한국어 문장.
2. 임의의 화합물·IC50·pIC50·logS·ADMET값·도킹 점수·RMSD·모델 성능·REINVENT 분자를 만들어내거나 결측값으로 채우지 않는다. **실제 측정값과 모델 예측값을 구분한다.**
3. 스크리닝 대상은 `CHEMBL5145` *일반 BRAF parent target*의 모든 assay가 V600E mutant라고 가정해서는 안 된다. V600E strict 499 assay rows의 변이 근거를 별도로 확인했다. 표본 외삽·활성 선택성 미검증.
4. 작성 전 `python scripts/audit_original_archive_fingerprint.py`, `python scripts/reconcile_original_archive.py`, `python scripts/restore_and_verify.py`, `python scripts/verify_all.py`, `python scripts/restore_gnina_final.py`, `python scripts/pre_solar_preflight.py`로 기존 원본을 확인하고, `python scripts/verify_mol2mol_gnina_results.py` → `python scripts/build_mol2mol_current_evidence.py` → `python scripts/analyze_mol2mol_gnina_results.py` → `python scripts/build_final_candidate_structure_evidence.py` → `python scripts/final_submission_preflight.py` 순서로 새 원본·현재상태·통합분석·최종 구조 설명 근거를 검사한다. 기존 **원본 114 + 추가 78** 검사 PASS 기록과 새 Mol2Mol 결과 검산을 구분한다. 결과 파일 검산을 **전모델 독립 재학습/전체 GNINA 재도킹 또는 새 Solar 보고서 재생 성공**으로 과장하지 않는다.
5. 분석에 필요한 원본 증빙이 없거나 ID·설정·해시 검산이 불일치하면 모델명·단계·실제 오류·누락된 상대경로를 명시하고 **보고서 최종 생성을 중단**한다. 원본 로그로 확인된 준비 실패와 그에 따른 점수 공란은 실패·제외 사유와 원래 분모를 보고하며 임의로 채우지 않는다. 새 실행 결과가 도착하면 검산하고 Skill 문구를 갱신한 다음 새로운 Solar 세션에서 보고서를 다시 생성한다. 보고서 본문 수작업 조작으로 결과를 맞추지 않는다.

## 프로젝트 정체와 제출 요구

- BRAF V600E 변이 양성 흑색종의 계산 기반 가상 스크리닝. 인간 BRAF `UniProt P15056`; 실험 자료 parent target `CHEMBL5145`; PDB **7P3V**, **chain B**, 공결정 리간드 **5I4**, auth seq ID 801. 제시하는 구조·사슬·변이를 PDB 근거로 확인한다. 3IDP도 WT 대조구조로 부르지 않는다.
- 평가 기준 (교수 강의 `W13_기말프로젝트_실습_개선판2.pdf` 29쪽): 모델 활용 다양성 **30**, 보고서 가독성 **30**, Skill 재현성 **20**, 추가 점수 **20**. 세 폴더 `experiment/`, `skill/`, `report/` 필수. 기본 작성 환경 OpenCode, `opencode.json`은 `skills.paths = ["./skill"]`; Solar Pro4 모델을 `/models`에서 선택한다.
- 최종 보고서는 그림·표·구조 ID·정확한 단계별 개수와 출처에 집중. 11pt/20쪽 이하가 상한이며 20쪽을 억지로 채우지 않는다.

## 첫 번째로 읽을 현재 검증 원본

- `docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md`, `experiment/results/mol2mol_gnina_22/{validation/audit.json,analysis/summary.json,analysis/integrated_20_analogue_scorecard.csv}` (새 유사체 실제 도킹, 실패와 자기seed 비교)
- `docs/RESUME_CHECKPOINT_2026-12-14.md`, `docs/RESUME_STATE_2026-12-14.json` (최신 현재 상태·재개 절차), `docs/PROJECT_HANDOFF_2026-12-05.md` (기존 단계의 이력)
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
- 신규 스크리닝 입력은 ChEMBL 일반 분자 API의 **고정 첫 6×500 = 3,000개 범위**에서 수집한 샘플이다. 기존 BRAF 실험 ID와 canonical 구조를 제외하고 RDKit 허용 원소를 갖춘 단일 유효 구조, **Lipinski Ro5 위반 ≤1**, Murcko scaffold 있으며 scaffold당 최대 2개로 **1,200개/912개 scaffold**를 선정했다. **전체 약 292만 ChEMBL 화합물을 완전 탐색한 것이 아니고 편향된 제한 표본**임을 쓴다.
- 기존 469 구조와 신규 1,200 후보는 **서로 다른 역할**(학습/스크리닝)이며 학습 데이터의 테스트 화합물을 '새로운 hit'라고 부르지 않는다.
- 근거: `experiment/source_codex37/` (원본 ZIP 복원), `experiment/results/strict_v600e_rf/`, `experiment/screening/independent_chembl/{candidate_library.csv,library_manifest.json}`.

## 2. 실제로 실행된 모델 계열 — 30점 항목

| 역할 | 실제 모델·출력 | 실측 기반 테스트 및 오류 | 근거 경로 |
|---|---|---|---|
| 활성 대조 | **Random Forest** (비딥러닝), Morgan radius2 2048비트, 300 tree | strict 469 분리 test45 **MAE 0.831796 pIC50, R² 0.344664** | `experiment/results/strict_v600e_rf/` |
| 타겟 활성 | **GNN GCNConv 2층**, 64 hidden/mean pooling, seed42/50 epochs | 동일 test45 **MAE 0.840512 pIC50, R² 0.246802**. RF보다 안 좋음 | `experiment/results/gnn_strict_v600e/` |
| 용해도 | **MLP** 6 RDKit 물성→32→16→1, ESOL logS | ESOL 1,116 QC 구조 test36 **MAE 0.872921 logS, R² 0.760617**. BRAF 후보 logS는 **예측값** | `experiment/results/solubility_mlp/` |
| ADMET | **ADMET-AI v2.0.1** pretrained 물성·독성·ADME | strict469 및 신규1200 실제 inference. **104개 출력 열 중 52개는 DrugBank percentile**; 104 독립 모델이 아니다 | `experiment/results/admet_ai/`, `experiment/screening/independent_chembl/predictions/admet_ai/` |
| 구조 도킹 | **GNINA v1.3.3**, 경험적 affinity + CNN pose score | 기준 리간드 5I4 재도킹 top1 **RMSD 0.407596 Å**. 기존 후보20/20·100poses. 별도 Mol2Mol 실행은 유사체19+대조2 성공·105poses | `experiment/results/gnina_redocking/`, `experiment/results/gnina_candidates_20/`, `experiment/results/mol2mol_gnina_22/` |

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

### 3.1 Mol2Mol 유사체 후속 도킹과 같은 실행의 seed 비교

- 기존 ChEMBL20/100poses와 새 Mol2Mol22입력/21성공/105poses를 별도 표로 보고한다. 두 seed는 새 실행의 대조군이므로 새 유사체에 포함하지 않는다. 과거20개와 새 성공21개를 더해41개의 서로 다른 분자를 도킹했다고 쓰지 않는다.
- 새로운21성공 중 유사체19개는95poses, 대조2개는10poses다. 실패1개 `M2M_CHEMBL7312_0011`은 GNINA 실행 전 준비 단계 실패다. 기존 생성·GNN·MLP·ADMET 평가20행은 유지하고, 도킹 비교는 실제 성공19행만 분모로 삼는다.
- `analysis/integrated_20_analogue_scorecard.csv`, `seed_control_comparison.csv`, `summary.json`을 원본 SDF·`final_original/comparison_to_current_seeds.csv`와 대조한다. 비교한19행은 연결성17개다. 같은 실행의 자기seed보다 **rank1 affinity가 더 음수인8행(연결성7개), rank1 CNN pose score가 높은3행, 두 방향 모두 해당하는3행(연결성3개)**을 각각 보고한다. 동시3행은 `M2M_CHEMBL7312_0001`, `M2M_CHEMBL266979_0002`, `M2M_CHEMBL7312_0010`이다. 단일 준비 구조·단일 실행의 계산 비교이며 통계적 유의성이나 실제 약효 개선을 뜻하지 않는다.
- 기존 GNN pIC50·MLP logS 동시상승4행과 위 도킹 두 지표 동시상승3행의 교집합은0이다. `analysis/three_docking_improved_tradeoffs.csv`의 GNN·용해도·각 ADMET endpoint 변화를 함께 읽어 상충하는 평가를 설명한다. 이3개를 전체 지표가 개선된 최종 약물 후보로 확정하지 않는다.
- 도킹 두 지표가 좋은 방향인3행은 모두 자기seed보다 GNN pIC50 예측이 낮다. 0001은 logS와 hERG 예측 방향이 좋아졌지만 DILI 양성점수는 높아졌다. 0002는 주요독성4개 양성점수가 모두 낮아졌지만 GNN pIC50와 logS가 낮고 BRENK alert2개다. 0010은 affinity 변화가 세 행 중 가장 크지만 GNN pIC50·logS가 낮아지고 hERG 양성점수0.7171749가 seed0.2493262보다 높다. 각 값은 탐색적 예측이므로 실제 독성 증가·감소나 임상 통과·탈락으로 단정하지 않는다.
- GNINA 출력 **rank1**은 최소 affinity pose와 다를 수 있다. `M2M_CHEMBL7312_0008`의 rank1 affinity **+6.64231 kcal/mol**을 더 좋은 pose2의 **−7.57984 kcal/mol**로 바꾸지 않는다. 원본 rank1과 best-affinity 값을 별도 열로 유지한다. CNN pose, CNNaffinity, 경험적 affinity, GNN pIC50를 같은 점수로 취급하지 않는다.
- 과거 기준 리간드5I4의 RMSD0.407596Å는 재사용한 포켓 검증 근거다. 이번 Colab에서 기준 리간드를 다시 도킹하여 같은 RMSD를 얻었다고 주장하거나 다른 분자 사이의 RMSD로 전용하지 않는다. 서로 다른 모델 원시점수를 합산하지 않고, 미지정 입체중심·단일컨포머·protonation/tautomer 미열거·학습공간 외삽을 한계로 보고한다.

## 4. 20개 → 우선 후속 검토 후보 2개 (분류값은 **탐색적**)

- 20개 ID/SMILES를 GNN pIC50, ESOL MLP logS, ADMET 13개 주요 칼럼, GNINA actual rank1 score 및 3D contact와 정확히 연결: `experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv`.
- `src/select_multimodel_shortlist.py`는 **미검증 경험적 통과 flag 7개**를 사용했다. Empirical affinity ≤**-6.5** kcal/mol, CNN pose ≥**0.70**, MLP logS ≥**-5.0**, AMES·hERG·DILI·ClinTox 점수 각 **<0.50**, 구조 PAINS=0·BRENK≤1, QED ≥**0.35**, Ro5 위반≤1. 임계값과 모델 확률은 임상 판정선이 아니다.
- 기본 기준 **2개**: **CHEMBL7312**(물성·QED·ADMET 예측 균형 우위), **CHEMBL266979**(GNINA affinity/CNN pose/5I4 기하학적 접촉 양상 우위). 엄격 기준 1개(266979) / 완화 기준 3개(7312, 266979, 6502) 민감도. **최종 임상 약물 후보로 확정한 게 아니라 추가 검토 우선순위**.
- 두 물질 모두 미지정 입체중심 **1개**; 개발용 BRAF 화합물과 Morgan 최고 유사도 약 0.15로 **GNN 외삽 매우 큼**. 독성 분류와 docking 점수는 실제 약효·안전성 증명 아님.
- 두 후보별로 2D 구조에서 확인한 고리·작용기·연결 순서·입체 표기를 3~5문장으로 설명한다. `final_selection/structure_evidence/`의 원본 SMILES 기반 계산과 패턴 매칭 근거를 사용하고, 에스터와 아마이드, 케톤과 알코올을 혼동하지 않는다. 도킹 접촉을 실제 수소결합·필수 약효단으로 단정하거나 두 구조만으로 인과적 SAR을 주장하지 않는다. 7개 선정 flag는 저장된 결과에 적용한 탐색적 분류 규칙이며 도킹 전 사전등록된 기준이라고 쓰지 않는다.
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

**Verify each stage separately:** GNN/MLP and ADMET forecasts for all20 analogues require their own `generated_prediction_manifest.json` / `generated_ADMET_manifest.json` and exact ID/SMILES mapping. Actual docking is a later experiment: read `experiment/results/mol2mol_gnina_22/validation/audit.json` and report19 successfully docked analogues, one documented preparation failure, and two same-run seed controls. A missing prediction manifest does not establish that docking was never attempted; name the specific missing evidence and stop final report generation if required sources cannot be verified. Never invent the failed analogue's affinity or use the historic seed score in place of its new control score. Keep original screened leads and generated analogues distinct.

## 보고서 서식·레이아웃·금지 문구 규칙

1. **별도 표지·목차 페이지 금지 & 중앙 정렬 컴팩트 헤더 (허용 항목 외 작성 금지):**
   - **별도의 표지 페이지(제목 뒤 페이지 나누기 `page_break`)와 별도의 목차(Table of Contents) 페이지를 절대 만들지 않는다.** 첫 페이지 상단 헤더 바로 아래에서 페이지 전환 없이 즉시 `1. 질병 및 타겟 단백질 선정` 본문을 시작한다.
   - 별도 표지 페이지 없이 첫 페이지 상단이 깔끔한 표지 느낌을 주도록 **상단 헤더 블록은 모두 중앙 정렬(`CENTER`)**로 배치한다.
   - 상단 헤더 블록에 넣을 항목은 **오직 다음 4가지 정보로만 제한**하며, 한 줄씩 불필요하게 길게 늘여 쓰지 말고 3~4줄 이내로 압축한다:
     - **제목** (중앙 정렬)
     - **부제** (예: `딥러닝 기말프로젝트 최종 보고서`, 중앙 정렬)
     - **대상 질환** (예: `대상 질환: BRAF V600E 변이 양성 흑색종`, 중앙 정렬)
     - **작성 모델** (예: `작성 모델: Solar Pro4`, 실제 작성 모델과 일치할 때만 표기, 중앙 정렬; 필요 시 같은 줄에 `저장소 URL`만 짧게 병기 가능)
   - **상단 헤더 금지 항목:** `타겟 단백질: ...`, `사용 모델: ...` 목록 나열, "본 보고서는 GitHub 저장소 자료를 근거로 작성되었다 / 자료에 없는 값을 만들지 않았다" 같은 작성 원칙 안내 문단, `본문 글자 크기: 11pt`, `분량: 최대 20쪽 이내` 같은 메타 문구를 상단에 절대 추가하지 않는다.
   - **문서 끝 금지 항목:** 참고문헌 아래에 `※ 본 보고서의 모든 수치·구조·그림은 저장소에서 읽었으며, 외부 강의자료는 인용하지 않았다` 같은 자기검증·면책 주석 문단을 붙이지 않는다.

2. **제목·본문 글자 크기 및 여백 통일:**
   - 본문은 **11pt**를 고정한다.
   - 불필요한 쪽수 증가를 막기 위해 대제목(H1)은 **12pt 굵게**, 중제목(H2)은 **11pt 굵게**로 통일하고, 제목과 문단 앞뒤 여백을 최소화한다.

3. **그림·표 제목/캡션/출처 중복 제거 및 표기 통일:**
   - **그림 위쪽에 별도의 `그림 N. 제목` 문단을 넣지 않는다.** 그림 아래에 **단일 9pt 회색 캡션 1문단(`그림 N. 설명. 출처: ...`)**으로 제목·설명·출처를 한 번에 통합한다.
   - 그림 아래에 별도의 11pt 본문 문단이나 추가 줄로 `출처: ...`를 따로 빼서 적지 않는다. (절 전체의 문헌 출처는 참고문헌 절에 모은다.)

4. **고정 분할 스크립트 실행, 그림 높이 제한, 여백 방지 배치:**
   - `experiment/` 안의 원본 PNG는 절대 수정·덮어쓰기하지 않는다.
   - **세로형 2×4 격자 2종은 캡션에만 "분할 배치"라고 쓰고 원본 통째로 넣는 실수를 금지한다.** 보고서 생성 전 반드시 아래 고정 스크립트를 실행해 `report/figures_split/`에 분할·가로형 이미지를 생성한 뒤, 원본(`940×1220`, `1000×1400`) 대신 생성된 파일만 삽입한다:
     - 실행 명령: `python skill/screening-report/scripts/split_grid_figures.py`
     - `reinvent4_eight_diverse_generated_2D.png` 대체 파일: 가로 4×2형 `report/figures_split/reinvent4_eight_diverse_generated_2D_wide_4x2.png`(폭 `5.8~6.2인치`, 높이 약 `1.95인치`) 또는 2분할 `..._part1_top4.png` + `..._part2_bot4.png`(각 폭 `5.0~5.4인치`, 높이 약 `3.3인치`)
     - `mol2mol_2_seeds_6_analogue_2D.png` 대체 파일: 가로 4×2형 `report/figures_split/mol2mol_2_seeds_6_analogue_2D_wide_4x2.png`(폭 `5.8~6.2인치`, 높이 약 `2.1인치`) 또는 seed별 2분할 `..._part1_CHEMBL7312.png` + `..._part2_CHEMBL266979.png`(각 폭 `5.0~5.4인치`, 높이 약 `3.5인치`)
     - 분할·가로형 이미지의 캡션 끝에도 **원본 파일 경로(`experiment/...png`)**를 출처로 명시한다.
   - **단일 그림 높이 제한 & 소형화 금지:** 일반 그래프·그림은 폭 `4.5~5.8인치` 범위에서 **렌더링 높이가 `3.8인치`를 넘지 않도록** 조절한다(예: 정사각형에 가까운 그림은 폭 `4.5~4.6인치`로 조절해 높이를 `3.8인치` 이하로 맞춤; 원본 종횡비 유지가 우선이며 두 제한을 동시에 만족할 수 없으면 가독성을 확인하여 높이 제한을 완화하거나 분할 배치한다).
   - **페이지 하단 큰 여백 발생 시 본문 우선 배치:** 현재 페이지 남은 공간보다 그림이 커서 다음 페이지로 넘어갈 때, **그 자리에 빈 여백을 남긴 채 그림을 기다리지 말고 다음 설명 문단을 먼저 배치해 현재 페이지를 채운 뒤 다음 페이지 상단에 그림을 넣는다.** (DOCX/PDF 생성 후 렌더링·검토 시 큰 공백이 생긴 페이지가 있으면 문단·그림 배치를 조정해 여백을 제거한다.)

## 6. 세 폴더와 최종 보고서용 권장 구성

- `experiment/`: `source_codex37` 원본, RF/GNN/MLP/ADMET/GNINA 실험, 모든 ID별 예측 CSV·행 수, 실패 이력, 생성형 (실제로 성공한 경우), 2D 분자 및 Matplotlib 그림.
- `skill/`: 본 SKILL.md 및 정확한 상대경로. `opencode.json`에서 인식되는지 새 세션 확인.
- `report/`: Solar가 결과를 실제로 작성하는 위치. 아직 `report/final.docx`가 없으면 '최종 제출 완료'라고 쓰지 않는다.

**보고서 목차 권장(짧게):** (1) 질병/타겟/구조 근거, (2) ChEMBL strict 필터25,898→11,017→499→469 및 독립3,000→2,541→1,200의 한계, (3) 모델 다양성·선정 이유·CPU/GPU 자원 분담, (4) RF 대 GNN test45 실측 비교, (5) ESOL MLP/ADMET 지표 뜻, (6) reference redocking0.408Å와 기존20/100poses 및7실패→복구, (7) 탐색적7flag/민감도/두 출발 구조·결합 포켓 분석, (8) REINVENT 세 생성 실험과 Mol2Mol 유사체19+대조2의 실제 도킹·실패1개·자기seed 비교 및 지표 상충, (9) 과학적 한계와 결론, (10) 출처.

**보고서에 유용한 그래프:** `experiment/figures/chembl_strict_filter_funnel.png`, `rf_vs_gnn_pIC50_mae.png`, `esol_braf_mw_domain_shift.png`, `gnina_redocking_pose_rmsd.png`, `experiment/screening/independent_chembl/gnina_pilot/final_selection/*.png`, `experiment/results/mol2mol_gnina_22/analysis/figures/{mol2mol_rank1_docking_deltas.png,mol2mol_three_docking_improved_tradeoffs.png}`. 그림 출처는 각 분석 manifest와 생성용 코드에서 확인할 것. 실제 구조 그림 사용·ID 오배치 금지.

**최종 검산:** 새 clone → 기존과 새 Mol2Mol의 원본 복원·ID·hash·pose 검산 및 분석 재생 → Solar 새 세션에서 SKILL 인식 → `report/final.docx` 생성(11pt, 최대20쪽) → 별도 새 Solar 세션에서 다시 생성하여 **두 출발 구조, ChEMBL 분리 단계, 기존20/100poses, 새 유사체19+대조2/105poses와 실패1개, seed대비 지표별 비교, 모델 성능과 그림 출처가 동일한지** 비교. 문장 완전 일치는 필요 없다. 실패 시 Skill 또는 입력 코드를 고치고 재생성하라. 저장된 결과 검산과 실제 Solar 두 세션의 작성·재생 성공을 구분한다.

### 보고서 생성 코드와 검증 상태
- 저장소 루트는 스크립트 위치에서 상대적으로 결정한다. 개인 PC 절대경로를 사용하지 않는다.
- 기존 생성 스크립트는 첫 작성 과정의 기록이며 독립 Solar 재생의 대체물이 아니다. 여러 버전을 무조건 연속 실행하여 최종 파일을 덮어쓰지 않는다.
- PDF는 최종 DOCX에서 변환하는 것을 우선한다. 별도 생성 PDF는 내용 일치 검증 전까지 확정본으로 간주하지 않는다.
- 실제 렌더링, 원본 수치 대조, 새 Solar 세션 재생은 각각 별도로 기록한다. 키워드 검색만으로 과학적 정확성을 확정하지 않는다.

## 2026-12-13 보고서 실물 검토에 따른 필수 재생성 규칙
검토 대상은 사용자가 제공한 마지막 Solar Pro4 DOCX(렌더링 15쪽)이다. 상세 검토와 완료 판정은 `report/REPORT_REVISION_REVIEW_2026-12-13.md`를 따른다. 아래 규칙은 기존 과학적 검산 규칙을 대체하지 않는다.
1. 데이터 계보 분리: strict BRAF 활성 기록 필터 그림 `experiment/figures/chembl_strict_filter_funnel.png`는 개발 데이터 설명에만 사용한다. 기록 499와 고유 개발 구조 469를 구분한다. 독립 라이브러리 3000→2541→1200(912 scaffold)→20→2는 별도 실제 집계 기반 그림으로 작성한다. 원본 CSV/manifest에서 수치를 확인하고 그림 제목·축·단위·캡션과 실제 픽셀을 대조한다. 전체 활성 기록 수는 원본에서 재확인(기존 Skill 25,898과 보고서 그림 판독 차이 가능).
2. 표본 선정 방법은 후보 선정 절 앞에 배치한다. API 첫 6페이지, 편의표본, 3000 선택 이유, 제외 건수 47/134/6/243/29, scaffold당 2개 및 1200 상한을 명시한다. 원본 3000행 미보존과 대표성 한계는 한계 절에 남긴다.
3. 개발 469 구조의 train403/validation21/test45와 독립 1200을 구분한다. RF/GNN 동일 test45 성능 및 GNN이 RF보다 우수하지 않았음을 명시한다. GNN을 스크리닝에 사용한 실제 설계 근거를 기록에서 확인하고, 근거가 없으면 사후 정당화하지 않는다. assay 이질성 등은 가능한 원인으로 표현한다. ESOL 전체 QC와 test36을 구분한다.
4. 모델 비교표의 REINVENT4 도킹 범위는 prior/TL 미실시, Mol2Mol 유사체19+대조2 성공, 준비 실패1로 정정한다. '생성형 GNINA 미실시' 같은 포괄 문구 금지.
5. 시각화: 개발 필터와 독립 스크리닝 흐름, RF/GNN 평가 및 MLP 실제 평가, 기준 재도킹, 두 후보 2D 및 가능한 실제 3D 포즈, seed별 Mol2Mol 구조 비교, 도킹 변화 및 상충 그림을 우선한다. 실제 저장 데이터/구조로만 생성하며 측정-예측 쌍이나 포즈가 없으면 누락 이유를 기록한다. 그림 파생물은 report/figures_split/ 또는 report/figures/에 저장하고 원본을 변경하지 않는다. 기존 분할 스크립트 출력의 실제 배치와 ID를 확인한다. prior 그림만으로 seed 기반 확장을 대신하지 않는다.
6. 두 후보 비교표에 ClinTox 및 필요한 구조 지표를 원본에서 확인하여 포함한다. 긴 SMILES는 별도 표기한다. 접촉은 기하학적 접촉이며 수소결합/효능 증거로 표현하지 않는다. 결론에 물성 균형 후보와 도킹 대안, Mol2Mol 도킹 두 지표 개선3행과 GNN/logS 동시 개선4행의 교집합0을 명시한다. 실패 및 rank-1 예외를 보존한다.
7. 질병 선정은 MAPK 지속 활성 및 기존 치료 내성 등 확인된 문헌 근거를 보완한다. RF, GCN, ESOL, ADMET-AI, GNINA, REINVENT4, Ro5 원 논문의 정확한 서지와 DOI를 확인 후 인용한다. 미확인 서지 금지. 학술 문체를 사용하고 '숨기지 말아야 할 예외' 등 프롬프트 문구를 제거한다.
8. 서식: 제목 중복 제거, 본문11pt, 최대20쪽, 별도 표지/목차 금지. 그림 아래 단일 캡션 및 출처, 모든 표 순차 번호, 표 헤더 반복과 행 분할 방지, 소제목과 다음 문단 연결, 그림과 캡션 함께 배치, 긴 경로는 짧은 출처 키와 부록 매핑으로 추적 가능하게 유지. 12~15쪽은 권장이지 강제 조건 아님.
9. 재생성 후 실제 DOCX 전 페이지 렌더링 검사, 그림 내용-캡션 대조, 원본 수치/ID 검산, PDF를 요청한 경우에만 DOCX/PDF 일치, 본문 글자 크기/페이지 수 확인을 별도로 기록한다. 기존 15쪽 파일은 검토 기준이며 수정 완료본이 아니다. Solar 한도 복구 후 독립 새 세션 재현 전에는 재현 완료를 주장하지 않는다.


## 2026-12-14 verified update (supersedes older output instructions)
- Final submission is DOCX only, body 11 pt, maximum 20 pages. PDF is optional, not required.
- Solar Pro4 must author the revised report from this skill and actual evidence. Root generate_report.py, generate_report_v3.py and generate_report_pdf.py are historical draft builders, not the official regeneration entry point. Do not run them over the final report.
- Fresh remote audit https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/49130116880 passed 82 original files, 114 integrity checks, 78 pre-Solar checks, 98 GNINA files/100 poses, 25 Mol2Mol checks. All 20 archive conflicts were semantically identical; exact bytes restored and prior bytes retained under report/refresh/previous_bytes.
- Use report/figures/independent_screening_flow.png and its JSON provenance. Historical 3000 and 2541 counts are manifest evidence, not raw recounts; saved 1200 library verified. Do not claim full historical API replay.
- First Solar draft exists; revised Solar DOCX and fresh Solar replay remain pending.
