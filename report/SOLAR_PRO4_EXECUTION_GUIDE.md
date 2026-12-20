# Solar Pro4 보고서 실행 안내

새 clone의 루트를 OpenCode 작업 디렉터리로 사용한다. [AGENTS.md](../AGENTS.md)와 clone 안의 실제 `skill/screening-report/SKILL.md`를 읽고 Solar Pro4를 선택한다. 외부에 설치되었거나 이전 세션에서 읽은 같은 이름의 Skill은 현재 정의가 아니다. 아래 짧은 요청만으로 Skill이 필요한 저장소·참조 문서·실험 근거 및 코드를 스스로 활용하여 보고서를 생성한다. 사용자 환경에서 설정할 reasoning은 Medium으로 먼저 시험하고, 최종 제출 전 Max로 새 세션에서 별도 재현한다.

다음 요청만 입력한다.

> 저장소의 screening-report Skill을 사용하여 실제 실험 결과에 근거한 딥러닝 기말 프로젝트 최종 보고서를 작성해줘.

[현재 SKILL.md](../skill/screening-report/SKILL.md)의 준비 → Solar 본문 작성 → 원본 자료 자동 조립 → 실제 DOCX 검사 순서를 따른다. 사용자가 다른 상세 지시를 추가할 필요는 없다. 최신 main을 Skill의 충돌 없는 새 폴더 생성·clone 명령으로 확보한다. 실패한 clone을 기존 로컬 폴더로 대체하지 않는다. 로컬 HEAD와 원격 main을 확인한 뒤 prepare의 run_source.json과 최종 docx_audit.json의 출처가 일치하는지 확인한다. 기존 로컬 스킬/코드를 재사용하지 않는다. 필요한 실험 파일과 그림의 확보·검사·삽입은 Skill 실행 절차에 포함된다. 기존 보고서를 보존하고, 이번 실행의 report/work/final.docx와 report/work/docx_audit.json 및 렌더링 결과를 확인한다. 다른 경로로 복사해 전달할 경우에도 실제 전달 파일의 SHA-256이 검증된 파일과 일치해야 한다. 보고서 조립용 패키지는 requirements-report.txt에 있으며 전체 모델 설치는 필요하지 않다. 같은 DOCX를 렌더링한 PDF를 함께 받되 PDF 제출 허용 여부는 과제 공지를 따른다.

원본 전체 복원과 검산 절차는 [source_audit.md](../skill/screening-report/references/source_audit.md)에 있다. [이전 실행 안내](history/SOLAR_PRO4_EXECUTION_GUIDE_before_compaction.md)는 이력으로 보존했다. 현재 준비·조립·검사 절차가 우선한다. 자동 검사 통과는 실제 Solar 보고서의 품질·페이지 수 또는 독립 재현 성공을 보장하지 않는다. verify 뒤 Skill의 pagecheck --pdf 명령으로 동일 DOCX의 실제 렌더링을 검증한다. PDF 실제 20쪽 이하 및 해시를 확인하고, DOCX 페이지 판정(Word 20쪽 이하, 호환 렌더러 17쪽 이하 안전 목표)은 별도 기록한다. 기본 pagecheck --pdf는 DOCX와 PDF 모두 통과해야 종료 코드 0이며, PDF를 최종 제출하고 DOCX를 검토용으로 요청한 경우 --pdf-only 옵션을 추가한다. 실제 제출 형식 초과 시에만 같은 근거와 본문을 유지하며 최대 두 번 중복을 압축해 새 경로로 다시 조립한다. PDF 20쪽 이내면 추가 압축하지 않으며 렌더링 실패·2회 후 미통과 또는 더 줄이면 필수 내용이 손실되는 경우 검증 DOCX와 사유를 보존하고 종료한다. Word 미사용 시 Word 페이지 수는 미확인이다.
