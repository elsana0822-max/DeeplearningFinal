---
name: screening-report
description: Solar Pro4가 실제 BRAF V600E 실험 근거를 검증하고 한국어 최종 보고서(DOCX)를 작성한다. 원본 기반 표·그림·서지를 자동 조립하고 실제 문서를 검사한다.
---

# BRAF V600E 기말프로젝트 보고서 작성 스킬

## 1. 실행 순서 (필수)

1. 최신 GitHub 저장소 전체를 내려받아 프로젝트 루트에서 실행한다. 웹의 SKILL.md만 읽고 작성하지 않는다. `experiment/`, `skill/`, `report/`, `scripts/`가 모두 있어야 한다. 모델은 Solar Pro4를 사용한다.
2. Python 3.11 이상에서 아래 준비 명령을 실행한다. 저장된 검산 자료와 실제 파일을 대조하여 보고서용 근거 색인을 생성한다.

```bash
python -m pip install python-docx pillow
python scripts/solar_report_pipeline.py prepare
```

3. [필수 상세 작성·검사 기준](references/required_detail.md), [필수 네 항목별 근거](references/mandatory_sections.md), 생성된 `report/work/evidence.md`와 그 안의 절별 필수 근거 파일을 **모두 읽고 적용한다.** `evidence.json`은 원본에서 추출한 표·그림·서지 데이터이므로 임의 수정하지 않는다.
4. Solar Pro4가 직접 연구 본문을 작성하여 `report/work/solar_text.json`에 저장한다. `solar_text.template.json`의 8개 키를 그대로 사용하고, 각 값은 한국어 문단 문자열의 배열로 작성한다. 표·SMILES·그림·참고문헌은 직접 옮겨 적지 않는다. 조립 코드가 원본 근거로 자동 삽입한다. 과거 초안이나 검사 전용 모의 본문을 재사용하지 않는다.
5. 기존 `report/final.docx`가 있으면 별도 이름으로 백업한 후 실행한다.

```bash
python scripts/solar_report_pipeline.py build --docx report/final.docx
python scripts/solar_report_pipeline.py verify --docx report/final.docx
```

6. `report/work/docx_audit.json`에서 모든 자동 검사 통과를 확인한다. 본문을 실제 데이터와 대조하고 문서를 렌더링하여 모든 페이지를 검사한다. 실패 시 원인을 해결하고 본문/배치를 고친 뒤 재생성·재검사한다. 기존 실험 원본은 보존한다.

파일·실행 환경·검증 근거가 부족하면 구체적인 경로와 오류를 보고한다. 누락된 그림을 생략한 DOCX나 계획만 전달하고 완료라고 하지 않는다. 별도 PDF 제출은 필요 없다.

## 2. 본문 작성 기준

| 절 키 | 반드시 설명할 내용 |
|---|---|
| target | 흑색종과 BRAF V600E 선정 이유, MAPK·치료 내성, 7P3V chain B·5I4 선택, 연구 질문 |
| models | RF·GNN·ESOL MLP·ADMET-AI·GNINA·REINVENT4 각각의 입력·출력·선정 이유·보완 관계·실제 실행 자원·성능·한계. RF보다 GNN이 우수하지 않은 실제 결과와 ESOL 학습·기준 모델 비교 |
| data | strict 개발 데이터와 독립 ChEMBL 스크리닝의 구분, API 수집·필터·골격·표본 한계, 도킹 전 12/4/4 선정 |
| docking | 기준 재도킹, 초기 실패·재시도·최종 결과, 탐색적 7개 기준과 민감도, 도킹 점수 해석 |
| leads | 두 최종 후보 각각의 실제 2D 구조에 근거한 고리·작용기·연결·입체화학 설명(각각 3–5문장), 물성·ADMET 대 도킹 균형, 외삽·기하학적 접촉 한계 |
| generation | prior·train-only 전이학습·Mol2Mol의 목적·입력·설정·필터·실제 평가 범위와 구조 다양성 |
| analogues | 동일 실행의 자기 출발 구조 대비 비교, 준비 실패·rank1 예외, 세 유사체의 실제 구조 변화와 활성·용해도·독성 상충, 개선 집합의 교집합 |
| conclusion | 두 후보 선정 의미, 탐색 범위 확장 성과, 실측 미검증·표본·외삽·입체화학·도킹·재현성 한계 |

