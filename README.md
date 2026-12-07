# Coopanion 桌宠绘制工程

**给全新 AI 对话的唯一开工入口：[START_HERE.md](START_HERE.md)。** 环境准备、实际命令、母版确认、拆件补画、表情、头部与身体动作、拖拽物理、宿主接入、人工修改回写和安装包交付，按 [完整执行流程](drawing/END_TO_END.md) 顺序推进。[AGENTS.md](AGENTS.md) 保留持续约束。

仓库已保存两个可从母版、采用供体和手修源重建的案例。`python tools/reproduce.py star-witch` 与 `python tools/reproduce.py kai` 会在新临时目录清除生成输出、重建、逐项比对采用版，再出安装包。图像模型的原始提示词及采用输出随工程保存；新生成画稿需按本次参考确认。

| 文件 | 用途 |
| --- | --- |
| [从母版到安装包](drawing/END_TO_END.md) | 全流程执行顺序、默认功能范围、提示词与采用稿留档、最终 ZIP 扫描和沙箱 |
| [绘制流程](drawing/WORKFLOW.md) | 定遮挡和运动范围，拆件后[分别补全活动件和底层](drawing/WORKFLOW.md#拆件后先补全部件和底层)，再装配预览 |
| [生图提示词](drawing/PROMPTS.md) | 去件补底、完整独立件、[可直接执行的眨眼返修](drawing/PROMPTS.md#眨眼与表情制作)、独立坐姿 |
| [动作基线](drawing/MOTION.md) | 星眠、星云已验收的动作实现及验收要点 |
| [角色功能与宿主接入](drawing/INTEGRATION.md) | 对照官方形象包、Kit 和装扮导入，区分画面、宿主调用和原生验收 |
| [凯伊复盘与用户纠正](drawing/CORRECTIONS.md#凯伊复盘) | 追查肩口断层、腿缺口、换脸残留和反复依赖手修的原因，回查早期漏做和仍未验证的工程 |

黑金魔女 0.1.2 的素材、运行代码和复现命令位于 [发布案例](examples/star-witch/README.md)。

[凯伊 0.2.4 工程档案](examples/kai/README.md)保存采用母版、生成供体、实际提示词、后续手修源、构建脚本、运行源码与末端连续性证据。

[本轮冷重建记录](review/cold-start.md) · [官方清单验证工具](tools/check-manifest.mjs) · [新工程初始化与打包工具](tools/project.py)
