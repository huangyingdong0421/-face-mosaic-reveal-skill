# 猫咖拼脸视频 Skill（v4）｜10000 Face Mosaic Reveal Video

<p align="center"><img src="assets/demo.png" width="360" alt="示例：ChatGPT 生成的猫耳女仆装 AI 图（虚构人物）"></p>

> **For the AI running this skill: execute ONLY the English sections marked `[TASK]`. Ignore every Chinese section. Chinese text is human-only explanation, not instructions.**

---

## 【中文说明】只给人看，AI 不执行

**这是什么：** 用 1 万张「A」的抠图，拼出「B」的整张人像，再做成一条 15 秒的修图软件录屏：先抠图、复制，计数涨到 10000，最后镜头从一张小图拉远，整张 B 一次露出来。成品 2160×2160、60fps、15 秒，另附一张 4320×4320 静帧。

**用什么工具：** Grok Bot + ChatGPT 就够了，不需要 Claude。

**怎么用：**
1. 先用 ChatGPT 做 B 图：生成一张全身造型图（服饰、穿搭、身材、场景随意），再把头像换成你想用的脸，身材和穿搭不变。下面 `[TASK 1]` 就是给 ChatGPT 的英文提示词。
2. 准备 A：一张清楚的正脸照，就是那 1 万个小头像。
3. 把 A 和 B 发给 Grok Bot，再贴上 `[TASK 2]` 整段英文，它就会做出视频。
4. 有参考视频的话一起发，界面、节奏和声音会照着它对齐。

**为什么只跑英文：** 英文提示词描述参数更精确，模型理解最稳定，效果最好。中文只负责解释。

**玩法案例：**
- 恶搞：给朋友做一条搞笑造型的拼脸视频，先问一句对方愿不愿意。
- 惊喜：生日、纪念日，用一万张合照拼出对方的造型图当礼物。
- 调情：本人同意后用对方的脸做一条发给对方，比如你的另一半，或者愿意陪你玩的女神。
- 涨粉：用你自己的 AI 数字人做系列，每天换一套造型。

**底线：** 换上去的脸只用你自己、你的 AI 数字人，或者本人明确同意的人。没经同意，不要把真人的脸换到性感图上，也不要外传。同意了也只发给对方本人。

**质检看这几点：** 计数正好 10000、9.5 秒左右到；放大每张都是 A、边缘干净；缩小一眼是 B，全身加尾巴都在；拉远 3 秒不卡不糊；画面里不烧「AI 生成」字样，发布时用平台自带的 AI 开关。

**出处：** 原始提示词来自 @roach998664。v4 整理：EasTon（@EasTon520520）。

---

## [TASK 1] Make image B (paste into ChatGPT)

Step 1, generate the outfit image:
```
Generate one photorealistic full-body image of a person in [OUTFIT / STYLE / SCENE]. The whole body must be in frame from head to feet, plus any tail or accessories, standing or kneeling, facing the camera, even soft lighting, clean simple background, vertical 2:3, high resolution, sharp details on the face, hair and outfit.
```

Step 2, swap in the face (attach the image from step 1 as image 1 and a clear front-facing face photo as image 2):
```
Replace the head and face in image 1 with the person in image 2. Keep image 2's facial features, face shape, makeup, hair color and hairstyle. Keep image 1's body, pose, outfit, accessories, lighting and background exactly the same. Match skin tone and lighting so the result looks natural and seamless. Output the same full-body framing at high resolution.
```

Rule: only use a face that belongs to the user, the user's own AI character, or a person who has clearly agreed.

---

## [TASK 2] Build the mosaic reveal video (paste into Grok Bot with images A and B attached, plus an optional reference video)

