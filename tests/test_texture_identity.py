import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

from ps5_tool.backend import TextureBackend
from ps5_tool.config_store import ConfigStore
from ps5_tool.models import TexturePreviewSettings


class FakeTexture:
    m_Width, m_Height, m_TextureFormat, m_MipCount = 1, 1, 4, 1
    m_IsReadable = True
    m_StreamData = None
    m_Name = "Shared"

    def __init__(self, pixel):
        self.image_data = bytes(pixel)
        self.saved = 0

    def save(self):
        self.saved += 1


def bundle():
    textures = [FakeTexture((255, 0, 0, 255)), FakeTexture((0, 0, 255, 255))]
    objects = [
        SimpleNamespace(
            assets_file=SimpleNamespace(name=asset),
            path_id=7,
            type=SimpleNamespace(name="Texture2D"),
            parse_as_object=lambda tex=tex: tex,
            read=lambda tex=tex: tex,
        )
        # These names both sanitize to CAB_one, but are distinct serialized files.
        for asset, tex in zip(("CAB one", "CAB_one"), textures)
    ]
    return SimpleNamespace(objects=objects, file=SimpleNamespace(save=lambda: b"patched")), textures


class TextureIdentityTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.original = self.root / "input.bundle"
        self.original.write_bytes(b"original")
        self.backend = TextureBackend()
        self.settings = TexturePreviewSettings(swizzle_enabled=False, swap_rb=False, flip_tb=False)
        self.env, _ = bundle()
        with patch("ps5_tool.backend.UnityPy.load", return_value=self.env):
            self.records = self.backend.load_bundle(self.original)
        self.key_a, self.key_b = (r.key for r in self.records)

    def test_preview_extract_and_batch_round_trip(self):
        self.assertEqual(self.key_a, ("CAB one", 7))
        self.assertEqual(self.key_b, ("CAB_one", 7))
        expectations = [(255, 0, 0, 255), (0, 0, 255, 255)]
        for key, pixel in zip((self.key_a, self.key_b), expectations):
            image, metadata = self.backend.build_preview(key, self.settings)
            self.assertEqual(image.getpixel((0, 0)), pixel)
            self.assertEqual(metadata["assets_name"], key[0])

        output = self.root / "export"
        results, manifest = self.backend.extract_batch(
            output, {self.key_a: self.settings, self.key_b: self.settings}
        )
        self.assertTrue(all(r.ok for r in results))
        self.assertEqual(len({r.output_path for r in results}), 2)
        exported = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual({entry["assets_name"] for entry in exported}, {self.key_a[0], self.key_b[0]})

        # Reload the archive in the opposite order to prove the mutation is not selection-order based.
        env, textures = bundle()
        env.objects.reverse()
        edited = Image.new("RGBA", (1, 1), (0, 255, 0, 255))
        edited.save(results[1].output_path)
        with patch("ps5_tool.backend.UnityPy.load", return_value=env):
            outcome = self.backend.import_batch(
                output, self.root / "edited.bundle", {self.key_a: self.settings, self.key_b: self.settings}
            )
        self.assertTrue(outcome.ok, outcome.message)
        self.assertEqual([tex.saved for tex in textures], [0, 1])
        self.assertEqual(outcome.meta["applied"][0]["assets_name"], self.key_b[0])

    def test_single_import_targets_serialized_file(self):
        env, textures = bundle()
        image = self.root / "replacement.png"
        Image.new("RGBA", (1, 1), (0, 255, 0, 255)).save(image)
        with patch("ps5_tool.backend.UnityPy.load", return_value=env):
            outcome = self.backend.import_single(
                self.key_b, image, self.root / "edited.bundle", self.settings
            )
        self.assertTrue(outcome.ok, outcome.message)
        self.assertEqual([tex.saved for tex in textures], [0, 1])

    def test_ambiguous_legacy_names_and_path_ids_are_not_guessed(self):
        env, textures = bundle()
        for stem in ("7_Shared", "Shared", "CAB_one__pid000007__Shared"):
            Image.new("RGBA", (1, 1)).save(self.root / f"{stem}.png")
        with patch("ps5_tool.backend.UnityPy.load", return_value=env):
            outcome = self.backend.import_batch(self.root, self.root / "edited.bundle")
        self.assertTrue(outcome.ok, outcome.message)
        self.assertEqual([tex.saved for tex in textures], [0, 0])
        self.assertEqual([r["reason"] for r in outcome.meta["skipped"]], ["ambiguous_texture"] * 3)

    def test_duplicate_exact_identity_fails_closed(self):
        env, _ = bundle()
        env.objects[1].assets_file.name = env.objects[0].assets_file.name
        with patch("ps5_tool.backend.UnityPy.load", return_value=env):
            with self.assertRaisesRegex(ValueError, "Duplicate serialized-file"):
                self.backend.load_bundle(self.original)
        self.assertEqual(self.backend.get_record(self.key_b), self.records[1])

    def test_overrides_are_separate_and_legacy_is_opt_in(self):
        cfg = ConfigStore(self.root / "settings.json")
        bundle_path = str(self.original)
        cfg.data["texture_settings_overrides"][f"{bundle_path}|7"] = {"flip_tb": False}
        self.assertFalse(self.backend.is_unique_path_id(7))
        self.assertIsNone(cfg.get_override(bundle_path, self.key_a))
        self.assertEqual(cfg.get_override(bundle_path, self.key_a, allow_legacy=True), {"flip_tb": False})
        cfg.set_override(bundle_path, self.key_a, {"swap_rb": False})
        cfg.set_override(bundle_path, self.key_b, {"swap_rb": True})
        cfg = ConfigStore(cfg.path)
        self.assertEqual(cfg.get_override(bundle_path, self.key_a), {"swap_rb": False})
        self.assertEqual(cfg.get_override(bundle_path, self.key_b), {"swap_rb": True})
        cfg.clear_override(bundle_path, self.key_b)
        self.assertEqual(cfg.get_override(bundle_path, self.key_a), {"swap_rb": False})
        self.assertIsNone(cfg.get_override(bundle_path, self.key_b))


if __name__ == "__main__":
    unittest.main()
