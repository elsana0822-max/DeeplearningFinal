# 보존된 과거 문서 — 현재 상태 판단에는 사용하지 않음

GitHub의 d99d05a 커밋까지 반영한 수정 전 전문이다. 최신 상태는 `docs/RESUME_CHECKPOINT_2026-12-05.md` 및 각 성공 매니페스트를 따른다.

---

## Verified GNINA original-archive completion and fresh-checkout audit (2026-12-05)


**최신 재검산(2026-12-05):** `47530764455`번 GitHub Actions의 `final_submission_preflight.py`에서 **71개/71개 통과**, ChEMBL API 편의표본 규칙·선별 리드 2개 출발 Mol2Mol(20개 유사체)·새 유사체 GNN/MLP/ADMET(104특성·결측0)까지 검사. 이 검증은 **Solar Pro4 최종 보고서 작성·새 Solar 세션 재생 시험을 대신하지 않음**. https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47530764455

## 2026-12-05 evidence correction: ChEMBL convenience subset and lead-centered Mol2Mol

**ChEMBL 3,000-sample methodology is explicit:** original input was the **first six contiguous ChEMBL molecule-API pages**, 500 records each (offsets 0–2500), **NOT a random or representative sample of the ~2.92M database**. This was a CPU/API budget choice (16GB notebook); selection bias is a real limitation. Actual filtered counts: 3000→2541 eligible→1200 screened molecules (912 scaffolds), max2 per Murcko scaffold. [Exact source code, exclusions and report-ready explanation](docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md).

**Actual selected-lead expansion now added:** official REINVENT4 Mol2Mol v4.8 pretrained generator was given **CHEMBL7312 and CHEMBL266979 as the two input seed SMILES**. 48 samples requested per lead, 80 model output rows, **20 project-novel qualified analogues across 14 Murcko scaffolds (13+7 per seed)**. [Evidence and report wording](docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md), [authentic outputs](experiment/results/reinvent4_lead_mol2mol/), [real successful hosted CPU run](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47528908018). These add to 74 unconditional RNN and 58 BRAF train-adapted RNN molecules, giving **152 distinct generated structures** (all distinct from project 1200 and strict469; not necessarily globally novel). This is a generative chemical-space expansion, not proven BRAF inhibitors or newly GNINA-docked compounds.

**Handoff ZIP now on GitHub:** [Public-share version without the privately supplied lecture PDF](handoff/BRAF_V600E_2026-12-05_GitHub_인수인계_표본근거_보완.zip); the locally downloadable complete ZIP contains the lecture material. The exact ZIP files are different; do not claim that the original complete private package was uploaded byte-for-byte.

---


**최종 pre-Solar 검산 71/71 통과 (2026-12-05):** 새 GitHub Actions checkout에서 원본 모델·원본 도킹 SDF·ID·예측 지표·REINVENT4 공식 RNN prior 및 BRAF train-only TL checkpoint·생성 물질 74/58개 모델 예측·ADMET 생성74개·실제 그림을 검산했으며, `experiment/results/final_submission_precheck/READINESS_STATUS.json`의 `status`는 `READY_FOR_SOLAR_SOURCE_EVIDENCE_NOT_FINAL_SUBMISSION`, `tests=passed=71`. **유일한 현재 경고는 Solar Pro4 최종 보고서 미생성**이다. 다만 이 검산은 새 환경에서 모든 GNINA 후보를 새로 도킹했다는 증거는 아니며, Solar 새 세션 재생 시험도 아직 미실시다. [성공한 실행](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47523414559).


## Final pre-Solar CPU research readiness — REINVENT4 prior + BRAF TL (2026-12-05)

