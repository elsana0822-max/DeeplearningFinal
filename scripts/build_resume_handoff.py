#!/usr/bin/env python3
"""Build and verify the current BRAF project handoff without changing Git.

Only Git-tracked files and non-ignored new files inside this checkout are used.
The two large, already committed REINVENT TL weights are referenced with their
exact hashes and commit-pinned GitHub URLs instead of being duplicated in ZIP.
Run only after the current checkpoint and state documents have been completed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
from urllib.parse import quote
import zipfile


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "elsana0822-max/DeeplearningFinal"
DEFAULT_OUTPUT = "handoff/BRAF_V600E_2026-12-14_Report_Skill_Ready.zip"
CHECKPOINT_PATH = "docs/RESUME_CHECKPOINT_2026-12-14.md"
STATE_PATH = "docs/RESUME_STATE_2026-12-14.json"
EXTERNAL_MODELS = (
    "experiment/results/reinvent4_tl_cpu/BRAF_train_adapted_agent.model",
    "experiment/results/reinvent4_tl_cpu/BRAF_train_adapted_agent.model.2.chkpt",
)
FIXED_ZIP_TIME = (2026, 12, 14, 0, 0, 0)
GENERATED_NAMES = {
    "00_START_HERE.md", "CURRENT_VERIFIED_STATE.json", "CHECKSUMS.csv",
    "EXTERNAL_MODEL_ARTIFACTS.csv", "PACKAGE_BUILD_INFO.json",
    "verify_package.py",
}

# This embedded verifier is deliberately independent of third-party packages,
# Git, the network, and the scientific runtime used to produce the experiment.
VERIFIER_SOURCE = r'''#!/usr/bin/env python3
"""Verify every packaged file's size and SHA256; no network or pip required.

After extraction: python verify_package.py
Before extraction: python verify_package.py --archive /path/to/package.zip
CHECKSUMS.csv lists all other files. It cannot include its own checksum.
This checks transport integrity, not a digital signature or scientific validity.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import sys
import zipfile


def safe_path(name):
    p = PurePosixPath(name)
    if (not name or name != p.as_posix() or p.is_absolute()
            or "\\" in name or ".." in p.parts or "\x00" in name):
        raise ValueError("Unsafe package path: " + repr(name))
    return p


def read_checksums(data):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""))
    if reader.fieldnames != ["path", "size_bytes", "sha256"]:
        raise ValueError("Unexpected CHECKSUMS.csv columns")
    rows = {}
    for row in reader:
        name = row["path"]
        safe_path(name)
        if name == "CHECKSUMS.csv" or name in rows:
            raise ValueError("Duplicate or self-referencing checksum: " + name)
        size = int(row["size_bytes"])
        digest = row["sha256"]
        if size < 0 or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("Invalid checksum row: " + name)
        rows[name] = (size, digest)
    if not rows:
        raise ValueError("Empty checksum manifest")
    return rows


def compare_file(name, stream, expected):
    digest = hashlib.sha256()
    size = 0
    while True:
        data = stream.read(1024 * 1024)
        if not data:
            break
        size += len(data)
        digest.update(data)
    if (size, digest.hexdigest()) != expected:
        raise ValueError("Size/SHA256 mismatch: " + name)
    return size


def verify_archive(path):
    with zipfile.ZipFile(path) as archive:
        names = []
        for info in archive.infolist():
            safe_path(info.filename)
            if info.is_dir():
                raise ValueError("Unexpected directory entry: " + info.filename)
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Symbolic link in archive: " + info.filename)
            names.append(info.filename)
        if len(names) != len(set(names)):
            raise ValueError("Duplicate ZIP members")
        rows = read_checksums(archive.read("CHECKSUMS.csv"))
        expected_names = set(rows) | {"CHECKSUMS.csv"}
        if set(names) != expected_names:
            raise ValueError("ZIP file inventory does not match CHECKSUMS.csv")
        total = 0
        for name, expected in rows.items():
            with archive.open(name) as stream:
                total += compare_file(name, stream, expected)
        bad_crc = archive.testzip()
        if bad_crc:
            raise ValueError("ZIP CRC failure: " + bad_crc)
        return {"status": "PASS", "mode": "archive", "verified_files": len(rows),
                "verified_bytes": total, "zip_members": len(names)}


