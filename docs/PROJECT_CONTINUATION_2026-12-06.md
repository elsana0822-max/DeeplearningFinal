# 이어서 진행하는 프로젝트의 저장·재개 안내

> **최신 상태는 2026-12-07 기준:** Mol2Mol 유사체19/20개와 같은 실행의 부모2/2개가 실제 GNINA에 성공했다(준비실패1,105poses,미처리0). [최신 재개 안내](RESUME_CHECKPOINT_2026-12-07.md)와 [도킹 결과·해석](MOL2MOL_GNINA_RESULTS_2026-12-07.md)을 우선한다. 아래의 미도킹·결과 수신 전 설명은 이 문서 작성 당시의 이력이다.

## 저장소 관리

이 프로젝트의 후속 코드, 실제 실험 결과, 입력·설정, 실패 기록, 검증 자료와 보고서 작성 지침은 기존 공개 저장소 `elsana0822-max/DeeplearningFinal`에 계속 정리한다. 2026-12-06 사용자는 이번 대화에서 이어서 진행하는 자료도 같은 GitHub 저장소에 올리도록 명시했다. 제출 구조 `experiment/`, `skill/`, `report/`를 유지한다.

실험 결과는 원본 ID·SMILES·설정·파일 해시와 함께 보존하고, 새 결과가 오면 검산한 후 현재 상태 문서를 갱신한다. 과거의 실패·미실행 기록과 당시 패키지는 이력으로 보존한다. 수업 PDF를 공개 ZIP에서 제외하는 기존 범위는 유지한다.

## 지금 완료된 추가 작업

- `colab/12_mol2mol_20_analogues_gnina.ipynb`: 새 유사체20개와 출발 구조 대조2개를 평가할 실행 노트북. 첫 시험3개, 후속5개씩 실행하며 체크포인트 ZIP으로 재개한다.
- `src/run_mol2mol_gnina.py`: 정확한 원본 입력·바이너리·프로토콜·산출물 해시 검사, 입체표기 보존, 실패와 실제 pose 수 기록, 같은 새 실행의 자기 seed 대비 점수 비교.
- `scripts/build_mol2mol_gnina_notebook.py`: 저장소의 실행 코드·입력 파일을 읽어 같은 노트북을 만드는 생성 코드. 노트북이 가져오는 기존 데이터의 커밋은 `975d5c3c7401fc507c2b5fae72ec3bf6cb8387eb`로 고정한다.
- `experiment/plans/mol2mol_gnina_22/`: 고정 입력22개와 실행 계획.
- `experiment/results/mol2mol_gnina_preparation_check/`: 실제 CPU 준비 원본, 준비 성공21개(유사체19+대조2), 준비 실패1개(`M2M_CHEMBL7312_0011`), 준비·재개·무결성 검사 근거.
- `docs/MOL2MOL_GNINA_COLAB_GUIDE_2026-12-06.md`: 실행·재개·결과 해석 안내와 과제 요구 근거.

**새 유사체의 실제 GNINA 도킹은 아직 미실행이며 새 도킹 성공0·새 pose0이다.** CPU에서 준비된 21개를 도킹 성공21개로 쓰지 않는다. 기존 ChEMBL20의 성공20/20 및 100poses와도 합치지 않는다.

## 다음 작업

사용자가 Colab에서 만든 `Mol2Mol_GNINA_22_Result.zip`을 제공하면 원본을 보존하고 입력22개, 실제 SDF, 설정, 성공·실패·미시도 수, 해시와 같은 실행의 seed 비교를 검산한다. 확인된 결과만 기존 GNN·MLP·ADMET 점수와 연결하고 보고서 근거와 Skill을 갱신한다. 새 GNINA 계산은 모델 예측이며 실측 BRAF 활성이나 약효 개선의 입증으로 표현하지 않는다.

최종 제출용 보고서는 Solar Pro4가 갱신된 Skill을 읽어 작성한다. 본문11pt, 최대20쪽과 새 Solar 세션에서의 재생 확인은 아직 남은 단계다.

## 패키지 구분

- `handoff/BRAF_V600E_2026-12-05_Resume_Verified.zip`: 기존 연구·복구 완료 시점의 전체 전달 패키지. 포함·제외 범위와 두 대형 가중치의 별도 복원 경로는 패키지 안내를 따른다.
- `handoff/BRAF_V600E_2026-12-06_Mol2Mol_GNINA_Colab_Update.zip`: 그 이후 추가된 이번 실행 준비·검증·문서 변경 묶음. 과거 전체 연구 자료를 중복한 통합 ZIP이나 새 GNINA 결과 ZIP이 아니다.

이번 추가 ZIP의 `PACKAGE_MANIFEST.json`은 포함 파일의 상대경로·크기·SHA256을 기록한다. ZIP 자체를 자기 안에 다시 포함하지 않는다.
