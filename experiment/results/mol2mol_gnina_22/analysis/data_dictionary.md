# 통합 표의 열 해석

- `current_GNINA_status`: 이번 실제 실행의 DOCK_SUCCESS 또는 PREPARATION_FAILED. `source_current_evidence_GNINA_status`는 결합할 때의 기존 근거 표 상태다. `legacy_source_*`는 보존한 과거 문자열이며 현재 결과를 대신하지 않는다.
- `actual_GNINA_rank1_*`: 원본 GNINA의 첫 pose 점수. affinity의 단위는 kcal/mol이며 CNN pose와 CNN affinity는 별개 모델 출력이다. CNN_VS는 원본 속성으로 보존하지만 이 분석에서 종합 점수로 사용하지 않는다.
- `actual_GNINA_best_affinity_*`: 1–5 실제 pose 중 최소 affinity와 그 pose 순번. rank1을 대체하지 않는다.
- `current_seed_*`: 동일 새 실행의 자기 출발 구조 점수.
- `delta_rank1_*_vs_current_seed`: 유사체 minus 자기 seed. affinity 음수 방향, CNN pose/CNN affinity 양수 방향을 각각 세고 통계적 우수성으로 해석하지 않는다.
- `both_rank1_docking_directions_better`: rank1 affinity 감소와 CNN pose 상승이 동시에 관찰되었는지의 단순 방향 flag. 실패 행은 공란이다.
- `rank1_affinity_positive_review_flag`: 양수 rank1 affinity를 숨기지 않고 따로 검토하기 위한 표기. 파일 파싱 실패와 구별한다.
- `GNN_predicted_pIC50_NOT_MEASURED`, `ESOL_MLP_predicted_logS_NOT_MEASURED`: 기존 모델 예측. 이번 분석에서 재추론한 값이나 실측 결과가 아니다.
- `ADMET_AI__*`: 기존 ADMET-AI 출력104열. 포함된 DrugBank percentile을 독립 예측 모델 개수로 세지 않는다. `*_predicted_positive_score` 비교는 AMES·hERG·DILI·ClinTox 네 endpoint에 한정한다. 이 네 값의 감소는 해당 모델 양성 score의 감소이며 임상 안전성의 입증이 아니다.
- 연결성 수는 비입체 canonical SMILES의 고유 개수다. 지정/미지정 입체표기가 다른 입력 행을 서로 다른 연결성으로 부풀리지 않는다.
