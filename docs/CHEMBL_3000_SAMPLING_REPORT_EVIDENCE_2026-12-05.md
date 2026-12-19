# 보고서 작성 근거: ChEMBL 2,921,148개 중 3,000개 수집·1,200개 필터링

> **연구 방법론의 중요한 한계:** 이 3,000개는 ChEMBL 전체에 대한 확률표본도 아니고, 무작위 추출(random sampling)이나 구조 기반 층화 추출도 아니다. 코드에서 정한 **API 첫 3,000개 연속 레코드**다. **계산량 제한에 따른 탐색적 편의표본(convenience sample)**이며, ChEMBL 전체 화학 공간을 대표한다고 해석하지 않는다.

## 1. 왜 3,000개였나?

- 전체 API에 표시된 ChEMBL 분자 레코드 수: **2,921,148개** (실행 시점 응답 값; 이 수는 버전에 따라 변경 가능).
- 강의자료는 200만~300만 분자를 모두 처리할 수 있으나 자원 제한 시 **RDKit Lipinski Ro5 → Murcko scaffold별 제한 → 후보 예측** 단계로 줄일 수 있다고 안내한다. **3,000개라는 특정 수는 교수님 지정값이 아니라 프로젝트 코드 작성 단계에서 정한 자원·시간상 상한**이다.
- 프로젝트는 개인 Windows RAM **16GB** 환경을 고려해 ChEMBL API 네트워크 요청 수, SMILES 표준화·구조 계산 시간, 이후 GNN/MLP/ADMET/도킹 비용을 제한하는 규모로 시작했다. **실제 수집·필터링은 GitHub Actions의 원격 CPU에서 실행**했다. 3,000은 최초 탐색 범위를 정한 값이며, 16GB에서 3,000개를 초과하면 계산이 불가능하다고 측정한 하드웨어 한계가 아니다. 이는 **탐색 규모 축소의 이유**이며, **대표성을 보장하는 통계적 정당화는 아니다**.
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
| 표본 선정 seed | **사용하지 않음**. 다른 모델 학습·생성·도킹의 `seed42`는 이 3,000개 수집에 적용되지 않음 |
| 버전 취약점 | BRAF 제외자료는 고정된 과거 **ChEMBL37** 스냅샷이나, 일반 분자 입력은 당시 **공개 실시간 API**. 두 데이터 시점이 완전히 같은 것으로 주장하지 않음 |

## 3. 실제 필터 조건 및 수치

**총 3,000 입력에서 아래 순차 기준을 적용**했다. 제외 계수들은 코드 실행의 해당 조건에서 제거된 분자 수이며, 서로 중복 집계하지 않는다.

| 제외 조건 | 실제 제거 수 |
|---|---:|
| `molecule_type`이 명시적으로 `Small molecule` 이외의 값임 (`None`/필드 누락은 이 단계에서 허용) | 47 |
| 단일 분자 유효 구조가 아니거나 허용 원소 밖 포함 / 복합 구조 | 134 |
| 이전 BRAF 표적 CHEMBL5145 측정 화합물의 ID 또는 canonical SMILES와 중복 | 6 |
| Lipinski Ro5 위반 **2개 이상** (허용 최대 1개) | 243 |
| **비고리성** 등 RDKit Murcko scaffold가 빈 문자열 | 29 |
| **이후 남은 적격 후보** | **2,541** |

`molecule_type=None`인 레코드도 이후 구조·Ro5·scaffold 검사는 동일하게 거친다. 구조 검사는 RDKit 해석 가능 여부, 단일 fragment 및 허용 원소를 확인하며, `None`을 소분자라는 실측 분류로 바꾼 것은 아니다. Ro5 위반은 실제 코드에서 분자량 MW>500, logP>5, HBD>5, HBA>10 네 항목의 초과 개수를 합산한다. 이는 **효능 판정이 아니라 탐색 범위의 약물 유사성 규칙**이다.

