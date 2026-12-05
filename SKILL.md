---
name: nobeemas-xhs-fitting-pro
description: >-
  Pro branch (v1.5) of the Xiaohongshu female body-sculpting (体雕/体雕衣) multi-persona skill.
  Upgrades Pro v1.4 with three high-CTR conversion pillars: (1) Price Anchors & Multi-Tier Value
  Comparisons for XHS shopping-guide readers (百元通码 vs 两三百单件/千元档套装 vs 3980/6980线下溢价),
  (2) Strong Paragraph Rhythm & Visual Break Symbols (4–6 short airy paragraphs + 💰/▪️/👉/💡/📌/｜/——)
  audited automatically to prevent reading fatigue, and (3) Randomized Casual & Price-Anchor Cover Text
  Overlays (e.g. "6980是智商税吗？") via render_single_shot.py (casual_note / price_hook_card / xhs_outline).
  Retains strict neck-down sculpted-figure 5D real-person home try-on photography (via Codex CLI with
  mandatory --ref garment reference), mandatory CLEAVAGE-ONLY HORIZONTAL MOTION BLUR (pelvic triangle untouched),
  strict v1.3 copywriting desensitization guard, 3 account personas (量体师/设计师/身材老师) across 30 desensitized
  topics, and xhs-all-in-one publishing.
  Use whenever the user asks for Pro 体雕文案, 量体师/设计师/身材老师多账号随机文案, 价格锚点对比攻略,
  封面加随机价格锚点随笔文字, 真人实拍图加乳沟区运动模糊, or invoking the pro-skill branch.
---

# 女性体雕多账号随机顾问 Pro Skill v1.5（`pro-skill` 分支 · 价格锚点对比 · 强段落感断句 · 封面随笔文字 · 脖子以下好身材实拍）

本 Skill 为 `nobeemas-xhs-fitting-skill` 仓库的 **`pro-skill` 女性体雕多账号随机内容分支**（已同步挂载为本地全局 Skill `nobeemas-xhs-fitting-pro`）。

---

## 核心铁律（v1.5 升级重点）

1. **价格锚点 + 多档价位对比（贴合小红书用户“做高性价比攻略”心智）**：
   - 小红书读者普遍带着做攻略、算性价比的心态刷内容；v1.5 将主题池扩展至 **3 大账号定位 × 30 脱敏主题**，且约 85% 抽签默认强化**多档价位锚点对比**：
     - **几十元–99 元通码**：易刺皮肤、一坐卷边变形，买两三条吃灰反而浪费钱；
     - **单件 200–400 元 / 三件套千元档（800–1200 元）**：高弹透气网孔 + 平缝防卷剪裁 + 精准配码，日常穿得住、高性价比稳妥区间；
     - **线下门店 / 美容院 3980–6980 元甚至上万**：差价主要花在房租、提成与营销溢价，非高预算没必要盲冲；
   - 坚持理性丰俭由人，不贩卖焦虑、不用广告法极限词（禁“最划算/最高性价比”，用“高性价比/实打实省心”）。
2. **强段落感 + 符号断句（防大段文字压迫感，`audit` 自动检测）**：
   - 正文（200–340 字，硬上限 400 字）必须拆分为 **4–6 个呼吸感短段**，每段之间空行隔开（单段建议 25–75 字，严禁 120+ 字一整坨文字墙）；
   - 善用克制清晰的断句视觉符号（`💰` / `▪️` / `👉` / `💡` / `📌` / `✔️` / `⚠️` / `①②③` / `｜` / `——`），让读者 3 秒扫完重点不累眼。
3. **封面图加随机随笔 / 价格锚点文字（提升点击率与观看率）**：
   - 图库底图（`image_library/photos/lib_*.jpg`）保持无字复用，发帖前通过 `render_single_shot.py` 默认叠加一句随机随笔感/价格锚点短文案（如 **`6980是智商税吗？`**、**`3980和几百块差在哪？`**、**`300和3000差在哪？`**）；
   - 新增小红书原生 **`casual_note`**（微倾暖调随笔便签）与 **`price_hook_card`**（磨砂价格锚点提问卡，自动高亮数字），默认落在下三分之一安全区（`--position lower`），不遮挡锁骨与腰臀曲线；支持 `--random-overlay` 一键随机，或 `--style clean` 切回无字图。
4. **生图主力：严格脖子以下构图 + 好身材比例 + 仅乳沟区水平运动模糊**：
   - 默认模式 `real_person_tryon`：调用本地 Codex CLI（必须附带 `resources/ref_*.jpg` 参考图）按 5 维变量（6 类纤细紧致高腰臀比好身材中国女性 × 6 种居家场景 × 5 种自然手机光 × 5 种严格脖子以下无头无脸站姿 × 4 套参考款式）生成全新 3:4 真人实拍图；
   - **硬性构图规范（绝不露脖子以上）**：所有真人试穿图统一从**颈根/锁骨线以下至大腿中下段/膝上**裁切构图，画面严禁出现头、脸、下巴、下颌线、嘴唇、颈部以上区域、头发/马尾或举手机遮脸；
   - **仅对乳沟区做水平运动模糊（三角区完全不模糊）**：`render_single_shot.py --cleavage-motion-blur --pose-preset <pose>`（`length=41, angle=5°, gaussian=4.5, feather=20, alpha=252`）；使用 `image_library.py generate` 入库时默认**自动完成**仅乳沟区运动模糊；
   - 如个别帖需 0 露肤备用图，仍可通过 `--visual-mode mannequin_atelier | wardrobe_flatlay | full_outerwear_ootd | fabric_macro_flatlay` 随时切换。
