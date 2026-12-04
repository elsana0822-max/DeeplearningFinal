> **최신 추가 기록 (2026-12-04): GNINA 재도킹 성공.** 이 문서 본문의 "GNINA 보류/재도킹 아직 없음"은 **2026-12-02 당시의 역사적 상태**다. 사용자가 2026-12-04 제공한 실제 `DeeplearningFinal_GNINA_Redocking_Result.zip`에는 PDB 7P3V chain B, 공결정 리간드 5I4 재도킹 (GNINA v1.3.3, 5 poses, seed 42) 결과가 있다. GNINA 종료 코드 0, 최상위 pose RMSD **0.407596 Å**로 사전 설정한 2 Å 기준 통과, affinity **−12.48 kcal/mol**, CNN pose score **0.9948**. RDKit으로 5개 SDF pose RMSD를 독립 재계산해서 동일함을 검증했다. [성공 상세 기록](../experiment/results/gnina_redocking/SUCCESS_NOTE_2026-12-04.md). **아직 469개 또는 새로운 후보 화합물에 대한 도킹, 최종 후보 선정은 수행하지 않았다.** 이 업데이트로 기존 GNINA 환경 실패 내역을 삭제하지 않는다.

---

# 다음 담당자/AI를 위한 인수인계 — BRAF V600E (2026-12-02)

> **우선 이 문서를 읽고**, `docs/CODEX_STAGE1_REVIEW.md`, `colab/README.md`, `skill/screening-report/SKILL.md`, `experiment/results/*/RESULT_PROVENANCE.md`를 확인하라. 새 계산 전에 **원본 ZIP에서 이미 만든 결과를 복원**하고 실제 CSV/ID를 검산할 것. 채팅에서 전달된 별도의 `PROJECT_HANDOFF_2026-12-02.md` 상세판 및 `BRAF_V600E_2026-12-02_인수인계_전체.zip`(원본 ZIP 5개·검산 스크립트 포함)이 있음.

## 주제 및 강의 제출 기준
- **질병·타겟:** BRAF V600E 변이 양성 흑색종. ChEMBL 부모 타겟 `CHEMBL5145`(V600E 전용 ID 아님), UniProt `P15056`. 구조 `7P3V` (2.37 Å, chain B의 Glu600 관측, 공결정 리간드 5I4), 비교 `3IDP`(2.70 Å, 이것도 V600E이고 WT 아님).
- 제출: GitHub `experiment/` 실제 모델 출력, `skill/` Solar Pro4 지침, `report/` Solar Pro4 생성 DOCX/PDF(**본문 11pt·최대 20쪽**). **다른 AI로 실험·코드·Skill 작성 가능, 최종 보고서만 Solar Pro4 필수.** 문체를 바꾸려면 보고서 손수정이 아니라 Skill 변경→Solar 재생성.
- 배점: 모델 다양성 30, Matplotlib 중심 가독성 30, Skill 재현성 20, 추가·분자 다양성·간결성 20.
- 개인 노트북은 RAM 16GB. Docker/GNINA/무거운 딥러닝 설치를 로컬에 요구하지 말고 Colab **호스팅 런타임** 또는 학교 PC 사용. Google Drive/Colab 계정 연결은 ChatGPT에 필요하지 않음.

## 오늘 검산한 실제 파이프라인

**두 데이터셋을 혼동하면 안 된다.** GitHub의 초기 넓은 예비 필터는 V600E 3,528행/고유 화합물 2,755개. **실제로 모델을 학습한 데이터는 사용자가 Codex로 엄격히 정제한 별도 집합**이다:

```text
ChEMBL_37 / CHEMBL5145 전체 activity 25,898
  -> IC50 11,017
  -> (binding assay B, confidence=9, BAO single protein,
      direct human P15056/V600E structured annotation,
      standard_relation='=', positive finite nM, standard_flag=1,
      no data_validity_comment, no potential_duplicate,
      molecule ID + RDKit-valid single-fragment SMILES)
  -> 엄격 V600E IC50 499행 / 472개 고유 구조 / 74 assays / 57 문헌
  -> assay 내부 반복만 중앙값으로 묶은 490 assay-level groups
  -> 서로 다른 assay 사이 pIC50 차이 >1 log인 구조 3개 제외
  -> 469 unique SMILES, 188 Murcko scaffolds
  -> train 403 / validation 21 / test 45 (scaffold-disjoint)
  -> [05] fingerprint Random Forest 기준선
  -> [06] 같은 분할 GNN pIC50 예측
  -> [07] ESOL measured logS로 MLP 학습 -> BRAF469 logS 예측
  -> [08] ADMET-AI v2 -> BRAF469 × 104개 출력 속성

RCSB 7P3V / 5I4 -> [09] GNINA 실행파일 다운로드까지 성공,
 CUDA12 libcudart.so.12 누락으로 --version 실패 -> 재도킹/결합점수 아직 없음
```

