# Redraw Anything · 重画一切

**Give it an image. Watch it draw from a blank canvas.**

**给它一张图，看它从空白画布画起。**

`draw-timelapse` is an Agent Skill for coding-capable agents. Give it a reference or describe an original scene. The model designs the strokes and canvas operations; a renderer plays them back. You get a timelapse, a final still, and a replayable project.

`draw-timelapse` 是给能写代码、运行工具的代理用的绘画技能。可以发图重画，也可以用文字原创。模型设计笔触和画布操作，渲染器按记录执行，最后交付延时视频、成稿和可重放工程。

**A replay documents this redraw.** A finished image alone cannot reveal the original artist’s exact stroke order. This skill is not a standalone renderer or a Clip Studio Paint plugin.

**回放记录的是这次重画。** 只凭成图无法得知原画师的确切笔顺。它不是独立渲染器，也不是 Clip Studio Paint 插件。

## Real replays · 实际绘画回放

[**Summer Train · 夏行**](examples/showcase.md)

![Summer Train: actual canvas states from blank to final color](examples/media/summer-train.webp)

[See the three replays and their drawing stages / 查看三段回放和各自的绘制阶段](examples/showcase.md)。

**Results depend on the model and its tools.** The skill provides a workflow and checks, not a fixed renderer or a quality guarantee. The model has to read the image, plan and revise strokes, and build a replayable project. Even with the same prompt, different models, reasoning settings, and tools can produce different likeness, detail, and stroke quality.

**成品取决于模型和工具能力。** Skill 提供流程和验收方法，不自带固定渲染器，也不保证同一提示词有同样结果。读图、拆形、改笔和编写可重放工程都由模型完成；换模型、推理强度或工具后，还原度、细节和笔触可能不同。

### 4K / 8K export · 高分辨率输出

Add “4K” or “8K” to request a native-size still and replay, plus a lightweight mobile copy. This changes export size, not the way the model draws. Non-16:9 art keeps its aspect ratio and uses a 3840 px or 7680 px long edge. The default export is unchanged.

在委托末尾加「4K」或「8K」，就会按目标尺寸直接绘制或重放，交付成稿、回放和手机轻量版，不会把低清成品放大冒充。非 16:9 原图保留比例，以 3840 或 7680 像素为长边。也可以说「成稿 8K，视频 4K」。不指定就按原默认画质。

## Quick start · 快速开始

