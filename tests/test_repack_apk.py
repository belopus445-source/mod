from __future__ import annotations

import pathlib
import tempfile
import unittest
import zipfile

from scripts.repack_apk import RepackError, repack


def dex_blob(marker: int) -> bytes:
    return b"dex\n035\x00" + bytes([marker]) * 104


class RepackApkTests(unittest.TestCase):
    def test_replaces_primary_dex_and_drops_old_signatures(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            source = root / "source.apk"
            replacement = root / "classes.dex"
            output = root / "mod.apk"
            replacement.write_bytes(dex_blob(2))
            with zipfile.ZipFile(source, "w") as apk:
                apk.writestr("classes.dex", dex_blob(1))
                apk.writestr("AndroidManifest.xml", b"manifest")
                apk.writestr("assets/config.dat", b"game-data")
                apk.writestr("META-INF/CERT.SF", b"old signature")
                apk.writestr("META-INF/CERT.RSA", b"old certificate")

            repack(source, replacement, output)

            with zipfile.ZipFile(output) as apk:
                self.assertEqual(apk.read("classes.dex"), dex_blob(2))
                self.assertEqual(apk.read("AndroidManifest.xml"), b"manifest")
                self.assertEqual(apk.read("assets/config.dat"), b"game-data")
                self.assertNotIn("META-INF/CERT.SF", apk.namelist())
                self.assertNotIn("META-INF/CERT.RSA", apk.namelist())
                self.assertIsNone(apk.testzip())

    def test_rejects_wrong_dex_and_leaves_no_output(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            source = root / "source.apk"
            replacement = root / "classes.dex"
            output = root / "mod.apk"
            with zipfile.ZipFile(source, "w") as apk:
                apk.writestr("classes.dex", dex_blob(1))
            replacement.write_bytes(b"not a dex file" + bytes(120))

            with self.assertRaises(RepackError):
                repack(source, replacement, output)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
