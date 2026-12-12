# 画师手绘延时 · draw-timelapse

一个为绘画延时视频设计的个人技能。用参考图确定人物、构图和风格，从空白画布安排试稿、擦改、清线、分区上色和局部细化。默认交付视频、成稿与可重放工程。

## 使用

把包含 [SKILL.md](SKILL.md) 的目录作为 draw-timelapse 导入支持技能的客户端。上传参考图后可直接说：

> @draw-timelapse 把这张图画成三分钟延时。保留每个人的表情，用轻小说彩插的光影，简化重复花纹。

技能提供创作流程和审稿工具。具体画面的路径、图层和渲染工程由执行技能的助手按任务创建。

## 检查工具

使用 Python 3.10 或更新版本，并运行 `python -m pip install -r requirements.txt`。

- [面部对照](scripts/face_check.py) 把原图和草稿按人物局部并排展示，附灰度版。每组坐标为左、上、宽、高。
- [分区漏涂检查](scripts/coverage_check.py) 比较独立标注的预期范围与考虑遮挡后的可见材质蒙版。白色代表选区，RGBA 文件取透明度。不要使用整个画布的透明度或被皮肤覆盖前的头发底层。

```bash
python scripts/face_check.py reference.png draft.png sheet.png --face 100 120 240 260
python scripts/coverage_check.py expected.png visible.png --out missing.png
python -m unittest discover -s tests
```

漏涂检查返回 0 表示覆盖，1 表示存在待检查缺口，2 表示输入错误。默认略过一像素边缘，细线用 `--margin 0`。颜色和透明度还需结合原图复核。对照图和漏涂图只用于审稿。

仓库不含用户图片、成片或对话记录。
