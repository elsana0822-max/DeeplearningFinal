#!/usr/bin/env python3
"""Losslessly split 2x4 RDKit molecule grid figures along exact grid boundaries.

Reads originals under experiment/ (read-only) and writes split/wide variants
under report/figures_split/ for clean page layout without giant blank gaps.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image


TARGETS = [
    (
        "experiment/results/reinvent4_cpu/figures/reinvent4_eight_diverse_generated_2D.png",
        "reinvent4_eight_diverse_generated_2D",
        "part1_top4",
        "part2_bot4",
    ),
    (
        "experiment/results/reinvent4_lead_mol2mol/report_figures/mol2mol_2_seeds_6_analogue_2D.png",
        "mol2mol_2_seeds_6_analogue_2D",
        "part1_CHEMBL7312",
        "part2_CHEMBL266979",
    ),
]


def split_2x4_grid(src_path: Path, out_dir: Path, prefix: str, p1_tag: str, p2_tag: str) -> list[Path]:
    if not src_path.is_file():
        raise FileNotFoundError(f"Missing source grid image: {src_path}")
    out_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(src_path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        row_h = h // 4
        top4 = rgb.crop((0, 0, w, row_h * 2))
        bot4 = rgb.crop((0, row_h * 2, w, h))

        p1 = out_dir / f"{prefix}_{p1_tag}.png"
        p2 = out_dir / f"{prefix}_{p2_tag}.png"
        top4.save(p1, optimize=True)
        bot4.save(p2, optimize=True)

        wide = Image.new("RGB", (w * 2, max(top4.height, bot4.height)), "white")
        wide.paste(top4, (0, 0))
        wide.paste(bot4, (w, 0))
        pw = out_dir / f"{prefix}_wide_4x2.png"
        wide.save(pw, optimize=True)
    return [p1, p2, pw]


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, default=root / "report" / "figures_split")
    args = parser.parse_args()

    created: list[Path] = []
    for rel, prefix, p1_tag, p2_tag in TARGETS:
        created.extend(split_2x4_grid(root / rel, args.out_dir, prefix, p1_tag, p2_tag))
    for path in created:
        with Image.open(path) as im:
            print(f"{path} ({im.size[0]}x{im.size[1]})")


if __name__ == "__main__":
    main()
