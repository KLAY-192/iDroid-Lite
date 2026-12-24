#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only listing of a C57 Pro firmware archive; never extracts or flashes it."""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

INTERESTING = {".pac", ".img", ".bin", ".dtb", ".dtbo", ".xml", ".json", ".txt"}
ARCHIVE_TOOLS = ("7z", "7zz", "7za")


def parse_listing(output: str) -> list[tuple[str, int | None, bool]]:
    """Parse 7-Zip's -slt listing into (path, size, is_directory) entries."""
    entries: list[tuple[str, int | None, bool]] = []
    for block in output.split("\n\n"):
        fields: dict[str, str] = {}
        for line in block.splitlines():
            if " = " in line:
                key, value = line.split(" = ", 1)
                fields[key.strip()] = value.strip()
        name = fields.get("Path")
        if not name or name in ("----------",):
            continue
        if "Type" in fields and "Size" not in fields and "Folder" not in fields:
            continue
        try:
            size = int(fields["Size"]) if "Size" in fields else None
        except ValueError:
            size = None
        is_dir = fields.get("Folder") == "+" or fields.get("Attributes", "").startswith("D")
        entries.append((name, size, is_dir))
    return entries


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="local .rar/.zip firmware archive")
    parser.add_argument("--no-hash", action="store_true", help="skip hashing the full archive")
    args = parser.parse_args()

    archive = args.archive.expanduser().resolve()
    if not archive.is_file():
        parser.error(f"archive does not exist or is not a file: {archive}")

    tool = next((shutil.which(name) for name in ARCHIVE_TOOLS if shutil.which(name)), None)
    if not tool:
        print("ERROR: 7-Zip command-line tool not found (expected 7z, 7zz, or 7za).", file=sys.stderr)
        return 2

    print("=== ARCHIVE ===")
    print(f"Name: {archive.name}")
    print(f"Bytes: {archive.stat().st_size}")
    if not args.no_hash:
        print(f"SHA256: {sha256_file(archive)}")

    result = subprocess.run(
        [tool, "l", "-slt", str(archive)],
        check=False,
        capture_output=True,
        text=True,
        errors="replace",
    )
    if result.returncode != 0:
        print("ERROR: archive listing failed; no files were extracted.", file=sys.stderr)
        if result.stderr:
            print(result.stderr.strip(), file=sys.stderr)
        return result.returncode or 1

    entries = parse_listing(result.stdout)
    print("=== FIRMWARE-RELEVANT ARCHIVE ENTRIES (NO EXTRACTION) ===")
    found = 0
    for name, size, is_dir in entries:
        if is_dir or Path(name).suffix.lower() not in INTERESTING:
            continue
        print(f"{size if size is not None else '?':>14}  {name}")
        found += 1
    if not found:
        print("No matching firmware image/metadata filenames found in this archive level.")
    print("=== SAFETY ===")
    print("Read-only archive listing only. No extraction, device access, reboot, unlock, or flashing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
