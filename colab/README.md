## 2026-12-05 추가: 실패 7개 재도킹 완료 — 11번 Colab 다시 실행하지 않아도 됨

네가 제출한 `DeeplearningFinal_GNINA_20_RetryPilot.zip` 및 `DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`을 검산한 결과 **20/20 GNINA 후보 도킹 성공**, 원본 13개 SDF·점수·로그 변경 없음, 7개 준비 실패는 MMFF 2,000회 반복으로 모두 수렴, 최종 SDF 20개 × 포즈 5개 = **100개 자세와 점수 일치**. 이제 11번 노트북의 재실행은 필요 없음. 다만 원본 FinalAfterRetry ZIP은 교수 재현성 제출을 위해 보존해야 함. 다음 단계는 실제 GNN·MLP·ADMET·도킹 기반 다중 모델 후보 평가 및 최종 보고서 생성. [검증 메타데이터](../experiment/results/gnina_candidates_20/validated_retry_2026-12-05.json).

---

## GNINA Colab 오류 해결 경과 — 실행 환경 주의

사용자 추가 확인(2026-12-05): 최초 GNINA `libcudart.so.12` 오류 후 **별도로 붙여 넣었던 수정 셀도 오류**, GPU/세션 문제가 이어졌으며, 다음 날 **그 별도 수정 셀 없이 원래 사용하던 코드로 재실행해 기준 리간드 재도킹에 성공했다고 보고**함. 대화 흐름상 당시 오류와 수정 안내는 **09번 GNINA 노트북에 해당하는 것으로 판단되지만**, 사용자는 노트북 번호를 기억하지 못했고 **성공 당시의 정확한 노트북 버전·셀 실행 기록도 확인되지 않음**. 수정 셀이 성공 원인이라고 단정하지 않으며 CUDA 환경 변화 역시 추정으로만 취급. **현재 11번 재도킹 노트북은 별도 수동 수정 셀을 무조건 붙이지 말고 현재 작성된 셀부터 실행**. 문제가 있으면 `nvidia-smi`, `ldd`, `gnina --version` 오류와 해당 세션의 상태를 보존한 뒤 원인을 검토할 것. 성공 기록과 실패 이력은 모두 보존.

---

## 2026-12-05 실제 GNINA 20개 후보 도킹 결과 및 7개 재시도 안내

사용자가 10번 Colab에서 직접 실행한 `Pilot3`, `Checkpoint5`, `Checkpoint10`, `Checkpoint15`, `Final` ZIP 5개가 검산되었어. **20개 모두 시도했고, 13개에서 GNINA 점수/5 poses씩 총 65개 SDF가 생성됐어.** 7개는 RDKit 3D 최적화 300회 미수렴으로 GNINA에 입력되지 못함. [검산 결과 전체](../docs/GNINA_20_RESULTS_2026-12-05.md).

**[11. 실패 7개만 재도킹하기 — Colab](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/11_retry_7_gnina_ligand_preparation.ipynb)**

1. Colab **호스팅 GPU** 런타임 연결.
2. 위에서부터 실행하고 업로드 화면이 나오면 이미 저장한 **`DeeplearningFinal_GNINA_20_Final.zip`** 파일 하나만 업로드.
3. 처음 3개 재시도 체크포인트가 자동 다운로드되고, 이어서 나머지 4개 재시도 후 **`DeeplearningFinal_GNINA_20_FinalAfterRetry.zip`**을 다운로드.
4. **재시도 결과 ZIP을 본 대화에 보내기.** 결과 검산 후 통합 GNN·MLP·ADMET·GNINA 비교를 진행.
5. 실패가 남아 있으면 오류를 그대로 기록하고, 누락된 도킹 점수를 임의로 생성하지 않음.

이전 성공 13개는 재도킹하지 않고 기존 SDF/점수를 보존함. RDKit에서 실패 7개는 MAXITER 2,000 재준비 시험에서 모두 수렴했으나, **GNINA 성공은 새 Colab 결과를 받아야만 확정**할 수 있음.

---

## 2026-12-04 이후: GNINA 20개 독립 화합물 후보 도킹 (실행 대기)

**[10번 Colab — GNINA 20개 후보 실제 도킹](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/10_gnina_20_candidate_docking.ipynb)**

