# Mol2Mol 새 유사체의 CPU 3D 준비 사전점검 근거

이 폴더는 Colab GNINA 실행 전에 실제로 수행한 **RDKit CPU 3D 준비와 재개·무결성 검증**의 원본 근거를 보존합니다. **새 GNINA 도킹은 실행하지 않았으며, 새 도킹 성공은 0개이고 새 pose는 0개입니다.**

## 확인된 결과

| 구분 | 입력 | 3D 준비 성공 | 3D 준비 실패 | 새 GNINA 성공 |
|---|---:|---:|---:|---:|
| 부모 seed 대조군 | 2 | 2 | 0 | 0 |
| Mol2Mol 유사체 기록 | 20 | 19 | 1 | 0 |
| 합계 | 22 | 21 | 1 | 0 |

입력 순서는 `CHEMBL7312`, `CHEMBL266979` 대조군을 먼저 두고 원본 Mol2Mol 20행의 순서를 유지합니다. `candidate_results.csv`의 22개 행을 삭제하거나 유사체 20개를 준비 성공한 19개로 대체하지 않았습니다. 모든 새 도킹 점수는 공란이며 `all_pose_scores.csv`는 헤더만 포함합니다. `comparison_to_current_seeds.csv`의 역사적 부모 점수는 열 이름의 `REFERENCE_ONLY` 표기대로 과거 결과이며, 이번 실행의 점수나 개선 성과가 아닙니다.

`run_manifest.json`의 `preparation_attempted=22`, `prepared_not_docked=21`, `preparation_failed=1`이 준비 단계의 집계입니다. `not_run=21`은 준비가 끝났지만 아직 도킹하지 않은 21개를 뜻합니다. `attempted=1`은 이 러너에서 도킹 파이프라인이 종료 상태에 도달한 행 수이므로, 준비 단계 전체 시도 수로 해석하지 않습니다. 모드는 `prepare_only`, 상태는 `PREPARATION_ONLY_NOT_NEW_DOCKING`입니다.

## 실제로 적용한 준비 함수와 실패 기록

Colab 실행용 `src/run_mol2mol_gnina.py`의 같은 `prepare_ligand` 함수를 `--prepare-only`로 호출했습니다. RDKit 버전은 `2026.09.3`이며 정확한 설정은 `protocol.json`에 보존했습니다.

1. ETKDGv3를 seed 42, 143, 244, `useRandomCoords=False`, `maxIterations=200`으로 순차 시도합니다.
2. 실패할 때 같은 seed 42, 143, 244를 `useRandomCoords=True`, `maxIterations=1000`으로 추가 시도합니다.
3. 임베딩 성공 후 MMFF를 최대 2,000회 최적화하고 반환 상태 0의 수렴을 요구합니다. MMFF 매개변수가 없을 때만 UFF를 사용하도록 구현했습니다.

준비 성공한 21개는 모두 첫 seed 42에서 임베딩 및 MMFF 최적화에 성공했습니다. 실제 준비 SDF 21개와 분자별 준비 JSON 22개를 보존했습니다.

`M2M_CHEMBL7312_0011`은 위의 **총 6회 임베딩 시도가 모두 반환값 -1로 실패**했습니다. 원래 SMILES는 다음과 같습니다.

```text
CC(C)(C)NCC(O)COC(=O)C1C[C@@H]2CC[C@@H]1C2
```

random-coordinate fallback 세 번에서 `CHECK_TETRAHEDRAL_CENTERS` 실패가 각각 997, 998, 998회 관측되었습니다. 입체 제약과 관련된 임베딩 문제의 근거이나, 이 기록만으로 해당 화합물이 절대적으로 존재 불가능하다고 단정하지 않습니다. 입체 표기를 삭제하거나 뒤집지 않았으며, 실패를 `PREPARATION_FAILED`로 보존했습니다. 정확한 각 시도의 설정·실패 진단은 `preparation/M2M_CHEMBL7312_0011.attempt001.json`과 `logs/`에 있습니다.

## 재개 및 무결성 검증의 범위

`validation_summary.json`은 원본 검증 요약의 바이트 단위 복사본입니다. 새 폴더로 체크포인트 ZIP을 복원한 뒤 준비 완료 21개와 기본 실패 1개를 재시도하지 않는 것을 확인했습니다. ZIP CRC와 파일 인벤토리, 프로토콜 불일치 거부, ZIP 경로 이탈·심볼릭링크 거부, 준비 SDF 변조 거부도 확인했습니다.

