import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

TOOL = Path(__file__).resolve().parents[1] / "scripts" / "coverage_check.py"


class CoverageCommandTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.expected = Image.new("L", (10, 10))
        self.expected.paste(255, (2, 2, 8, 8))
        self.expected.save(self.root / "expected.png")

    def run_tool(self, painted, *args):
        painted.save(self.root / "actual.png")
        return subprocess.run(
            [sys.executable, str(TOOL), "expected.png", "actual.png", *args],
            cwd=self.root, capture_output=True, text=True,
        )

    def test_full_canvas_spill_only_when_requested(self):
        painted = Image.new("L", (10, 10), 255)
        legacy = self.run_tool(painted)
        self.assertEqual(legacy.returncode, 0, legacy.stderr)
        self.assertNotIn("spill", json.loads(legacy.stdout))
        strict = self.run_tool(painted, "--check-spill")
        self.assertEqual(strict.returncode, 1, strict.stderr)
        report = json.loads(strict.stdout)
        self.assertEqual((report["missing"], report["spill"]), (0, 36))

    def test_missing_and_spill_write_independent_images(self):
        painted = self.expected.copy()
        painted.putpixel((4, 4), 0)
        painted.putpixel((0, 0), 255)
        result = self.run_tool(painted, "--out", "holes.png", "--spill-out", "spill.png")
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["bbox"], [4, 4, 5, 5])
        self.assertEqual(report["spill_bbox"], [0, 0, 1, 1])
        with Image.open(self.root / "holes.png") as holes, Image.open(self.root / "spill.png") as spill:
            self.assertEqual(holes.getbbox(), (4, 4, 5, 5))
            self.assertEqual(spill.getbbox(), (0, 0, 1, 1))

    def test_margin_ignores_small_spill_but_zero_margin_detects_it(self):
        painted = self.expected.copy()
        painted.putpixel((1, 4), 255)
        self.assertEqual(self.run_tool(painted, "--check-spill").returncode, 0)
        strict = self.run_tool(painted, "--check-spill", "--margin", "0")
        self.assertEqual(strict.returncode, 1, strict.stderr)
        self.assertEqual(json.loads(strict.stdout)["spill"], 1)

    def test_alpha_threshold_handles_translucent_spill(self):
        painted = Image.new("RGBA", (10, 10), (255, 255, 255, 0))
        painted.paste((0, 0, 0, 255), (2, 2, 8, 8))
        painted.putpixel((0, 0), (0, 0, 0, 32))
        self.assertEqual(self.run_tool(painted, "--check-spill", "--minimum", "33").returncode, 0)
        report = self.run_tool(painted, "--check-spill", "--minimum", "32")
        self.assertEqual(report.returncode, 1, report.stderr)
        self.assertEqual(json.loads(report.stdout)["spill"], 1)

    def test_refuses_duplicate_output_paths(self):
        result = self.run_tool(self.expected, "--out", "same.png", "--spill-out", "./same.png")
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.root / "same.png").exists())

    def test_does_not_overwrite_existing_outputs(self):
        existing = self.root / "existing.png"
        existing.write_bytes(b"keep me")
        result = self.run_tool(self.expected, "--out", "holes.png", "--spill-out", existing.name)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(existing.read_bytes(), b"keep me")
        self.assertFalse((self.root / "holes.png").exists())
