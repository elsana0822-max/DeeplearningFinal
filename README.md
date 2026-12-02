# DeeplearningFinal

BRAF V600E mutation-positive melanoma: reproducible computational virtual screening using ChEMBL, RDKit, prospective solubility MLP, target-specific GNN, ADMET-AI and GNINA. REINVENT expansion is optional.

**Course submission:** `experiment/` holds real calculation results and plotting data; `skill/` holds the report reproduction instructions; `report/` will hold the final **Solar Pro4** report (DOCX/PDF, <=20 pages, body 11pt).

**Status (2026-12-02):** Target and database metadata research prepared. **No live ChEMBL assay rows downloaded; no ML model, docking, or REINVENT run yet.** No results have been invented.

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
