import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "fidelity_check.py"
MATCH = {
    "reference_size": [100, 80],
    "redraw_size": [200, 160],
    "anchors": [{"name": "eye", "reference": [30, 20], "redraw": [60, 40]}],
}


class FidelityCheckTest(unittest.TestCase):
    def run_cli(self, data, *options):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "anchors.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(path), *options],
                capture_output=True, text=True, check=False,
            )

    def test_normalized_landmarks_match_at_different_sizes(self):
        result = self.run_cli(MATCH)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["anchors"][0]["pct_diagonal"], 0)

    def test_landmark_drift_exceeding_local_limit(self):
        data = copy.deepcopy(MATCH)
        data["anchors"][0].update(redraw=[62, 40], max_pct_diagonal=0.5)
        result = self.run_cli(data)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse(json.loads(result.stdout)["anchors"][0]["pass"])

    def test_aspect_drift_even_when_anchor_matches(self):
        data = copy.deepcopy(MATCH)
        data["redraw_size"] = [300, 160]
        data["anchors"][0]["redraw"] = [90, 40]
        result = self.run_cli(data)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertTrue(json.loads(result.stdout)["anchors"][0]["pass"])

    def test_rejects_points_outside_canvas(self):
        data = copy.deepcopy(MATCH)
        data["anchors"][0]["redraw"] = [201, 40]
        self.assertEqual(self.run_cli(data).returncode, 2)

    def test_rejects_nonfinite_coordinates(self):
        data = copy.deepcopy(MATCH)
        data["anchors"][0]["redraw"] = [float("nan"), 40]
        self.assertEqual(self.run_cli(data).returncode, 2)

    def test_rejects_duplicate_names(self):
        data = copy.deepcopy(MATCH)
        data["anchors"] *= 2
        self.assertEqual(self.run_cli(data).returncode, 2)