표와 그림의 결과를 해석하는 자연스러운 학술 문체로 쓴다. 작성 지시문·긴 해시·개인 PC 경로·중복 면책문은 본문에 넣지 않는다. 원본 실험 수치와 확인된 문헌을 사용하고 번호 인용을 연결한다.

## 3. 오류 방지 원칙

- 최종 ChEMBL 후보와 Mol2Mol 유사체를 섞지 않는다. 구조 설명은 RDKit 검산과 구조 그림에 근거한다. 수치·ID·SMILES·분자식·그림·서지는 자동 삽입 자료를 기준으로 한다.
- 개발 데이터와 독립 표본, 요청 수와 실제 생성 수, 이전 도킹과 새 도킹, rank1과 최소 affinity, 예측값과 실측값을 구분한다. affinity 변화량은 음수, CNN pose 변화량은 양수가 개선 방향이다.
- 기록된 실패와 결측값을 보존한다. 당시 3,000개 API 원본 행 미보존을 명시한다. 104개 ADMET 출력 열을 독립 모델 수로 부풀리지 않는다. 실측 활성·독성·변이 선택성·임상 효능·전 세계 신규성·강화학습을 입증했다고 주장하지 않는다.
- 근거가 충돌하면 원본 CSV/JSON/SDF/로그 및 검산 결과를 우선한다. 해석 문서가 원본을 대체하지 않는다. 최신 파일의 오류가 있으면 원인을 확인한 후 근거와 코드를 수정한다.

## 4. 완료 조건

한국어 본문 11pt, 참고문헌 포함 최대 20쪽(12–15쪽 권장). 별도 표지·목차 페이지 없이 시작한다. 표 머리글 반복·행 잘림 방지, 그림과 단일 캡션, 읽을 수 있는 라벨을 확인한다. 자동 검사는 내용의 과학적 의미와 실제 페이지 배치를 대신하지 않는다.

`report/REPORT_COVERAGE_AUDIT.md`에는 필수 네 항목의 실제 절·쪽·표/그림·근거·판정, 자동 검사 결과, 실제 렌더링 쪽수, 본문 11pt, 모델 및 확인 가능한 reasoning 설정, 미검증 사항을 기록한다. 렌더링 불가 시 실제 쪽수를 추정하지 않고 미완료로 표시한다. 자동 검사 통과만으로 최종 품질 PASS라고 쓰지 않는다.

Medium과 Max 재현 시험은 새 세션·별도 폴더에서 같은 짧은 프롬프트로 수행한다. 핵심 데이터·구조·해석·필수 항목과 그림 근거가 일치해야 한다. 별도 재현 시험 전에는 재현 성공을 주장하지 않는다. GitHub 반영은 사용자 요청 및 권한이 있을 때만 한다.

## 5. 추가 근거 및 이력

- [필수 항목별 근거](references/mandatory_sections.md), [질병·타겟 근거](references/target_profile.md)
- [기존 상세 지침 보존본](../../report/history/SKILL_2026-12-18_before_compaction.md): 수정 전 전문 보존용이다. 필수 세부 규칙은 `references/required_detail.md`와 절별 근거로 이관했다. 과거의 중복·상충 실행 지시를 다시 적용하지 않는다.
- 최종 제출 전 독립 재현 시험 또는 전체 원본 복원·검산이 필요할 때는 [원본 검산 절차](references/source_audit.md)를 따른다. 저장된 감사 결과와 현재 실행 결과를 구분한다. 전체 재학습이나 GPU 재도킹은 요구하지 않는다.
