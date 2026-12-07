# Mol2Mol 유사체 GNINA 도킹 — 실제 결과와 보고서 근거

**2026-12-07 수신한 Colab 결과에서 입력 22개 모두의 시도가 끝났음을 확인했다. 실제 도킹 성공은 새 유사체 19개와 같은 실행의 출발 구조 대조 2개이며, 유사체 1개는 3D 준비 단계에서 실패했다. 미처리 입력은 없다.** 이 문서는 원본 검산·해석을 위한 지원 자료이며 Solar Pro4 최종 제출 보고서는 아니다.

## 1. 보낸 여섯 ZIP의 관계

| 수신 파일명 | 시도 완료 입력 | 도킹 성공 | 준비 실패 | 미처리 | 실제 poses |
|---|---:|---:|---:|---:|---:|
| `Mol2Mol_GNINA_22_Checkpoint_08.zip` | 8 | 8 | 0 | 14 | 40 |
| `Mol2Mol_GNINA_22_Checkpoint_13.zip` | 13 | 12 | 1 | 9 | 60 |
| `Mol2Mol_GNINA_22_Checkpoint_18.zip` | 18 | 17 | 1 | 4 | 85 |
| `Mol2Mol_GNINA_22_Checkpoint_22.zip` | 22 | 21 | 1 | 0 | 105 |
| `Mol2Mol_GNINA_22_Result.zip` | 22 | 21 | 1 | 0 | 105 |
| `Mol2Mol_GNINA_22_Result (1).zip` | 22 | 21 | 1 | 0 | 105 |

마지막 세 파일은 **크기 189,199바이트와 SHA256이 모두 같은 동일 파일**이다. 서로 다른 독립 반복실험이 아니다. 원본 바이트가 다른 파일은 총 4개이며, 최종 결과 한 복사본과 중간 체크포인트 3개를 [원본 ZIP 폴더](../experiment/original_run_zips/mol2mol_gnina_22/)에 보존했다. 여섯 수신명과 보존 경로·SHA256 대응은 [수신 매니페스트](../experiment/original_run_zips/mol2mol_gnina_22/RECEIVED_ARCHIVES_2026-12-07.json)에 있다. 체크포인트 숫자는 시도 완료 입력 수이므로 성공 수와 구분한다.

최종 ZIP SHA256: `607597f024b01b728f379258ba25c1c7dae20bd103b13ed9bcf9787b837bd7f6`.

## 2. 실제 완료 범위와 검산

| 구분 | 입력 | 도킹 성공 | 준비 실패 | GNINA 단계 실패 | 실제 poses |
|---|---:|---:|---:|---:|---:|
| Mol2Mol 유사체 | 20 | 19 | 1 | 0 | 95 |
| 같은 실행의 출발 구조 대조 | 2 | 2 | 0 | 0 | 10 |
| 합계 | 22 | 21 | 1 | 0 | 105 |

최종 [원본 139파일](../experiment/results/mol2mol_gnina_22/final_original/)을 바이트 그대로 복원했다. [감사 결과](../experiment/results/mol2mol_gnina_22/validation/audit.json)는 `PASS_MOL2MOL_GNINA_RESULTS`, 검사 25개 통과·0개 실패다. ZIP CRC·인벤토리, 입력·프로토콜·실행 코드 해시, 구조 연결성과 지정 입체화학, SDF의 실제 좌표·순위·점수, 명령·로그·종료 코드, 중간 체크포인트의 완료 결과 보존을 대조했다. 이는 저장된 사용자 실행의 검산이며 여기서 GPU 도킹을 독립 재실행한 것은 아니다.

실행은 한국시간 2026-12-07 12:02:17부터 12:36:21까지 기록돼 있다. `M2M_CHEMBL7312_0011`은 원래 입체표기를 보존한 여섯 번의 ETKDGv3 임베딩 시도에서 실패했다. 실패 행과 점수 공란을 유지한다. 이 설정의 준비 실패가 화합물의 화학적 존재 불가능성을 증명하지는 않는다.

