"""Generate a repeatable coverage-check demo without external artwork."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path, help="new directory for synthetic masks")
    output = cli.parse_args().output
    output.mkdir()
    tool = Path(__file__).resolve().parents[1] / "scripts" / "coverage_check.py"

    # A flat rectangular material with 2-by-3-pixel intentional defects.
    expected = Image.new("L", (40, 30), 0)
    expected.paste(255, (8, 7, 26, 23))
    clean = expected.copy()
    damaged = clean.copy()
    damaged.paste(0, (13, 11, 15, 14))
    damaged.paste(255, (30, 10, 32, 13))
    for name, image in (("expected", expected), ("clean", clean), ("damaged", damaged)):
        image.save(output / f"{name}.png")

    for name, wanted_rc, count in (("clean", 0, 0), ("damaged", 1, 6)):
        result = subprocess.run(
            [sys.executable, str(tool), str(output / "expected.png"),
             str(output / f"{name}.png"), "--out", str(output / f"{name}-missing.png"),
             "--spill-out", str(output / f"{name}-spill.png")],
            capture_output=True, text=True,
        )
        if result.returncode != wanted_rc:
            raise RuntimeError(f"unexpected exit {result.returncode}: {result.stderr}")
        report = json.loads(result.stdout)
        if (report["missing"], report["spill"]) != (count, count):
            raise RuntimeError(f"unexpected {name} report: {report}")
        print(f"{name}: missing={report['missing']}, spill={report['spill']}")


if __name__ == "__main__":
    main()