5. **文案反「易引发不当联想」硬拦截 + 零风控红线（完整沿用 v1.3/v1.4）**：
   - 严禁出现高危身体/肉感词：**`大胸`、`丰满`、`乳沟`、`副乳`、`软肉`、`肉肉`、`赘肉`、`厚肉`、`空杯`、`压胸`、`跑杯`、`胸底盘`、`胸部`、`卡裆`、`大腿根`、`压扁臀`、`臀线`、`拨肉`**，以及高危话题 **`#大胸显瘦`、`#副乳`**；
   - 100% 女性受众，严禁伪装买家演故事、严禁品牌名/城市名/西服词/医疗词（含“脂肪”）/极限词/导流词/“无滤镜实拍”入文，不生成评论区或私信话术。

---

## 端到端 5 步执行流

### 第 1 步：按账号定位随机抽签（人设 × 30 脱敏主题 × 价格锚点 × 段落版式 × 封面随笔文案 × 真人 5 维实拍）
```bash
python scripts/history_and_preflight.py suggest
python scripts/history_and_preflight.py suggest --persona measurer
python scripts/history_and_preflight.py suggest --persona designer
python scripts/history_and_preflight.py suggest --persona body_coach
```

### 第 2 步：按脱敏 + 价格锚点 + 强段落感规范写 200–340 字攻略 + 自动化预检
```bash
python scripts/history_and_preflight.py audit --draft output/draft.json --check-topics
```

### 第 3 步：带服装参考图（`resources/ref_*.jpg`）用 Codex 生成全新真人无字底图，或从图库取图
```bash
# A. 单张生图（必须通过 --ref 传入 suggest 返回的 resources/ref_*.jpg 服装参考图，自动以 codex exec -i 附带参考）
python scripts/generate_via_codex.py \
  --ref resources/ref_realshot_champagne.jpg \
  --prompt "<suggest 输出的 ready_image_prompt>" \
  --out ./output/raw_codex.png

# B. 或一键批量生成新 5 维真人实拍底图（自动读取 resources/ref_*.jpg + 脖子以下好身材 + 仅乳沟运动模糊入库，底图无字可复用）
python scripts/image_library.py generate --count 2

# C. 或从现有真人图库抽取
python scripts/image_library.py pick --real-person-only --mark-used
```

### 第 4 步：单图封面成品渲染（叠随机随笔/价格锚点文字；若底图尚未模糊则加 `--cleavage-motion-blur`）
```bash
# 1. 对已模糊的图库底图（如 lib_009）直接叠加价格锚点提问卡（推荐默认下安全区）
python scripts/render_single_shot.py \
  --image image_library/photos/lib_009_black_corset_3pc_fitting_room_warm.jpg \
  --style price_hook_card \
  --headline "6980是智商税吗？" \
  --subline "体雕价位拆解 · 做攻略必看" \
  --position lower \
  --out ./output/note_single.jpg

# 2. 对未模糊的 Codex 原图一键完成「仅乳沟运动模糊 + 随机随笔/价格锚点叠字」
python scripts/render_single_shot.py \
  --image ./output/raw_codex.png \
  --cleavage-motion-blur \
  --pose-preset relaxed_hand_on_hip \
  --random-overlay \
  --out ./output/note_single.jpg
```

### 第 5 步：通过本地 `xhs-all-in-one` 全国直发并登记台账
```bash
python scripts/history_and_preflight.py record \
  --persona designer \
  --topic-id d_6980_tax_breakdown \
  --visual-mode real_person_tryon \
  --cleavage-motion-blur \
  --pro-dimension by_budget \
  --writing-format price_tier_guide \
  --anchor-focus price_tier_compare \
  --garment-style black_corset_3pc \
  --model-archetype bridal_prep_28 \
  --realshot-scene fitting_room_warm \
  --photo-style warm_home_evening \
  --pose-angle relaxed_hand_on_hip \
  --overlay-style price_hook_card \
  --title "6980体雕是智商税吗？设计师算笔成本账" \
  --body-len 278 \
  --note-id <external_note_id>
```

---

## 目录索引
- [references/pro-selection-matrix.md](./references/pro-selection-matrix.md) — v1.5 价格锚点对比矩阵 × 强段落感断句规范 × 反敏感替换词表 × 3 账号 × 30 主题
- [references/image-prompts.md](./references/image-prompts.md) — v1.5 脖子以下好身材 5 维实拍 + 仅乳沟区运动模糊 + 封面随笔/价格锚点叠字规范
- [scripts/history_and_preflight.py](./scripts/history_and_preflight.py) — Pro v1.5 多账号随机抽签 + 价格锚点/段落感/反敏感硬预检 + 台账记录
- [scripts/render_single_shot.py](./scripts/render_single_shot.py) — 3:4 单图封面成品引擎（内置 `--cleavage-motion-blur` 与 `casual_note` / `price_hook_card` / `--random-overlay`）
- [scripts/image_library.py](./scripts/image_library.py) & [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) — 真人 5 维底图库管理器（生图自动加仅乳沟水平运动模糊）
