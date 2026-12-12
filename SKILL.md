---
name: nobeemas-xhs-fitting-pro
description: >-
  Pro branch (v1.6) of the Xiaohongshu female body-sculpting (体雕/体雕衣) multi-persona skill.
  Features four core pillars: (1) Dual Compliant Homepage-Group Soft-Hook Funneling (12 anti-dup
  variants across `sizing_chart` 主页群文件软尺自测与配码对照表自取 + `checkin_group` 细分痛点体态/围度轻打卡陪伴群,
  100% passing compliance.py with ZERO 进群/加群/免费领/私发/私信我/扣1 triggers), (2) Price Anchors &
  Multi-Tier Value Comparisons in the **post copy** for XHS shopping-guide readers (百元通码 vs
  两三百单件/千元档套装 vs 3980/6980线下溢价), (3) Strong Paragraph Rhythm & Visual Break Symbols
  (4–6 short airy paragraphs + 💰/▪️/👉/💡/📌/｜/——) audited automatically, and (4) Strictly Text-Free
  Clean Cover Photos via render_single_shot.py (--style clean, ZERO text, ZERO price numbers, ZERO
  overlays on images). Retains strict neck-down sculpted-figure 5D real-person home try-on photography
  (via Codex CLI with mandatory --ref garment reference), mandatory CLEAVAGE-ONLY HORIZONTAL MOTION BLUR
  (pelvic triangle untouched), strict v1.3 copywriting desensitization guard, 3 account personas
  (量体师/设计师/身材老师) across 30 desensitized topics, and xhs-all-in-one publishing.
  Use whenever the user asks for Pro 体雕文案, 量体师/设计师/身材老师多账号随机文案, 价格锚点对比攻略,
  主页群文件配码表/轻打卡群合规软引流, 纯净无字真人实拍图加乳沟区运动模糊, or invoking the pro-skill branch.
---

# 女性体雕多账号随机顾问 Pro Skill v1.6（`pro-skill` 分支 · 双轨合规主页群引流 · 正文价格锚点对比 · 纯净无字实拍封面）

本 Skill 为 `nobeemas-xhs-fitting-skill` 仓库的 **`pro-skill` 女性体雕多账号随机内容分支**（已同步挂载为本地全局 Skill `nobeemas-xhs-fitting-pro`）。

---

## 核心铁律（v1.6 升级重点）

0. **双轨合规主页群软钩子引流（12 条防重变体，100 分通过 `compliance.py`，0 限流风险）**：
   - **轨道 A（`sizing_chart` · 主页群文件「软尺自测 & 配码对照表」自取）**：适配 `量体师`/`设计师`，承接高意向准备下单怕选错码的姐妹，配套资料已归档至 [resources/home-measuring-and-sizing-chart.md](./resources/home-measuring-and-sizing-chart.md)（可直接导出长图/PDF 上传到小红书主页自带群聊的群文件）；
   - **轨道 B（`checkin_group` · 「细分痛点」轻打卡陪伴群）**：适配 `身材老师` 及久坐/产后/旗袍修身裙场景，避开泛减肥流量、精准承接「14 天久坐不含胸 / 21 天产后围度记录 / 30 天穿旗袍修身裙线条管理」轻打卡陪伴群，配套群公告/记录卡/打卡剧本已归档至 [resources/painpoint-posture-checkin-playbook.md](./resources/painpoint-posture-checkin-playbook.md)；
   - `suggest` 按人设与维度自动路由（也支持 `--hook-type sizing_chart | checkin_group | none` 或 `--no-soft-hook` 手动指定）；
   - **绝对引流红线**：正文结尾只能使用站内自然软表达（如「主页交流群文件自取」「主页体态轻打卡交流群」），**严禁改写成 `进群`、`加群`、`免费领`、`免费送`、`私发`、`私信我`、`扣1`、`评论区留`、`点赞`、`收藏`、`微信`**。

