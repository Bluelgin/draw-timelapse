# Redraw Anything · 重画一切

**Give it an image. Watch it draw from a blank canvas.**

**给它一张图，看它从空白画布画起。**

`draw-timelapse` is an Agent Skill for building a replayable drawing. Give a coding-capable agent a reference image or a written brief. It sketches, revises, inks, and paints on a new canvas, then delivers a timelapse, a still, and a replayable project.

`draw-timelapse` 是一个给能写代码、能运行工具的代理用的绘画技能。发一张参考图或一段文字，它会在新画布上起稿、擦改、清线、上色，最后交付延时视频、成稿和可重放工程。

A finished image doesn't reveal the original artist's stroke order. This replay shows one **new redraw**, not the original drawing session or a guarantee of an exact match. The skill guides an agent; it's not a standalone renderer or a Clip Studio Paint plugin.

成图不能告诉我们原画师当时怎样落笔。回放记录的是**这一次重画**，不是原画师的真实笔顺，也不保证逐像素复刻。它不是独立渲染器，也不是 Clip Studio Paint 插件。

## Quick start · 快速开始

1. Download or clone this repository. Add the folder as a skill in a client that supports [Agent Skills](https://developers.openai.com/codex/skills), can view image attachments, and can run code. Keep [`SKILL.md`](SKILL.md), `scripts/`, `agents/`, and `assets/` together. / 下载或克隆本仓库，将整个文件夹添加为技能。客户端须能读图并运行代码。
2. Select the skill (in Codex, `$draw-timelapse`). Attach a reference you're allowed to use. / 选中技能（Codex 中可用 `$draw-timelapse`），附上你有权使用的参考图。
3. Try this prompt / 试试这句：

> **EN:** Use draw-timelapse to redraw this from a blank canvas. Keep the expression and lighting, simplify the background, and show real corrections. Deliver the timelapse, final still, and replayable project.
>
> **中文：** 用 draw-timelapse 从空白画布重画这张图。保留神态和光线，简化背景，让我看到真正的擦改。交付延时视频、成稿和可重放工程。

Try [a portrait, an original character, a landscape, or a photo / 人像、原创角色、风景和照片示例](examples/prompts.md).

### How to review a redraw · 怎么检查重画

- **Sketch / 草稿：** Name what has to survive the redraw (pose, gaze, lighting, perspective). Fix it in the sketch before polishing. / 起稿先挑出必须保留的特征，在清线前修准。
- **Playback / 回放：** Check sketch, correction, and coloring frames. Every visible change should come from a canvas operation, not pasted reference pixels or a mask uncovering a finished image. / 抽看起稿、擦改、上色。画面变化要来自真实操作，不贴参考图、不用遮罩揭成图。
- **Delivery / 交付：** Play the video, open the still, and follow the project's replay instructions. Check that the terminal canvas frame matches the exported still. / 播放视频、查看成稿、照工程说明重放，并核对回放最后的画布和成稿。

## Optional diagnostics · 审稿工具

Requires Python 3.10+ and Pillow for the bundled checks. The replay project's own dependencies depend on the renderer chosen by your agent. / 内置检查需要 Python 3.10+ 和 Pillow；具体绘制工程的依赖由渲染方案决定。

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python examples/mask_demo.py demo-output
```

The demo uses synthetic masks and needs no reference image or rendering model. It writes one clean pair and one with a hole and a spill. Use a new output directory. / 遮罩示例无需参考图或模型；每次运行请用新目录。

```sh
python scripts/face_check.py reference.png draft.png sheet.png --face 100 120 240 260
python scripts/coverage_check.py expected.png visible.png --out missing.png --spill-out spill.png
python scripts/final_frame_check.py terminal-canvas.png final-still.png --out differences.png
```

- **Face comparison / 面部对照：** Crops are `left top width height` in oriented input pixels. Add four more values if the second crop is elsewhere. This makes side-by-side color and grayscale comparisons; it doesn't score likeness. / 按左、上、宽、高指定裁剪区域；可追加第二组坐标。生成彩色与灰度对照，不给相似度打分。
- **Paint coverage / 上色检查：** Test an independently drawn expected-visible mask against the actual mask, one material at a time. White or alpha marks coverage. Use `--check-spill` for overflow counts, or `--spill-out` for a PNG. The default one-pixel margin tolerates differences near the contour; use `--margin 0` for thin shapes and `--minimum` for intentional translucency. / 逐材质对照独立预期蒙版与实际覆盖；溢色检查可选择只计数或导出 PNG。
- **Final frame / 末帧检查：** Compare same-size lossless canvas PNGs **before** encoding or adding any overlays. The output marks changed pixels and reports their bounds. This catches wrong crops, missing details, or replaced stills that differ from the last canvas frame; it can't prove stroke authenticity. / 用同尺寸无损 PNG 比较编码和加字幕前的最后画布与成稿；只能核对两者一致性，不能证明笔顺真实性。

For the coverage and final-frame checks: **0** no findings, **1** differences found, **2** invalid input or output. Diagnostic PNGs mark findings in white. / 覆盖和末帧检查退出码：**0** 无异常，**1** 发现差异，**2** 输入或输出错误。诊断图以白色标记异常。

This repository contains the skill, prompts, and synthetic examples. It does not include private artwork, videos, or chat logs. / 仓库内不包含私人画稿、视频或聊天记录。

[MIT License](LICENSE)