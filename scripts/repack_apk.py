#!/usr/bin/env python3
"""Replace an APK's primary DEX while preserving its original packaged resources."""
from __future__ import annotations

import argparse
import pathlib
import sys
import zipfile

MAX_ARCHIVE_ENTRIES = 150_000
MAX_UNCOMPRESSED_BYTES = 2_000_000_000
MAX_ENTRY_BYTES = 512_000_000
MAX_DEX_BYTES = 256_000_000
COPY_CHUNK_BYTES = 1_048_576
SIGNATURE_SUFFIXES = (".SF", ".RSA", ".DSA", ".EC", ".SIG")


class RepackError(ValueError):
    """The source APK or replacement DEX is outside accepted bounds."""


def is_signature_file(name: str) -> bool:
    parts = name.split("/")
    if len(parts) != 2 or parts[0].upper() != "META-INF":
        return False
    filename = parts[1].upper()
    return filename == "MANIFEST.MF" or filename.startswith("SIG-") or filename.endswith(SIGNATURE_SUFFIXES)


def validate_inputs(source: pathlib.Path, dex_path: pathlib.Path) -> None:
    if not zipfile.is_zipfile(source):
        raise RepackError("source APK is not a valid ZIP archive")
    if not dex_path.is_file():
        raise RepackError("replacement DEX does not exist")
    dex_size = dex_path.stat().st_size
    if dex_size < 112 or dex_size > MAX_DEX_BYTES:
        raise RepackError(f"replacement DEX size is outside 112..{MAX_DEX_BYTES:,} bytes")
    with dex_path.open("rb") as dex_file:
        if not dex_file.read(8).startswith(b"dex\n"):
            raise RepackError("replacement file does not have a DEX header")

    with zipfile.ZipFile(source) as apk:
        entries = apk.infolist()
        if len(entries) > MAX_ARCHIVE_ENTRIES:
            raise RepackError(f"APK has too many archive entries: {len(entries)}")
        expanded_size = sum(info.file_size for info in entries)
        if expanded_size > MAX_UNCOMPRESSED_BYTES:
            raise RepackError(f"APK expands beyond {MAX_UNCOMPRESSED_BYTES:,} bytes")
        too_large = next((info.filename for info in entries if info.file_size > MAX_ENTRY_BYTES), None)
        if too_large:
            raise RepackError(f"APK entry exceeds {MAX_ENTRY_BYTES:,} bytes: {too_large}")
        dex_entries = [info for info in entries if info.filename == "classes.dex"]
        if len(dex_entries) != 1:
            raise RepackError(f"expected one classes.dex entry, found {len(dex_entries)}")
        if dex_entries[0].file_size > MAX_DEX_BYTES:
            raise RepackError(f"source DEX exceeds {MAX_DEX_BYTES:,} bytes")


def repack(source: pathlib.Path, dex_path: pathlib.Path, output: pathlib.Path) -> None:
    validate_inputs(source, dex_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(source, "r") as original:
        dex_info = next(info for info in original.infolist() if info.filename == "classes.dex")
        replacement_info = zipfile.ZipInfo("classes.dex", dex_info.date_time)
        replacement_info.compress_type = zipfile.ZIP_STORED
        replacement_info.external_attr = dex_info.external_attr
        replacement_info.create_system = dex_info.create_system
        with zipfile.ZipFile(output, "w", allowZip64=True) as rebuilt:
            rebuilt.comment = original.comment
            for info in original.infolist():
                if info.filename == "classes.dex" or is_signature_file(info.filename):
                    continue
                with original.open(info, "r") as input_entry, rebuilt.open(info, "w") as output_entry:
                    while chunk := input_entry.read(COPY_CHUNK_BYTES):
                        output_entry.write(chunk)
            with dex_path.open("rb") as input_dex, rebuilt.open(replacement_info, "w") as output_dex:
                while chunk := input_dex.read(COPY_CHUNK_BYTES):
                    output_dex.write(chunk)

    with zipfile.ZipFile(output, "r") as rebuilt:
        if rebuilt.testzip() is not None:
            output.unlink(missing_ok=True)
            raise RepackError("repacked APK contains a corrupt entry")
        if rebuilt.namelist().count("classes.dex") != 1:
            output.unlink(missing_ok=True)
            raise RepackError("repacked APK does not contain exactly one primary DEX")
    print(f"Repacked APK: {output} ({output.stat().st_size:,} bytes)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=pathlib.Path)
    parser.add_argument("--dex", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise RepackError("output must not overwrite the source APK")
        repack(args.source, args.dex, args.output)
    except (OSError, zipfile.BadZipFile, RepackError) as error:
        print(f"APK repack failed: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