**Current verified work:** original BRAF 469 strict structures, RF baseline/GCN GNN/ESOL MLP/ADMET-AI/GNINA 20/20 (100 true SDF poses), biased ChEMBL independent library 1,200, exploratory top 2 priorities (CHEMBL7312 and CHEMBL266979); **fresh CPU RF/GNN/MLP actual retraining** complete with test MAE within 0.0002 of original. The course grades model architecture diversity **30 points**; [actual diversity and 16-GB hardware mitigation](docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md).

**Official REINVENT4 RNN extra-credit work actually done:**
- Official pretrained PubChem v4.8 RNN prior: 96 requested → **91 output** → **74 structure/novelty/Ro5/scaffold-qualified molecules**, 72 scaffolds. These 74 received GNN+MLP and ADMET-AI v2.0.1 predictions (104 output columns, **0 missing**). Actual image/Matplotlib figures: `experiment/results/reinvent4_cpu/figures/`.
- **BRAF train-split-only REINVENT4 transfer learning:** 293 active-associated train SMILES only (pIC50≥7), 14 validation SMILES, 45 held-out test excluded; **2 epochs, batch32, seed42**, actual adapted RNN checkpoint archived. **77 samples → 58 qualified new candidate structures / 56 scaffolds**; original BRAF GNN/ESOL MLP used for 58 real predictions. Compare two generative runs but **do not count them as two independent generative architectures**. No RL, generated-compound target bioassay or generated-compound GNINA docking claimed.

**Reproducibility:** original **114** checks and fresh source **78** passed; submission readiness script `scripts/final_submission_preflight.py` verifies original 98-file GNINA archive, source IDs, real model retraining, generated prior+TL and reports `READY_FOR_SOLAR_SOURCE_EVIDENCE_NOT_FINAL_SUBMISSION`. Details [handoff](docs/PROJECT_HANDOFF_2026-12-05.md), [Solar-only execution guide](report/SOLAR_PRO4_EXECUTION_GUIDE.md).

**Remaining user-exclusive final phase:** Solar Pro4 must read the Skill, actually create `report/final.docx` (Korean 11pt <=20 pages) and a *new* Solar session must independently reproduce the result. Source integrity does not replace this step. All generated molecule bioactivity, ADMET and docking scores are computational estimates, not measured efficacy.

---


**The original final GNINA result ZIP and all 98 extracted source files are now committed to GitHub**: [Exact user ZIP](experiment/original_run_zips/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip), [all original ligand/receptor SDFs, output and failure logs](experiment/results/gnina_candidates_20/final_original/), [SHA256 manifest](experiment/results/gnina_candidates_20/final_original/RESTORATION_MANIFEST.json). Archive hash is `4efab4bffc2ccc3d29329c2c14ae7042e7273e7575dbfe1fd333ba54dc87d2a0`. `python scripts/restore_gnina_final.py` restores and checks all **20 docked molecules / 100 original scored poses**.

