# Solar Pro4 최종 보고서 — 작성과 새 세션 재생 안내

## 1. 현재 완료·미완료 범위부터 확인

`docs/RESUME_CHECKPOINT_2026-12-07.md`, `docs/RESUME_STATE_2026-12-07.json`, `docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md`를 먼저 읽는다. **최종 제출용 보고서 전문은 Solar Pro4가 프로젝트의 Skill을 읽고 작성해야 한다.** 이 안내는 실행 지침이며 제출 보고서 본문이 아니다. 본문11pt·최대20쪽을 지키고, 별도의 새 Solar 세션에서 재생 여부를 확인한다. 작성·재생 두 단계는 아직 완료되지 않았다.

| 단계 | 저장된 결과와 보고 범위 |
|---|---|
| BRAF 개발 자료·모델 | strict469, train403/validation21/test45; RF·GCN GNN·ESOL MLP 학습·평가 |
| 독립 ChEMBL 탐색 | API 첫3,000건 → 적격2,541 → 최종1,200개/912scaffold; 무작위 표본 아님 |
| 기존 후보 도킹 | ChEMBL20개 도킹 성공20/20, 실제100poses; 우선 검토 출발 구조 CHEMBL7312·CHEMBL266979 |
| REINVENT 생성 | prior74개, BRAF train-only TL58개, 두 출발 구조를 직접 입력한 Mol2Mol20개 |
| Mol2Mol 후속 예측 | 20개 모두 실제 GNN·MLP·ADMET 예측 완료 |
| 새 Mol2Mol GNINA | 입력22개 모두 시도, 유사체19개+대조2개 도킹 성공, 준비실패1개, GNINA단계실패0·미시도0, 실제105poses |
| 최종 제출 | Solar Pro4 보고서 작성과 별도 새 Solar 세션 재생 확인 필요 |

기존20/100poses와 새21성공/105poses는 서로 다른 실행이다. 새 대조2개는 기존 두 출발 구조를 다시 처리한 것이므로41개의 서로 다른 분자를 도킹했다고 합산하지 않는다. prior74개와 TL58개에는 실제 GNINA가 없으며, 그 사실을 Mol2Mol19개 실제 도킹과 구분한다. REINVENT 강화학습(RL)이나 시험관 BRAF 활성·독성 실측은 수행하지 않았다.

## 2. 원본과 CPU 검산

최신 `https://github.com/elsana0822-max/DeeplearningFinal`의 `main`을 새 빈 폴더에 clone하거나 내려받는다. 프로젝트 루트의 `experiment/`, `skill/`, `report/`, `opencode.json`을 확인하고 `skills.paths=["./skill"]`를 유지한다.

보고서 작성 전에 저장된 원본을 CPU에서 검산한다. 새 Mol2Mol 원본을 검산·분석할 때는 기록된 RDKit2026.09.3과 일치하도록 준비한다.

```bash
python -m pip install rdkit==2026.9.3 pandas numpy scipy scikit-learn matplotlib
python scripts/restore_and_verify.py
python scripts/verify_all.py
python scripts/restore_gnina_final.py
python scripts/pre_solar_preflight.py
python scripts/verify_mol2mol_gnina_results.py
python scripts/build_mol2mol_current_evidence.py
python scripts/analyze_mol2mol_gnina_results.py
python scripts/build_final_candidate_structure_evidence.py
python scripts/final_submission_preflight.py
```

이는 원본 파일·ID·설정·해시·실제SDF 점수 및 파생표를 확인하는 절차다. 전체 모델 재학습이나 GPU 도킹 재실행을 뜻하지 않는다. 기존 검산114/78/71 기록은 과거 각 감사의 범위이며, 새 Mol2Mol 결과는 `experiment/results/mol2mol_gnina_22/validation/audit.json`의 **`PASS_MOL2MOL_GNINA_RESULTS`**를 별도로 확인한다.

