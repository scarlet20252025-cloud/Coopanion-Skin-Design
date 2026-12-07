> 历史调用原文，含尝试过程。采用输入由当前构建脚本与 adopted-overrides.json 确定；新角色按仓库 START_HERE.md 开工。

# 凯伊站姿拆件的生图提示词

使用内置 imagegen 的编辑模式。输入目标保留原裁切坐标，生成成品后使用原部件的稳定地标配准。

## 右腿

输入 `../right-leg-edit-input.png`，来源是 132 × 270 的独立右腿原件。

> Edit this single isolated far/right-leg anime sprite in place. Use only this sprite to judge proportions, contour, angle and color. Restore the missing thin wedges along the picture-left sock contour just below the cyan sock rim, the tiny stepped cuts in the upper pink thigh edge, and the interrupted ink around the right shoe instep. Make these into fully painted solid areas where missing. Connect the adjacent visible contours and fill with the matching charcoal violet fabric and existing pink thigh tone. Correct the jagged alpha fringe and small loose specks around the shoe and outside the edge. Preserve its straight stance, original calf and thigh width, heel and toe positions, one cyan stripe, warm pale-pink blocks, highlights, thickness of loafers and smooth cel shading. Maintain precisely the size and placement in the crop. A single intact separate right leg on genuinely transparent background. No clothing/hair fragments or second leg.

> Minimal edit of one isolated right leg sprite. The ONLY correction is at the uppermost cut edge of the pink section above the charcoal sock. Replace the two small angular stair-step notches in that top edge with opaque matching pink cel shaded paint and a single smoothly flowing thin dark upper outline from the existing upper-left endpoint to upper-right endpoint. Make a solid filled silhouette all the way to that continuous line. The rest of the sprite is approved artwork, maintain all edge positions, dimensions and exact same angle, length, width, texture, colors and clearances on this canvas. Preserve the cyan stripe, socks, shoe geometry and original highlights. Keep transparent exterior. Do not increase thigh height beyond existing tips or introduce other areas or objects.

## 无袖外套

首轮以 `coat-repair-target.png` 为编辑目标，以 `../standing-arm-context.png` 为母版参照。保留现有衣片位置和轮廓，按母版恢复肩纹、深色口袋上挡片、白盖片、完整袋身、内缝和衣摆印记。精修以首轮独立衣片为目标，参考用户标记和母版。

> Surgical in-place edit of the first transparent two-panel coat sprite. Second image is a markup of the error, red is annotation only and never in output. Third image is the definitive character reference. Keep first crop, all positions, style and left large coat front exactly. The TWO pocket constructions must BOTH be fully drawn as independent complete coat details, including dark rectangle above flap, white outlined flap, long rounded complete bag and pale lavender seam, without arm/hand in front. The first coat sprite has too much cloth sticking out on the far RIGHT coat panel, along its outer screen-right sloping edge below the pointed lapel, precisely within the red marked area in input two. Remove the sleeve-like strip of fabric OUTSIDE the right pocket. Pull this part of the right outer silhouette inward towards the body (screen left) so it follows the diagonal near the right outline of the right pocket, leaving only a slim white fabric margin outside the pocket. The right panel remains narrower and at a different perspective from the near panel. Do not reproduce the extended shoulder wedge or right sleeve from the standing character. At the same time both pockets remain fully drawn within the panel outlines, don't clip or hide the far pocket: fit that pocket within its true narrow panel, keeping the complete edge and dark block at the same relative height. Maintain the existing thin trim, printed hem, rings, short stripe crossing the panel, pink lapels, white front border, pink liner and all established hem/neck positions. The only changed area is the excess on the far panel and any missing edge of the right pocket. Same crisp original linework, transparent exterior and opening between panels, no arms, extra material or red markup.

## 袖手和袖下底稿

> The first input is the exact standing anime art. The second is a cropped pair of sleeve + hand sprites of the same coat to edit. Keep the two separated arms, poses, handedness, the natural rounded upper overlap at each shoulder, white puffy sleeve volumes, cuffs, palms, contour and artwork proportions from image two. Correct the shoulder stripes to exactly match image one. The large charcoal shoulder block has a SINGLE narrow light stripe (one pale gray-white horizontal line crossing the shoulder at the same angle as the existing edge), directly below it a charcoal border band of matching width before the plain off-white fabric begins. The second thin bright line currently present right above the white fabric in the sprite is wrong; remove that second stripe and finish the charcoal band with one clean charcoal-to-off-white edge. Match the reference dark values and white stripe width, location, tilt, shading and line thickness. Preserve both full arm shapes and painted edges. No decorative logo, coat panels, pocket, lapel, background or other character pixels. Two isolated transparent sprites, same scale and placement as input two.

袖下底稿以 `no-coat-reference.png` 为目标，移除两只袖手。按照原来的线稿和色块补连被遮住的淡紫后发，保留同一位置和比例的马甲、领带、裙摆与前发。

## 用户标注后的衣片与袖根

- `coat-before-seam-edit.png` 是当前外套原位裁切。`coat-user-seam-reference.png` 是同坐标裁切的用户标注。沿红色外侧斜线建立近侧衣片轮廓，上端接到领襟背后，下端顺接原衣摆。红色涂实区表示深色挡片被遮住的部分，红色短线表示白盖片要接回的位置。按母版颜色补满挡片和盖片，并保留完整立体袋身。远侧衣片使用输入图的轮廓。
- 袖手以 `sleeves-stripes.png` 为编辑目标。用单一实色向内、向上延长条纹之上的深色袖根，生成能压在领襟下面的连续肩面。保留袖口、手和肩纹的位置，用这些原有细节配准新稿。运行时让完整袖根随袖转动，由前方领襟自然遮住。

## 右衣片边缘修正

以 `far-coat-trim-input.png` 为编辑目标。红圈内整条布边改为透明，红圈内侧线是新外缘，从白色领襟下接到狭长口袋的外侧。保持袋盖、袋身、内衬和衣摆结构。用未改的领襟和下摆对齐生图结果，再按已映射到母版的内侧线校正新轮廓。

## 马甲两侧接缝修复

图 1 是当时站姿运行层合成的同尺度胸口。图 2 是已认可母版的原位同裁框。内置 imagegen 的采用稿为 `vest-seam-donor.png`。

```text
Precise in-place illustration cleanup of Image 1, the currently assembled portrait's chest crop. Image 2 is the approved hand-drawn character master at the exact same display crop and defines which vest lines are intentional. Match Image 1's framing and its actual coat/sleeves placements precisely. Remove only the two extra thin near-vertical dark cut/stitch traces on the charcoal vest beside the left and right hot-pink lapel edges (Image 1), including the near-side trace from directly below the pale forelock through the side of the pocket and down to the upper edge of the pleated skirt. On viewer-right there is also a short doubled/pinched line just inside the pink lapel beside the upper charcoal vest. Replace those unwanted dark pixels with continuous charcoal vest fabric and the original coherent flat cel-shaded shading. Keep the true black front V/diagonal seams, original pocket rectangles and both circular buttons, the white collar, cyan tie, thin cyan skirt stripe, original pink lapel borders, foreground hair, shorts, socks, hands, sleeves, neckline, perspective, ink weights, and exact proportions. Do not redraw the outfit, crop, zoom, rotate, stylize, add markings, or remove outline around any actual garment edge. Return a single completely painted cropped scene.
```