**Observed GitHub fresh-checkout pre-Solar verification succeeded**: source 82-file restores and **114 original integrity checks**, followed by **78 additional pre-Solar cross-stage checks**, including ID/SMILES, fixed-screen library 1,200, candidate poses 20x5, shortlist 2 and input hashes. [Verified workflow run](https://github.com/elsana0822-max/DeeplearningFinal/actions/runs/47520567951) and [machine-readable result](experiment/results/pre_solar_validation/pre_solar_validation.json). Earlier failed workflow runs are historical; later succeeding run supersedes them.

**Scope of verification:** byte-identity and output consistency from a fresh checkout, **not independent full GNN/MLP retraining, ADMET re-inference, prospective redocking or a fresh Solar Pro4 report replay**. The final Solar-authored report is still pending.

---

## Latest handoff for teammates / other AI (2026-12-05)

**Start here:** [Comprehensive project handoff — 2026-12-05](docs/PROJECT_HANDOFF_2026-12-05.md) (supersedes the 2026-12-02 status). It includes the professor's assignment, strict ChEMBL 469, RF/GNN/ESOL MLP/ADMET evidence, independent 1,200 ChEMBL candidates, successful GNINA reference redocking and 20/20 candidate docking/100 poses, CPU selection of CHEMBL7312 and CHEMBL266979, exact criteria/limits, file manifests and next-step instructions. **The final Solar Pro4 report is still pending.**

---

## Latest CPU-only multimodel candidate comparison (2026-12-05)

**Actual prospective 20-compound GNINA docking finished 20/20 (100 scored poses)**. A separate **CPU-only decision-audit** of 20 ID/SMILES-aligned **GNN pIC50, ESOL MLP predicted logS, ADMET-AI endpoints, GNINA empirical affinity, and CNN pose** was run successfully via [GitHub Actions](https://github.com/elsana0822-max/DeeplearningFinal/actions/workflows/compute_final_shortlist.yml). It uses **seven transparent but uncalibrated exploratory evidence flags**, not an invalid addition of heterogeneous raw scores.

**Two provisional computational follow-up priorities**: [CHEMBL7312](experiment/screening/independent_chembl/gnina_pilot/final_selection/balanced_followup_shortlist.csv) (better predicted solubility/QED and several safety-model signals) and **CHEMBL266979** (stronger GNINA affinity/CNN pose, better geometry contact overlap with native 5I4 pocket). Stricter threshold sensitivity retains only CHEMBL266979; the main criteria retain two; relaxed criteria retain three. **No experimentally validated BRAF inhibition or safety**. The independent library covered fixed first 3,000 ChEMBL API molecules, not the full chemical universe. See [detailed candidate-selection report](docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md) and [actual generated figures/results](experiment/screening/independent_chembl/gnina_pilot/final_selection/).

Remaining: human scientific review/structural ambiguity checks, full FinalAfterRetry ZIP/SDF source deposition, optional REINVENT expansion, **Solar Pro4** final report generation (11pt, ≤20 pages), and fresh-clone reproduction check. **No Docker/GPU required for the shortlist analysis.**

---

## Verified GNINA full-candidate retry (2026-12-05)

After the initial 20-compound GNINA experiment succeeded for 13 molecules and failed during **RDKit 3D ligand preparation** for seven, the student executed [Colab 11](colab/11_retry_7_gnina_ligand_preparation.ipynb) with a **2,000-iteration MMFF** retry for those seven. The actual user-uploaded `RetryPilot` and `FinalAfterRetry` ZIPs were independently inspected.

**Final result: 20/20 successful GNINA candidate dockings, 0 failures, 100 scored 3D poses (5 per molecule).** The 13 original successful rows, SDFs, logs, and 65 pose scores were preserved unchanged; the seven newly scored candidates all converged at MMFF maxIters=2,000. Full run and checksums: [verified GNINA retry manifest](experiment/results/gnina_candidates_20/validated_retry_2026-12-05.json). [All 20 actual GNINA scores](experiment/results/gnina_candidates_20/candidate_docking_results_final_after_retry.csv) and [GNN/MLP/ADMET + GNINA ID-matched table](experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv) are now in GitHub. The original results ZIP/SDF binary artifacts still need full repository deposition for complete independent replay.

**Next steps:** scientifically defensible multi-model shortlist and structure analysis, optional REINVENT, reproducibility dry run, then Solar Pro4 final report (11pt, 20 pages max). GNINA scores are computational predictions, not measured drug effectiveness.

---

## Latest verified GNINA candidate result (2026-12-05)

**Actual 20-compound prospective docking pilot:** GNINA v1.3.3 was executed on all 20 previously selected independent BRAF candidate structures. **13 successful compounds / 65 scored poses**, **7 ligand preparation failures** at RDKit MMFF/UFF max 300 iterations (these 7 never reached GNINA). The five Colab ZIP checkpoints were reopened and reconciled. The 20-row result table, 65-pose score table, and verified GNN/MLP/ADMET + docking scorecard are archived in GitHub. Full binary SDF and all checkpoint ZIPs are still retained separately in the user-provided files, not yet fully deposited in this repository.

**Next Colab step:** [11 — retry only the seven failed ligand preparations](colab/11_retry_7_gnina_ligand_preparation.ipynb), uploading the original `DeeplearningFinal_GNINA_20_Final.zip` once. Independent RDKit re-embedding and 2,000-iteration optimization converged for all 7 structures on a test CPU; GNINA docking for them **has not yet been rerun**. Full verified outcome details: [2026-12-05 GNINA pilot audit](docs/GNINA_20_RESULTS_2026-12-05.md).

The 20 selected structures remain exploratory screening candidates, not demonstrated BRAF inhibitors or final selected drugs. The final Solar Pro4 DOCX/PDF report is **still not generated**.

---

## Independent ChEMBL candidate-library result (2026-12-04)

**Actually completed by GitHub Actions:** The official general ChEMBL molecule API returned **3,000 structures**, and CPU-only RDKit filtering (valid single organic molecules, Ro5 violations ≤1, ring-containing Murcko scaffold, at most 2 per scaffold) selected **1,200 different structures across 912 scaffolds**. Previously BRAF-tested molecules were excluded by exact ChEMBL ID and RDKit-canonical SMILES against the pinned Codex ChEMBL37 BRAF activity snapshot. These molecules are **independent screening INPUTS only, not proven BRAF inhibitors or new drugs**. Full [library source/conditions](experiment/screening/independent_chembl/library_manifest.json), [per-molecule candidate data](experiment/screening/independent_chembl/candidate_library.csv) and [audit report](docs/INDEPENDENT_CH_EMBL_LIBRARY.md) are in GitHub. This is a *fixed-offset, biased 3,000-compound sample*, not the whole 2.9 million ChEMBL corpus.

GNN/MLP independent-candidate inference is a **separate following experiment** using actual saved 469-compound model checkpoints and is not automatically implied by successful library construction. An automatically invoked CPU inference workflow is tracked under [GitHub Actions](https://github.com/elsana0822-max/DeeplearningFinal/actions/workflows/infer_independent_candidates.yml); its results must be validated before reporting prediction counts/values.

---

## Current CPU work and reproducibility (2026-12-04)

- Six complete **user-run** Codex/RF/GNN/ESOL-MLP/ADMET/GNINA result ZIPs are now tracked in [experiment/original_run_zips](experiment/original_run_zips). On a fresh clone, run `python scripts/restore_and_verify.py` then `python scripts/verify_all.py`. A clean-directory test restored **82 artifacts** and passed **114 of 114** checks. This verifies file/data coherence, not experimental efficacy.
- [Four verified Matplotlib figures](experiment/figures) can be regenerated using `python src/render_verified_figures.py` after restore; figure-to-source SHA256 mapping is in `experiment/figures/FIGURE_PROVENANCE.csv`.
- [Retrospective BRAF RDKit pilot](experiment/screening/README.md): 25,898 historical BRAF activity rows → 8,733 valid distinct single-fragment structures → 6,513 Ro5-pass, non-training, ring-containing structures → 3,365 representative structures (2,616 scaffolds). **These compounds already have BRAF measurements and are not new hits.**
- [Separate ChEMBL general molecule CPU sampling](.github/workflows/build_independent_library.yml) is configured to sample fixed API record windows, exclude **all 8,864 known BRAF-tested IDs** and matching structures from the pinned Codex ChEMBL37 snapshot, and save only genuine candidate-list files after successful API calls. The first attempt hit an HTTP 500 on ChEMBL historical activity pagination; the revised job uses the local pinned BRAF exclusion snapshot. **Do not assert the independent library exists until candidate_library.csv and library_manifest.json report COMPLETE.**
- After a successful candidate-library run, [Colab 10](colab/10_independent_gnn_mlp_cpu.ipynb) can restore the saved checkpoints and predict *new library* pIC50 and logS via hosted remote CPU, without extra Google Drive account connection. It has **not yet produced actual candidate predictions**.
- **Still unfinished:** candidate GNINA docking, ADMET on new candidates, final structure selection, optional REINVENT, and Solar Pro4 final DOCX/PDF. Strict core task remains to conduct genuine virtual screening on independent structures.

---

## Latest verified status (2026-12-04)

**Update after the historical 2026-12-02 status below.** The following experiments were actually run in Colab and checked from user-uploaded ZIPs: strict BRAF V600E 469-compound **Random Forest** comparator (test MAE 0.831796), **GCN GNN** activity model (test MAE 0.840512), **ESOL MLP** solubility model (ESOL test MAE 0.872921 logS; BRAF 469 values are predicted, not measured), and **ADMET-AI v2.0.1** predictions (469 SMILES × 104 output properties). Their source and metrics are recorded under `experiment/results/`.

**GNINA reference-ligand redocking succeeded on 2026-12-04:** PDB `7P3V` chain B, ligand `5I4` (B:801); GNINA v1.3.3, seed 42, exhaustiveness 8, `--num_modes 5`; rank-1 pose **RMSD 0.407596 Å** vs chosen project threshold **2 Å**, GNINA affinity **−12.48 kcal/mol**, CNN pose score **0.9948**. The actual result ZIP was independently rechecked against all five SDF poses. See [successful GNINA redocking evidence](experiment/results/gnina_redocking/SUCCESS_NOTE_2026-12-04.md) and [previous failure record](experiment/results/gnina_redocking/FAILURE_NOTE.md).

**Important unfinished work:** Actual independent-molecule virtual screening, larger-scale candidate docking, model-score integration and final ranked structures, optional REINVENT chemistry-space extension, deposition of full per-compound CSV/SDF/figures/checkpoints (currently some remain in the original user-uploaded ZIPs), and final Solar Pro4 report. Do **not** claim those stages succeeded.

---

# DeeplearningFinal

BRAF V600E mutation-positive melanoma: reproducible computational virtual screening using ChEMBL, RDKit, prospective solubility MLP, target-specific GNN, ADMET-AI and GNINA. REINVENT expansion is optional.

**Course submission:** `experiment/` holds real calculation results and plotting data; `skill/` holds the report reproduction instructions; `report/` will hold the final **Solar Pro4** report (DOCX/PDF, <=20 pages, body 11pt).

**Status (2026-12-02):** Official ChEMBL `CHEMBL5145` activity retrieval has **completed** for an initial broad audit (`experiment/data/download_status.json`). The broad preliminary filter yields **3,528 activity rows / 2,755 unique molecules**, **not** a finalized V600E training set. Independently, a Codex stage-1 stricter dataset was reviewed from a user-provided ZIP: **499 V600E activity rows / 472 unique chemical structures**, based on stronger assay/variant criteria. Its raw CSV is not yet in this repository; details in [Codex stage-1 review](docs/CODEX_STAGE1_REVIEW.md). **No final GNN/MLP/ADMET/GNINA/REINVENT results have been validated.**

## Quick start

Use Python 3.11/3.12 on a networked computer.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe src/fetch_chembl.py
.\.venv\Scripts\python.exe src/audit_chembl.py
.\.venv\Scripts\python.exe src/visualize_audit.py
```

Linux/macOS: use `.venv/bin/python` instead of `.venv\Scripts\python.exe`.

The downloader paginates official ChEMBL assay + IC50 records for target `CHEMBL5145`. It marks downloads COMPLETE only after **all** pages were retrieved, exits nonzero on failures, and saves no made-up data. Raw responses in `experiment/data/raw/` are gitignored due to size. Audit results, counts, statuses and provenance can be committed for professor reproduction.

**Important:** BRAF CHEMBL5145 represents the *parent protein*, not V600E alone. The audit distinguishes mutation-specific annotations from description-only or unknown variant assays. `PASS_PRELIMINARY` is NOT a validated GNN training dataset. Review assay descriptions, cell-vs-biochemical assays, structures and duplicates, then use scaffold splits before training.

## Planned next experiments (not yet executed)
1. Run full ChEMBL download, audit assay provenance and construct validated V600E IC50 training/test table.
2. Prepare candidate library and RDKit Ro5/scaffold selection, documenting excluded candidates.
3. Train/test solubility MLP and BRAF activity GNN, record actual performance/uncertainty.
4. Run ADMET-AI and GNINA. Redock PDB 7P3V co-crystal ligand (5I4) before candidate docking.
5. Investigate optional REINVENT structure-space expansion within compute limits.
6. Plot true results, then ask Solar Pro4 to read `skill/screening-report/SKILL.md` and generate `report/final.docx`. On missing outputs, report generation MUST stop.

See `CHEMBL_RESEARCH_SUMMARY.md`, `skill/screening-report/references/target_profile.md` and `OPEN_CODE_START.md`.


## Strict Codex data — Colab without Drive connection

For the manually reviewed strict V600E source, use [Colab 05: scaffold-held-out RF baseline](colab/05_codex_strict_rf_baseline.ipynb) and its small stage-1 ZIP supplied in the project chat. See [Colab instructions](colab/README.md). Older 03/04 experiments use the wider preliminary dataset and must not be mixed with the stricter definition. The RF model is an exploratory non-deep-learning comparator, not the required final GNN.


## Lead Mol2Mol 20-analogue scores/ADMET completed

**생성된 20개 화합물 전체에 실제 후속 모델 추론까지 완료했다.**

- `experiment/results/reinvent4_lead_mol2mol/generated_GNN_MLP_predictions.csv` 및 `generated_prediction_manifest.json`: 실제 저장된 BRAF GCN/GNN과 ESOL MLP checkpoint로 **20개 모두 예측**, GNN pIC50 **9.139–10.350**, MLP logS **−5.194~−1.971**. 신규 측정값 아님.
- `experiment/results/reinvent4_lead_mol2mol/generated_GNN_MLP_ADMET_predictions.csv` 및 `generated_ADMET_manifest.json`: **ADMET-AI v2.0.1, 20개×104 출력 속성, 결측 0** 실제 추론 성공. 104개 모델을 사용한 것이 아니다.
- `report_figures/mol2mol_20_vs_own_seed_predicted_deltas.csv` 및 `comparison_manifest.json`: 각 생성물에 실제 원본 seed `CHEMBL7312` 또는 `CHEMBL266979`의 예측값을 ID로 연결. **자신의 seed보다 GNN 예측 pIC50가 높은 9개**, MLP 예측 logS가 높은 **6개**, **두 지표 모두 예측값이 높은 4개**. 이 4개의 pIC50 예측차는 **0.032~0.096** 수준으로 기존 GNN test MAE **약 0.84**보다 훨씬 작으므로 실제 약효 개선의 과학적 증거로 해석할 수 없음.
- `report_figures/`의 생성물 2D 구조 그림·Tanimoto 유사도–예측 차이 그래프·두 seed와 GNN–logS 비교 그래프도 실제 데이터 SHA에 근거해 작성. **신규 유사체의 GNINA 도킹은 수행하지 않았다.**

**보고서 표현:** “선별 구조를 직접 입력한 REINVENT Mol2Mol 조건부 생성으로 20개의 프로젝트 내부 신규 유사체를 확보하고, 기존 활성·용해도·ADMET 모델로 탐색적 예측을 비교하였다. 일부 유사체의 예측값은 출발 구조보다 높았지만, 차이는 모델 일반화 오차 및 화학공간 외삽을 고려할 때 실제 활성이 개선됐다는 증거가 아니며, 후속 도킹·실험 검증을 수행하지 않았다.”

