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