## 3. 재현에 필요한 실행 조건

수용체는 BRAF V600E PDB 7P3V chain B이며 기준 리간드 5I4로 탐색 상자를 설정했다. GNINA v1.3.3, seed 42, exhaustiveness 8, `num_modes 5`, `cnn_scoring rescore`, CPU 2개를 사용했다. `num_modes`는 최대 출력 수이며 위 105개는 실제 SDF에서 센 수다. 준비는 ETKDGv3 seed 42/143/244, 최대 200회 반복과 random-coordinate 대체 seed 42/143/244, 최대 1,000회 반복을 사용했다. MMFF 최대 2,000회 최적화에서 수렴을 요구하고 MMFF 매개변수가 없을 때만 UFF를 사용한다. 정확한 값은 [protocol.json](../experiment/results/mol2mol_gnina_22/final_original/protocol.json)과 준비 로그를 따른다.

실제 환경은 **Tesla T4, Python 3.13.16, RDKit 2026.09.3**이다. 런타임 기록의 추가 CUDA12 wheel 설치 목록은 비어 있다. GNINA 바이너리의 기록 SHA256은 `3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172`이다. 일부 검색 중 box 경고는 원본 로그에 보존하며, 프로세스 성공을 양호한 결합의 증거로 바꾸지 않는다.

| 출처 구분 | 고정 식별자 |
|---|---|
| 이번 정리의 기존 저장소 기준 커밋 | `a6ccdab24c0d0b122d440578cee12b75fe99ae4a` |
| Colab이 불러온 기존 데이터 커밋 | `975d5c3c7401fc507c2b5fae72ec3bf6cb8387eb` |
| 실제 실행 코드 SHA256 | `e839f4f7e36a7f1aa7055b3fcd6f6a419f53733a5deb651fb5b41b1f9f1fd68d` |
| 실행 프로토콜 SHA256 | `bb63a0309581de8f829e2a5542cc2c70646dc53c4d03b480e30b4f7666a01b24` |

기준 커밋은 신규 결과의 게시 커밋을 뜻하지 않는다. 최신 GitHub 반영 여부는 별도 게시 검증으로 확인한다. 이전 기준 리간드 재도킹 RMSD 0.407596 Å는 과거 검증값이며 이번 실행에서 새로 계산하지 않았다.

## 4. 자기 출발 구조와 비교한 결과

새 실행의 대조 값으로 비교한다. 과거 기록과 수치상 같더라도 새 명령·로그·SDF가 존재하는 이번 대조 실행을 출처로 사용한다. [대조 비교표](../experiment/results/mol2mol_gnina_22/analysis/seed_control_comparison.csv)는 과거 값도 별도 열에 보존한다.

| 같은 실행의 출발 구조 | rank1 affinity (kcal/mol) | rank1 CNN pose score |
|---|---:|---:|
| CHEMBL7312 | -6.84746 | 0.721151 |
| CHEMBL266979 | -7.74104 | 0.824539 |

성공 유사체 **19행·연결성 17개**에서 자기 출발 구조보다 rank1 affinity가 더 음수인 것은 **8행·연결성 7개**, rank1 CNN pose score가 높은 것은 **3행·연결성 3개**, 두 방향을 함께 만족한 것은 **3행·연결성 3개**다. 별도 지표인 CNN affinity가 높은 것은 13행·연결성 12개다. 생성 전체 20행은 입체표기 기준 20개·연결성 기준 18개다. 성공 비교 분모와 전체 생성 분모를 바꾸어 쓰지 않는다. 세부 집합·ID·해시는 [분석 summary.json](../experiment/results/mol2mol_gnina_22/analysis/summary.json)에 있다.

다음 차이는 모두 **유사체 값 − 같은 실행의 자기 출발 구조 값**이다. affinity는 음의 차이, CNN pose는 양의 차이가 해당 지표에서 유리한 방향이다.

