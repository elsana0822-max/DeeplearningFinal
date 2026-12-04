# Independent ChEMBL candidate-library audit (2026-12-04)

## Confirmed actual API outcome

`experiment/screening/independent_chembl/library_manifest.json` reports
**COMPLETE_LIBRARY_CONSTRUCTION_NOT_ACTIVITY_SCREENING**. The real ChEMBL
molecule API provided **3,000 rows** from
the fixed offsets 0, 500, 1,000, 1,500, 2,000 and 2,500. These are *not*
an exhaustive, unbiased search of ChEMBL's millions of molecules.

- Excluded BRAF activity history IDs and exact canonical structures from
  the pinned Codex ChEMBL37 historical sample: `8,864` BRAF-known molecule IDs
  and `8,731` canonical structures.
- Ro5 violations ≤1; valid single organic molecular fragment; nonempty Murcko
  scaffold; **max 2** representatives per scaffold. Every candidate has an
  original ChEMBL molecule identifier and a canonical structure.
- `2,541` source molecules passed physicochemical/structure QC before diversity quota.
- **`1,200` independent molecules** retained, spanning
  **`912` Murcko scaffolds**, all with
  `biological_activity=UNMEASURED_IN_THIS_PIPELINE`.
- Actual source CSV SHA256: `4d58e760e706e54cc2cabb37f297a9ef3ae178715d3dd84a0de98241d1aba367`.
- Details, API URLs and exclusions recorded in `library_manifest.json`.

## Source filtering audit counts

| Stage / reason | Number |
|---|---:|
| General ChEMBL molecule API rows sampled | 3000 |
| Ro5 violation >1 | 243 |
| Matched known BRAF-tested molecule | 6 |
| No ring / Murcko scaffold | 29 |
| Invalid, multicomponent or nonorganic structure | 134 |
| Not small molecule | 47 |
| Eligible before scaffold quota | 2541 |
| Selected independent candidate set | 1200 |
| Murcko scaffolds in selected set | 912 |

## Scientific limits

- **Candidate = selected for computation, not a BRAF inhibitor / validated new drug.**
- Historical BRAF-known molecules were excluded **relative to the pinned ChEMBL37 dataset**, not every possible unpublished assay or future ChEMBL release.
- Selection offsets are the early parts of the current molecule API, so
  early ChEMBL IDs and chemical classes can be overrepresented.
- No activity GNN, ESOL-MLP, ADMET-AI or GNINA scores for these `1200` independent
  candidates existed **at library-construction time**. Later model runs must have
  their own manifest and be separately validated.
- No raw activity values for these `1200` should be invented or
  sourced from the 469 historical model-development compounds.

## Next step

Use `src/infer_candidate_models.py` (hosted CPU Actions/Colab notebook
`colab/10_independent_gnn_mlp_cpu.ipynb`) to apply existing
GNN and ESOL-MLP checkpoints to the independent 1,200-compound library;
write actual prediction CSV and provenance. Then assess ADMET and GNINA docking
on a bounded structure-diverse subset, without declaring efficacy.