필요한 원본이 없거나 ID·SMILES·해시·설정이 불일치하면 보고서 생성을 중단하고 원인을 남긴다. 원본 로그로 확인된 `M2M_CHEMBL7312_0011`의 준비 실패와 그 점수 공란은 보고할 결과다. 이런 증빙된 실패를 임의 값으로 채우거나 입력 분모에서 없애지 않는다.

최신 전체 소스 준비 검사는 `experiment/results/final_submission_precheck/READINESS_STATUS.json`에서 **91/91 PASS**, `READY_FOR_SOLAR_SOURCE_EVIDENCE_NOT_FINAL_SUBMISSION`을 확인했다. 과거 71개에 새 실제 도킹 근거 검사 20개를 추가한 범위이며, 원본 114개·추가 78개·새 Mol2Mol 감사 25개도 통과했다. 최종 보고서와 새 Solar 세션 재생의 완료를 뜻하지 않는다.

### 새 Mol2Mol 원본을 읽는 위치

이 안내의 새 Mol2Mol 축약 경로 `analysis/`, `validation/`, `final_original/`는 모두 저장소 루트의 `experiment/results/mol2mol_gnina_22/`를 기준으로 한다. `analysis/` 안에서 열거한 CSV·JSON 파일명도 같은 분석 폴더에 있다.

- `experiment/original_run_zips/mol2mol_gnina_22/`: 사용자 제공 원본 ZIP과 중간 실행 기록의 보존 범위 확인.
- `experiment/results/mol2mol_gnina_22/final_original/`: 최종 입력·매니페스트·체크포인트·준비 SDF·실제 도킹 SDF·명령과 stdout/stderr·환경 기록.
- `experiment/results/mol2mol_gnina_22/validation/audit.json`: 원본 ZIP, 실제 점수·구조, 단계별 성공·실패, 중간 기록 일관성 검산.
- `experiment/results/mol2mol_gnina_22/analysis/`: GNN·MLP·ADMET와 새 도킹을 연결한20행 통합표, 같은 실행의 seed 비교, 지표 상충과 그래프.

최종 `Mol2Mol_GNINA_22_Result.zip`, `Mol2Mol_GNINA_22_Result (1).zip`, `Mol2Mol_GNINA_22_Checkpoint_22.zip`은 SHA256이 같은 바이트 동일 파일이다. 이를3회의 독립 반복실험이나 서로 다른3개 결과로 세지 않는다. 08/13/18 체크포인트는 누적 진행 기록이다.

## 3. 보고서에서 반드시 설명할 방법과 해석

### 필수 네 항목과 실제 근거 연결

작성 전에 `skill/screening-report/references/mandatory_sections.md`를 반드시 읽는다. 다음 네 항목을 최종 본문에 모두 설명하고, 실제 절·표·그림과 원본 근거를 연결한다. 모델 이름이나 구조 그림을 나열하는 것만으로 설명을 대신하지 않는다.

| 필수 내용 | 반드시 설명할 범위와 근거 |
|---|---|
| 1. 질병, 타겟 단백질 선정에 대한 설명 | 질병과 BRAF V600E의 연결, 일반 BRAF와 변이 특이 자료의 차이, 표적 선정 이유. `skill/screening-report/references/target_profile.md` 및 strict assay 출처를 확인한다. |
| 2. virtual screening에 포함된 모델 선정에 대한 설명 | RF·GNN·ESOL MLP·ADMET·GNINA의 입력·출력·역할·선정 이유·자원·한계를 설명하고 RF보다 GNN test MAE가 높았다는 결과도 포함한다. `docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md`를 사용한다. |
| 3. 실험 결과 최종적으로 찾아낸 후보 물질의 구조에 대한 설명 | CHEMBL7312·CHEMBL266979의 실제 ID·SMILES·2D 구조·기능기·고리·입체표기와 물성/도킹 선택 근거를 설명한다. `docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md`와 아래 구조 검증 자료를 읽고 구조로부터 확인한 특징과 생물학적 추론을 구분한다. |
| 4. 분자 구조 탐색 범위를 넓힌 경우 해당 방법에 대한 추가 설명 | prior74·train-only TL58·두 출발 구조를 입력한 Mol2Mol20을 구분하고 입력·필터·자기 출발 구조 비교·새 도킹의 성공과 실패·모델 간 상충을 설명한다. `docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md`와 새 GNINA 결과를 연결한다. |

