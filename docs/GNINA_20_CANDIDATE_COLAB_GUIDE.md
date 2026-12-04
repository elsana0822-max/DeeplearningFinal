# GNINA independent 20-compound candidate docking — Colab guide

**Current status:** execution notebook prepared and committed to GitHub. **Candidate GNINA docking itself has not yet been run or validated.**

## Open and run

[10 — BRAF V600E GNINA 20-compound Colab notebook](https://colab.research.google.com/github/elsana0822-max/DeeplearningFinal/blob/main/colab/10_gnina_20_candidate_docking.ipynb)

1. Sign in to Google Colab, choose a **hosted GPU** runtime (`Runtime > Change runtime type > T4 GPU` if available), not local runtime.
2. Run the notebook cells from top to bottom. **No file upload**: it clones `elsana0822-max/DeeplearningFinal` and reads:
   - `experiment/screening/independent_chembl/gnina_pilot/docking_pilot_20_compounds.csv` (20 ID/SMILES pairs)
   - `experiment/screening/independent_chembl/gnina_pilot/pilot_manifest.json`
   - `experiment/original_run_zips/DeeplearningFinal_GNINA_Redocking_Result.zip` (validated 7P3V receptor chain B and 5I4 pocket ligand)
   - `experiment/results/gnina_redocking/verified_redocking_summary.json` (provenance/hash/RMSD)
3. Colab downloads the exact validated GNINA **v1.3.3** binary from the official GNINA GitHub release. It checks missing CUDA 12 shared libraries and installs relevant libraries **only in the remote Colab virtual machine**. The binary is large (~2 GB) and can fail if Colab has insufficient GPU/runtime storage. Docker is not used.
4. RDKit makes **one 3D conformer** per candidate by ETKDGv3, followed by MMFF/UFF optimization. Unspecified stereocenters and protonation/tautomer limitations are logged. Any preparation failures remain failures.
5. Dock 3 compounds first; the notebook saves `DeeplearningFinal_GNINA_20_Pilot3.zip` directly through Colab's `files.download`. If no compound yields a valid scored pose, it stops and does not proceed to the other 17.
6. If pilot succeeds, dock remaining 17 using the same receptor/pocket and validated GNINA configuration. Checkpoints download at 5, 10, 15; final results download as **`DeeplearningFinal_GNINA_20_Final.zip`**. If Colab ends early, preserve the most recent checkpoint and log rather than claiming 20 completed.
7. Upload the **Final ZIP** (or most recent checkpoint with the exact failure) to ChatGPT for independent verification and selective GitHub archival. This final uploading is *not* done by Colab automatically. No Drive OAuth, API token, or password required.

## Pinned modeling settings

| Field | Value |
|---|---|
| Target | human BRAF V600E, PDB `7P3V` |
| Receptor | chain B, preserved from successful reference redocking |
| Docking box | `--autobox_ligand` original 5I4 at auth B:801 |
| GNINA release | `v1.3.3`, validated binary SHA256 from verified summary |
| Seed | 42 |
| Exhaustiveness | 8 |
| Poses requested / compound | 5 |
| CNN scoring | `rescore` |
| Output | per-compound pose SDF, per-ID logs, first pose affinity/CNN score, all pose scores, manifest, partial/failed ID sets |

**Note:** Unlike native 5I4, different molecules cannot be given a meaningful RMSD against the 5I4 crystal pose. Only reference 5I4 redocking has RMSD `0.407596 Å`. Candidate GNINA affinity in kcal/mol and CNN pose score 0–1 are *predictions*, not measured binding energies, inhibition constants or proof of clinical efficacy.

**Candidate selection context:** The pilot was selected from 1,200 bounded ChEMBL molecule-API samples (not all ~2.9 million ChEMBL compounds). The 20 distinct scaffolds were 12 high GNN-prediction, 4 favorable ESOL logS prediction, 4 scaffold-diverse controls. The high predictions are exploratory and can be biased outside model training chemical space. GNINA scores must not be combined naively with GNN/MLP or heterogeneous ADMET outputs.

## If GPU unavailable

Colab free GPU allocation is not guaranteed. Do not attempt to download GNINA and run the entire 20-molecule experiment on a local 16-GB laptop. If hosted GPU is unavailable, stop and retry with Colab GPU later or use the school's GNINA environment. **No actual candidate docking result is claimed until the user-run Colab ZIP is verified.**

## Source documentation
- GNINA README & usage: https://github.com/gnina/gnina
- GNINA release: https://github.com/gnina/gnina/releases/tag/v1.3.3
- PDB: https://www.rcsb.org/structure/7P3V
