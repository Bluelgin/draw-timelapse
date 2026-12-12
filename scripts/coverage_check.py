"""Compare independently drawn expected masks against actual paint coverage.

Use grayscale or RGBA masks at the same resolution. White/opaque means painted.
Inspect missed interior paint and optionally flag paint outside the contour.
Never read coverage from final RGB.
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

def _compare(expected, actual, margin, minimum, *, check_spill=False):
    if expected.size != actual.size:
        raise ValueError("mask sizes differ")
    if margin < 0 or not 1 <= minimum <= 255:
        raise ValueError("invalid margin or minimum coverage")
    target = expected.point(lambda a: 255 if a >= 128 else 0)
    kernel = 2 * margin + 1
    interior = target.filter(ImageFilter.MinFilter(kernel)) if margin else target
    count = interior.histogram()[255]
    if not count:
        raise ValueError("no testable interior; check the mask or use --margin 0")
    painted = actual.point(lambda a: 255 if a >= minimum else 0)
    missing = ImageChops.subtract(interior, painted)
    holes = missing.histogram()[255]
    report = dict(interior=count, missing=holes, missing_fraction=holes/count,
                  bbox=missing.getbbox())
    spill = None
    if check_spill:
        allowed = target.filter(ImageFilter.MaxFilter(kernel)) if margin else target
        spill = ImageChops.subtract(painted, allowed)
        report.update(spill=spill.histogram()[255], spill_bbox=spill.getbbox())
    return report, missing, spill

def check(expected, actual, margin=1, minimum=1):
    """Keep the original missing-only Python API."""
    report, missing, _ = _compare(expected, actual, margin, minimum)
    return report, missing

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("expected", type=Path)
    p.add_argument("actual", type=Path)
    p.add_argument("--margin", type=int, default=1,
                   help="tolerate N pixels on either side of the contour")
    p.add_argument("--minimum", type=int, default=1, help="minimum alpha in 1..255")
    p.add_argument("--out", type=Path, help="new PNG, white marks missing areas")
    p.add_argument("--check-spill", action="store_true", help="also report overflow")
    p.add_argument("--spill-out", type=Path,
                   help="new PNG, white marks overflow; implies --check-spill")
    args = p.parse_args()
    try:
        outputs = [path.resolve() for path in (args.out, args.spill_out) if path]
        if len(set(outputs)) != len(outputs):
            raise ValueError("--out and --spill-out must use different paths")
        if any(path.exists() for path in outputs):
            raise ValueError("output paths must be new files")
        report, missing, spill = _compare(load_mask(args.expected), load_mask(args.actual),
                                          args.margin, args.minimum,
                                          check_spill=args.check_spill or bool(args.spill_out))
        for path, mask in ((args.out, missing), (args.spill_out, spill)):
            if path:
                with path.open("xb") as dst:
                    mask.save(dst, format="PNG")
    except (ValueError, OSError) as e:
        p.error(str(e))
    print(json.dumps(report))
    return int(bool(report["missing"] or report.get("spill", 0)))

if __name__ == "__main__":
    raise SystemExit(main())
