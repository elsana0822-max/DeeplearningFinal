# BRAF V600E / ChEMBL 사전 조사

조사 기준일: 2026-12-02

## 확인된 사항

- 대상 질환: BRAF V600E 변이 양성 흑색종.
- Human BRAF: UniProt P15056; gene BRAF; Open Targets ENSG00000157764.
- ChEMBL 부모 표적: **CHEMBL5145**. V600E 전용 표적 ID로 해석하면 안 됨.
- RCSB PDB 7P3V: V600E 변이 BRAF X-ray 결정 구조, 공결정 리간드 5I4, 2.37 Å. GNINA에서 먼저 재도킹 검증할 구조 후보.
- 비교 연구: Schneider et al., J. Med. Chem. (2022), DOI 10.1021/acs.jmedchem.1c01354. BRAF 저해제의 추가 특성 평가 필요성을 보여 줌.

## 실제 조회와 구분하는 항목

이 환경에서 ChEMBL API 원시 데이터 다운로드는 DNS/네트워크 제약으로 실행되지 않았음. 따라서 V600E 활성 측정 레코드 수, 고유 화합물 수, GNN 학습 가능한 데이터 수, 모델 점수와 후보 구조는 **현재 확인 불가**. 위의 사실은 공개 문서/구조 메타데이터에 한정됨.

## 수집·분석 규칙

- ChEMBL activity·assay API에서 BRAF IC50 활동과 assay 변이 주석을 함께 수집.
- V600E 명시 여부, WT와 기타 변이, 불명확한 assay를 반드시 구분.
- 실험형태, 관계 기호 =, nM 단위, 표적 confidence, SMILES, 데이터 유효성 등을 확인.
- 이후 화학 구조·assay 유형·중복 검토가 끝나야 GNN 학습용 최종 테이블로 인정.
- 근거 없는 숫자/예측값/수율/임상 효과를 임의로 기입하지 않음.

## 주요 근거 링크

- https://pubchem.ncbi.nlm.nih.gov/protein/P15056
- https://www.uniprot.org/uniprotkb/P15056/entry
- https://www.rcsb.org/structure/7P3V
- https://chembl.gitbook.io/chembl-interface-documentation/frequently-asked-questions/target-questions
- https://chembl.gitbook.io/chembl-interface-documentation/web-services/chembl-data-web-services
- https://doi.org/10.1021/acs.jmedchem.1c01354
