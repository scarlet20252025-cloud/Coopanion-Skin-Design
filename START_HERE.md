# AI 从这里开始

这是执行入口。无需这段聊天的记忆。收到仓库链接后，先读本文件，再读 [完整执行流程](drawing/END_TO_END.md)。根目录 [AGENTS.md](AGENTS.md) 是持续生效的绘制约束。只按本次用户确定的角色开工。

## 先选正确的工作路径

| 用户任务 | 立刻执行 |
| --- | --- |
| 制作新角色，有参考图、母版或候选 | 按完整执行流程第 1 步开始；母版未确认先提供候选，确认后同轮做部件、表情和坐姿，再接齐动作与宿主。 |
| 续做或人工修改已有工程 | 读取该角色 `PROJECT.md`、采用稿、`project.json` 或 `reproduce.json`；先确认预览实际加载的文件。只修改受影响的源稿并更新构建。 |
| 仅复现仓库已有版本 | 使用下方冷重建命令。图像模型的已采用输出已入库，无需重新抽图。 |
| 只有仓库链接，未指定角色 | 可验证仓库已有案例；制作新角色所需的形象参考和母版仍需用户给定。 |

## 一次安装环境

在仓库根目录，Windows PowerShell，Python 3.14、Node.js 24、Git：

首次获取：`git clone --depth 1 https://github.com/scarlet20252025-cloud/Coopanion-Skin-Design.git`，再进入 `Coopanion-Skin-Design`。只取当前树即可开工，避免下载历史废弃大稿。已有关联工作副本则先确认分支与当前改动。

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm ci
npx playwright install chromium --only-shell
```

其他平台用 `python3.14` 和 `.venv/bin/python`。下方 `python` 指已安装这些依赖的解释器。可先激活虚拟环境，或全部换成它的完整路径。官方清单扫描器解压 ZIP 时使用 `PYTHON` 环境变量指定的解释器，默认 `python`；解压只依赖标准库。

```powershell
python tools/check_repo.py
npm test
python tools/reproduce.py star-witch
python tools/reproduce.py kai
```

每次重建均在新的系统临时目录完成，先删除该副本的生成贴图和拆件，再执行归档构建，逐项对照采用稿，最后出包。命令末尾输出工程目录、安装包目录和报告路径。PNG 比较全部 RGBA 像素，JSON 比较内容，代码比较字节。原案例目录保持原样。

官方清单扫描无需另外下载 Coopanion 源码：

```powershell
node tools/check-manifest.mjs examples/kai/pack/kai
npm run check:kai
node examples/kai/serve.mjs 4335
```

预览地址为 [http://127.0.0.1:4335/](http://127.0.0.1:4335/)。帧沙箱默认使用仓库内 Coopanion 0.2.28 的未修改组件；[来源与指纹](vendor/Coopanion-0.2.28/SOURCE.json)。原生应用仍按目标版本实际导入核对，网页回归的结果记录为网页回归。

## 新角色第一轮就要产出的东西

1. 用户确认的母版、原尺寸、朝向、脚底和关节位置。
2. 按运动与遮挡确定的干净部件，移开它们后露出的底层补画。所有补画交图像模型完成，保存实际提示词与生成原件。
3. 同源整脸表情、完整闭眼/半闭稿、独立坐姿。坐下与起身复用当前已认可表情。
4. 可操作预览：身体与头部动作、局部视线、说话、走跑、坐睡恢复，以及宿主拖拽、挣扎、拖停、释放、甩飞与落地。逐项范围见完整执行流程。
5. 从预览同版本出包、扫描最终 ZIP、帧沙箱与实际导入记录、SHA-256 和可重新构建的工程。

一次生产轮可以有多次互不依赖的生图调用；不要在第一次出预览前反复审计同一素材。发生具体画面错误时回到所属整件或遮挡关系，修对应一处后看受影响的镜头。

## 案例怎么用

[星云](examples/star-witch/docs/cases/xingyun-v2/figure.js)与[星眠](examples/star-witch/docs/cases/xingmian/figure.js)是已验收行为的代码参考；[动作映射](drawing/MOTION.md)指出各自适用部分。它们的归档源码可供移植，不能据此声称已经具备完整独立重建输入。

[黑金魔女](examples/star-witch/README.md)可完整冷重建，属于固定版本的工程档案。[凯伊](examples/kai/README.md)也可重建，特意保留后续手修的采用源与最后回写顺序。它的历史切选、配准和修补参数仅用于恢复该版本；新角色按通用流程生产整件。凯伊档案的可复现性与用户对美术质量的评价分别记录。

## 给下一位 AI 的直接任务文本

> 读取本仓库 START_HERE.md、AGENTS.md 和 drawing/END_TO_END.md，按用户当前认可的母版制作 Coopanion 形象。先登记完全没接的功能、层归属和动作退出；同轮用图像模型生成独立完整件、露底、整脸表情和坐姿。保存实际提示词、原始生成稿、采用件和人工修改，代码只做装配与动画。沿已验收的星云、星眠和官方鲸鱼娘行为接全头部、身体与宿主交互。提起复用站姿，沿肩髋轴挣扎；拖停和甩动末端须连续。用实际画面检查呼吸、袖根、发缘、表情切换与双向走跑。出包时校验同一套运行文件、官方目录扫描、最终 ZIP 帧沙箱，记录原生验收状态。把本次新增纠正与采用输入写回工程。完成用户授权范围，不要用重复校验代替尚未实现的功能。
