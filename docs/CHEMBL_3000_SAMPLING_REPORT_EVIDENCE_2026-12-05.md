# 보고서 작성 근거: ChEMBL 2,921,148개 중 3,000개 수집·1,200개 필터링

> **연구 방법론의 중요한 한계:** 이 3,000개는 ChEMBL 전체에 대한 확률표본도 아니고, 무작위 추출(random sampling)이나 구조 기반 층화 추출도 아니다. 코드에서 정한 **API 첫 3,000개 연속 레코드**다. **계산량 제한에 따른 탐색적 편의표본(convenience sample)**이며, ChEMBL 전체 화학 공간을 대표한다고 해석하지 않는다.

## 1. 왜 3,000개였나?

- 전체 API에 표시된 ChEMBL 분자 레코드 수: **2,921,148개** (실행 시점 응답 값; 이 수는 버전에 따라 변경 가능).
- 강의자료는 200만~300만 분자를 모두 처리할 수 있으나 자원 제한 시 **RDKit Lipinski Ro5 → Murcko scaffold별 제한 → 후보 예측** 단계로 줄일 수 있다고 안내한다. **3,000개라는 특정 수는 교수님 지정값이 아니라 프로젝트 코드 작성 단계에서 정한 자원·시간상 상한**이다.
- 프로젝트는 개인 Windows RAM **16GB** 환경을 고려해 ChEMBL API 네트워크 요청 수, SMILES 표준화·구조 계산 시간, 이후 GNN/MLP/ADMET/도킹 비용을 줄였다. 이는 **탐색 규모 축소의 이유**이며, **대표성을 보장하는 통계적 정당화는 아니다**.
- 결과의 일반화 대상: **선택한 API 첫 3,000개에서 조건을 통과해 만든 1,200개 시험 입력**. 전체 2,921,148개에서 최상위 BRAF 후보를 발견했다고 주장하지 않는다.

## 2. 원본 코드에 명시된 실제 3,000개 수집 방법

실행 코드: `src/build_candidate_library.py`, 함수 `collect_api()`, `screen_records()`; 결과 `experiment/screening/independent_chembl/library_manifest.json`.

| 매개변수 | 실제 값 |
|---|---|
| API | `https://www.ebi.ac.uk/chembl/api/data/molecule.json` |
| 정렬 조건 | API에 별도 `order_by`를 지정하지 않음. 따라서 API 기본 응답 순서에 의존 |
| 페이지 수/크기 | 6회 × 500개 |
| `offset` | **0, 500, 1,000, 1,500, 2,000, 2,500** |
| `only` 필드 | `molecule_chembl_id,molecule_type,molecule_structures` |
| 전체 입력 수 | 3,000개, 6개 응답 URL은 `library_manifest.json`에 기록 |
| 무작위 추출 여부 | **아니요**. 난수·확률표본·화학 공간 층화 없음 |
| 버전 취약점 | BRAF 제외자료는 고정된 과거 **ChEMBL37** 스냅샷이나, 일반 분자 입력은 당시 **공개 실시간 API**. 두 데이터 시점이 완전히 같은 것으로 주장하지 않음 |

## 3. 실제 필터 조건 및 수치

**총 3,000 입력에서 아래 순차 기준을 적용**했다. 제외 계수들은 코드 실행의 해당 조건에서 제거된 분자 수이며, 서로 중복 집계하지 않는다.

| 제외 조건 | 실제 제거 수 |
|---|---:|
| 소분자 아님(`molecule_type`이 `Small molecule` 아님) | 47 |
| 단일 분자 유효 구조가 아니거나 허용 원소 밖 포함 / 복합 구조 | 134 |
| 이전 BRAF 표적 CHEMBL5145 측정 화합물의 ID 또는 canonical SMILES와 중복 | 6 |
| Lipinski Ro5 위반 **2개 이상** (허용 최대 1개) | 243 |
| **비고리성** 등 RDKit Murcko scaffold가 빈 문자열 | 29 |
| **이후 남은 적격 후보** | **2,541** |

Ro5 위반은 실제 코드에서 분자량 MW>500, logP>5, HBD>5, HBA>10 네 항목의 초과 개수를 합산한다. 이는 **효능 판정이 아니라 탐색 범위의 약물 유사성 규칙**이다.

**2,541개 → 최종 1,200개:** 적격 분자를 `(Ro5_위반수, molecule_chembl_id)` 순으로 정렬하고 RDKit **Bemis–Murcko scaffold별 최대 2개**, 전체 **최대 1,200개**가 될 때 종료. 따라서 최종 1,200개는 **912개 서로 다른 scaffold**를 포함. 선별과정에 타겟 GNN 활성 예측값은 사용하지 않았고, ChEMBL ID/정렬이 후보 선정에 영향을 미친다.

## 4. 무엇을 주장할 수 있고, 무엇을 주장하면 안 되나

**가능한 주장:** 제한된 계산 자원에서 ChEMBL 기본 API 첫 3,000개를 재현 가능한 규칙으로 처리하여 BRAF 기록과 중복되지 않는 **1,200개(912개 scaffold)의 exploratory screening input**을 만들었고, 이 1,200개에는 이후 실제 GNN/MLP/ADMET 예측을 적용했다. 그 중 20개(각 다른 scaffold)는 실제 GNINA 도킹했다.

**불가능한 주장:** 전체 ChEMBL 2,921,148개의 무작위 대표표본, 전체 데이터베이스 전수검색, 1,200개가 기존에 BRAF 활성이 없다는 생물학적 증명, 신규 임상 신약 발견, 모든 외부 문헌에서 BRAF 미측정이 보장된다는 주장.

**편향:** 첫 페이지 근방 API 데이터의 레코드 배열, ChEMBL ID 기반 정렬, scaffolds별 2개 제한이 특정 화학 골격을 선호할 수 있음. 20개 시험 세트는 기존 GNN 예측 상위 12개, MLP 용해도 예측 상위 4개, scaffold 다양성 대조 4개로 **선택된 파일럿**이므로 unbiased external benchmark도 아니다.

## 5. 보고서에 그대로 활용할 서술 예시

> 본 연구는 ChEMBL API에 등록된 약 292만 개 화합물 전체를 전수 계산하지 않았다. 개인 노트북의 16GB 메모리와 외부 API 호출·다중 모델 예측·단백질 도킹의 계산 비용을 고려하여, API 기본 정렬의 연속된 6개 페이지(각 500건, offset 0~2,500)에서 총 3,000건을 취득하는 제한적 탐색을 설계하였다. 이 방법은 **무작위 표본이 아니므로 ChEMBL 전체 화학 공간을 대표하지 않는다**. RDKit 구조 유효성 확인, 기존 BRAF 측정 레코드 ID·구조 중복 제외, Lipinski Ro5 위반 최대 1개, 고리 골격의 존재를 기준으로 2,541개를 남긴 뒤, Ro5 위반 수와 화합물 ID 순서로 정렬하여 Murcko scaffold당 최대 2개, 총 1,200개(912개 scaffold)를 후속 예측 대상으로 선정하였다. 이후 20개 구조에 GNINA를 적용하고 모델별 예측을 종합하여 두 우선 검토 후보를 선정하였다. 제한된 표본의 선택 편향과 모델 외삽 위험은 후속 전수·층화 검색에서 검증해야 할 연구 한계이다.

**증빙 링크/경로:** `src/build_candidate_library.py`, `experiment/screening/independent_chembl/library_manifest.json`, `candidate_library.csv`, `library_funnel.png`, `experiment/screening/independent_chembl/gnina_pilot/pilot_manifest.json`.
