# BRAF strict 데이터 계보 및 해석 근거

원본: filter_counts.csv, audit_summary.json, ../results/strict_v600e_rf/rf_baseline_metrics.json. 모델 입력은 화합물의 분자 구조 또는 fingerprint와 변이 주석을 검토한 실측 활성 기록이며 유전체 서열·유전자 발현 자료를 학습한 연구가 아니다. 이 파일은 보고용 해석 색인이지 신규 실험이 아니다.

- BRAF parent 25,898 활성 행에서 IC50 11,017행을 선택했다. 인간 표적의 binding assay(B), direct single target confidence 9, single-protein format, 정확한 등호(=), 인정 단위·양의 유한 농도·standard flag 1, validity comment 없음, ChEMBL potential duplicate 제외, ID/SMILES 존재 및 RDKit 단일 조각 유효성, 변이 정보 일치와 structured V600E 근거를 적용했다. 서로 다른 측정 endpoint·변이·불확정 농도·비특이 표적·중복을 혼합하지 않기 위한 기준이며, assay 간 조건 차이를 완전히 제거하지는 않는다. 세부 단계별 수는 filter_counts.csv 참조.
- 결과: 499 활성 행, 472 고유 구조, 74 assay, 57 문헌. 같은 assay·구조·변이 내 반복 측정 pIC50의 중앙값 집계 490그룹(원본 v600e_assay_level_preliminary.csv의 pIC50_median; agonist/antagonist 분류나 약리학적 중재가 아님); RF 전처리(src/strict_v600e_rf_baseline.py)에서 assay별 중앙값 간 범위가 1 log 초과인 3개 구조 제외 후 남은 구조별 assay 중앙값들의 중앙값 사용 → 최종 469 고유 구조 / 188 Murcko scaffold. RF·GCN 공통 scaffold 분할 train 403 / validation 21 / held-out test 45. 469 전체를 가중치 학습에 사용한 것이 아니다. 최초 472의 비어 있지 않은 골격 189와 최종 188을 혼합하지 않는다.
- 데이터 계보의 비교: 초기 완화 V600E 필터 3,528행/2,755개 화합물은 예비 자료이며 strict 학습 자료가 아니다(docs/START_HERE_2026-12-02.md). 과거 BRAF 측정 화합물의 후향적 RDKit 시범군은 3,365개 구조/2,616 scaffold로 저장 BRAF 제외 스냅샷과 비중복인 독립 스크리닝 대상 1,200개와 별개이다(experiment/screening/README.md). Strict 499행 중 343행의 assay 설명에 unknown origin 표기가 남아 있어 동일 변이 표적 근거가 assay 조건의 완전한 동질성을 보장하지 않는다(docs/CODEX_STAGE1_REVIEW.md). 본문에서 각 집합의 목적·단위·한계를 간단히 구별한다.
- 모델 성능 비교: 같은 45개 held-out 구조에서 RF가 GCN보다 MAE·RMSE·R² 모두 양호했다. 적은 개발 표본·assay 이질성은 가능한 한계이지 두 모델 성능 차이의 입증된 원인이 아니다. 독립 ChEMBL 1,200개는 본 연구에서 실측 BRAF 활성값을 부여하지 않은 별도 스크리닝 대상으로, 저장된 제외 스냅샷과 비중복이라는 사실만 확인되었으며 전 세계 미측정 여부는 미확인이다. 이 집합은 held-out test45와 다르다. GCN은 BRAF pIC50 예측을 학습했고 이를 탐색적 우선순위화에 활용했다. 낮은 유사도에서의 정확성은 별도 검증 대상이다.

## 핵심 데이터 품질 근거 (본문 설명에 반드시 포함)

- 서로 다른 endpoint·농도 표기·표적·변이와 중복 측정을 섞지 않기 위해 엄격한 기준을 적용했다. 표적과 측정 조건의 완전한 동질성을 보장하지는 않는다(499행 중 assay 설명에 unknown origin 표기 343행).
- Strict 자료 499행은 74개 고유 assay 및 57개 고유 문헌에서 얻어진 472개 구조의 활성 기록이다(audit_summary.json: v600e_assays, v600e_documents). 서로 다른 assay 및 문헌의 수는 측정 조건 이질성의 배경이다. 두 단계의 중앙값 집계: 499행 → 동일 assay·구조·변이 내 pIC50 중앙값 490그룹 / 472구조 → 구조별 assay 중앙값의 범위가 1 log를 초과하는 3구조 제외 → 남은 각 구조에서 assay 중앙값들의 중앙값을 대표 pIC50로 사용 → 469구조/188골격. 단순히 모든 측정행을 한번에 합산한 중앙값이 아니다. 최종 469는 개발 풀이고 RF·GCN의 학습 분할은 403개, validation21, test45이다.

- 예비 자료와 시범군은 독립 후보의 신규 발굴 주장과 연결되는 연구 설계의 배경이다. 데이터 절에 각각의 규모와 목적을 간결하게 포함한다. 실험 집계와 처리 조건은 프로젝트 원본 [16]으로 연결하며 일반 모델·필터 원전 자체가 이 프로젝트의 집계 수치를 제공한 것은 아니다.
