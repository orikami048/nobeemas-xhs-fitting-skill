---
name: nobeemas-xhs-fitting-pro
description: >-
  Pro branch (v1.4) of the Xiaohongshu female body-sculpting (体雕/体雕衣) multi-persona skill.
  Combines 5D real-person Chinese female home try-on photography (via Codex CLI) with mandatory
  CLEAVAGE-ONLY LIGHT MOTION BLUR (pelvic triangle untouched) + strict v1.3 copywriting
  desensitization guard (blocks 大胸/软肉/副乳/空杯/压胸/卡裆/大腿根/拨肉 & risky tags).
  Supports 3 distinct account personas — 量体师 (measurer), 设计师 (designer), and 身材老师 (body_coach) —
  drawing randomly from 24 desensitized topics across 5 writing formats, flexible budget philosophy,
  and xhs-all-in-one publishing.
  Use whenever the user asks for Pro 体雕文案, 量体师/设计师/身材老师多账号随机文案, 真人实拍图加乳沟区运动模糊,
  or invoking the pro-skill branch.
---

# 女性体雕多账号随机顾问 Pro Skill v1.4（`pro-skill` 分支 · 真人 5 维实拍 · 仅乳沟区轻量运动模糊 · 文案脱敏）

本 Skill 为 `nobeemas-xhs-fitting-skill` 仓库的 **`pro-skill` 女性体雕多账号随机内容分支**（已同步挂载为本地全局 Skill `nobeemas-xhs-fitting-pro`）。

---

## 核心铁律（v1.4 升级重点）

1. **生图主力回归「真人 5 维居家试穿实拍」+ 严格脖子以下构图 + 好身材比例 + 仅乳沟区轻量运动模糊**：
   - 默认模式 `real_person_tryon`：调用本地 Codex CLI 按 5 维变量（6 类纤细紧致高腰臀比好身材中国女性 × 6 种居家场景 × 5 种自然手机光 × 5 种严格脖子以下无头无脸站姿 × 4 套参考款式）生成全新 3:4 真人实拍图；
   - **硬性构图规范（绝不露脖子以上）**：所有真人试穿图统一从**颈根/锁骨线以下至大腿中下段/膝上**裁切构图，画面严禁出现头、脸、下巴、下颌线、嘴唇、颈部以上区域、头发/马尾或举手机遮脸；模特统一为直角肩锁骨、纤细手臂、小蛮腰与流畅沙漏腰臀比的好身材；
   - **仅对乳沟区做水平运动模糊（三角区完全不模糊）**：`render_single_shot.py --cleavage-motion-blur --pose-preset <pose>`（`length=41, angle=5°, gaussian=4.5, feather=20, alpha=252`）；使用 `image_library.py generate` 入库时默认**自动完成**仅乳沟区运动模糊；
   - 如个别帖需 0 露肤备用图，仍可通过 `--visual-mode mannequin_atelier | wardrobe_flatlay | full_outerwear_ootd | fabric_macro_flatlay` 随时切换。
2. **文案反「易引发不当联想」硬拦截（完整沿用 v1.3 脱敏规则）**：
   - 严禁出现高危身体/肉感词：**`大胸`、`丰满`、`乳沟`、`副乳`、`软肉`、`肉肉`、`赘肉`、`厚肉`、`空杯`、`压胸`、`跑杯`、`胸底盘`、`胸部`、`卡裆`、`大腿根`、`压扁臀`、`臀线`、`拨肉`**，以及高危话题 **`#大胸显瘦`、`#副乳`**；
   - 统一改用服装工程/体态安全词（如：`上身偏厚实`、`腋下侧边线条`、`后背轮廓`、`上身承托移位`、`下围贴合度`、`下摆上滑`、`裤口紧绷`、`整理贴合`）。
3. **3 大独立账号定位 × 24 脱敏主题宽随机池**：
   - `measurer`（量体师）/ `designer`（设计师）/ `body_coach`（身材老师）各自拥有 8 大脱敏主题（不再局限于背夹款 vs 腰夹款），按账号独立防重轮换 5 种随机版式与 5 种侧重锚点。
