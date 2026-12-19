"""Compare consecutive canvas states without camera or cursor movement."""
import argparse
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageOps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", nargs="+", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--region", type=int, nargs=4, metavar=("LEFT", "TOP", "WIDTH", "HEIGHT"),
                        help="Inspect a fixed area in oriented canvas pixels")
    args = parser.parse_args()
    if len(args.frames) < 2:
        parser.error("Provide at least two snapshots")
    if args.out.resolve() in {p.resolve() for p in args.frames}:
        parser.error("Choose a separate output path")
    canvas_size = None
    previous = None
    for index, path in enumerate(args.frames):
        with Image.open(path) as source:
            rgba = ImageOps.exif_transpose(source).convert("RGBA")
            if canvas_size is None:
                canvas_size = rgba.size
            elif canvas_size != rgba.size:
                parser.error(f"Canvas size changed at {path}")
            if args.region:
                x, y, w, h = args.region
                if x < 0 or y < 0 or w < 1 or h < 1 or x + w > rgba.width or y + h > rgba.height:
                    parser.error("Region must be positive and inside the canvas")
                rgba = rgba.crop((x, y, x + w, y + h))
            current = Image.new("RGB", rgba.size, "white")
            current.paste(rgba, mask=rgba.getchannel("A"))
        if previous is None:
            scale = min(540 / current.width, 420 / current.height)
            width, height = (max(1, round(n * scale)) for n in current.size)
            sheet = Image.new("RGB", (2 * width + 8, (height + 24) * len(args.frames)), "#202128")
            draw = ImageDraw.Draw(sheet)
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
