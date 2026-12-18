# 보고서용 검증 서지 및 인용 범위 (2026-12-18)

출판사·PubMed·arXiv의 실제 서지 레코드를 대조했다. 이 파일은 보고서 본문이 아니라 참고문헌 근거이다. 문헌은 방법 및 배경의 근거이고 프로젝트의 실험 성능은 별도의 원본 CSV/JSON에서 인용한다.

| 키 | 검증한 서지 | 대조 레코드 및 사용 범위 |
|---|---|---|
| BRAF-structure | Schneider, M., et al. (2022). Structure-Based and Knowledge-Informed Design of B-Raf Inhibitors Devoid of Deleterious PXR Binding. J. Med. Chem. 65(2), 1552–1566. DOI: 10.1021/acs.jmedchem.1c01354. | https://pubmed.ncbi.nlm.nih.gov/34958586/ ; PDB 7P3V 관련 구조 문헌. 초안의 잘못된 제목과 N. S. 이니셜을 사용하지 않는다. |
| resistance | Nazarian, R., et al. (2010). Melanomas acquire resistance to B-RAF(V600E) inhibition by RTK or N-RAS upregulation. Nature 468, 973–977. DOI: 10.1038/nature09626. | https://www.nature.com/articles/nature09626 ; 표적 치료의 획득 내성 사례. 이번 후보가 내성을 극복했다는 근거가 아니다. |
| RF | Breiman, L. (2001). Random Forests. Machine Learning 45, 5–32. DOI: 10.1023/A:1010933404324. | https://link.springer.com/article/10.1023/A:1010933404324 ; RF 원전. |
| GCN | Kipf, T. N., & Welling, M. (2017). Semi-Supervised Classification with Graph Convolutional Networks. ICLR 2017. arXiv:1609.02907; arXiv DOI: 10.48550/arXiv.1609.02907. | https://arxiv.org/abs/1609.02907 ; 원래 GCN 방법. 프로젝트는 분자 그래프 회귀로 응용하므로 원 논문이 동일 pIC50 모델을 검증했다고 쓰지 않는다. |
| ESOL | Delaney, J. S. (2004). ESOL: Estimating Aqueous Solubility Directly from Molecular Structure. J. Chem. Inf. Comput. Sci. 44(3), 1000–1005. DOI: 10.1021/ci034243x. | https://pubmed.ncbi.nlm.nih.gov/15154768/ ; ESOL 자료·방법의 원전. 이 프로젝트의 6-32-16-1 MLP는 자체 구현이며 Delaney 원 논문의 회귀모델과 동일하지 않다. |
| ADMET | Swanson, K., et al. (2024). ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries. Bioinformatics 40(7), btae416. DOI: 10.1093/bioinformatics/btae416. | https://academic.oup.com/bioinformatics/article/40/7/btae416/7698030 ; 플랫폼 원 논문. 실제 실행 버전은 실험 manifest에서 확인. |
| GNINA | McNutt, A. T., et al. (2025). GNINA 1.3: the next increment in molecular docking with deep learning. J. Cheminform. 17, 28. DOI: 10.1186/s13321-025-00973-x. | https://link.springer.com/article/10.1186/s13321-025-00973-x ; 실제 사용한 1.3.3 계열에 맞는 논문. |
| REINVENT4 | Loeffler, H. H., et al. (2024). Reinvent 4: Modern AI–driven generative molecule design. J. Cheminform. 16, 20. DOI: 10.1186/s13321-024-00812-5. | https://link.springer.com/article/10.1186/s13321-024-00812-5 ; 프레임워크 논문. 수행하지 않은 RL은 수행했다고 쓰지 않는다. |
| scaffold | Bemis, G. W., & Murcko, M. A. (1996). The Properties of Known Drugs. 1. Molecular Frameworks. J. Med. Chem. 39(15), 2887–2893. DOI: 10.1021/jm9602928. | https://pubmed.ncbi.nlm.nih.gov/8709122/ ; Bemis–Murcko scaffold 원전. Bentley/MURKSO 오인용을 교체한다. |
| Ro5 | Lipinski, C. A., Lombardo, F., Dominy, B. W., & Feeney, P. J. (1997). Experimental and computational approaches to estimate solubility and permeability in drug discovery and development settings. Adv. Drug Deliv. Rev. 23, 3–25. DOI: 10.1016/S0169-409X(96)00423-1. | https://www.sciencedirect.com/science/article/pii/S0169409X96004231 ; 1997 원전. 2001 재수록 판본 DOI와 혼용하지 않는다. |

기존 NCI PDQ, UniProt P15056, ChEMBL CHEMBL5145, RCSB 7P3V와 RDKit 문서 링크는 `skill/screening-report/references/target_profile.md` 및 원본 자료의 식별 근거로 유지한다. 계산 모델의 훈련/평가 결과와 새로운 계산 후보의 예측값은 구분하고, DOI를 추정하거나 원문 접근하지 않은 전체 본문을 확인했다고 주장하지 않는다.
