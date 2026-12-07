# Mol2Mol GNINA 원본 검산

`python scripts/verify_mol2mol_gnina_results.py`로 저장소에 보존된 원본 ZIP을 검사하고 `final_original/`에 바이트 그대로 복원합니다. RDKit이 필요합니다. GNINA·GNN·MLP·ADMET 계산을 다시 실행하지 않습니다.

검사는 ZIP CRC와 안전한 경로·파일 인벤토리, 원본 입력·코드·프로토콜·기록된 바이너리 해시, 구조 연결성·지정 입체화학·유한 3D 좌표, 실제 SDF 점수와 표·로그, 같은 새 실행의 자기 seed 대비 차이, 실패와 체크포인트 간 완료 결과 보존을 포함합니다. `audit.json`, `checks.csv`, `checkpoint_progression.csv`, `verified_pose_scores.csv`, `restored_file_inventory.csv`를 함께 읽습니다.

실제 결과는 입력22개 중 도킹성공21개(유사체19+대조2), 준비실패1개, 도킹단계실패0개, 미시도0개, 실제105poses입니다. 원본20개 도킹100poses와 구별합니다. 준비실패 `M2M_CHEMBL7312_0011`의6회 임베딩 시도와 원래 입체표기를 보존했습니다. `M2M_CHEMBL7312_0008`은 양의 affinity가 그대로 저장되어 있으므로 성공한 프로세스를 양호한 결합으로 해석하지 않습니다.

`Result.zip`, `Result (1).zip`, `Checkpoint_22.zip`의 원본바이트는 동일합니다. 수신6파일명과 보존한 고유4ZIP의 대응은 `experiment/original_run_zips/mol2mol_gnina_22/RECEIVED_ARCHIVES_2026-12-07.json`에 있습니다.

실행 환경 기록은 Tesla T4, Python3.13.16, RDKit2026.09.3, GNINAv1.3.3이며 추가 설치 CUDA12 wheel 목록은 비어 있습니다. 일부 검색중 box 경고를 원본로그에 보존합니다. 기존 기준리간드 재도킹 RMSD는 이번 새 실험에서 재계산한 값이 아닙니다. 기록된 바이너리의 해시·버전은 검사하지만 이 감사가 GPU 도킹을 독립 재실행한 것은 아닙니다.