4. **100% 女性受众 + 弹性经济观 + 零风控红线**：
   - 严禁伪装买家演故事、严禁品牌名/城市名/西服词/医疗词（含“脂肪”）/极限词/导流词/“无滤镜实拍”入文，不生成评论区或私信话术；
   - 效果与价格无直接关系，按经济条件丰俭由人。

---

## 端到端 5 步执行流

### 第 1 步：按账号定位随机抽签（人设 × 24 脱敏主题 × 版式 × 真人 5 维实拍提示词）
```bash
python scripts/history_and_preflight.py suggest
python scripts/history_and_preflight.py suggest --persona measurer
python scripts/history_and_preflight.py suggest --persona designer
python scripts/history_and_preflight.py suggest --persona body_coach
```

### 第 2 步：按脱敏规范写 200–340 字干货 + 自动化预检
```bash
python scripts/history_and_preflight.py audit --draft output/draft.json --check-topics
```

### 第 3 步：带服装参考图（`resources/ref_*.jpg`）用 Codex 生成全新真人图，或从图库取图
```bash
# A. 单张生图（必须通过 --ref 传入 suggest 返回的 resources/ref_*.jpg 服装参考图，自动以 codex exec -i 附带参考）
python scripts/generate_via_codex.py \
  --ref resources/ref_realshot_champagne.jpg \
  --prompt "<suggest 输出的 ready_image_prompt>" \
  --out ./output/raw_codex.png

# B. 或一键批量生成新 5 维真人实拍图（自动读取 resources/ref_*.jpg 参考图 + 自动完成仅乳沟轻量运动模糊入库）
python scripts/image_library.py generate --count 2

# C. 或从现有真人图库抽取
python scripts/image_library.py pick --real-person-only --mark-used
```

### 第 4 步：单图轻后期（对未模糊的真人原图加 `--cleavage-motion-blur`）
```bash
# 按抽中的 pose_angle 预设一键仅乳沟区轻量运动模糊（三角区 100% 清晰不处理）
python scripts/render_single_shot.py \
  --image ./output/raw_codex.png \
  --style clean \
  --cleavage-motion-blur \
  --pose-preset relaxed_hand_on_hip \
  --out ./output/note_single.jpg

# 若已通过 image_library.py generate 自动模糊过，或使用自定义精准乳沟坐标：
python scripts/render_single_shot.py \
  --image image_library/photos/lib_004_black_teal_flatlay_set_fitting_room_warm.jpg \
  --style clean \
  --cleavage-motion-blur \
  --cleavage-box 0.58,0.20,0.71,0.30 \
  --out ./output/note_single.jpg
```

### 第 5 步：通过本地 `xhs-all-in-one` 全国直发并登记台账
```bash
python scripts/history_and_preflight.py record \
  --persona designer \
  --topic-id d_anti_roll_seams \
  --visual-mode real_person_tryon \
  --cleavage-motion-blur \
  --pro-dimension by_fabric \
  --writing-format checklist_3tips \
  --anchor-focus comfort_and_budget \
  --garment-style black_teal_flatlay_set \
  --model-archetype office_lady_29 \
  --realshot-scene fitting_room_warm \
  --photo-style soft_overcast_pastel \
  --pose-angle angled_waist_check \
  --overlay-style clean \
  --title "设计师拆解：内搭总卷边刺皮肤，看这3处" \
  --body-len 294 \
  --note-id <external_note_id>
```

---

## 目录索引
- [references/pro-selection-matrix.md](./references/pro-selection-matrix.md) — v1.4 文案反敏感替换词表 × 3 账号定位 × 24 脱敏主题 × 5 版式
- [references/image-prompts.md](./references/image-prompts.md) — v1.4 真人 5 维实拍规范 + 仅乳沟区轻量运动模糊参数表
- [scripts/history_and_preflight.py](./scripts/history_and_preflight.py) — Pro v1.4 多账号随机抽签 + 反敏感硬预检 + 台账记录
- [scripts/render_single_shot.py](./scripts/render_single_shot.py) — 3:4 单图后期处理器（内置 `--cleavage-motion-blur` 与 `--pose-preset` 仅乳沟轻量运动模糊）
- [scripts/image_library.py](./scripts/image_library.py) & [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) — 真人 5 维图库管理器（生图自动加仅乳沟轻量运动模糊）
