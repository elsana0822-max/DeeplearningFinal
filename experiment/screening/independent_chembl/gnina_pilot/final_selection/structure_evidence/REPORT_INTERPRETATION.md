# Verified structure interpretation (2026-12-18)
Derived from structure_details.json and balanced_followup_shortlist.csv; not new experimental measurements. Recheck against these sources after any data change.
- CHEMBL7312: cyclopentane, exocyclic carboxylic ester (ring–C(=O)–O–CH2–CH(OH)–CH2–NH–tert-butyl), secondary alcohol and secondary amine. No ketone, methyl ester or separate ether. One unspecified tetrahedral stereocenter.
- CHEMBL266979 — 확인된 구조: cyclopentanone(고리 안의 ketone 탄소), 고리의 이차 알코올, 한 측쇄의 삼차 알코올, 말단 methyl ester, 총 두 C=C. 두 측쇄가 붙은 고리 탄소는 서로 인접한다(고리 폐합 16–10). 지정 사면체 중심 3개(R/R/R), 미지정 1개(측쇄의 삼차 알코올 탄소). 이중결합 두 개는 각각 E(8=9) 및 Z(19=20).

### CHEMBL266979 말단 메틸 에스터 측쇄 — 위치별 검산 사실

원본 `structure_details.json`의 실제 원자 index 경로: 16(고리)–17–18–19=20–21–22–23(=24)–25–26.
`고리–CH2–CH2–CH=CH–CH2–CH2–C(=O)–O–CH3`

| 구간 | 원자 index | 메틸렌(CH2) 수 |
|---|---|---:|
| 고리 탄소에서 Z 이중결합 직전 | 17, 18 | 2 |
| Z 이중결합에서 에스터 카보닐 직전 | 21, 22 | 2 |
| 고리 탄소에서 에스터 카보닐까지 전체 | 17, 18, 21, 22 | **4** |

이중결합의 두 CH와 말단 O–CH3는 CH2가 아니다. 다른 측쇄에는 E형 이중결합과 삼차 알코올이 존재한다. **전체 구간과 이중결합 이후 구간을 혼동하지 않는다.** 구조 서술은 이 위치별 사실을 토대로 작성한다. 자동 삽입하는 원본 SMILES/2D 구조를 본문에 반복 전사할 필요는 없다. 전체 탄소 수를 다시 계산하거나 불필요하게 세분화하지 말고, 두 이중결합의 E/Z와 위치·작용기의 연결 관계를 정확히 표현한다.

- Read structure_descriptors.csv for formula, HBD/HBA and stereochemistry; read shortlist CSV for MW, logP, Ro5, GNN pIC50, MLP logS, AMES, hERG, DILI, ClinTox, QED, PAINS, BRENK, rank1 affinity, CNN pose and CNNaffinity. Include all in compact comparison (CNNaffinity optional). Compare both 2D drawings with prose. No causal SAR or measured toxicity claims.
- Sensitivity: use cutoff_sensitivity.csv in parent folder. Report strict/basic/relaxed counts and candidate-specific passes.

- 후보의 역할과 방향: CHEMBL7312의 QED 0.7179는 CHEMBL266979의 0.3981보다 **높고**, AMES·hERG·DILI·ClinTox 예측 점수는 각각 더 낮다. CHEMBL7312는 물성·ADMET·구조 경고의 상대적 균형을 고려한 우선 검토 후보, CHEMBL266979는 affinity/CNN pose 및 기하학적 포켓 접촉이 상대적으로 유리한 구조 기반 대안이다. QED가 높다는 사실은 실측 안전성이나 약효를 증명하지 않는다. 정확한 수치와 방향은 balanced_followup_shortlist.csv를 비교한다. 결론에서도 두 역할을 구별한다.
