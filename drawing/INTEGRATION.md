# 角色功能与宿主接入

开工或续做先从用户要求、已验收范本和官方宿主契约列功能。每项记下「触发入口 → 用哪张图或何种变换 → 完成、取消或恢复」。区分完全未接、有入口但画面没接、画面已接但缺验证和不适用。预览已有的按钮只用来找到实现。首轮优先接原本空白的功能。

## 官方参考

对照 Coopanion 官方提交 `8d3b478fcd37d735608e2a9b12a36ce1762636e2`。这些链接用于读取契约和结构，角色图稿、锚点与验收效果仍以各项目母版为准。

| 从哪里查 | 直接应用 |
| --- | --- |
| [鲸鱼娘制作项目](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/examples/whale/README.md#贴图来源) | 先定完整母版，再做去件补底。原图已经画好的可见笔触直接用，编辑图只交付原遮挡下需要补的部分。官方这里也用了配准和选区，日常工程先做干净的整件，配准只为对齐，选区只为隔离归属。 |
| [鲸鱼娘分件、枢轴和动作](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/web/whale/figure.js)、[模型坐标](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/web/whale/model.json)、[Kit 变形器](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/web/kit/rig.js) | 学分层与父子变换。尾根转与尾尖延迟分开。裙影在裙下、腿上，随裙摆。忍者跑由脚底带全身前倾，头回抬，双臂后掠。带袖口的造型允许针对真实前后关系拆必要的覆盖层。 |
| [官方哈基米运行图层](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/web/kitten/figure.js) | 远侧袖手在躯干和裙下。同一近侧袖手可以在抬高手势中换到发前。借鉴的是同画稿切绘制深度的做法。具体哪只手与肩轴沿用本角色确认的规格。官方哈基米为人形，四足步态另做。 |
| [形象包契约](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/README.md#形象包)、[官方清单读取器](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/src/packs.ts)、[沙箱入口](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/web/figure-frame.js) | 核对目标版本的 API、清单字段、相对资源路径、工厂和 `ready.words`。加载出图后再查实际触发及退出。检查所用的 `kit.FEATURES` 和旧版降级路径，API 主号相同也可能有新增能力。 |

## 核对实现

| 单独核对的能力 | 实现与验证 |
| --- | --- |
| 局部视线 | 把整头转向与局部近眼、远眼、嘴部视差分开。先从原位表情稿注册三处锚点。用同一局部网格，远眼幅度小于近眼，位移在刘海、颊线和下颌前归零。站姿和坐姿画稿分别标定。定格左右和上下各一端，再在实际鼠标路径验证。 |
| 独立说话 | 用同一母版制成闭口、轻开、小张口的完整画稿。运行时从配准后的同一嘴区取用，当前眉眼与额发继续显示。标准 `talk` 调用时验证幅度、结束闭口，以及一个情绪和一个坐姿。避免用整脸切换充当说话。 |
| 角色专属部件 | 按母版挑真正存在而且值得活动的服饰、发束、饰品或尾耳。看它是否只烘在大图上、是否真正绑定、运动时会不会露缺。需要另立图层时按[拆件与补底](WORKFLOW.md#拆件后先补全部件和底层)处理。 |
| API 2 帧沙箱 | 在归档 Coopanion `figure-frame.js` 里发送 `init`、`tick`，把入口及模型传进去并加载实际贴图。检查 `ready.words` 覆盖公开词表，画面实际绘出。源码包可用于开发，发布时用解压后的安装包再跑一次。目录扫描另见下节。 |
| 配合宿主工作的状态 | 用报文触发 `talk`、倾听、点醒、目标走路与取消。走路应上报到达或中断。自主活动要在聊天打开时暂停，关闭后恢复。抓起跨屏时先改 `bounds`，再走 `shift`，随后用 `drop` 模拟另一屏松手。角色自存的指针采样坐标也同步平移，避免凭空多出一个甩动。硬落地走实际撞击事件验证眩晕恢复。将这些沙箱结果与原生应用、物理多屏和 DPI 的实机结果分别描述。 |
| 双语环境提示词 | `about` 作为身体描述接入官方环境提示。词表按当前身体实际支持的 `vocab` 渲染，校验 ID、名称、时长和保持态，也要分别实触发 `pet_act` 与对白中的动作标记。角色语言长版留在工程，确认实际出现在清单、宿主配置或相应提示模板。官方模板见[ENV_PROMPT.md](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/src/ENV_PROMPT.md)。 |

## 安装包清单与词表

仓库已保存上述官方提交的原始 `packs.ts/script.ts`、来源及指纹，并提供 [可直接运行的读取器](../tools/check-manifest.mjs)：`node tools/check-manifest.mjs <运行目录或安装ZIP>`。它执行官方 `readManifest/scanPacks`，仅适配文件读取与报错文案，无需作者电脑或临时下载。Node.js 24 可直接去除 TypeScript 类型。帧沙箱的运行组件另有 [Coopanion 0.2.28 快照](../vendor/Coopanion-0.2.28/SOURCE.json)，两者版本来源分别记录；目标版本不同须另行核对。

凯伊 0.2.1 曾通过帧沙箱，却在用户的装扮页提示形象包没加载。帧沙箱测试直接把入口与模型传给 iframe，跳过了扫描目录和校验 `figure.json` 的步骤。解压成品时，先让目标版本的 `readManifest` 或 `scanPacks` 实际读取临时形象目录，检查是否选中正确 ID、是否有问题记录，再做正常加载与报文回归。使用的是哪个 Coopanion 版本或源码提交也写入交付记录。

| 字段 | 打包前检查 |
| --- | --- |
| `vocab[].seconds` | 每项必填有限正数，动作、表情和 `lasting: true` 的保持动作都要填。凯伊的坐、睡采用官方的 `0.8` 并保留到下个动作，19 个表情填 `0.9`。已验证的其他动作时长按动作本身保留。 |
| `vocab[].names` | 官方读取器将每种语言的别名逐项读取。使用非空数组中的非空短词，长度以 32 个 UTF-16 单元为上限。别名中禁止空白、`,，、【】<>＜＞` 等分隔字符。词 ID 与所有语言的别名共用去重范围。多词英文 `Look around`、`Turn around` 因为空格会被拒收。当前官方源码接受合规的英文短词。 |
| 兼容词表 | 选择符合目标宿主且已经核过的别名。新包或返修可以用同 ID 的官方中文别名作起点。已有合规的别名继续兼容，例如黑金魔女的无空格英文短词。凯伊 0.2.2 的 37 项照官方鲸鱼娘的中文别名。双语名称和说明照常保留在形象的 `name`、`about` 与词条的 `about`。校验保留的别名和词 ID 可被 `pet_act`、`pet_say` 解析。 |
| 根目录与模型 | `figure.json` 与它引用的入口、模型、缩略图和素材一起从最终包扫描。模型 JSON 的结构由本包工厂读取，按本包坐标和图层校验。凯伊使用 `canvas`、`unit` 和自己的锚点，与官方鲸鱼娘的模型结构可以不同。 |

[官方词表读取器](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/src/packs.ts#L225-L253) · [对白动作词解析](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/src/script.ts#L42-L97) · [鲸鱼娘正式清单](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/web/whale/figure.json)

复用既有角色前先看[往期发布复查](CORRECTIONS.md#往期发布复查)。多个动作的 ID 即使不同，别名冲突仍会导致整包被拒收。

无角色专用驱动时先用 `node tools/check-frame.mjs <解压目录>` 检查加载、全部声明词条与出帧。此命令仅做通用冒烟，头部、拖停、挣扎与释放等行为仍由本角色驱动和画面验收覆盖。Kit 的 `layout.y` 只在自由地面启用时出现；通用测试读取必有的 `layout.x/box`，并在 `y` 存在时检查有限值，避免把合法的省略当作坐标故障。

## 沙箱之后的原生核对

使用目标 Coopanion 版本的「装扮 → 导入」从最终 ZIP 载入，再从装扮选择角色，验证缩略图、真实透明窗口、已声明的词条和选中后是否显示正确身体。手动安装按实际配置的形象目录放一层角色子目录，`figure.json` 在该子目录根部。测试升级时保留同一 ID，原目录就地更新或移出扫描目录后安装新包，核对选中状态和重启后的恢复。目录扫描、网页、帧沙箱和正式导入各记其结果。

- **位置与窗口范围。** 桌宠左右边缘、实际缩放和窗口命中圆要走一次。按需要分别给稳定的 `extent`、逐帧的 `outline`、`hits` 与当前姿势的锚点。查气泡、悬停控件、亮起柔光时的裁切，以及挥手、提起、泪滴、长发和抛甩时的边缘。使用 OBS 时再核对 `effects.reach` 和透明画面的范围。正式宿主还有[容器限制](https://github.com/Pal-AI-Lab/Coopanion/blob/8d3b478fcd37d735608e2a9b12a36ce1762636e2/packages/cortico-world-desktop-pet/web/body-host.js)。
- **输入与退出。** 在真实窗口做点按、摸头、拖起、拖停、轻放、快速甩和指针取消；有多屏或 DPI 混用要求时，在物理设备上看抓取点、窗口交接、落地和气泡的位置。测试语音按键的倾听启停、打字气泡口型和宿主动作词。隐藏窗口可只推进状态，重新显示后回到正确姿势。
- **按需求取舍。** 触碰部位要让命中结果和清单 `parts` 对应。定制声音通过清单 `sounds` 交宿主播放，核对分类静音。服装轴、配色、部位触发、窗口目标和 OBS 都按需求登记。未验证的目标版本、设备或入口用「待实机」记录。

参考 [星云的宿主动作与视线](../examples/star-witch/docs/cases/xingyun-v2/figure.js)、[黑金魔女的局部视差与独立口型](../examples/star-witch/pack/star-witch/figure.js) 和 [星眠的坐、睡、醒](../examples/star-witch/docs/cases/xingmian/figure.js)。运行的证明要来自宿主报文、贴图或可见画面。将未采用的造型专属功能写清原因，避免接手时当成漏项重新做一遍。
