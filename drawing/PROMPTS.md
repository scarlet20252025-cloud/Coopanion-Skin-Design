# 生图提示词

将方括号内容换成当前角色的真实画面关系再提交给图像编辑模型。输图顺序写在提示词里。默认从完整母版取稳定特征，一轮并行处理互不依赖的任务。保留实际发送的提示词和原始输出。生成工具需要支持参考图和透明 PNG，输出后以实际画面判断是否采用。

## 站姿母版

```text
Image 1 gives the character identity, clothing and original brushwork. Image 2, when supplied, shows only the requested chibi proportions or pose. Draw one full-body standing character in the requested [direction and view]. Keep [identifying features] and the material, color and trim of [specific outfit]. Match the line weight and shade shapes of Image 1. Show the original head, hands, footwear and all costume ends on the full canvas. Use a relaxed stance with clear silhouettes, visible ground contacts and the correct nearer/farther sides. Return RGBA with real empty transparency around the complete character.
```

## 去件补底

用于胸口、披肩、裙片、发根或脸的铺底。拆完活动件后，用下方提示词补齐目标动作会露出的底图，与独立活动件并行生成。比如外套移开后补出内搭和后发，腿摆开后补出腿后真实存在的后发。

```text
Image 1 is the complete approved illustration and sole edit target. Preserve its framing, direction, proportions, colors and linework. Remove only [item] from this view. Reconstruct [fabric / hair / skin] that actually becomes visible behind it when [exact motion]. Continue the original [seam, trim, fold, pattern] smoothly across this small opening. Keep [named fixed marks] and all unchanged surrounding artwork at their original positions. Return the complete edited illustration on the same canvas, with genuine transparent surroundings. Do not draw any guides or extra pieces.
```

## 独立活动件

已有干净件时直接复用。首次拆出的残片只负责定位。给模型的定位稿先清掉裙边、外套、头发等邻件像素。先看穿衣动作，点名实际露出的断口并写清补画截止位置。全程被挡住的边缘按母版的遮挡轮廓保留。

```text
Image 1 is the complete approved clothed master and defines angle, scale, palette, pose and occlusion. Image 2 marks the confirmed opening in the complete clothed [target pose]. It shows that [specific piece] becomes visible between [named edges]. Preserve the original visible component and replace only the missing paint in that opening. Stop at [named occlusion boundary]. Keep the original [two placement landmarks] on the same canvas. Leave persistently covered areas outside the patch. Deliver transparent RGBA for the specified component with no pixels of the neighboring garment, hair or other limb.
```

## 衣襟遮腿的特例

先看完整穿外套的目标姿势。遮挡和已有清晰的袜鞋成立时直接回用原件。只在试摆确实暴露了缺口时，生成完整穿衣姿势判定像素归属。腿没露出来的区域继续交给前襟遮住，腿贴图的上缘也不带裙摆。

```text
Edit the complete master in Image 1, still wearing the intact original coat and skirt. Draw only the requested [step pose] at the same camera angle. Keep the near and far legs in their original perspective, including the same individual socks, seams and shoes. Keep the front coat panels physically in front of the covered leg areas. Draw the rear panels behind the legs where indicated by the master. Show the original coat overlap at every edge. Reveal only the small piece that naturally peeks through [named opening] in this pose. Preserve all other costume coverage. Return one full clothed animation pose, on transparent RGBA at the original composition.
```

已从穿衣动作定位到袜面的真实缺口后，再用下面这段生成该侧独立件。用户给了手补原件时，直接把那张设为编辑目标。另一条腿、带邻件的失败图和整条被挡住的腿都不能充当形状依据。

```text
Image 1 is the isolated [near/far] leg in its original crop and is the edit target. Image 2 is the full clothed master for this same leg's angle, sock pattern, shoe and brushwork. Image 3 shows the clothed motion and locates the actual missing region. Fill the missing sock or leg surface between [edge A] and [edge B], including [named corner]. Continue the existing fabric and its shading across the inside of the gap. Keep the existing knee, sock stripe, heel and sole where they are. Use only enough new material to reach the original hidden overlap at [boundary]. Return the finished same-side leg in the same crop and scale on transparent RGBA. Keep skirt, coat, hair, their cast shadows, and the other leg out of this texture. An outline along the missing edge alone leaves the part incomplete.
```

## 外套和袖手分开补画

完整穿衣母版分别供给两次编辑。给第二张图时用对应动作或用户标注，只说明哪个边缘和区域需要续画。

```text
Edit the coat shell in Image 1 in place. Remove the movable sleeves and hands. Continue the front panel behind them along the original lapel and side seam. Repaint the complete pocket flap, pocket body, lining and interrupted stripe on the panel, preserving the original width, hem, stripe count and placement. The far outer edge must follow [named boundary] and stay inside the approved silhouette. Stop before the sleeve roots. Return the complete sleeveless coat on the original canvas with genuine transparent surroundings.
```

```text
Isolate the [near/far] sleeve and its hand from the approved master in Image 1. Keep the shoulder pivot at [landmark], shoulder stripe count and spacing, cuff, fingers and original gesture. Continue the sleeve root just far enough under [named cover] that it remains connected during [highest wave or backswing]. Continue the fabric across that overlap without outlining the hidden shoulder edge. Exclude coat panels, pockets, lapels, hair and torso. Return a single clean transparent part in the original scale and rest orientation.
```

## 眨眼与表情制作

