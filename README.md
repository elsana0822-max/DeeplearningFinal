# DeeplearningFinal — BRAF V600E 딥러닝 기말프로젝트

**현재 상태: 기존 실험과 후속 예측 근거 보존·검산 완료. 새 Mol2Mol 유사체 GNINA용 Colab 준비 완료, 실제 GPU 도킹은 미실행. Solar Pro4 최종 보고서 및 새 Solar 세션 재생은 아직 미완료.**

중단 후 이어서 작업할 때는 [재개 확인·최신 작업 안내](docs/RESUME_CHECKPOINT_2026-12-05.md)를 먼저 읽는다. 과거의 미완료 문장과 최신 결과가 섞였던 이전 README는 [변경 전 기록](docs/archive/README_STATUS_HISTORY_BEFORE_RESUME_2026-12-05.md)에 보존했다.

**2026-12-06 추가 작업:** [Colab에서 새 Mol2Mol 도킹 노트북 바로 열기](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/12_mol2mol_20_analogues_gnina.ipynb) · [실행·중단 후 재개 안내](docs/MOL2MOL_GNINA_COLAB_GUIDE_2026-12-06.md). 유사체20개와 출발 구조 대조2개를 같은 조건으로 평가한다. CPU 3D 준비 사전점검은21/22개 성공(유사체19, 대조2)이고, `M2M_CHEMBL7312_0011`의 준비 실패를 보존했다. 이 수는 GNINA 성공 수가 아니다. [사전점검 원본과 검증 근거](experiment/results/mol2mol_gnina_preparation_check/)와 [이번 대화 이후의 진행·저장 안내](docs/PROJECT_CONTINUATION_2026-12-06.md)를 참조한다.

## 핵심 결과와 범위

| 구분 | 실제 저장된 결과 |
|---|---|
| 모델 개발 | 엄격 BRAF V600E 469개, train403/validation21/test45; RF·GCN GNN·ESOL MLP 실제 학습 및 평가 |
| 독립 ChEMBL 입력 | API 첫 3,000건 → 적격 2,541 → 1,200개, 912 scaffold; GNN·MLP·ADMET 완료 |
| GNINA | 기준 5I4 재도킹 RMSD 0.407596 Å; 독립 후보 20/20개 성공, 총 100 poses |
| 우선 검토 구조 | CHEMBL7312, CHEMBL266979; 계산상 우선순위로 실측 약효 확인 아님 |
| REINVENT prior | 91 출력 → 74개; GNN·MLP·ADMET 완료 |
| REINVENT BRAF train-only TL | 77 출력 → 58개; GNN·MLP 완료 |
| REINVENT 두 구조 출발 Mol2Mol | 80 출력 → 20개, 14 scaffold, seed별 13/7; GNN·MLP·ADMET 전부 완료 |
| Mol2Mol GNINA 추가 평가 | 입력22개·공식 바이너리·조건 고정, 분자별 체크포인트/ZIP 재개 구현; CPU 준비21/22, 새 실제 도킹0 |
| 검산 | 기존 원본114, 추가78, 최종71 검사 통과 기록; 별도 최신 Mol2Mol 상태·출처·예측 비교 감사 |
| 남은 단계 | 새 유사체 GNINA 추가 평가·결과 검산, Solar Pro4 보고서 작성(11pt, 20쪽 이내) 및 새 Solar 세션 재생 |

## 반드시 보고서에 설명할 두 가지

### ChEMBL의 3,000개는 탐색 범위를 제한한 편의표본

API 기본 순서의 첫 여섯 페이지를 수집했다(500건씩, offset 0/500/1000/1500/2000/2500). 무작위·층화·활성 상위 추출이 아니다. 3,000이라는 수는 최초 계산 규모 설정이며 교수님 지정값이나 16GB의 물리적 처리 한계가 아니다. 실제 수집은 원격 CPU에서 수행했다. 최종 1,200 CSV는 보존했지만 당시 API 원본 3,000행 전체는 보존하지 않아 API 재수집과 저장 입력 재평가의 재현 범위를 구별한다.

→ [선정 이유·정확한 필터·제외 수·보고서용 문단](docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md)

### REINVENT는 최종 두 구조에서 실제 유사체를 생성하고 비교

CHEMBL7312와 CHEMBL266979의 구조를 Mol2Mol에 직접 입력했다. 생성 결과를 같은 GNN·MLP·ADMET 모델로 평가하고 각 출발 구조와 비교했다. 입체표기 기준 20개는 연결성 기준 18개이며, 전체 세 생성 실험은 입체표기 기준 152개/연결성 기준 150개다. 자기 seed보다 활성·용해도 예측이 모두 높은 4행은 실제 약효 개선을 입증하지 않는다. 생성 유사체의 GNINA 도킹은 아직 없다.

→ [구조 확장 실험의 근거·해석](docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md) · [최신 상태와 ADMET 비교](experiment/results/reinvent4_lead_mol2mol/current_evidence/)

## 파일 안내

- [최신 인수인계](docs/PROJECT_HANDOFF_2026-12-05.md), [기계 판독용 재개 상태](docs/RESUME_STATE_2026-12-05.json)
- [공개용 인수인계 ZIP 및 포함 범위](handoff/README.md)
- [새 Mol2Mol GNINA 노트북](colab/12_mol2mol_20_analogues_gnina.ipynb), [고정 입력·설정](experiment/plans/mol2mol_gnina_22/), [노트북 생성 코드](scripts/build_mol2mol_gnina_notebook.py) — 12/05 인수인계 ZIP 이후 추가된 자료다.
- [원본 실험 ZIP 8개](experiment/original_run_zips/), [전체 실험 자료](experiment/)
- [Solar 보고서 작성 지침](skill/screening-report/SKILL.md), [Solar 실행·재생 안내](report/SOLAR_PRO4_EXECUTION_GUIDE.md)
- [모델 다양성과 자원 분담 근거](docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md), [20개→2개 검토 기준](docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md)

## 저장된 결과 검산

전체 저장소를 clone한 환경에서 필요한 CPU 패키지를 준비한 후 다음을 실행한다. 두 대형 TL 가중치를 생략한 전달용 ZIP에서는 먼저 `EXTERNAL_MODEL_ARTIFACTS.csv`에 기록된 파일을 복원한다.

```bash
python scripts/restore_and_verify.py
python scripts/verify_all.py
python scripts/restore_gnina_final.py
python scripts/pre_solar_preflight.py
python scripts/final_submission_preflight.py
python scripts/build_mol2mol_current_evidence.py
```

계산 결과를 다시 검사하는 것과 모든 모델의 재학습·도킹·Solar 보고서 재생은 서로 다른 검증이다. 새로 측정하지 않은 IC50·logS·독성값을 만들어 넣지 않는다. 과거 실패 기록은 보존하며 최신 성공 매니페스트와 함께 읽는다.
