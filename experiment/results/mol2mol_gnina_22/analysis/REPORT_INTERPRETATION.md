# Same-run seed comparisons
Source: integrated_20_analogue_scorecard.csv. Delta = analogue minus own seed; negative affinity delta and positive CNN pose delta are favorable numerical directions. Never reverse sign in captions.
- M2M_CHEMBL7312_0001: retains cyclopentanecarboxylate and amino alcohol chain (아미노 알코올, not an amino acid); replaces tert-butyl N-substituent with a methyl-bearing side chain containing an ether-linked triazole. Affinity delta -0.44050, CNN pose +0.02606, pIC50 -0.88996, logS +0.22354; hERG decreases but AMES/DILI/ClinTox increase.
- M2M_CHEMBL266979_0002: retains cyclopentanone and hydroxyl groups; terminal methyl ester becomes carboxylic acid and side-chain double bond shifts one position toward ring. Affinity delta -0.09568, CNN pose +0.05967, pIC50 -0.04211, logS -0.10121; four toxicity scores decrease, BRENK increases to 2.
- M2M_CHEMBL7312_0010: retains tert-butyl amino alcohol ester chain (아미노 알코올 에스터); replaces cyclopentane with nonaromatic seven-membered carbocycle bearing two C=C bonds and a separate furan substituent (c2ccco2), linked by a single bond; not a fused benzofuran or benzene ring. Affinity delta -1.53378, CNN pose +0.03832, pIC50 -1.00332, logS -1.50541; hERG rises to 0.71717.
동일 실행의 성공 유사체 전체 19행에서 자기 seed 대조의 rank1 점수 차이를 계산하면 affinity 개선 최대는 0010(-1.53378 kcal/mol), CNN pose 상승 최대는 0002(+0.05967)이다. 근거: ../final_original/candidate_results.csv의 유사체·동일 실행 대조 행. 세 동시 개선 사례에만 범위를 한정한 결과가 아니다.
These are connectivity observations from stored SMILES and numerical comparisons, not causal SAR. Verify drawings and CSV before writing. Three docking improvements and four joint GNN/logS improvements have zero overlap. M2M_CHEMBL7312_0011은 구조 준비 실패, 0008은 rank1 affinity +6.64231 kcal/mol로 pose 2의 최소 affinity -7.57984와 구별된다. pose 2의 affinity가 더 음수라는 의미이며 전체 포즈 평가에서 더 우수하다는 판단과는 별개이다.


## 보고용 범위·ID·실패 원인 대조
- 20개 생성 유사체(연결성18) + seed 대조2 = 22개 입력; 성공19 유사체(연결성17) + 2 대조 = 21개 성공, 총105 poses. 생성 수와 도킹 성공 수는 별개다.
- 20개 생성 유사체 전체에서 GNN pIC50 상승 9행, MLP logS 상승 6행, 동시 상승 4행(CSV delta 열 기준). GNN pIC50 및 MLP logS 동시 상승 4행: `summary.json`의 prior_GNN_and_logS_both_higher.ids를 그대로 사용한다. M2M_CHEMBL266979_0004, M2M_CHEMBL7312_0006, M2M_CHEMBL7312_0015, M2M_CHEMBL7312_0016 (연결성3). 도킹 두 방향 동시 개선3행과 교집합0. 0004는 CHEMBL266979를 seed로 생성한 유사체이다. integrated_20_analogue_scorecard.csv에서 이 4행의 ΔGNN pIC50는 0.031905–0.095561, ΔlogS는 0.232213–0.957675이다. 0015/0016은 동일 연결성·동일 예측값이다. GNN test MAE 0.8405는 held-out test에서 관찰된 평균 절대오차의 참고 규모여서 소폭의 예측값 상승을 실제 활성 향상으로 단정할 수 없으며, MAE를 개별 분자 신뢰구간이나 유의성 기준으로 사용하지 않는다.
- M2M_CHEMBL7312_0011: 원래 입체표기 보존 상태에서 여섯 차례 ETKDGv3 임베딩 실패. `../final_original/preparation/` 기록과 docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md 참조. candidate_results.csv의 일반 오류 문구는 MMFF/UFF도 가능성으로 포함하지만 실제 실패 로그를 우선한다. 도킹 미실행·점수 공란, 화학적 불가능성 입증 아님.
- `../final_original/candidate_results.csv`의 실제 unassigned_stereocenter_count: 성공 유사체 19개 중 0개인 행 8개, 1개 5행, 2개 5행, 4개 1행. seed 대조 각 1개, 실패 행은 공란. 모든 유사체에 미지정 중심이 있다는 일반화는 틀리다. 미지정 중심이 없는 행도 모든 가능한 입체·양성자화·호변이성질체를 검증했다는 뜻은 아니다.
- 세 유사체의 명칭·고리 수·융합 여부·작용기·변경 위치는 실제 구조 비교 그림과 연결성 SMILES를 대조해 서술한다. 각 유사체마다 구조 변화와 지표 상충을 한 문단에 묶고, 수치의 전체 재나열보다 의미를 설명한다.

