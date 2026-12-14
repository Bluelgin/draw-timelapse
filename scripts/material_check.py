"""Place matching crops side by side for visual review only. Requires Pillow."""
import argparse
from pathlib import Path

from PIL import Image, ImageOps


def read(path):
    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert("RGBA")


def compare(ref, work, regions, output):
    sx, sy = work.width / ref.width, work.height / ref.height
    if abs(sx / sy - 1) > 0.01:
        raise ValueError("different aspect ratios: check framing first")
    boxes = []
    for x, y, w, h in regions:
        if min(x, y) < 0 or min(w, h) <= 0 or x+w > ref.width or y+h > ref.height:
            raise ValueError(f"invalid reference region {(x, y, w, h)}")
        mapped = (round(x*sx), round(y*sy), round((x+w)*sx), round((y+h)*sy))
        if mapped[2] <= mapped[0] or mapped[3] <= mapped[1]:
            raise ValueError("region too small for work image")
        if max(w, h) > 1024 or max(mapped[2]-mapped[0], mapped[3]-mapped[1]) > 4096:
            raise ValueError("split large regions into smaller crops")
        boxes.append(((x, y, x+w, y+h), mapped))
    output.mkdir(parents=True, exist_ok=False)
    for i, (a, b) in enumerate(boxes, 1):
        left, right = ref.crop(a), work.crop(b)
        print(f"{i}: reference {a}, work {b} (left, top, right, bottom)")
        for label, size in [(f"{k}x", (left.width*k, left.height*k)) for k in (1, 2, 4)] + [
            ("work-native", right.size)
        ]:
            sheet = Image.new("RGBA", (size[0]*2+8, size[1]), "#555555")
            for offset, crop in ((0, left), (size[0]+8, right)):
                mode = Image.Resampling.NEAREST if size[0] >= crop.width else Image.Resampling.LANCZOS
                sheet.paste(crop.resize(size, mode), (offset, 0))
            sheet.save(output / f"{i:02d}-{label}.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference")
    parser.add_argument("work")
    parser.add_argument("output", type=Path, help="new directory")
    parser.add_argument("--region", action="append", nargs=4, type=int, required=True,
                        metavar=("X", "Y", "WIDTH", "HEIGHT"))
    args = parser.parse_args()
    try:
        compare(read(args.reference), read(args.work), args.region, args.output)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
