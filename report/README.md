# 딥러닝 기말프로젝트 최종 보고서

- [딥러닝_최종보고서.pdf](딥러닝_최종보고서.pdf): 제출용 PDF, 실제 LibreOffice 렌더링 19쪽.
- [딥러닝_최종보고서.docx](딥러닝_최종보고서.docx): 동일한 내용의 편집 가능 원본.

최종 제출본은 Solar Pro4 생성본(final(7).docx)을 바탕으로 ChatGPT가 실험 원본과 대조하여 학문적 오류 및 필수 내용의 누락을 제한적으로 교정한 문서이다. 최신 Skill을 이용한 Solar Pro4의 신규 실행 결과와 동일하다는 뜻은 아니다. 공식 본문·DOCX 검증 39개 항목을 통과했으며 PDF는 20쪽 이내임을 확인했다. Microsoft Word의 실제 페이지 수는 별도로 검증하지 못했다.

## Solar Pro4 재현 방법

최신 실행 기준은 [프로젝트 AGENTS.md](../AGENTS.md), [현재 Skill](../skill/screening-report/SKILL.md), [실행·재생 안내](SOLAR_PRO4_EXECUTION_GUIDE.md)이다. [짧은 프롬프트](SOLAR_PRO4_REPORT_PROMPT.md)로 충분하다.

- 최신 main의 새로운 clone에서 공식 `scripts/solar_report_pipeline.py`의 prepare → 이번 세션에서 작성한 새 solar_text.json → build → verify를 실행한다.
- 이번 출력은 `report/work/final.docx`이며, 다른 위치에 복사한 경우에도 실제 전달 파일의 SHA-256과 docx_audit.json을 대조한다. 위에 연결한 두 파일이 현재 확정된 제출본이다. 새 실행의 중간 산출물과 history의 이전 파일은 제출본이 아니다.
- 최종 제출 형식은 과제 공지에 따라 DOCX 또는 PDF이다. 현재 제출용 PDF와 동일 내용의 DOCX를 함께 보존한다. 한국어 본문 11pt, 참고문헌 포함 최대 20쪽; 실제 렌더링을 확인한다. 그림·표·수치·서지는 공식 코드로 넣고 문장은 Solar가 새로 작성한다.
- `report/work/run_source.json`과 `report/work/docx_audit.json`은 이번 실행의 증거이다. 과거 감사/모의 selftest는 현재 보고서 검증이 아니다.
- [이전 보고서·감사 및 코드 보존본](history/legacy_2026-12-13/README.md)은 역사 기록이므로 복사·실행·제출하지 않는다. 루트의 과거 생성·검증 명령은 오류로 종료하도록 폐기 처리됐다.

[실제 연구 근거](../experiment/) 및 [보고서 수정 사항](REPORT_REVISION_REVIEW_2026-12-18.md)은 현재 Skill에서 지정한 근거와 함께 읽는다. 저장된 실험은 변경하지 않는다.