## 후속 평가 핵심 비교 — 서로 다른 분모와 지표

| 비교 기준 | 전체/성공 분모 | 자기 출발 구조보다 유리한 방향의 행 |
|---|---:|---:|
| GNN 예측 pIC50 상승 | 생성20 | 9 |
| MLP 예측 logS 상승 | 생성20 | 6 |
| 위 두 예측값 동시 상승 | 생성20 | 4 (연결성3) |
| rank1 affinity가 더 음수 | 도킹 성공19 | 8 |
| rank1 CNN pose 상승 | 도킹 성공19 | 3 |
| 위 두 도킹 지표 동시 유리 | 도킹 성공19 | 3 |
| 두 동시 개선 집합의 교집합 | ID 대조 | 0 |

근거: integrated_20_analogue_scorecard.csv의 delta_predicted_GNN_pIC50, delta_predicted_logS 및 summary.json. 네 동시 상승 행 ΔpIC50 0.031905–0.095561, ΔlogS 0.232213–0.957675. MAE 0.8405는 test45 전체의 평균 절대오차이지 개별 차이의 통계적 유의성 기준/신뢰구간이 아니다. 0010의 퓨란은 독립된 5원자 방향족 고리로 7원자 비방향족 탄소 고리와 단일결합으로 연결된다. 부정형 명칭을 반복할 필요가 없다. 0010의 hERG뿐 아니라 AMES·DILI·ClinTox도 자기 seed보다 양성 예측점수가 높다.

## 구조 명칭의 검산 근거
0001과 0010은 아미노 알코올(amine + alcohol) 측쇄를 유지한다. 아미노산 구조라는 명칭은 부정확하다. 0001의 새 N-치환 측쇄에는 메틸기와 에터로 연결된 트리아졸이 있다. 원본 SMILES/구조 비교 그림을 통해 에터 연결 및 유지 골격을 확인하고, 변경 구조와 실제 지표의 상충을 함께 해석한다.

- 실제 후속 도킹 비교 분모는 성공한 **19행(17개 연결성)**이며, 생성 전체 20행(18개 연결성)과 다르다. ADMET-AI 양성 예측점수의 감소 방향은 AMES·hERG·DILI·ClinTox 각각에 대해 서술하며 전체 ADMET 출력의 일률적인 개선으로 확대하지 않는다.

- 0001의 예측 logS는 증가(+0.22354), 0002와 0010은 감소한다. 세 유사체에서 pIC50은 모두 감소했지만 용해도까지 모두 감소했다고 일반화할 수 없다. 0010은 hERG뿐 아니라 AMES·DILI·ClinTox도 양성 예측점수가 증가했다(세 유사체 변화량 원본 CSV). 동시 예측 상승 4행의 범위와 0015/0016의 동일 연결성·동일 예측값은 위 집계를 유지한다.

- 구조 및 비교 자료의 대응: 0001·0010은 CHEMBL7312 유래, 0002는 CHEMBL266979 유래이다(원본 scorecard seed_chembl_id). 각각 자신의 seed_comparison 그림만 해당 구조 비교에 사용한다. 세 사례 공동 수치·상충은 three_analogue_comparisons.csv 및 mol2mol_rank1_docking_deltas / mol2mol_three_docking_improved_tradeoffs 그림으로 설명한다. 0008의 rank1/최소 affinity 예외는 후속 도킹 비교 표가 근거이다. 0011의 원래 입체표기 보존 ETKDGv3 6회 실패 및 성공 유사체 19행의 입체중심 분포는 별도 집계에서 자동 추출한다.