def verify_directory(root):
    root = root.resolve()
    rows = read_checksums((root / "CHECKSUMS.csv").read_bytes())
    total = 0
    for name, expected in rows.items():
        path = root.joinpath(*safe_path(name).parts)
        current = root
        for part in safe_path(name).parts:
            current = current / part
            if current.is_symlink():
                raise ValueError("Symbolic link in extracted path: " + name)
        if not path.is_file() or not path.resolve().is_relative_to(root):
            raise ValueError("Missing or unsafe file: " + name)
        with path.open("rb") as stream:
            total += compare_file(name, stream, expected)
    # Extra files such as later analysis outputs do not invalidate an extracted
    # copy; the archive verifier additionally requires an exact file inventory.
    return {"status": "PASS", "mode": "directory", "verified_files": len(rows),
            "verified_bytes": total}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--archive", type=Path)
    group.add_argument("--root", type=Path,
                       default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    result = (verify_archive(args.archive) if args.archive
              else verify_directory(args.root))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("PACKAGE VERIFICATION FAILED: " + str(exc), file=sys.stderr)
        raise SystemExit(1)
'''


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), *args])


def checked_relative_path(name: str) -> PurePosixPath:
    path = PurePosixPath(name)
    if (not name or name != path.as_posix() or path.is_absolute()
            or "\\" in name or ".." in path.parts or "\x00" in name):
        raise ValueError("Unsafe repository-relative path: " + repr(name))
    return path


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def csv_bytes(fieldnames: list[str], rows: list[dict]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def json_bytes(value: dict) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def excluded_reason(path: PurePosixPath) -> str | None:
    name = path.as_posix()
    if any(part in {".git", "__pycache__", ".ipynb_checkpoints"}
           for part in path.parts):
        return "Git/runtime internals"
    if path.suffix.lower() in {".pyc", ".pyo"}:
        return "Python bytecode"
    if path.parts[0] == "handoff" and path.suffix.lower() == ".zip":
        return "Previous/current handoff ZIP; avoid recursively nesting snapshots"
    if path.parts[0] == "handoff" and "PACKAGE_MANIFEST" in path.name and path.suffix.lower() == ".json":
        return "External ZIP receipt; avoid including this package's own future hash"
    if name in EXTERNAL_MODELS:
        return "Large model retained in GitHub; see EXTERNAL_MODEL_ARTIFACTS.csv"
    if (path.name == ".env" or path.name.startswith(".env.")
            or path.suffix.lower() in {".key", ".pem", ".p12"}):
        return "Credential/key file"
    if path.name.startswith("W13_") and path.suffix.lower() == ".pdf":
        return "Course handout excluded from the public handoff"
    return None


def build_package(root: Path, source_commit: str, output: Path) -> dict:
    root = root.resolve()
    output = output.resolve()
    if not output.is_relative_to(root) or output.suffix.lower() != ".zip":
        raise ValueError("Output must be a .zip file inside the project checkout")
    output_relative = output.relative_to(root).as_posix()
    if not re.fullmatch(r"[0-9a-fA-F]{40}", source_commit):
        raise ValueError("--source-commit must be a full 40-character commit SHA")
    commit = git(root, "rev-parse", "--verify", source_commit + "^{commit}").decode().strip()
    if commit.lower() != source_commit.lower():
        raise ValueError("Source commit did not resolve to the requested commit")

    listed = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    names = sorted({os.fsdecode(item) for item in listed.split(b"\x00") if item})
    if not names:
        raise RuntimeError("No repository files were found")
    for required in (CHECKPOINT_PATH, STATE_PATH, *EXTERNAL_MODELS):
        if required not in names:
            raise FileNotFoundError("Required current source is not in the Git file inventory: " + required)

    package: dict[str, bytes] = {}
    excluded = []
    for name in names:
        # The previous build's own output must not alter metadata on a rerun.
        if name == output_relative:
            continue
        relative = checked_relative_path(name)
        reason = excluded_reason(relative)
        if reason:
            excluded.append({"path": name, "reason": reason})
            continue
        if name in GENERATED_NAMES:
            raise ValueError("Repository file collides with generated package metadata: " + name)
        path = root.joinpath(*relative.parts)
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError("Refusing symlink or path outside checkout: " + name)
        if not path.is_file():
            raise FileNotFoundError("Git inventory member is not a file: " + name)
        package[name] = path.read_bytes()

    checkpoint = package[CHECKPOINT_PATH]
    state = package[STATE_PATH]
    if not checkpoint.strip():
        raise ValueError("Resume checkpoint is empty")
    parsed_state = json.loads(state)
    if not isinstance(parsed_state, dict) or not parsed_state:
        raise ValueError("Resume state must be a nonempty JSON object")

    # Confirm that each omitted weight is actually available at the immutable
    # commit used by its download link, with exactly the same local bytes.
    model_rows = []
    for name in EXTERNAL_MODELS:
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("Missing/symlink external model: " + name)
        data = path.read_bytes()
        local_blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        source_blob = git(root, "rev-parse", commit + ":" + name).decode().strip()
        if local_blob != source_blob:
            raise ValueError("External model bytes differ from source commit: " + name)
        encoded_name = quote(name, safe="/")
        model_rows.append({
            "path": name, "size_bytes": len(data), "sha256": sha256(data),
            "source_commit": commit,
            "permalink": f"https://github.com/{REPOSITORY}/blob/{commit}/{encoded_name}",
            "raw_url": f"https://raw.githubusercontent.com/{REPOSITORY}/{commit}/{encoded_name}",
        })

    # The checkpoint lives in docs/ and uses links relative to that directory.
    # A byte-for-byte copy at ZIP root would make those links point outside the
    # extracted package. Keep the original in place and add a root entry page.
    package["00_START_HERE.md"] = (
        "# BRAF V600E 프로젝트 — 최신 인수인계 시작\n\n"
        f"먼저 [최신 재개 안내]({CHECKPOINT_PATH})를 읽는다. "
        "실제 완료 범위, 실패 기록, 보고서용 근거와 다음 작업이 정리되어 있다.\n\n"
        "- [현재 검증 상태](CURRENT_VERIFIED_STATE.json)\n"
        "- [Solar Pro4 실행 안내](report/SOLAR_PRO4_EXECUTION_GUIDE.md)\n"
        "- [보고서 작성 Skill](skill/screening-report/SKILL.md)\n"
        "- [패키지 구성과 제외 파일](PACKAGE_BUILD_INFO.json)\n"
        "- [외부 모델 파일의 고정 주소·SHA256](EXTERNAL_MODEL_ARTIFACTS.csv)\n\n"
        "압축을 푼 폴더에서 `python verify_package.py`로 파일의 크기와 SHA256을 검사한다. "
        "이는 저장 파일의 무결성 검사이며 모델 재학습이나 최종 보고서 재생은 아니다.\n"
    ).encode("utf-8")
    package["CURRENT_VERIFIED_STATE.json"] = state
    package["EXTERNAL_MODEL_ARTIFACTS.csv"] = csv_bytes(
        ["path", "size_bytes", "sha256", "source_commit", "permalink", "raw_url"], model_rows)
    package["verify_package.py"] = VERIFIER_SOURCE.encode("utf-8")
    package["PACKAGE_BUILD_INFO.json"] = json_bytes({
        "format_version": 1,
        "repository": f"https://github.com/{REPOSITORY}",
        "source_commit": commit,
        "source_commit_role": "Immutable baseline and external-model download reference; included files are the current checkout bytes.",
        "inventory_command": "git ls-files -z --cached --others --exclude-standard",
        "deterministic_zip_timestamp": "2026-12-14T00:00:00",
        "checkpoint_source": CHECKPOINT_PATH,
        "state_source": STATE_PATH,
        "excluded_files": excluded,
        "checksum_scope": "Every ZIP member except CHECKSUMS.csv itself; SHA256 and exact byte counts.",
        "external_models": len(model_rows),
        "verification_scope": "File inventory, byte lengths, SHA256, and ZIP CRC; not model retraining or Solar report reproduction.",
    })
    package["CHECKSUMS.csv"] = csv_bytes(
        ["path", "size_bytes", "sha256"],
        [{"path": name, "size_bytes": len(data), "sha256": sha256(data)}
         for name, data in sorted(package.items())])

    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=".resume-build-", suffix=".zip", dir=output.parent)
    os.close(fd)
    temporary_path = Path(temporary_name)
    try:
        with zipfile.ZipFile(temporary_path, "w", compression=zipfile.ZIP_DEFLATED,
                             compresslevel=9, allowZip64=True) as archive:
            for name, data in sorted(package.items()):
                info = zipfile.ZipInfo(name, date_time=FIXED_ZIP_TIME)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

        # Execute the exact standalone verifier embedded in this ZIP. Verify all
        # entries before atomically publishing the new handoff at its final path.
        with tempfile.TemporaryDirectory(prefix="resume-verify-") as temp_dir:
            verifier = Path(temp_dir) / "verify_package.py"
            verifier.write_text(VERIFIER_SOURCE, encoding="utf-8")
            verification = json.loads(subprocess.check_output(
                [sys.executable, str(verifier), "--archive", str(temporary_path)], text=True))
        if verification["status"] != "PASS":
            raise RuntimeError("Package verification did not pass")
        os.replace(temporary_path, output)
    finally:
        temporary_path.unlink(missing_ok=True)

    return {
        "output": str(output), "source_commit": commit,
        "size_bytes": output.stat().st_size,
        "sha256": sha256(output.read_bytes()),
        "package_members": len(package), "external_model_artifacts": len(model_rows),
        "verification": verification,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-commit", required=True,
                        help="Full existing Git commit SHA for immutable model download references")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", default=DEFAULT_OUTPUT,
                        help="Project-relative ZIP output (default: %(default)s)")
    args = parser.parse_args()
    root = args.root.resolve()
    output = Path(args.output)
    if not output.is_absolute():
        output = root / output
    result = build_package(root, args.source_commit, output)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
