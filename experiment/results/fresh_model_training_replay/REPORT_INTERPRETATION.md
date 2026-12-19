# 보고서용 재현성 근거: 저장 원본 검산과 실제 재학습을 구분

원본 `fresh_training_replay_manifest.json`과 실제 [GitHub Actions CPU 재학습 실행](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47522129116)에서 RF·GCN·ESOL MLP의 재학습이 성공했다. 기존 curated dataset 및 모델 코드를 사용했고, BRAF test45 / ESOL test36과 비교했다.

| 모델 | 기존 test MAE | 재학습 test MAE | 절대 차이 |
|---|---:|---:|---:|
| RF (pIC50) | 0.831796 | 0.831605 | 0.00019146 |
| GCN (pIC50) | 0.840512 | 0.840681 | 0.00016878 |
| ESOL MLP (logS) | 0.8729214072 | 0.8729214514 | 4.41604×10⁻⁸ |

이는 수치적 재현성을 보여주는 과거의 실제 재실행 기록이며, 이번 Solar 보고서 작성 때 모델을 다시 학습했다는 뜻은 아니다. 원본 체크포인트는 보존되며 ADMET 재학습, 전체 GNINA 재도킹, REINVENT4 신규 생성, 생물학적 검증, 새 Solar 보고서 재현을 이 기록으로 주장하지 않는다.

저장된 원본 82개/114개 검사, 추가 pre-Solar 78개 검사, Mol2Mol 원본 25개 검사, 제출 준비 91개 검사는 각 기록의 범위가 다르다. 2026-12-18의 `experiment/report_evidence_2026-12-18/audit.json`은 **111/111개 독립 파생 근거 검사 통과**이며 실제 저장 예측·구조·그림·문헌의 검증 근거이다(재학습이나 재도킹 아님). [실제 검산](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/50258566981).
본문에는 prepare에서 manifest 원값이 자동 추출된 기존 MAE·재학습 MAE 비교와 최신 111개 검산의 의미를 짧게 설명하고, 나머지 상세 검사 로그는 저장소를 인용한다. 이번 실행의 prepare/build/verify 결과와 과거 실험의 재현성 검증을 구분한다.

- 최신 111건의 독립 검산은 저장된 결과의 원본·파생 근거를 대조한 검사이며 새 Mol2Mol 도킹을 수행한 것이 아니다. 과거 실제 도킹 실행·실제 CPU 재학습·저장 결과 검산을 구별한다. 결론에는 재학습 비교 및 검산 의미만 남기며 보고서 생성 도구·페이지 검사 사항은 별도 감사에 둔다.

- 최신 111건은 `experiment/report_evidence_2026-12-18/audit.json`의 저장 예측값·화학 구조·유사체 변화량·GNINA 원본 및 포즈 등 독립 파생 근거 검사이다. 별도 pre-Solar 78건 검사를 그 범위에 합치지 않는다.