- 09번의 BRAF V600E `7P3V` / `5I4` 재도킹 성공 결과(최상위 RMSD 0.407596 Å)를 **기준으로 재사용**하고, `experiment/screening/independent_chembl/gnina_pilot/docking_pilot_20_compounds.csv`에서 서로 다른 scaffold의 20개를 읽어.
- **Colab 호스팅 GPU 런타임 권장/필수로 설정됨**. Docker와 개인 노트북 설치는 필요 없어. GPU가 없으면 2GB GNINA 실행 파일 다운로드 전에 중단함.
- 파일 업로드 **필요 없음**. GitHub 데이터·원본 재도킹 ZIP을 자동으로 가져와 SHA 및 SMILES를 확인.
- 3개 시험 도킹, 성공하면 나머지 17개. 실패한 ID/로그·생성된 SDF·최상위 pose affinity/CNN score를 보존하고 중간·최종 결과 ZIP을 **Colab 브라우저에서 직접 다운로드**.
- 현재 노트북은 **GitHub에 추가됐지만 사용자 실행 결과가 아직 없음**. 최종 후보의 GNINA 점수는 계산·검산 전에는 존재하지 않음.
- 전체 사용 지침: [GNINA 20개 도킹 인계 문서](../docs/GNINA_20_CANDIDATE_COLAB_GUIDE.md)

---

## 10번 — 독립 ChEMBL 라이브러리의 GNN·MLP 예측 (CPU; 진행 대기)

[GitHub-hosted Colab 10 실행 파일](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/10_independent_gnn_mlp_cpu.ipynb) — GitHub Actions가 먼저 `experiment/screening/independent_chembl/candidate_library.csv`를 **실제 API 조회로 성공적으로 생성한 후에만** 실행하세요. Colab CPU에서 GitHub의 원본 모델 ZIP 6개를 복원, 114개 검산, 기존 GNN·MLP 체크포인트로 신규 후보에 대한 pIC50/logS를 예측하고 ZIP 직접 다운로드합니다. Google Drive 연결과 입력 파일 수동 업로드는 필요하지 않습니다.

이 노트북은 **신규 라이브러리에서의 GNN/MLP 예측이 아직 확인되지 않았고**, 신규 후보 ADMET/GNINA 도킹이나 최종 후보 선정은 수행하지 않습니다.

---

## ADMET-AI 완료 및 GNINA 사전 검증 단계

사용자 업로드 `DeeplearningFinal_ADMET_Result.zip`은 469개 고유 SMILES를 15개 배치(32개 × 14 + 21개 × 1)로 예측한 실제 결과입니다. 배치 원본과 병합 CSV를 대조했고 **104개 출력 속성 전부 결측값 0, 중복 SMILES 0, 수치 무한대 0**입니다. ADMET-AI 버전은 **2.0.1**입니다. 결과 확인: [experiment/results/admet_ai](../experiment/results/admet_ai/RESULT_PROVENANCE.md)

**[09. GNINA 7P3V / 5I4 재도킹 사전 검증](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/09_gnina_reference_redocking.ipynb)** — Colab **호스팅 GPU**를 권장합니다. **파일 업로드는 필요 없습니다**. 구조 `7P3V`와 실제 결합 리간드 `5I4`를 RCSB에서 자동 가져오고, 공식 GNINA 릴리스 실행파일을 Colab 임시 디스크에 다운로드한 후 **원래 리간드를 먼저 재도킹**합니다. 기본 기준은 최고 순위 pose RMSD ≤2.0 Å입니다. 오류 또는 검증 실패 시 합격으로 처리하지 않습니다.

**중요:** GNINA 실행파일은 대용량일 수 있고 Colab의 CUDA/cuDNN 환경과 맞지 않을 수도 있습니다. 다운로드/실행 시 Colab 자원 부족, 패키지 호환 문제 발생 가능성이 있습니다. 처음에는 **469개 전체 도킹을 하지 않습니다.** 마지막 셀에서 참조 리간드 재도킹 결과 ZIP을 직접 다운로드합니다(Drive 연결 불필요). 이 노트북은 **GitHub 업로드 완료, 실제 Colab 실행·재도킹 성공 여부는 아직 확인하지 않음**.

---

## ESOL MLP 검산 완료 → 다음 단계 ADMET-AI