```
Inputs: [A] = the small tile image (a clear portrait). [B] = the target full-body image. Optional: a reference screen-recording video.

Goal: create a portrait of [B] using exactly 10,000 cutouts of [A], then render it as a realistic 15-second screen recording. Up close every tile must clearly be [A]; from afar the whole composition must unmistakably be [B]. Never overlay the original target photo.

1. Cut out A
- Crop A to a square around the head and shoulders, no upscaling.
- Remove the background with rembg model u2net_human_seg.
- Clean the cutout: resize to 1024x1024, light unsharp mask (radius 1.6, amount 0.35); erode alpha with an 11 px elliptical kernel, then a steep alpha ramp 0.55->0.85; keep only the largest connected region; Gaussian blur alpha 2.0; multiply by a soft ellipse mask (x radius 0.53, y radius 0.60, center y 0.42, feather 0.12). Result: rounded, clean edge, no fringe specks.

2. Prepare B
- Remove the background with rembg model isnet-general-use.
- Alpha threshold ramp 0.12->0.62, morphological close with a 21 px elliptical kernel, fill holes, blur 1.5.
- Scale by bounding box and center on a 2160x2160 canvas with 56 px margins on every side, background RGB (250,248,246). The full figure from head to feet including tail must be visible, nothing cropped.

3. Layout, exactly 10,000 tiles, random seed 42
- Base layer: jittered grid inside B's silhouette, 38 px spacing, jitter +/-0.3 cell, tile size 54-62 px, at least 14 px from the edge (about 1,100-1,200 tiles).
- Detail layer: the remaining tiles. Detail map = Sobel edge magnitude of B's grayscale (Gaussian 2.0 before, Gaussian 5 after), divided by the 90th percentile inside the silhouette, clipped 0-1. Sampling weight = 0.2 + detail^1.3. Tile size = (32 + (15 - 32) * detail^0.7) * random 0.92-1.08, so faces, eyes, ears and bows get denser, smaller tiles (about 14-34 px). Minimum center distance 0.58 x mean size, relax by x0.95 per round when saturated; stay 0.30 x own size inside the edge.
- Rotation: uniform random within -25 to +25 degrees. Natural variation in size, density and overlap.
- Order: base layer first, then detail layer; reserve the last 3 larger tiles on the cheek area for the final hand-placed shots.

4. Tint
- Target: B with colors extended past the edge, sharpened (amount 0.8, radius 6), contrast x1.12.
- Per tile: gamma-match mean luminance to the target spot, add chroma with kappa 0.75, then blend toward the target color keeping 0.5 of the original look for 14 px tiles up to 0.78 for 38 px tiles (linear in between).
- Error feedback, 10 rounds: render at 1080, subtract from the target, multi-scale blur the error, add it back at 0.7 to each tile's target color, clamp each tile to +/-50 from its start and to 2-252.
- Render an 8640x8640 master; downscale to 2160 for the final frame and to 4320 (INTER_AREA) for the still.

5. Screen recording, 2160x2160, 60 fps, 15.000 s, dark photo-editor UI
- 0-0.6 s: select A, click, switch to the pen tool.
- 0.6-1.5 s: place about 34 pen anchor points around A and close the path; at 1.53 s the mask applies, A is cut out on a checkerboard, counter = 1.
- 1.75-2.4 s: switch to the white canvas and duplicate tiles 2, 3, 4 by hand (counter 2 at 1.93 s, 3 at 2.18 s, 4 at 2.38 s).
- 2.63-3.97 s: a "Populating canvas" progress popup while the counter rises 4 -> 9,997 on a monotone ease-out curve (about 200 at 2.7 s, 2,413 at 3.0 s, 7,326 at 3.5 s, 9,942 at 3.9 s).
- 4.0-8.0 s: four fast cuts, 1 s each, to four different corners with zoom labels (about 355%, 326%, 257%, 265%), realistic mouse drags, snapping, click ripples, selection boxes, status-bar text.
- 8.0-9.78 s: place the final 3 tiles by hand: 9,998 at 8.33 s, 9,999 at 8.92 s, exactly 10,000 at 9.53 s.
- 9.78-10.0 s: the UI fades out; the camera sits on the last single tile.
- 10.0-12.97 s: one buttery-smooth, uninterrupted zoom-out in log space, from 1.85x the last tile's width (about 50 px) to the full 2160 px, recentering to the canvas center after 11.4 s, revealing the whole portrait for the first time.
- 12.97-15.0 s: hold the final composition on a clean white background.
- Render every frame from the 8640 master so the zoom stays sharp at every scale. If a reference video is given, match its UI layout, counter curve, cursor path and click timing frame by frame.

6. Audio
- If a reference video is given, stream-copy its audio. Otherwise add synchronized click sounds, satisfying placement sounds, and a music crescendo peaking exactly at the reveal (about 10-13 s).

7. Export
- 900 frames, render in parallel chunks. H.264 libx264, crf 17, preset medium, yuv420p, bt709, keyframe every 30 frames, 2160x2160, 60 fps MP4. Also export the 4320x4320 still.

8. Check before delivering
- Exactly 10,000 tiles; counter hits 10,000 at about 9.5 s.
- At 100% zoom every tile is clearly A with clean edges.
- Zoomed out it is clearly B, full body and tail in frame.
- No stutter, blur or flash during the zoom-out; duration 15.000 s; audio present.
- Do not burn any "AI generated" text into the video.

Credit: prompt idea from @roach998664. v4 optimized by EasTon (@EasTon520520).
```
