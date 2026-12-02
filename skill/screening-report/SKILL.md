---
name: screening-report
description: Reproduce and audit the BRAF V600E drug-discovery report from verified experiment files; stop if evidence is missing.
---

# Scope

Solar Pro4 must write the final deep learning course report about computational BRAF V600E inhibition in mutation-positive melanoma. Read `references/target_profile.md` and `experiment/data/research_evidence.csv` (paths from project root), and take **numeric experimental claims only from validated experiment outputs**.

## Paths from repository root

- `experiment/data/download_status.json` — must be COMPLETE for ChEMBL data claims.
- `experiment/results/audit_summary.json`, `counts.csv`, `braf_ic50_full_audit.csv`, `v600e_preliminary_ic50.csv` — generated only after successful retrieval/audit.
- `experiment/results/model_metrics.csv`, `screening_scores.csv`, `final_candidates.csv` — **future planned outputs**, not available yet. Never claim to have read them before they exist.
- `experiment/figures/` — genuine matplotlib plots linked to source rows.
- `src/` — reproducible code; `report/final.docx` — destination for final report.

## Mandatory stop and reproducibility rules

1. Confirm Solar Pro4 identity and read this entire SKILL.md before writing.
2. Validate `download_status.json` = COMPLETE, source counts, audit summary, CSV stage totals and any input ID/finished/failed ID sets.
3. Stop report generation if experimental input, required metrics, output, provenance, or figure is absent. List missing items. **Do not invent** model accuracy, chemical structures, scores, docking poses, counts or references.
4. Always record failed runs, exclusions and reasons. Never present uncertainty as success.
5. Distinguish BRAF WT, V600E and other/unknown variants. `PASS_PRELIMINARY` is a prefilter, **not** a clean GNN training set.
6. A new clone and Solar session must yield matching candidate IDs, stage counts and cited figure provenance; identical prose is not required.
7. To improve style, **edit this Skill and regenerate**, do not silently rewrite the output by hand.

## Report instructions

Korean natural scientific prose, body **11 pt** exactly, no more than **20 pages**, DOCX/PDF; keep concise, maximize informative matplotlib plots and tables.

Required content: disease/target and PDB justification; ChEMBL data quality, model choice and compute constraints; RDKit Ro5/scaffold funnel; MLP solubility, target-specific GNN activity, ADMET-AI, GNINA (only when actually computed); top candidate IDs/structures/SMILES/RDKit drawings; REINVENT method and comparison only if run; scientific limitations and cited sources.

Every quantitative statement must map to an evidence file and processing code. Explain data leakage/scaffold split, sample counts, hyperparameters, model/checkpoint versions, scoring directions and appropriate error analysis. pIC50 and logS differ from GNINA affinity/CNN pose score and ADMET endpoint probabilities; never add raw scores from different scales. Predicted signals are not experimentally demonstrated binding, efficacy or safety.

## ChEMBL details

`CHEMBL5145` represents the human BRAF parent protein, *not* only V600E. Distinguish assay-level mutation metadata from description-only evidence and unresolved variants per `src/audit_chembl.py`. Confirm biochemical assay type, canonical SMILES and duplicate policy before final GNN labels. GNINA PDB 7P3V ligand 5I4 should first be redocked to validate the binding pocket.

Never upload access tokens, secrets or personally identifying local paths.
