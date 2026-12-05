# 보고서 근거: 최종 선별 후보 2개 직접 입력 → REINVENT4 Mol2Mol 유사체 생성

**실제 실행·검산된 추가 실험:** `experiment/results/reinvent4_lead_mol2mol/mol2mol_generation_manifest.json`의 `status=ACTUAL_REINVENT4_MOL2MOL_TWO_SELECTED_LEADS_GENERATION_ONLY`.

## 이 실험의 과제상 의미

교수님 공지의 REINVENT 목적은 기존 ChEMBL 리스트 밖 분자 구조 생성뿐 아니라 **virtual screening을 통해 선별한 구조를 출발점으로 다양한 구조를 만들어 추가 화학 공간을 탐색하는 것**이다. 기존 REINVENT4 비조건부 사전학습 RNN 생성 74개와 BRAF train-only 전이학습 RNN 생성 58개(두 집합 합계 132개)는 **최종 선정한 두 화합물을 직접 seed로 사용한 결과가 아니었다**.

이를 보완하기 위해 공식 REINVENT4 v4.8의 **입력 SMILES 조건부 Mol2Mol 모델**에 실제 우선 검토 후보 **CHEMBL7312와 CHEMBL266979**의 구조를 각각 입력하는 추가 실험을 수행했다. Mol2Mol은 일반 RNN prior sampling과 다른 **seed-to-analogue 조건부 생성 작업**이다. 공식 문서: https://github.com/MolecularAI/REINVENT4/blob/main/contrib/reinvent-doc/tutorials/sampling.md

## 실제 모델·시드·수치

| 파라미터 | 실제 수행 내용 |
|---|---|
| 실제 seed 화합물 | `CHEMBL7312`, `CHEMBL266979`; 기존 final 20 scorecard의 canonical SMILES와 ID 연결 |
| 모델 | **공식 REINVENT4 Mol2Mol prior**, v4.8 code commit `80a8d21aefd9c0d3ec806377522effb30cfca12a` |
| pretrained checkpoint | Zenodo 기록 **20701824**, `pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior` |
| 체크포인트 SHA256 | `3bdf03adb4e77f21a1d344adcb8b2e18f06004cf9b9f276e412c5a7c4468ea31` |
| 모드·장비 | `sampling`, CPU hosted GitHub Actions, seed42, `sample_strategy=multinomial`, temperature 1.0, `randomize_smiles=true` |
| 요청 | seed당 48개, 총 96개 |
| 실제 생성 결과 | **80개** (중복 제거 및 모델 unique 처리 후) |
| 필터 통과 | **20개 신규 유사체**, **14개 Murcko scaffold** |
| seed별 | CHEMBL7312에서 **13개**, CHEMBL266979에서 **7개** |

**후처리(실제 코드 `src/reinvent4_mol2mol_lead_cpu.py`):** RDKit 단일 유효 구조, strict BRAF 469·기존 독립 ChEMBL 1200·이전 REINVENT prior 생성74·BRAF TL 생성58·seed 2개와의 정확한 canonical SMILES 중복 제외; Lipinski Ro5 위반 최대1; 비어있지 않은 Bemis–Murcko scaffold; 원래 자기 seed 대비 Morgan radius2/2048bits Tanimoto **0.35 이상 1.0 미만**, 같은 scaffold에서 최대 2개. 실제 80개 중 12개는 유사도 창 밖, 48개는 scaffold 할당량 초과로 제외되어 20개가 남았다.

## REINVENT 전체 생성 결과와 혼동하지 않기

- prior de-novo 생성 **74개**, BRAF 활성 데이터 train-only TL 생성 **58개**, 최종 두 seed Mol2Mol 생성 **20개**. 서로 다른 입력·생성 작업이며 재현 파일과 ChEMBL ID의 연결을 보존한다.
- `lead_seeded_analogue_candidates.csv`는 **선별 구조에 직접 연결된 유사체 20개**임을 보여주는 원본 증거다. 이 단계만으로 ‘20개 신약 후보의 약효/안전성 검증’을 주장하지 않는다.
- 모델 점수, ADMET, 신규 GNINA 도킹이 뒤따르지 않았다면 **구조 탐색 확장 실험 성공까지만** 보고한다. 실제로 후속 결과가 생성되었다면 `experiment/results/reinvent4_lead_mol2mol/generated_prediction_manifest.json`, `generated_ADMET_manifest.json`을 열어 확인하고, 각 수치를 “계산상 예측”으로만 서술한다.

## 보고서에 활용할 서술 예시

> ChEMBL 기반 virtual screening으로 우선 검토한 CHEMBL7312와 CHEMBL266979의 canonical SMILES를 직접 입력으로 사용하여, REINVENT4 Mol2Mol 사전학습 모델에서 유사체를 생성함으로써 **선정 구조 중심의 추가 화학 공간을 탐색**하였다. 공식 모델 가중치의 해시를 확인하고 각 화합물당 48개의 출력을 요청한 결과 총 80개의 구조가 생성되었다. 단일 유효 구조, 기존 학습·스크리닝·생성 화합물과의 중복 배제, Lipinski Ro5, 원래 구조와의 Morgan 유사도(0.35 이상), scaffold당 최대 2개 조건을 적용하여 **CHEMBL7312 유래 13개와 CHEMBL266979 유래 7개**, 총 **20개 고유 유사체(14개 scaffold)**를 확보하였다. 이는 일반 분자 생성 74개 및 BRAF 화합물 기반 전이학습 생성 58개와 별도의 *최종 선별 후보 출발형 구조 확장 실험*이다. 유사체의 BRAF 억제 활성이나 실제 생체 안전성은 측정되지 않았으므로, 생성 성공과 약효 검증을 구분한다.

**GitHub 재현 경로:** `src/reinvent4_mol2mol_lead_cpu.py`; `.github/workflows/reinvent4_mol2mol_two_leads.yml`; `experiment/results/reinvent4_lead_mol2mol/{seed_final_two_screening_leads.smi,raw_mol2mol_lead_analogues.csv,lead_seeded_analogue_candidates.csv,mol2mol_generation_manifest.json,actual_mol2mol_sampling.toml}`. 성공 실행: https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47528908018
