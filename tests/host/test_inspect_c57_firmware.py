# SPDX-License-Identifier: GPL-3.0-or-later

import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[2] / "tools" / "inspect-c57-firmware.py"
SPEC = importlib.util.spec_from_file_location("inspect_c57_firmware", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class ParseListingTest(unittest.TestCase):
    def test_finds_pac_and_boot_images_and_ignores_directories(self):
        listing = """Path = C:\\firmware.rar
Type = Rar
Physical Size = 1234

Path = OUKITEL_C57_Pro.pac
Folder = -
Size = 987654

Path = images
Folder = +
Attributes = D

Path = boot.img
Folder = -
Size = 4096

Path = readme.md
Folder = -
Size = 80
"""
        entries = MODULE.parse_listing(listing)
        candidates = [
            (name, size)
            for name, size, is_dir in entries
            if not is_dir and Path(name).suffix.lower() in MODULE.INTERESTING
        ]
        self.assertIn(("OUKITEL_C57_Pro.pac", 987654), candidates)
        self.assertIn(("boot.img", 4096), candidates)
        self.assertFalse(any(name == "images" for name, _ in candidates))
        self.assertFalse(any(name == "readme.md" for name, _ in candidates))

    def test_bad_or_missing_size_is_reported_as_unknown(self):
        entries = MODULE.parse_listing("Path = boot.img\nFolder = -\nSize = not-a-number")
        self.assertEqual(entries, [("boot.img", None, False)])

    def test_empty_listing(self):
        self.assertEqual(MODULE.parse_listing(""), [])


if __name__ == "__main__":
    unittest.main()
