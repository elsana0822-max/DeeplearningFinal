# 원본 복원 및 독립 검산 절차

보고서 준비 명령은 저장된 실험 근거와 실제 보고서 입력 파일을 확인한다. 아래는 새 checkout에서 원본까지 검증하거나 입력 근거를 변경했을 때 수행할 별도 전체 검산 절차다. 원본 데이터가 불일치하면 먼저 이 절차로 원인을 해결한다. 기존 결과를 덮어쓰거나 새로운 수치를 임의로 만들지 않는다. Windows에서도 원본 바이트를 보존하도록 SKILL.md의 `git clone --config core.autocrlf=false` 절차와 .gitattributes를 적용한다. 체크섬 오류가 발생하면 파일 경로, 실제/기대 SHA256, 줄바꿈 차이를 먼저 확인한다. 기존 파일 삭제·강제 덮어쓰기·기대 해시 수정으로 검사를 통과시키지 말고 기존 작업 폴더를 보존한 채 새 clone에서 다시 확인한다.

```bash
python -m pip install rdkit==2026.9.3 pandas numpy scipy scikit-learn matplotlib pillow
python scripts/audit_original_archive_fingerprint.py
python scripts/reconcile_original_archive.py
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

추가 독립 구조/성능/그림 근거 재생 코드는 `scripts/build_report_evidence_2026_12_18.py`이다. 생성 그림과 감사 파일은 환경 차이로 바이트가 달라질 수 있으므로 새 결과의 정확성·해시를 검증한 다음 보고서 입력을 다시 준비한다. 기존 `experiment/report_evidence_2026-12-18/audit.json`의 111개 검사 통과는 저장된 실제 검사 기록이며, 현재 실행 여부는 별도로 기록한다. 과거 원본 복원과 검사 결과는 `report/history/SKILL_2026-12-18_before_compaction.md` 및 해당 원본 검산 파일에 보존돼 있다. 전체 모델 재학습 또는 GPU 재도킹을 했다는 의미가 아니며, 과거 API 원본 3,000행을 복원할 수 있다는 뜻도 아니다.
