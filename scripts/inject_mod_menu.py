#!/usr/bin/env python3
"""Patch the Unity Android activity to attach the in-app visual overlay."""
from __future__ import annotations

import argparse
import pathlib
import re
import shutil
import sys

ACTIVITY_SUFFIX = ("com", "unity3d", "player", "UnityPlayerActivity.smali")
SHOW_CALL = "    invoke-static {p0}, Lcom/modmenu/OverlayMenu;->show(Landroid/app/Activity;)V\n"
HIDE_CALL = "    invoke-static {p0}, Lcom/modmenu/OverlayMenu;->hide(Landroid/app/Activity;)V\n"
METHOD_START = re.compile(r"^\s*\.method\b")
METHOD_END = re.compile(r"^\s*\.end method\s*$")


class PatchError(ValueError):
    """The decoded APK does not match the expected, safe patch shape."""


def find_activity(decoded_root: pathlib.Path) -> pathlib.Path:
    matches = [
        path for path in decoded_root.rglob("UnityPlayerActivity.smali")
        if tuple(path.parts[-4:]) == ACTIVITY_SUFFIX
    ]
    if len(matches) != 1:
        raise PatchError(
            f"expected exactly one UnityPlayerActivity.smali, found {len(matches)}"
        )
    return matches[0]


def patch_method(lines: list[str], signature: str, call: str) -> list[str]:
    start = [
        index for index, line in enumerate(lines)
        if METHOD_START.match(line) and signature in line
    ]
    if len(start) != 1:
        raise PatchError(f"expected one {signature} method, found {len(start)}")

    method_start = start[0]
    method_end = next(
        (index for index in range(method_start + 1, len(lines)) if METHOD_END.match(lines[index])),
        None,
    )
    if method_end is None:
        raise PatchError(f"unterminated method: {signature}")
    method_lines = lines[method_start:method_end]
    if any(call.strip() in line for line in method_lines):
        return lines

    super_calls = [
        index for index in range(method_start + 1, method_end)
        if re.match(r"\s*invoke-super\s+\{p0(?:,|\})", lines[index])
    ]
    if len(super_calls) != 1:
        raise PatchError(
            f"expected one invoke-super using p0 in {signature}, found {len(super_calls)}"
        )

    insertion = super_calls[0] + 1
    return lines[:insertion] + [call] + lines[insertion:]


def inject(decoded_root: pathlib.Path) -> pathlib.Path:
    activity_path = find_activity(decoded_root)
    original = activity_path.read_text(encoding="utf-8").splitlines(keepends=True)
    has_show = any(SHOW_CALL.strip() in line for line in original)
    has_hide = any(HIDE_CALL.strip() in line for line in original)
    if has_show != has_hide:
        raise PatchError("activity contains only half of the overlay lifecycle patch")
    if has_show:
        return activity_path

    patched = patch_method(original, "onCreate(Landroid/os/Bundle;)V", SHOW_CALL)
    patched = patch_method(patched, "onDestroy()V", HIDE_CALL)
    source_dir = pathlib.Path(__file__).resolve().parent.parent / "modmenu" / "smali" / "com" / "modmenu"
    expected_classes = {
        "OverlayMenu.smali",
        "MenuClickListener.smali",
        "ToggleListener.smali",
        "HudView.smali",
    }
    helper_files = {path.name: path for path in source_dir.glob("*.smali")}
    if set(helper_files) != expected_classes:
        raise PatchError(
            "mod-menu Smali inventory mismatch: "
            f"expected {sorted(expected_classes)}, found {sorted(helper_files)}"
        )

    smali_root = activity_path.parents[3]
    helper_target = smali_root / "com" / "modmenu"
    if helper_target.exists():
        raise PatchError(f"mod-menu package already exists: {helper_target}")
    helper_target.mkdir(parents=True)
    try:
        for name in sorted(expected_classes):
            shutil.copy2(helper_files[name], helper_target / name)
        activity_path.write_text("".join(patched), encoding="utf-8")
    except OSError:
        shutil.rmtree(helper_target, ignore_errors=True)
        raise
    return activity_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decoded-root", required=True, type=pathlib.Path)
    args = parser.parse_args()
    if not args.decoded_root.is_dir():
        parser.error(f"decoded root is not a directory: {args.decoded_root}")
    try:
        activity_path = inject(args.decoded_root)
    except (OSError, PatchError) as error:
        print(f"mod-menu patch failed: {error}", file=sys.stderr)
        return 2
    print(f"Patched activity: {activity_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