최종 두 구조의 검증 근거는 `experiment/screening/independent_chembl/gnina_pilot/final_selection/structure_evidence/`의 `README.md`, `structure_descriptors.csv`, `structure_details.json`, `manifest.json`이다. `scripts/build_final_candidate_structure_evidence.py`가 원본 CSV와 구조 특징을 연결하며, 그림은 상위 `final_selection/priority_2D_structures.png`를 사용한다. 두 ID와 SMILES, 실제 입체표기 및 매니페스트의 그림·원본 해시를 대조한다. 기존 두 후보의 구조 설명과 새 Mol2Mol 유사체 결과는 별도 범위로 서술하며 새 유사체를 자동으로 최종 후보로 교체하지 않는다.

### ChEMBL 첫3,000건의 선정과 한계

`docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md`와 실제 `src/build_candidate_library.py`를 대조한다. 당시 전체2,921,148건 중 API 기본 순서의 연속6페이지×500건(offset0,500,1000,1500,2000,2500)을 조사했다. 무작위·층화 표본이나 활성 상위 추출이 아니다. 3,000은 최초 계산 범위를 정한 값으로 교수님 지정값이나16GB의 물리적 한계가 아니다. 당시 원본3,000행은 모두 보존되지 않았으며 최종1,200입력과 집계·출처는 보존돼 있다.

유형47, 구조134, 기존BRAF중복6, Ro5위반243, 빈scaffold29를 제외해2,541개를 남기고 Ro5위반수·ChEMBL ID 문자열 순서, scaffold당최대2, 전체1,200상한을 적용했다. 최종1,200개/912scaffold를 전체ChEMBL 대표표본이라고 쓰지 않는다. 2,541→1,200에서 제외된1,341개를 별도 기록 없이 scaffold 정원과 전체 상한으로 임의 분해하지 않는다.

### REINVENT의 세 생성 실험과 후속 평가

prior74개와 train-only TL58개는 최종 두 구조에서 직접 파생한 집합이 아니다. Mol2Mol은 CHEMBL7312와 CHEMBL266979를 직접 입력해80출력 중20개/14scaffold(출발 구조별13/7)를 남겼다. 생성20행은 입체표기를 포함한 기준이며 연결성 기준18개다. 세 생성 실험 합계152개는 연결성 기준150개이며, 전 세계 신규성이나152개의 서로 다른 골격·검증된 BRAF 저해제를 뜻하지 않는다.

Mol2Mol20개 모두 GNN·MLP·ADMET 예측이 있고, 새 도킹에는20개 유사체와 같은 실행의 출발 구조2개를 입력했다. **유사체19개에서95poses, 대조2개에서10poses, 합계105poses**를 실제로 얻었다. `M2M_CHEMBL7312_0011`은 원래 입체표기를 유지한 여섯 번의 ETKDG 시도에서 준비 실패했다. 이는 GNINA 실행 전의 실패이며 화학적 불가능성을 확정한 결과가 아니다.

새 실험은 기존에 검증한7P3V chainB·5I4 포켓과 GNINAv1.3.3을 사용했다. 과거 기준 리간드 재도킹 RMSD0.407596Å를 이번 런타임에서 새로 측정했다고 쓰지 않고, 서로 다른 유사체의 RMSD로 전용하지 않는다. num_modes5는 최대값이며 실제105를SDF에서 확인했다.

