# 3:4 高定视觉生图提示词库（0 露肤 · 100% 小红书过审）

小红书内衣类目审核最容易卡死在**真人内衣露肤/胸部特写/低俗擦边**。本提示词库统一采用 **Quiet Luxury（静奢暖白 + 香槟金）** 视觉语言，完全避开敏感部位裸露，同时拉满「四位数院线私定」的高净值信任感。

- **画幅比例**：统一 `3:4` 竖图（`1080 × 1440` 或 `1200 × 1600`）
- **色调体系**：暖象牙白 `#F9F6F1`、香槟金 `#B08D57`、深咖炭墨 `#2C2520`、自然晨光窗影
- **通用负向提示词（Negative Prompt）**：
  `nudity, bare chest, exposed bra on body, lingerie model, cleavage, sexy pose, suggestive, plastic skin, overly saturated neon, cluttered background, blurry text, watermark, logo, low quality, harsh flash, cheap e-commerce banner`

---

## Prompt 1：封面静物大片 — 高定量体工具箱与进口面料色卡（实测主推）

适用场景：**首图封面纯净底图**（配合 `scripts/render_carousel.py` 自动叠加热区标题与城市条）。

```text
45-degree editorial lifestyle photograph of a luxury bespoke women's atelier fitting kit on a warm cream travertine surface bathed in soft morning window sunlight. An open structured champagne-beige leather stylist trunk neatly displaying folded ivory French Chantilly lace fabric swatches, champagne silk satin samples, a soft beige cloth tailoring measuring tape with brushed gold tips, a minimalist blank cream measurement portfolio with a sleek brass pen, and subtle white botanical accents. Ultra-clean quiet-luxury Xiaohongshu aesthetic, warm ivory and champagne gold color palette, crisp natural daylight shadows, shot on 50mm lens, photorealistic, completely tasteful, no explicit lingerie shapes, NO text, NO watermarks. --ar 3:4
```

---

## Prompt 2：信任背书人像 — 同城女性资深量体师上门形象

适用场景：**打消客户“上门的是男是女、安不安全、专不专业”的第一戒备**，适合作为内页第 2 张或 Vlog 封面。

```text
Natural, refined editorial portrait of a poised, friendly 30-year-old Chinese female bespoke wardrobe fitting consultant standing in a sunlit upscale modern apartment living room with sheer white curtains. Wearing a crisp tailored cream-ivory blazer over a white silk blouse, neat low bun hairstyle, warm trustworthy smile, holding a sleek beige leather client portfolio and a soft cloth tailoring measuring tape neatly draped over her hand. Clean professional private-stylist vibe, serene home interior background, warm natural daylight, 50mm photography, authentic skin texture, quiet-luxury Xiaohongshu aesthetic, NO text, NO watermarks. --ar 3:4
```

---

## Prompt 3：穿衣轮廓实测 — 全穿衣修身针织衫挺拔质感

适用场景：**安全展示调整型内衣“收副乳、不显壮、穿修身衣平滑挺拔”的核心利益点**（100% 全穿衣，零审核风险）。

```text
Tasteful quiet-luxury Xiaohongshu lifestyle photograph of an elegant 32-year-old Chinese woman standing near a sunlit floor-to-ceiling window in a serene minimalist home, wearing a smoothly tailored champagne-beige long-sleeve fine-gauge knit top and high-waisted ivory trousers. Fully clothed, graceful upright posture, smooth refined shoulder and waist silhouette showing effortless comfort and elegance, warm natural morning light casting soft shadows, soft neutral beige and ivory tones, photorealistic magazine editorial look, 50mm lens, NO text, NO watermarks. --ar 3:4
```

---

## Prompt 4：专业干货封面 — 人台模型与多维测量档案卡

适用场景：**科普型高收藏笔记**（如《为什么普通只量 2 个数，专业定制要量 12 项数据？》）。

```text
Minimalist overhead and 3/4 editorial studio shot of a refined linen-wrapped female tailoring dress form torso (neutral beige fabric mannequin, fully non-explicit couture atelier style) beside a wooden atelier table with a soft cream cloth measuring tape, neatly stacked fine lace fabric swatches, a blank ivory measurement form card, and a brass fountain pen. Bright diffused natural daylight, Parisian haute couture workshop mood, warm ivory and sand tones, clean composition with generous negative space at top and bottom for typography, photorealistic, NO text, NO watermarks. --ar 3:4
```

---

## 实拍物料补充建议（零生图成本且转化率更高）

如果团队有线下女量体师，建议用手机自然光实拍以下 4 类素材穿插使用：
1. **出发前开箱照**：女量体师着白衬衫/西装整理工具箱、独立密封样衣袋与消毒喷雾；
2. **外穿紧身针织衫/白 T 轮廓图**：穿普通内衣（侧边易鼓包）vs 穿定制版型（全穿外衣，仅展示肩背与衣身平滑度）；
3. **进口蕾丝/高弹网孔面料微距图**：自然光下展示走线、加宽侧比与透气网孔回弹细节；
4. **脱敏客户反馈**：打码隐藏头像/微信号/价格数字后的真实穿着舒适度聊天反馈截图。
