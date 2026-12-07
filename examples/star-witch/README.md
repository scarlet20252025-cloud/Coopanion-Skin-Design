# 黑金魔女 0.1.2 · 发布案例

此目录保存 Asryto 的黑金魔女 Coopanion 形象，可用归档画稿复现。同目录的脚本、素材和参数对应此版本。预览用 manifest 2 与 API 2。

无记忆新对话从 [仓库入口](https://github.com/scarlet20252025-cloud/Coopanion-Skin-Design/blob/main/START_HERE.md) 开始。只重建本案例时，在仓库根运行 `python tools/reproduce.py star-witch`；它在新目录删除生成件后重建并逐像素比较运行贴图，再出包。历史局部坐标只适用本案例。

## 预览

在当前案例目录使用 Node.js 24，无需安装 npm 依赖。

```powershell
node .\serve.mjs 4334
```

打开 [本地预览](http://127.0.0.1:4334/)。按动作按钮或用鼠标拎放。用「原位站姿」对照母版，需要时切深底。浏览器结果与素材清点见 [案例复现说明](docs/制作与复现手册.md)。

## 固定版本重建

Windows 上用 Python 3.14 和下列命令。脚本会重新生成 `parts/`、模型和运行贴图。有手修后的版本时先留存当前图层。

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 assemble_left_arm.py
.\.venv\Scripts\python.exe -X utf8 assemble.py
.\.venv\Scripts\python.exe -X utf8 assemble_expressions.py
.\.venv\Scripts\python.exe -X utf8 review_parts.py
.\.venv\Scripts\python.exe -X utf8 review_portraits.py
.\.venv\Scripts\python.exe -X utf8 package_project.py --check
```

当明确要出包时运行 `python -X utf8 package_project.py`。两个 ZIP 位于 `dist/`。打包脚本同时检查词 ID、别名和时长。新出包后用目标版本的官方读取器扫描解压目录，再从 Coopanion「装扮 → 导入」核对实机。工程包可用上述命令重新构建。浏览器回放使用 `node .\qa_preview.mjs`，按实际环境可设置 `WITCH_EDGE` 和 `WITCH_PREVIEW`。[环境提示词](docs/环境提示词.md)

[上游项目](https://github.com/Pal-AI-Lab/Coopanion) · [快照说明](vendor/Coopanion-web/SOURCE.txt) · [许可证](LICENSE)
