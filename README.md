# Coopanion 桌宠绘制工程

**给 AI 的开工入口是根目录的 [AGENTS.md](AGENTS.md)。** 把角色母版和需要的动作交给执行模型，它只需沿着这个入口读取绘制流程与可直接用的生图提示词。定稿后第一轮就做整件生成和可操作预览。

| 文件 | 用途 |
| --- | --- |
| [绘制流程](drawing/WORKFLOW.md) | 定遮挡和运动范围，拆件后[分别补全活动件和底层](drawing/WORKFLOW.md#拆件后先补全部件和底层)，再装配预览 |
| [生图提示词](drawing/PROMPTS.md) | 去件补底、完整独立件、[可直接执行的眨眼返修](drawing/PROMPTS.md#眨眼与表情制作)、独立坐姿 |
| [动作基线](drawing/MOTION.md) | 星眠、星云已验收的动作实现及验收要点 |
| [角色功能与宿主接入](drawing/INTEGRATION.md) | 从参考工程发现未做项，接局部视线和独立口型，过宿主沙箱与双语提示词 |
| [返工经验与用户已纠正的做法](drawing/CORRECTIONS.md) | 持续记录已确认的做法、以往漏项和返工原因，续做时优先阅读 |

黑金魔女 0.1.2 的素材、运行代码和复现命令位于 [发布案例](examples/star-witch/README.md)。
