"""Verify an uncompressed ending canvas frame against the exported final still."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops


def load_png(path):
    with Image.open(path) as frame:
        if frame.format != "PNG" or getattr(frame, "n_frames", 1) != 1:
            raise ValueError(f"{path}: expected a single PNG frame")
        return frame.convert("RGBA")


def compare(terminal, still):
    """Report visible RGBA differences; ignore RGB only when both alphas are zero."""
    if terminal.size != still.size:
        raise ValueError("frame sizes differ; use the same crop and resolution")

    r, g, b, alpha = ImageChops.difference(terminal, still).split()
    color = ImageChops.lighter(ImageChops.lighter(r, g), b)
    footprint = ImageChops.lighter(terminal.getchannel("A"), still.getchannel("A"))
    visible = footprint.point([0] + [255] * 255)
    delta = ImageChops.lighter(ImageChops.darker(color, visible), alpha)
    mask = delta.point([0] + [255] * 255)
    return {
        "size": list(still.size),
        "different_pixels": mask.histogram()[255],
        "bbox": mask.getbbox(),
    }, mask


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terminal", type=Path, help="lossless frame before video encoding")
    parser.add_argument("still", type=Path, help="final still exported from the same canvas")
    parser.add_argument("--out", type=Path, help="new PNG marking differences in white")
    args = parser.parse_args()
    try:
        report, mask = compare(load_png(args.terminal), load_png(args.still))
        if args.out:
            with args.out.open("xb") as dst:
                mask.save(dst, format="PNG")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report))
    return int(report["different_pixels"] != 0)


if __name__ == "__main__":
    raise SystemExit(main())