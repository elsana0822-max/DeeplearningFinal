#!/usr/bin/env python3
"""Deterministic and auditable RDKit Ro5/Bemis-Murcko structural screening pilot.

Requires a REAL CSV with ID and SMILES. Synthetic tests are never evidence of
BRAF activity, drug efficacy, target binding, solubility, or ADMET.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import heapq
import json
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem import Crippen, Descriptors, Lipinski
from rdkit.Chem.Scaffolds import MurckoScaffold


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sample_rows(path: Path, id_field: str, smiles_field: str, sample_size: int, seed: str):
    """Stable lowest-ID-hash sample; sample_size=0 means all rows (high RAM)."""
    total, blank_ids, heap = 0, 0, []
    full = [] if sample_size == 0 else None
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or id_field not in reader.fieldnames or smiles_field not in reader.fieldnames:
            raise ValueError(f"Missing required {id_field}/{smiles_field} columns: {reader.fieldnames}")
        for row in reader:
            total += 1
            mol_id = (row.get(id_field) or "").strip()
            smiles = (row.get(smiles_field) or "").strip()
            if not mol_id:
                blank_ids += 1
                continue
            item = {"molecule_id": mol_id, "smiles": smiles}
            if full is not None:
                full.append(item)
            else:
                score = int.from_bytes(hashlib.blake2b(
                    (seed + "\0" + mol_id).encode("utf-8"), digest_size=8
                ).digest(), "big")
                key = (-score, mol_id, item)
                if len(heap) < sample_size:
                    heapq.heappush(heap, key)
                elif key[:2] > heap[0][:2]:
                    heapq.heapreplace(heap, key)
    if total == 0:
        raise ValueError("CSV has no data rows")
    selected = full if full is not None else [entry for _, _, entry in heap]
    selected.sort(key=lambda x: (x["molecule_id"], x["smiles"]))
    return selected, total, blank_ids


def evaluate(rows, per_scaffold: int = 3):
    if not 1 <= per_scaffold <= 100:
        raise ValueError("per_scaffold must be between 1 and 100")
    audited, groups = [], defaultdict(list)
    ids, canonicals = set(), set()
    for original in rows:
        entry = {
            "molecule_id": original["molecule_id"], "input_smiles": original["smiles"],
            "canonical_smiles": "", "scaffold_smiles": "", "mw": "", "logp": "",
            "hbd": "", "hba": "", "ro5_violations": "", "decision": "",
            "exclusion_reason": ""
        }
        mol_id = entry["molecule_id"]
        if mol_id in ids:
            entry.update(decision="EXCLUDED", exclusion_reason="duplicate_input_id")
            audited.append(entry)
            continue
        ids.add(mol_id)
        if not entry["input_smiles"]:
            entry.update(decision="EXCLUDED", exclusion_reason="missing_smiles")
            audited.append(entry)
            continue
        mol = Chem.MolFromSmiles(entry["input_smiles"])
        if mol is None:
            entry.update(decision="EXCLUDED", exclusion_reason="invalid_smiles")
            audited.append(entry)
            continue
        if len(Chem.GetMolFrags(mol)) != 1:
            entry.update(decision="EXCLUDED", exclusion_reason="multiple_fragments_needs_standardization")
            audited.append(entry)
            continue
        canonical = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
        entry["canonical_smiles"] = canonical
        if canonical in canonicals:
            entry.update(decision="EXCLUDED", exclusion_reason="duplicate_canonical_smiles")
            audited.append(entry)
            continue
        canonicals.add(canonical)
        mw, logp = Descriptors.MolWt(mol), Crippen.MolLogP(mol)
        hbd, hba = Lipinski.NumHDonors(mol), Lipinski.NumHAcceptors(mol)
        failures = sum((mw > 500, logp > 5, hbd > 5, hba > 10))
        scaffold = MurckoScaffold.MurckoScaffoldSmiles(mol=mol) or "ACYCLIC"
        entry.update(canonical_smiles=canonical, scaffold_smiles=scaffold,
                     mw=round(mw, 4), logp=round(logp, 4), hbd=hbd, hba=hba,
                     ro5_violations=failures)
        if failures > 1:
            entry.update(decision="EXCLUDED", exclusion_reason="ro5_more_than_one_violation")
        else:
            entry["decision"] = "RO5_PASS"
            groups[scaffold].append(entry)
        audited.append(entry)
    final_ids = set()
    for scaffold in sorted(groups):
        ordered = sorted(groups[scaffold], key=lambda x: (
            x["ro5_violations"], x["mw"], x["molecule_id"]))
        final_ids.update(entry["molecule_id"] for entry in ordered[:per_scaffold])
    for row in audited:
        if row["decision"] == "RO5_PASS":
            if row["molecule_id"] in final_ids:
                row["decision"] = "SELECTED"
            else:
                row.update(decision="EXCLUDED", exclusion_reason="scaffold_representative_limit")
    chosen = sorted((r for r in audited if r["decision"] == "SELECTED"),
                    key=lambda x: (x["scaffold_smiles"], x["ro5_violations"], x["mw"], x["molecule_id"]))
    return audited, chosen


FIELDS = ("molecule_id", "input_smiles", "canonical_smiles", "scaffold_smiles", "mw",
          "logp", "hbd", "hba", "ro5_violations", "decision", "exclusion_reason")


def write_csv(path: Path, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as fp:
        writer = csv.DictWriter(fp, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def run(input_csv: Path, output_dir: Path, id_field: str, smiles_field: str,
        sample_size: int, seed: str, per_scaffold: int):
    if sample_size < 0:
        raise ValueError("sample_size must be nonnegative")
    if not input_csv.is_file():
        raise FileNotFoundError(f"Source CSV unavailable: {input_csv}")
    subset, total, blank_ids = sample_rows(input_csv, id_field, smiles_field, sample_size, seed)
    audited, selected = evaluate(subset, per_scaffold)
    counts = Counter(x["decision"] for x in audited)
    exclusions = Counter(x["exclusion_reason"] for x in audited if x["exclusion_reason"])
    ro5_pass = sum(x["decision"] == "SELECTED" or x["exclusion_reason"] == "scaffold_representative_limit"
                   for x in audited)
    summary = {
        "status": "COMPLETE_STRUCTURAL_PREFILTER_ONLY",
        "source_filename": input_csv.name, "source_sha256": sha256_file(input_csv),
        "source_rows": total, "missing_id_rows_outside_sample": blank_ids,
        "sample_method": "lowest_blake2b_64bit_id_hash" if sample_size else "all_rows",
        "sample_seed": seed, "sample_size_requested": sample_size, "sample_rows_audited": len(audited),
        "ro5_rule": "<=1 violations of MW>500, logP>5, HBD>5, HBA>10",
        "scaffold_method": "Bemis-Murcko; acyclic compounds share one group",
        "representatives_per_scaffold": per_scaffold,
        "ro5_pass": ro5_pass, "selected_rows": len(selected),
        "unique_scaffolds_selected": len({x["scaffold_smiles"] for x in selected}),
        "final_decision_counts": dict(counts),
        "exclusion_reason_counts": dict(exclusions),
        "rdkit_version": rdBase.rdkitVersion,
        "warning": "Pilot structures ONLY; no target potency, binding, ADMET, or clinical efficacy predicted."
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "structure_audit.csv", audited)
    write_csv(output_dir / "screening_candidates.csv", selected)
    (output_dir / "screening_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path, required=True)
    cli.add_argument("--output-dir", type=Path, default=Path("experiment/results/rdkit_pilot"))
    cli.add_argument("--id-column", default="molecule_chembl_id")
    cli.add_argument("--smiles-column", default="canonical_smiles")
    cli.add_argument("--sample-size", type=int, default=512, help="0=all rows; beware memory use")
    cli.add_argument("--seed", default="DeeplearningFinal-BRAF-V600E-2026")
    cli.add_argument("--per-scaffold", type=int, default=3)
    args = cli.parse_args()
    print(json.dumps(run(args.input, args.output_dir, args.id_column, args.smiles_column,
                         args.sample_size, args.seed, args.per_scaffold), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
