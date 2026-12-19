from __future__ import annotations

import pathlib
import tempfile
import unittest

from scripts.inject_mod_menu import HIDE_CALL, SHOW_CALL, PatchError, inject


ACTIVITY = """.class public Lcom/unity3d/player/UnityPlayerActivity;
.super Landroid/app/Activity;

.method protected onCreate(Landroid/os/Bundle;)V
    .locals 1
    invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V
    return-void
.end method

.method protected onDestroy()V
    .locals 0
    invoke-super {p0}, Landroid/app/Activity;->onDestroy()V
    return-void
.end method
"""


class InjectModMenuTests(unittest.TestCase):
    def make_decoded_tree(self, root: pathlib.Path) -> pathlib.Path:
        activity = root / "smali" / "com" / "unity3d" / "player" / "UnityPlayerActivity.smali"
        activity.parent.mkdir(parents=True)
        activity.write_text(ACTIVITY, encoding="utf-8")
        return root

    def test_injects_both_lifecycle_calls_once(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self.make_decoded_tree(pathlib.Path(temporary))
            activity = inject(root)
            first = activity.read_text(encoding="utf-8")
            self.assertEqual(first.count(SHOW_CALL.strip()), 1)
            self.assertEqual(first.count(HIDE_CALL.strip()), 1)
            self.assertIn(
                "invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V\n"
                + SHOW_CALL,
                first,
            )
            self.assertIn(
                "invoke-super {p0}, Landroid/app/Activity;->onDestroy()V\n" + HIDE_CALL,
                first,
            )
            helper_names = {
                path.name for path in (root / "smali" / "com" / "modmenu").glob("*.smali")
            }
            self.assertEqual(
                helper_names,
                {"OverlayMenu.smali", "MenuClickListener.smali", "ToggleListener.smali", "HudView.smali"},
            )
            inject(root)
            self.assertEqual(activity.read_text(encoding="utf-8"), first)

    def test_rejects_missing_lifecycle_method_without_partial_write(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            activity = root / "smali" / "com" / "unity3d" / "player" / "UnityPlayerActivity.smali"
            activity.parent.mkdir(parents=True)
            activity.write_text(ACTIVITY.split(".method protected onDestroy()")[0], encoding="utf-8")
            before = activity.read_text(encoding="utf-8")
            with self.assertRaises(PatchError):
                inject(root)
            self.assertEqual(activity.read_text(encoding="utf-8"), before)


if __name__ == "__main__":
    unittest.main()
