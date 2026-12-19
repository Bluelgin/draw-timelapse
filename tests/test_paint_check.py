import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image


class PaintCheckTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.a, self.b, self.out = (root / name for name in ("a.png", "b.png", "out.png"))
        im = Image.new("RGB", (20, 10), "black")
        im.save(self.a)
        im.paste("red", (10, 0, 20, 10))
        im.save(self.b)

    def render(self, *region):
        script = Path(__file__).resolve().parents[1] / "scripts" / "paint_check.py"
        cmd = [sys.executable, str(script), str(self.a), str(self.b), "--out", str(self.out)]
        if region:
            cmd.extend(["--region", *map(str, region)])
        return subprocess.run(cmd, capture_output=True, text=True)

    def test_same_crop_for_canvas_and_difference(self):
        for x, color in [(0, (0, 0, 0)), (10, (255, 0, 0))]:
            result = self.render(x, 0, 10, 10)
            self.assertEqual(result.returncode, 0, result.stderr)
            with Image.open(self.out) as sheet:
                self.assertEqual(sheet.getpixel((100, 600)), color)
                self.assertEqual(sheet.getpixel((528, 600)), color)

    def test_reject_bad_boxes(self):
        for box in [(-1, 0, 5, 5), (0, 0, 0, 1), (0, 5, 10, 6)]:
            self.assertEqual(self.render(*box).returncode, 2)
        self.assertFalse(self.out.exists())

    def test_size_change_cannot_hide_behind_crop(self):
        Image.new("RGB", (21, 10)).save(self.b)
        self.assertIn("Canvas size changed", self.render(0, 0, 5, 5).stderr)

    def test_full_canvas_default(self):
        self.assertEqual(self.render().returncode, 0)
        with Image.open(self.out) as sheet:
            self.assertEqual(sheet.size, (1088, 588))