### 같은 실행의 출발 구조 대비 비교와 상충하는 지표

`analysis/integrated_20_analogue_scorecard.csv`, `seed_control_comparison.csv`, `three_docking_improved_tradeoffs.csv`, `summary.json`을 읽는다. 도킹 비교의 분모는 성공한 유사체19행(연결성17개)이며, 자기seed보다 rank1 affinity가 더 음수인8행(연결성7개), rank1 CNN pose score가 높은3행, 두 방향 모두 해당하는3행(연결성3개)을 각각 구분한다. 동시3행은 `M2M_CHEMBL7312_0001`, `M2M_CHEMBL266979_0002`, `M2M_CHEMBL7312_0010`이다. 이3개를 모든 물성·활성·독성 지표가 개선된 최종 약물 후보로 확정하지 않는다.

기존 GNN pIC50상승9행, MLP logS상승6행, 두 예측 동시상승4행은 별도의 비교다. GNN·logS 동시상승4행과 도킹 두 지표 동시상승3행의 교집합은0이다. 각 ADMET endpoint의 방향과 용해도·활성 예측 변화도 읽어 탐색 과정에서 확인한 상충을 설명한다. 도킹 두 지표가 좋은 방향인3개도 모두 자기seed보다 GNN pIC50 예측이 낮다. 0001은 logS·hERG 예측 방향이 좋아지지만 DILI 양성점수가 높아졌고, 0002는 주요독성4개 양성점수가 낮아졌으나 logS가 낮고 BRENK alert2개다. 0010은 affinity 변화가 크지만 logS가 낮아지고 hERG 양성점수가0.7171749로 높아졌다. 이런 출력으로 실측 독성이나 임상 안전성을 확정하지 않는다. 예측 차이와 테스트MAE의 크기 비교는 참고이며 개별 분자의 신뢰구간·유의성 판정선이 아니다.

rank1은 최소 affinity pose가 아닐 수 있다. `M2M_CHEMBL7312_0008`은 rank1 affinity+6.64231kcal/mol이고 최저값은pose2의−7.57984kcal/mol이다. 더 좋은 pose값으로 rank1을 교체하지 않는다. 경험적 affinity, CNN pose score, CNNaffinity, GNN pIC50는 각자 다른 출력이며 원시 점수를 합산하지 않는다. 단일 준비 컨포머, 미지정 입체중심, protonation·tautomer 미열거와 모델 외삽을 한계로 설명한다. 모든 값은 계산 결과이며 실측 약효·안전성의 증거가 아니다.

## 4. Solar Pro4 실행 환경

프로젝트 루트에서 OpenCode를 시작하고 `/skills`에서 `screening-report`를 확인한다. `/models`에서 **Solar Pro4**를 선택한다. Upstage API Key는 `/connect`에서 입력하고 코드·Skill·GitHub·공개 화면에 적지 않는다. 강의의 기본 환경은 OpenCode이며 Pi는 선택 사항이다.

최종 본문을 다른 모델로 대신 작성한 뒤 Solar 결과라고 부르지 않는다. 다른 모델이 수행한 코드 작성·수치 감사·보고서용 근거와 Solar가 작성한 제출 보고서를 구분한다.

## 5. Solar Pro4에게 붙여넣을 지시문

**[최신 복사 프롬프트](SOLAR_PRO4_REPORT_PROMPT.md)**의 `복사할 프롬프트 — 첫 보고서 작성용` 코드 블록 전체를 사용한다. 최신 저장소의 프로젝트 루트에서 Solar Pro4를 선택한 뒤 붙여넣는다. 지시문 원본은 이 파일 한 곳에서 관리한다.

