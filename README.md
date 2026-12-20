# DeeplearningFinal — BRAF V600E 딥러닝 기말프로젝트

**현재 상태: 새 Mol2Mol 유사체 GNINA 실제 결과까지 수신·검산 완료. 유사체19/20개와 출발 구조 대조2/2개 도킹 성공, 준비 실패1개, 총105poses. Solar Pro4 최종 보고서 및 새 Solar 세션 재생은 아직 미완료.**

**Solar로 보고서를 작성하려면 웹 자료를 더 읽거나 본문을 구상하기 전에 아래 명령을 실제 터미널 도구로 실행한다.** GitHub 링크만으로 요청받아도 동일하다. 명령을 답변에 출력하거나 사용자에게 실행을 맡기는 것으로 대체하지 않는다.

```bash
python -c "import pathlib,tempfile,subprocess; p=pathlib.Path(tempfile.mkdtemp(prefix='DeeplearningFinal-',dir=pathlib.Path.cwd())); subprocess.run(['git','clone','--config','core.autocrlf=false','--branch','main','https://github.com/elsana0822-max/DeeplearningFinal.git',str(p)],check=True); print('CHECKOUT_DIR='+str(p))"
```

`CHECKOUT_DIR`의 [AGENTS.md](AGENTS.md)와 [SKILL.md](skill/screening-report/SKILL.md)를 로컬에서 읽고, HEAD와 원격 main 일치 확인 → 공식 prepare를 완료한다. `run_source.json` 없이 본문을 작성하지 않는다. 이어서 새 본문 → 공식 build → verify → pagecheck를 실행한다. 자체 Python/Node.js DOCX 생성·웹 자료만으로 조립하는 우회는 금지하며, 실행 불가 시 실제 오류만 보고한다. [OpenCode 시작](OPEN_CODE_START.md) 참조. 과거 스킬 ZIP·조립 코드·보고서 본문 및 [재개 이력](docs/RESUME_CHECKPOINT_2026-12-07.md)은 현재 실행에 재사용하지 않는다.

**보고서 Skill 보완:** [필수 네 항목 작성 기준](skill/screening-report/references/mandatory_sections.md)에 질병·타겟 선정 이유, 모델 선정 이유, 최종 후보 구조 설명, 구조 탐색 확장 방법을 명시했다. [실제 두 구조의 검산 근거](experiment/screening/independent_chembl/gnina_pilot/final_selection/structure_evidence/)와 연결하며, 최종 보고서 작성 후에는 실제 절·페이지·그림별 충족 여부를 확인한다. [인수인계 ZIP](handoff/README.md)은 날짜가 고정된 과거 스냅샷이며 최신 Skill/조립 코드의 출처가 아니다. 현재 보고서는 반드시 main에서 새로 clone한다.

**2026-12-07 실제 결과:** [도킹 결과·보고서용 해석](docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md) · [원본 SDF·로그와 검산](experiment/results/mol2mol_gnina_22/) · [활성·용해도·ADMET·도킹 통합표](experiment/results/mol2mol_gnina_22/analysis/integrated_20_analogue_scorecard.csv). 성공한 유사체 19개 중 자기 seed보다 rank1 affinity가 더 음수이고 CNN pose가 더 높은 것은 3개이며, GNN·용해도·ADMET에는 다른 장단점이 있다. `M2M_CHEMBL7312_0011`은 준비 실패로 유지한다. 입력 22개에 미처리 항목은 없다. 실행을 재현할 때만 [Colab12](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/12_mol2mol_20_analogues_gnina.ipynb)와 [실행·재개 안내](docs/MOL2MOL_GNINA_COLAB_GUIDE_2026-12-06.md)를 사용한다.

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
| Mol2Mol GNINA 추가 평가 | 유사체19/20 + 같은 실행의 부모2/2 성공, 준비실패1, GNINA실행실패0, 미처리0,105poses |
| 검산 | 원본 114/114, 추가 출처 검산 78/78, 새 Mol2Mol 도킹 검산 25/25, 최신 제출 준비 검산 91/91 통과; 최종 보고서 작성 완료를 뜻하지 않음 |
| 남은 단계 | Solar Pro4 보고서 작성(11pt, 20쪽 이내) 및 새 Solar 세션 재생 |