1. **价格锚点 + 多档价位对比（贴合小红书用户“做高性价比攻略”心智）**：
   - 小红书读者普遍带着做攻略、算性价比的心态刷内容；v1.5 将主题池扩展至 **3 大账号定位 × 30 脱敏主题**，且约 85% 抽签默认强化**多档价位锚点对比**：
     - **几十元–99 元通码**：易刺皮肤、一坐卷边变形，买两三条吃灰反而浪费钱；
     - **单件 200–400 元 / 三件套千元档（800–1200 元）**：高弹透气网孔 + 平缝防卷剪裁 + 精准配码，日常穿得住、高性价比稳妥区间；
     - **线下门店 / 美容院 3980–6980 元甚至上万**：差价主要花在房租、提成与营销溢价，非高预算没必要盲冲；
   - 坚持理性丰俭由人，不贩卖焦虑、不用广告法极限词（禁“最划算/最高性价比”，用“高性价比/实打实省心”）。
2. **强段落感 + 符号断句（防大段文字压迫感，`audit` 自动检测）**：
   - 正文（200–340 字，硬上限 400 字）必须拆分为 **4–6 个呼吸感短段**，每段之间空行隔开（单段建议 25–75 字，严禁 120+ 字一整坨文字墙）；
   - 善用克制清晰的断句视觉符号（`💰` / `▪️` / `👉` / `💡` / `📌` / `✔️` / `⚠️` / `①②③` / `｜` / `——`），让读者 3 秒扫完重点不累眼。
3. **纯净无字实拍封面（严禁图片上出现任何文字或价格标签，`audit` 硬拦截）**：
   - 所有生图与发帖成品封面统一保持 **100% 纯净无字**（`--style clean`），严禁在图片上叠加任何文字、价格数字、标签、卡片、贴纸或水印（价格锚点与价位对比仅写在标题和正文中，绝不印在图片上）；
   - `render_single_shot.py` 已禁用一切封面叠字功能，仅负责 3:4 裁切缩放、仅乳沟区水平运动模糊与轻微自然手机颗粒；`history_and_preflight.py audit` 会自动硬拦截任何非空 `overlay_text` 或非 `clean` 的 `overlay_style`。
4. **双主力生图模式（纯净无字 + 仅乳沟区水平运动模糊，三角区完全不模糊）**：
   - **模式 A（`real_person_tryon` · 默认）**：严格脖子以下无头无脸构图（锁骨线至大腿中下段）+ 纤细高腰臀比好身材 5 维居家试穿实拍，配单图仅乳沟区运动模糊（`length=41, feather=20`）；
   - **模式 B（`before_after_split` · 新增高互动左右对比实拍）**：50%/50% 左右同框穿戴前后对镜掀衣对比（同一位 112–134 斤日常微胖/产后真实女性 + 同一扇门/衣柜直线背景 + 同一部手机遮脸 + 同一件日常掀起的衬衫/开衫；左图自然放松小腹 vs 右图穿上 `resources/ref_*.jpg` 同款体雕腰夹流畅收腰，画面零文字/零标签/零畸变），自动配**双图精准仅乳沟区运动模糊**（`--pose-preset mirror_phone_lifted_shirt_split`，`length=31, feather=14`，腰夹排扣与三角区 100% 清晰）；
   - 支持 `--visual-mode auto` 在模式 A 与模式 B 之间按历史台账自动防重轮换；如需 0 露肤备用图，仍可通过 `--visual-mode mannequin_atelier | wardrobe_flatlay | full_outerwear_ootd | fabric_macro_flatlay` 随时切换。
5. **文案反「易引发不当联想」硬拦截 + 零风控红线（完整沿用 v1.3/v1.4）**：
   - 严禁出现高危身体/肉感词：**`大胸`、`丰满`、`乳沟`、`副乳`、`软肉`、`肉肉`、`赘肉`、`厚肉`、`空杯`、`压胸`、`跑杯`、`胸底盘`、`胸部`、`卡裆`、`大腿根`、`压扁臀`、`臀线`、`拨肉`**，以及高危话题 **`#大胸显瘦`、`#副乳`**；
   - 100% 女性受众，严禁伪装买家演故事、严禁品牌名/城市名/西服词/医疗词（含“脂肪”）/极限词/导流词/“无滤镜实拍”入文，不生成评论区或私信话术。

