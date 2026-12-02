# Data status

`research_evidence.csv` contains curated **metadata and links**, not ChEMBL activity measurements or model predictions.

`download_status.json` remains NOT_RUN until `python src/fetch_chembl.py` completes successfully on a machine with Internet access. The preparation environment has retrieved zero ChEMBL activity rows.

The script writes `raw/target.json`, `raw/assays.jsonl`, `raw/ic50_activities.jsonl` only on full retrieval. `raw/` is ignored by git because it can be large; retain provenance and commit processed results once audited.

Do not treat preliminary records as a ready-to-train GNN dataset.
