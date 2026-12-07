# 凯伊采用输入与来源

本目录最初由本地 kai-01 工程提取，保留采用稿与实际调用提示词。2026-12-07 按用户要求另用内置 imagegen 重画眩晕站、坐完整头稿，来源与实际提示词在 `work/dizzy-redo/prompts.md`，最后装配顺序在 `reproduce.json`。

- `art-source/master.png`：当前 1312×1360 工作母版；`master-user-transparent.png` 为用户透明原件。
- `work/master-lock.json`：原画布扩展记录。历史锁记录原始坐标；最终关节以 `pack/kai/model.json` 为准。
- `work/*-art/prompts.md`：历史调用原文，含失败尝试；生成供体按构建脚本中的实际读取路径采用。
- `art-source/adopted-overrides/`：最终采用的六张完整 RGBA 源，含后续人工修改，不能被旧构建覆盖。
- `parts/`：由构建脚本生成中间图。原工程中过时的独立导出已从归档移除，当前采用层只看 `pack/kai/model.json` 引用的贴图及 adopted-overrides 源。
- 模型尺寸和词表来源：当前 `model.json`、`figure.json`，不依赖聊天记忆。
- 帧组件与清单读取器来源分别见仓库 vendor 和 tools/upstream 的 SOURCE.json。

已补齐历史日志中仍可找到的输入上下文：

- `work/arm-art/coat-before-seam-edit.png`
- `work/arm-art/coat-repair-target.png`
- `work/arm-art/coat-user-seam-reference.png`
- `work/head-local-input.png`
- `work/portrait-art/closed-style-reference.png`
- `work/portrait-art/tsundere-input.png`
- `work/right-leg-edit-input.png`
- `work/standing-arm-context.png`

历史文字提及但原工程已无独立文件的名字：无。这些不是重建依赖；没有伪造原始参考。当前采用结果与手修已完整保存。
