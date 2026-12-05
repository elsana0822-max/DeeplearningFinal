> **Resolved as of 2026-12-04 (historical error retained):** A subsequent user-run Colab GNINA v1.3.3 redocking succeeded, with top-ranked 5I4 heavy-atom RMSD **0.407596 Å**, GNINA affinity **−12.48 kcal/mol** and CNN pose score **0.9948**, independently verified from original SDFs. See [SUCCESS_NOTE_2026-12-04.md](SUCCESS_NOTE_2026-12-04.md) and [verified_redocking_summary.json](verified_redocking_summary.json). This former missing-`libcudart.so.12` preflight error is **not** the final project status.

---

## Subsequent user clarification about the troubleshooting workaround (2026-12-05)

**Notebook identification is inferred from the conversation, not confirmed by the student:** The screenshot of `libcudart.so.12` occurred while discussing the **09 GNINA reference-redocking notebook**, and the assistant then suggested pasting a separate repair cell below section 3. The student later said they do not remember the notebook number. **Their reported observation:** the extra pasted repair cell produced an error, GPU/runtime availability was interrupted, and a later rerun without that extra pasted cell produced the verified 5I4 redocking ZIP. The exact notebook commit, which built-in cells ran, and the hosted runtime package inventory from that successful execution have not been independently established.

Accordingly, **do not state that the supplementary manual CUDA installation cell fixed the issue**. The different Colab runtime/environment might explain the change, but the precise cause is **unknown**. The surviving successful ZIP proves GNINA pose recovery, not the exact package state or whether the notebook's built-in dependency checks ran. Keep the earlier error and the successful result both documented.

---

# GNINA 7P3V/5I4 preflight failure (2026-12-02)

## Observed error (user-provided Colab screenshot)
The official GNINA v1.3.3 release asset `gnina.cuda12.8.static` (reported ~2.06 GB) was downloaded to the hosted Colab instance, but `gnina --version` failed before docking with:

```text
/content/braf_v600e_redocking/gnina: error while loading shared libraries:
libcudart.so.12: cannot open shared object file: No such file or directory
```

**Stage:** binary dependency/version preflight. **Status: FAILED.**
**Not performed:** receptor-ligand docking, 5I4 redocking RMSD, candidate docking, GNINA binding energies and pose scores.

GNINA's prebuilt binary requires certain CUDA 12 dynamic shared libraries even though the asset name says `static`; the currently connected Colab runtime could not resolve `libcudart.so.12`. Do not record this as redocking failure (pose validation did not run).

## Remediation implemented (not yet verified by a successful user run)
`colab/09_gnina_reference_redocking.ipynb` has been updated to:
- Reuse an already downloaded GNINA binary rather than re-download ~2 GB;
- Inspect `ldd` missing shared libraries;
- Install only relevant NVIDIA CUDA 12 library wheels into **Colab** (never user's local laptop);
- Prepend their `site-packages/nvidia/*/lib` paths to `LD_LIBRARY_PATH`;
- Refuse docking until `gnina --version` succeeds, otherwise preserve errors.

Official GNINA documentation: https://github.com/gnina/gnina
NVIDIA CUDA library path guidance: https://docs.nvidia.com/cuda/archive/12.8.1/cuda-installation-guide-linux/index.html

No measured/estimated RMSD or docking score was filled in, and final candidate scores must remain absent until successful redocking.
