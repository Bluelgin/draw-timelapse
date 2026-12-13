#!/usr/bin/env python3
"""Report displacement of manually paired points; never reads or modifies artwork."""
import argparse
import json
import math
from pathlib import Path


def pair(value, name):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{name} must be a pair")
    if not all(type(x) in (int, float) and math.isfinite(x) for x in value):
        raise ValueError(f"{name} must contain finite numbers")
    return value


def percent(value, name):
    if type(value) not in (int, float) or not math.isfinite(value) or not 0 < value <= 100:
        raise ValueError(f"{name} must be in (0, 100]")
    return value


def compare(data, default, aspect_limit):
    if not isinstance(data, dict):
        raise ValueError("top level must be an object")
    rw, rh = pair(data["reference_size"], "reference_size")
    ow, oh = pair(data["redraw_size"], "redraw_size")
    if min(rw, rh, ow, oh) <= 0 or max(rw, rh, ow, oh) > 2**31:
        raise ValueError("canvas dimensions must be positive and at most 2^31")
    anchors = data["anchors"]
    if not isinstance(anchors, list) or not anchors:
        raise ValueError("anchors must be a non-empty list")
    aspect = abs((ow / oh) / (rw / rh) - 1) * 100
    diagonal = math.hypot(rw, rh)
    rows, names = [], set()
    for anchor in anchors:
        if not isinstance(anchor, dict):
            raise ValueError("each anchor must be an object")
        name = anchor.get("name")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("anchor names must be non-empty and unique")
        names.add(name)
        x, y = pair(anchor["reference"], f"{name}.reference")
        X, Y = pair(anchor["redraw"], f"{name}.redraw")
        if not (0 <= x <= rw and 0 <= X <= ow and 0 <= y <= rh and 0 <= Y <= oh):
            raise ValueError(f"{name}: point outside canvas")
        limit = percent(anchor.get("max_pct_diagonal", default), name)
        dx, dy = X / ow * rw - x, Y / oh * rh - y
        delta = 100 * math.hypot(dx, dy) / diagonal
        rows.append({"name": name, "dx_reference_px": round(dx, 3),
                     "dy_reference_px": round(dy, 3), "pct_diagonal": round(delta, 4),
                     "limit_pct_diagonal": limit, "pass": delta <= limit})
    return {"passed": aspect <= aspect_limit and all(r["pass"] for r in rows),
            "aspect_delta_pct": round(aspect, 4), "aspect_limit_pct": aspect_limit,
            "anchors": sorted(rows, key=lambda r: r["pct_diagonal"], reverse=True)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("anchors", type=Path)
    parser.add_argument("--max-pct-diagonal", type=float, default=1.5)
    parser.add_argument("--max-aspect-pct", type=float, default=0.2)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    try:
        report = compare(json.loads(args.anchors.read_text(encoding="utf-8")),
                         percent(args.max_pct_diagonal, "default distance"),
                         percent(args.max_aspect_pct, "aspect tolerance"))
        result = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.out:
            if args.out.resolve() == args.anchors.resolve():
                raise ValueError("output must differ from input")
            args.out.write_text(result, encoding="utf-8")
        else:
            print(result, end="")
    except (KeyError, ValueError, TypeError, OSError, OverflowError) as exc:
        parser.exit(2, f"fidelity_check: {exc}\n")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
