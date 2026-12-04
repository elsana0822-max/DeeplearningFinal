# DeeplearningFinal — GPU 없이 끝낸 작업 / 다음 AI 인수인계 (2026-12-04)

> **중요**: 이 문서는 GitHub 실험 원본을 복원하고 추가 CPU 작업을 실제 실행한 상태만 기록한다. 모델 예측값은 실험으로 측정한 약효/용해도가 아니고, 도킹 대상은 신약 후보로 확정된 물질이 아니다.

- **Repository:** https://github.com/elsana0822-max/DeeplearningFinal
- **질병·타겟:** BRAF V600E 변이 양성 흑색종; PDB 7P3V chain B, 공결정 리간드 5I4
- **사용자 환경:** RAM 16 GB 노트북. 무거운 도커/GNINA/REINVENT/PyTorch 환경은 개인 노트북에 설치하지 않는 설계. 기존 CPU 계산은 GitHub Actions, GPU 도킹 등은 Colab 또는 학교 PC.
- **최종 제출:** `experiment/` 실제 데이터, `skill/screening-report/SKILL.md` 재현 프롬프트, `report/` Solar Pro4가 작성하는 DOCX/PDF, 본문 11pt/20쪽 이내.

## 1. 기존 학습 데이터와 실험 원본 복원 — 완료

`experiment/original_run_zips/`의 Codex·RF·GNN·MLP·ADMET·GNINA **실제 실행 원본 ZIP 6개**를 커밋함. `ARTIFACT_MANIFEST.csv` SHA256, `scripts/restore_and_verify.py`, `scripts/verify_all.py`를 이용해 **원본 파일 82개 복원, 114개 무결성 검사 통과**. 새로운 clone 시 원본 ZIP과 코드를 불러 복원 가능.

- BRAF ChEMBL37 활성 25,898건, IC50 11,017건 → 엄격 V600E 499건/472 구조 → assay 간 1 log 이상 불일치한 구조 3개 제외 → 469 개발용 화합물, 188 scaffold; 분할 403/21/45.
- RF 비교 모델 (비딥러닝): 테스트 MAE 0.831796 pIC50.
- GNN (2-layer GCNConv): 동일한 45개 테스트 MAE 0.840512 pIC50.
- ESOL 기반 MLP: ESOL 테스트 MAE 0.872921 logS, BRAF 469 화합물의 용해도는 **예측값**.
- ADMET-AI v2.0.1: 개발용 469개에 104 속성 생성, 결측값 0.
- GNINA v1.3.3: `7P3V`·`5I4` **기준 리간드 재도킹만 성공**, top-1 RMSD 0.407596 Å (프로젝트 목표 2 Å), rank 1 affinity −12.48 kcal/mol. 독립 화합물 도킹과는 전혀 다름.

## 2. 데이터 전처리와 신규 스크리닝 입력 — 완료

**주의:** Codex 엄격 469개는 기존에 BRAF를 대상으로 측정한 학습용 데이터이고, 아래 1,200개는 새로 모델을 적용할 독립 라이브러리다. 같은 집합으로 취급하면 데이터 누수·후보 발굴 오해가 생김.

- RDKit 과거 BRAF 측정 화합물 시범 분석: 전체 25,898 record → 8,733 유효 고유 single-fragment 구조 → 학습 구조 제외·Ro5≤1·고리 scaffold 조건 후 6,513개 → scaffold당 최대 2개로 3,365개/2,616 scaffold. **기존 BRAF 측정물질이라 신약 발굴로 계산하지 않음.**
- 독립 라이브러리: ChEMBL **일반 molecule API 첫 고정 offset 6개 ×500**, 실제 **3,000개**를 조회. 기존 ChEMBL37 BRAF 측정 물질 **8,864개 ID** 및 **8,731개 canonical structure**와 겹치는 경우 제외. RDKit 유효 single organic, Ro5 위반수≤1, Murcko scaffold 존재, scaffold당 최대 2, 상한 1,200.
- 실제 결과: **2,541개** 물성·구조 기본 규칙 통과, **1,200개 구조 / 912 scaffold**를 최종 *스크리닝 입력*으로 선택.
- **한계:** ChEMBL 290여만개 전체를 스크리닝한 게 아니라 API 초기 offset 3,000개만 고정적으로 조사한 편향 있는 표본이다. 신규라고 해도 화학적으로 신물질이거나 BRAF 저해제임을 뜻하지 않는다.
- 파일: `experiment/screening/independent_chembl/candidate_library.csv`, `library_manifest.json`, `library_funnel.png`.

## 3. 독립 1,200개 실제 모델 예측 — 완료

GitHub-hosted CPU에서 기존 469개 엄격 데이터로 학습한 모델 체크포인트를 로딩해 학습 데이터를 **다시 학습시키지 않고** 신규 1,200 SMILES에 적용.

