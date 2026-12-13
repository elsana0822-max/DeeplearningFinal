# Solar Pro4 보고서 작성 및 검증 진행 중

최신 근거는 [2026-12-07 재개 안내](../docs/RESUME_CHECKPOINT_2026-12-07.md)와 [Mol2Mol 실제 도킹 결과](../docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md)에서 시작한다. 새 유사체 19개와 같은 실행의 출발 구조 2개가 도킹에 성공했고, 유사체 1개의 준비 실패도 원본 로그로 확인했다. 입력 22개 모두의 시도 결과가 있다.

최종 보고서는 **Solar Pro4**가 [통합 Skill](../skill/screening-report/SKILL.md)과 실제 결과를 읽어 작성해야 한다. 본문 **11pt, 20쪽 이내**, DOCX/PDF가 필요하며 작성 후 별도의 새 Solar 세션에서 재생을 확인한다. [최신 복사 프롬프트](SOLAR_PRO4_REPORT_PROMPT.md)를 사용하고 [실행·재생 안내](SOLAR_PRO4_EXECUTION_GUIDE.md)를 따른다. 이 폴더의 근거 문서와 그림은 최종 제출 보고서 자체가 아니다.

필수 원본이 없거나 ID·설정·해시가 불일치하면 원인과 누락 자료를 표시하고 최종 생성을 중단한다. 원본으로 확인된 `M2M_CHEMBL7312_0011`의 준비 실패는 실패 사례로 보고하며 도킹 점수를 만들거나 해당 행을 숨기지 않는다.

## 2026-12-13 상태
- final.docx와 final.pdf는 GitHub에 보존되어 있다. 실제 내용·렌더링·두 파일 일치 검증은 미완료다.
- Solar Pro4 사용 한도 때문에 독립 새 세션 재생은 보류한다.
- 루트의 generate_report.py, generate_report_v3.py, generate_report_pdf.py는 작성 과정의 보존 코드이며 서로 다른 버전이다. 최종 산출물의 생성 버전은 아직 확정하지 않았다. 임의로 실행하여 기존 파일을 덮어쓰지 않는다.
- 그림 분할은 `python skill/screening-report/scripts/split_grid_figures.py`로 재생한다. PDF는 최종 DOCX 변환을 우선한다.
- 검증 스크립트의 키워드 확인은 보조 검사이며 원본 데이터 대조와 실제 페이지 검사를 대체하지 않는다.

## 2026-12-13 실물 보고서 검토 후속 조치
`report/REPORT_REVISION_REVIEW_2026-12-13.md`와 SKILL.md의 최신 재생성 규칙을 반드시 확인한다. 사용자 제공 15쪽 DOCX에서 그림1 데이터-캡션 불일치, REINVENT 도킹 표기 오류, 분할 그림 미적용을 확인했다. 기존 final 파일은 보존된 초안이며 수정 완료본이 아니다. 수정 보고서 생성과 실제 렌더링, 원본 대조, DOCX/PDF 일치 및 독립 Solar 재생은 미완료다.
