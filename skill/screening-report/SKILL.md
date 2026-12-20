---
name: screening-report
description: Solar Pro4가 이 스킬을 실행하여 실제 BRAF V600E 실험 근거에 기반한 한국어 최종 보고서(DOCX)를 독립적으로 생성·검사한다. 상세 사용자 프롬프트는 필요하지 않다.
---

# BRAF V600E 딥러닝 기말프로젝트 — 독립 보고서 작성 스킬

## 0. 실행 요청을 받으면 반드시 이 순서로 수행

**보고서 생성 요청은 실제 터미널 실행 요청이다. GitHub 링크로 이 문서를 처음 읽었다면 다음 행동은 아래 clone 명령의 터미널 도구 호출이다.** 웹 열람은 시작 지침 확인용이며, 최신 로컬 checkout과 prepare 성공 기록을 얻기 전에는 목차·본문·DOCX 코드 작성이나 추가 실험 자료 웹 열람을 시작하지 않는다. CLI 명령을 채팅에 나열하거나 사용자에게 대신 실행하라고 요청하는 것으로 대체하지 않는다. 사용자에게 작성 방식 선택을 되묻지 않는다.

```bash
python -c "import pathlib,tempfile,subprocess; p=pathlib.Path(tempfile.mkdtemp(prefix='DeeplearningFinal-',dir=pathlib.Path.cwd())); subprocess.run(['git','clone','--config','core.autocrlf=false','--branch','main','https://github.com/elsana0822-max/DeeplearningFinal.git',str(p)],check=True); print('CHECKOUT_DIR='+str(p))"
```

clone의 실제 종료 코드와 `CHECKOUT_DIR`을 확보한 뒤 단계 1~2를 완료한다. **`run_source.json`이 없으면 아직 본문 작성 단계가 아니다.** 도구 호출이 실행되지 않고 문자열로만 표시되면 실행 성공으로 간주하지 않는다. 도구를 사용할 수 없으면 막힌 단계와 실제 사유만 보고하고 대체 DOCX를 생성하지 않는다.

| 관문 | 다음 단계로 진행할 실제 조건 |
|---|---|
| 1. 최신 clone | 새 작업 폴더, 로컬 HEAD = 원격 main SHA |
| 2. prepare | 종료 코드 0, 이번 실행의 run_source.json 및 evidence 생성 |
| 3~4. 근거 대조·본문 작성 | 필수 근거 열람, 이번 세션의 새 solar_text.json |
| 5. build → verify | 공식 코드로 생성, verify 종료 코드 0 및 docx_audit.json의 PASS_AUTOMATED_ASSETS_ONLY(표 13개·그림 16개·서지 16건) |
| 6~7. pagecheck·전달 | 전달 파일 SHA-256 = docx_audit.json, 실행 출처 = run_source.json; 실제 페이지·가독성·과학적 내용 별도 검토 |

**하나라도 생략하거나 실패했다면 해당 단계에서 원인을 해결한다.** 같은 원인의 재시도도 실패하거나 터미널/Git/Python을 사용할 수 없다면 중단 사유를 보고한다. 별도 Node.js/Python DOCX 생성 코드, 그림의 개별 다운로드·경로 추측·대체·placeholder, 구버전 코드/본문/감사 기록으로 우회하지 않는다. 검사를 통과시키려고 실험 원본·검증 코드를 바꾸지 않는다. verify 미실행·실패 DOCX 또는 필수 자산 누락 파일을 초안·완성본 어느 형태로도 전달하지 않는다. 우회 작업을 이미 시작했다면 그 작업을 중단하고 공식 시작 단계로 복귀한다. 렌더링 UNVERIFIED는 페이지 통과가 아니다. 이 조건은 reasoning 설정에 관계없이 적용한다.

- **역할:** Solar가 새 학술 본문·해석·결론을 직접 작성한다. 실험 원본 및 연결된 해석 근거가 사실의 권위이며, 원본 표·SMILES·그림·서지 삽입과 자동 검사는 오직 `scripts/solar_report_pipeline.py`가 담당한다. `report/history/`와 루트의 `generate_report*.py`는 과거 기록이다.
- **품질:** 필수 네 항목과 실제 실험·선정 이유·방법·결과·한계를 보존한다. 정확성과 충실도가 간결성보다 우선한다. ChEMBL 도킹 20개 성공, Mol2Mol 유사체 19개·대조 2개 성공이 최신 결과다. 초기 실패 및 이전 준비 상태와 구분한다.
- **분량·파일:** DOCX를 한 번 조립하고 동일 렌더링 PDF를 함께 제공한다(제출 허용 형식은 과제 조건 우선). 본문 11pt, PDF 실제 20쪽 이하(참고문헌 포함), DOCX 지정 시 Word 실제 20쪽 이하(호환 렌더러만 가능하면 17쪽 이하 안전 목표). 권장 글자 수는 검토 신호이며 필수 내용을 삭제하거나 20쪽을 채우려고 늘리지 않는다. PDF 미생성 시 검증된 DOCX는 보존하며 6~7단계의 미검증 표시·전달 조건을 따른다.

### 필수 실행 순서

1. **최신 저장소 확보:** 기존 복제본이 여러 개 있어도 탐색·비교·선택하지 않는다. 위 시작 명령을 저장소 밖에서 실행한다. 새 폴더에 clone하며 실패해도 기존 폴더로 전환하지 않는다.

종료 코드 0인 이번 세션의 clone이 반환한 `CHECKOUT_DIR` 절대경로만 공식 작업 루트로 고정한다(같은 세션의 최신 깨끗한 clone은 재사용 가능). 경로가 불명확하면 clone 출력의 `CHECKOUT_DIR`을 다시 확인하고 다른 복제본을 찾지 않는다. 루트의 AGENTS.md와 이 SKILL.md를 로컬 파일로 다시 읽고 근거 열람·명령·산출물 생성은 이 루트 기준으로 처리한다. 다른 복제본·외부 설치·캐시·인수인계 ZIP과 혼용하지 않는다. OpenCode 등록 스킬 경로는 `./skill`이다.

2. **근거 준비:** 아래 명령을 같은 루트에서 순서대로 실행한다. 두 SHA가 다르면 prepare 전 원인을 해결한다.

```bash
git rev-parse HEAD
git ls-remote origin refs/heads/main
python --version
python -m pip install -r requirements-report.txt
python scripts/solar_report_pipeline.py prepare
```

