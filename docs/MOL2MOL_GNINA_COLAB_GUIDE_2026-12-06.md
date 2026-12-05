# 새 Mol2Mol 유사체 GNINA — Colab 실행 안내

**[Google Colab에서 바로 열기](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/12_mol2mol_20_analogues_gnina.ipynb)**. 또는 [노트북 파일](../colab/12_mol2mol_20_analogues_gnina.ipynb)을 내려받아 Colab의 파일→노트북 업로드로 연다. 새 실행 코드와 입력계획은 노트북 안에 포함되어 있다. 기존 실험 데이터는 GitHub의 고정 커밋 `975d5c3c7401fc507c2b5fae72ec3bf6cb8387eb`에서 가져온다.

## 왜 추가로 수행하는가

사용자 제공 교수 공지3번은 GNINA·물리화학적 성질·ADMET로 최종 후보를 좁히도록 하고, 공지5번은 선별 구조에서 REINVENT로 탐색 공간을 넓힐 수 있다고 설명한다. W13 강의자료29쪽은 **“확장했다면 REINVENT 등 방법과 새 구조의 평가 기준.”**을 요구한다. 생성한 모든 구조에 GNINA를 반드시 수행하라는 명시 문구는 확인되지 않았다.

기존 ChEMBL 후보20개 도킹은 이미 완료됐다. 이번 실험은 **Mol2Mol로 확장한 구조도 같은 결합 예측 도구로 평가하고 자기 출발 구조와 비교하기 위한 추가 평가**다. prior74/TL58 전부를 새로 도킹하는 계획이 아니다.

## 이번 실행 범위

- 새 Mol2Mol 유사체20행 + 출발 구조 CHEMBL7312·CHEMBL266979 대조2행, 총22입력.
- 유사체20은 입체표기를 포함한 canonical SMILES 기준이며 연결성 기준18개다. 같은 연결성의 입체표기 차이를 임의로 합치거나 바꾸지 않는다.
- 출발 구조도 같은 새 3D 준비·도킹 조건으로 처리하여 비교한다. 기존 출발 구조의 과거 점수는 보존하고 새 결과를 대신하는 값으로 복사하지 않는다.
- 7P3V chainB, 5I4 autobox, 공식 GNINA v1.3.3, seed42, exhaustiveness8, CNN rescore, 최대5poses.
- 기존 기준 리간드 재도킹 검증과 수용체·5I4 원본 바이트를 재사용한다. 이번 작업을 새 환경의 기준 리간드 재도킹 성공으로 표현하지 않는다.

## 먼저 알아둘 사전 준비 결과

같은 RDKit2026.09.3으로 CPU 3D 준비를 확인했을 때 **유사체19/20 + 대조2/2 =21/22개 준비 성공**이었다. `M2M_CHEMBL7312_0011`은 원래 지정된 입체구조를 보존한 여섯 번의 임베딩 설정에서 좌표 생성이 실패했다. 이는 **GNINA 도킹 이전의 준비 실패**이며, 구조의 화학적 불가능성을 확정하는 결과는 아니다.

이 입력을 삭제하거나 입체표기를 지워 다른 물질로 대체하지 않는다. runner는 실패ID·단계·시도설정을 남기고 다른 분자를 계속 처리한다. 따라서 모든22개가 도킹에 성공해야만 정상 실행이라고 판단하지 않는다. 실제 성공·준비실패·도킹실패·미시도 수는 결과에서 확인한다.

## Colab에서 실행

