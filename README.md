# draw-timelapse · 画师手绘延时

Start at a blank canvas and build a drawing through replayable operations: sketch, redraw, ink, paint, and refine. The skill tells a coding-capable agent how to build and inspect the replay. It is not a one-command video renderer; each drawing needs its own paths, layers, and timeline.

从空白画布起稿，把修形、清线、试色、上色和擦改做成可以重放的过程。可以提供参考图，也可以只给文字设定。默认交付延时视频、最终成稿和可重放工程。

## Quick start · 快速开始

1. Download or clone the repository. Keep [`SKILL.md`](SKILL.md), `scripts/`, `agents/` and `assets/` together. Add the whole folder to a client that supports Agent Skills and can execute code (see the [Codex Skills guide](https://developers.openai.com/codex/skills)).
2. Select the skill in that client. In Codex you can invoke it as `$draw-timelapse`. Attach a reference you can use, or describe a subject.
3. Try this prompt:

> **EN:** Use draw-timelapse to draw this reference from a blank canvas. Keep the character’s expression, simplify background detail, and show real corrections. Deliver the timelapse, the final still, and the replayable project. Do not paste or progressively reveal a finished image.
>
> **中文：** 用 draw-timelapse 把这张参考图从空白画布画出来。保留人物神态，简化背景细节，保留真实擦改。交付延时视频、成稿和可重放工程；不要贴成图，也不要用遮罩逐步揭图。

More: [reference portrait, original character, and landscape prompts / 参考图、原创角色与风景提示词](examples/prompts.md).

### What gets replayed? · 回放的是什么？

Each visible change should come from an operation on the preceding canvas state, such as a stroke, fill, erasure, or layer edit. The final still is exported from that same canvas. References guide composition and color; they do not become pixels revealed in the video. This is a simulated drawing workflow, not a reconstruction of the original artist’s exact stroke order.

脸部在二次草稿就检查眼睑、视线和嘴角；刘海在铺底色时检查发根到发梢。发丝、饰品和高光留到后段，以免过早堆细节。具体工具和渲染方式由执行者选择，效果也随模型和素材而变。

## Optional diagnostics · 审稿工具

Requires Python 3.10+ and Pillow. From the repository root:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python examples/mask_demo.py demo-output
```

The demo uses synthetic masks; no reference image or rendering model is required. It writes one clean pair and one with both a hole and a spill, along with separate diagnostic PNGs. Use a new output directory each time.

```sh
python scripts/face_check.py reference.png draft.png sheet.png --face 100 120 240 260
python scripts/coverage_check.py expected.png visible.png --out missing.png --spill-out spill.png
```

- **Face comparison / 面部对照：** Crops are `left top width height` in oriented input pixels. Add four more values for a separately located crop in the draft. The tool makes a side-by-side sheet and grayscale views; it does not score likeness.
- **Paint coverage / 上色检查：** Use independently drawn expected-visible and actual-visible masks, one material at a time. White or alpha marks coverage. Use `--check-spill` for overflow counts without a PNG. `--spill-out` enables the same check; the original missing-only mode still works.
- **Tolerance / 边缘容差：** The default one-pixel margin ignores interior gaps and exterior paint within the contour band. Use `--margin 0` for thin shapes, and `--minimum` for intentional translucency. White marks flagged pixels on each diagnostic PNG. Exit codes: **0** clean for enabled checks, **1** findings, **2** input or output error. This does not judge color or artistic quality.

This repository contains the skill, prompts, and synthetic examples. It does not include private artwork, videos, or chat logs.
