---
name: nobeemas-xhs-fitting-pro
description: >-
  Pro branch (v1.3) of the Xiaohongshu female body-sculpting (体雕/体雕衣) multi-persona skill with
  dual anti-sensitivity protection (desensitized copy guard + 0-skin safe visuals & cleavage-only
  light motion blur). Supports 3 distinct account personas — 量体师 (measurer), 设计师 (designer),
  and 身材老师 (body_coach) — drawing randomly from 24 desensitized female body-sculpting & innerwear
  topics across 5 writing formats, 4 safe visual modes (mannequin atelier, wardrobe flatlay, full
  outerwear OOTD, fabric macro), flexible budget philosophy, and xhs-all-in-one publishing.
  Use whenever the user asks for Pro 体雕文案, 量体师/设计师/身材老师多账号随机文案, 小红书防敏感脱敏体雕文案,
  乳沟区运动模糊处理, or invoking the pro-skill branch.
---

# 女性体雕多账号随机顾问 Pro Skill v1.3（`pro-skill` 分支 · 文案脱敏 · 0 露肤安全图 + 乳沟区轻量运动模糊）

本 Skill 为 `nobeemas-xhs-fitting-skill` 仓库的 **`pro-skill` 女性体雕多账号防敏感随机内容分支**（独立挂载为 `nobeemas-xhs-fitting-pro` 与 `main` 分支共存）。

---

## 核心铁律（v1.3 双重防敏感升级）

1. **文案反「易引发不当联想」硬拦截（v1.3 新增）**：
   - 严禁出现高危身体/肉感词：**`大胸`、`丰满`、`乳沟`、`副乳`、`软肉`、`肉肉`、`赘肉`、`厚肉`、`空杯`、`压胸`、`跑杯`、`胸底盘`、`胸部`、`卡裆`、`大腿根`、`压扁臀`、`臀线`、`拨肉`**，以及高危话题 **`#大胸显瘦`、`#副乳`**；
   - 统一改用服装工程/体态安全词（如：`上身偏厚实`、`腋下侧边线条`、`后背轮廓`、`上身承托移位`、`下围贴合度`、`下摆上滑`、`裤口紧绷`、`整理贴合`）。
2. **图片双重防敏感机制（v1.3 新增）**：
   - **优先 4 大 0 露肤安全模式**：`mannequin_atelier`（亚麻打版人台）、`wardrobe_flatlay`（衣橱木衣架+叠放内搭）、`full_outerwear_ootd`（真人完整遮盖外衣中全景）、`fabric_macro_flatlay`（平铺面料微距）；
   - **复用旧试穿图必走乳沟区轻量运动模糊**：若使用旧图库实拍/试穿图，必须调用 `scripts/render_single_shot.py --cleavage-motion-blur` **仅对乳沟区叠加轻量水平运动模糊（`length=27, angle=5°, feather=18`），下腹三角区保持清晰不处理**。
3. **3 大独立账号定位 × 24 脱敏主题宽随机池**：
   - `measurer`（量体师）/ `designer`（设计师）/ `body_coach`（身材老师）各自拥有 8 大脱敏主题（不再局限于背夹款 vs 腰夹款），按账号独立防重轮换 5 种随机版式与 5 种侧重锚点。
4. **100% 女性受众 + 弹性经济观 + 零风控红线**：
   - 严禁伪装买家演故事、严禁品牌名/城市名/西服词/医疗词（含“脂肪”）/极限词/导流词/“无滤镜实拍”入文，不生成评论区或私信话术；
   - 效果与价格无直接关系，按经济条件丰俭由人（条件一般几百块合身款一样能穿，预算宽裕选更亲肤透气的好面料）。

---

## 端到端 5 步执行流

### 第 1 步：按账号定位随机抽签（人设 × 24 脱敏主题 × 版式 × 安全视觉模式）
```bash
python scripts/history_and_preflight.py suggest
python scripts/history_and_preflight.py suggest --persona measurer
python scripts/history_and_preflight.py suggest --persona designer --visual-mode mannequin_atelier
python scripts/history_and_preflight.py suggest --persona body_coach --visual-mode full_outerwear_ootd
```

### 第 2 步：按脱敏规范写 200–340 字干货 + 自动化预检
```bash
python scripts/history_and_preflight.py audit --draft output/draft.json --check-topics
```

### 第 3 步：取安全图库图片或用 Codex 生成全新 0 露肤 3:4 单图
```bash
# 优先从图库抽取 v1.3 安全 0 露肤图
python scripts/image_library.py pick --safe-only --mark-used

# 或按安全视觉模式扩充图库
python scripts/image_library.py generate --count 2 --visual-mode mannequin_atelier
python scripts/image_library.py generate --count 1 --visual-mode full_outerwear_ootd
```

### 第 4 步：单图轻后期（安全图直接 `clean`；旧试穿图加 `--cleavage-motion-blur`）
```bash
# A. 安全 0 露肤图 / 完整外衣图直接输出
python scripts/render_single_shot.py --image image_library/photos/lib_006_mannequin_atelier_atelier_wood_studio.jpg --style clean --out ./output/note_single.jpg

# B. 若复用旧试穿图：仅乳沟区轻量水平运动模糊（三角区不处理）
python scripts/render_single_shot.py \
  --image image_library/photos/lib_002_champagne_3pc_bedroom_mirror_selfie.jpg \
  --style clean --cleavage-motion-blur --cleavage-box 0.43,0.19,0.60,0.29 \
  --out ./output/note_single.jpg
```

### 第 5 步：通过本地 `xhs-all-in-one` 全国直发并登记台账
```bash
python scripts/history_and_preflight.py record \
  --persona designer \
  --topic-id d_anti_roll_seams \
  --visual-mode mannequin_atelier \
  --pro-dimension by_fabric \
  --writing-format checklist_3tips \
  --anchor-focus comfort_and_budget \
  --garment-style black_teal_flatlay_set \
  --model-archetype none_no_human \
  --realshot-scene atelier_wood_studio \
  --photo-style soft_overcast_pastel \
  --pose-angle mannequin_34_back \
  --overlay-style clean \
  --title "设计师拆解：内搭总卷边刺皮肤，看这3处" \
  --body-len 294 \
  --note-id <external_note_id>
```

---

## 目录索引
- [references/pro-selection-matrix.md](./references/pro-selection-matrix.md) — v1.3 文案反敏感替换词表 × 3 账号定位 × 24 脱敏主题 × 5 版式
- [references/image-prompts.md](./references/image-prompts.md) — v1.3 四大 0 露肤安全视觉模式 + 乳沟区轻量运动模糊规范
- [scripts/history_and_preflight.py](./scripts/history_and_preflight.py) — Pro v1.3 多账号随机抽签 + 反敏感硬预检 + 台账记录
- [scripts/render_single_shot.py](./scripts/render_single_shot.py) — 3:4 单图后期处理器（内置 `--cleavage-motion-blur` 仅乳沟轻量运动模糊）
- [scripts/image_library.py](./scripts/image_library.py) & [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) — 安全图库管理器（`--safe-only`）与 Codex 原生生图桥