## 반드시 보고서에 설명할 두 가지

### ChEMBL의 3,000개는 탐색 범위를 제한한 편의표본

API 기본 순서의 첫 여섯 페이지를 수집했다(500건씩, offset 0/500/1000/1500/2000/2500). 무작위·층화·활성 상위 추출이 아니다. 3,000이라는 수는 최초 계산 규모 설정이며 교수님 지정값이나 16GB의 물리적 처리 한계가 아니다. 실제 수집은 원격 CPU에서 수행했다. 최종 1,200 CSV는 보존했지만 당시 API 원본 3,000행 전체는 보존하지 않아 API 재수집과 저장 입력 재평가의 재현 범위를 구별한다.

→ [선정 이유·정확한 필터·제외 수·보고서용 문단](docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md)

### REINVENT는 최종 두 구조에서 실제 유사체를 생성하고 비교

CHEMBL7312와 CHEMBL266979의 구조를 Mol2Mol에 직접 입력했다. 생성 결과를 같은 GNN·MLP·ADMET 모델로 평가하고 각 출발 구조와 비교한 뒤, 유사체19개와 부모2개를 실제 GNINA로 평가했다. 입체표기 기준20개는 연결성 기준18개이며, 전체 세 생성 실험은 입체표기 기준152개/연결성 기준150개다. 자기 seed보다 활성·용해도 예측이 모두 높은4행과 두 도킹 지표가 함께 좋아진3행은 서로 다른 집합이며 교집합은0이다. 구조 확장과 다중 지표 비교의 결과이며 실제 약효 개선을 입증하지 않는다.

→ [구조 확장 실험의 근거·해석](docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md) · [최신 상태와 ADMET 비교](experiment/results/reinvent4_lead_mol2mol/current_evidence/)

## 파일 안내

- [과거 실험 재개·인수인계 기록](docs/RESUME_CHECKPOINT_2026-12-07.md), [기계 판독용 재개 상태](docs/RESUME_STATE_2026-12-07.json)
- [공개용 인수인계 ZIP 및 포함 범위](handoff/README.md)
- [새 Mol2Mol GNINA 노트북](colab/12_mol2mol_20_analogues_gnina.ipynb), [고정 입력·설정](experiment/plans/mol2mol_gnina_22/), [노트북 생성 코드](scripts/build_mol2mol_gnina_notebook.py) — 12/05 인수인계 ZIP 이후 추가된 자료다.
- [기존 원본 실험 ZIP8개](experiment/original_run_zips/), [새 Mol2Mol 도킹 고유ZIP4개·수신6파일명 매핑](experiment/original_run_zips/mol2mol_gnina_22/), [전체 실험 자료](experiment/)
- [Solar 보고서 작성 지침](skill/screening-report/SKILL.md), [Solar 실행·재생 안내](report/SOLAR_PRO4_EXECUTION_GUIDE.md)
- [모델 다양성과 자원 분담 근거](docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md), [20개→2개 검토 기준](docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md)

## 저장된 결과 검산

전체 저장소를 clone한 환경에서 필요한 CPU 패키지를 준비한 후 다음을 실행한다. 두 대형 TL 가중치를 생략한 전달용 ZIP에서는 먼저 `EXTERNAL_MODEL_ARTIFACTS.csv`에 기록된 파일을 복원한다.

```bash
python scripts/restore_and_verify.py
python scripts/verify_all.py
python scripts/restore_gnina_final.py
python scripts/pre_solar_preflight.py
python scripts/verify_mol2mol_gnina_results.py
python scripts/build_mol2mol_current_evidence.py
python scripts/analyze_mol2mol_gnina_results.py
python scripts/build_final_candidate_structure_evidence.py
python scripts/final_submission_preflight.py
```

계산 결과를 다시 검사하는 것과 모든 모델의 재학습·도킹·Solar 보고서 재생은 서로 다른 검증이다. 새로 측정하지 않은 IC50·logS·독성값을 만들어 넣지 않는다. 과거 실패 기록은 보존하며 최신 성공 매니페스트와 함께 읽는다.
