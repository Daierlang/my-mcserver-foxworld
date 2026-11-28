import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.restore_server_mods import RestoreError, parse_manifest, restore_mods


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_args):
        self.close()


class RestoreServerModsTests(unittest.TestCase):
    def test_parse_manifest_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as temporary:
            manifest = Path(temporary) / "manifest.txt"
            manifest.write_text(
                "../outside.jar | " + "a" * 40 + " | Modrinth: example\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RestoreError, "invalid JAR filename"):
                parse_manifest(manifest)

    def test_valid_existing_mod_does_not_make_network_request(self):
        content = b"existing jar"
        digest = hashlib.sha1(content).hexdigest()

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "manifest.txt"
            manifest.write_text(
                f"mod.jar | {digest} | Modrinth: example\n",
                encoding="utf-8",
            )
            mods_dir = root / "mods"
            mods_dir.mkdir()
            (mods_dir / "mod.jar").write_bytes(content)

            with patch("scripts.restore_server_mods.urlopen", side_effect=AssertionError):
                self.assertEqual(restore_mods(manifest, mods_dir, None), (0, 1))

    def test_downloads_exact_modrinth_hash(self):
        content = b"downloaded jar"
        digest = hashlib.sha1(content).hexdigest()
        metadata = {
            "files": [
                {
                    "hashes": {"sha1": digest},
                    "url": "https://cdn.example/mod.jar",
                }
            ]
        }

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "manifest.txt"
            manifest.write_text(
                f"mod.jar | {digest} | Modrinth: example\n",
                encoding="utf-8",
            )
            with patch(
                "scripts.restore_server_mods.urlopen",
                side_effect=[
                    FakeResponse(json.dumps(metadata).encode("utf-8")),
                    FakeResponse(content),
                ],
            ):
                self.assertEqual(restore_mods(manifest, root / "mods", None), (1, 0))
            self.assertEqual((root / "mods" / "mod.jar").read_bytes(), content)

    def test_missing_manual_mod_is_reported(self):
        digest = hashlib.sha1(b"manual jar").hexdigest()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "manifest.txt"
            manifest.write_text(
                f"manual.jar | {digest} | Manual download\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RestoreError, "manual.jar"):
                restore_mods(manifest, root / "mods", None)

    def test_manual_mod_is_copied_only_after_hash_check(self):
        content = b"manual jar"
        digest = hashlib.sha1(content).hexdigest()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "manifest.txt"
            manual_dir = root / "manual"
            manual_dir.mkdir()
            (manual_dir / "manual.jar").write_bytes(content)
            manifest.write_text(
                f"manual.jar | {digest} | Manual download\n",
                encoding="utf-8",
            )

            self.assertEqual(
                restore_mods(manifest, root / "mods", manual_dir),
                (1, 0),
            )
            self.assertEqual((root / "mods" / "manual.jar").read_bytes(), content)


if __name__ == "__main__":
    unittest.main()
