> **최종 업데이트 — 2026-12-05 재시도 성공:** 아래 본문 13개 성공/7개 전처리 실패는 **최초 10번 Colab 실행 당시의 역사적 결과**다. 이후 11번 Colab에서 실패 7개의 RDKit MMFF 반복 횟수를 최대 2,000으로 변경해 모두 재준비·GNINA 도킹 성공. 사용자 업로드 `DeeplearningFinal_GNINA_20_RetryPilot.zip` → `DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`을 직접 검산하여 **최종 20개 성공/실패 0개/100개 실제 SDF 자세**를 확인했다. 기존 13개 SDF/로그/65개 점수는 변경되지 않음. [최종 실행 검증](../experiment/results/gnina_candidates_20/validated_retry_2026-12-05.json), [20개 점수 CSV](../experiment/results/gnina_candidates_20/candidate_docking_results_final_after_retry.csv), [100개 자세 점수](../experiment/results/gnina_candidates_20/all_docking_pose_scores_final_after_retry.csv). **최종 신약 후보 선정은 아직 완료되지 않았으며 원본 바이너리 ZIP/SDF는 GitHub에 전체 업로드되지 않았음.**

---

# BRAF V600E — 실제 GNINA 20개 화합물 도킹 결과 (2026-12-05)

> **핵심:** 사용자 제공 `Pilot3`, `Checkpoint5`, `Checkpoint10`, `Checkpoint15`, `Final` ZIP **5개를 실제로 열어서 검증함**. 20개 모두 준비/도킹을 시도했고 **13개 GNINA 도킹 성공, 7개는 RDKit 3D 구조 준비 실패**. 7개는 결합 실패로 해석하지 않는다.

> **Colab 환경 관련 사용자 추가 설명 (2026-12-05, 식별 불확실성 있음):** 7P3V/5I4 기준 리간드 재도킹 오류 당시 추가로 붙여 넣은 수정 셀은 오류가 났고, 다음 날 그 별도 수정 셀 없이 기존 코드로 재실행하여 성공했다고 보고함. 초기 스크린샷과 안내 흐름상 **09번 노트북으로 추정되지만**, 사용자는 번호를 기억하지 못하며 성공 당시 실제 코드 버전은 증명되지 않음. 수정 셀을 성공 원인으로 기록하지 않음. GPU/런타임 차이는 가설일 뿐이고, 20개 후보 도킹 13개 성공/7개 준비 실패는 별도 실험의 실제 결과다.

## 1. 입력과 조건
- 기존 BRAF V600E 학습 469 구조와 별도로 ChEMBL 일반 분자 라이브러리에서 뽑은 **20개 시험용 화합물**, 서로 다른 Murcko scaffold 20개. **최종 신약 후보 20개가 아니다.**
- 원본 `experiment/screening/independent_chembl/gnina_pilot/docking_pilot_20_compounds.csv`; SHA-256 `684b0176ae697fdbead075b5685f3eb1e3643ab5ae431f202e88ac0e7adee5ae`. 원본 GitHub 코드 commit `9de3fb4c9bf006b753f03d4a3081c65150fed691`.
- Human BRAF V600E: PDB `7P3V` chain B. 재도킹 검증된 공결정 리간드 `5I4` pocket 사용(최상위 참조 5I4 heavy atom RMSD **0.407596 Å**).
- `GNINA v1.3.3`, `seed=42`, `exhaustiveness=8`, `num_modes=5`, `cnn_scoring=rescore`.
- 리간드 준비: RDKit ETKDGv3로 단일 3D conformer 생성; MMFF 또는 UFF **최대 300 iteration** 최적화. 실패 시 후보 ID별 오류 기록하고 결합 점수는 결측으로 유지.
- GNINA 도킹 성공으로 출력된 것은 pose별 SDF 구조, rank-1 affinity (kcal/mol), CNN pose score (0–1), CNN affinity 등이다. 서로 다른 화합물의 포즈를 5I4 결정 포즈와 RMSD로 비교하지 않는다.

## 2. 실행 checkpoint 진행 상황

| 단계 | 누적 성공 | 누적 준비 실패 | 미시도 | 생성 포즈 |
|---|---:|---:|---:|---:|
| Pilot3 | 2 | 1 | 17 | 10 |
| Checkpoint5 | 4 | 1 | 15 | 20 |
| Checkpoint10 | 5 | 5 | 10 | 25 |
| Checkpoint15 | 8 | 7 | 5 | 40 |
| **Final** | **13** | **7** | **0** | **65** |

모든 checkpoint의 ID/SMILES/상태가 이전 checkpoint와 일치하며, 성공한 13개 각각의 GNINA SDF **5 poses** × 13 = 65개에 대해 **SDF 속성의 점수**가 자세별 CSV 및 후보 요약 CSV와 일치함을 재검증했다. 최종 출력의 7개 실패 ID별 로그도 모두 존재한다. 검증 중 SDF의 "2D header, nonzero z" 경고가 보였으나 3차원 좌표가 실제로 존재하며 SDF 속성과 pose 개수 검증에 문제는 없었다.

## 3. 실제 GNINA 도킹 결과 (성공 13개)
*아래는 각 화합물의 **rank-1 도킹 자세**, 활성/안전성 실측값이 아니다.*

