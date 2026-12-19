#!/usr/bin/env python3
"""Produce a bounded, static inventory of an APK and apktool-decoded manifest."""
from __future__ import annotations

import argparse
import collections
import pathlib
import struct
import sys
import zipfile
import xml.etree.ElementTree as ET

ANDROID_NS = "http://schemas.android.com/apk/res/android"
MAX_CLASS_NAMES = 160
MAX_LARGE_FILES = 30
MAX_ARCHIVE_ENTRIES = 150_000
MAX_UNCOMPRESSED_BYTES = 2_000_000_000
MAX_ENTRY_BYTES = 512_000_000
MAX_DEX_BYTES = 256_000_000


def read_u32(blob: bytes, offset: int) -> int:
    if offset < 0 or offset + 4 > len(blob):
        raise ValueError("DEX offset is out of bounds")
    return struct.unpack_from("<I", blob, offset)[0]


def read_uleb128(blob: bytes, offset: int) -> tuple[int, int]:
    value = 0
    shift = 0
    for _ in range(5):
        if offset >= len(blob):
            raise ValueError("truncated DEX ULEB128")
        byte = blob[offset]
        offset += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, offset
        shift += 7
    raise ValueError("invalid DEX ULEB128")


def dex_class_names(blob: bytes) -> list[str]:
    if len(blob) < 112 or not blob.startswith(b"dex\n"):
        return []

    string_count, string_offset = read_u32(blob, 56), read_u32(blob, 60)
    type_count, type_offset = read_u32(blob, 64), read_u32(blob, 68)
    class_count, class_offset = read_u32(blob, 96), read_u32(blob, 100)
    for count, offset, width in (
        (string_count, string_offset, 4),
        (type_count, type_offset, 4),
        (class_count, class_offset, 32),
    ):
        if count > 2_000_000 or offset > len(blob) or count * width > len(blob) - offset:
            raise ValueError("DEX table exceeds file bounds")

    strings: dict[int, str] = {}
    type_count = min(type_count, 2_000_000)
    for index in range(string_count):
        data_offset = read_u32(blob, string_offset + index * 4)
        _, data_offset = read_uleb128(blob, data_offset)
        end = blob.find(b"\x00", data_offset)
        if end < 0:
            continue
        strings[index] = blob[data_offset:end].decode("utf-8", errors="replace")

    type_descriptors: list[str] = []
    for index in range(type_count):
        descriptor_index = read_u32(blob, type_offset + index * 4)
        type_descriptors.append(strings.get(descriptor_index, ""))

    names: set[str] = set()
    for index in range(class_count):
        class_index = read_u32(blob, class_offset + index * 32)
        if class_index < len(type_descriptors):
            descriptor = type_descriptors[class_index]
            if descriptor.startswith("L") and descriptor.endswith(";"):
                names.add(descriptor[1:-1].replace("/", "."))
    return sorted(names)


def android_attr(element: ET.Element, name: str) -> str:
    return element.attrib.get(f"{{{ANDROID_NS}}}{name}", "")