**2,541개 → 최종 1,200개:** 적격 분자를 `(Ro5_위반수, molecule_chembl_id)` 순으로 정렬하고 RDKit **Bemis–Murcko scaffold별 최대 2개**, 전체 **최대 1,200개**가 될 때 종료. ChEMBL ID는 숫자로 변환하지 않은 문자열 정렬이다. 따라서 최종 1,200개는 **912개 서로 다른 scaffold**를 포함. 선별과정에 타겟 GNN 활성 예측값은 사용하지 않았고, ChEMBL ID/정렬이 후보 선정에 영향을 미친다.

**남은 1,341개의 세부 사유는 미집계:** 2,541−1,200=1,341개가 최종 입력에 들어가지 않았지만, 원래 코드·매니페스트는 scaffold당 정원 초과로 건너뛴 수와 전체 1,200개 상한에 도달해 이후 검토하지 않은 수를 별도로 저장하지 않았다. 따라서 1,341개 모두를 중복 scaffold로 제외했다고 설명하거나 두 사유별 개수를 임의로 나누지 않는다.

## 4. 저장된 자료와 수집 재현성의 범위

당시 API의 **원본 3,000행 전체는 저장되지 않았다**. 실행 코드 `collect_api()`는 응답을 메모리에서 모아 필터링했고, `write_outputs()`는 최종 `candidate_library.csv`와 집계 `library_manifest.json`, 그림을 저장했다. 현재 저장소에는 **최종 1,200행 CSV, 필터별 집계, 총 레코드 수, 6개 요청 URL 및 BRAF 제외 스냅샷의 해시**가 보존되어 있다. 최종 CSV의 기록된 SHA256은 `4d58e760e706e54cc2cabb37f297a9ef3ae178715d3dd84a0de98241d1aba367`이다.

따라서 **저장된 1,200개 입력으로 후속 분석을 재현하는 것**과 **당시 API 원본 3,000행의 수집·제외 과정을 완전히 재현하는 것**을 구분한다. 후자는 당시 원본 응답 전체를 보존하지 않았고 실시간 API의 기본 순서·내용이 바뀔 수 있으므로 동일 입력 재수집이 보장되지 않는다. 집계값은 당시 실행 매니페스트에 근거하며, 저장된 1,200개만으로 제외된 모든 원본 레코드를 다시 감사할 수는 없다. 이후 새로운 표본을 수집할 때는 API 원본 응답·수집 시점·버전·해시와 레코드별 제외 사유도 함께 저장해야 한다. 새로 호출한 API 응답을 과거 원본으로 표시하지 않는다.

## 5. 무엇을 주장할 수 있고, 무엇을 주장하면 안 되나

**가능한 주장:** 제한된 탐색 범위에서 ChEMBL 기본 API 첫 3,000개에 명시된 규칙을 적용하여 BRAF 제외 스냅샷과 중복되지 않는 **1,200개(912개 scaffold)의 exploratory screening input**을 만들고 최종 입력을 보존했다. 이 1,200개에는 이후 실제 GNN/MLP/ADMET 예측을 적용했고, 그 중 20개(각 다른 scaffold)는 실제 GNINA 도킹했다. 당시 3,000개 수집 원본 전체의 보존·재현까지 완료했다고 주장하지 않는다.

**불가능한 주장:** 전체 ChEMBL 2,921,148개의 무작위 대표표본, 전체 데이터베이스 전수검색, 1,200개가 기존에 BRAF 활성이 없다는 생물학적 증명, 신규 임상 신약 발견, 모든 외부 문헌에서 BRAF 미측정이 보장된다는 주장.

**편향:** 첫 페이지 근방 API 데이터의 레코드 배열, ChEMBL ID 기반 정렬, scaffolds별 2개 제한이 특정 화학 골격을 선호할 수 있음. 20개 시험 세트는 기존 GNN 예측 상위 12개, MLP 용해도 예측 상위 4개, scaffold 다양성 대조 4개로 **선택된 파일럿**이므로 unbiased external benchmark도 아니다.

