# GNINA 7P3V / 5I4 reference-ligand redocking — SUCCESS (2026-12-04)

**Source:** user uploaded `DeeplearningFinal_GNINA_Redocking_Result.zip` containing `redocking_manifest.json`, `5i4_bound_B_801.sdf`, `5i4_redocked.sdf`, `gnina_stdout.txt`, `gnina_version.txt`, `receptor_B.pdb`, `7p3v.pdb`.

**Result:** `PASS_REDOCKING_TOP1` in original run manifest. GNINA v1.3.3 exited with code **0** and generated **5** docking poses. The first-ranked pose reproduces the reference crystal ligand pose with symmetry-aware, no-alignment heavy-atom RMSD **0.407596 Å**, below the chosen project threshold of **2 Å**.

## Raw GNINA pose data

| Pose rank | RMSD Å | Affinity (kcal/mol) | CNN pose score | CNN affinity |
|---|---:|---:|---:|---:|
| 1 | **0.407596** | **−12.48** | **0.9948** | 9.115 |
| 2 | 1.994537 | −10.84 | 0.9897 | 8.930 |
| 3 | 2.724202 | −12.30 | 0.9848 | 8.761 |
| 4 | 2.847226 | −11.15 | 0.9626 | 8.389 |
| 5 | 8.370263 | −10.25 | 0.4629 | 8.019 |

**Command:** GNINA `--seed 42 --exhaustiveness 8 --num_modes 5 --cnn_scoring rescore`, receptor chain B of PDB `7P3V`, ligand 5I4 from auth chain B residue 801 used for autoboxing. Official GNINA v1.3.3 Linux asset `gnina.cuda12.8.static` was used. Runtime manifest reports 148.6 s for docking, not including all environment preparation.

## Independent checks of the actual ZIP

1. Read `redocking_manifest.json` and `gnina_stdout.txt`, confirmed score consistency for rank 1 and command success.
2. Used RDKit v2025.09.4 to parse the reference SDF and all **five** redocked SDF molecules. Each has **37 heavy atoms**, with valid conformer.
3. Recomputed `rdMolAlign.CalcRMS(redocked, reference, maxMatches=10000)` independently. RMSD matches the original manifest for all five poses to floating-point tolerance.
4. File hashes and full results provenance stored in `verified_redocking_summary.json`.

## Clarification on how the successful Colab rerun was obtained

**User-reported chronology (reported 2026-12-05):** A separately pasted CUDA repair cell produced another error. After Colab GPU/session problems, the user later reran their existing code without that **extra pasted repair cell** and obtained the independently verified 5I4 redocking ZIP. **Which notebook number and exact notebook revision ran successfully were not confirmed by the user.** The earlier error screenshot and subsequent assistance point to the 09 reference-redocking workflow, but this identification is a **conversation-based inference**, not proof of the successful execution's code revision. The manual repair cell must not be described as the proven fix. A changed hosted-runtime library configuration is possible, but the precise cause and whether any built-in dependency handling ran are unknown.

The pose RMSD, GNINA output scores, settings, and original SDFs are verified independently of this environment-history ambiguity. For reproduction, first test the documented workflow on the actual allocated runtime and record `nvidia-smi`, GNINA `--version`, `ldd`, package versions, and any remedial steps **actually executed**.

## Historical failures that preceded this success

On 2026-12-02 the original GNINA `--version` step failed due to `libcudart.so.12` missing. A subsequent Colab GPU allocation limitation and then a Python `Path` NameError in a separate results-packaging cell occurred. These **environment/workflow errors** did not produce docking scores. Later the user re-ran the GNINA workflow and supplied the ZIP with this successful reference-ligand validation. The original failure note `FAILURE_NOTE.md` must stay in the repository as an audit trail.

## Limits / further steps

- **This validation is ONLY reference ligand redocking, not prospective virtual screening.** It does not establish novel candidate hits, BRAF inhibition, biological efficacy, ADMET safety or mutant selectivity.
- Docking all 469 molecules previously used for RF/GNN training would not alone be discovery of new ChEMBL chemicals. Obtain a **non-training candidate library** and apply reproducible Ro5/scaffold diversity rules, small GNINA batch pilot, then scale.
- The user-uploaded ZIP includes the actual reference/docked SDF and receptor PDB. **Those raw files are not yet committed to this repo**, so a fresh clone needs the preserved ZIP or re-download/re-execution. Do not equate this short validated metadata summary with full raw artifact deposition.
- GNINA release and RCSB PDB used here: https://github.com/gnina/gnina , https://www.rcsb.org/structure/7P3V .