def manifest_summary(manifest_path: pathlib.Path) -> list[str]:
    root = ET.parse(manifest_path).getroot()
    lines = [
        f"- Package: `{root.attrib.get('package', 'unknown')}`",
        f"- Version code: `{android_attr(root, 'versionCode') or 'not declared'}`",
        f"- Version name: `{android_attr(root, 'versionName') or 'not declared'}`",
    ]
    uses_sdk = root.find("uses-sdk")
    if uses_sdk is not None:
        lines += [
            f"- Minimum SDK: `{android_attr(uses_sdk, 'minSdkVersion') or 'not declared'}`",
            f"- Target SDK: `{android_attr(uses_sdk, 'targetSdkVersion') or 'not declared'}`",
        ]

    application = root.find("application")
    if application is not None:
        label = android_attr(application, "label") or "not declared"
        lines.append(f"- Application label: `{label}`")
        for tag in ("activity", "activity-alias", "service", "receiver", "provider"):
            components = [
                f"`{android_attr(node, 'name')}`"
                for node in application.findall(tag)
                if android_attr(node, "name")
            ]
            if components:
                plural = "Activities" if tag == "activity" else f"{tag.title()}s"
                lines.append(f"- {plural} ({len(components)}): " + ", ".join(components[:30]))
                if len(components) > 30:
                    lines.append(f"  - {len(components) - 30} more omitted")

    permissions = sorted(
        element.attrib.get("{http://schemas.android.com/apk/res/android}name", "")
        for element in root.findall("uses-permission")
        if element.attrib.get("{http://schemas.android.com/apk/res/android}name")
    )
    lines.append("- Permissions: " + (", ".join(f"`{item}`" for item in permissions) or "none declared"))
    return lines


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", required=True, type=pathlib.Path)
    parser.add_argument("--manifest", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()

    if not zipfile.is_zipfile(args.apk):
        raise SystemExit("Input is not a valid ZIP/APK")
    if not args.manifest.is_file():
        raise SystemExit("apktool did not produce AndroidManifest.xml")

    with zipfile.ZipFile(args.apk) as apk:
        entries = apk.infolist()
        if len(entries) > MAX_ARCHIVE_ENTRIES:
            raise SystemExit(f"APK has too many archive entries: {len(entries)}")
        uncompressed_bytes = sum(entry.file_size for entry in entries)
        if uncompressed_bytes > MAX_UNCOMPRESSED_BYTES:
            raise SystemExit(f"APK expands beyond {MAX_UNCOMPRESSED_BYTES:,} bytes")
        oversized = next((entry for entry in entries if entry.file_size > MAX_ENTRY_BYTES), None)
        if oversized:
            raise SystemExit(f"APK entry exceeds {MAX_ENTRY_BYTES:,} bytes: {oversized.filename}")
        bad_entry = apk.testzip()
        if bad_entry:
            raise SystemExit(f"Corrupt APK entry: {bad_entry}")
        paths = [entry.filename for entry in entries]
        dex_paths = sorted(
            path for path in paths
            if path == "classes.dex" or (path.startswith("classes") and path.endswith(".dex"))
        )
        native_libs = sorted(path for path in paths if path.startswith("lib/") and path.endswith(".so"))
        signatures = {
            "Unity IL2CPP": any("libil2cpp.so" in path for path in paths),
            "Unity runtime": any("UnityPlayer" in path for path in paths),
            "Unity metadata": any(path.endswith("global-metadata.dat") for path in paths),
            "Unreal Engine": any(path.endswith("libUE4.so") or path.endswith("libUnreal.so") for path in paths),
            "Godot": any("libgodot" in path.lower() for path in paths),
            "Cocos2d": any("cocos2d" in path.lower() for path in paths),
        }
        classes: set[str] = set()
        dex_errors: list[str] = []
        for dex_path in dex_paths:
            try:
                if apk.getinfo(dex_path).file_size > MAX_DEX_BYTES:
                    raise ValueError(f"DEX exceeds {MAX_DEX_BYTES:,} bytes")
                classes.update(dex_class_names(apk.read(dex_path)))
            except (ValueError, struct.error, zipfile.BadZipFile) as exc:
                dex_errors.append(f"{dex_path}: {exc}")

        largest = sorted(entries, key=lambda entry: entry.file_size, reverse=True)[:MAX_LARGE_FILES]
        extension_counts = collections.Counter(
            pathlib.PurePosixPath(path).suffix.lower() or "[no extension]" for path in paths
        )
        engine_names = [name for name, found in signatures.items() if found]

        lines = [
            "# APK static inspection",
            "",
            "This report is based on archive metadata, the decoded manifest, and DEX type tables. The APK was not executed.",
            "",
            "## Manifest",
            *manifest_summary(args.manifest),
            "",
            "## Runtime fingerprint",
            f"- Likely engine markers: {', '.join(engine_names) if engine_names else 'no known marker found'}",
            f"- DEX files: {len(dex_paths)} ({', '.join(dex_paths) if dex_paths else 'none'})",
            f"- Defined class descriptors: {len(classes)}",
            f"- Native libraries: {len(native_libs)}",
            "",
            "## Largest archive entries",
        ]
        lines.extend(
            f"- `{entry.filename}` — {entry.file_size:,} bytes"
            for entry in largest
        )
        lines += ["", "## File extensions", ""]
        lines.extend(f"- `{suffix}`: {count}" for suffix, count in extension_counts.most_common(25))
        lines += ["", "## Native libraries", ""]
        lines.extend(f"- `{path}`" for path in native_libs[:100])
        if len(native_libs) > 100:
            lines.append(f"- {len(native_libs) - 100} more omitted")
        lines += ["", "## DEX class names (first 160, alphabetical)", ""]
        visible_classes = sorted(classes)[:MAX_CLASS_NAMES]
        lines.extend(f"- `{name}`" for name in visible_classes)
        if len(classes) > MAX_CLASS_NAMES:
            lines.append(f"- {len(classes) - MAX_CLASS_NAMES} more omitted")
        if dex_errors:
            lines += ["", "## DEX parse notes", ""]
            lines.extend(f"- `{error}`" for error in dex_errors)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote report: {args.output} ({len(lines)} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
