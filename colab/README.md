# Google Colab 실행 안내 — DeeplearningFinal

**대상:** BRAF V600E 변이 양성 흑색종 Virtual Screening 연구  
**역할:** ChatGPT는 실행용 코드를 GitHub에 작성/업로드합니다. 사용자는 Colab에서 **직접 실행하고 결과를 직접 저장**합니다. ChatGPT에 Google Drive/Colab 계정을 연결할 필요가 없습니다.

## Colab 순서

| 순서 | 노트북 | 목적 | Colab 런타임 |
|---|---|---|---|
| 01 | [ChEMBL 실제 데이터 수집·감사](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/01_chembl_audit.ipynb) | 공식 API 데이터 수집, 변이별 구분 및 요약 시각화 | 원격 CPU |
| 02 | [GPU 장비 상태 확인](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/02_gpu_check.ipynb) | GPU가 할당됐는지 확인 | 원격 GPU |
| 03 | [RDKit 구조 검사 및 scaffold 분할](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/03_rdkit_qc.ipynb) | 실측 ChEMBL CSV 기반 Ro5, 화학 구조 품질, scaffold별 train/val/test 분리 | 원격 CPU |
| 04 | [BRAF 활성 GNN 시험 학습](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/04_activity_gnn.ipynb) | 예비 ChEMBL 데이터로 GCN 학습, pIC50 예측 및 테스트 평가 | 원격 GPU 권장 |

02는 하드웨어 점검용이므로 **01 → 03 → 04** 순서를 기본으로 추천합니다. 04 노트북은 03의 전처리를 같은 GitHub 소스로 **스스로 재실행**하므로 Colab 세션이나 Drive에서 파일을 옮길 필요는 없습니다. 01에서 이미 수집된 결과는 현재 GitHub `experiment/results/`에 업로드되어 있습니다. **01 수집을 매번 다시 실행할 필요는 없습니다.**

## 실행·저장 방법

1. 위 노트북 링크를 열고 Google 계정으로 로그인합니다. 메뉴 **런타임 → 런타임 유형 변경**에서 CPU/GPU를 선택합니다.
2. 오른쪽 상단에서 연결을 누를 때 **Google 호스팅 런타임**을 사용합니다. **로컬 런타임은 사용하지 않습니다.**
3. 코드 셀을 위에서부터 실행합니다. 실제 결과가 출력되었는지, 실패 여부가 있는지 확인합니다.
4. 03/04 노트북의 마지막 셀은 결과물을 ZIP으로 묶고 링크를 보여 줍니다. 사용자가 이 ZIP을 직접 다운로드/보관합니다.
5. 결과 ZIP과 실행 로그는 나중에 GitHub의 `experiment/`에 업로드하여 교수님이 재현할 수 있도록 관리합니다. **GitHub 자동 업로드는 설정하지 않았습니다.**

**Google Drive는 필수가 아닙니다.** Colab `/content`는 **일시적인 원격 디스크**이므로 창을 닫기 전에 결과를 직접 저장해야 합니다. 원하면 Drive에 본인이 따로 업로드하면 됩니다. Colab 코드에는 사용자 구글 로그인 정보나 토큰을 적지 않습니다.

## 현재 계산 근거 (실제로 커밋된 기존 결과)
- `experiment/data/download_status.json`: ChEMBL API 수집 `COMPLETE` (`CHEMBL5145`, assay 1,399행, IC50 activity 11,017행)
- `experiment/results/audit_summary.json`: **예비** V600E 통과 3,528행 / 예비 고유 화합물 2,755개.
- 현재 자료는 `PRELIMINARY_NOT_TRAINING_READY` 상태입니다. 이 단계에서 실험적 결합 효능, 임상 효과, 최종 검증된 GNN 성능을 주장하지 마세요.

## 과학적/프로젝트 유의 사항
- BRAF 타겟 `CHEMBL5145`는 V600E 전용 ID가 아닙니다. assay 변이 주석, 분석법, IC50 단위, 중복 구조를 구분합니다.
- 03은 **탐색적** 구조 검증 결과, 04는 **탐색적** GNN 성능입니다. 학습에 쓰는 원본 assay를 수작업/추가 코드로 검토하고 독립 검증을 실시해야 보고서 근거로 사용할 수 있습니다.
- MLP 용해도, ADMET-AI, GNINA 재도킹 및 REINVENT는 **현재 Colab 실행 파일에 포함되지 않았습니다**. 각 단계는 적합한 실제 입력 자료와 PDB 구조를 검증한 후 별도로 구성해야 합니다.
- 최종 보고서는 Solar Pro4가 `skill/screening-report/SKILL.md`를 읽고 작성해야 합니다(본문 11pt, 20쪽 이하).

공식 참고: [Google Colab FAQ](https://research.google.com/colaboratory/faq.html), [RDKit 설치](https://www.rdkit.org/docs/Install.html)