- Python 3.11 이상 및 requirements-report.txt만 필요하다. 설치된 패키지는 같은 Python의 import·버전으로 확인한다. 설치 제한 시 .venv를 사용하고 이후 모든 명령의 Python을 통일한다(Windows: `.venv/Scripts/python.exe`, Linux/macOS: `.venv/bin/python`). RDKit·CUDA·GNINA·Node.js 설치나 재학습은 불필요하다.
- prepare 종료 코드 0 및 `SOURCE_PACKET_READY_NOT_FINAL_REPORT 16 figures`와 이번 실행의 `report/work/` 아래 `run_source.json`(main·코드·근거 확인), `evidence.json`, `evidence.md`, `solar_text.template.json`, `runtime.json`(Python·패키지 버전)을 확인한 뒤에만 본문 작성을 시작한다. 명령·종료 코드·SHA를 실행 기록에 남긴다. 기존 폴더의 HEAD 확인만으로는 불충분하다.
- `.gitattributes`와 clone 옵션은 Windows LF/CRLF 자동 변환을 방지한다. 체크섬 불일치 시 원본을 삭제하거나 해시를 고치지 말고 실제 경로·기대/실제 SHA·줄바꿈을 확인한다. 기존 폴더를 보존하고 새 clone에서 prepare를 재시도한다. 정상 prepare에는 전체 ZIP 복원이 불필요하다. 원본 전체 독립 검산을 요청했거나 실제 복원이 필요한 경우에만 [원본 검산 절차](references/source_audit.md)로 복원·검산하며, 이는 전 모델 재학습·GPU 재도킹과 다르다.
- 필수 그림은 공식 FIGURES와 prepare 근거의 원본 PNG 16개이며 build가 로컬 파일을 직접 삽입한다. 아래 보충 그림은 해석 근거이고 자동 목록을 변경하지 않는다. 원본 불일치·필수 파일 누락 시 해결 후 진행한다.

