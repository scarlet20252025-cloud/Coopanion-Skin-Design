# 凯伊当前工程入口

2026-12-07 眩晕表情预览修订：站坐第 8 格分别采用原位整头生图稿，装配末尾执行 `work/build_dizzy_redo.py`。[实际提示词与来源](work/dizzy-redo/prompts.md)、[站姿成稿](work/dizzy-redo/dizzy-adopted-standing.png)、[坐姿成稿](work/dizzy-redo/dizzy-adopted-seated.png)。只更新眩晕格，其他格与原透明轮廓逐像素保持；实际网页已检查站、坐和恢复。已从当前预览素材打包 0.2.4，安装包及校验记录见 release.json。

母版画布：1312×1360。近远侧按画面坐标；精确关节见 [model.json](pack/kai/model.json)。实际绘制顺序由 figure.js 的绘制函数决定，model.layers 是资源枚举。

## 当前运行素材

| 层 | PNG | 母版框 `[x,y,w,h]` |
| --- | --- | --- |
| standing_body | [tex/standing-body.png](pack/kai/tex/standing-body.png) | [0, 670, 1312, 508] |
| leg_far | [tex/gait-leg-far.png](pack/kai/tex/gait-leg-far.png) | [680, 985, 132, 270] |
| leg_near | [tex/gait-leg-near.png](pack/kai/tex/gait-leg-near.png) | [550, 985, 166, 277] |
| standing_coat | [tex/standing-coat.png](pack/kai/tex/standing-coat.png) | [440, 665, 472, 467] |
| standing_lapel | [tex/standing-lapel.png](pack/kai/tex/standing-lapel.png) | [490, 668, 357, 207] |
| vest_seams | [tex/standing-vest-repair.png](pack/kai/tex/standing-vest-repair.png) | [620, 750, 160, 255] |
| costume_skirt | [tex/costume-skirt.png](pack/kai/tex/costume-skirt.png) | [626, 906, 175, 99] |
| arm_near | [tex/standing-arm-near.png](pack/kai/tex/standing-arm-near.png) | [449, 675, 222, 320] |
| arm_far | [tex/standing-arm-far.png](pack/kai/tex/standing-arm-far.png) | [728, 680, 194, 306] |
| portraits | [tex/costume-portraits-v2.png](pack/kai/tex/costume-portraits-v2.png) | [275, 100, 700, 704] |
| seat_head | [tex/seat-head-v2.png](pack/kai/tex/seat-head-v2.png) | [138, 138, 930, 720] |
| seat_body | [tex/seat-body.png](pack/kai/tex/seat-body.png) | [138, 858, 930, 502] |

## 关节（母版像素）

```json
{
  "neck": [
    680,
    755
  ],
  "seatedNeck": [
    680,
    826
  ],
  "leftShoulder": [
    566,
    754
  ],
  "rightShoulder": [
    799,
    760
  ],
  "leftPalm": [
    500,
    959
  ],
  "rightPalm": [
    876,
    954
  ],
  "leftLeg": [
    663,
    992
  ],
  "rightLeg": [
    742,
    992
  ],
  "leftSole": [
    630,
    1255
  ],
  "rightSole": [
    762,
    1248
  ],
  "mouth": [
    700,
    710
  ]
}
```

## 共用站坐表情索引

两张图集都是 4 列、6 行，共 23 个有效格。`index % 4` 是列，`index // 4` 是行。空白末格不参与切换。脸部动画与口型的具体取用见 face-motion.js/figure.js。

| 索引 | 名称 |
| --- | --- |
| 0 | neutral |
| 1 | half |
| 2 | closed |
| 3 | happy |
| 4 | surprised |
| 5 | angry |
| 6 | shy |
| 7 | sad |
| 8 | dizzy |
| 9 | talk |
| 10 | wink |
| 11 | throw_angry |
| 12 | thinking |
| 13 | confused |
| 14 | cry |
| 15 | smug |
| 16 | pout |
| 17 | worried |
| 18 | determined |
| 19 | flustered |
| 20 | scared |
| 21 | excited |
| 22 | talk_soft |

## 采用输入与执行顺序

[reproduce.json](reproduce.json) 为完整顺序；最后必须执行采用稿回写。[SOURCE.md](SOURCE.md) 标明提示词来源和手修。新角色不用这些局部坐标。

宿主回归入口：[check-host.mjs](work/check-host.mjs)。预览入口：[serve.mjs](serve.mjs)。原生验证状态见仓库冷重建记录。
