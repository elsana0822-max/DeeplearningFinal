# 2026-12-13 중간 인수인계
## 프로젝트
BRAF V600E 변이 양성 흑색종 가상 스크리닝. 교수 요구: experiment/ skill/ report/, Solar Pro4 기반 보고서 작성 및 재현, 본문 11pt, 최대 20쪽. 필수: 질병/표적, 모델 선정, 후보 구조, 구조 탐색 확장.
## 실험 기준
- strict BRAF 469 (403/21/45), 독립 ChEMBL API 첫 6페이지 3000→2541→1200→20→2. 무작위 표본 아님; 최초 3000행 전체 미보존.
- RF MAE 0.831796, GNN 0.840512, ESOL MLP 0.872921; ADMET-AI 104열은 독립 모델 수 아님.
- 7P3V chain B, 5I4 재도킹 RMSD 0.407596 Å. 기존 20 성공/100 poses.
- CHEMBL7312 물성·ADMET 균형, CHEMBL266979 도킹·포즈 대안. 실험 검증 후보 아님.
- REINVENT prior 74, train-only TL 58, Mol2Mol 20 (연결성18, scaffold14). 총152/연결성150. prior/TL 도킹 미실시.
- Mol2Mol 22 입력, 유사체19+seed2 성공, 105 poses, 0011 준비 실패. 자기 seed rank1 affinity 개선8행, CNN pose 개선3행, 동시3행; GNN/logS 동시4행과 교집합0. 0008 rank1 +6.64231 유지.
## 변경 및 보완
기준 05aea840 → 사용자 최신 5a412ed5: 6커밋, 28 추가/2 수정/0 삭제. 기존 실험 파일 변경 없음; source_codex37 20개 복원, 보고서 두 파일 및 생성/검증 코드 추가, Skill 서식 31줄 추가.
이번 보완: Skill 종횡비 예외·작성 모델 진실성·표지 문구·재현 규칙; 생성/검증 코드 5개 절대경로 제거; PDF 한글 폰트 없으면 중단; 키워드 실패 시 오류 종료; requirements에 문서 의존성 추가; report README와 감사 기록 최신화. 보완 커밋 범위 3de1db4~6e0f4f1.
## 현재 상태와 남은 작업
Solar Pro4 사용 한도 소진(사용자 보고). 기존 final.docx/PDF는 보존했으며 수정하지 않음. 최신 보고서 내용/실제 페이지/두 파일 일치 미검증. 생성 코드 버전 확정 및 단일 DOCX→PDF 경로 정리 필요. 스크립트 실행 테스트 미실시. 원본 ZIP과 복원 20개 해시 직접 검산 미실시. 그림 분할 실제 결과 확인 필요. 감사 기록의 이전 페이지·표 번호는 잠정값. 새 Solar 세션 재현 미실행.
다음 순서: 원본 해시 검산 → DOCX/PDF 실물 검수 → 생성 코드 단일화 및 실제 테스트 → 감사표와 상태 문서 갱신 → Solar 한도 복구 후 새 clone/세션 재현. 실험 재학습·도킹 재실행은 현재 요구되지 않음. 실패나 누락을 임의 값으로 채우지 말 것.
핵심 경로: skill/screening-report/SKILL.md, report/SOLAR_PRO4_REPORT_PROMPT.md, report/SOLAR_PRO4_EXECUTION_GUIDE.md, report/REPORT_COVERAGE_AUDIT.md, docs/RESUME_CHECKPOINT_2026-12-07.md, docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md.
