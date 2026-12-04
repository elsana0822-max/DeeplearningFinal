# Screening library distinction and reproducibility

## Historical BRAF **retrospective pilot** (finished; *not* new discovery)
- Original data: Codex 2026-12-02 `CHEMBL5145` BRAF activity records **25,898 rows** in the user-provided project ZIP.
- RDKit single-component, chemically valid distinct SMILES from those rows: **8,733**.
- Exclude **all 469 structures** used in the prior RF/GNN development set by exact RDKit-canonical isomeric SMILES.
- Ro5 violations ≤1, non-empty Bemis–Murcko scaffold: **6,513** eligible distinct molecules.
- Per scaffold select max **2** by deterministic ordering, leaving **3,365** molecules covering **2,616** scaffolds; overlap with 469 development structures: **zero**.
- Files: `braf_historical_scaffold_pilot.csv.gz` (gzip-compressed UTF-8 CSV), `braf_historical_pilot_counts.json`, `historical_pilot_funnel.png`. Read with Python `pandas.read_csv('...csv.gz')` or 7-Zip.
- **Not novel-to-BRAF hits:** their source was already BRAF-related experimental activity; no new activity, ADMET or GNINA prediction performed on this pilot.

## Separate **new-to-BRAF** ChEMBL library (online CPU collection)
- Source code: `src/build_candidate_library.py`; GitHub Actions: `.github/workflows/build_independent_library.yml`.
- The script scans fixed windows from the official **general ChEMBL molecule API** plus a **pinned locally archived historical CHEMBL5145 Codex ChEMBL37 dataset** for BRAF-tested ID and structure exclusions (no fragile remote BRAF target re-download). Excludes any candidate with an old BRAF-targeted molecule ID **or** identical RDKit-canonical structure.
- Filters: valid single-component organic small molecule; ≤1 Ro5 violation; nonempty Murcko scaffold; max 2 representatives per scaffold; max 1,200 for GPU-economical candidate pilot. Log all counts, source API URLs and errors.
- **Sampling bias:** fixed API windows are neither random nor representative of the entire 2.9M ChEMBL corpus. A new-to-BRAF compound need not be a novel molecule or inhibitor.
- Success creates `experiment/screening/independent_chembl/{candidate_library.csv,library_manifest.json,library_funnel.png}`. Failure records `failure.json`, **never fake candidate records**.
- Prediction and docking remain **not done** on this new-to-BRAF library until actual model application.

## Model input, label leakage and claims
Never use a held-out model-development/test structure to claim a discovered hit. All `CHEMBL5145` activity history used to *exclude* known BRAF molecules from prospective candidate screening. Do not rank solely by Ro5, which is a physicochemical heuristic (not measured potency). Use RDKit identifiers for provenance and real GNINA pose/score outputs for final candidate selection.
