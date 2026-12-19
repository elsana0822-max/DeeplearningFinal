# Verified structure interpretation (2026-12-18)
Derived from structure_details.json and balanced_followup_shortlist.csv; not new experimental measurements. Recheck against these sources after any data change.
- CHEMBL7312: cyclopentane, exocyclic carboxylic ester (ring–C(=O)–O–CH2–CH(OH)–CH2–NH–tert-butyl), secondary alcohol and secondary amine. No ketone, methyl ester or separate ether. One unspecified tetrahedral stereocenter.
- CHEMBL266979 — 확인된 구조: cyclopentanone(고리 안의 ketone 탄소), 고리의 이차 알코올, 서로 다른 두 측쇄(한쪽은 E형 C=C와 삼차 알코올, 다른 쪽은 Z형 C=C와 말단 methyl ester), 총 두 C=C. 두 측쇄가 붙은 고리 탄소는 서로 인접한다(고리 폐합 16–10). 지정 사면체 중심 3개(R/R/R), 미지정 1개(측쇄의 삼차 알코올 탄소). 이중결합 두 개는 각각 E(8=9) 및 Z(19=20).

### CHEMBL266979 말단 메틸 에스터 측쇄 — 위치별 검산 사실

원본 `structure_details.json`의 실제 원자 index 경로: 16(고리)–17–18–19=20–21–22–23(=24)–25–26.
`고리–CH2–CH2–CH=CH–CH2–CH2–C(=O)–O–CH3`

| 구간 | 원자 index | 메틸렌(CH2) 수 |
|---|---|---:|
| 고리 탄소에서 Z 이중결합 직전 | 17, 18 | 2 |
| Z 이중결합에서 에스터 카보닐 직전 | 21, 22 | 2 |
| 고리 탄소에서 에스터 카보닐까지 전체 | 17, 18, 21, 22 | **4** |

이중결합의 두 CH와 말단 O–CH3는 CH2가 아니다. 다른 측쇄에는 E형 이중결합과 삼차 알코올이 존재한다. 전체 구간의 메틸렌 4개와 Z 이중결합 이후 메틸렌 2개는 서로 다른 구간의 실제 집계다.

- Read structure_descriptors.csv for formula, HBD/HBA and stereochemistry; read shortlist CSV for MW, logP, Ro5, GNN pIC50, MLP logS, AMES, hERG, DILI, ClinTox, QED, PAINS, BRENK, rank1 affinity, CNN pose and CNNaffinity. Include all in compact comparison (CNNaffinity optional). Compare both 2D drawings with prose. No causal SAR or measured toxicity claims.
- Sensitivity: use cutoff_sensitivity.csv in parent folder. Strict/basic/relaxed 조건에서 각각 1/2/3개 통과한다. CHEMBL266979는 세 조건 모두 통과하고 CHEMBL7312는 기본·완화에서만 통과한다. 따라서 후보별 임계값 민감도가 다르다.

- 후보의 역할과 방향: CHEMBL7312의 QED 0.7179는 CHEMBL266979의 0.3981보다 **높고**, AMES·hERG·DILI·ClinTox 예측 점수는 각각 더 낮다. CHEMBL7312는 물성·ADMET·구조 경고의 상대적 균형을 고려한 우선 검토 후보, CHEMBL266979는 CHEMBL7312보다 rank1 affinity가 더 음수(수치상 낮음)이고 CNN pose 점수는 더 높으며, 기하학적 포켓 접촉도 상대적으로 유리한 구조 기반 대안이다. QED는 독성 분류점수가 아닌 약물유사성 지표이다. 266979의 네 독성 양성 예측점수는 7312보다 높지만 QED는 낮다. 두 방향을 하나의 비교 문장으로 묶어 모두 높다고 해석하면 안 된다. 높은 QED는 실측 안전성이나 약효를 증명하지 않는다. 정확한 수치와 방향은 balanced_followup_shortlist.csv를 비교한다. 결론에서도 두 역할을 구별한다.

## 구조와 접촉 설명의 정확한 단위
- CHEMBL7312의 에스터 산소에서 아민까지는 O–CH2–CH(OH)–CH2–NH 순서이다. CH(OH)는 메틴기(수소 1개)이고 양옆 CH2는 메틸렌이다. 아민은 질소에 연결된 작용기이지 메틸렌 자체가 아니다. CHEMBL266979의 원자 23은 에스터 카보닐 탄소, 24는 이중결합 산소(C23=O24)이다. 본문에 번호를 나열할 필요는 없다.
- `../gnina_top1_contact_geometry.csv`의 4 Å 접촉 잔기는 각 후보 rank-1 포즈와 수용체 단백질 사이의 heavy-atom 거리 기준이다. 후보와 5I4 사이의 거리가 아니다. 후보–단백질 접촉 집합과 5I4–단백질 접촉 집합의 교집합은 각각 9, 14개(후보의 전체 접촉 11, 15개)이다.

- CHEMBL7312에는 탄소–탄소 이중결합(C=C)이 없으나 에스터의 카보닐 C=O 이중결합은 존재한다. 모든 이중결합이 없다는 서술은 부정확하다. 전체 SMILES는 자동 원본 표에 두고 본문은 결합 경로·작용기·입체화학 및 선정 근거를 해석한다.
