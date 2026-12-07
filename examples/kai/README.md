# 凯伊 0.2.3

当前运行清单在 [figure.json](pack/kai/figure.json)。这里保存安装包的 19 个运行文件、打包脚本、宿主动作回归和本轮甩动的证据，包指纹见 [release.json](release.json)。

## 改动

拎起与甩飞跟随 Coopanion Kit 的整体倾斜，袖手和双腿沿原肩髋轴活动。松手短时保留挣扎后接空中姿势，落地按实际鞋底位置校正。生气采用半睁白眼。清单的 37 项使用官方中文别名，坐与睡为 0.8 秒且保持，19 个表情为 0.9 秒。

0.2.3 移除了整身角度的 ±42° 硬限位。同一条快速往复轨迹中，连续截平从 12 帧降为 0。[之前的逐帧数据](review/endpoint-before.json)与[修正后数据](review/endpoint-trace.json)可逐帧对照。[抓取至落地的姿势对照](review/kai-drag-compare.png)记录的是这一轮此前的姿势修订。

## 打包与验证

使用 Python 3 和 Pillow，在本目录运行以下命令，输出目录可按需更改。

```powershell
python work/package_install.py --out "$env:TEMP/kai-package"
```

用 Node.js 和 Playwright 验证解压后的包。第一个参数是 Playwright 的模块入口，第三个参数是目标 Coopanion 的 `cortico-world-desktop-pet/web` 目录。

```powershell
node work/check-host.mjs "<Playwright 入口>" "<解压后的包目录>" "<Coopanion web 目录>"
```

当前安装包通过官方提交 `8d3b478f` 的目录扫描，解压文件与预览运行文件逐项一致。末端回归采用已装的 Coopanion 0.2.28 组件，在帧沙箱中检查快速过冲、反向、停住轻放、双向甩飞与取消抓取。原生桌面效果由使用者继续验收。

拆件与动作的通用经验从[根目录入口](../../AGENTS.md)和[凯伊复盘](../../drawing/CORRECTIONS.md#凯伊复盘)继续。
