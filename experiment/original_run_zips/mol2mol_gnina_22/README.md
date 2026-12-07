# Mol2Mol GNINA 원본 Colab ZIP 보존

2026-12-07 사용자가 보낸 ZIP6개의 수신명·크기·SHA256·실행상태를 `RECEIVED_ARCHIVES_2026-12-07.json`에 기록했다. `Result.zip`, `Result (1).zip`, `Checkpoint_22.zip`은 바이트 단위로 동일하여 최종 `Mol2Mol_GNINA_22_Result.zip` 한 복사본으로 보존한다. 중간08·13·18 체크포인트3개는 서로 다른 원본으로 함께 보존한다. 원본 내용은 변경하지 않았다.

최종 ZIP은 입력22개 모두의 시도 결과, 성공한 SDF·로그·준비실패 기록·입력·프로토콜·런타임 정보를 포함한다. 과거 체크포인트보다 최종 ZIP을 기준으로 분석한다. 파일명 속 숫자는 해당 시점의 종료 상태에 도달한 입력 수이며 항상 도킹 성공 수와 같지는 않다.

재현 검산: `python scripts/verify_mol2mol_gnina_results.py`
후속 분석: `python scripts/analyze_mol2mol_gnina_results.py`
실제 분석·검산 결과: `experiment/results/mol2mol_gnina_22/`
