# 凯伊眩晕表情重画 · 2026-12-07

使用内置 image_gen 编辑模型；无程序绘制五官。两个原位完整头稿分别生成，记录如下。

## 站姿

图 1：`neutral-current.png`，当前采用站姿图集的第 0 格，含用户手修发缘；图 2：`../../art-source/master.png`，仅作全身造型与笔触参考。输出原件：`dizzy-generated.png`。

```text
Use case: precise-object-edit. Asset: one production anime-chibi dizziness expression portrait for the existing Kai Coopanion character.
Image 1 is the ONLY edit target: the approved current neutral head portrait, including the user's corrected fringe edges. Image 2 is the full-body master for identity and original flat cel-shaded brushwork only. Follow Image 1 for clean skin (no dots under the eye).
Repaint ONLY the expression inside the existing visible face. Make a clear, cute, dazed anime dizziness expression: replace BOTH original pink irises and their highlights with clean, light ivory eye interiors and small elegant dark burgundy spiral pupils, each with about two loose turns. Keep the near eye wider and far eye smaller in the SAME original three-quarter perspective; the spirals must sit naturally within the original eye openings, never enlarged round circles on the cheeks. Soften the upper lashes into one coherent slightly drooping eyelid contour per eye, without duplicate lashes or old pink iris fragments. Give the brows a very slight unsteady concerned lift, keeping them in the original brow region. Paint a tiny gently wavering, slightly parted mouth centered at the original mouth position, small and understated; no teeth, no tongue, no huge O mouth. Very faint natural blush is acceptable, no face marks.
Lock the exact jaw and cheek contour, head size, eye spacing, original eye-corner positions, nose, chin, hairline, every foreground fringe strand, headband, bow, halo, collar, neck, tie, highlights, palette and line weight. Do not change hairstyle, pose or head angle. The foreground fringe continues to cover the eye corners correctly. Repaint all of the old eye area with continuous original facial skin where needed: no holes, patches, seams or duplicated brows. Preserve the completely opaque visible face and use genuine transparency only outside the original silhouette. No floating stars, symbols, sweat, text or guides; the engine already supplies dizziness effects. Return ONE complete finished head portrait in the SAME crop and relative placement as Image 1 (700 x 704 source canvas), with the whole original head and collar included.
```

## 坐姿

图 1：`seated-neutral-current.png`，当前采用坐姿图集第 0 格；图 2：`dizzy-adopted-standing.png`，仅定义同款眩晕表情。输出原件：`seated-dizzy-generated.png`。

```text
Edit Image 1 in place: it is the approved seated Kai head sprite on a 930 x 720 canvas. Image 2 shows ONLY the new approved direction for her dizziness expression. Paint that same gentle dazed expression into Image 1, matching its own original smaller seated eye sizes, exact eye corner positions, face contour and three-quarter perspective. Both pink irises become pale ivory eye interiors with small thin dark burgundy spiral pupils, near spiral larger than the far one, about two loose turns; upper lashes form one coherent slightly drooping contour per eye; brows get one small concerned inward lift; mouth becomes one tiny softly wavering pink parted mouth at the existing mouth position. Preserve every strand of hair, halo, bow, headband, collar, neck, tie, original cel shading, clean linework, framing and exact scale from Image 1. The forehead bangs retain all their original shapes and properly cover the eye corners. Keep facial skin completely painted and smooth, no leftover original brows, no pink iris residue, no duplicate eyelid lines, no dots or moles, no transparency in the face, no seams or opaque patches. Do not transfer Image 2's head size or standing neck/collar. No stars or effects (these are animated by the runtime), no text. Return one complete finished seated-head sprite in the same original 930 x 720 composition as Image 1, transparent outside the original silhouette.
```

## 装配

固定配准在 `registration.json`，只装配第 8 格，使用各姿势自身完整生成稿。保留其余格、原有透明轮廓及用户发缘修正。站坐采用稿分别为 `dizzy-adopted-standing.png`、`dizzy-adopted-seated.png`。重建末尾执行 `work/build_dizzy_redo.py`。首次从站姿向坐姿迁移表情差分产生眉线白边，已撤下；采用坐姿原位生图稿直接装配，未将该失败迁移作为生产步骤。