---

## 端到端 5 步执行流

### 第 1 步：按账号定位随机抽签（人设 × 30 脱敏主题 × 正文价格锚点 × 双轨合规软钩子 × 纯净无字真人 5 维实拍）
```bash
python scripts/history_and_preflight.py suggest
python scripts/history_and_preflight.py suggest --persona measurer --hook-type sizing_chart
python scripts/history_and_preflight.py suggest --persona body_coach --hook-type checkin_group
python scripts/history_and_preflight.py suggest --persona designer
# 生成左右同框穿戴前后对镜掀衣对比图（或用 --visual-mode auto 双模式轮换）
python scripts/history_and_preflight.py suggest --visual-mode before_after_split
python scripts/history_and_preflight.py suggest --visual-mode auto
```

### 第 2 步：按脱敏 + 价格锚点 + 强段落感 + 合规软钩子规范写 240–360 字攻略 + 自动化预检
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

# B. 或一键批量生成新实拍底图（自动附带参考图 + 仅乳沟运动模糊入库，全程纯净无字）
python scripts/image_library.py generate --count 2
python scripts/image_library.py generate --count 2 --visual-mode before_after_split

# C. 或从现有真人图库抽取
python scripts/image_library.py pick --real-person-only --mark-used
```

### 第 4 步：单图纯净无字封面成品渲染（严禁叠字；若底图尚未模糊则加 `--cleavage-motion-blur`）
```bash
# 1. 对已模糊的图库底图（如 lib_009）直接输出纯净无字 3:4 封面成品
python scripts/render_single_shot.py \
  --image image_library/photos/lib_009_black_corset_3pc_fitting_room_warm.jpg \
  --style clean \
  --out ./output/note_single.jpg

# 2. 对未模糊的 Codex 原图一键完成「仅乳沟运动模糊 + 纯净无字封面成品」
python scripts/render_single_shot.py \
  --image ./output/raw_codex.png \
  --style clean \
  --cleavage-motion-blur \
  --pose-preset relaxed_hand_on_hip \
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
  --overlay-style clean \
  --title "6980体雕是智商税吗？设计师算笔成本账" \
  --body-len 278 \
  --note-id <external_note_id>
```

---

## 目录索引
- [resources/home-measuring-and-sizing-chart.md](./resources/home-measuring-and-sizing-chart.md) — 可直接上传至小红书主页群文件的《居家软尺自测 & 精准配码对照表》
- [resources/painpoint-posture-checkin-playbook.md](./resources/painpoint-posture-checkin-playbook.md) — 细分痛点轻打卡陪伴群运营手册（久坐 14 天 / 产后 21 天 / 旗袍修身裙 30 天 + 主页三件套 + 群公告模板）
- [references/pro-selection-matrix.md](./references/pro-selection-matrix.md) — v1.6 正文价格锚点对比矩阵 × 强段落感断句规范 × 反敏感替换词表 × 3 账号 × 30 主题
- [references/image-prompts.md](./references/image-prompts.md) — 脖子以下好身材 5 维实拍 + 仅乳沟区运动模糊 + 纯净无字出图规范
- [scripts/history_and_preflight.py](./scripts/history_and_preflight.py) — Pro v1.6 多账号随机抽签 + 双轨合规主页群软钩子 + 无字封面/反敏感硬预检 + 台账记录
- [scripts/render_single_shot.py](./scripts/render_single_shot.py) — 3:4 纯净无字单图封面成品引擎（内置 `--cleavage-motion-blur`，强制 `--style clean` 零文字）
- [scripts/image_library.py](./scripts/image_library.py) & [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) — 真人 5 维底图库管理器（生图零文字 + 自动加仅乳沟水平运动模糊）