프롬프트는 필수 네 항목의 설명 깊이, 후보의 실제 구조 근거, ChEMBL 표본 선정의 한계, 세 생성 실험과 새 Mol2Mol 도킹의 범위, 본문11pt·권장8~12쪽·최대20쪽, 실제 문서 생성과 커버리지 감사를 함께 요구한다. 이번 실행은 첫 작성이며 별도의 새 Solar 세션 재생은 아래 §6에 따라 나중에 확인한다.

## 6. 결과 검사와 새 세션 재생

실제 Solar 보고서를 생성한 뒤 Solar가 `report/REPORT_COVERAGE_AUDIT.md`를 작성한다. 필수 네 항목 각각에 **실제 보고서 절 제목·쪽수·표/그림 번호·근거 파일**을 매핑하고, 후보 구조 ID/SMILES 일치, 본문 11pt·전체 쪽수, 사용 모델·생성 실행 근거를 기록한다. 별도 새 세션 재생은 실행 후에만 그 결과를 기록한다. 이 감사 파일을 보고서 생성 전에 완료 표시하거나 예상 쪽수를 실제 쪽수처럼 채우지 않는다.

- Word 본문11pt, 전체20쪽 이내인지 확인한다. 20쪽을 채우기보다 표·그림과 구체적인 근거로 설명한다.
- ChEMBL 단계별 수, 모델별 test 성능, 두 출발 구조의 ID·SMILES, 기존20/100poses, 새 유사체19+대조2/105poses와 실패1개를 원본표와 대조한다.
- 새 도킹 비교8/3/3, GNN·logS 동시상승4행과의 교집합0, 지표 상충, rank1/best-affinity 구분을 확인한다.
- RF는 고전ML, GNN·MLP·GNINA의 CNN 등 모델 역할을 구분한다. ADMET의104열을104개 독립 모델로 세지 않고 prior/TL의 실험 수를 서로 다른 아키텍처 수로 부풀리지 않는다.
- 실제 구조 그림과 출처 CSV의 ID가 일치하는지 확인한다. 새 그림은 `experiment/results/mol2mol_gnina_22/analysis/figures/`와 분석 manifest·코드를 참조한다.
- 기존 shortlist의7개 경험적 기준과 도킹의 좋은 방향을 실험적으로 검증된 효능·안전성 판정선으로 표현하지 않는다.

첫 Solar 보고서가 나온 뒤 **새 빈 clone 폴더와 새 Solar Pro4 세션**에서 같은 Skill을 사용해 다시 작성한다. 문장 완전 일치는 필요 없지만 타겟, 자료 수, 모델 성능, 두 출발 구조, 새 유사체 성공·실패와 비교, 그림의 데이터 근거가 일치해야 한다. 불일치 시 제출 본문만 고쳐 맞추지 말고 Skill 또는 검산 코드를 수정한 뒤 새 세션에서 재생성한다.

기존 소스 감사114/78, 과거71 및 최신91개 소스 준비 검사와 새 Mol2Mol 원본 감사25개는 저장 자료의 검증이다. 실제 Solar 보고서 작성·두 번째 세션 재생 성공을 대신하지 않는다.


## 2026-12-14 verified update (supersedes older output instructions)
- Final submission is DOCX only, body 11 pt, maximum 20 pages. PDF is optional, not required.
- Solar Pro4 must author the revised report from this skill and actual evidence. Root generate_report.py, generate_report_v3.py and generate_report_pdf.py are historical draft builders, not the official regeneration entry point. Do not run them over the final report.
- Fresh remote audit https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/49130116880 passed 82 original files, 114 integrity checks, 78 pre-Solar checks, 98 GNINA files/100 poses, 25 Mol2Mol checks. All 20 archive conflicts were semantically identical; exact bytes restored and prior bytes retained under report/refresh/previous_bytes.
- Use report/figures/independent_screening_flow.png and its JSON provenance. Historical 3000 and 2541 counts are manifest evidence, not raw recounts; saved 1200 library verified. Do not claim full historical API replay.
- First Solar draft exists; revised Solar DOCX and fresh Solar replay remain pending.
