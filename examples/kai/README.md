# 凯伊 0.2.4 工程档案

0.2.4 含 2026-12-07 的眩晕脸修订：[站姿](review/dizzy-redo-standing.png)、[实际坐姿动作](review/dizzy-redo-seated.png)、[生图原件与提示词](work/dizzy-redo/prompts.md)。安装包从当前预览素材生成，发布指纹见 release.json。

新角色从 [仓库入口](../../START_HERE.md) 开始。本目录保存当前采用版的完整构建输入；用户对美术和拼接的批评保留在 [返工经验](../../drawing/CORRECTIONS.md#凯伊复盘)。冷重建通过说明当前采用版本可被恢复。

## 完整重建

先按仓库入口安装 Python 和 Node 依赖，在仓库根运行：

```powershell
python tools/reproduce.py kai
```

它在新临时目录删除拆件和运行 PNG，按 [构建顺序](reproduce.json) 重建，再逐项对照当前 19 个运行文件并出 ZIP。图片比较全部 RGBA，JSON 比较内容，代码比较字节，原案例目录保持原样。

归档包含 [母版](art-source/master.png)、[坐标来源](work/master-lock.json)、实际生成供体、提示词日志、构建脚本及预览。[来源说明](SOURCE.md) 登记历史上下文和缺失记录。历史切选与配准参数只用于恢复这个版本，新角色沿根目录流程做干净整件。

**旧脚本重跑会覆盖后来采用的六张手修图。** 实测受影响的文件是 `standing-body.png`、`gait-leg-near.png`、`standing-lapel.png`、两侧 `standing-arm` 和 `costume-portraits-v2.png`。完整采用源及指纹保存在 [adopted-overrides.json](art-source/adopted-overrides.json)，由末尾的 [apply_adopted.py](work/apply_adopted.py) 回写，并清除未使用的中间贴图。以后修改也要更新采用源、指纹和构建顺序。

## 预览与安装验证

在仓库根运行，预览打开 [本地页面](http://127.0.0.1:4335/)：

```powershell
node examples/kai/serve.mjs 4335
npm run check:kai
```

两条命令分别运行，帧沙箱自己启动临时服务。默认使用仓库内 [Coopanion 0.2.28 组件](../../vendor/Coopanion-0.2.28/SOURCE.json)。在本案例目录打包：

```powershell
python work/package_install.py
```

输出 `dist/凯伊-0.2.4.zip` 与 SHA-256。回仓库根检查成品：

```powershell
node tools/check-manifest.mjs examples/kai/dist/凯伊-0.2.4.zip
```

最终 ZIP 解压目录用 `node examples/kai/work/check-host.mjs "" "<解压目录>"` 跑帧沙箱。空的第一个参数使用已安装的 Playwright，第二个指定解压目录，第三个可显式传入目标 Coopanion 的 `web` 目录。原生应用导入另按目标版本实际核对。

实际图层、坐标和表情格见 [PROJECT.md](PROJECT.md)。[清单](pack/kai/figure.json) 提供 37 个词条及环境说明：坐睡 0.8 秒且保持，19 个表情 0.9 秒，名称沿用已验证中文别名。

## 交互修订证据

提起复用站姿，宿主整体倾斜、肩髋轴挣扎、松手与落地连续交接。0.2.3 移除整身角度 ±42° 硬限位；同轨迹连续截平从 12 帧变为 0。[之前的数据](review/endpoint-before.json)、[之后的数据](review/endpoint-trace.json)、[姿势对照](review/kai-drag-compare.png)。当前发布容器指纹见 [release.json](release.json)，重新打包的 ZIP 元数据可不同，运行文件须相同。
