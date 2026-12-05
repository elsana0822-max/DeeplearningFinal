# 인수인계 ZIP — 최신 공개 패키지

## 현재 재개용 패키지

[BRAF_V600E_2026-12-05_Resume_Verified.zip](BRAF_V600E_2026-12-05_Resume_Verified.zip)

새 패키지는 **ChEMBL 3,000 선정 방법의 정확한 설명, 두 선별 구조에서 출발한 Mol2Mol20의 실제 생성·GNN/MLP/ADMET 결과, 현재 상태를 구분한 scorecard, 출발 구조 대비 ADMET 비교, 20개 입체표기/18개 연결성 구분**, 최신 Solar 지침과 재개 안내를 함께 담는다. 모델을 새로 실행한 결과라고 주장하지 않으며, 이미 저장된 결과를 감사·비교한 파생 자료다.

패키지 안의 `00_START_HERE.md`를 먼저 읽고 `CURRENT_VERIFIED_STATE.json`을 확인한다. `CHECKSUMS.csv`와 표준 Python만 사용하는 `verify_package.py`로 파일 목록·크기·SHA256을 검사할 수 있다. 생성 방법은 `scripts/build_resume_handoff.py`에 있다.

### 포함·외부 보존 범위

- 코드·스킬·보고서 근거 문서, 실험 CSV/PNG/로그 및 원본 실험 ZIP8개를 포함한다.
- 기존 인수인계 ZIP을 다시 중첩하지 않는다. 옛 README·인수인계 전문은 `docs/archive/`에 보존한다.
- 두 대형 BRAF TL 가중치(`BRAF_train_adapted_agent.model`, `.model.2.chkpt`)는 전달 ZIP에서 제외한다. **두 파일은 GitHub에 그대로 있으며**, `EXTERNAL_MODEL_ARTIFACTS.csv`의 고정커밋 URL·크기·SHA256으로 복원할 수 있다. 전체 검증은 Git clone 또는 두 파일을 복원한 환경에서 실행한다.
- 수업자료 PDF는 공개 ZIP에 넣지 않는다. 개인용 수업자료 포함 ZIP과는 동일 바이트의 파일이 아니다.
- 당시 ChEMBL API 원본3,000행 전체는 과거에 저장되지 않았다. 최종1,200 입력과 집계·출처는 저장돼 있으며, ZIP이 이 누락을 복구했다고 표현하지 않는다.

## 이전 패키지

[BRAF_V600E_2026-12-05_GitHub_인수인계_표본근거_보완.zip](BRAF_V600E_2026-12-05_GitHub_인수인계_표본근거_보완.zip)은 당시 스냅샷이다. 후속 Mol2Mol 추론·ADMET 비교와 이번 상태 감사가 전부 포함된 것으로 오인하지 않는다. 기존 파일은 이력으로 남겼다.

최신 현재 상태는 `docs/RESUME_CHECKPOINT_2026-12-05.md`와 각 성공 매니페스트를 기준으로 한다. **Solar Pro4 최종 보고서 작성과 새 Solar 세션 재생 시험은 여전히 남아 있다.**