- `experiment/screening/independent_chembl/predictions/candidate_GNN_MLP_predictions.csv`에 GNN 예측 pIC50, MLP 예측 logS, RDKit 구조, 각 물질과 개발 469개의 최대 Morgan similarity 및 scaffold 겹침 여부 보존.
- GNN 예측 pIC50 범위 7.2751–10.7897; MLP 예측 logS −7.7539–0.3314. ESOL 학습 범위에서 분자량이 벗어나는 신규 97개와 겹치는 strict scaffold 3개 표시.
- **높은 pIC50는 실제 활성이 아니라 불확실한 모델의 예측값이다.** 원본 V600E GNN의 held-out MAE 0.84 pIC50와 강한 도메인 이동을 반드시 같이 설명.
- ADMET-AI v2.0.1 원격 CPU 1,200개 ×104 특성 예측 정상 완료, 결측값 0. 파일: `experiment/screening/independent_chembl/predictions/admet_ai/independent_1200_with_activity_solubility_ADMET.csv`, `admet_candidate_manifest.json`.
- ADMET score는 endpoint마다 높고 낮음의 의미, 단위, percentiles가 다름. **미검증 단순 합산/임의 cutoff 금지.**

## 4. GNINA 시험 입력 — 선정 완료, 후보 도킹은 아직 미실시

`experiment/screening/independent_chembl/gnina_pilot/`에 20개 SMILES, 선정근거 CSV 및 RDKit 2D 구조 그림을 저장함.

- 전체 1,200에서 strict scaffold 미중복, Morgan similarity ≤0.6 등 기준으로 1,197개·910개 scaffold가 자격을 만족.
- 그중 **각각 다른 scaffold 20개**: GNN 예측 상위 12개, 용해도 예측 상위 4개, 무작위 구조 다양성 대조군 4개. seed 42.
- 이 20개는 **GNINA 후속 시험 입력**이고 최종 후보 20개가 아니다. 기존 기준 리간드 5I4의 성공 재도킹은 후보 화합물 20개의 결합을 증명하지 않는다.
- `src/assemble_pilot_evidence.py` 및 Actions로 20개에 대한 실제 GNN·MLP·ADMET scorecard를 추가 연결할 수 있으며, 별도 실행 결과 매니페스트를 확인할 것.

## 5. 다음에 꼭 해야 할 일

1. **GPU 또는 학교 PC에서 20개 구조 GNINA 실제 후보 도킹**: 7P3V BRAF V600E chain B/5I4 pocket, 성공한 재도킹 환경을 재사용. 리간드의 양성자화/3D 생성과 구조 품질, score/pose/실패 ID를 각각 기록. GNINA target-specific 결과 없으면 최종 도킹 우열 결론 불가.
2. 모델 도메인 이동·GNN 성능 한계 분석 및 **모델별 평가 기준 정의**. ADMET endpoint별 의미/임계값을 출처로 확인하고 임의 합산 금지. 실제 계산된 최종 후보/구조/선별 감소 흐름 생성.
3. 필요하면 **REINVENT**로 추가 구조 생성 → 유효성/유사도/novelty/동일 파이프라인 재평가. 선택 사항, 가산점을 노리되 성공하지 않았으면 결과를 발명하지 말 것.
4. Matplotlib/ RDKit 시각화를 사용해 짧은 보고서 구성. `src/render_verified_figures.py`, `experiment/figures/`의 4개 검증된 그림 및 `FIGURE_PROVENANCE.csv` 활용.
5. 완료한 실험의 CSV/SMILES/그림/SDF/모델 버전을 복원·검산한 후 **Solar Pro4로만** `skill/screening-report/SKILL.md`를 읽게 해 최종 DOCX/PDF 생성. 보고서 어색하면 Skill 규칙 수정→새 Solar 세션에서 재생성, 본문 직접 편집 금지.

## 6. 교수가 재현할 때

```bash
python -m pip install rdkit pandas numpy scikit-learn matplotlib requests
python scripts/restore_and_verify.py
python scripts/verify_all.py
```

- GitHub Actions는 `build_independent_library.yml`(실데이터/필터), `infer_independent_candidates.yml`(GNN/MLP 실제 예측), `admet_independent_candidates.yml`(ADMET-AI), `select_gnina_pilot.yml`(20개 구조), `assemble_pilot_scorecard.yml`(20개 개별 근거를 합치기)로 구분. GitHub에서 모델별 결과의 매니페스트·실패 기록을 확인.
- 최초 API 오류 HTTP 500과 첫 복원 오류는 로그/실패 파일로 기록되어 있고 수정 후 성공한 실행만 보고서의 최종 수치로 사용.
- **이 문서는 최종 보고서가 아님.** 실험 성공의 범위와 한계를 과장하지 않는다.
### 최신 추가: 도킹 전 20개 예측 결과표 완성 (2026-12-04)

GitHub Actions가 독립 후보 20개에 기존 GNN·MLP 및 신규 ADMET-AI v2.0.1에서 실제 계산한 **13개 대표 ADMET/물성 출력**을 ID·SMILES로 정확하게 결합했어. `experiment/screening/independent_chembl/gnina_pilot/pilot_20_pre_docking_multimodel_scorecard.csv`, `pilot_20_scorecard_manifest.json`, `pilot_20_pre_docking_model_scatter.png`를 저장함. 결측값을 임의로 대체하지 않았고 20개는 모두 서로 다른 scaffold. **GNINA 후보 도킹과 최종 신약 후보 선정은 아직 진행하지 않았다.**
