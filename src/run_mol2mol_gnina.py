#!/usr/bin/env python3
"""Resume-safe GNINA evaluation of 20 Mol2Mol records and their two input leads.

Stored original docking results are never rewritten. Preparation-only runs are
explicitly not docking. A failed molecule remains in every table and checkpoint.
The exact input CSV, source structures, receptor, binary and protocol are locked
before a checkpoint can be resumed. No model score implies measured efficacy.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import time
import zipfile

from rdkit import Chem, rdBase
from rdkit.Chem import AllChem

BINARY_SHA256 = "3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172"
BINARY_BYTES = 2056131000
SEED_IDS = ("CHEMBL7312", "CHEMBL266979")
INPUT_REL = "experiment/plans/mol2mol_gnina_22/input_compounds.csv"
MANIFEST_REL = "experiment/plans/mol2mol_gnina_22/input_manifest.json"
GENERATED_REL = "experiment/results/reinvent4_lead_mol2mol/lead_seeded_analogue_candidates.csv"
GEN_META_REL = "experiment/results/reinvent4_lead_mol2mol/mol2mol_generation_manifest.json"
SEED_REL = "experiment/results/reinvent4_lead_mol2mol/seed_final_two_screening_leads.smi"
PARENTS_REL = "experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv"
REF_DIR = "experiment/results/gnina_candidates_20/final_original/reference"
VERIFIED_REF_REL = "experiment/results/gnina_redocking/verified_redocking_summary.json"
DOCK_SETTINGS = {"seed": 42, "exhaustiveness": 8, "num_modes": 5,
                 "cnn_scoring": "rescore", "cpu": 2, "timeout_seconds": 1200}
PREP_SETTINGS = {"method": "ETKDGv3", "seeds": [42, 143, 244],
                 "maxIterations": 200, "random_coordinate_fallback_maxIterations": 1000,
                 "force_field": "MMFF; UFF only if MMFF parameters are unavailable",
                 "force_field_max_iterations": 2000, "require_convergence_state": 0,
                 "change_input_stereochemistry": False}
IDENTITY_FIELDS = ["compound_id", "role", "seed_chembl_id", "canonical_smiles"]
RESULT_FIELDS = IDENTITY_FIELDS + ["status", "rank1_affinity_kcal_mol", "rank1_cnn_pose_score",
    "rank1_cnn_affinity", "rank1_CNN_VS", "best_affinity_kcal_mol", "best_affinity_pose_rank",
    "num_poses", "unassigned_stereocenter_count", "elapsed_seconds", "attempt_number", "error"]
POSE_FIELDS = ["compound_id", "role", "seed_chembl_id", "pose_rank", "minimizedAffinity",
               "CNNscore", "CNNaffinity", "CNN_VS"]
COMPARISON_FIELDS = ["compound_id", "seed_chembl_id", "analogue_status", "current_seed_status",
    "analogue_rank1_affinity", "current_seed_rank1_affinity", "delta_rank1_affinity",
    "analogue_rank1_CNNscore", "current_seed_rank1_CNNscore", "delta_rank1_CNNscore",
    "historical_seed_rank1_affinity_REFERENCE_ONLY", "historical_seed_rank1_CNNscore_REFERENCE_ONLY"]
TERMINAL_FAILURES = {"PREPARATION_FAILED", "DOCK_FAILED"}
PENDING_STATUSES = {"NOT_RUN", "PREPARED", "PREPARING", "DOCKING", "INTERRUPTED"}


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def atomic_bytes(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def atomic_json(path, obj):
    atomic_bytes(path, json_bytes(obj))


def atomic_csv(path, rows, fields):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    atomic_bytes(path, buf.getvalue().encode("utf-8-sig"))


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def canonical(smiles, isomeric=True):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or len(Chem.GetMolFrags(mol)) != 1:
        raise ValueError("Invalid or multi-component input SMILES")
    return Chem.MolToSmiles(mol, canonical=True, isomericSmiles=isomeric)


def checked_inputs(root):
    paths = [INPUT_REL, MANIFEST_REL, GENERATED_REL, GEN_META_REL, SEED_REL, PARENTS_REL,
             VERIFIED_REF_REL, REF_DIR + "/receptor_B.pdb", REF_DIR + "/5i4_bound_B_801.sdf"]
    for rel in paths:
        if not (root / rel).is_file():
            raise FileNotFoundError("Missing verified project input: " + rel)
    rows, gen, old = read_csv(root / INPUT_REL), read_csv(root / GENERATED_REL), read_csv(root / PARENTS_REL)
    meta = read_json(root / MANIFEST_REL)
    gm = read_json(root / GEN_META_REL)
    vr = read_json(root / VERIFIED_REF_REL)
    if sha(root / INPUT_REL) != meta["input_csv_sha256"]:
        raise ValueError("Planned input CSV checksum mismatch")
    if len(rows) != 22 or len(gen) != 20 or len({r["compound_id"] for r in rows}) != 22:
        raise ValueError("Expected 22 distinct input IDs: two controls and 20 analogues")
    if gm["candidate_csv_sha256"] != sha(root / GENERATED_REL) or gm["seed_smiles_sha256"] != sha(root / SEED_REL):
        raise ValueError("Mol2Mol original generation provenance mismatch")
    if gm["original_20_screening_table_sha256"] != sha(root / PARENTS_REL):
        raise ValueError("Original two-seed source table checksum mismatch")
    old_by_id = {r["molecule_chembl_id"]: r for r in old}
    seed_lines = [line.split() for line in (root / SEED_REL).read_text().splitlines() if line.strip()]
    seed_smiles = {parts[1]: canonical(parts[0]) for parts in seed_lines}
    if set(seed_smiles) != set(SEED_IDS):
        raise ValueError("Unexpected original seed IDs")
    expected = []
    for cid in SEED_IDS:
        parent = old_by_id[cid]
        if parent["gnina_dock_status"] != "DOCK_SUCCESS" or canonical(parent["canonical_smiles"]) != seed_smiles[cid]:
            raise ValueError("Selected seed differs from the original verified screening table")
        expected.append({"compound_id": cid, "role": "SEED_CONTROL", "seed_chembl_id": cid,
                         "canonical_smiles": parent["canonical_smiles"]})
    for row in gen:
        expected.append({"compound_id": row["generated_id"], "role": "MOL2MOL_ANALOGUE",
                         "seed_chembl_id": row["seed_chembl_id"], "canonical_smiles": row["canonical_smiles"]})
    for row, exp in zip(rows, expected):
        if not re.fullmatch(r"[A-Za-z0-9_]+", row["compound_id"]):
            raise ValueError("Unsafe compound ID")
        if {k: row.get(k) for k in IDENTITY_FIELDS} != exp:
            raise ValueError("Planned ID, role, SMILES or ordering differs from the original sources")
        canonical(row["canonical_smiles"])
    if vr["status"] != "PASS_REDOCKING_TOP1" or not 0 <= vr["top1_rmsd_angstrom"] <= 2:
        raise ValueError("Previously validated reference redocking is missing or failed")
    if vr["binary_sha256"] != BINARY_SHA256:
        raise ValueError("Original validated binary differs from this locked protocol")
    for filename, key in [("receptor_B.pdb", "receptor_B_pdb"), ("5i4_bound_B_801.sdf", "reference_sdf")]:
        if sha(root / REF_DIR / filename) != vr["sha256"][key]:
            raise ValueError("Previously validated receptor/reference checksum mismatch")
    sources = {rel: sha(root / rel) for rel in paths}
    return rows, old_by_id, vr, sources


def binary_info(binary):
    if binary is None or not binary.is_file():
        raise FileNotFoundError("Actual docking requires --gnina-bin pointing to the verified GNINA binary")
    if binary.stat().st_size != BINARY_BYTES or sha(binary) != BINARY_SHA256:
        raise ValueError("GNINA binary does not match the official, previously validated v1.3.3 build")
    proc = subprocess.run([str(binary), "--version"], capture_output=True, text=True, timeout=120)
    version = (proc.stdout + "\n" + proc.stderr).strip()
    if proc.returncode != 0 or "v1.3.3" not in version:
        raise RuntimeError("GNINA version/library preflight failed: " + version[-1500:])
    return {"release": "v1.3.3", "sha256": BINARY_SHA256, "size_bytes": BINARY_BYTES,
            "version_output": version, "validated_utc": now()}


def safe_relative(name):
    p = PurePosixPath(name)
    if not name or "\\" in name or p.is_absolute() or p.as_posix() != name or any(v in ("", ".", "..") for v in p.parts):
        raise ValueError("Unsafe checkpoint path: " + name)
    return p


def contained_file(out, name):
    """Resolve data references without permitting paths/symlinks outside OUT."""
    rel = safe_relative(name)
    path = out.joinpath(*rel.parts)
    if not path.resolve().is_relative_to(out.resolve()):
        raise ValueError("Checkpoint path escapes output directory: " + name)
    if path.is_symlink() or any(parent.is_symlink() for parent in path.parents if parent != out.parent):
        raise ValueError("Checkpoint data references must not use symlinks: " + name)
    return path


def restore_archive(archive, out, protocol_sha):
    """Only restore byte-verified data. Never overwrite different local progress."""
    with zipfile.ZipFile(archive) as z:
        members = z.infolist()
        if len(members) > 5000 or sum(m.file_size for m in members) > 200_000_000:
            raise ValueError("Checkpoint is unexpectedly large")
        names = [m.filename for m in members]
        if len(set(names)) != len(names):
            raise ValueError("Duplicate checkpoint paths")
        for member in members:
            safe_relative(member.filename)
            mode = member.external_attr >> 16
            if member.is_dir() or stat.S_ISLNK(mode):
                raise ValueError("Checkpoint must contain regular data files only")
        if "archive_manifest.json" not in names or "checkpoint.json" not in names:
            raise ValueError("This is not a Mol2Mol runner checkpoint")
        inventory = json.loads(z.read("archive_manifest.json"))
        if inventory["protocol_sha256"] != protocol_sha:
            raise ValueError("Checkpoint protocol/input/RDKit/binary identity differs")
        expected = inventory["files"]
        if set(names) != set(expected) | {"archive_manifest.json"}:
            raise ValueError("Checkpoint member list differs from its inventory")
        pending = []
        for name, record in expected.items():
            payload = z.read(name)
            if len(payload) != record["size_bytes"] or hashlib.sha256(payload).hexdigest() != record["sha256"]:
                raise ValueError("Checkpoint member checksum mismatch: " + name)
            dest = contained_file(out, name)
            if dest.exists() and (not dest.is_file() or sha(dest) != record["sha256"]):
                raise ValueError("Local progress differs; restore this ZIP into a new empty output directory")
            pending.append((dest, payload))
        checkpoint = json.loads(z.read("checkpoint.json"))
        if checkpoint["protocol_sha256"] != protocol_sha:
            raise ValueError("Checkpoint state protocol mismatch")
        for dest, payload in pending:
            if not dest.exists():
                atomic_bytes(dest, payload)


def failure_counts(params):
    try:
        values = params.GetFailureCounts()
        names = {int(v): k for k, v in AllChem.EmbedFailureCauses.names.items()}
        return {names.get(i, str(i)): int(v) for i, v in enumerate(values) if v}
    except (AttributeError, TypeError):
        return {}


def prepare_ligand(row, dest, attempts_path):
    source = Chem.MolFromSmiles(row["canonical_smiles"])
    if source is None or len(Chem.GetMolFrags(source)) != 1:
        raise ValueError("Invalid or fragmented input")
    stereo = sum(label == "?" for _, label in Chem.FindMolChiralCenters(source, includeUnassigned=True))
    attempts = []
    for use_random, iterations in [(False, 200), (True, 1000)]:
        for seed in PREP_SETTINGS["seeds"]:
            mol = Chem.AddHs(Chem.Mol(source))
            mol.SetProp("_Name", row["compound_id"])
            mol.SetProp("Original_SMILES", row["canonical_smiles"])
            mol.SetProp("Original_seed_chembl_id", row["seed_chembl_id"])
            params = AllChem.ETKDGv3()
            params.randomSeed = seed
            params.maxIterations = iterations
            params.useRandomCoords = use_random
            if hasattr(params, "trackFailures"):
                params.trackFailures = True
            attempt = {"seed": seed, "useRandomCoords": use_random, "maxIterations": iterations}
            embed = AllChem.EmbedMolecule(mol, params)
            attempt.update(embed_return_code=int(embed), embedding_failure_counts=failure_counts(params))
            if embed != 0:
                attempts.append(attempt)
                atomic_json(attempts_path, {"compound_id": row["compound_id"], "original_smiles": row["canonical_smiles"], "attempts": attempts})
                continue
            if AllChem.MMFFHasAllMoleculeParams(mol):
                attempt["force_field"] = "MMFF"
                state = AllChem.MMFFOptimizeMolecule(mol, maxIters=2000)
            else:
                attempt["force_field"] = "UFF"
                if not AllChem.UFFHasAllMoleculeParams(mol):
                    attempt["optimization_error"] = "Neither MMFF nor UFF has complete parameters"
                    attempts.append(attempt)
                    atomic_json(attempts_path, {"compound_id": row["compound_id"], "original_smiles": row["canonical_smiles"], "attempts": attempts})
                    continue
                state = AllChem.UFFOptimizeMolecule(mol, maxIters=2000)
            attempt["force_field_max_iterations"] = 2000
            attempt["optimization_return_code"] = int(state)
            attempts.append(attempt)
            atomic_json(attempts_path, {"compound_id": row["compound_id"], "original_smiles": row["canonical_smiles"], "attempts": attempts})
            if state != 0:
                continue
            # The defined graph/chiral tags are retained. Unspecified stereocenters
            # remain an uncertainty; no tag is erased to force a successful embed.
            if canonical(Chem.MolToSmiles(Chem.RemoveHs(mol))) != canonical(row["canonical_smiles"]):
                raise ValueError("Preparation changed the defined molecular graph/stereochemistry")
            tmp = dest.with_name(dest.name + ".tmp")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with Chem.SDWriter(str(tmp)) as writer:
                writer.write(mol)
            tmp.replace(dest)
            return stereo
    raise ValueError("ETKDGv3 failed or MMFF/UFF did not converge across the recorded retries; input stereochemistry was not changed")


def read_sdf(path):
    # GNINA SDFs can retain a 2D header despite having 3D coordinates. Repeated
    # checkpoint validation should not flood Colab; invalid records are still
    # rejected explicitly, and the unmodified SDF remains in the checkpoint.
    with rdBase.BlockLogs():
        return list(Chem.SDMolSupplier(str(path), removeHs=False))


def pose_scores(path, row):
    supplier = read_sdf(path)
    if not supplier or any(m is None for m in supplier) or not 1 <= len(supplier) <= DOCK_SETTINGS["num_modes"]:
        raise ValueError("GNINA output must contain 1–5 readable actual poses")
    expected_graph = canonical(row["canonical_smiles"], isomeric=False)
    scores = []
    for rank, mol in enumerate(supplier, 1):
        if not mol.GetNumConformers():
            raise ValueError("GNINA output pose has no coordinates")
        if canonical(Chem.MolToSmiles(Chem.RemoveHs(mol)), isomeric=False) != expected_graph:
            raise ValueError("GNINA output molecular graph differs from its input")
        if not Chem.RemoveHs(mol).HasSubstructMatch(Chem.MolFromSmiles(row["canonical_smiles"]), useChirality=True):
            raise ValueError("GNINA output changed input-defined stereochemistry")
        s = {"compound_id": row["compound_id"], "role": row["role"], "seed_chembl_id": row["seed_chembl_id"], "pose_rank": rank}
        for key in ("minimizedAffinity", "CNNscore", "CNNaffinity"):
            if not mol.HasProp(key):
                raise ValueError("GNINA SDF lacks " + key)
            s[key] = float(mol.GetProp(key))
            if not math.isfinite(s[key]):
                raise ValueError("Non-finite GNINA score")
        s["CNN_VS"] = float(mol.GetProp("CNN_VS")) if mol.HasProp("CNN_VS") else None
        if s["CNN_VS"] is not None and not math.isfinite(s["CNN_VS"]):
            raise ValueError("Non-finite CNN_VS")
        if not -100 < s["minimizedAffinity"] < 100 or not 0 <= s["CNNscore"] <= 1:
            raise ValueError("Unexpected GNINA score range")
        scores.append(s)
    return scores


class Runner:
    def __init__(self, args):
        self.args = args
        self.root = args.repo_root.resolve()
        self.out = args.out.resolve()
        self.input_rows, self.old_by_id, self.vr, sources = checked_inputs(self.root)
        self.binary = args.gnina_bin.resolve() if args.gnina_bin else None
        if self.binary and self.binary.is_relative_to(self.out):
            raise ValueError("Keep the 2GB GNINA binary outside the result/checkpoint directory")
        self.binary_record = None if args.prepare_only else binary_info(self.binary)
        self.protocol = {"schema": 1, "source_sha256": sources, "rdkit_version": rdBase.rdkitVersion,
                         "gnina_release": "v1.3.3", "gnina_binary_sha256": BINARY_SHA256,
                         "target": {"pdb": "7P3V", "chain": "B", "autobox_ligand": "5I4"},
                         "preparation": PREP_SETTINGS, "docking": DOCK_SETTINGS}
        self.protocol_sha = hashlib.sha256(json.dumps(self.protocol, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.out.mkdir(parents=True, exist_ok=True)
        if any(p.is_symlink() for p in self.out.rglob("*")):
            raise ValueError("Output directory must not contain symlinks")
        if args.resume_zip:
            restore_archive(args.resume_zip.resolve(), self.out, self.protocol_sha)
        checkpoint = self.out / "checkpoint.json"
        if checkpoint.exists():
            self.state = read_json(checkpoint)
            if self.state.get("protocol_sha256") != self.protocol_sha:
                raise ValueError("Existing output protocol differs; use a new output directory")
        else:
            if any(p.is_file() for p in self.out.rglob("*")):
                raise ValueError("Output contains files without a valid checkpoint; use an empty directory")
            self.state = {"schema": 1, "protocol_sha256": self.protocol_sha, "created_utc": now(),
                          "rows": {r["compound_id"]: dict(r, status="NOT_RUN", attempts=[]) for r in self.input_rows}}
        self.verify_state()
        if getattr(args, "runtime_setup", None):
            setup_bytes = args.runtime_setup.read_bytes()
            if not isinstance(json.loads(setup_bytes), dict):
                raise ValueError("Runtime setup log must be a JSON object")
            setup_sha = hashlib.sha256(setup_bytes).hexdigest()
            setup_dest = self.out / "runtime_setup" / ("setup_" + setup_sha[:16] + ".json")
            if setup_dest.exists():
                if not setup_dest.is_file() or setup_dest.read_bytes() != setup_bytes:
                    raise ValueError("Runtime setup hash-name collision; refusing to overwrite a different log")
            else:
                atomic_bytes(setup_dest, setup_bytes)
        for name in ("prepared_ligands", "docked_poses", "logs", "preparation", "reference"):
            (self.out / name).mkdir(exist_ok=True)
        atomic_bytes(self.out / "input_compounds.csv", (self.root / INPUT_REL).read_bytes())
        atomic_json(self.out / "protocol.json", self.protocol)
        for name in ("receptor_B.pdb", "5i4_bound_B_801.sdf"):
            atomic_bytes(self.out / "reference" / name, (self.root / REF_DIR / name).read_bytes())
        if self.binary_record:
            self.state["latest_binary_preflight"] = self.binary_record
        try:
            commit = subprocess.check_output(["git", "-C", str(self.root), "rev-parse", "HEAD"], text=True).strip()
        except (OSError, subprocess.CalledProcessError):
            commit = "UNKNOWN_NOT_A_GIT_CHECKOUT"
        self.state.setdefault("source_git_commits", [])
        if commit not in self.state["source_git_commits"]:
            self.state["source_git_commits"].append(commit)
        self.state["runner_source_sha256"] = sha(Path(__file__))

    def verify_state(self):
        if set(self.state["rows"]) != {r["compound_id"] for r in self.input_rows}:
            raise ValueError("Checkpoint compound ID set differs from the input")
        allowed = PENDING_STATUSES | TERMINAL_FAILURES | {"DOCK_SUCCESS"}
        for row in self.input_rows:
            old = self.state["rows"][row["compound_id"]]
            if any(old.get(k) != row[k] for k in IDENTITY_FIELDS) or old.get("status") not in allowed:
                raise ValueError("Checkpoint input identity/status mismatch")
            for rel, expected in old.get("artifact_sha256", {}).items():
                file = contained_file(self.out, rel)
                if not file.is_file() or sha(file) != expected:
                    raise ValueError("Checkpoint artifact changed or disappeared: " + rel)
            for key in ("prepared_file", "pose_file"):
                if old.get(key):
                    contained_file(self.out, old[key])
                    if old[key] not in old.get("artifact_sha256", {}):
                        raise ValueError("Referenced checkpoint artifact lacks its hash: " + key)
            if old["status"] == "PREPARED" and not old.get("prepared_file"):
                raise ValueError("Prepared checkpoint row lacks its preserved ligand")
            if old.get("prepared_file"):
                prepared = read_sdf(self.out / old["prepared_file"])
                if len(prepared) != 1 or prepared[0] is None:
                    raise ValueError("Preserved prepared ligand is unreadable")
                heavy = Chem.RemoveHs(prepared[0])
                if canonical(Chem.MolToSmiles(heavy), isomeric=False) != canonical(row["canonical_smiles"], isomeric=False):
                    raise ValueError("Prepared checkpoint ligand graph differs from its input")
                if not heavy.HasSubstructMatch(Chem.MolFromSmiles(row["canonical_smiles"]), useChirality=True):
                    raise ValueError("Prepared checkpoint ligand changed input-defined stereochemistry")
            if old["status"] == "DOCK_SUCCESS":
                if not old.get("pose_file") or not old.get("prepared_file"):
                    raise ValueError("Successful checkpoint row lacks preserved artifacts")
                poses = pose_scores(self.out / old["pose_file"], row)
                first = poses[0]
                best = min(poses, key=lambda p: p["minimizedAffinity"])
                expected_scores = {"rank1_affinity_kcal_mol": first["minimizedAffinity"],
                    "rank1_cnn_pose_score": first["CNNscore"], "rank1_cnn_affinity": first["CNNaffinity"],
                    "rank1_CNN_VS": first["CNN_VS"], "best_affinity_kcal_mol": best["minimizedAffinity"],
                    "best_affinity_pose_rank": best["pose_rank"], "num_poses": len(poses)}
                if any(old.get(key) != value for key, value in expected_scores.items()):
                    raise ValueError("Checkpoint score table disagrees with its actual SDF")
            if old["status"] in {"PREPARING", "DOCKING"}:
                old["status"] = "INTERRUPTED"
                old["error"] = "Previous process stopped before an atomic completion checkpoint"

    def mark_artifacts(self, row, files):
        row["artifact_sha256"] = {str(p.relative_to(self.out)): sha(p) for p in files if p.is_file()}

    def process(self, input_row):
        cid = input_row["compound_id"]
        previous = self.state["rows"][cid]
        history = list(previous.get("attempts", []))
        previous_number = previous.get("attempt_number", 0)
        if previous_number and all(h["attempt_number"] != previous_number for h in history):
            history.append({"attempt_number": previous_number, "status": previous["status"],
                            "error": previous.get("error", ""),
                            "artifact_sha256": previous.get("artifact_sha256", {})})
        attempt_no = max([previous_number] + [h["attempt_number"] for h in history]) + 1
        row = dict(input_row, status="PREPARING", attempts=history, attempt_number=attempt_no, error="")
        self.state["rows"][cid] = row
        started = time.monotonic()
        prefix = f"{cid}.attempt{attempt_no:03d}"
        ligand = self.out / "prepared_ligands" / (prefix + ".sdf")
        prep_log = self.out / "preparation" / (prefix + ".json")
        stdout = self.out / "logs" / (prefix + ".stdout.txt")
        stderr = self.out / "logs" / (prefix + ".stderr.txt")
        error_file = self.out / "logs" / (prefix + ".error.txt")
        pose = self.out / "docked_poses" / (prefix + ".sdf")
        cmd_file = self.out / "logs" / (prefix + ".command.json")
        artifacts = [ligand, prep_log, stdout, stderr, error_file, pose, cmd_file]
        print(f"{cid}: {input_row['role']} | starting attempt {attempt_no}; preparing 3D ligand", flush=True)
        self.save(export_zip=False)
        interrupted = False
        try:
            if previous["status"] == "PREPARED":
                source = contained_file(self.out, previous["prepared_file"])
                atomic_bytes(ligand, source.read_bytes())
                row["unassigned_stereocenter_count"] = previous["unassigned_stereocenter_count"]
                atomic_json(prep_log, {"compound_id": cid, "original_smiles": input_row["canonical_smiles"],
                    "reused_verified_prepared_file": previous["prepared_file"], "sha256": sha(source),
                    "protocol_sha256": self.protocol_sha})
            else:
                row["unassigned_stereocenter_count"] = prepare_ligand(input_row, ligand, prep_log)
            row["prepared_file"] = str(ligand.relative_to(self.out))
            row["status"] = "PREPARED"
            if not self.args.prepare_only:
                row["status"] = "DOCKING"
                self.mark_artifacts(row, artifacts)
                self.save(export_zip=False)
                cmd = [str(self.binary), "-r", str(self.out / "reference/receptor_B.pdb"), "-l", str(ligand),
                       "--autobox_ligand", str(self.out / "reference/5i4_bound_B_801.sdf"),
                       "--seed", "42", "--exhaustiveness", "8", "--num_modes", "5",
                       "--cnn_scoring", "rescore", "--cpu", "2", "-o", str(pose)]
                atomic_json(cmd_file, {"arguments": cmd, "started_utc": now(), "binary_sha256": BINARY_SHA256})
                print(f"{cid}: 3D preparation complete; GNINA started (timeout {DOCK_SETTINGS['timeout_seconds']} seconds)", flush=True)
                with stdout.open("wb") as out_f, stderr.open("wb") as err_f:
                    proc = subprocess.run(cmd, stdout=out_f, stderr=err_f, timeout=DOCK_SETTINGS["timeout_seconds"])
                row["gnina_return_code"] = proc.returncode
                if proc.returncode != 0:
                    raise RuntimeError("GNINA exit " + str(proc.returncode) + "; see per-attempt stderr log")
                scores = pose_scores(pose, input_row)
                first = scores[0]
                best = min(scores, key=lambda p: p["minimizedAffinity"])
                row.update(status="DOCK_SUCCESS", pose_file=str(pose.relative_to(self.out)), num_poses=len(scores),
                           rank1_affinity_kcal_mol=first["minimizedAffinity"], rank1_cnn_pose_score=first["CNNscore"],
                           rank1_cnn_affinity=first["CNNaffinity"], rank1_CNN_VS=first["CNN_VS"],
                           best_affinity_kcal_mol=best["minimizedAffinity"], best_affinity_pose_rank=best["pose_rank"])
        except KeyboardInterrupt:
            row["status"] = "INTERRUPTED"
            row["error"] = "KeyboardInterrupt; previously completed compounds are preserved"
            atomic_bytes(error_file, (row["error"] + "\n").encode())
            interrupted = True
        except Exception as exc:
            row["status"] = "PREPARATION_FAILED" if row["status"] == "PREPARING" else "DOCK_FAILED"
            row["error"] = type(exc).__name__ + ": " + str(exc)
            atomic_bytes(error_file, (row["error"] + "\n").encode())
        finally:
            row["elapsed_seconds"] = round(time.monotonic() - started, 3)
            row["updated_utc"] = now()
            self.mark_artifacts(row, artifacts)
            history.append({"attempt_number": attempt_no, "status": row["status"], "updated_utc": row["updated_utc"],
                            "error": row["error"], "artifact_sha256": dict(row["artifact_sha256"])})
            self.save(export_zip=True)
            print(f"{cid}: {row['status']} | poses={row.get('num_poses', 'N/A')} | {row.get('error', '')[:200]}", flush=True)
        if interrupted:
            raise KeyboardInterrupt

    def comparisons(self):
        rows = []
        for input_row in self.input_rows:
            if input_row["role"] != "MOL2MOL_ANALOGUE":
                continue
            analogue = self.state["rows"][input_row["compound_id"]]
            seed_id = input_row["seed_chembl_id"]
            parent = self.state["rows"][seed_id]
            historical = self.old_by_id[seed_id]
            row = {"compound_id": input_row["compound_id"], "seed_chembl_id": seed_id,
                   "analogue_status": analogue["status"], "current_seed_status": parent["status"],
                   "historical_seed_rank1_affinity_REFERENCE_ONLY": historical["gnina_rank1_affinity_kcal_mol"],
                   "historical_seed_rank1_CNNscore_REFERENCE_ONLY": historical["gnina_rank1_cnn_pose_score"]}
            if analogue["status"] == parent["status"] == "DOCK_SUCCESS":
                row.update(analogue_rank1_affinity=analogue["rank1_affinity_kcal_mol"],
                           current_seed_rank1_affinity=parent["rank1_affinity_kcal_mol"],
                           delta_rank1_affinity=analogue["rank1_affinity_kcal_mol"] - parent["rank1_affinity_kcal_mol"],
                           analogue_rank1_CNNscore=analogue["rank1_cnn_pose_score"],
                           current_seed_rank1_CNNscore=parent["rank1_cnn_pose_score"],
                           delta_rank1_CNNscore=analogue["rank1_cnn_pose_score"] - parent["rank1_cnn_pose_score"])
            rows.append(row)
        return rows

    def save(self, export_zip=True):
        ordered = [self.state["rows"][r["compound_id"]] for r in self.input_rows]
        counts = {"total": len(ordered), "success": sum(r["status"] == "DOCK_SUCCESS" for r in ordered),
                  "preparation_failed": sum(r["status"] == "PREPARATION_FAILED" for r in ordered),
                  "docking_failed": sum(r["status"] == "DOCK_FAILED" for r in ordered),
                  "not_run": sum(r["status"] in PENDING_STATUSES for r in ordered),
                  "prepared_not_docked": sum(r["status"] == "PREPARED" for r in ordered),
                  "interrupted": sum(r["status"] == "INTERRUPTED" for r in ordered)}
        counts["attempted"] = counts["success"] + counts["preparation_failed"] + counts["docking_failed"]
        counts["preparation_attempted"] = sum(r["status"] != "NOT_RUN" for r in ordered)
        all_poses = []
        for row in ordered:
            if row["status"] == "DOCK_SUCCESS":
                all_poses.extend(pose_scores(self.out / row["pose_file"], row))
        counts["actual_pose_rows"] = len(all_poses)
        if self.args.prepare_only:
            status = "PREPARATION_ONLY_NOT_NEW_DOCKING"
        elif counts["not_run"]:
            status = "DOCKING_PARTIAL"
        elif counts["preparation_failed"] + counts["docking_failed"]:
            status = "DOCKING_ATTEMPTED_ALL_WITH_FAILURES"
        else:
            status = "DOCKING_ALL_SUCCESS"
        self.state["updated_utc"] = now()
        atomic_json(self.out / "checkpoint.json", self.state)
        atomic_csv(self.out / "candidate_results.csv", ordered, RESULT_FIELDS)
        atomic_csv(self.out / "all_pose_scores.csv", all_poses, POSE_FIELDS)
        atomic_csv(self.out / "comparison_to_current_seeds.csv", self.comparisons(), COMPARISON_FIELDS)
        manifest = {"status": status, "mode": "prepare_only" if self.args.prepare_only else "actual_GNINA",
            "updated_utc": self.state["updated_utc"], "protocol_sha256": self.protocol_sha, "counts": counts,
            "by_role": {role: {"total": sum(r["role"] == role for r in ordered),
                               "success": sum(r["role"] == role and r["status"] == "DOCK_SUCCESS" for r in ordered)}
                        for role in ("SEED_CONTROL", "MOL2MOL_ANALOGUE")},
            "source_git_commits": self.state.get("source_git_commits", []),
            "runner_source_sha256": self.state.get("runner_source_sha256"),
            "historical_reference_redocking": {"status": self.vr["status"], "top1_rmsd_angstrom": self.vr["top1_rmsd_angstrom"],
                "scope": "Previously validated reference pose recovery; not a new redocking in this run"},
            "scientific_limits": ["Scores are computational, not measured BRAF inhibition or safety.",
                "20 generated records include 18 non-isomeric connectivities; preserve their exact defined stereochemistry.",
                "One prepared conformer per successful molecule; protonation, tautomer and unspecified stereocenter states are not exhaustively explored.",
                "Rank 1 is the first GNINA output pose, not necessarily the minimum-affinity pose.",
                "Negative analogue-minus-current-seed affinity delta and positive CNNscore delta are separate exploratory directions, not a combined efficacy score.",
                "No RMSD is computed between different compounds or between generated compounds and 5I4."]}
        atomic_json(self.out / "run_manifest.json", manifest)
        if export_zip:
            self.export_zip()
        return manifest

    def export_zip(self):
        files = sorted(p for p in self.out.rglob("*") if p.is_file() and p.name not in {"latest_checkpoint.zip", "archive_manifest.json"}
                       and not p.name.endswith((".tmp", ".zip")))
        if any(p.is_symlink() for p in files):
            raise ValueError("Refusing to archive output symlinks")
        inventory = {str(p.relative_to(self.out)): {"size_bytes": p.stat().st_size, "sha256": sha(p)} for p in files}
        record = {"schema": 1, "protocol_sha256": self.protocol_sha, "files": inventory}
        tmp = self.out / "latest_checkpoint.zip.tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            for p in files:
                z.write(p, str(p.relative_to(self.out)))
            z.writestr("archive_manifest.json", json_bytes(record))
        with zipfile.ZipFile(tmp) as z:
            bad = z.testzip()
            if bad is not None:
                raise ValueError("Checkpoint ZIP CRC failure: " + bad)
        tmp.replace(self.out / "latest_checkpoint.zip")

    def run(self):
        attempted = 0
        self.save()
        try:
            for row in self.input_rows:
                existing = self.state["rows"][row["compound_id"]]
                if existing["status"] == "DOCK_SUCCESS":
                    continue
                if self.args.prepare_only and existing["status"] == "PREPARED":
                    continue
                if existing["status"] in TERMINAL_FAILURES and not self.args.retry_failed:
                    continue
                if self.args.max_new and attempted >= self.args.max_new:
                    break
                attempted += 1
                self.process(row)
        except KeyboardInterrupt:
            print("Interrupted: completed molecules and latest_checkpoint.zip were preserved.", file=sys.stderr, flush=True)
            return 130
        finally:
            manifest = self.save()
            print(json.dumps({"status": manifest["status"], "counts": manifest["counts"],
                              "new_attempts_this_call": attempted,
                              "checkpoint_zip": str(self.out / "latest_checkpoint.zip")}, ensure_ascii=False), flush=True)
        return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--gnina-bin", type=Path)
    parser.add_argument("--max-new", type=int, default=0, help="New molecule attempts this invocation; 0 means all remaining")
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--resume-zip", type=Path)
    parser.add_argument("--runtime-setup", type=Path, help="JSON setup log to preserve in the first and later checkpoint ZIPs")
    parser.add_argument("--retry-failed", action="store_true")
    args = parser.parse_args()
    if args.max_new < 0:
        parser.error("--max-new must be nonnegative")
    runner = Runner(args)
    return runner.run()


if __name__ == "__main__":
    sys.exit(main())
