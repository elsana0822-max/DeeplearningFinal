# BRAF V600E 딥러닝 기말프로젝트: 실험 설계 및 품질 관리

업데이트: 2026-12-02. **이 문서는 계획이며, 실제 모델 실행 결과를 의미하지 않습니다.**

## 교수 평가 항목에 대응
- 모델 활용 다양성(30): 서로 역할이 다른 MLP 용해도, 타겟 활성 GNN, ADMET-AI, GNINA를 실제 계산에 연결하고 사용한 버전/모델/자원 제약을 설명
- 가독성(30): 단계별 실제 물질 수, 예측 분포, 성능 지표, 최종 화합물 구조를 matplotlib와 RDKit으로 시각화
- Skill 재현성(20): 오직 실제 계산 데이터로 Solar Pro4가 보고서를 생성. 누락되면 생성 중단
- 추가점수(20): V600E 타겟 근거, ChEMBL 내 scaffold 다양성, 가능한 경우 REINVENT 확장·재평가. 보고서는 간결하게

## 과학적 타겟 정의와 출처
- 질병: BRAF V600E 변이 양성 흑색종. 단백질 BRAF / UniProt P15056.
- RCSB PDB 7P3V: V600E 변이 BRAF, 2.37 Å, 공결정 리간드 5I4. 구조/리간드 chain 위치는 실제 PDB를 확인해야 한다.
  https://www.rcsb.org/structure/7P3V
- CHEMBL5145는 **BRAF 부모 타겟**이며 V600E 전용 ID가 아님. ChEMBL assay variant ID와 돌연변이 서열 및 assay description 확인 필수.
  https://chembl.gitbook.io/chembl-interface-documentation/frequently-asked-questions/target-questions

## 두 입력 데이터는 별개
**A. 모델 학습 데이터:** ChEMBL BRAF V600E 단백질 활성 데이터. mutation 확정, biochemical assay인지, IC50 = 수치와 nM 단위를 갖는지 검토. 샘플별 assay ID 및 참고 논문, 제외 이유 저장. pIC50 = 9 - log10(IC50 in nM) 은 양의 정량 IC50에서만 계산.

**B. 가상 스크리닝 라이브러리:** ChEMBL의 화합물 ID/SMILES 라이브러리(또는 출처 명시한 별도 라이브러리). A의 활성 측정 행을 B의 전체 분자 라이브러리라고 부르면 안 됨. 사용한 전체 파일/다운로드일/출처/버전 및 SHA-256 기록. 학습·평가와 스크리닝 분자의 중복은 반드시 표시하고 신규 발견 주장에 반영한다.

## 단계별 실험과 산출물
| 단계 | 실제 수행/검증 | 파일 |
|---|---|---|
| 0. 타겟 및 구조 근거 | 질병, WT/V600E, 7P3V PDB, 공결정 리간드 | experiment/data/research_evidence.csv |
| 1. 활성 데이터 감사 | variant; IC50; 분석법; units; qualifier; 중복 | experiment/results/audit_summary.json; braf_ic50_full_audit.csv |
| 2. 화합물 파일 및 파일럿 | ID 해시 기반 512개 고정 샘플 → RDKit Ro5 → scaffold당 2~3개 | experiment/results/rdkit_pilot/ |
| 3. 본 스크리닝 | 테스트 이후 입력 범위 확대. 입력 ID 전체 = 선택 + 제외 + 실패 | experiment/results/ (버전 포함 CSV) |
| 4. 용해도 MLP | ESOL 등 측정 데이터, scaffold split, MAE/RMSE, 기준모델 대비 | 모델 체크포인트, metrics, held-out 예측 |
| 5. V600E 활성 GNN | mutation 명시 데이터 학습, scaffold split, 베이스라인 비교, MAE/RMSE | 모델 체크포인트, split ID, pIC50 결과 |
| 6. ADMET | ADMET-AI 각 endpoint의 방향/단위와 checkpoint 버전 명시 | ID별 예측값 및 실패 ID |
| 7. GNINA | 7P3V / 5I4 리간드 재도킹·RMSD 검증 후 도킹 | 3D 구조, 좌표/설정, affinity·CNN pose score |
| 8. 최종 선정 | 단위가 다른 점수를 단순 합산하지 않고 사전 정의된 단계별 규칙 적용 | final_candidates.csv 및 2D 구조 이미지 |
| 9. 선택적 확장 | REINVENT 생성, 유효성·중복·novelty·scaffold 다양성, 동일 모델로 평가 | 생성 분자 SMILES, 실제 계산 결과 |
| 10. 최종 보고서 | 실험 파일 검산 후 Solar Pro4로 본문 11pt, 최대 20쪽 | report/final.docx 또는 PDF |

**중단 규칙:** V600E 데이터가 충분하지 않거나 WT/다른 변이와 구분되지 않으면 "V600E 전용 GNN"이라는 학습 주장 금지. 다른 대안을 사용하면 BRAF-parent baseline처럼 별도 연구 질문으로 명확하게 표시.

## RDKit 파일럿 실행 안내
아래 명령은 실제 ChEMBL 화합물 ID/SMILES CSV가 확보된 다음에만 실행한다.

    python -m pip install -r requirements-screening.txt
    python -m unittest discover -s tests -v
    python src/rdkit_screening_pilot.py --input path/to/real_chembl_compounds.csv --id-column molecule_chembl_id --smiles-column canonical_smiles --sample-size 512 --per-scaffold 3

출력:
- structure_audit.csv: 검사한 모든 ID, SMILES 유효성, MW/logP/HBD/HBA, Ro5 위반, scaffold, 제외 사유
- screening_candidates.csv: Ro5 위반 1개 이하이며 scaffold별 최대 3개 선별
- screening_summary.json: 입력 파일 SHA256, 전체 입력 행 수, 샘플 ID 해시/seed, 단계별 실제 수, RDKit 버전

512개는 ID에 대한 고정 BLAKE2b 해시 표본이지 활성이 높을 화합물의 선별을 보장하지 않는다. 계산 능력과 데이터 품질을 확인한 뒤 전체로 확장할지 결정한다. --sample-size 0 옵션은 전체 입력을 메모리에 적재하므로 큰 라이브러리에서는 메모리 부족 가능성이 있다. acyclic 구조를 하나의 scaffold로 묶는 문제, 다중 fragment 배제, salt/tautomer 정규화 미실시도 한계로 기술한다.

## 최종 보고서 그림 구성 제안
1. 흑색종과 BRAF V600E 타겟, 7P3V 구조 및 실제 결합 포켓
2. 입력 → RDKit Ro5 → 구조 다양성 → MLP/GNN/ADMET → GNINA 실제 개수 funnel
3. 타겟 GNN vs 베이스라인 동일 외부 scaffold test split, 오차·불확실성
4. logS와 물성/ADMET 다축 분포(점수 방향 주석)
5. GNINA 재도킹 RMSD, affinity와 CNN pose score(실험 결합력과 구분)
6. 최종 ID-구조-기준 표 및 필요 시 REINVENT 생성물 비교

## 동시 작업 안전 수칙
OpenCode는 현재 main에서 ChEMBL 데이터 조사/실행을 담당하고, 여기의 RDKit 전처리 개선은 feature/rdkit-screening-pilot 브랜치에서만 작업한다. 브랜치를 병합할 때 main의 변경 사항과 충돌이 없는지 확인한다. 테스트 분자의 구조나 숫자를 절대 실험 결과로 제시하지 않는다.
