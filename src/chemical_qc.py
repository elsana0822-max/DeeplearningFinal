#!/usr/bin/env python3
"""RDKit quality checks on *preliminary* BRAF V600E IC50 records.
This is exploratory data preparation, not a validated activity training set.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, Crippen, Lipinski
from rdkit.Chem.Scaffolds import MurckoScaffold
from sklearn.model_selection import GroupShuffleSplit

REQUIRED = {"activity_id", "assay_chembl_id", "molecule_chembl_id",
            "canonical_smiles", "variant_class", "assay_type", "standard_type",
            "standard_relation", "standard_units", "standard_value", "pIC50", "status"}

def featurize_one(smiles):
    if not isinstance(smiles, str) or not smiles.strip():
        return None, "missing_smiles"
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None, "invalid_smiles"
    if len(Chem.GetMolFrags(mol)) != 1:
        return None, "multiple_fragments"
    mw = Descriptors.MolWt(mol)
    logp = Crippen.MolLogP(mol)
    hbd = Lipinski.NumHDonors(mol)
    hba = Lipinski.NumHAcceptors(mol)
    scaffold = Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(mol), isomericSmiles=True)
    return {"canonical_rdkit_smiles": Chem.MolToSmiles(mol, isomericSmiles=True),
            "mw": float(mw), "logp": float(logp), "hbd": int(hbd), "hba": int(hba),
            "ro5_violations": int(sum([mw > 500, logp > 5, hbd > 5, hba > 10])),
            "scaffold": scaffold, "acyclic": int(not bool(scaffold))}, None

def curate(df, seed=42):
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    good = df.loc[(df["variant_class"] == "V600E_CONFIRMED") &
                  (df["status"] == "PASS_PRELIMINARY") &
                  (df["assay_type"] == "B") &
                  (df["standard_type"] == "IC50") &
                  (df["standard_relation"] == "=") &
                  (df["standard_units"] == "nM")].copy()
    good["pIC50"] = pd.to_numeric(good["pIC50"], errors="coerce")
    good["standard_value"] = pd.to_numeric(good["standard_value"], errors="coerce")
    good = good.loc[np.isfinite(good["pIC50"]) & (good["standard_value"] > 0)].copy()
    if len(good) < 5:
        raise ValueError("Insufficient valid preliminary activity rows")
    records, excluded = [], {}
    for compound_id, group in good.groupby("molecule_chembl_id", sort=True):
        smiles_values = group["canonical_smiles"].dropna().astype(str).unique()
        parsed = [featurize_one(s) for s in smiles_values]
        errors = [err for _, err in parsed if err]
        if errors:
            excluded[compound_id] = errors[0]
            continue
        structures = {props["canonical_rdkit_smiles"] for props, _ in parsed}
        if len(structures) != 1:
            excluded[compound_id] = "inconsistent_structures_per_compound"
            continue
        props = parsed[0][0]
        measurements = group["pIC50"].astype(float)
        spread = float(measurements.max() - measurements.min())
        if spread > 1.0:
            excluded[compound_id] = "replicate_disagreement_gt_1_log_unit"
            continue
        records.append({**props, "molecule_chembl_id": compound_id,
                        "pIC50": float(measurements.median()),
                        "n_measurements": int(len(group)),
                        "n_assays": int(group["assay_chembl_id"].nunique()),
                        "pIC50_range": spread})
    out = pd.DataFrame(records)
    if out.empty:
        raise ValueError("No compounds survive chemistry QC")
    before_ro5 = len(out)
    out = out.loc[out["ro5_violations"] <= 1].copy()
    duplicate_structures = out.duplicated("canonical_rdkit_smiles", keep=False)
    collisions = int(duplicate_structures.sum())
    out = out.loc[~duplicate_structures].copy()
    if len(out) < 20:
        raise ValueError("Too few compounds after Ro5 and duplicate structure checks")
    # Acyclics lack Murcko cores and are handled as one distinct split group.
    out["split_group"] = out["scaffold"].where(out["scaffold"] != "", "__ACYCLIC_NO_MURCKO_CORE__")
    if out["split_group"].nunique() < 4:
        raise ValueError("Not enough distinct scaffold groups")
    gss = GroupShuffleSplit(n_splits=1, train_size=0.8, random_state=seed)
    ti, hi = next(gss.split(out, groups=out["split_group"]))
    train, holdout = out.iloc[ti].copy(), out.iloc[hi].copy()
    if holdout["split_group"].nunique() < 2:
        raise ValueError("Not enough held-out scaffolds for validation and test")
    gss2 = GroupShuffleSplit(n_splits=1, train_size=0.5, random_state=seed)
    vi, si = next(gss2.split(holdout, groups=holdout["split_group"]))
    val, test = holdout.iloc[vi].copy(), holdout.iloc[si].copy()
    train["split"], val["split"], test["split"] = "train", "validation", "test"
    output = pd.concat([train, val, test], ignore_index=True).sort_values("molecule_chembl_id")
    assert output["molecule_chembl_id"].is_unique
    group_sets = {p: set(output.loc[output["split"] == p, "split_group"])
                  for p in ("train", "validation", "test")}
    assert not (group_sets["train"] & group_sets["validation"] or
                group_sets["train"] & group_sets["test"] or
                group_sets["validation"] & group_sets["test"])
    split_counts = output["split"].value_counts().to_dict()
    if min(split_counts.get(s, 0) for s in ("train", "validation", "test")) < 1:
        raise ValueError("Empty scaffold partition")
    from collections import Counter
    return output, {"status": "EXPLORATORY_NOT_ASSAY_VALIDATED",
      "preliminary_rows_read": int(len(df)),
      "eligible_preliminary_activity_rows": int(len(good)),
      "unique_compounds_before_ro5": before_ro5,
      "excluded_chemical_qc_counts": dict(Counter(excluded.values())),
      "excluded_duplicate_structure_compounds": collisions,
      "ro5_pass_unique_compounds": int(len(output)),
      "acyclic_compounds": int(output["acyclic"].sum()),
      "split_counts": split_counts,
      "scaffold_groups": {k: len(v) for k, v in group_sets.items()},
      "limitation": "Manual biochemical assay and duplicate-label verification still needed. No binding, safety or drug efficacy is established."}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="experiment/results/v600e_preliminary_ic50.csv")
    ap.add_argument("--output", default="experiment/results/rdkit_qc")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    source, dest = Path(args.source), Path(args.output)
    if not source.exists():
        raise SystemExit("Input missing: " + str(source))
    dest.mkdir(parents=True, exist_ok=True)
    data, summary = curate(pd.read_csv(source, encoding="utf-8-sig", low_memory=False), seed=args.seed)
    summary.update({"source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                    "rdkit_version": rdBase.rdkitVersion, "random_seed": args.seed})
    data.to_csv(dest / "v600e_rdkit_exploratory_scaffold_split.csv", index=False)
    (dest / "rdkit_qc_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    counts = data["split"].value_counts().reindex(["train","validation","test"], fill_value=0)
    fig, ax = plt.subplots(figsize=(7,4))
    ax.bar(counts.index.tolist(), counts.values.tolist())
    ax.set_ylabel("Unique compounds")
    ax.set_title("BRAF V600E preliminary: scaffold-separated splits")
    for i, val in enumerate(counts.values):
        ax.annotate(str(int(val)), (i, int(val)), ha="center", xytext=(0,3), textcoords="offset points")
    fig.tight_layout()
    fig.savefig(dest / "scaffold_split_counts.png", dpi=180)
    plt.close(fig)
    print(json.dumps(summary, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
