#!/usr/bin/env python3
"""Restore server mods listed in mods-manifest.txt and verify their SHA1 hashes."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = "Daierlang/my-mcserver-foxworld mod-restorer"
SHA1_RE = re.compile(r"^[0-9a-fA-F]{40}$")


class RestoreError(Exception):
    """Raised when a mod cannot be safely restored."""


@dataclass(frozen=True)
class ModEntry:
    filename: str
    sha1: str
    source: str


def parse_manifest(path: Path) -> list[ModEntry]:
    entries: list[ModEntry] = []
    seen: set[str] = set()

    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        fields = [field.strip() for field in line.split("|", 2)]
        if len(fields) != 3:
            raise RestoreError(f"{path}:{line_number}: expected filename | SHA1 | source")

        filename, sha1, source = fields
        if not filename.lower().endswith(".jar") or Path(filename).name != filename:
            raise RestoreError(f"{path}:{line_number}: invalid JAR filename {filename!r}")
        if not SHA1_RE.fullmatch(sha1):
            raise RestoreError(f"{path}:{line_number}: invalid SHA1 for {filename!r}")
        if not source:
            raise RestoreError(f"{path}:{line_number}: missing source for {filename!r}")

        folded_name = filename.casefold()
        if folded_name in seen:
            raise RestoreError(f"{path}:{line_number}: duplicate filename {filename!r}")
        seen.add(folded_name)
        entries.append(ModEntry(filename, sha1.lower(), source))

    if not entries:
        raise RestoreError(f"{path}: manifest has no JAR entries")
    return entries


def file_sha1(path: Path) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def request_json(url: str) -> dict:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=60) as response:
            return json.load(response)
    except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError) as error:
        raise RestoreError(f"Modrinth request failed for {url}: {error}") from error


def modrinth_download_url(entry: ModEntry) -> str:
    url = f"https://api.modrinth.com/v2/version_file/{entry.sha1}?algorithm=sha1"
    payload = request_json(url)
    files = payload.get("files")
    candidates = files if isinstance(files, list) else [payload]

    for item in candidates:
        if not isinstance(item, dict):
            continue
        hashes = item.get("hashes")
        if isinstance(hashes, dict) and hashes.get("sha1", "").lower() == entry.sha1:
            download_url = item.get("url")
            if isinstance(download_url, str) and download_url.startswith("https://"):
                return download_url

    raise RestoreError(
        f"Modrinth has no SHA1-matching download for {entry.filename} ({entry.sha1})"
    )


def download_mod(entry: ModEntry, mods_dir: Path) -> None:
    download_url = modrinth_download_url(entry)
    request = Request(download_url, headers={"User-Agent": USER_AGENT})
    temp_path: Path | None = None

    try:
        with urlopen(request, timeout=300) as response:
            with tempfile.NamedTemporaryFile(
                mode="wb", prefix="mod-", suffix=".tmp", dir=mods_dir, delete=False
            ) as temporary:
                temp_path = Path(temporary.name)
                shutil.copyfileobj(response, temporary)

        actual_sha1 = file_sha1(temp_path)
        if actual_sha1 != entry.sha1:
            raise RestoreError(
                f"Downloaded SHA1 mismatch for {entry.filename}: "
                f"expected {entry.sha1}, got {actual_sha1}"
            )
        temp_path.replace(mods_dir / entry.filename)
    except (HTTPError, URLError, TimeoutError, OSError) as error:
        raise RestoreError(f"Download failed for {entry.filename}: {error}") from error
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


def copy_manual_mod(entry: ModEntry, manual_dir: Path, mods_dir: Path) -> bool:
    source_path = manual_dir / entry.filename
    if not source_path.is_file():
        return False

    actual_sha1 = file_sha1(source_path)
    if actual_sha1 != entry.sha1:
        raise RestoreError(
            f"Manual mod SHA1 mismatch for {entry.filename}: "
            f"expected {entry.sha1}, got {actual_sha1}"
        )

    destination = mods_dir / entry.filename
    temporary = mods_dir / f".{entry.filename}.tmp"
    try:
        shutil.copyfile(source_path, temporary)
        if file_sha1(temporary) != entry.sha1:
            raise RestoreError(f"Copied manual mod failed SHA1 verification: {entry.filename}")
        temporary.replace(destination)
    finally:
        if temporary.exists():
            temporary.unlink()
    return True


def restore_mods(manifest: Path, mods_dir: Path, manual_dir: Path | None) -> tuple[int, int]:
    entries = parse_manifest(manifest)
    mods_dir.mkdir(parents=True, exist_ok=True)
    restored = 0
    existing = 0
    manual_missing: list[str] = []

    for entry in entries:
        destination = mods_dir / entry.filename
        if destination.is_file():
            actual_sha1 = file_sha1(destination)
            if actual_sha1 != entry.sha1:
                raise RestoreError(
                    f"Existing mod SHA1 mismatch for {entry.filename}: "
                    f"expected {entry.sha1}, got {actual_sha1}"
                )
            existing += 1
            print(f"OK      {entry.filename}")
            continue

        if entry.source.startswith("Modrinth: "):
            download_mod(entry, mods_dir)
            restored += 1
            print(f"DOWNLOADED {entry.filename}")
        elif manual_dir and copy_manual_mod(entry, manual_dir, mods_dir):
            restored += 1
            print(f"COPIED  {entry.filename}")
        else:
            manual_missing.append(entry.filename)

    if manual_missing:
        missing = "\n  ".join(manual_missing)
        raise RestoreError(
            "Manual-download mods are missing. Download the exact files listed in "
            f"{manifest.name} and place them in {mods_dir} (or pass --manual-dir):\n  {missing}"
        )

    return restored, existing


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "mods-manifest.txt")
    parser.add_argument("--mods-dir", type=Path, default=ROOT / "mods")
    parser.add_argument(
        "--manual-dir",
        type=Path,
        help="directory containing manually sourced JARs named exactly as in the manifest",
    )
    args = parser.parse_args()

    try:
        restored, existing = restore_mods(args.manifest, args.mods_dir, args.manual_dir)
    except (OSError, RestoreError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"Complete: {restored} restored, {existing} already present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
