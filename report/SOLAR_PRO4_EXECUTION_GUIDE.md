# Solar Pro4 보고서 실행 안내

OpenCode에서 Solar Pro4 모델과 등록된 `screening-report` Skill을 선택한다. 아래 짧은 요청만으로 Skill이 필요한 저장소·참조 문서·실험 근거 및 코드를 스스로 활용하여 보고서를 생성한다. 사용자 환경에서 설정할 reasoning은 Medium으로 먼저 시험하고, 최종 제출 전 Max로 새 세션에서 별도 재현한다.

다음 요청만 입력한다.

> 저장소의 screening-report Skill을 사용하여 실제 실험 결과에 근거한 딥러닝 기말 프로젝트 최종 보고서(DOCX)를 작성해줘.

[현재 SKILL.md](../skill/screening-report/SKILL.md)의 준비 → Solar 본문 작성 → 원본 자료 자동 조립 → 실제 DOCX 검사 순서를 따른다. 사용자가 다른 상세 지시를 추가할 필요는 없다. 최신 main을 새 clone하고 prepare의 run_source.json과 최종 docx_audit.json의 출처가 일치하는지 확인한다. 기존 로컬 스킬/코드를 재사용하지 않는다. 필요한 실험 파일과 그림의 확보·검사·삽입은 Skill 실행 절차에 포함된다. 기존 보고서를 보존하고, 이번 실행의 report/work/final.docx와 report/work/docx_audit.json 및 렌더링 결과를 확인한다. 보고서 조립용 패키지는 requirements-report.txt에 있으며 전체 모델 설치는 필요하지 않다. PDF는 제출 필수가 아니다.

원본 전체 복원과 검산 절차는 [source_audit.md](../skill/screening-report/references/source_audit.md)에 있다. [이전 실행 안내](history/SOLAR_PRO4_EXECUTION_GUIDE_before_compaction.md)는 이력으로 보존했다. 현재 준비·조립·검사 절차가 우선한다. 자동 검사 통과는 실제 Solar 보고서의 품질·페이지 수 또는 독립 재현 성공을 보장하지 않는다.