3. **필수 열람:** 이 SKILL.md 전문, [필수 네 항목별 작성 기준](references/mandatory_sections.md), [표적 선정 근거](references/target_profile.md), [필수 상세 작성·검사 기준](references/required_detail.md), 생성된 `report/work/evidence.md` 및 거기 지정된 절별 원본·해석 근거를 모두 읽고 적용한다. 아래 상세 지침에서 연결하는 추가 근거도 실제로 확인한다. 이전 보고서 오류 점검은 `report/REPORT_REVISION_REVIEW_2026-12-13.md`, `report/REPORT_REVISION_REVIEW_2026-12-18.md`, 이 문서의 최종 체크리스트와 [18쪽 보고서 기반 최종 개선 기준](references/final_review.md)을 사용한다. `evidence.json`은 자동 추출한 표·그림·서지이므로 수동 수정하지 않는다.
4. **본문 작성:** 이번 실행의 빈 `report/work/solar_text.template.json`의 8개 키와 구조를 사용하여 `report/work/solar_text.json`을 새로 작성한다. UTF-8 JSON으로 저장한다(Windows의 UTF-8/UTF-16 BOM도 읽을 수 있다). 각 값은 한국어 본문 문단의 배열이다(제목·번호·표/그림 캡션은 조립 코드가 삽입하므로 작성하지 않는다). 아래 세부 기준에 따라 충분한 설명과 해석을 작성한다. **작성 전 evidence.md의 절별 필수 사실 카드(ID·원값·의미·출처)를 사용한다.** 카드의 원본값과 작성·검토 요점을 구별해 담당 절의 연구 사실과 해석만 새로 쓴다. 필수 단서 누락(MISSING_BODY_CUES)은 생성 차단, REVIEW_MEANING은 실제 의미 대조 대상이다. 실험명·수치·분모·비교 방향을 같은 문맥에 연결한다. evidence의 단계별 골격 수, 도킹 반례·동일 실행 seed/지표 집계, 생성 seed 및 독립 검산을 담당 절에서 한 번 해석한다. 연구 사실·해석만 쓰고 지침은 감사에 남긴다. final_review의 담당 절 기준으로 상세 수치를 한 번만 해석하고, 자동 표의 수치를 반복 나열하지 않은 뒤 build한다. 본문 약 15,500자는 권장 목표(자동 표·그림·서지 제외, 공백 포함). 16,500자 초과 시 조립 전에 절별 분량과 실제 중복을 확인하고 압축한다. 각 사실은 담당 절에 한 번, 자동 표는 상세 수치, 본문은 선정 이유·구조 변화·비교 의미를 맡긴다. 결론은 두 후보 역할·구조 확장 성과·고유 한계·재학습/검산을 통합하며 앞 절을 다시 나열하지 않는다. 글자 수 자체는 자동 실패나 상한이 아니다. 절별 목표도 유연하게 배분한다. 실제 페이지 기준을 충족하고 중복이 없다면 글자 수만을 이유로 필수 설명을 축소·삭제하지 않는다. 표·그림의 핵심 결과와 구조 변화는 반드시 본문에서도 해석한다. 표·전체 SMILES·그림·참고문헌은 원본에서 자동 삽입한다. 본문은 표 8의 구조를 해석하고 전체 SMILES를 재전사하지 않는다. 필요한 ID·수치만 evidence.md 원값에서 복사한다(추정·임의 수정 금지). 검사 통과를 위해 SMILES의 입체표기(`[C@H]`, `[C@@H]`, `/`, `\`)나 원본 과학적 사실을 변경하지 않는다. 인용은 JSON에서 숫자 대괄호로 작성하면 조립 코드가 DOCX 본문만 위첨자로 처리한다. 전체 해시는 감사 기록에만 둔다. 본문에 정확한 ID, 필요한 수치, 그림·표 번호 및 실제 주장을 뒷받침하는 서지 번호를 연결한다. 특히 [11] NCI 치료 배경과 [15] RDKit을 혼동하지 않는다. 과거 초안, 기존 solar_text.json, 검사 전용 모의 문장을 재사용하지 않는다. 새 checkout에 기존 작업 폴더가 남아 있으면 덮어쓰거나 삭제하지 말고 별도 위치에 보존한 뒤 빈 작업 폴더에서 prepare를 실행한다. 이번 세션에서 작성한 새 본문을 사용한다.
5. **실제 DOCX 조립:** 새 작업 폴더의 `report/work/final.docx`로 생성한다. 저장소에 이미 있는 `report/final.docx`나 과거 감사 파일을 이번 결과로 사용하지 않고 그대로 보존한다. 새 출력 파일이 이미 있다면 기존 작업 폴더를 보존한 뒤 새 작업 폴더에서 다시 실행한다. 작성 지시를 전달하거나 계획만 제시하는 것으로 종료하지 않는다.

```bash
python scripts/solar_report_pipeline.py build --docx report/work/final.docx
python scripts/solar_report_pipeline.py verify --docx report/work/final.docx
python scripts/solar_report_pipeline.py pagecheck --docx report/work/final.docx --pdf report/work/final.pdf
```

6. **완료 검사:** `report/work/docx_audit.json`의 자동 검사를 전부 통과해야 한다. 필수 상세 작성·검사 기준과 final_review.md의 14개 항목과 절별 대조 절차를 실제 본문에 적용하고, 방법–결과–결론의 사실 일치, 연구 내용 누락, 번호 인용 및 문체를 확인한다. pagecheck는 검증된 동일 DOCX를 Word 또는 LibreOffice로 렌더링한다. PDF로 요청한 경우 `page_audit.json`의 pdf.status=PASS_PDF_PAGE_COUNT_ONLY, 실제 PDF 페이지≤20 및 PDF SHA를 확인한다. DOCX 판정은 별도로 실제 Word 20쪽 이하(호환 렌더러 17쪽 이하 안전 목표), Word 미사용 시 미확인이다. PDF와 DOCX 판정이 다르면 그대로 알리고 DOCX가 20쪽을 보장한다고 주장하지 않는다. 기본 pagecheck는 DOCX와 요청한 PDF 모두의 판정을 요구하며 하나라도 실패하면 종료 코드 1이다. PDF가 최종 제출 형식이라고 명시한 경우에는 --pdf-only를 함께 사용한다(DOCX는 검토용 동반 파일이며 Word 페이지 판정을 별도 기록). PDF 실제 1–20쪽 통과 시 17쪽 안전 목표를 맞추려고 추가 압축하지 않는다. page_audit.json의 submission_page_gate가 PASS가 아니면 같은 checkout과 prepare 근거를 유지한 채 solar_text.json의 실제 중복·장황한 문장을 통합한다. 실패 DOCX/PDF를 보존하고 새 출력 경로로 build→verify→pagecheck를 반복하며 변경한 본문·최신 감사·전달 파일 해시를 대조한다. 실제 페이지 초과일 때만 중복 압축을 수행한다. Word COM/LibreOffice 미설치·변환 실패 등 UNVERIFIED 상태에서는 글자 수로 페이지를 추정하거나 반복 압축하지 않고 검증된 DOCX를 보존한다. Word는 공식 word_page_gate.ps1(실행 제한 240초)로 확인하고, PDF 내 실제 페이지를 대조한다. 페이지 초과나 UNVERIFIED 상태에서 해당 제출 형식의 완료를 선언하지 않는다. PDF 변환 실패 시 검증된 DOCX는 보존하고 PDF 미생성 사유를 안내하며 다른 조립 코드를 작성하지 않는다. DOCX만 명시 요청 시 --pdf 옵션 없이 기존 검사를 사용한다. 공식 조립 코드가 그림별 표시 크기와 그림·캡션 간격을 조정한다(화학 구조와 복잡한 그래프 보호, 원본 바이트·비율 및 전체 16개 유지). 실제 렌더링에서 배치·가독성을 검토한다. 오류가 있으면 해당 본문/근거/스킬/조립 코드를 바로잡고 재생성·재검사한다. 본문 사전 검사 실패 시 UTF-8 prose_audit.json의 실패 코드와 검사명을 확인한다. fact_contract_audit 및 기존 실패 상세 항목의 누락 사실·문단 위치를 한 번에 확인해 해당 문단만 수정한다. 수정 후 모든 기존 검사도 재실행한다. 전체 SMILES 오기는 표 8 참조로 바꾸되 구조 해석은 보존한다. 정확한 원본을 검사 통과용으로 변형하지 않는다. 첫 build 성공 후에도 이번 `prose_audit.json`의 `review_items`를 반드시 읽고 해당 문단을 근거와 대조한다(자동 실패 아님). 다른 절의 정답이 오기를 상쇄하지 않는다. final_review 기준으로 비교 방향·인용·실험 순서·누락·지시문·중복을 실제로 수정하거나 유지 이유를 기록한다. `budget` 초과와 실제 중복 후보가 함께 있으면 먼저 실제 중복을 통합하고 필수 의미를 재대조한다. 글자 수 자체는 자동 실패가 아니다. `repeated_sentences`, `topic_repetition_candidates`, `explicit_instruction_locations`의 절·문단 위치를 모두 확인한다. 중복 후보는 판단 단서이며 정확한 고유 설명은 유지하고 실제 중복만 담당 절로 통합한다. 각 절의 별도 요약 문단은 고유 사실을 기존 문단에 통합하고 반복 부분을 없앤다. 압축 전후 required_detail의 필수 사실·해석(특히 유사체별 비교·예측 변화/MAE·실패·재학습)을 대조하고 누락을 복원한다. 표는 수치, 본문은 해석을 보존한다. 실제 페이지 제한이 충족되고 필요한 설명이 유지된다면 권장 글자 수 초과 자체로 수정하지 않는다. 실제 의미를 대조하여 누락만 보완하고, 올바른 표현을 검사 문자열에 맞춰 변경하지 않는다. 실제로 수정한 문단 또는 유지한 근거를 coverage audit에 기록하고, 본문 변경 후 기존 DOCX를 보존하여 build→verify→pagecheck를 다시 실행한다. 렌더링 불가 시 실제 페이지 수를 추정하지 않으며 해당 검사는 미완료로 표시한다. 실제 표 13개·그림 16개·서지 16건의 삽입 및 절별 필수 번호 인용 검사와 실제 전달할 DOCX의 SHA-256이 docx_audit.json과 일치하는지 확인한다. 사본을 전달한다면 그 사본의 해시를 대조한다. docx_audit.json의 실행 출처가 run_source.json과 일치해야 하며, 미생성·검사 실패·필수 그림 누락·제출 형식의 페이지 초과 시 해당 형식 완성본 전달 금지. 호환 렌더러 PASS는 Word 페이지 수의 보증이 아니다. 자동 검사 통과는 과학적 내용과 렌더링 통과를 뜻하지 않는다.
7. **산출물:** 실제 `report/work/final.docx`와 `report/work/REPORT_COVERAGE_AUDIT.md`, 정상 렌더링 후 `report/work/final.pdf`를 제공한다. PDF는 검증된 동일 렌더링을 저장한 파일이며 별도 보고서 작성이 아니다. 사본 전달 시 PDF의 SHA도 page_audit와 대조한다. 감사 기록에는 필수 네 항목별 실제 절·페이지·그림/표·근거·판정과 자동 검사, 실제 페이지·서식, 모델과 확인 가능한 reasoning 설정, 미검증 항목을 남긴다. 현재 세션의 검산과 과거 기록, 별도 새 세션 재생을 구분한다. 파일과 확인 결과만 간결하게 안내한다. GitHub 반영은 요청 및 권한이 있을 때만 한다.

### 절별 본문 작성 계약

| 키 | 필수 본문 내용 |
|---|---|
| target | 질병·타겟 선정 근거, MAPK·치료 내성, 공결정 구조와 연구 질문 |
| models | 각 모델의 입력·출력·선정 이유·보완 관계·실제 환경·성능·한계 |
| data | 개발 데이터와 독립 표본의 구분, 수집·제외·골격·도킹 전 선정 |
| docking | 재도킹 검증, 실패·재시도, 탐색 기준·민감도·선정 비교 |
| leads | 두 최종 후보 각각의 구조(3–5문장)와 실제 물성·ADMET·도킹 비교 |
| generation | prior/TL의 RNN·Mol2Mol의 Transformer 구분, 입력·생성·선별·평가 범위 |
| analogues | 새 도킹·실패·rank1 예외, 자기 출발 구조 비교와 세 유사체의 구조 변화·지표 상충 |
| conclusion | 두 후보의 역할과 구조 확장 성과, 과학적 한계 및 검증 범위 |

각 절의 설명은 아래 상세 연구 지침을 충족해야 한다. **절별 evidence.md에 자동 제공되는 해석 근거와 원본을 먼저 확인한 후 작성하고, final_review.md의 절별 대조 절차로 수정한다.** 표가 제공하는 세부 수치는 반복 전사하지 말고 비교의 의미를 설명한다. 본문은 연구 보고서 문체로 작성하고 작성 명령문, 개인 PC 경로, 긴 해시, 자기검증 안내를 복사하지 않는다. 공통 한계는 결론에 통합하고 모델의 학습 목적을 부정하지 않는다. 참고문헌 번호를 해당 주장과 연결한다.

## 최신 독립 검산 및 그림 활용

아래 `figures/` 상대 경로는 모두 **`experiment/report_evidence_2026-12-18/figures/`**를 뜻한다. `experiment/figures/` 또는 Mol2Mol 분석 폴더의 `figures/`와 혼동하지 않는다. `experiment/report_evidence_2026-12-18/`의 [README](../../experiment/report_evidence_2026-12-18/README.md), `audit.json`, `independent_structure_audit.json`, `three_analogue_comparisons.csv`, `VERIFIED_REFERENCES.md`를 먼저 읽는다. 실제 검산 실행은 https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/50258566981 이며 111개 검사 PASS, 실제 좌표 및 원본 예측 행 기반 그림 11개 확보(10개 신규 생성, 1개 원본 복사)다. 재생 코드는 `scripts/build_report_evidence_2026_12_18.py`이다. 재훈련/재도킹/임상 검증이 아니다.
- 모델 평가: `figures/rf_gcn_measured_vs_predicted.png`, `figures/gcn_training_history.png`, `figures/esol_test_mae_baseline.png`, `figures/esol_test_scatter_original.png`, `figures/esol_training_history.png` 를 해석 근거로 확인한다(필수 삽입 그림의 선택·경로는 공식 코드에 맡긴다). 동일 test45의 실제 예측 쌍과 지표를 읽는다.
- 구조 및 도킹: `figures/reference_redocking_3d_pocket.png`, `figures/CHEMBL7312_3d_pocket.png`, `figures/CHEMBL266979_3d_pocket.png`를 활용한다. 공결정 5I4와 실제 rank1 좌표, 수용체 Cα trace/포켓 원자를 원래 좌표계에서 시각화한 것이며 단백질 표면·실측 결합 검증은 아니다.
- 구조 확장: 각 `figures/M2M_*_seed_comparison.png`의 세 쌍 및 CSV와 RDKit 독립 구조 검산을 사용해 변화와 지표 상충을 설명한다.
- 참고문헌: `VERIFIED_REFERENCES.md`에서 확인한 실제 제목·저자·DOI를 사용한다. 예전 잘못된 Schneider 제목이나 Bentley/MURKSO 인용을 복사하지 않는다.
- 새 근거의 수치와 화학 구조는 해당 실험 폴더를 권위로 사용한다. 최종 DOCX 작성 전에 파일 존재 및 audit 상태/해시를 검증하며, 실제 그림을 삽입하고 캡션을 대조한다.

작성 전에 다음 최신 검토 및 실험 해석 파일을 모두 실제로 읽고 연결된 원본 CSV/JSON/그림을 대조한다. 이 파일들은 제출 본문이 아니라 작성 근거다.
- `report/REPORT_REVISION_REVIEW_2026-12-18.md` (14개 수정 항목 전수 확인)
- `experiment/screening/independent_chembl/gnina_pilot/final_selection/structure_evidence/REPORT_INTERPRETATION.md`
- `experiment/results/mol2mol_gnina_22/analysis/REPORT_INTERPRETATION.md`
- `experiment/results/solubility_mlp/REPORT_INTERPRETATION.md`

수치의 권위는 원본 실험 CSV/JSON 및 검산 결과에 있다. 해석 파일과 불일치하면 원본을 확인하고 중단/갱신한다. 화학 구조 설명은 원본 SMILES, atom/bond JSON, 실제 2D 그림과 세 방향 대조한다. 그림 캡션의 delta 정의와 부호는 분석 CSV와 대조한다. 독립 스크리닝 흐름도는 `report/figures/independent_screening_flow.png` 및 JSON을 사용한다. 모든 그림 경로를 실제 확인하고 누락 표시나 로컬 절대경로가 본문에 남으면 완료 금지. 모델별 실제 평가와 최종 후보의 선정 지표를 빠짐없이 압축 제시한다. 절별 사실 카드의 유사체 ID별 유지·변경 구조, 모델별 학습 집합, 지표·분모를 해당 원본과 대조한다. 실제 후보/유사체 ID 전체는 원본 목록과 대조한다. 의미 오류·필수 누락·지시문·명백한 중복부터 수정하고 기존 필수 사실을 재검사한다.

작성 지시문을 보고서 본문에 복사하지 않는다. 문헌은 실제 원전의 저자·제목·연도·DOI를 확인하고 확인 불가 서지는 만들지 않는다. 실제 좌표 기반 도킹 그림과 모델 평가 그림을 우선 활용하며, 미생성 그림을 존재한다고 쓰지 않는다. DOCX 렌더링 후 표 행 분리, 머리글, 캡션, 그림 크기, 본문 11pt 및 20쪽 제한을 검사한다. 최신 검토 14항목 각각의 근거·실제 페이지·판정을 coverage audit에 남긴다. 미완료 항목을 숨기거나 최종 PASS로 처리하지 않는다. 기존 보고서와 실험 원본은 보존한다.

## 보고서의 필수 네 항목 — 본문에서 빠지면 작성 미완료

작성 전에 [필수 항목별 근거·작성 기준](references/mandatory_sections.md)과 [질병·타겟 선정 근거](references/target_profile.md)를 읽는다. 다음 네 항목을 **최종 보고서 본문의 식별 가능한 절**로 작성한다. 제목이나 모델명·화합물 ID 목록만 적는 것으로 충족했다고 판단하지 않는다.

| 교수님 필수 항목 | 본문에 반드시 들어갈 설명 | 확인할 근거 |
|---|---|---|
| 1. 질병·타겟 단백질 선정 | 왜 BRAF V600E 변이 양성 흑색종인가 → 질병과 표적의 관계 → 활성 자료와 공결정 구조를 활용할 수 있는 이유 → 왜 7P3V chain B·5I4인가 | `references/target_profile.md`, 원본 구조·변이 감사, NCI·RCSB 출처 |
| 2. Virtual screening 모델 선정 | 모델마다 입력·출력·선정 이유·다른 모델과의 보완 관계·계산 자원·실제 검증 결과를 설명. RF는 비교용 고전 ML로 구분 | 아래 모델 표, 코드·평가 manifest, 모델 다양성 근거 문서 |
| 3. 최종 후보 물질의 구조 | 두 후보의 ID와 정확한 2D 구조를 함께 제시하고 고리 골격·주요 작용기·연결 순서·입체화학을 설명. 구조적 특징과 실제 예측 지표의 장단점을 구분해 선정 이유를 연결 | `final_selection/structure_evidence/`의 구조 검산 자료, 원본 SMILES·선정표·2D 그림 |
| 4. 분자 구조 탐색 범위 확장 | prior·전이학습·Mol2Mol의 차이, 두 출발 구조의 직접 입력, 생성·필터·유사도 조건·중복 기준, 같은 모델 및 자기 출발 구조와의 비교를 설명 | REINVENT 원본과 Mol2Mol 생성·후속 예측·실제 도킹 감사 |

위 표의 `final_selection/`은 `experiment/screening/independent_chembl/gnina_pilot/final_selection/`을 뜻한다. 구조 설명 자료는 실제 원본 SMILES에서 생성된 검산 자료를 사용한다. 원본 복원·검산 때는 `python scripts/build_final_candidate_structure_evidence.py`로 재생한다. 후보 구조를 보고 검증되지 않은 결합기전·구조활성관계·신규성을 만들어내지 않는다.

보고서 생성 후 **`report/work/REPORT_COVERAGE_AUDIT.md`**에 네 항목의 실제 절·페이지·그림/표 번호·근거 경로를 기록한다. 자료가 있는 절마다 핵심 그림·표를 기존 해석 문장에 각각 참조하고 `evidence.md`의 전역 번호·제목과 대조한다. 절별 근거·인용 기준은 `required_detail.md`, 중복·인용 문체 검토는 `final_review.md`를 따른다. 아직 생성하지 않은 보고서에 대해 PASS나 페이지 번호를 미리 채우지 않는다. 본문 11pt·전체 20쪽 이내·Solar Pro4 작성과 새 세션 재생 여부도 실제 확인 범위대로 기록한다. 파일 해시 검사 PASS만으로 이 네 항목의 설명 품질이나 보고서 재현성이 검증됐다고 쓰지 않는다.

## 재개 후 우선 확인할 현재 근거

`docs/RESUME_CHECKPOINT_2026-12-14.md`와 `docs/RESUME_STATE_2026-12-14.json`에서 현재 상태를 확인하고, `docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md`와 `experiment/results/mol2mol_gnina_22/validation/audit.json`을 읽는다. 날짜가 이전인 이력 문서의 “미실행”이나 원본 CSV에서 복사된 오래된 상태 열을 현재 결과로 해석하지 않는다. **2026-12-05 당시 71/71 검사의 근거는 [당시 성공 실행](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47530764455)**이다. 현재 `experiment/results/final_submission_precheck/READINESS_STATUS.json`은 새 도킹 근거 검사를 포함한 **91/91** 기록이며 과거 검사 수와 구분한다. 새 Mol2Mol 도킹은 별도 `PASS_MOL2MOL_GNINA_RESULTS` 감사를 확인한다. 이 검사들은 Solar 보고서 생성·새 세션 재생 완료를 뜻하지 않는다.

**ChEMBL 선정 방법은 보고서 연구방법과 한계에 반드시 쓴다.** `docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md`와 `src/build_candidate_library.py`를 대조한다. 당시 API 총2,921,148건 중 첫 연속6페이지×500건(offset0/500/1000/1500/2000/2500)만 조사했다. 무작위·층화·활성순 표본도 아니며 표본선정에 seed42를 사용하지 않았다. 3,000은 최초 계산범위 설정으로 교수님 지정값이나 16GB의 물리적 처리 한계가 아니다. 실제 수집은 원격CPU에서 수행했다. 명시된 비소분자 유형47, 구조문제134, 기존BRAF중복6, Ro5위반>1인243, 빈scaffold29를 제외해2541개를 남기고, Ro5위반수/ChEMBL ID 문자열 정렬·scaffold당최대2·전체1200 상한을 적용했다. 최종1200개/912scaffold를 전체ChEMBL의 대표표본으로 표현하지 않는다.

**수집 재현성의 경계를 명시한다.** 저장된 최종1200 CSV와 당시3000 API 원본행은 다르다. 당시 원본3000행 전체는 보존되지 않았고 API 기본정렬·시점도 고정되지 않아 재호출로 동일3000행을 보장하지 못한다. 적격2541→1200의 차이1341개를 scaffold 정원과 전체상한으로 세분한 로그는 없으므로 임의 분해하지 않는다. 유형필터는 `None`도 허용하고 그 뒤 구조필터를 적용한 사실을 유지한다.

**Mol2Mol 후속 예측과 현재 상태:** `experiment/results/reinvent4_lead_mol2mol/current_evidence/audit.json`, `scorecard.csv`, `REPORT_NOTES.md`를 읽고 원본 성공 매니페스트·해시·분자ID와 대조한다. 원본의 `NOT_INFERRED`/`NOT_COMPUTED`/`NOT_DOCKED`는 입력에서 복사된 과거 상태문구이며, 현재는20개 모두 실제GNN·MLP·ADMET 예측이 있고 새 GNINA는19개 성공·1개 준비실패다. 최신 current_evidence와 새 Mol2Mol 도킹 감사·통합표를 함께 읽는다. 생성20개는 입체표기 포함canonical SMILES 기준이고 연결성 기준은18개, 저장Murcko scaffold 기준14개다. 세 생성 실험 합계는 입체표기 기준152개/연결성 기준150개다. 전 세계 신규성이나152개의 서로 다른 골격을 뜻하지 않는다.

**구조 확장 가산점의 근거와 해석:** 실제 선별 구조CHEMBL7312·CHEMBL266979→Mol2Mol 유사체→동일활성/용해도/ADMET 모델→새 GNINA 평가→자기seed와 비교하는 설계를 설명한다. 자기seed 대비 활성예측상승9행, 용해도예측상승6행, 동시상승4행을 실제 약효 개선으로 쓰지 않는다. 동시상승4행 중2행은 동일연결성의 입체표기 차이이고 예측도 같다. ΔpIC50 약0.032–0.096과 testMAE 약0.84의 크기 비교는 참고이며 유의성검정이나 pairwise 불확실성 구간이 아니다. ADMET 원시 endpoint별 방향·변화를 함께 설명하고 서로 다른 모델 점수를 가중합하지 않는다. **Mol2Mol 유사체19개에는 실제 GNINA 결과가 생겼지만 실측활성은 여전히 없다.**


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

- Codex ChEMBL37 **BRAF parent activity 25,898 rows** → IC50 **11,017 rows** → 구조화된 V600E 근거 strict **499 rows / 472 unique structures** (74 assays, 57 documents) → assay 내 반복 pIC50 중앙값 집계 490그룹, assay별 중앙값 범위 1 log 초과 구조 3개 제외 후 구조별 중앙값 집계 → **469 unique training-development molecules / 188 Murcko scaffolds**. Scaffolds 분리한 train **403**, validation **21**, held-out test **45**.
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
- 두 후보별로 2D 구조에서 확인한 고리·작용기·연결 순서·입체 표기를 3–5문장으로 설명한다. `final_selection/structure_evidence/`의 원본 SMILES 기반 계산과 패턴 매칭 근거를 사용하고, 에스터와 아마이드, 케톤과 알코올을 혼동하지 않는다. 도킹 접촉을 실제 수소결합·필수 약효단으로 단정하거나 두 구조만으로 인과적 SAR을 주장하지 않는다. 7개 선정 flag는 저장된 결과에 적용한 탐색적 분류 규칙이며 도킹 전 사전등록된 기준이라고 쓰지 않는다.
- 실제 7P3V 단백질 포켓 heavy-atom 4 Å 접촉 잔기: CHEMBL7312 **11개**(5I4 native 접촉과 공통 9개), CHEMBL266979 **15개**(공통 14개). 접촉 수는 실측 결합력·H-bond 확정이 아니다.
- 필수 선정 근거(표·그림): `experiment/screening/independent_chembl/gnina_pilot/final_selection/{20_compounds_evidence_flags.csv,balanced_followup_shortlist.csv,cutoff_sensitivity.csv,shortlist_manifest.json,priority_2D_structures.png,gnina_two_score_comparison.png,20_compound_evidence_matrix.png,gnina_top1_contact_geometry.csv}`. `src/analyze_gnina_contact_geometry.py`로 기하학적 접촉 재생 가능.

## 5. REINVENT4 RNN 가산점 — 사전학습 prior 생성과 BRAF train-only 전이학습 **실제 둘 다 성공**

**사전학습 공식 RNN 실제 생성:** `experiment/results/reinvent4_cpu/{prior_provenance.json,raw_reinvent4_samples.csv,generation_qc_manifest.json,generated_qc_candidates.csv}`에서 REINVENT4 공식 v4.8 git SHA `80a8d21aefd9c0d3ec806377522effb30cfca12a`, 공식 PubChem pretrained prior SHA256 `fe8cd1678452ad292a8f93e97cb19a85959b729e17113e157180d5e69ae89ef3`, seed42, CPU sampling을 확인. **96 요청→91 실제 출력→RDKit·Ro5·Murcko·기존 BRAF/1,200 중복 제외 후 74개 고유 구조/72 scaffold**; 성공 manifest `REAL_REINVENT4_PRIOR_SAMPLING_AND_RDKit_QC_ONLY`. **생성은 비조건부이고 학습 데이터 BRAF 전이학습이 아니다.**

**생성물 74개 모델 평가도 실제 완료:** `experiment/results/reinvent4_cpu/{generated_GNN_MLP_predictions.csv,generated_prediction_manifest.json,generated_GNN_MLP_ADMET_predictions.csv,generated_ADMET_manifest.json}`. 기존 BRAF GCN와 ESOL MLP 재사용으로 74개 활동·logS 예측, ADMET-AI v2.0.1 **74개×104 특성/결측0**. 104열 중 약 절반은 DrugBank percentiles이므로 104개 모델로 세지 않는다. **이 74개에 실제 GNINA docking은 아직 없다.** 예측은 실측 IC50/logS/독성이 아니다. 실제 Matplotlib/RDKit 구조 그림 `experiment/results/reinvent4_cpu/figures/`의 provenance CSV 참조.

**BRAF V600E train-only REINVENT4 전이학습도 실제 성공:** 공식 prior에서 **strict469 dataset의 train 분할 안 pIC50≥7**인 **293개 SMILES로 2 epochs (batch32, seed42)** 학습, 별도 validation14는 검증용으로 제공, heldout test45는 **학습·validation 모두 제외**. 결과 RNN 가중치 `experiment/results/reinvent4_tl_cpu/BRAF_train_adapted_agent.model`, 해시 `76377b3a89c3e5170af99cde7ca2468488fd1eff9826050f67264964f2cf3dad`; `prior_and_tl_provenance.json`, `actual_tl_config.toml`, `sampled_from_BRAF_TL_agent.csv`, `generation_qc_manifest.json`, `generated_qc_candidates.csv`. 실제 **80 요청→77 원본 생성→58개 구조·56 scaffold** 필터 통과; success `REAL_REINVENT4_BRAF_TL_SAMPLING_AND_RDKit_QC`. **강화학습(RL), 표적 결합 효능 확인, 임상 검증이나 새 생성물 도킹을 수행했다는 뜻이 아님**. 전이학습은 소량의 활성 관련 분자 구조 분포에 편향을 줬을 뿐이며, 생성한 58개가 활성을 갖는다는 확인은 없다.

`src/score_reinvent4_tl_generated.py`의 결과 `experiment/results/reinvent4_tl_cpu/generated_prediction_manifest.json`가 `REAL_REINVENT4_BRAF_TL_GENERATED_GNN_MLP_EXPLORATORY_INFERENCE`으로 실제 저장됐을 때에만 TL 생성 58개에 대한 후속 GNN·MLP 점수를 보고한다. 파일이 없거나 실패라면 **TL 생성 성공까지만** 보고한다. 우선 선정된 ChEMBL 두 구조 CHEMBL7312/CHEMBL266979와 REINVENT에서 생성된 구조를 같은 집합으로 혼합하지 마라.

모든 분자는 시험관에서 확인된 BRAF 저해제라는 주장을 금지. 시험군 20개와 생성형 74/58개 세트는 출처와 선택 기준이 다르다. 생성형 prior의 성능을 다양한 구조 생성으로 설명하고 신규 화합물에 대한 BRAF 저해 활성·선택성·실험 안전성을 외삽 과장하지 않는다.

## 2026-12-05 최종 후보를 출발 구조로 사용한 REINVENT4 Mol2Mol 가산점 실험 — 실제 생성 완료

**교과목 요구사항과의 연계:** 기존 사전학습 RNN으로 처음부터 생성한 74개 분자와 BRAF 학습 세트만으로 전이학습한 RNN의 58개 분자는 탐색적 구조 생성 결과이며, **최종 스크리닝 후보 두 개에서 직접 파생된 구조가 아니다.** 교수님의 REINVENT 구조 확장 취지를 더욱 직접적으로 반영하기 위해, 본 프로젝트에서는 정확한 20개 화합물의 최종 점수표에서 `CHEMBL7312`와 `CHEMBL266979`를 두 개의 `Input_SMILES` 출발 구조로 사용하여 **공식 REINVENT4 Mol2Mol을 실제로 실행했다.** Zenodo 20701824의 공식 사전학습 Mol2Mol 파일: `pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior`, SHA256 `3bdf03adb4e77f21a1d344adcb8b2e18f06004cf9b9f276e412c5a7c4468ea31`; REINVENT4 v4.8 git SHA `80a8d21aefd9c0d3ec806377522effb30cfca12a`. CPU, 난수 시드42, 출발 구조당48개 생성 요청, 다항분포 샘플링, 온도1.0, 입력 SMILES 무작위화.

**실제 결과:** 모델이 출력한 SMILES 80개에 RDKit 구조 유효성, Ro5 위반 1개 이하, 비어 있지 않은 Murcko 골격, 자기 출발 구조에 대한 Morgan 반경2/2048비트 유사도 **0.35 이상 1 미만**, 골격당 최대2개 조건을 적용하고, BRAF469개, ChEMBL 독립 라이브러리1200개, 사전학습 RNN 생성74개, BRAF 전이학습 RNN 생성58개 및 두 출발 분자와 SMILES가 정확히 일치하는 구조를 제외하여 **프로젝트 내에서 중복되지 않는 14개 골격의 유사체 20개**를 확보했다. CHEMBL7312 유래13개, CHEMBL266979 유래7개다. 따라서 사전학습 생성74개 + BRAF 전이학습 생성58개 + 출발 구조 기반 유사체20개 = **프로젝트 내 중복되지 않는 생성 구조152개**이나, 이를 BRAF 저해 활성이 입증된152개 분자 또는 모두 표적에 도킹한 구조로 자동 해석할 수는 없다. Mol2Mol 방식은 조건부 생성이며, 최적화된 BRAF 활성이나 강화학습 수행을 입증하지 않는다. 생성 단계의 상태(후속 예측 및 도킹 이전) `ACTUAL_REINVENT4_MOL2MOL_TWO_SELECTED_LEADS_GENERATION_ONLY`, `experiment/results/reinvent4_lead_mol2mol/mol2mol_generation_manifest.json`. 전체 입력과 원본 출력 `seed_final_two_screening_leads.smi`, `raw_mol2mol_lead_analogues.csv`, `lead_seeded_analogue_candidates.csv`. 바로 활용할 수 있는 한국어 설명과 주의사항은 `docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md`에 있다.

**각 단계를 별도로 검증한다:** 전체 유사체20개의 GNN/MLP 및 ADMET 예측에는 각각의 `generated_prediction_manifest.json` / `generated_ADMET_manifest.json`과 정확한 ID/SMILES 대응이 필요하다. 실제 도킹은 후속 실험이다. `experiment/results/mol2mol_gnina_22/validation/audit.json`을 읽고 도킹에 성공한 유사체19개, 기록된 준비 실패1개, 동일 실행에서 평가한 출발 구조 대조군2개를 보고한다. 예측 매니페스트가 없다는 사실만으로 도킹을 시도하지 않았다고 판단할 수는 없다. 필요한 근거를 검증할 수 없으면 누락된 구체적인 증빙을 명시하고 최종 보고서 생성을 중단한다. 실패한 유사체의 친화도 점수를 지어내거나 과거 출발 구조 점수로 새 대조군 점수를 대신하지 않는다. 기존 스크리닝 후보와 생성 유사체를 구분한다.


## 보고서 서식·레이아웃·금지 문구 규칙

1. **별도 표지·목차 페이지 금지 & 중앙 정렬 컴팩트 헤더 (허용 항목 외 작성 금지):**
   - **별도의 표지 페이지(제목 뒤 페이지 나누기 `page_break`)와 별도의 목차(Table of Contents) 페이지를 절대 만들지 않는다.** 첫 페이지 상단 헤더 바로 아래에서 페이지 전환 없이 즉시 `1. 질병 및 타겟 단백질 선정` 본문을 시작한다.
   - 별도 표지 페이지 없이 첫 페이지 상단이 깔끔한 표지 느낌을 주도록 **상단 헤더 블록은 모두 중앙 정렬(`CENTER`)**로 배치한다.
   - 상단 헤더 블록에 넣을 항목은 **오직 다음 4가지 정보로만 제한**하며, 한 줄씩 불필요하게 길게 늘여 쓰지 말고 3–4줄 이내로 압축한다:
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


### 실제 그림 배치와 원본 보존

- 자동 조립 코드가 원본 또는 검증된 파생 PNG를 삽입한다. `experiment/` 원본 이미지는 수정하지 않는다. 독립 스크리닝 흐름도는 `report/figures/independent_screening_flow.png`를 사용한다.
- 사전학습 생성 구조는 `report/figures_split/reinvent4_eight_diverse_generated_2D_wide_4x2.png`를 사용한다. Mol2Mol은 실제 seed별 비교 그림 3개를 사용한다. 필요 시 기존 가로형·분할 그림을 추가 활용한다. 분할 파일이 없는 경우에만 `python skill/screening-report/scripts/split_grid_figures.py`로 재생한다. 세로 원본을 작게 줄여 삽입하지 않는다.
- 일반 그림은 가독성과 원본 종횡비를 유지하며 높이 약 3.8인치 이하를 우선한다. 그림과 캡션을 함께 배치하고, 큰 빈 공간이 생기면 설명과 그림 배치를 조정한다. 필요 시 자동 조립 코드의 배치를 고치고 다시 검증한다. 그림을 삭제하거나 글씨를 줄여 20쪽 조건을 맞추지 않는다.
- 표의 긴 SMILES는 별도 표로 두고, 표 행이 페이지 경계에서 갈라지지 않도록 하며 머리글을 반복한다. 캡션은 실제 그림 내용과 일치해야 한다. 긴 출처 경로는 짧은 파일명과 감사 문서의 근거 경로를 통해 추적할 수 있게 한다.
- 20개 후보의 다중 지표 행렬, 학습 곡선, ESOL 영역 이동 및 나머지 검증 그림도 실제 근거로 확인한다. 필수 자동 삽입 그림 외의 보충 그림은 해석에 필요한 경우 배치한다. 동일 내용을 반복하는 그림·표는 추가하지 않는다.

## 최종 제출 및 재현 검사

- `experiment/`: `source_codex37` 원본, RF/GNN/MLP/ADMET/GNINA 실험, 모든 ID별 예측 CSV·행 수, 실패 이력, 생성형 (실제로 성공한 경우), 2D 분자 및 Matplotlib 그림.
- `skill/`: 본 SKILL.md 및 정확한 상대경로. `opencode.json`에서 인식되는지 새 세션 확인.
- `report/`: Solar가 결과를 실제로 작성하는 위치. 아직 이번 실행의 `report/work/final.docx`가 없으면 '최종 제출 완료'라고 쓰지 않는다.

- 본문 검토: 필수 네 항목이 실제 설명으로 충족됐는지, 두 데이터 계보와 선정 이유, 모델별 평가, 두 후보의 구조와 지표, 세 생성 실험의 범위, 실패·예외·상충 및 한계가 빠짐없는지 확인한다. 기존 15쪽·14쪽·9쪽 초안의 오류는 검토 근거이지 현재 결과가 아니다.
- 자동 표·그림·서지 검사에 더해 본문의 과학적 주장과 인용·그림 캡션을 원본과 대조한다. 원본 ID·설정·해시 불일치, 필수 근거 누락이 해결되지 않으면 완료하지 않는다. 원본에서 확인된 실패와 점수 공란은 그대로 보고한다.
- 최종 검산: 새 checkout → 원본 복원·ID·해시·포즈 검산 → Solar 새 세션에서 이 스킬 실행 → 실제 DOCX 작성 및 검사 → 별도 새 Solar Pro4 세션에서 같은 간단한 요청으로 재생한다. 작성 시험은 Medium, 교수님 재현 환경에 맞춘 최종 시험은 Max로 수행한다. 문장 동일성은 필요 없으나 핵심 실험 수치·구조·선정 근거·해석·필수 항목·그림·서식은 일치해야 한다. 저장된 감사나 자동 조립 검사만으로 Solar 재현 PASS를 주장하지 않는다.
- 원본 및 기존 초안은 보존한다. 기존 스킬의 전체 이력은 `report/history/SKILL_2026-12-18_before_compaction.md`에 남긴다. 실행할 현재 기준은 이 문서와 필수 참조 파일이며 이전 이력의 중복 명령이 현재 실행 절차를 대체하지 않는다.

### 이전 오류 재발 방지 체크리스트

1. 데이터 계보 분리: strict BRAF 활성 기록 필터 그림 `experiment/figures/chembl_strict_filter_funnel.png`는 개발 데이터 설명에만 사용한다. 기록 499와 고유 개발 구조 469를 구분한다. 독립 라이브러리 3000→2541→1200(912 scaffold)→20→2는 검증된 실제 집계 기반 그림을 자동 삽입한다. 원본 CSV/manifest에서 수치를 확인하고 그림 제목·축·단위·캡션과 실제 픽셀을 대조한다. 전체 활성 기록 수는 원본에서 재확인(기존 Skill 25,898과 보고서 그림 판독 차이 가능).
2. 표본 선정 방법은 후보 선정 절 앞에 배치한다. API 첫 6페이지, 편의표본, 3000 선택 이유, 제외 건수 47/134/6/243/29, scaffold당 2개 및 1200 상한을 명시한다. 원본 3000행 미보존과 대표성 한계는 한계 절에 남긴다.
3. 개발 469 구조의 train403/validation21/test45와 독립 1200을 구분한다. RF/GNN 동일 test45 성능 및 GNN이 RF보다 우수하지 않았음을 명시한다. GNN을 스크리닝에 사용한 실제 설계 근거를 기록에서 확인하고, 근거가 없으면 사후 정당화하지 않는다. assay 이질성 등은 가능한 원인으로 표현한다. ESOL 전체 QC와 test36을 구분한다. RF·GCN은 BRAF469 개발 세트의 train 분할, MLP는 별도 ESOL 개발 세트의 train 분할을 사용한다는 사실을 결론에서도 유지한다.
4. 모델 비교표의 REINVENT4 도킹 범위는 prior/TL 미실시, Mol2Mol 유사체19+대조2 성공, 준비 실패1로 정정한다. '생성형 GNINA 미실시' 같은 포괄 문구 금지.
5. 시각화: 개발 필터와 독립 스크리닝 흐름, RF/GNN 평가 및 MLP 실제 평가, 기준 재도킹, 두 후보 2D 및 가능한 실제 3D 포즈, seed별 Mol2Mol 구조 비교, 도킹 변화 및 상충 그림을 우선한다. 실제 저장 데이터/구조로만 생성하며 측정-예측 쌍이나 포즈가 없으면 누락 이유를 기록한다. 그림 파생물은 검산된 실험 근거 폴더 또는 report/figures_split/·report/figures/에 저장하고 원본을 변경하지 않는다. 기존 분할 스크립트 출력의 실제 배치와 ID를 확인한다. prior 그림만으로 seed 기반 확장을 대신하지 않는다.
6. 두 후보 비교표에 ClinTox 및 필요한 구조 지표를 원본에서 확인하여 포함한다. 긴 SMILES는 별도 표기한다. 접촉은 기하학적 접촉이며 수소결합/효능 증거로 표현하지 않는다. 결론에 물성 균형 후보와 도킹 대안, Mol2Mol 도킹 두 지표 개선3행과 GNN/logS 동시 개선4행의 교집합0을 명시한다. 실패 및 rank-1 예외를 보존한다.
7. 질병 선정은 MAPK 지속 활성 및 기존 치료 내성 등 확인된 문헌 근거를 보완한다. RF, GCN, ESOL, ADMET-AI, GNINA, REINVENT4, Ro5 원 논문의 정확한 서지와 DOI를 확인 후 인용한다. 미확인 서지 금지. 학술 문체를 사용하고 '숨기지 말아야 할 예외' 등 프롬프트 문구를 제거한다.
8. 서식: 제목 중복 제거, 본문11pt, 최대20쪽, 별도 표지/목차 금지. 그림 아래 단일 캡션 및 출처, 모든 표 순차 번호, 표 헤더 반복과 행 분할 방지, 소제목과 다음 문단 연결, 그림과 캡션 함께 배치, 긴 경로는 짧은 출처 키와 부록 매핑으로 추적 가능하게 유지. PDF 실제 20쪽은 상한이며 DOCX 제출 시 Word 20쪽, 호환 렌더러 17쪽 이하 안전 목표를 적용한다.
9. 재생성 후 실제 DOCX 전 페이지 렌더링 검사, 그림 내용-캡션 대조, 원본 수치/ID 검산, PDF 제공 시 DOCX/PDF 동일 렌더링 및 각각의 해시 일치, 본문 글자 크기/페이지 수 확인을 별도로 기록한다. 기존 15쪽 파일은 검토 기준이며 수정 완료본이 아니다. 독립 새 세션 재현 전에는 재현 완료를 주장하지 않는다.

10. 최종 후보 ID/SMILES/분자식·분자량은 원본과 자동 검사 결과를 확인한다. 생성 유사체의 SMILES를 기존 후보에 붙이지 않는다. 참고문헌은 검증된 원전 서지를 자동 삽입하고 본문에서 번호 인용을 연결한다.
11. 9쪽 초안처럼 그림 0개, 선정·민감도 누락, ADMET·LogP·QED·경고 지표 누락, 생성 요청/출력 혼동이 있으면 작성 미완료다. 수치·표·그림을 임의로 변경하지 않으며 자동 검사 실패를 숨기지 않는다.

### 저장된 검산 결과의 범위

- 새로운 원격 검산 https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/49130116880 에서 원본 파일82개, 무결성 검사114개, Solar 작성 전 검사78개, GNINA 파일98개/포즈100개, Mol2Mol 검사25개를 통과했다. 아카이브 충돌20건은 모두 내용상 동일했다. 원본 바이트를 정확히 복원했으며 이전 바이트는 report/refresh/previous_bytes에 보존했다.
- report/figures/independent_screening_flow.png와 해당 그림의 출처를 기록한 JSON을 사용한다. 과거 3000개와 2541개라는 수치는 매니페스트 근거이며 원본 데이터를 다시 집계한 것이 아니다. 저장된 1200개 라이브러리는 검증됐다. 과거 API 수집 전체를 재현했다고 주장하지 않는다.
- 12월 18일 독립 검산은 111개 검사 통과, 신규 그림 10개와 원본 산점도 1개 확보다. 보고서 자동 조립·오류 검출 시험은 `report/refresh/solar_report_pipeline_selftest.json`에 있다. 모두 실제 저장 자료/도구에 대한 검사이며 현재 Solar가 작성한 보고서의 과학적 품질·렌더링·새 세션 재현을 대신하지 않는다.
