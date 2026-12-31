#!/usr/bin/env python3

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
from uuid import uuid4


def digest(path):
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_path(root, relative):
    parts = PurePosixPath(relative)
    if parts.is_absolute() or ".." in parts.parts or not parts.parts:
        raise ValueError("Invalid SDK path " + relative)
    result = root.joinpath(*parts.parts)
    resolved = result.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError("SDK path escapes its directory " + relative)
    if result.is_symlink():
        raise ValueError("SDK file is a symbolic link " + relative)
    return result


def write_atomic(path, data, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".omnirouter-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def report_revisions(sdk, projects):
    if shutil.which("git") is None:
        return
    for project in projects:
        result = subprocess.run(
            ["git", "-C", str(sdk / project["path"]), "rev-parse", "HEAD"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            check=False,
        )
        if result.returncode == 0 and result.stdout.strip() != project["revision"]:
            print("Base revision differs for " + project["path"])


def main():
    parser = argparse.ArgumentParser(description="Apply the OmniRouter SDK source overlay")
    parser.add_argument("sdk", type=Path, help="Root directory of the extracted RK3566 SDK")
    parser.add_argument("--check", action="store_true", help="Validate without writing SDK files")
    args = parser.parse_args()
    software = Path(__file__).resolve().parents[1]
    manifest = json.loads((software / "sdk-manifest.json").read_text(encoding="utf-8"))
    sdk = args.sdk.expanduser().resolve()
    overlay = (software / "sdk-overlay").resolve()
    if not (sdk / "kernel/Makefile").is_file() or not (sdk / "build.sh").is_file():
        raise ValueError("Expected a Rockchip SDK containing kernel/Makefile and build.sh")

    pending = []
    conflicts = []
    already_applied = 0
    for entry in manifest["files"]:
        source = checked_path(overlay, entry["path"])
        target = checked_path(sdk, entry["path"])
        if digest(source) != entry["sha256"]:
            raise ValueError("Overlay checksum mismatch for " + entry["path"])
        current = digest(target)
        if current == entry["sha256"]:
            already_applied += 1
        elif target.exists() and not target.is_file():
            conflicts.append(entry["path"])
        elif current == entry["base_sha256"]:
            pending.append((entry, source, target, current))
        else:
            conflicts.append(entry["path"])

    report_revisions(sdk, manifest["projects"])
    if conflicts:
        raise ValueError("Resolve these local SDK changes before applying\n" + "\n".join(conflicts))
    print(f"Verified {len(manifest['files'])} source files")
    print(f"Already applied {already_applied}, pending {len(pending)}")
    if args.check or not pending:
        return 0

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    backup = sdk / ".omnirouter/backups" / stamp
    backup.mkdir(parents=True)
    records = []
    for entry, source, target, current in pending:
        mode = stat.S_IMODE(target.stat().st_mode) if target.exists() else None
        records.append({"path": entry["path"], "existed": current is not None, "mode": mode})
        if current is not None:
            saved = backup / entry["path"]
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, saved)
    (backup / "backup-manifest.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    applied = []
    try:
        for entry, source, target, current in pending:
            if digest(target) != current:
                raise ValueError("SDK file changed during application " + entry["path"])
            data = source.read_bytes()
            if hashlib.sha256(data).hexdigest() != entry["sha256"]:
                raise ValueError("Overlay file changed during application " + entry["path"])
            write_atomic(target, data, entry["mode"])
            applied.append((entry, target, current))
    except Exception:
        for entry, target, current in reversed(applied):
            saved = backup / entry["path"]
            if current is None:
                target.unlink()
            else:
                write_atomic(target, saved.read_bytes(), stat.S_IMODE(saved.stat().st_mode))
        raise

    print("SDK source overlay applied")
    print("Original files saved in " + str(backup))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