## 6. 보고서에 그대로 활용할 서술 예시

> 본 연구는 당시 ChEMBL molecule API에 등록된 2,921,148개 분자를 전수 계산하지 않고, API 호출·구조 처리 및 후속 예측의 계산 규모를 제한하기 위해 최초 탐색 범위를 3,000건으로 설정하였다. 개인 Windows 16GB 환경을 고려한 프로젝트 규모 설정이었으며, 실제 수집·필터링은 GitHub Actions 원격 CPU에서 수행하였다. 3,000건은 하드웨어 실험으로 정한 최대 처리량이나 통계적으로 산출한 표본크기가 아니다. 별도 정렬이나 난수 추출 없이 API 기본 응답 순서의 연속된 6개 페이지를 수집하였다(각 500건; offset 0, 500, 1,000, 1,500, 2,000, 2,500). 이 수집에는 random seed를 사용하지 않았으므로, 다른 실험의 seed42를 표본 선정 조건으로 적용해서는 안 된다. 따라서 해당 입력은 **ChEMBL 전체 화학 공간을 대표하는 확률표본이 아닌 탐색적 편의표본**이다.

> 명시된 분자 종류가 Small molecule 이외인 경우를 제외하되, 종류 정보가 없는 레코드에는 후속 구조 검사를 적용하였다. RDKit 구조 유효성, 기존 BRAF 측정 스냅샷과의 ID·canonical 구조 중복, Lipinski Ro5 위반 수 및 Murcko scaffold 존재 여부를 확인하여 2,541개를 남겼다. 이후 Ro5 위반 수와 ChEMBL ID 문자열 순서로 정렬하고 scaffold당 최대 2개 및 전체 1,200개 상한을 적용하여 912개 scaffold를 포함한 후속 예측 입력을 구성하였다. 최종 입력에 포함되지 않은 1,341개에 대해서는 scaffold 정원과 전체 상한의 기여를 따로 집계하지 않았다. 최종 1,200개 입력과 집계·출처 정보는 보존했으나 당시 API 원본 3,000행 전체를 저장하지 않아, 실시간 API 변경 이후 원본 수집의 완전한 재현은 보장하지 못한다. 이후 20개 구조의 GNINA 결과와 모델별 예측을 종합하여 두 우선 검토 후보를 선정했으며, 결론은 제한된 입력 집합의 탐색 결과로 해석한다. 선택 편향, 수집 원본 보존의 한계 및 모델 외삽 위험을 후속 연구에서 검토해야 한다.

**증빙 링크/경로:** `src/build_candidate_library.py`, `.github/workflows/build_independent_library.yml`, `experiment/screening/independent_chembl/library_manifest.json`, `experiment/screening/independent_chembl/candidate_library.csv`, `experiment/screening/independent_chembl/library_funnel.png`, `experiment/screening/independent_chembl/gnina_pilot/pilot_manifest.json`.

### 도킹 대상 선택 단계의 별도 근거
`experiment/screening/independent_chembl/gnina_pilot/pilot_manifest.json`의 12/4/4 선정은 GNN 활성 우선, ESOL 용해도 우선, 무작위 골격 다양성 대조군이다. 마지막 4개는 `RANDOM_SCAFFOLD_DIVERSE_CONTROL`(seed 42, 유사도 제한 적용)이며 Murcko 다양성 상위 4개로 순위화한 결과가 아니다. 최초 API 3,000건 추출에 난수 seed를 썼다는 뜻도 아니다.

- CHEMBL5145는 기존 BRAF 활성 개발 자료를 수집할 때 사용한 parent **표적 ID**이다. 독립 라이브러리 1,200개는 저장된 BRAF 측정 스냅샷을 제외하여 구성했으며 이들에 CHEMBL5145 활성 측정값 또는 parent 표적 ID를 부여하지 않았다. BRAF는 스크리닝의 연구 표적이며 독립 후보의 실측 활성 표적 주석과는 다르다.