사용자 업로드 `DeeplearningFinal_ESOL_MLP_Result.zip`를 열어 1,116개 ESOL 고유 분자와 **469개 BRAF 용해도 예측 결과**를 검산했습니다.
- ESOL scaffold-disjoint train/validation/test **1,020/60/36개**. **테스트 MAE 0.872921, R² 0.760617** (실측 ESOL에 대한 평가).
- 469개 BRAF 분자의 **예측 logS**는 중앙값 −5.903, 범위 −11.926~−3.624. logS ≥−4를 적용하면 예측 기준 **4개**뿐이지만 ESOL→BRAF의 구조·분자량 분포 차이가 크므로 이 숫자로 465개를 일괄 탈락시키지 않습니다.
- 원본 결과 ZIP의 full CSV와 checkpoint는 보존하세요. `experiment/results/solubility_mlp/`에는 검증 지표, 예측 버킷 수치, 출처/한계를 기록했지만 **전체 469행 CSV와 PNG, 체크포인트까지 GitHub에 모두 등록된 상태는 아닙니다**.

**[08. ADMET-AI v2 — BRAF 469개 예측](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/08_admet_ai.ipynb)**: **Google Colab 호스팅 GPU 런타임**이 가능하면 사용하고, 불가능하면 원격 CPU로 실행 가능성을 시험합니다(모델 설치 및 계산이 오래 걸릴 수 있음). 파일 선택 창에서 **`DeeplearningFinal_ESOL_MLP_Result.zip`** 하나를 올리세요. 마지막 셀은 Colab에서 **브라우저 직접 다운로드**를 실행하므로 Drive 연결이 필요 없습니다.

이 노트북은 현재 **GitHub에 코드를 준비한 상태**이며 실제 Colab 모델 실행 성공 여부는 아직 확인되지 않았습니다. ADMET 모델은 서로 다른 단위/점수 방향의 다중 endpoint를 출력하므로 임의로 합산하지 않습니다. 공식 구현: https://github.com/swansonk14/admet_ai

---

## GNN 결과 검산 완료 → 다음은 용해도 MLP

`DeeplearningFinal_Strict_GNN_Result.zip`에서 469개 화합물의 실제 GNN 예측 결과를 검산했습니다. 동일 45개 테스트 화합물 기준:
- GNN test MAE **0.840512**, RMSE **1.067663**, R² **0.246802**
- RF test MAE **0.831796**, RMSE **0.995891**, R² **0.344664**
- GNN은 **CPU에서** 50 Epoch 학습되었고 최선의 검증 결과가 50 Epoch에 나왔습니다. 높은 활성과 낮은 활성의 예측값이 중앙으로 압축되는 현상도 관찰됩니다.
- 결과 메타데이터와 무결성 기록은 `experiment/results/gnn_strict_v600e/`에 커밋되어 있으나, **전체 CSV/모델 체크포인트/PNG는 사용자 결과 ZIP 보관이 필요합니다.**

**[07. ESOL 기반 용해도 MLP 실행](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/07_esol_solubility_mlp.ipynb)** — Google Colab의 **호스팅된 CPU 런타임**을 사용하여 위에서부터 실행하세요. 업로드 창에서 **`DeeplearningFinal_Strict_GNN_Result.zip`** 하나를 선택하세요. ESOL 실측 용해도 자료는 DeepChem 공식 공개 CSV에서 Colab이 직접 읽고, **BRAF 469개 구조의 용해도는 MLP 예측값**으로 별도 표시합니다. 마지막 셀에서 ZIP 자동 다운로드가 시작됩니다.

검산을 위해 결과 ZIP을 대화에 보내면 해당 출력도 GitHub에 기록할 수 있습니다. Google Drive 로그인이나 Docker 설치는 필요 없습니다.

---

## RF 결과 검증 완료 → 다음 GNN 실험

사용자가 업로드한 `DeeplearningFinal_RF_Colab_Result.zip`을 직접 열어 다음을 검산했습니다:

- strict dataset 469 분자 구조, 서로 다른 Murcko scaffold 188개, train/validation/test 403/21/45
- scaffold가 세 집합 사이에 중복되지 않음
- RF test MAE **0.831796**, R² **0.344664** / 학습 평균 기준 test MAE **1.013620**
- 이 결과는 탐색적 RF 기준 모델이며 **딥러닝 결과나 약효 입증이 아님**
- GitHub `experiment/results/strict_v600e_rf/`에는 지표와 제외 구조, 출처 문서가 들어 있습니다. **전체 469행 예측 CSV와 PNG는 원본 결과 ZIP에만 존재**하므로 결과 재현을 위해 원본 ZIP 보관이 필요합니다.

