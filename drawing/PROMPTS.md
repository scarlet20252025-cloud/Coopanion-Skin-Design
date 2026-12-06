# 生图提示词

将方括号内容换成当前角色的真实画面关系再提交给图像编辑模型。输图顺序写在提示词里。默认从完整母版取稳定特征，一轮并行处理互不依赖的任务。保留实际发送的提示词和原始输出。生成工具需要支持参考图和透明 PNG，输出后以实际画面判断是否采用。

## 站姿母版

```text
Image 1 gives the character identity, clothing and original brushwork. Image 2, when supplied, shows only the requested chibi proportions or pose. Draw one full-body standing character in the requested [direction and view]. Keep [identifying features] and the material, color and trim of [specific outfit]. Match the line weight and shade shapes of Image 1. Show the original head, hands, footwear and all costume ends on the full canvas. Use a relaxed stance with clear silhouettes, visible ground contacts and the correct nearer/farther sides. Return RGBA with real empty transparency around the complete character.
```

## 去件补底

用于胸口、披肩、裙片、发根或脸的铺底。看目标姿势里会露出哪里，然后填缺口。

```text
Image 1 is the complete approved illustration and sole edit target. Preserve its framing, direction, proportions, colors and linework. Remove only [item] from this view. Reconstruct [fabric / hair / skin] that actually becomes visible behind it when [exact motion]. Continue the original [seam, trim, fold, pattern] smoothly across this small opening. Keep [named fixed marks] and all unchanged surrounding artwork at their original positions. Return the complete edited illustration on the same canvas, with genuine transparent surroundings. Do not draw any guides or extra pieces.
```

## 独立活动件

已有干净件时直接复用。首次拆出的残片只负责定位。按实际运动范围补足关节，外露画面仍以原衣服的遮挡为准。

```text
Image 1 is the complete approved clothed master and defines angle, scale, palette, pose and occlusion. Image 2, if provided, identifies the exact visible [near/far part] to complete. Draw one connected transparent component in that pose. Preserve the visible [cuff, palm, toes, footwear or hair ornament] at the original scale and angle. Include [joint/root] only as far as needed for a continuous join and overlapping coverage under [front occluder] at [motion extremes]. [Front occluder] stays in the costume layer and covers the upper join when assembled. Paint only the specified component. Match original hue, line weight and folds. Keep two reliable placement landmarks [A and B] and the same canvas. Supply a clean RGBA drawing.
```

## 衣襟遮腿的特例

当拿不准外套打开后会露出哪一段，第一张供体直接要完整穿外套的目标姿势。结构以整身通过为准。已有母版袜鞋和近远侧透视优先复用。

```text
Edit the complete master in Image 1, still wearing the intact original coat and skirt. Draw only the requested [step pose] at the same camera angle. Keep the near and far legs in their original perspective, including the same individual socks, seams and shoes. Keep the front coat panels physically in front of the covered leg areas. Draw the rear panels behind the legs where indicated by the master. Show the original coat overlap at every edge. Reveal only the small piece that naturally peeks through [named opening] in this pose. Preserve all other costume coverage. Return one full clothed animation pose, on transparent RGBA at the original composition.
```

## 表情与口型

有可用的表情风格图时把它作为第二张，只指示表情形状。给模型头脸一定要保留上下文，眼角贴着发丝或脸侧时整脸匹配。

```text
Edit Image 1 only. Keep the exact crop, head direction, jaw, hairline, bangs, accessories, cheek marks, and facial landmark positions. Image 2 informs the expression only. Change the eyes, brows and mouth needed for [expression]. Match the near and far eye corners separately and keep their perspective, iris colors and natural scale. Bangs still cover the original eyelid and eye corner where they overlap. In a blink replace the open eye entirely with a drawn lid, with no double lash or leftover iris. In speech place a small open mouth on the original mouth center. Match the same ordinary skin tone and soft shading as the rest of the face. Return one matching, fully painted head or portrait on real transparency.
```

拎起可采用星眠的挤眼和闭嘴形态。星云 v2 实际提示中的做法是保留同一裁幅、同一斜向头位和眼中心，近眼比远眼大，画 `> <` 的收尖闭眼及一条细暖棕色的小 `ω` 闭嘴线。生气和害羞按用户指定神态。闭眼、半闭、张嘴和明显状态优先分别出高质量整脸，再用同一组稳定点回到母版。

## 独立坐姿

```text
Image 1 is the approved character and determines outfit, color, proportions and direction. Image 2 shows seating posture only. Draw the character sitting naturally, with a connected torso, thighs and knees in perspective, hands naturally resting where appropriate, and the original hem lying at its natural length. Preserve [specific wardrobe anchors and footwear]. Keep [stool if applicable] in straight stable perspective with grounded feet. Deliver one finished seated sprite with a naturally attached head or a clean complete neck stump for the existing head, according to [selected assembly]. Preserve the seated layer's physical overlaps. Genuine transparent RGBA, no guides or ground shadow.
```

## 局部回炉

```text
Image 1 is the pinned full master. Image 2 is the candidate that failed in [specific preview frame]. Repaint just [single connected part or matching pose] so [exact edge and occlusion] is correct. Keep the original [two or three landmarks] where they belong. Repair missing paint behind [occluder] only to cover [range of motion]. Match the master outline, scale, brushwork and color. Output clean transparent RGBA with no guides or neighbor pixels.
```

[星云 v2 实际发送的独立前发、整件躯干、坐姿与拎起提示词](../examples/star-witch/docs/cases/xingyun-v2/prompts.md) 可直接参照其中的输入分工和画稿描述。