1. **先取合格画稿。** 用户已认可的闭眼图若能找到同角度、同构图的可用整脸原稿，直接复用。若只有眼睛局部截图，作为形态参考。用完整睁眼头部裁图做图 1，保留刘海、两眼、下颌和固定饰件；图 2 用用户认可的闭眼参考。有生图补全过、眼区连续的无五官脸底时可加为图 3。品红透明检查图、挖空眼区和眼线提色图只用于诊断，禁止用作编辑底图。缺半闭、全闭时各生成一张完整头脸，可同轮提交。
2. **用三张画稿装配。** 睁眼沿用原件。半闭、全闭用固定发际交点、饰件和下颌一次对位，放进同一个脸层格框。各帧沿同一份母版脸轮廓入层，眼眶到脸颊必须有连续、不穿底的肤色和原画明暗。保持发丝轮廓，独立前发在脸上方。若供体把眼角、脸缘或发际改偏，重生成这一帧。禁止用抽出的眼线盖原眼、靠肤色矩形堵洞或用透明度混合两套睫线来过渡。
3. **替换对应槽并立刻预览。** 从睁眼到半闭、全闭、半闭、回睁，眼区每帧只呈现当前画稿。原睁眼不可从底下透出。若工程已经能切到闭眼槽，直接更新贴图，沿用状态接口。冻结睁眼、半闭和全闭一次，再正常播放一次。用母版固定远侧睫线以下的脸颊、前发和下颌交界。这个窄边如果只在全闭时消失，就收正画稿的交界覆盖范围。要减少表情力度时，给模型原位常态稿，只调整对应的眉、眼或嘴，坐姿也接入同一处变化。检查站姿和坐姿两眼是否各只有一条闭眼线，脸缘、刘海和肤色是否随帧跳变。画稿里有洞、残睫线或错位就修画稿。仅合成后才出现则查层序、帧选择与资源版本。

### 生图共用提示

将这一段和下面对应帧的要求一起发给图像编辑模型。先生成画稿，再写或复用装配代码。若工具当前无法参考图编辑，查找已认可的同源画稿并保留最后通过的帧，缺稿就报告具体缺哪一帧。

```text
Edit Image 1 in place and return one fully painted portrait in the exact same crop, scale and three-quarter view. Image 2 defines the requested eyelid shape only. If Image 3 is supplied, use it as reference for continuous facial skin and the original shading. Preserve the jaw, cheek outline, nose, brows, mouth, hairline, bang tips, accessories and all non-eye artwork at their original positions. Keep each near and far eye corner in its original place and preserve the perspective difference between the eyes. Repaint both complete eye areas, including all skin newly visible as the eyelids lower. Use the original skin tone, soft shading and tapered lash brushwork. The foreground bangs still cover the original eye corners. Leave the entire visible face opaque and fully painted, including the whole old eye area. Use genuine transparency only where the original contour leaves empty space. No duplicate lashes, cutouts, flat skin patches, or new decorative folds. Return the complete edited portrait.
```

**全闭帧**

```text
Paint the fully closed key of a calm blink. Each eye has one tapered closed lash line in the shape and thickness of the approved reference. If the approved reference has a separate thin upper eyelid crease, keep its color and distance above the lash. Keep the neutral brow and mouth. Remove the open-eye lashes, iris and sclera completely. Keep any unapproved face marks and broad added shading out. The far-side lash is shorter in the original perspective. Let the lash ends disappear behind the original front bangs where covered.
```

**半闭帧**

```text
Paint the halfway key of the same blink. The upper eyelid descends at the original eye corners and covers the upper iris and eye white. The lower eye contour stays near its original position, with only the lower iris and sclera visible. Preserve the iris shape behind the lid. Paint one moving upper lash line and keep the mouth neutral.
```

其他表情沿用同一输入和固定点，只改表情母版明确变化的眼眉嘴。说话用小口型沿原嘴中线。宿主抓取状态可选用原脸图集中的挤眼或闭眼格，保持原头位和透视。抓取期间的身体继续使用原站姿层。

已跑通的两种结构都共享一个条件，每一帧的可见眼区只能由一套五官画稿负责。整脸来源可复用黑金魔女的画稿思路，逐眼绑定仅在已有干净底板和独立眼稿时沿用星云 v2 的眼睑遮盖方法。返修优先走现有角色的运行入口。[已通过的三帧画稿对照](../examples/star-witch/review/matched-blink-art.jpg) · [黑金魔女实际生图提示词](../examples/star-witch/work/face-repair/闭眼母版提示词.md) · [整脸配准与单帧生成代码](../examples/star-witch/matched_blink.py) · [星云 v2 逐眼运行实现](../examples/star-witch/docs/cases/xingyun-v2/figure.js)

## 独立坐姿

```text
Image 1 is the approved character and determines outfit, color, proportions and direction. Image 2 shows seating posture only. Draw the character sitting naturally, with a connected torso, thighs and knees in perspective, hands naturally resting where appropriate, and the original hem lying at its natural length. Preserve [specific wardrobe anchors and footwear]. Keep [stool if applicable] in straight stable perspective with grounded feet. Deliver one finished seated sprite with a naturally attached head or a clean complete neck stump for the existing head, according to [selected assembly]. Preserve the seated layer's physical overlaps. Genuine transparent RGBA, no guides or ground shadow.
```

## 局部回炉

```text
Image 1 is the pinned full master. Image 2 is the candidate that failed in [specific preview frame]. Repaint just [single connected part or matching pose] so [exact edge and occlusion] is correct. Keep the original [two or three landmarks] where they belong. Repair missing paint behind [occluder] only to cover [range of motion]. Match the master outline, scale, brushwork and color. Output clean transparent RGBA with no guides or neighbor pixels.
```

[星云 v2 的实际生图提示词](../examples/star-witch/docs/cases/xingyun-v2/prompts.md) 可参照独立前发、整件躯干和坐姿的输入分工。拎起只复用现有站姿运动，需要单独画脸时仅取该页的「拎起表情」。