**엄격 정제의 한계:** 499행 중 343행 assay 원문에 `unknown origin`이 등장해 construct/조건 검토가 필요하다. Codex 1단계는 24개 내부 검산 통과, 오프라인 CSV 36개 재생성 일치로 기록되지만 **실제 생물학적 타당성의 외부 검증은 별도**. WT/미상은 V600E 라벨로 합치지 말고, Ki/Kd/EC50와 IC50를 섞지 않는다. pIC50 = 9 - log10(IC50[nM]).

## 수행한 모델과 결과 (실측 데이터에 대한 테스트/추론 구분)

| 실제 실행 | 입력·주요 설정 | 평가/출력 | 검증 상태 |
|---|---|---|---|
| **RF (비딥러닝 기준)** | Morgan r=2 2048bit, RF 300 trees, min_leaf=2, seed42, scaffold split403/21/45 | **테스트 MAE 0.831796**, RMSE 0.995891, R² 0.344664 (pIC50) | 완료·검산 |
| **GNN (활성)** | 2-layer GCNConv 64 hidden, atom features7, Adam lr0.001/weightdecay1e-4, batch32, seed42, best epoch50, **CPU 실행** | **같은 45개 테스트 MAE 0.840512**, RMSE 1.067663, R² 0.246802 (pIC50). RF보다 조금 나쁨 | 완료·검산, 과소적합 가능성 |
| **MLP (용해도)** | 실측 DeepChem ESOL 1128→QC 1116, split1020/60/36; RDKit descriptors6, 6→32→16→1 MLP, best epoch11 | **ESOL 36개 테스트 MAE 0.872921 logS**, R² 0.760617. **BRAF 469개의 logS는 예측값** | 완료·검산, ESOL→BRAF 분포 차이 큼 |
| **ADMET-AI v2.0.1** | BRAF 469 SMILES, 15 batches(32×14+21) | **469행×104 속성, 결측·중복 0**. 원특성/예측 52 + DrugBank 백분위 52. 104개 모델 아님 | 완료·검산, 안전성 입증 아님 |

BRAF logS 예측 중앙값 약 −5.903, 범위 −11.926~−3.624, `logS >= -4`는 **4/469개**만 예측 통과. 그러나 BRAF 분자량 중앙값 ~492.59 Da, ESOL ~182.17 Da로 범위 차이가 큼: **4개만 남기고 465개를 기계적으로 탈락시키지 않는다.** 모든 ADMET endpoint의 단위·높은 점수 의미가 같지 않아 원시값을 합산하거나 일괄 cutoff를 적용하지 않는다. RF는 딥러닝 점수에 포함시키지 말 것.

## GNINA 실패 / 다음 실행 조건
- 원본 `colab/09_gnina_reference_redocking.ipynb`에서 GNINA 공식 v1.3.3 Linux binary `gnina.cuda12.8.static` (약 2.06 GB) 다운로드 후 **`libcudart.so.12` 없음**으로 `gnina --version` 실패. 이는 **실행환경 사전 확인 실패**이고 **도킹 포즈 실패가 아니다**.
- 노트북에 CUDA12 shared library 검사 및 Colab용 wheel 보완 코드가 추가됐으나 **수정 후 성공 실행은 미검증**. 후속 Colab 사용 시 “GPU가 있는 백엔드를 사용할 수 없습니다”도 발생하여 현재 **보류**. GPU가 다시 사용 가능해지거나 학교 PC Docker 경로를 쓰면 됨.
- 7P3V chain B, auth B:801의 원래 5I4를 재도킹 후 관측 pose와 RMSD 비교. **최상위 pose RMSD ≤2 Å**는 프로젝트가 잠정 설정한 검증값; 교수의 절대 필수 cut-off로 주장하면 안 됨. 성공 전 **GNINA affinity·CNN pose·RMSD·최종 후보 수치를 만들지 않는다**.
- 실패기록: `experiment/results/gnina_redocking/FAILURE_NOTE.md`.

