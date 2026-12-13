"""Compare consecutive canvas states without camera or cursor movement."""
import argparse
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageOps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", nargs="+", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if len(args.frames) < 2:
        parser.error("Provide at least two snapshots")
    if args.out.resolve() in {p.resolve() for p in args.frames}:
        parser.error("Choose a separate output path")
    previous = None
    for index, path in enumerate(args.frames):
        with Image.open(path) as source:
            rgba = ImageOps.exif_transpose(source).convert("RGBA")
            current = Image.new("RGB", rgba.size, "white")
            current.paste(rgba, mask=rgba.getchannel("A"))
        if previous is None:
            thumb = ImageOps.contain(current, (540, 420))
            width, height = thumb.size
            sheet = Image.new("RGB", (2 * width + 8, (height + 24) * len(args.frames)), "#202128")
            draw = ImageDraw.Draw(sheet)
        elif previous.size != current.size:
            parser.error(f"Canvas size changed at {path}")
        y = index * (height + 24)
        draw.text((4, y + 4), f"Frame {index + 1}", fill="white")
        sheet.paste(current.resize((width, height)), (0, y + 22))
        if previous is not None:
            delta = ImageChops.difference(previous, current).point(lambda x: min(255, 5*x))
            draw.text((width + 10, y + 4), "Change x5", fill="white")
            sheet.paste(delta.resize((width, height)), (width + 8, y + 22))
        previous = current
    sheet.save(args.out)


if __name__ == "__main__":
    main()
