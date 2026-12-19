#!/usr/bin/env python3
import os
import tempfile
import unittest
from unittest import mock

from PIL import Image

import wallpaper_accent as wa

TEMPLATE = "conky.config = {\n    color1 = 'c8a64a',\n    default_color = 'c8a64a',\n}\n"


class WallpaperAccentTest(unittest.TestCase):
    def test_accent_hues_and_grayscale(self):
        with tempfile.TemporaryDirectory() as d:
            for name, rgb, expected in (
                ("red.png", (255, 0, 0), "c75a5a"),
                ("blue.png", (0, 0, 255), "5a5ac7"),
            ):
                p = os.path.join(d, name)
                Image.new("RGB", (8, 8), rgb).save(p)
                self.assertEqual(wa.accent_from_image(p), expected)
            gray = os.path.join(d, "gray.png")
            Image.new("RGB", (8, 8), (128, 128, 128)).save(gray)
            self.assertIsNone(wa.accent_from_image(gray))

    def test_update_conkyrc_only_accent_and_idempotent(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = os.path.join(d, "conkyrc")
            with open(cfg, "w", encoding="utf-8") as f:
                f.write(TEMPLATE)
            self.assertTrue(wa.update_conkyrc("5a97c7", cfg))
            with open(cfg, encoding="utf-8") as f:
                first = f.read()
            self.assertEqual(first, TEMPLATE.replace("c8a64a", "5a97c7"))
            self.assertTrue(wa.update_conkyrc("5a97c7", cfg))
            with open(cfg, encoding="utf-8") as f:
                self.assertEqual(f.read(), first)

    def test_update_requires_both_keys(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = os.path.join(d, "conkyrc")
            with open(cfg, "w", encoding="utf-8") as f:
                f.write("conky.config = {\n    default_color = 'c8a64a',\n}\n")
            self.assertFalse(wa.update_conkyrc("5a97c7", cfg))
            with open(cfg, encoding="utf-8") as f:
                self.assertIn("c8a64a", f.read())

    def test_update_failure_keeps_old_config(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = os.path.join(d, "conkyrc")
            with open(cfg, "w", encoding="utf-8") as f:
                f.write(TEMPLATE)
            with mock.patch.object(wa.os, "replace", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    wa.update_conkyrc("5a97c7", cfg)
            with open(cfg, encoding="utf-8") as f:
                self.assertEqual(f.read(), TEMPLATE)

    def test_wallpaper_path(self):
        with tempfile.TemporaryDirectory() as d:
            img = os.path.join(d, "wall.png")
            Image.new("RGB", (2, 2), (10, 20, 30)).save(img)
            rc = os.path.join(d, "kdesktoprc")
            with open(rc, "w", encoding="utf-8") as f:
                f.write(f"[Desktop0]\nWallpaper={os.path.join(d, 'missing.png')}\nWallpaperMode=ScaleAndCrop\n")
            self.assertIsNone(wa.wallpaper_path(rc))
            with open(rc, "w", encoding="utf-8") as f:
                f.write(f"[Desktop0]\nWallpaper[$e]={img}\n")
            self.assertEqual(wa.wallpaper_path(rc), img)

    def test_wallpaper_path_expands_home(self):
        with tempfile.TemporaryDirectory() as d:
            img = os.path.join(d, "wall.png")
            Image.new("RGB", (2, 2), (10, 20, 30)).save(img)
            rc = os.path.join(d, "kdesktoprc")
            with mock.patch.dict(os.environ, {"HOME": d}):
                with open(rc, "w", encoding="utf-8") as f:
                    f.write("[Desktop0]\nWallpaper[$e]=$HOME/wall.png\n")
                self.assertEqual(wa.wallpaper_path(rc), img)

    def test_wallpaper_path_uses_active_desktop(self):
        with tempfile.TemporaryDirectory() as d:
            first = os.path.join(d, "first.png")
            second = os.path.join(d, "second.png")
            Image.new("RGB", (2, 2), (255, 0, 0)).save(first)
            Image.new("RGB", (2, 2), (0, 0, 255)).save(second)
            rc = os.path.join(d, "kdesktoprc")
            text = (
                "[Background Common]\nDeskNum=1\n\n"
                f"[Desktop0]\nWallpaper[$e]={first}\n\n"
                f"[Desktop1]\nWallpaper[$e]={second}\n"
            )
            with open(rc, "w", encoding="utf-8") as f:
                f.write(text)
            self.assertEqual(wa.wallpaper_path(rc), second)
            with open(rc, "w", encoding="utf-8") as f:
                f.write(text.replace(second, os.path.join(d, "missing.png")))
            self.assertIsNone(wa.wallpaper_path(rc))


if __name__ == "__main__":
    unittest.main()
