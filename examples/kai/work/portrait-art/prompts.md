> 历史调用原文，含尝试过程。采用输入由当前构建脚本与 adopted-overrides.json 确定；新角色按仓库 START_HERE.md 开工。

# 凯伊表情原始生图提示词

使用内置 imagegen。图 1 为 `work/head-local-input.png`（母版上的同视角裁图）。半闭与全闭额外传入 `closed-style-reference.png`。开心和困倦的画稿先生成，装配时眼下两处旧点用无点画稿的同一位置修正。

## neutral

```text
Edit Image 1, this exact close-up of the Kai desktop mascot. It must keep its original crop, three-quarter pose, face contour, brows, hair and highlight shapes, central fringe, ears, neutral little mouth and clothes. Only edit the eye region as specified below and REMOVE both dark dots under the wider viewer-left eye. The skin under both eyes is clear, even pale pink, free of freckles, dots, marks or makeup. Image 2 when present is a same-character enlarged detail of the desired closed far eye, showing line style only. Output one fully painted close-up. Do not copy image 2's zoom, edges or black background.
Preserve both open eyes and their original exact color, width and scale. The ONLY edit is removing the pair of dark beauty spots below the big eye, continuing the same original skin softly across those two marks. No other changes whatsoever.
```

## half

```text
Edit Image 1, this exact close-up of the Kai desktop mascot. It must keep its original crop, three-quarter pose, face contour, brows, hair and highlight shapes, central fringe, ears, neutral little mouth and clothes. Only edit the eye region as specified below and REMOVE both dark dots under the wider viewer-left eye. The skin under both eyes is clear, even pale pink, free of freckles, dots, marks or makeup. Image 2 when present is a same-character enlarged detail of the desired closed far eye, showing line style only. Output one fully painted close-up. Do not copy image 2's zoom, edges or black background.
Draw a natural halfway blink with the upper lash lowered so only the lower part of both pink irises shows. Keep the near/far proportions and add one subtle short warm pink fold above each lowered lash corresponding to the closed reference. Maintain original lower eye shape and skin; remove both dark cheek dots.
```

## closed

```text
Edit Image 1, this exact close-up of the Kai desktop mascot. It must keep its original crop, three-quarter pose, face contour, brows, hair and highlight shapes, central fringe, ears, neutral little mouth and clothes. Only edit the eye region as specified below and REMOVE both dark dots under the wider viewer-left eye. The skin under both eyes is clear, even pale pink, free of freckles, dots, marks or makeup. Image 2 when present is a same-character enlarged detail of the desired closed far eye, showing line style only. Output one fully painted close-up. Do not copy image 2's zoom, edges or black background.
Draw the same eyelid construction in BOTH eyes. Far eye on screen right should closely match Image 2: the main dark burgundy stroke is a compact low rounded leaf with a softly flared smooth outer tip, narrow inward end, and visibly slimmer contour. Just above the inner-to-middle portion, leave a pale skin gap then include a SEPARATE short, thin, gracefully curved muted warm pink crease, like the delicate upper crease easily visible in Image 2. This separate pink upper crease is required on BOTH eyes, not attached to the dark lashes, not a shadow patch and not a duplicate dark line. Extend this shape to the closer viewer-left eye, translating it to its original larger perspective; preserve a calm slight cup and outward flick, no broad sharp spikes. Both eyes are closed, no remaining iris, sclera, old lines, blush or dots. Hair remains exactly the same, covering the appropriate tips.
```

## happy

```text
Use case: precise-object-edit, matching 2D character animation frame. Edit this portrait crop in place. It is a close-up of the right-facing three-quarter Kai chibi, with extremely pale cool-lilac hair, thick black headband, a long center fringe across the face, and dark burgundy lashes. Maintain exactly this crop, camera, face silhouette, proportions, hairline, each lock of hair and its tip, brows, two tiny beauty specks, neutral small mouth, chin, neck and clothes. The broad near eye is on the left of the frame, the shorter far eye is on the right. Preserve those original positions and foreshortening. Only redraw both existing eye areas as a completed integrated facial painting. Retain the original off-white/pink skin shade and clean original line weight. Fill the entire old eye area with the appropriate newly visible skin and new painted eyelid. Put the new outer ends at the existing eye widths and behind the original foreground hair where the hair crosses them. The center bang keeps its original diagonal contours. Plain matching skin with no cosmetic blush or added folds. No redrawn hairstyle, no movement of facial features, no second lashes, no isolated cut-outs, no added text, no second drawing. Return one portrait with the exact same framing.
Keep the eyes identifiable with their pink circular irises and burgundy lashes. Make a restrained happy expression: eyelids gently relax, both eyes open and softly shaped, with a tiny warm upward-curved smile at the existing mouth center. Keep the character's subtle reserved expression and the actual linework. The mouth is the only allowed change besides the eye regions. No brow shifts, cartoon arcs in place of eyes, tears, blush, rosy blobs, or added marks.
```

