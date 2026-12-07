#!/usr/bin/env python3
"""Verify and restore the uploaded Mol2Mol GNINA checkpoints without running GNINA.

The archived input, SDFs, logs and table values are evidence, not executable code.
Requires RDKit; standard-library code handles ZIPs, hashes and CSVs. The current
project runner is imported only for its constants and original-input validation.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile

from rdkit import Chem, rdBase

ARCHIVES = "experiment/original_run_zips/mol2mol_gnina_22"
RESULTS = "experiment/results/mol2mol_gnina_22"
FINAL_NAME = "Mol2Mol_GNINA_22_Result.zip"
FINAL_SHA = "607597f024b01b728f379258ba25c1c7dae20bd103b13ed9bcf9787b837bd7f6"
IDENTITY = ("compound_id", "role", "seed_chembl_id", "canonical_smiles")
SCORES = ("minimizedAffinity", "CNNscore", "CNNaffinity", "CNN_VS")
TERMINAL = {"DOCK_SUCCESS", "PREPARATION_FAILED", "DOCK_FAILED"}
CHECKS = []


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def passed(name, details):
    CHECKS.append({"check": name, "status": "PASS", "details": details})


def csv_read(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def safe_path(name):
    p = PurePosixPath(name)
    require(bool(name) and "\\" not in name and not p.is_absolute()
            and p.as_posix() == name and not any(x in (".", "..", "") for x in p.parts),
            "Unsafe ZIP or artifact path: " + name)
    return p


def equal_value(actual, expected, label):
    if expected is None:
        require(actual in (None, ""), label + ": expected missing value")
    elif isinstance(expected, (float, int)):
        try:
            value = float(actual)
        except (ValueError, TypeError) as e:
            raise ValueError(label + ": expected numeric value") from e
        require(math.isfinite(value) and math.isclose(value, expected, rel_tol=0, abs_tol=1e-12),
                label + ": numeric mismatch")
    else:
        require(actual == expected, label + ": value mismatch")


def table_equal(actual, expected, fields, label):
    require(len(actual) == len(expected), label + ": row count")
    for n, (a, e) in enumerate(zip(actual, expected)):
        for key in fields:
            equal_value(a.get(key), e.get(key), f"{label} row {n + 1} {key}")


def read_archive(path):
    with zipfile.ZipFile(path) as z:
        members = z.infolist()
        names = [m.filename for m in members]
        require(len(members) <= 5000 and sum(m.file_size for m in members) <= 200_000_000,
                path.name + ": excessive archive size")
        require(len(names) == len(set(names)), path.name + ": duplicate paths")
        for m in members:
            safe_path(m.filename)
            require(not m.is_dir() and not stat.S_ISLNK(m.external_attr >> 16),
                    path.name + ": nonregular member")
        require(z.testzip() is None, path.name + ": ZIP CRC failure")
        require("archive_manifest.json" in names, path.name + ": no inventory")
        data = {name: z.read(name) for name in names}
    inventory = json.loads(data["archive_manifest.json"])
    require(set(names) == set(inventory["files"]) | {"archive_manifest.json"}, path.name + ": inventory differs")
    for name, info in inventory["files"].items():
        require(len(data[name]) == info["size_bytes"] and sha(data[name]) == info["sha256"],
                path.name + ": member changed: " + name)
    passed(path.name + ": archive integrity", f"CRC, safe regular paths and {len(inventory['files'])} inventory hashes")
    return {"name": path.name, "path": path, "sha256": sha(path.read_bytes()),
            "size_bytes": path.stat().st_size, "data": data, "inventory": inventory,
            "state": json.loads(data["checkpoint.json"]), "manifest": json.loads(data["run_manifest.json"])}


def sdf_molecules(data, source, label):
    with rdBase.BlockLogs():
        mols = list(Chem.ForwardSDMolSupplier(io.BytesIO(data), removeHs=False))
    require(mols and all(m is not None for m in mols), label + ": unreadable SDF")
    source_mol = Chem.MolFromSmiles(source)
    expected = Chem.MolToSmiles(source_mol, isomericSmiles=False)
    for mol in mols:
        require(mol.GetNumConformers() == 1, label + ": missing or multiple conformers")
        require(all(math.isfinite(float(v)) for xyz in mol.GetConformer().GetPositions() for v in xyz),
                label + ": nonfinite coordinates")
        heavy = Chem.RemoveHs(mol)
        require(Chem.MolToSmiles(heavy, isomericSmiles=False) == expected, label + ": molecular graph mismatch")
        require(heavy.HasSubstructMatch(source_mol, useChirality=True), label + ": input-defined stereochemistry changed")
    return mols


def inspect_archive(archive, root, runner, inputs, historical, verified_ref, sources):
    data, state, manifest = archive["data"], archive["state"], archive["manifest"]
    protocol = json.loads(data["protocol.json"])
    expected_protocol = {"schema": 1, "source_sha256": sources, "rdkit_version": "2026.09.3",
        "gnina_release": "v1.3.3", "gnina_binary_sha256": runner.BINARY_SHA256,
        "target": {"pdb": "7P3V", "chain": "B", "autobox_ligand": "5I4"},
        "preparation": runner.PREP_SETTINGS, "docking": runner.DOCK_SETTINGS}
    require(protocol == expected_protocol, archive["name"] + ": archived protocol differs from original inputs/settings")
    protocol_sha = sha(json.dumps(protocol, sort_keys=True, separators=(",", ":")).encode())
    require(all(x["protocol_sha256"] == protocol_sha for x in (state, manifest, archive["inventory"])), "Protocol hashes disagree")
    require(data["input_compounds.csv"] == (root / runner.INPUT_REL).read_bytes(), "Input CSV differs")
    require(state["runner_source_sha256"] == manifest["runner_source_sha256"] == sha((root / "src/run_mol2mol_gnina.py").read_bytes()), "Runner source hash mismatch")
    require(state["source_git_commits"] == manifest["source_git_commits"] == ["975d5c3c7401fc507c2b5fae72ec3bf6cb8387eb"], "Existing-data commit mismatch")
    require(state["updated_utc"] == manifest["updated_utc"], "Manifest checkpoint timestamp differs")
    for filename in ("receptor_B.pdb", "5i4_bound_B_801.sdf"):
        require(data["reference/" + filename] == (root / runner.REF_DIR / filename).read_bytes(), "Reference bytes differ")
    bp = state["latest_binary_preflight"]
    require(bp["sha256"] == runner.BINARY_SHA256 and bp["size_bytes"] == runner.BINARY_BYTES
            and bp["release"] == "v1.3.3" and "gnina v1.3.3" in bp["version_output"], "Binary provenance mismatch")
    passed(archive["name"] + ": input and protocol", "22 exact input records, 9 source hashes, preserved reference bytes, runner and recorded binary identity")

    setups = []
    for name, raw in data.items():
        if not name.startswith("runtime_setup/"):
            continue
        setup = json.loads(raw)
        require(name == "runtime_setup/setup_" + sha(raw)[:16] + ".json", "Runtime setup filename hash differs")
        require(setup["gnina_sha256"] == runner.BINARY_SHA256 and setup["gnina_version_returncode"] == 0
                and "gnina v1.3.3" in setup["gnina_version"] and setup["rdkit"] == protocol["rdkit_version"], "Runtime setup version differs")
        require(setup["existing_data_commit"] in state["source_git_commits"], "Runtime existing-data commit differs")
        for rel, expected_sha in setup["embedded_file_sha256"].items():
            safe_path(rel)
            require(sha((root / rel).read_bytes()) == expected_sha, "Embedded source hash differs: " + rel)
        setups.append(setup)
    require(setups, "Missing runtime setup logs")
    archive["runtime_setups"] = setups
    passed(archive["name"] + ": runtime setup", f"{len(setups)} preserved setup record(s); no GNINA executed by verifier")

    require(set(state["rows"]) == {r["compound_id"] for r in inputs}, "Checkpoint IDs differ")
    ordered = [state["rows"][r["compound_id"]] for r in inputs]
    poses, comparisons, warnings, failures = [], [], [], []
    for source, row in zip(inputs, ordered):
        cid = source["compound_id"]
        require(all(row[k] == source[k] for k in IDENTITY), cid + ": checkpoint identity mismatch")
        for name, digest in row.get("artifact_sha256", {}).items():
            safe_path(name)
            require(name in data and sha(data[name]) == digest, cid + ": artifact hash differs")
        for attempt in row.get("attempts", []):
            for name, digest in attempt.get("artifact_sha256", {}).items():
                safe_path(name)
                require(name in data and sha(data[name]) == digest, cid + ": historical attempt artifact differs")
        if row["status"] == "NOT_RUN":
            require(not row.get("attempts"), cid + ": unrun row has attempts")
            continue
        prefix = f"{cid}.attempt{row['attempt_number']:03d}"
        prep = json.loads(data["preparation/" + prefix + ".json"])
        require(prep["compound_id"] == cid and prep["original_smiles"] == source["canonical_smiles"], cid + ": preparation identity mismatch")
        for attempt in prep["attempts"]:
            require(attempt["seed"] in runner.PREP_SETTINGS["seeds"], cid + ": preparation seed differs")
            require(attempt["maxIterations"] == (1000 if attempt["useRandomCoords"] else 200), cid + ": embedding iterations differ")
        if row["status"] == "PREPARATION_FAILED":
            require(not row.get("prepared_file") and not row.get("pose_file") and "gnina_return_code" not in row,
                    cid + ": preparation failure has docking values")
            require(all(a["embed_return_code"] == -1 for a in prep["attempts"]), cid + ": expected actual embedding failure evidence")
            require(("logs/" + prefix + ".command.json") not in data, cid + ": preparation failure has GNINA command")
            require(data["logs/" + prefix + ".error.txt"].decode().strip() == row["error"], cid + ": failure log differs")
            failures.append({"compound_id": cid, "stage": "PREPARATION_FAILED", "embedding_attempts": len(prep["attempts"]), "error": row["error"]})
            continue
        require(row["status"] == "DOCK_SUCCESS", cid + ": unexpected incomplete/docking-failure state in archived run")
        require(row["gnina_return_code"] == 0, cid + ": nonzero GNINA return code")
        require(len(sdf_molecules(data[row["prepared_file"]], source["canonical_smiles"], cid + " prepared")) == 1, cid + ": prepared structure count")
        last = prep["attempts"][-1]
        require(last["embed_return_code"] == last["optimization_return_code"] == 0
                and last["force_field_max_iterations"] == 2000, cid + ": preparation did not converge")
        mols = sdf_molecules(data[row["pose_file"]], source["canonical_smiles"], cid + " docked")
        require(1 <= len(mols) <= runner.DOCK_SETTINGS["num_modes"], cid + ": invalid actual pose count")
        these = []
        for rank, mol in enumerate(mols, 1):
            p = {"compound_id": cid, "role": row["role"], "seed_chembl_id": row["seed_chembl_id"], "pose_rank": rank}
            for key in SCORES:
                require(mol.HasProp(key) or key == "CNN_VS", cid + ": missing score " + key)
                p[key] = float(mol.GetProp(key)) if mol.HasProp(key) else None
                require(p[key] is None or math.isfinite(p[key]), cid + ": nonfinite score")
            require(0 <= p["CNNscore"] <= 1, cid + ": CNN score outside [0,1]")
            these.append(p)
        first, best = these[0], min(these, key=lambda p: p["minimizedAffinity"])
        expected = {"rank1_affinity_kcal_mol": first["minimizedAffinity"], "rank1_cnn_pose_score": first["CNNscore"],
            "rank1_cnn_affinity": first["CNNaffinity"], "rank1_CNN_VS": first["CNN_VS"],
            "best_affinity_kcal_mol": best["minimizedAffinity"], "best_affinity_pose_rank": best["pose_rank"], "num_poses": len(these)}
        for key, value in expected.items():
            equal_value(row.get(key), value, cid + ": actual SDF versus checkpoint " + key)
        command = json.loads(data["logs/" + prefix + ".command.json"])
        args = command["arguments"]
        require(command["binary_sha256"] == runner.BINARY_SHA256 and args[0] == "/content/GNINA_binary/gnina", cid + ": command binary differs")
        require(len(args[1:]) % 2 == 0, cid + ": malformed GNINA arguments")
        opts = dict(zip(args[1::2], args[2::2]))
        expected_opts = {"-r": "/content/BRAF_Mol2Mol_GNINA_22/reference/receptor_B.pdb",
            "-l": "/content/BRAF_Mol2Mol_GNINA_22/" + row["prepared_file"],
            "--autobox_ligand": "/content/BRAF_Mol2Mol_GNINA_22/reference/5i4_bound_B_801.sdf",
            "--seed": "42", "--exhaustiveness": "8", "--num_modes": "5", "--cnn_scoring": "rescore", "--cpu": "2",
            "-o": "/content/BRAF_Mol2Mol_GNINA_22/" + row["pose_file"]}
        require(opts == expected_opts, cid + ": actual GNINA command differs")
        stdout = data["logs/" + prefix + ".stdout.txt"].decode()
        require("gnina v1.3.3" in stdout and "Using random seed: 42" in stdout, cid + ": stdout provenance missing")
        printed = re.findall(r"^\s*(\d+)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s*$", stdout, flags=re.M)
        require(len(printed) == len(these), cid + ": stdout table pose count differs")
        for line, p in zip(printed, these):
            require(int(line[0]) == p["pose_rank"] and abs(float(line[1]) - p["minimizedAffinity"]) <= 0.0051
                    and abs(float(line[3]) - p["CNNscore"]) <= 0.000051
                    and abs(float(line[4]) - p["CNNaffinity"]) <= 0.00051, cid + ": printed score disagrees with SDF rounding")
        warning_lines = [line for line in stdout.splitlines() if "outside box" in line or "not within box" in line]
        stderr = data["logs/" + prefix + ".stderr.txt"].decode()
        if warning_lines or stderr.strip():
            warnings.append({"compound_id": cid, "search_box_warning_lines": len(warning_lines), "stderr_nonempty": bool(stderr.strip())})
        poses.extend(these)

    table_equal(csv_read(data["candidate_results.csv"]), ordered, runner.RESULT_FIELDS, "Candidate CSV")
    table_equal(csv_read(data["all_pose_scores.csv"]), poses, runner.POSE_FIELDS, "All-pose CSV versus actual SDF")
    for row in ordered:
        if row["role"] != "MOL2MOL_ANALOGUE":
            continue
        parent = state["rows"][row["seed_chembl_id"]]
        old = historical[row["seed_chembl_id"]]
        c = {"compound_id": row["compound_id"], "seed_chembl_id": row["seed_chembl_id"],
            "analogue_status": row["status"], "current_seed_status": parent["status"],
            "historical_seed_rank1_affinity_REFERENCE_ONLY": old["gnina_rank1_affinity_kcal_mol"],
            "historical_seed_rank1_CNNscore_REFERENCE_ONLY": old["gnina_rank1_cnn_pose_score"]}
        if row["status"] == parent["status"] == "DOCK_SUCCESS":
            c.update(analogue_rank1_affinity=row["rank1_affinity_kcal_mol"], current_seed_rank1_affinity=parent["rank1_affinity_kcal_mol"],
                delta_rank1_affinity=row["rank1_affinity_kcal_mol"]-parent["rank1_affinity_kcal_mol"],
                analogue_rank1_CNNscore=row["rank1_cnn_pose_score"], current_seed_rank1_CNNscore=parent["rank1_cnn_pose_score"],
                delta_rank1_CNNscore=row["rank1_cnn_pose_score"]-parent["rank1_cnn_pose_score"])
        comparisons.append(c)
    table_equal(csv_read(data["comparison_to_current_seeds.csv"]), comparisons, runner.COMPARISON_FIELDS, "Same-run seed comparison")
    counts = {"total": len(ordered), "success": sum(r["status"] == "DOCK_SUCCESS" for r in ordered),
        "preparation_failed": sum(r["status"] == "PREPARATION_FAILED" for r in ordered),
        "docking_failed": sum(r["status"] == "DOCK_FAILED" for r in ordered),
        "not_run": sum(r["status"] in runner.PENDING_STATUSES for r in ordered),
        "prepared_not_docked": sum(r["status"] == "PREPARED" for r in ordered),
        "interrupted": sum(r["status"] == "INTERRUPTED" for r in ordered)}
    counts.update(attempted=counts["success"]+counts["preparation_failed"]+counts["docking_failed"],
        preparation_attempted=sum(r["status"] != "NOT_RUN" for r in ordered), actual_pose_rows=len(poses))
    require(manifest["counts"] == counts and manifest["mode"] == "actual_GNINA", "Recount differs from manifest")
    expected_status = "DOCKING_PARTIAL" if counts["not_run"] else ("DOCKING_ATTEMPTED_ALL_WITH_FAILURES" if counts["preparation_failed"]+counts["docking_failed"] else "DOCKING_ALL_SUCCESS")
    require(manifest["status"] == expected_status, "Overall status differs from actual outcomes")
    role_counts = {role: {"total": sum(r["role"] == role for r in ordered),
                         "success": sum(r["role"] == role and r["status"] == "DOCK_SUCCESS" for r in ordered)} for role in ("SEED_CONTROL", "MOL2MOL_ANALOGUE")}
    require(manifest["by_role"] == role_counts, "Role counts differ")
    require(manifest["historical_reference_redocking"]["top1_rmsd_angstrom"] == verified_ref["top1_rmsd_angstrom"], "Historical redocking reference differs")
    archive.update(poses=poses, counts=counts, warnings=warnings, failures=failures)
    passed(archive["name"] + ": structure, execution and scores", f"{counts['success']} prepared/docked SDFs, {len(poses)} actual poses, command/return-code/stdout/table agreement; failures preserved")
    passed(archive["name"] + ": candidate and seed comparisons", "All candidate and pose rows match; analogue-minus-own-current-seed deltas independently recalculated")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--archives-dir", type=Path, help="Defaults to the preserved original ZIP directory in the repository")
    args = parser.parse_args()
    root = args.repo_root.resolve()
    directory = args.archives_dir.resolve() if args.archives_dir else root / ARCHIVES
    spec = importlib.util.spec_from_file_location("verified_mol2mol_runner", root / "src/run_mol2mol_gnina.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    inputs, historical, vr, sources = runner.checked_inputs(root)
    passed("Original project inputs", "Checked stored 20 generated records, two original seeds and all 9 immutable source hashes")
    paths = sorted(directory.glob("Mol2Mol_GNINA_22*.zip"))
    require(paths and (directory / FINAL_NAME).is_file(), "Missing original Mol2Mol ZIPs")
    archives = [read_archive(p) for p in paths]
    final = next(a for a in archives if a["name"] == FINAL_NAME)
    require(final["sha256"] == FINAL_SHA, "Final ZIP differs from the originally received 2026-12-07 bytes")
    unique = {}
    for a in archives:
        unique.setdefault(a["sha256"], a)
    for a in unique.values():
        inspect_archive(a, root, runner, inputs, historical, vr, sources)
    final = unique[final["sha256"]]
    progression = sorted(unique.values(), key=lambda a: a["manifest"]["updated_utc"])
    require(progression[-1]["sha256"] == FINAL_SHA and final["counts"]["not_run"] == 0, "Final result is not complete latest checkpoint")
    for before, after in zip(progression, progression[1:]):
        require(before["state"]["created_utc"] == after["state"]["created_utc"] and before["state"]["protocol_sha256"] == after["state"]["protocol_sha256"], "Checkpoint lineage differs")
        require(after["counts"]["attempted"] >= before["counts"]["attempted"], "Checkpoint progress reversed")
        for cid, row in before["state"]["rows"].items():
            if row["status"] in TERMINAL:
                require(row == after["state"]["rows"][cid], cid + ": completed row changed between checkpoints")
                for rel, digest in row["artifact_sha256"].items():
                    require(sha(after["data"][rel]) == digest, cid + ": completed artifact changed between checkpoints")
    passed("Checkpoint progression", "Same run identity; terminal rows and exact completed artifact bytes unchanged across all unique checkpoints")

    receipt_path = root / ARCHIVES / "RECEIVED_ARCHIVES_2026-12-07.json"
    receipt = json.loads(receipt_path.read_text()) if receipt_path.exists() else None
    if receipt:
        for entry in receipt["uploads"]:
            stored = root / entry["stored_path"]
            require(stored.stat().st_size == entry["size_bytes"] and sha(stored.read_bytes()) == entry["sha256"], "Received archive alias mapping differs")
        passed("Received file alias mapping", f"All {len(receipt['uploads'])} uploaded names map to preserved exact-byte ZIPs")

    suspicious = []
    patterns = [r"\bgh[pousr]_[A-Za-z0-9]{20,}\b", r"\bsk-[A-Za-z0-9]{16,}\b", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}"]
    for name, raw in final["data"].items():
        decoded = raw.decode("utf-8-sig")
        if any(re.search(p, decoded) for p in patterns):
            suspicious.append(name)
    require(not suspicious, "Review possible credential/email pattern before publication: " + str(suspicious))
    passed("Limited publication text scan", "No known token/private-key/email patterns in final archive; this is not a general guarantee about all personal information")

    destination = root / RESULTS / "final_original"
    destination.mkdir(parents=True, exist_ok=True)
    for name, raw in final["data"].items():
        relative = safe_path(name)
        target = destination.joinpath(*relative.parts)
        require(target.resolve().is_relative_to(destination.resolve()) and not target.is_symlink(), "Unsafe restoration destination")
        if target.exists():
            require(target.is_file() and target.read_bytes() == raw, "Refusing to overwrite a changed original: " + name)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
    restored = {str(p.relative_to(destination)) for p in destination.rglob("*") if p.is_file()}
    require(restored == set(final["data"]), "Restoration contains unexpected or missing original files")
    passed("Byte-exact final restoration", f"All {len(restored)} original ZIP members preserved, including original inventory")

    val = root / RESULTS / "validation"
    val.mkdir(parents=True, exist_ok=True)
    inventory = [{"path": name, "size_bytes": len(raw), "sha256": sha(raw)} for name, raw in sorted(final["data"].items())]
    write_csv(val / "restored_file_inventory.csv", inventory, ["path", "size_bytes", "sha256"])
    write_csv(val / "verified_pose_scores.csv", final["poses"], runner.POSE_FIELDS)
    progress_rows = [{"archive": a["name"], "sha256": a["sha256"], "updated_utc": a["manifest"]["updated_utc"], **a["counts"]} for a in progression]
    write_csv(val / "checkpoint_progression.csv", progress_rows, list(progress_rows[0]))
    write_csv(val / "checks.csv", CHECKS, ["check", "status", "details"])
    record = {"status": "PASS_MOL2MOL_GNINA_RESULTS", "checks_passed": len(CHECKS), "checks_failed": 0,
        "scope": "Verify existing uploaded evidence and restore exact bytes; no new GNINA or model inference performed by this verifier.",
        "final_archive": {"path": str(Path(ARCHIVES) / FINAL_NAME), "sha256": FINAL_SHA, "size_bytes": final["size_bytes"], "members": len(final["data"])},
        "protocol_sha256": final["state"]["protocol_sha256"], "runner_source_sha256": final["state"]["runner_source_sha256"],
        "verifier_source_sha256": sha(Path(__file__).read_bytes()), "verifier_rdkit_version": rdBase.rdkitVersion,
        "counts": final["counts"], "by_role": final["manifest"]["by_role"], "failures": final["failures"],
        "unique_checkpoint_archives_verified": len(unique), "received_upload_name_count": len(receipt["uploads"]) if receipt else len(archives),
        "run_created_utc": final["state"]["created_utc"], "run_completed_utc": final["manifest"]["updated_utc"],
        "runtime_setups": final["runtime_setups"], "nonfatal_search_log_warnings": final["warnings"],
        "positive_rank1_affinity_ids": [r["compound_id"] for r in final["state"]["rows"].values() if r.get("rank1_affinity_kcal_mol", -1) > 0],
        "limits": ["Recorded binary SHA/version checked against locked protocol; the 2GB executable was not rerun or independently downloaded in this audit.",
                   "Original reference-ligand redocking RMSD is historical; this Colab experiment does not perform a new native-ligand redocking.",
                   "Search-box warnings are preserved; process success and readable poses do not imply good binding or validated potency.",
                   "Failed preparation retains original stereochemical input; failure alone does not prove chemical impossibility.",
                   "Docking/CNN/GNN/MLP/ADMET values are computational predictions, not experimental efficacy or safety measurements."]}
    (val / "audit.json").write_bytes(json_bytes(record))
    (val / "README.md").write_text("""# Mol2Mol GNINA 원본 검산\n\n`python scripts/verify_mol2mol_gnina_results.py`로 저장소에 보존된 원본 ZIP을 검사하고 `final_original/`에 바이트 그대로 복원합니다. RDKit이 필요합니다. GNINA·GNN·MLP·ADMET 계산을 다시 실행하지 않습니다.\n\n검사는 ZIP CRC와 안전한 경로·파일 인벤토리, 원본 입력·코드·프로토콜·기록된 바이너리 해시, 구조 연결성·지정 입체화학·유한 3D 좌표, 실제 SDF 점수와 표·로그, 같은 새 실행의 자기 seed 대비 차이, 실패와 체크포인트 간 완료 결과 보존을 포함합니다. `audit.json`, `checks.csv`, `checkpoint_progression.csv`, `verified_pose_scores.csv`, `restored_file_inventory.csv`를 함께 읽습니다.\n\n실제 결과는 입력22개 중 도킹성공21개(유사체19+대조2), 준비실패1개, 도킹단계실패0개, 미시도0개, 실제105poses입니다. 원본20개 도킹100poses와 구별합니다. 준비실패 `M2M_CHEMBL7312_0011`의6회 임베딩 시도와 원래 입체표기를 보존했습니다. `M2M_CHEMBL7312_0008`은 양의 affinity가 그대로 저장되어 있으므로 성공한 프로세스를 양호한 결합으로 해석하지 않습니다.\n\n`Result.zip`, `Result (1).zip`, `Checkpoint_22.zip`의 원본바이트는 동일합니다. 수신6파일명과 보존한 고유4ZIP의 대응은 `experiment/original_run_zips/mol2mol_gnina_22/RECEIVED_ARCHIVES_2026-12-07.json`에 있습니다.\n\n실행 환경 기록은 Tesla T4, Python3.13.16, RDKit2026.09.3, GNINAv1.3.3이며 추가 설치 CUDA12 wheel 목록은 비어 있습니다. 일부 검색중 box 경고를 원본로그에 보존합니다. 기존 기준리간드 재도킹 RMSD는 이번 새 실험에서 재계산한 값이 아닙니다. 기록된 바이너리의 해시·버전은 검사하지만 이 감사가 GPU 도킹을 독립 재실행한 것은 아닙니다.\n""", encoding="utf-8")
    print(json.dumps({"status": record["status"], "checks_passed": len(CHECKS), "counts": record["counts"], "output": str(val / "audit.json")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as exc:
        print("FAIL: " + str(exc), file=sys.stderr)
        sys.exit(1)