1. Download or clone this repository. Add the folder as a skill in a client that supports [Agent Skills](https://developers.openai.com/codex/skills), can view image attachments, and can run code. Keep [`SKILL.md`](SKILL.md), `scripts/`, `agents/`, `assets/`, and `references/` together. / 下载或克隆本仓库，将整个文件夹添加为技能。客户端须能读图并运行代码。
2. Select the skill (in Codex, `$draw-timelapse`). Attach a reference you can use, or describe your scene. / 选中技能（Codex 中可用 `$draw-timelapse`），附上有权使用的参考图，或直接描述想画的场景。
3. Try this prompt / 试试这句：

> **EN:** Redraw this from a blank canvas and show me how the painting develops.
>
> **中文：** 从空白画布重画这张图，给我看看绘画过程。

Try [more prompts / 更多示例](examples/prompts.md).

### What guides the replay? · 按什么顺序画？

The goal is to match the framing, expression, light and visible details by default. Ask for a local change and the rest stays the target. “1:1 redraw” emphasizes fidelity; it does not request a square crop or promise identical pixels.

默认就追求原构图、神态、光色和可见细节。只要求改一处，其余仍照原图画。“1:1 还原”只是强调忠实，不会把画布裁成正方形，也不保证逐像素相同。

- **This work / 本作记录：** Footage, logs and ordered drafts establish only what they show. / 有录屏、操作日志或有序阶段稿，就按能核实的先后关系画。两张阶段稿之间的笔顺仍然未知。
- **Recurring practice / 同作者习惯：** For gaps, look for repeated decisions in the artist’s comparable works. / 缺失的部分才参考同一画师在相近作品中反复出现的做法。
- **Inference / 合理推演：** Otherwise use visible clues and label the interpretation. There is no fixed schedule for eyes, skin or background. / 其余根据画面线索推演并说明。眼睛、皮肤和背景都没有固定出场时间。

The model looks at the canvas before deciding what to paint next. Revisions appear where they happened, so you can see what changed. Unless you set a duration, 3–5 minutes is a rough guide. Complex pieces can run longer and simple ones can finish sooner.

模型边画边看，再决定下一段怎么画。改笔留在实际发生的位置，能看到画面是怎么变的。未指定时长时，3–5 分钟只是估计，复杂作品可以更长，简单作品也可以更短。

See the [visual and process checks / 画面与过程对照](references/faithful-redraw.md).

### How to review a redraw · 怎么检查重画

- **Appearance / 画面：** Compare the framing, gaze, contact points, light and edges at full size and in close-up. / 对比全图与局部，检查取景、视线、接触点、光影和边缘。
- **Playback / 回放：** Inspect changes before, during and after a key decision. Look for actual canvas operations, not pasted references, hidden reveals or staged edits. / 对照关键落笔前、中、后的画面。变化应来自实际操作，不能贴原图、揭幕成图或故意画错再擦。
- **Scene / 场景：** Revisit an edge after its surroundings change. Use `paint_check.py --region LEFT TOP WIDTH HEIGHT` with the usual snapshots and output to compare the same area across passes. / 环境铺开后，回看主体轮廓和接地投影。用 [同框对照](references/faithful-redraw.md#场景中的穿插与回画) 检查交界两侧。
- **Color / 上色：** A fill can be instant. Check which stroke, selection or earlier value study gave a shadow its shape. / 整块填色可以很快。看看影子的形状来自哪一笔、哪个选区，还是之前的明暗稿。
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
python scripts/material_check.py reference.png draft.png review-01 --region 100 120 96 72
python scripts/coverage_check.py expected.png visible.png --out missing.png --spill-out spill.png
python scripts/final_frame_check.py terminal-canvas.png final-still.png --out differences.png
```

- **Face comparison / 面部对照：** Crops are `left top width height` in oriented input pixels. Add four more values if the second crop is elsewhere. This makes side-by-side color and grayscale comparisons; it doesn't score likeness. / 按左、上、宽、高指定裁剪区域；可追加第二组坐标。生成彩色与灰度对照，不给相似度打分。
- **Material review / 材质审稿** Compare matching crops at 1×, 2×, 4× and native output scale before encoding. Record the revisions and inspect the same region again. / 用参考图坐标指定区域，输出到新目录。编码前逐区查看，记录实际改笔并同框复查。工具只排版，不自动评分。
- **Paint coverage / 上色检查：** Test an independently drawn expected-visible mask against the actual mask, one material at a time. White or alpha marks coverage. Use `--check-spill` for overflow counts, or `--spill-out` for a PNG. The default one-pixel margin tolerates differences near the contour; use `--margin 0` for thin shapes and `--minimum` for intentional translucency. / 逐材质对照独立预期蒙版与实际覆盖；溢色检查可选择只计数或导出 PNG。
- **Final frame / 末帧检查：** Compare same-size lossless canvas PNGs **before** encoding or adding any overlays. The output marks changed pixels and reports their bounds. This catches wrong crops, missing details, or replaced stills that differ from the last canvas frame; it can't prove stroke authenticity. / 用同尺寸无损 PNG 比较编码和加字幕前的最后画布与成稿；只能核对两者一致性，不能证明笔顺真实性。

For the coverage and final-frame checks: **0** no findings, **1** differences found, **2** invalid input or output. Diagnostic PNGs mark findings in white. / 覆盖和末帧检查退出码：**0** 无异常，**1** 发现差异，**2** 输入或输出错误。诊断图以白色标记异常。

This repository includes the skill, prompts, synthetic checks, and selected replay previews. It does not include the source reference images or private chat logs. / 仓库包含技能、提示词、合成测试和精选回放预览，不包含原始参考图或私人聊天记录。

[MIT License](LICENSE)