## sleepy

```text
Use case: precise-object-edit, matching 2D character animation frame. Edit this portrait crop in place. It is a close-up of the right-facing three-quarter Kai chibi, with extremely pale cool-lilac hair, thick black headband, a long center fringe across the face, and dark burgundy lashes. Maintain exactly this crop, camera, face silhouette, proportions, hairline, each lock of hair and its tip, brows, two tiny beauty specks, neutral small mouth, chin, neck and clothes. The broad near eye is on the left of the frame, the shorter far eye is on the right. Preserve those original positions and foreshortening. Only redraw both existing eye areas as a completed integrated facial painting. Retain the original off-white/pink skin shade and clean original line weight. Fill the entire old eye area with the appropriate newly visible skin and new painted eyelid. Put the new outer ends at the existing eye widths and behind the original foreground hair where the hair crosses them. The center bang keeps its original diagonal contours. Plain matching skin with no cosmetic blush or added folds. No redrawn hairstyle, no movement of facial features, no second lashes, no isolated cut-outs, no added text, no second drawing. Return one portrait with the exact same framing.
Make a soft sleepy expression, both upper lashes lowered and each pink iris still showing a small lower portion. Preserve the near/far difference and keep the original tiny mouth or a very subtle drowsy expression at that exact mouth position. No angry eyebrows, no large yawn, no red shadows or blush, no additional upper line.
```

## surprised

```text
Edit Image 1, this exact close-up of the Kai desktop mascot. It must keep its original crop, three-quarter pose, face contour, brows, hair and highlight shapes, central fringe, ears, neutral little mouth and clothes. Only edit the eye region as specified below and REMOVE both dark dots under the wider viewer-left eye. The skin under both eyes is clear, even pale pink, free of freckles, dots, marks or makeup. Image 2 when present is a same-character enlarged detail of the desired closed far eye, showing line style only. Output one fully painted close-up. Do not copy image 2's zoom, edges or black background.
Draw quiet mild surprise, with slightly taller eye openings in the original placement, still the same size/perspective irises, and a tiny rounded open mouth centered exactly at the old mouth. Remove both dark cheek dots. No symbols or blush.
```
# 拖拽用的两张表情

编辑目标为 `tsundere-input.png`，是同坐标的凯伊母版脸部。两份稿分别配准到同一眼距、刘海、口位和下颌。

- `drag-shy.png`。近眼是 `>`，远眼是 `<`，保持两眼的透视大小差和刘海遮挡。沿原眼位去掉虹膜和睫线，双颊加淡粉红晕和少量斜线，嘴维持在母版位置。提起时和轻放后的害羞共享同一张画稿。
- `throw-angry-repaint.png`。以原始 `tsundere-input.png` 为编辑目标，把用户给的表情参考交给生图模型重绘整个表情。按原眼窝和三分之四透视安排两只白眼，保留参考的下压上睑、弧形下睑、饱满脸红和清楚的张嘴。整体配准后放入白眼表情槽，眼眉和嘴使用同一张生成稿。愤怒符号由运行时在头顶绘制。预览可单独查看这个备选。

## 状态表情扩充

继续用原位 `tsundere-input.png` 编辑，保持三分之四角度和原眉眼大小差，保留所有发丝的原边界和脸型。分别用三张完整画面供体。

- `thinking.png`。保留粉色旋涡眼，双眼略收并看向同一侧，一侧眉轻抬，嘴轻抿。
- `confused-soft.png`。疑惑的当前版本，眉梢轻抬，眼睛和嘴的幅度接近常态。问号由运行时绘制。
- `cry.png`。两侧眉头抬起，眼底分别蓄一颗小泪珠，嘴角下垂，保留原来的眼距和两眼大小差。