## 파일과 데이터 원본
- GitHub 현재 Colab 순서: `colab/05_codex_strict_rf_baseline.ipynb` → `06_strict_gnn_vs_rf.ipynb` → `07_esol_solubility_mlp.ipynb` → `08_admet_ai.ipynb`; `09_gnina_reference_redocking.ipynb`은 재시도 대상. `01~04`는 초기 넓은 데이터/환경 점검용으로 엄격 469개와 혼용 금지.
- 원본 결과 ZIP 이름: `DeeplearningFinal_Codex_stage1_compact.zip`, `DeeplearningFinal_RF_Colab_Result.zip`, `DeeplearningFinal_Strict_GNN_Result.zip`, `DeeplearningFinal_ESOL_MLP_Result.zip`, `DeeplearningFinal_ADMET_Result.zip`. 다섯 ZIP은 채팅에서 사용자 제공/검산됨. **전체 CSV/체크포인트/그래프는 아직 GitHub에 모두 커밋되지 않았다.** 정확한 해시 및 구성은 상세 인수인계서와 각 RESULT_PROVENANCE 문서 참고.
- `report/`에 Solar Pro4 최종 보고서 없음. 초기 `skill/screening-report/SKILL.md`는 추가 실험/실패 기록에 맞게 수정해야 함.
- `README.md`와 오래된 `colab/README.md` 하단에는 과거 시점의 “미진행” 설명이 남을 수 있다. 검증된 원본 결과 ZIP과 이 최신 인수인계서를 기준으로 상태를 갱신하되 과거 기록은 지우지 마라.

## 다음에 해야 할 일 — 높은 우선순위부터
1. **재현성 복구:** 현재 ZIP 5개를 보존, raw 엄격 데이터·469개 full CSV·체크포인트·Matplotlib PNG·실행/필터 로그를 `experiment/`에 업로드/재생성 스크립트와 연계. ID·해시·검산 규칙 문서화. 다른 GitHub 작업과 충돌 없이 변경 전 최신 상태 검사.
2. **GNINA 재도킹 실행:** GPU 사용 가능해질 때 수정된 09 Colab 또는 학교 PC에서 GNINA 실행버전/리간드 준비·재도킹 RMSD를 검증. 실패 기록 유지.
3. **진짜 Virtual Screening:** **모델 학습에 사용하지 않은 ChEMBL 화합물/추가 라이브러리**를 별도로 모아 RDKit Ro5, scaffold, 구조 다양성으로 선별 → GNN/MLP/ADMET-AI 및 검증된 GNINA 도킹 예측. 기존 실측 IC50을 가진 469개를 새로 발견한 후보로 포장하지 말 것. 단계별 ID·선별 개수·실패를 기록.
4. **최종 후보·시각화:** 임계값과 모델별 방향/단위/불확실도 사전 정의, 최종 구조·SMILES·예측 조건·한계, Matplotlib funnel/산점도/구조 그림 생성. 원시 점수 단순 합산 금지.
5. **선택 REINVENT:** 구조 확장·novelty·scaffold 다양성·재평가. 성공 결과가 없으면 선택 실험 미진행으로 명시.
6. **최종 Solar Pro4 보고서:** `SKILL.md`를 실제 결과에 맞게 갱신하고 **Solar Pro4**로만 최종 문서 생성(11pt·20쪽 이하). 새 clone/새 Solar 세션에서 ID·수·표·그림 근거 일치 확인. 본문 손수정 대신 Skill 수정.

## 다른 AI에게 주는 명령
“BRAF V600E 딥러닝 기말 프로젝트다. 이 문서와 `docs/CODEX_STAGE1_REVIEW.md`, `skill/screening-report/SKILL.md` 및 제공된 ZIP을 실제로 읽고, 469개 엄격 모델 학습셋·성과·GNINA 실행 전 실패를 구분해. 숫자·모델 점수·최종 후보를 만들어내지 마. **먼저 전체 실험 데이터의 GitHub 재현성 확보**, 그다음 GNINA 재도킹·독립 화합물 라이브러리 Virtual Screening 및 후보 선별을 실행해. 무거운 계산은 Colab 호스팅 런타임/학교 PC, 개인 16GB 노트북 설치 금지. 최종 보고서는 Solar Pro4가 Skill을 읽고 작성한다.”

**마지막 검증:** 지금까지 RF/GNN/ESOL MLP/ADMET는 실제 계산됨. **외부 후보 전체 스크리닝, GNINA 성공 재도킹, REINVENT, 최종 후보, Solar 보고서**는 아직 없음.
