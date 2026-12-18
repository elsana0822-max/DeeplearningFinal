# 인수인계 ZIP — 과거 연구 스냅샷 보존

**현재 보고서 작성에는 이 ZIP의 Skill/생성 코드/본문을 사용하지 않는다.** 날짜가 고정된 검산용 연구 이력이다. 새 보고서는 [최신 main의 시작 안내](../OPEN_CODE_START.md) 및 [현재 Skill](../skill/screening-report/SKILL.md)을 새 clone에서 적용한다.

## 2026-12-07 보존판: 필수 네 항목을 보완한 당시 Skill 포함판

2026-12-07 당시 전체 인수인계는 [BRAF_V600E_2026-12-07_Report_Skill_Ready.zip](BRAF_V600E_2026-12-07_Report_Skill_Ready.zip)이다. 기존 계산 결과와 실제 도킹 자료에 **질병·타겟 선정 이유, 모델 선정 이유, 최종 후보의 실제 구조 설명, 구조 탐색 확장 방법**의 필수 작성 기준을 추가했다. 두 후보의 고리·작용기·입체화학을 원본 SMILES에서 검산한 자료와 생성 코드도 포함한다.

패키지의 크기·SHA256·고정 소스 커밋·압축 및 압축 해제 검증은 [보고서 Skill 패키지 매니페스트](https://github.com/elsana0822-max/DeeplearningFinal/blob/main/handoff/REPORT_SKILL_PACKAGE_MANIFEST_2026-12-07.json)를 확인한다. 외부 ZIP 매니페스트는 자기 해시 참조를 피하기 위해 ZIP 안에 다시 넣지 않는다. 패키지 안의 `CHECKSUMS.csv`와 `verify_package.py`로 포함 파일을 확인한다. `Report_Skill_Ready`는 작성 근거가 준비됐다는 뜻이며 Solar 최종 보고서 작성·새 세션 재생은 아직 남아 있다.

## 이전 전체 인수인계: 2026-12-07 도킹 수신 직후

도킹 수신 직후의 전체 인수인계는 [BRAF_V600E_2026-12-07_Mol2Mol_Docking_Verified.zip](BRAF_V600E_2026-12-07_Mol2Mol_Docking_Verified.zip)이다. **Mol2Mol 실제 도킹 19유사체+2대조 성공, 1개 준비 실패, 미처리 0개, 105 poses**의 원본과 검산·분석을 기존 연구 근거에 연결한다. 결과·지침 게시 커밋 `396e322be2c8679f37df3d263e3869ad88fc9889`를 기준으로 생성했으며, ZIP 내부와 압축 해제 후 파일 검증이 모두 통과했다. 위의 보고서 필수 네 항목 보완은 이 이전 ZIP 이후의 변경이다.

[패키지 검증 매니페스트](DOCKING_PACKAGE_MANIFEST_2026-12-07.json)에 7,693,889바이트·689개 ZIP 항목·SHA256 `13422c89b3cbed0d040de90642e9bc2d414764634ee5301570c3ef2f20b3b053`을 기록했다. `CHECKSUMS.csv` 자체를 제외한 688파일의 크기와 SHA256을 대조했다. 이 외부 매니페스트와 최신 안내 문장은 ZIP 생성 후 덧붙인 게시 기록이며 ZIP 내부에 다시 넣지 않는다.

시작점은 [최신 재개 안내](../docs/RESUME_CHECKPOINT_2026-12-07.md), [현재 상태 JSON](../docs/RESUME_STATE_2026-12-07.json), [실제 결과 해석](../docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md)이다. 패키지 안에서는 `00_START_HERE.md`와 `CURRENT_VERIFIED_STATE.json`을 먼저 읽고, `CHECKSUMS.csv`·`verify_package.py`로 포함 파일의 목록·크기·SHA256을 확인한다. 생성 코드는 [build_resume_handoff.py](../scripts/build_resume_handoff.py)에 있다.

사용자가 보낸 6개 파일명 중 `Result.zip`, `Result (1).zip`, `Checkpoint_22.zip`은 동일 바이트이므로 최종 결과 한 복사본과 중간 체크포인트 08·13·18의 **고유 ZIP 4개**를 보존한다. 수신명 대응과 원본 해시는 [수신 매니페스트](../experiment/original_run_zips/mol2mol_gnina_22/RECEIVED_ARCHIVES_2026-12-07.json)에 있다. 중복 다운로드를 반복실험으로 세지 않는다.

### 포함 범위와 복원

- 코드·보고서 작성 지침·근거 문서, 기존 연구 결과, 이번 원본 ZIP·SDF·로그·환경·실패 기록, 검산 자료, 20행 통합표와 비교 그림을 함께 전달한다. 정확한 파일 목록은 패키지 매니페스트를 따른다.
- 기존 인수인계 ZIP을 새 ZIP에 다시 중첩하지 않는다. 날짜가 이전인 문서는 당시 이력으로 구분한다.
- 두 대형 BRAF TL 가중치(`BRAF_train_adapted_agent.model`, `.model.2.chkpt`)는 전달 ZIP에서 제외한다. 기존 GitHub에 보존된 파일을 `EXTERNAL_MODEL_ARTIFACTS.csv`의 고정 커밋 URL·크기·SHA256으로 복원한다. 전체 검산은 Git clone 또는 두 파일을 복원한 환경에서 실행한다.
- 수업 PDF는 공개용 ZIP에 넣지 않는다. 이 패키지를 개인용 수업자료 포함 ZIP과 동일 파일이라고 설명하지 않는다.
- 당시 ChEMBL API 원본 3,000행 전체는 과거에 저장되지 않았다. 최종 1,200 입력과 집계·출처는 보존돼 있으며 새 ZIP이 과거 미보존 자료를 복구했다고 표현하지 않는다.

## 이전 패키지의 위치와 의미

| 파일 | 보존한 시점과 범위 |
|---|---|
| [2026-12-06 Mol2Mol GNINA Colab Update](BRAF_V600E_2026-12-06_Mol2Mol_GNINA_Colab_Update.zip) | Colab12, 입력 22개와 CPU 준비·재개 점검. 실제 도킹 수신 전의 추가 실행 준비 자료이며 새 결과의 근거는 12/07 자료를 사용한다. |
| [2026-12-05 Resume Verified](BRAF_V600E_2026-12-05_Resume_Verified.zip) | 기존 연구·ChEMBL 선정 근거·Mol2Mol20 생성과 GNN/MLP/ADMET 비교를 묶은 당시 전체 패키지. 새 유사체 도킹 결과는 포함하지 않는다. |
| [2026-12-05 표본 근거 보완](BRAF_V600E_2026-12-05_GitHub_인수인계_표본근거_보완.zip) | 더 이전 공개 스냅샷. 후속 추론·비교와 이번 도킹 근거가 모두 포함된 것으로 해석하지 않는다. |

기존 독립 후보 20개·100 poses와 이번 19유사체+2대조·105 poses는 별도 실험이다. prior74와 TL58의 GNINA는 여전히 미실시다. 최신 전체 소스 준비 검사는 91/91 PASS이나 **남은 제출 단계는 Solar Pro4 최종 보고서 생성(본문 11pt, 20쪽 이내)과 별도의 새 Solar 세션 재생**이다. 이 인수인계 문서나 결과 검산이 그 완료를 대신하지 않는다.


## 2026-12-14 verified update (supersedes older output instructions)
- Final submission is DOCX only, body 11 pt, maximum 20 pages. PDF is optional, not required.
- Solar Pro4 must author the revised report from this skill and actual evidence. Root generate_report.py, generate_report_v3.py and generate_report_pdf.py are historical draft builders, not the official regeneration entry point. Do not run them over the final report.
- Fresh remote audit https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/49130116880 passed 82 original files, 114 integrity checks, 78 pre-Solar checks, 98 GNINA files/100 poses, 25 Mol2Mol checks. All 20 archive conflicts were semantically identical; exact bytes restored and prior bytes retained under report/refresh/previous_bytes.
- Use report/figures/independent_screening_flow.png and its JSON provenance. Historical 3000 and 2541 counts are manifest evidence, not raw recounts; saved 1200 library verified. Do not claim full historical API replay.
- First Solar draft exists; revised Solar DOCX and fresh Solar replay remain pending.
