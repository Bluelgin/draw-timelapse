"""Compare independently drawn expected masks against actual paint coverage.

Use grayscale or RGBA masks at the same resolution. White/opaque means painted.
Only inspect the intended visible interior. Never read coverage from final RGB.
"""
import argparse
from pathlib import Path
import json
from PIL import Image, ImageChops, ImageFilter

def load_mask(path):
    with Image.open(path) as image:
        if image.mode in ("RGBA", "LA"):
            return image.getchannel("A")
        if image.mode in ("1","L"):
            return image.convert("L")
        raise ValueError(f"{path}: use a grayscale mask or an explicit alpha channel")

def check(expected, actual, margin=1, minimum=1):
    if expected.size != actual.size:
        raise ValueError("mask sizes differ")
    if margin < 0 or not 1 <= minimum <= 255:
        raise ValueError("invalid margin or minimum coverage")
    target = expected.point(lambda a: 255 if a >= 128 else 0)
    if margin:
        target = target.filter(ImageFilter.MinFilter(2 * margin + 1))
    count = target.histogram()[255]
    if not count:
        raise ValueError("no testable interior; check the mask or use --margin 0")
    painted = actual.point(lambda a: 255 if a >= minimum else 0)
    missing = ImageChops.subtract(target, painted)
    holes = missing.histogram()[255]
    return dict(interior=count, missing=holes, missing_fraction=holes/count,
                bbox=missing.getbbox()), missing

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("expected", type=Path)
    p.add_argument("actual", type=Path)
    p.add_argument("--margin", type=int, default=1, help="ignore N pixels of contour")
    p.add_argument("--minimum", type=int, default=1, help="minimum alpha in 1..255")
    p.add_argument("--out", type=Path, help="new PNG, white marks missing areas")
    args = p.parse_args()
    try:
        report, missing = check(load_mask(args.expected), load_mask(args.actual),
                                args.margin, args.minimum)
        if args.out:
            with args.out.open("xb") as dst:
                missing.save(dst, format="PNG")
    except (ValueError, OSError) as e:
        p.error(str(e))
    print(json.dumps(report))
    return int(report["missing"] > 0)

if __name__ == "__main__":
    raise SystemExit(main())
