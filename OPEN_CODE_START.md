# OpenCode 시작

1. 저장소 `https://github.com/elsana0822-max/DeeplearningFinal`를 clone한다.
2. 루트에서 Python 3.11/3.12 가상환경을 만들고 README의 테스트와 ChEMBL 수집 명령을 실행한다.
3. ChEMBL 수집이 실패하면 `experiment/data/download_status.json`을 확인하고 연결 문제를 해결한다. 빈 숫자를 예측값으로 채우지 않는다.
4. OpenCode를 열고 `/skills` 메뉴에서 `screening-report` 인식 여부를 확인한다. `opencode.json`은 프로젝트 루트에 둔다.
5. 모델은 최종 보고서 생성 단계에서 `/models`로 **Solar Pro4**를 선택한다.
6. Solar에게 `skill/screening-report/SKILL.md`를 먼저 읽게 하고, 계산 결과가 실제로 있을 때만 `report/final.docx`를 생성하게 한다.
7. 새 clone/새 세션에서 후보 ID와 단계별 개수를 검산한다. 보고서 문체 수정은 본문 수정보다 Skill 수정 → 재생성으로 처리한다.

## 첫 OpenCode 분석 프롬프트

> 프로젝트의 `src/fetch_chembl.py`, `src/audit_chembl.py`를 실행하여 실제 BRAF IC50 활성 레코드와 assay를 수집해 줘. V600E_CONFIRMED, V600E_DESCRIPTION_ONLY, WT, OTHER_VARIANT, VARIANT_UNRESOLVED를 나누고 실제 숫자/ID 및 제외 이유를 확인해 줘. 실험형태가 세포 증식인지 생화학적 효소 시험인지도 확인해. 데이터 검증이 끝나기 전에는 GNN을 학습시키거나 보고서를 작성하지 마.
