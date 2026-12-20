# OpenCode 시작 — 현재 보고서 작성

교수님과 사용자가 동일하게 최신 보고서를 재현하기 위한 시작점이다. 이미 완료된 연구 계산을 처음부터 다시 실행하지 않는다. 보고서 요청을 받았으면 [README의 첫 clone 명령](README.md)을 실제 터미널 도구로 바로 실행한다. 웹 열람·명령 출력·사용자에게 실행 요청은 대체 절차가 아니다.

1. https://github.com/elsana0822-max/DeeplearningFinal의 main을 현재 Skill의 충돌 없는 새 폴더 생성·clone 명령으로 확보한다. clone이 실패하면 원인을 해결하고 새 폴더로 재시도하며, 기존 작업 폴더나 인수인계 ZIP으로 대체하지 않는다.
2. 새 clone 루트의 [AGENTS.md](AGENTS.md)와 [현재 SKILL.md](skill/screening-report/SKILL.md)를 실제 파일로 읽는다. OpenCode의 작업 디렉터리가 그 루트인지 확인한다. 등록된 Skill이 있다 해도 외부/이전 정의는 재사용하지 않는다.
3. [실행 안내](report/SOLAR_PRO4_EXECUTION_GUIDE.md)의 짧은 요청으로 현재 Skill을 적용한다. 공식 prepare의 실제 성공 및 이번 실행의 run_source.json 확인 전에는 본문을 작성하지 않는다. 이후 새 본문 → 공식 build → verify → pagecheck를 사용한다. 별도 DOCX 코드나 웹 기반 초안으로 우회하지 않는다. 도구 실행이 불가능하면 실패 단계와 실제 사유만 보고한다.
4. 이번 실행의 run_source.json, docx_audit.json과 실제 전달 DOCX 해시를 확인한다. 페이지 수는 실제 렌더링 기준으로 20쪽 이하인지 확인한다. 실패하면 완성본이라고 전달하지 않는다.

## 실험 재개 (보고서 작성과 별개)

초기 실험 수집·전처리·모델 학습의 이력은 [연구 재개 기록](docs/RESUME_CHECKPOINT_2026-12-07.md) 및 [README의 연구 근거](README.md)에 보존된다. 단순 보고서 생성에는 ChEMBL API 재수집이나 학습·도킹 재실행이 필요하지 않다.
