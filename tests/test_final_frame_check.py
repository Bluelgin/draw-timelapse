import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

TOOL = Path(__file__).resolve().parents[1] / "scripts" / "final_frame_check.py"


class FinalFrameCheckTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.still = Image.new("RGBA", (5, 4), (20, 40, 60, 255))
        self.still.save(self.root / "still.png")

    def run_tool(self, terminal, *args):
        terminal.save(self.root / "terminal.png")
        return subprocess.run(
            [sys.executable, str(TOOL), "terminal.png", "still.png", *args],
            cwd=self.root, capture_output=True, text=True,
        )

    def test_identical_rgb_and_opaque_rgba(self):
        result = self.run_tool(self.still.convert("RGB"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "size": [5, 4], "different_pixels": 0, "bbox": None,
        })

    def test_detects_color_and_alpha_and_writes_mask(self):
        frame = self.still.copy()
        frame.putpixel((1, 1), (20, 40, 61, 255))
        frame.putpixel((4, 3), (20, 40, 60, 254))
        result = self.run_tool(frame, "--out", "delta.png")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "size": [5, 4], "different_pixels": 2, "bbox": [1, 1, 5, 4],
        })
        with Image.open(self.root / "delta.png") as mask:
            self.assertEqual(mask.histogram()[255], 2)

    def test_ignores_hidden_rgb_but_not_hidden_to_visible_change(self):
        self.still.putpixel((0, 0), (255, 25, 40, 0))
        self.still.save(self.root / "still.png")
        frame = self.still.copy()
        frame.putpixel((0, 0), (0, 1, 2, 0))
        self.assertEqual(self.run_tool(frame).returncode, 0)
        frame.putpixel((0, 0), (0, 1, 2, 1))
        self.assertEqual(self.run_tool(frame).returncode, 1)

    def test_size_mismatch_has_no_output(self):
        result = self.run_tool(Image.new("RGB", (4, 5)), "--out", "delta.png")
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.root / "delta.png").exists())

    def test_does_not_overwrite_input_or_output(self):
        still_bytes = (self.root / "still.png").read_bytes()
        existing = self.root / "existing.png"
        existing.write_bytes(b"keep")
        for path in ("still.png", "existing.png"):
            with self.subTest(path=path):
                self.assertEqual(self.run_tool(self.still, "--out", path).returncode, 2)
        self.assertEqual(existing.read_bytes(), b"keep")
        self.assertEqual((self.root / "still.png").read_bytes(), still_bytes)

    def test_rejects_jpeg_in_png_named_path(self):
        self.still.convert("RGB").save(self.root / "still.png", format="JPEG")
        result = self.run_tool(self.still)
        self.assertEqual(result.returncode, 2)
        self.assertIn("single PNG frame", result.stderr)