**[06. 동일 엄격 데이터셋 기반 GNN vs RF 비교](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/06_strict_gnn_vs_rf.ipynb)**: 새 Colab GPU 호스팅 런타임을 열고 위에서부터 실행해. 파일 선택 창이 나타나면 이미 제공한 **`DeeplearningFinal_RF_Colab_Result.zip`**을 그대로 업로드해. 마지막 셀에서 GNN 결과 ZIP을 직접 다운로드한 후 ChatGPT로 보내면 검산할 수 있어. Google Drive 연결은 필요 없어. **GNN의 실행 성공과 성능은 아직 미확인**이야.

---

# Google Colab 실행 안내 — DeeplearningFinal

## 지금 가장 먼저 사용할 Colab 파일

**Codex가 업로드 ZIP에서 검증한 엄격 BRAF V600E 데이터(499행 / 472 구조)**를 사용하는 새 노트북:

**[05. Codex strict V600E — Random Forest baseline](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/05_codex_strict_rf_baseline.ipynb)**

실행 방법:
1. ChatGPT 대화에서 `DeeplearningFinal_Codex_stage1_compact.zip` (약 192KB)을 내려받습니다.
2. 위 링크를 열고 Google Colab **호스팅된 CPU 런타임**을 사용합니다.
3. 코드 셀을 위에서부터 실행하며 파일 업로드 창에서 ZIP을 지정합니다.
4. 최종 셀의 결과 ZIP을 **직접** 다운로드해 보관합니다. Google Drive 연결은 필요 없습니다.
5. 결과와 로그는 ChatGPT로 보내 검토받고, 검산된 실험 데이터는 GitHub `experiment/`에 반영합니다.

위 05는 딥러닝이 아닌 **fingerprint 기반 RF 기준 모델**이므로 이후 GNN을 반드시 추가해야 합니다. 05가 사용하는 데이터는 Codex의 `v600e_assay_level_preliminary.csv`이며 **원문 assay 정제까지 완료한 최종 감독학습셋은 아닙니다.** ID/실험조건/논문별 편향 및 assay 간 불일치가 있을 수 있습니다.

## 기존 테스트/실험 파일

| 순서 | 파일 | 용도 | 상태 |
|---|---|---|---|
| 01 | [ChEMBL 데이터 조회/감사](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/01_chembl_audit.ipynb) | API BRAF 전체 자료 조회 | 이미 GitHub에 별도 예비 결과 있음; 재실행 선택 |
| 02 | [GPU 점검](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/02_gpu_check.ipynb) | GPU 런타임 장비 확인 | 선택 |
| 03 | [RDKit 구조 감사 — 기존 예비 자료](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/03_rdkit_qc.ipynb) | 더 넓은 3,528행 예비 자료 | **엄격 데이터셋의 결과와 직접 비교/합치지 않음** |
| 04 | [GNN 예비 학습 — 기존 예비 자료](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/04_activity_gnn.ipynb) | 더 넓은 2,755 고유 화합물 예비 자료 | **엄격 472 구조로 학습한 모델이 아님** |
| 05 | [Codex strict RF 기준 모델](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/05_codex_strict_rf_baseline.ipynb) | 472 구조 (불일치 구조 제외) | **현재 권장 시작** |

## 왜 기존 숫자가 다를까?

기존 GitHub `experiment/results/audit_summary.json`은 넓은 **예비** 기준에서 V600E 3,528행 / 2,755 화합물을 기록합니다.

사용자가 Codex로 별도 수집·검증한 ZIP은 confidence 9, 인간 UniProt P15056의 명시적 V600E, single-protein 형식, 품질/분자 구조 검증 등을 추가해 **499행 / 472 구조**를 선별했습니다. 이는 서로 다른 필터 기준이며 동일한 데이터셋으로 취급하면 안 됩니다.

숫자와 근거 설명: [docs/CODEX_STAGE1_REVIEW.md](../docs/CODEX_STAGE1_REVIEW.md)

## 사용 환경과 백업

Colab은 **구글 원격 컴퓨터**를 사용하며 로컬 노트북에서 학습을 실행하지 않습니다. `/content`는 임시 저장공간이라 세션이 종료되기 전에 결과를 다운로드하거나 본인이 Drive에 저장해야 합니다. 05는 Drive 권한을 요구하지 않습니다.

**실제 GNN·용해도 MLP·ADMET-AI·GNINA·REINVENT는 별도 후속 모델 작업입니다.** 최종 보고서는 반드시 Solar Pro4가 `skill/screening-report/SKILL.md`를 읽고 작성해야 하며, 성공한 실행 결과만 반영합니다.

참고: https://research.google.com/colaboratory/faq.html
