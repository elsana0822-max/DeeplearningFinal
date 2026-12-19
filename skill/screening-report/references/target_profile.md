# BRAF V600E 변이 양성 흑색종 — 질병·타겟·구조 선정 근거

2026-12-07 기준 보고서 작성용 참조다. 이전12/02의 계산 전 상태는 Git 이력에 남으며, 현재는 활성 모델·스크리닝·구조 확장·도킹 결과가 저장돼 있다. 최신 완료 범위는 `docs/RESUME_STATE_2026-12-07.json`을 따른다. 이 문서는 제출 보고서 본문을 대신하지 않는다.

## 질병과 표적을 연결할 근거

대상은 **BRAF V600E 변이 양성 흑색종**이다. NCI의 흑색종 자료는 MAPK 신호 전달(BRAF–MEK–ERK 경로)를 표적으로 한 치료 연구와 BRAF V600 변이 양성 환자군을 구분하며, 야생형 BRAF 흑색종에 같은 해석을 적용하지 않는다. 보고서에서는 이 질병–표적의 연관성을 선정 배경으로 간략히 설명한다. BRAF V600E는 대표적인 BRAF 활성화 변이이며 MAPK 경로의 지속적인 활성화에 관여한다. 전체 BRAF 변이, V600 변이, V600E 변이는 서로 다른 집계 범위다. 본 프로젝트의 대상은 V600E 양성 흑색종이며 발생 빈도의 정량적 추정은 연구 범위가 아니다. 본 연구의 질병 선정은 발생률의 정량 추정에 의존하지 않는다. [11]은 NCI 흑색종 치료 자료이고 [15]는 RDKit이다. Open Targets 연관성 점수나 특정 UniProt 변이 accession은 이 프로젝트의 필수 근거가 아니며 정확한 출처와 대응이 확보된 경우에만 사용한다. 질환 치료 배경과 화합물 처리 도구의 인용은 각각 해당 서지에 연결한다. 기존 치료에서 표적의 중요성이 알려져 있다는 사실을 이번 계산 후보의 치료 효과 입증으로 바꾸지 않는다. [NCI Melanoma Treatment (PDQ)](https://www.cancer.gov/types/skin/hp/melanoma-treatment-pdq), BRAF inhibitors·MEK inhibitors 절, 확인2026-12-07.

**프로젝트 설계에 따른 선정 이유:** 변이 근거가 있는 ChEMBL 활성 자료를 검토해469개 구조의 개발 세트를 만들 수 있었고, 리간드가 결합한 실험 구조로 도킹과 기준 재도킹을 구성할 수 있었다. 따라서 분자 기반 활성 예측과 수용체 기반 구조 평가를 같은 후보에 연결할 수 있는 과제 대상으로 선택했다. 이는 본 프로젝트의 방법 선택에 대한 설명이며 모든 가능한 표적보다 최적이라는 비교 결과는 아니다.

| 항목 | 프로젝트에서 사용하는 대상 |
|---|---|
| 질병 범위 | BRAF V600E 변이 양성 흑색종 |
| 단백질 | 인간 serine/threonine-protein kinase BRAF, UniProt P15056(본문 단백질 식별 근거 [12]) |
| 활성 자료의 parent 표적 ID | CHEMBL5145 [14]. 화합물 ID가 아니며 V600E 특이적 ID도 아님 |
| 구조 | PDB7P3V, X선2.37Å, BRAF V600E와5I4의 복합체 |
| 사용 사슬·리간드 | auth chain B,5I4, auth seq ID801 |
| 구조 논문 | Schneider et al., J. Med. Chem.65 (2022),1552–1566; DOI10.1021/acs.jmedchem.1c01354 |

## 왜 7P3V chain B와 5I4를 사용했는가

RCSB는7P3V를 BRAF V600E 억제제 복합체로 기록하고2.37Å X선 구조와5I4 좌표를 제공한다. 따라서 원래 결합 위치로 탐색 포켓을 정하고 기준 리간드 재도킹을 평가할 수 있다. [RCSB7P3V](https://www.rcsb.org/structure/7P3V), [원 구조 논문](https://doi.org/10.1021/acs.jmedchem.1c01354), 확인2026-12-07.

본 프로젝트의 `experiment/source_codex37/structure_chain_audit.csv`에서 **chain B는 residue600 GLU와272개 모델링 잔기**, chain A는258개 모델링 잔기이며 residue600 좌표가 없음을 확인했다. 이 기록과5I4 위치를 근거로 chain B를 선택한 과정을 설명한다. 해상도 숫자 하나만으로 모든 포즈의 신뢰성이 보장된다고 쓰지 않는다.

기준5I4 재도킹에서 얻은 top1 RMSD0.407596Å는 프로젝트의 기존 포켓·절차 점검 근거다. 새 Mol2Mol 런에서 다시 얻은 값이나 다른 분자의 RMSD로 전용하지 않는다.7P3V의 실험 구조 상태·고정 수용체·누락 좌표 등은 도킹 모델의 제한이다.3IDP를 wild-type 대조구조로 부르지 않는다.

## 확인할 원본과 해석 경계

- `experiment/source_codex37/structure_audit.json`, `structure_chain_audit.csv`, `structure_sequence_differences.csv`: PDB·사슬·변이 근거. clone 직후 일부 원본이 없으면 `python scripts/restore_and_verify.py`로 원본 ZIP에서 복원한다.
- `experiment/source_codex37/assay_variant_audit.csv`, `audit_summary.json`: 일반 BRAF parent ID에서 V600E 근거를 검토한 과정. 일반 BRAF assay 전체나 세포 증식 값을 순수 V600E 효소 IC50로 취급하지 않는다.
- `experiment/results/gnina_redocking/`, `experiment/results/gnina_candidates_20/final_original/reference/`: 기준 리간드·포켓·재도킹 원본.
- [UniProt P15056](https://www.uniprot.org/uniprotkb/P15056/entry): 단백질 식별자. 웹의 JavaScript 표시가 되지 않으면 원본 구조 감사의 UniProt 매핑과 저장 자료를 확인한다.

변이 표적을 연구 대상으로 골랐다는 것과 후보가 wild-type BRAF·다른 kinase보다 V600E에 선택적임을 검증했다는 것은 다른 주장이다. 본 프로젝트는 그러한 비교 실험을 수행하지 않았다. 보고서 질문은 **서로 다른 모델의 예측과 실제 도킹 근거를 이용해 추가 검토할 구조를 추릴 수 있는가**로 한정한다.

사슬별 잔기 수·구조 비교는 RCSB PDB [13] 및 프로젝트 구조 감사 [16]의 근거이고, UniProt [12]는 인간 BRAF 단백질 식별 근거이다.

## 기존 치료의 한계와 연구 필요성

Nazarian et al. (2010) [2] (DOI 10.1038/nature09626)는 B-RAF(V600E) 억제 치료에 대한 흑색종의 획득 내성과 RTK 상향 조절 또는 N-RAS 관련 기전을 보고하였다. 이 결과는 기존 표적 치료의 한계 및 다양한 구조의 탐색 필요성을 뒷받침한다. 본 프로젝트 후보의 내성 극복이나 임상 효과를 검증한 것은 아니다. NCI [11] 치료 배경과 내성 연구 [2]의 역할을 구분한다.