기존 부모 `CHEMBL7312`·`CHEMBL266979`의 과거 GNINA SDF를 사용한 확인은 **새 parser가 기존의 각 5개 pose를 올바르게 읽고 rank1과 최소 affinity를 구분하는지 검사한 것**입니다. 부모를 새로 도킹한 결과로 계산하지 않았습니다. 과거 기준 리간드 redocking RMSD도 기존 참고 정보이며, 이 사전점검에서 새로 계산한 RMSD가 아닙니다. 서로 다른 분자 사이의 RMSD는 계산하지 않았습니다.

최종 상태를 재검증하고 체크포인트를 저장한 러너 SHA256은 다음과 같으며, 현재 러너 파일·`run_manifest.json`·`validation_summary.json`의 값이 일치합니다.

```text
e839f4f7e36a7f1aa7055b3fcd6f6a419f53733a5deb651fb5b41b1f9f1fd68d
```

## 첫 체크포인트의 setup 로그 포함 회귀 검사

러너의 `--runtime-setup <JSON 경로>`는 복원·기존 결과 검증을 마친 뒤, 첫 체크포인트 저장 전에 setup JSON 원본을 `runtime_setup/setup_<내용 SHA256 앞 16자리>.json`으로 보존합니다. 동일 바이트의 파일은 중복 저장하지 않으며, 같은 이름에 다른 내용이 있으면 덮어쓰지 않고 중단합니다. 따라서 짧은 pilot 실행에서 내려받는 첫 ZIP에도 setup 로그가 포함됩니다.

`software_checks/runtime_setup_regression.json`은 **별도 소프트웨어 검사**입니다. 실제 GPU·설치 관측으로 오해하지 않도록 `test_fixture: true`인 합성 setup JSON을 임시 OUT에 전달하고 `--prepare-only --max-new 1`을 실행했습니다. 첫 호출이 만든 ZIP에 지정한 이름의 setup JSON이 들어 있으며, 원본 바이트와 인벤토리 SHA256이 일치하는 것을 확인했습니다. 이 임시 OUT의 1개 CPU 준비는 위의 22개 연구 입력 사전점검 집계에 더하지 않았고, 새 GNINA 성공과 pose는 모두 0개였습니다. 임시 OUT은 검사 뒤 제거했습니다.

본 폴더의 실제 22개 준비 결과는 새 러너로 **새 시도 0개** 상태에서 다시 검증했습니다. 실제 준비 결과에 합성 setup JSON을 넣거나 실제 런타임 설치 로그로 표시하지 않았습니다.

## 원본 보존과 제외한 파일

복사한 CSV·JSON·SDF·실패 로그의 원본 바이트를 변경하지 않았습니다. 파일별 SHA256, 바이트 수, 실제 원본 경로는 `SHA256_INVENTORY.json`에 기록했습니다. 이 README와 인벤토리만 근거 묶음을 설명하기 위해 새로 작성했습니다. 인벤토리 자체는 자기 자신을 해시하는 목록에서 제외합니다.

원본 실행 폴더는 `/workspace/scratch/915105840e04/mol2mol_runner_smoke/`입니다. 외부 검증 요약 원본은 `/workspace/scratch/915105840e04/mol2mol_runner_smoke_validation.json`입니다. 저장 용량 중복을 줄이기 위해 원본의 receptor/reference 2개와 `latest_checkpoint.zip`은 이 폴더에 복사하지 않았습니다. 제외 파일의 원본 경로·SHA256·바이트 수 및 reference의 동일한 저장소 파일 경로도 인벤토리 `excluded_source_files`에 남겼습니다.

따라서 이 폴더는 **CPU 사전점검 근거 묶음**이며, `--resume-zip`으로 직접 입력할 완전한 체크포인트 ZIP이 아닙니다. 실제 Colab 도킹은 새 실행 안내에 따라 진행하고, 그 실행에서 생성되는 `latest_checkpoint.zip`을 다운로드해 재개에 사용합니다. 도킹의 성공 개수·실제 pose 수·현재 부모 대비 점수 차이는 그 새 실행 결과가 생긴 뒤에만 보고할 수 있습니다.
