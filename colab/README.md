# Colab 원격 실행 안내

개인 노트북(16GB RAM)에 Docker/GNINA/REINVENT/CUDA 환경을 설치하지 않는 방식입니다.

## 노트북 열기
- [01. ChEMBL BRAF IC50 데이터 수집·감사](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/01_chembl_audit.ipynb): **CPU** 런타임, 수집·검증 및 Drive 선택 백업
- [02. GPU 사용 가능 여부 점검](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/02_gpu_check.ipynb): **GPU** 런타임, 장비 점검만

둘 다 GitHub의 코드를 Colab의 **원격 가상 머신**에서 실행합니다. 사용자의 로컬 런타임으로 연결하지 않습니다.

## 결과는 어디에?
GitHub는 코드와 검증된 결과 파일을 보관하는 제출물 저장소이고, Google Drive는 오래 걸린 작업의 중간 결과를 보관하는 선택적 백업 수단입니다.

Colab의 `/content`는 임시 저장공간이므로 연결이 끊어지면 소실될 수 있습니다. 01 노트북 마지막 셀에서 `SAVE_TO_DRIVE = True`로 변경해야 Drive에 보관합니다. Drive에 접근 권한을 부여하면 노트북의 코드가 Drive 파일에 접근할 수 있으므로 코드 검토 후 허용하세요. 인증정보는 GitHub/노트북에 넣지 않습니다.

실제 GNN/GNINA/REINVENT 실행용 노트북은 **아직 구현되지 않았으며**, ChEMBL 데이터 검증 후 추가할 예정입니다. 01 노트북은 기존 `src/fetch_chembl.py`, `src/audit_chembl.py`, `src/visualize_audit.py`를 재사용합니다.

참고: https://research.google.com/colaboratory/faq.html