### 柔和疑惑

使用内置 imagegen 编辑 `tsundere-input.png`。

```text
Precise object edit of the supplied anime chibi game expression master crop. Preserve its exact canvas aspect ratio, framing, scale, face angle, head shape, natural asymmetric eye perspective, and all positions of bangs, side locks, cheek contours, neck and jacket. Keep the same crisp hand-drawn ink weight, palette, cel shading, magenta irises, pupils and catchlights. The desired expression is gentle, believable quiet puzzlement, almost the neutral original, as if she just heard a slightly unfamiliar word. Change only the two visible eyebrows, a tiny lift of the inner ends (around 2–4 original crop pixels), keeping the existing eyebrow width, softness and approximate height and avoiding an asymmetrical arch or tilt. Both eyelid openings and eye shapes stay essentially identical to the reference; preserve both original eye positions and perspective widths. Relax the tiny closed mouth to a subdued near-horizontal short curved stroke at its exact anchor, no open mouth. The eyes look relaxed and softly attentive. Match the visible source pixels around the eyes and leave skin tone and shading consistent. Lock every hair strand and facial contour exactly. No wrinkles, makeup, blush, pink dots or freckles, icons, question mark, symbols or lettering. Deliver one complete matching painted face in the same crop, with only these subtle changes.
```

## 补齐通用表情

使用内置 imagegen 以 `tsundere-input.png` 原位编辑。给每种表情单独发送同一段要求，随后接上对应的表演描述。

```text
Precisely edit the provided Kai chibi animation portrait. Return one complete finished close-up at the same crop, proportion, and angle. Keep the jaw, right cheek line, left and right eye centers and spacing, perspective width difference, hair, highlights, bang edges, neck, clothes, ink weight and skin tone identically placed. Preserve the deep pink spiral eyes, burgundy tapered lash line and clear skin. Change only the small visible facial features to express: [insert the expression below] Use subtle anime acting. Keep the mouth within the source center and scale. No extra marks, facial dots, background decor, typography, facial resizing, or shifted bangs. The bangs still cover the same areas. Use continuous opaque skin in the eye areas.
```

- `smug.png`。A quiet self-satisfied half-smile, just one tiny raised mouth corner, and relaxed slightly lowered upper eyelids. Warm amused confidence, almost neutral.
- `pout.png`。Mild sulking. Tiny closed puckered mouth in the original position; slightly puffed interior cheeks without changing the jaw line. Eyes stay pink, brows only subtly tense.
- `worried.png`。Quiet concern. Raise the inner ends of both brows naturally, keep the original eye openings nearly unchanged and make the small closed mouth dip gently at the corners. No tear.
- `determined.png`。Calm resolve. Lower the brows by a little at the inner corners; keep the eyes mostly open with a steady focused look. Small closed almost horizontal mouth. No yelling, no anger symbol.
- `flustered.png`。Briefly flustered while keeping both original magenta eyes open, a soft fleeting pale pink on the cheekbones, a tiny uneven parted mouth centered at the same point, and shy slightly lifted brows. Muted blush. No sweat mark or symbolic eyes.
- `scared.png`。Subtle apprehension. Slightly raise both eyebrows, open the lids a little while preserving original iris size, and give her a small rounded unsteady open mouth. No tears or visual symbols.
- `excited.png`。Quiet excitement with a tiny delighted smile, slightly more alert lids, and small reflections naturally painted into the existing magenta eyes. Preserve normal iris geometry. No literal stars, hearts or floating symbols.

## 轻开口型

内置 imagegen 编辑 `talk.png` 的原位小张嘴。采用稿为 `talk_soft.png`。

```text
Edit the supplied exact completed Kai chibi anime close-up. This is a talking animation in-between. Change only the tiny lips, shortening the VERTICAL opening to around half of the supplied small opening. Make an extremely small, subtly parted softly curved mouth and use the same burgundy line taper and muted warm pink interior. Keep the exact center, angle and horizontal width. Do not lower the mouth. Preserve both eyes, brows, entire cheeks, jawline, head tilt, all hair strands and edges, neckline, colors and the canvas crop exactly. No cheek dots, extra marks, teeth, tongue, symbols or text. Return the single completed matching crop.
```