| 유사체 | Δrank1 affinity | ΔCNN pose | ΔGNN 예측 pIC50 | ΔMLP 예측 logS |
|---|---:|---:|---:|---:|
| M2M_CHEMBL7312_0001 | -0.44050 | +0.026057 | -0.889963 | +0.223543 |
| M2M_CHEMBL266979_0002 | -0.09568 | +0.059673 | -0.042108 | -0.101209 |
| M2M_CHEMBL7312_0010 | -1.53378 | +0.038316 | -1.003316 | -1.505414 |

**세 사례 모두 GNN 활성 예측값은 자기 출발 구조보다 낮다.** 기존 GNN pIC50와 MLP logS가 함께 높았던 4행(0004·0006·0015·0016; 연결성 3개)과 위 도킹 두 방향을 만족한 3행의 교집합은 0이다. 여러 평가가 같은 후보를 지지했다고 결론짓지 않는다.

독성·구조 경고도 함께 보고한다. 0001은 hERG positive score가 낮지만 AMES·DILI·ClinTox score는 높다. 0002는 네 독성 endpoint의 positive score가 모두 낮지만 활성·용해도 예측이 소폭 낮고 **BRENK 경고가 2개**다. 0010은 hERG score가 출발 구조 0.249326에서 0.717175로 높아지고 다른 세 독성 score도 높다. 이는 독성 모델 출력이며 측정된 독성률이나 안전성 확정이 아니다. 값 전체는 [세 사례의 상충 결과표](../experiment/results/mol2mol_gnina_22/analysis/three_docking_improved_tradeoffs.csv)를 따른다.

## 5. 숨기지 않아야 할 예외와 해석 범위

`M2M_CHEMBL7312_0008`의 rank1 affinity는 **+6.64231 kcal/mol**이다. 같은 분자의 최소 affinity **-7.57984는 pose 2**에 있으므로 rank1 값으로 바꾸지 않는다. 주 분석은 원본 rank1을 유지한다. 실패 0011도 [20행 통합표](../experiment/results/mol2mol_gnina_22/analysis/integrated_20_analogue_scorecard.csv)에 남겨 GNN·MLP·104개 ADMET 출력과 실제 도킹 상태를 연결했다. [도킹 차이 그림](../experiment/results/mol2mol_gnina_22/analysis/figures/mol2mol_rank1_docking_deltas.png)과 [세 사례의 지표 변화 그림](../experiment/results/mol2mol_gnina_22/analysis/figures/mol2mol_three_docking_improved_tradeoffs.png)은 같은 자료에서 재생한다.

이번 결과의 연구적 의미는 **선별한 두 구조 → 직접 입력한 Mol2Mol 생성 → 기존 모델 평가 → 실제 도킹 → 같은 실행의 자기 출발 구조 비교**까지 확장 실험을 연결했다는 데 있다. 단일 준비 구조·단일 실행의 탐색적 계산이며 반복실험의 통계적 유의성, 실측 활성·용해도·안전성 또는 전 세계 신규성을 입증하지 않는다. 모든 양성자화 상태·호변이성질체·입체이성질체를 열거한 실험도 아니다.

기존 독립 ChEMBL 후보 **20개·100 poses**와 이번 **19유사체+2대조·105 poses**는 별도 실험이다. 두 대조가 기존 집합에도 있으므로 단순히 41개 독립 후보라고 합산하지 않는다. REINVENT prior 74개와 BRAF TL 58개의 GNINA는 여전히 미실시다. 최종 제출 보고서의 Solar Pro4 생성과 별도 새 Solar 세션 재생도 아직 남아 있다.

## 6. 저장된 근거 재검산

저장소 루트에서 RDKit 등 프로젝트 의존성이 있는 환경으로 순서대로 실행한다.

```bash
python scripts/verify_mol2mol_gnina_results.py
python scripts/build_mol2mol_current_evidence.py
python scripts/analyze_mol2mol_gnina_results.py
```

이 절차는 원본 복원·검산과 저장 예측의 결합·시각화다. 모델 추론이나 GPU 도킹을 새로 실행하지 않는다. 후속 작업은 [최신 재개 안내](RESUME_CHECKPOINT_2026-12-07.md)를 따른다.