1. 위의 **Colab에서 바로 열기** 링크를 누르거나, 전달받은 `12_mol2mol_20_analogues_gnina.ipynb`를 Colab의 파일→노트북 업로드에서 연다. **GPU 런타임**을 선택한다.
2. 처음 실행할 때 `RESUME_FROM_ZIP=False`를 유지하고 맨 위부터 셀을 실행한다. 노트북을 연 뒤 기존 Colab10/11이나 과거20개 결과ZIP을 추가 업로드할 필요가 없다.
3. 설치 셀은 공식 GNINA 약2.06GB 파일을 **Colab 서버에** 다운로드하고 크기·SHA256·동적라이브러리·버전을 확인한다. 로컬 PC에 GNINA/Docker를 설치하지 않는다.
4. 시험 실행은 출발 구조2개와 첫 유사체1개를 처리한다. 결과ZIP을 내려받고 성공 여부를 확인한다. 대조2개의 도킹이 실패하면 환경/로그를 확인하도록 중단한다.
5. 나머지는5개씩 실행하고, 각 묶음이 끝날 때 중간ZIP을 내려받는다. 분자별 결과와 로그는 매 입력 완료 때 저장한다.
6. 마지막 `Mol2Mol_GNINA_22_Result.zip`을 이 대화에 업로드한다. 원본ID·설정·점수·포즈·실패로그를 확인한 다음 기존 GNN/MLP/ADMET와 결합해 보고서 근거를 갱신한다.

### 런타임이 끊겼을 때

새 Colab GPU 런타임에서 같은 노트북을 열고 `RESUME_FROM_ZIP=True`로 선택한 뒤 **가장 최근에 내려받은 이번 Mol2Mol 중간ZIP**을 업로드한다. 프로토콜과 입력·원본·완료산출물 해시가 맞으면 성공한 분자는 재실행하지 않고 남은 입력만 처리한다. 기존 성공 결과를 조용히 다른 조건의 계산으로 덮어쓰지 않는다.

Colab 서버 내부 저장은 런타임 종료 후 유지되지 않을 수 있으므로 **자동 다운로드된 중간ZIP을 PC에 보관**한다. 브라우저가 여러 다운로드를 막으면 허용하거나 파일 패널에서 `latest_checkpoint.zip`을 직접 받는다. 최종 ZIP은 이미 끝난 성공 결과와 실패 이력도 모두 포함한다.

## 결과를 읽는 원칙

- `--num_modes=5`는 최대 출력 수다. 실제 pose 수를 SDF에서 읽으며22×5=110개를 미리 결과로 기재하지 않는다.
- rank1 affinity와 rank1 CNN pose를 각각 비교한다. 가장 낮은 affinity pose와 파일의 rank1을 혼동하지 않는다.
- 자기 seed와의 비교는 **같은 새 실행의 seed 점수**로 한다. 서로 다른 원시 모델 점수를 더해 종합 약효 점수로 만들지 않는다.
- 기준 리간드5I4의 RMSD를 다른 유사체에 붙이지 않는다.
- 실패를 포함한 구조 평가 과정이 결과다. 도킹·GNN·ADMET는 모델 예측이며 실제 BRAF 저해 활성·임상 안전성·약효 향상을 확정하지 않는다.

## 재현 경로와 현재 상태

- 고정 입력·조건: `experiment/plans/mol2mol_gnina_22/`
- CPU 준비 및 체크포인트 검증 근거: `experiment/results/mol2mol_gnina_preparation_check/` (신규 도킹 점수 없음)
- 실행 코드: `src/run_mol2mol_gnina.py`
- 노트북: `colab/12_mol2mol_20_analogues_gnina.ipynb`
- 결과 폴더: Colab의 `/content/BRAF_Mol2Mol_GNINA_22` (기존 도킹 결과와 분리)
- **현재: CPU 준비 사전점검 및 실행 코드 준비. 실제 새 GNINA 도킹은 사용자 Colab 실행 후에만 확인 가능.**

기존 `handoff/BRAF_V600E_2026-12-05_Resume_Verified.zip`은 이전 실험·복구 완료 시점의 스냅샷으로 GitHub에 보존한다. 이번 Colab12·입력계획·CPU 사전점검은 그 이후 추가된 자료이며 저장소의 해당 경로와 `handoff/BRAF_V600E_2026-12-06_Mol2Mol_GNINA_Colab_Update.zip`에 보존한다. 기존 ZIP에 새 파일이 자동으로 포함됐다고 설명하지 않는다. 노트북은 새 코드와 입력을 자체 포함하고 각 파일의 해시를 검사하므로 내려받은 파일로도 같은 준비 절차를 시작할 수 있다.

공식 GNINA 배포 근거: https://github.com/gnina/gnina/releases/tag/v1.3.3