| 화합물 ID | affinity kcal/mol ↓ | CNN pose score ↑ | 선별 그룹 |
|---|---:|---:|---|
| CHEMBL7639 | −8.07292 | 0.375873 | 다양성 대조 |
| CHEMBL266979 | −7.74104 | 0.824539 | GNN 활성 예측 상위 |
| CHEMBL6872 | −7.15288 | 0.860005 | 다양성 대조 |
| CHEMBL7312 | −6.84746 | 0.721151 | GNN 활성 예측 상위 |
| CHEMBL7476 | −6.79706 | 0.842288 | GNN 활성 예측 상위 |
| CHEMBL428672 | −6.78368 | 0.726210 | 다양성 대조 |
| CHEMBL6366 | −6.72397 | 0.360288 | 다양성 대조 |
| CHEMBL268543 | −5.71759 | 0.652312 | GNN 활성 예측 상위 |
| CHEMBL265675 | −5.26381 | 0.826998 | GNN 활성 예측 상위 |
| CHEMBL268808 | −4.50184 | 0.889335 | 용해도 예측 상위 |
| CHEMBL269058 | −4.18994 | 0.871594 | 용해도 예측 상위 |
| CHEMBL6954 | −3.40020 | 0.898474 | 용해도 예측 상위 |
| CHEMBL8151 | −3.39295 | 0.945655 | 용해도 예측 상위 |

**주의:** 가장 음수인 CHEMBL7639는 CNN pose score가 약 0.376이므로 가장 좋은 화합물이라고 단정할 수 없다. CHEMBL266979와 CHEMBL6872 등은 다른 지표와 함께 추적할 만한 *검토 대상*일 뿐이며 최종 후보로 확정되지 않았다. GNN의 높은 pIC50 추정은 학습범위 밖 분자에서 과대평가될 수 있다.

## 4. 실패 7개와 원인 확인

| 실패 ID | 원인 |
|---|---|
| CHEMBL269319 | RDKit 3D force-field optimization did not converge |
| CHEMBL267190 | 동일 |
| CHEMBL6502 | 동일 |
| CHEMBL6422 | 동일 |
| CHEMBL6418 | 동일 |
| CHEMBL6435 | 동일 |
| CHEMBL267041 | 동일 |

**실제로 GNINA에 전달되기 전에 실패**했고, 결합에 대한 판단 불가. 이후 별도로 원본 SMILES를 ETKDGv3(seed 42)로 만들고 `MMFFOptimizeMolecule(maxIters=2000)`을 새로 실행한 시험에서 **7개 전부 수렴 상태 코드 0**을 반환했다. 이 시험은 **도킹 결과가 아니다**. 실패 7개만 동일 GNINA 조건으로 재시도할 Colab 노트북을 별도로 만들었다:

**[11 — 실패한 7개만 GNINA 재시도](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/11_retry_7_gnina_ligand_preparation.ipynb)**

업로드할 파일은 원본 `DeeplearningFinal_GNINA_20_Final.zip` **하나**. 나머지 13개 성공 SDF/기록은 그대로 보존하고 7개만 도킹한 뒤 결과 ZIP을 직접 다운로드한다. Colab 호스팅 GPU와 GNINA 실행파일이 필요하며, 코드는 업로드·형식검증까지 완료되었지만 **실제 7개 재도킹 실행 성공은 아직 미확인**.

## 5. GitHub에 보관한 결과와 원본 파일
- `experiment/results/gnina_candidates_20/validated_2026-12-05_summary.json`: 실제 ZIP 5개를 검증한 요약, 원본 checksum, 성공/실패 목록.
- `experiment/results/gnina_candidates_20/candidate_docking_results.csv`: ZIP의 20개 결과를 **줄바꿈 정규화해 보존한 텍스트 테이블**. 실패 7개 GNINA 값은 비워 둠.
- `experiment/results/gnina_candidates_20/all_docking_pose_scores.csv`: ZIP의 65개 실제 GNINA pose별 점수를 줄바꿈 정규화해 보존.
- `experiment/screening/independent_chembl/gnina_pilot/pilot_20_with_gnina_actual_results.csv`: 기존 GNN/MLP/ADMET 20개 분석 결과와 GNINA 실제 성공/실패를 **ID·SMILES 일치 검증 후 합친 표**. 숫자의 성격이 다른 것을 합산하지 않음.
- **현재 전체 원본 5개 checkpoint ZIP과 13개 SDF 등은 사용자 대화 업로드에 보관되어 있으나 GitHub에 바이너리 원본 전부는 반영되지 않았다.** 최종 교수 재현성을 위해서는 해당 SDF·로그와 Final ZIP도 원본 보존 저장소에 추가하는 것이 좋다.
- 원본 Final ZIP SHA256: `75b83e1a4f669d490513bcd124237d1b4e8c85c905f57f816e58d82a4097e345`.
- 원본 20행 CSV SHA256: `5667ed33b6a11699207b61bd64d2336a625d9845eeb12c96c967cd6b2952a31d`.
- 원본 65행 pose CSV SHA256: `d30e0bd73a2fb1347d02df08bd6b03eaa98e7bac93736c1a641bae2ff92c94ad`.

## 6. 다음 단계
1. 11번 Colab으로 **실패한 7개만 재시도** 후 새 Final ZIP에서 실제 성공 수/실패 원인 검산.
2. 재시도 성공/실패와 별개로 GNN·MLP·ADMET·GNINA를 **단위와 의미를 구분해** 비교. 기존 20개 선정은 *탐색적 시험*이므로 최종 shortlist와 분자 구조를 만들려면 필터/근거/한계 문서화.
3. 신규 후보 선택을 위해 화학적 안정성, 불명 입체중심·양성자화, GNN 외삽 과장 가능성 등 검토.
4. GNINA 결과를 포함한 보고서용 Matplotlib 그림 및 수치 근거 확보, `skill/screening-report/SKILL.md` 업데이트.
5. 최종 Solar Pro4 보고서 생성(11pt/≤20쪽), 새 clone에서 원본 복원·검산 및 재생성 확인. REINVENT는 선택 확장, 실행하지 않았다면 실행한 것처럼 쓰지 않는다.
