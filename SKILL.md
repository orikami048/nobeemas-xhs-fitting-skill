---
name: nobeemas-xhs-fitting
description: >-
  Generate unique, non-repetitive, 100%-compliant Xiaohongshu (Little Red Book) notes
  with eye-catching free in-home trial titles ("免费上门试用/试穿 + 美容院同款 + 璐比玛斯定制款"),
  fresh per-run 3:4 quiet-luxury AI image prompts and multi-theme carousel cards,
  Juguang local lead-gen keywords, and free in-home fitting screening scripts for
  nobeemas (璐比玛斯) beauty-salon-grade bespoke adjustment lingerie across core Chinese
  cities (杭州、宁波、深圳、佛山、成都、厦门、青岛、长沙).
  Use this skill whenever the user asks to create or publish XHS promo notes,
  generate fresh 3:4 fitting visuals/cards, localize city-specific posts,
  deduplicate/audit underwear ad compliance, or publish via local xhs-all-in-one.
---

# 免费上门试用｜美容院同款璐比玛斯小红书防重运营 Skill (v2.1)

将高客单调整型内衣（**高端美容院同款 · nobeemas 璐比玛斯私人定制线**）的**「完全免费上门试用/试穿 · 女性资深量体师 1对1 量体 · 不用办美容院大卡」**业务，转化为**每次调用都不重样（吸睛新标题 + 新文案 + 新 AI 配图 + 新配色版式）**的小红书 100 分绿灯图文笔记，并一键联动本地 `xhs-all-in-one` 平台带城市定位直发与线上验真。

---

## 核心业务铁律（每次执行必读）

1. **核心价值反差（强转化钩子）**：
   - 突出**「高端美容院同款 · 璐比玛斯定制款」**的工艺与版型层级，同时直击高净值女性最大顾虑——**「不用去美容院被强推办几万块大卡」**，在家即可享受**同城女性资深量体师完全免费上门试用与 1对1 量体试穿（明码标价、不强推不办卡、可只试不买）**。
2. **吸睛标题铁律（≤ 20 字硬限制，绝不写平淡通知体）**：
   - 标题必须自带强点击钩子，优先组合**「免费上门试用 / 免费上门试穿」+「璐比玛斯定制款」+「美容院同款」+「{城市}」+「别办大卡」**等高吸引词（严禁写成“某市开放测量服务”类无情绪公告）；
   - 注意用**`免费上门试用`**/**`免费上门试穿`**替代会触发审核扣分的`免费送`/`免费领`；正文清晰交代「港系院线私人定制线（与线上几十上百通码款工艺不同）」，提前消化比价疑虑。
3. **每次调用「文字不重样 + 图片不重样」（防平台查重限流）**：
   - **禁止直接复用上一篇的文案骨架或静态旧底图**；
   - 每次必须先运行查重抽签脚本读取本地已发布历史，避开近期已用的「视角人设 / 痛点切口 / AI 图风 / 卡片配色 / 标题句式」；
   - 每次必须先现写一版**全新的 0 露肤 3:4 英文生图提示词**，调用 Antigravity 内置 **`image-generator`** 生成全新底图（封面 + 可选实景内页），再叠加换肤后的动态图文卡。
4. **零露肤 + 100 分双重合规红线**：
   - **画面**：严禁真人只穿内衣特写胸部/副乳前后对比；一律采用**高定量体工具箱静物、干练职业装女量体师实景、全穿衣修身针织衫/衬衫/旗袍轮廓、高定人台与排版干货卡**。
   - **文案**：同时满足小红书官方审核与本地 `D:\projects\xhs-all-in-one\backend\app\core\compliance.py` 100 分绿灯：
     - 严禁医疗/美容院疗程词（脂肪流体力学、移动脂肪、锁脂、丰胸、根治下垂、治疗/矫正驼背、医美、疗程、通乳腺）；
     - 严禁极限词（最、第一、顶级、绝对、完美、彻底、100%）；
     - 严禁诱导互动与站外导流（**尤其注意 `私信我`、`评论区留`、`评论区扣1`、`免费送/领`、`点赞/收藏`、`微信/vx`、`加我` 都会触发本地审计高危扣 25 分**）。
5. **免费上门防空跑筛客**：
   - 正文自然透出**「千元级至套装定制档位 + 含后期体型变化调码维护」**，并配合私信「问区域 + 问痛点 + 温和透价」四步筛客后再排线派单。

---

## 端到端 6 步标准执行流

### 第 1 步：查重与多维抽签（生成前强制执行）
运行 [scripts/history_and_preflight.py](./scripts/history_and_preflight.py)，自动扫描本机 `D:\projects\xhs-all-in-one\data\spider_xhs.db` 最近发布记录与本 Skill 的 `history/published_log.jsonl`，拿到本次**不撞车的组合建议**（新视角 × 新痛点 × 新 AI 图风 × 新图卡配色 × 新图组结构）：
```bash
python scripts/history_and_preflight.py suggest --city 佛山
```

### 第 2 步：创作全新去 AI 味文案 + 双重合规/话题预检
1. 读取 [文案模板矩阵与合规词库](./references/copywriting-templates.md)，严格按第 1 步抽签结果现写**全新**标题、正文与 6–7 个标签（融入当地商圈、气候与生活细节，严禁套话与复读旧句）。
2. 将稿件写入临时 JSON（如 `output/<run_id>/draft.json`），运行自动化预检脚本，验证：
   - 标题严格 ≤ 20 字；
   - 正文 + `#[话题]#` 实际传输长度严格 ≤ 1000 字；
   - 本地 `compliance.py` 审计 `score == 100, danger == 0` 且内衣/美容院扩展禁词 0 命中；
   - 与近期已发笔记标题/正文不撞车；
   - 联网核验每个话题标签都能命中真实小红书话题（`--check-topics`）。
```bash
python scripts/history_and_preflight.py audit --draft output/draft.json --check-topics
```

### 第 3 步：动态现写生图提示词 + 生成全新 3:4 高清图
1. 读取 [动态 3:4 高定视觉生图提示词矩阵](./references/image-prompts.md)，按本次抽签的 `image_scene`（如 `atelier_kit` / `female_stylist` / `clothed_silhouette` / `couture_mannequin`）结合本次城市气候与主题，**现写 1–2 段全新英文 3:4 提示词**（必须含 0 露肤、NO text、NO watermarks 及通用负向约束）。
2. 调用 Antigravity 内置 **`image-generator`** 生成全新 3:4 竖版图片（推荐生成 **1 张封面底图 + 1 张内页实景图**，例如封面用高定静物/女量体师，第 2 张用全穿衣修身针织轮廓，彻底告别固定旧图）。
   *(注：仅在完全离线无生图能力时，才使用 `resources/cover_base_kit.jpg` 应急兜底。)*

### 第 4 步：换肤合成动态 3:4 图文卡（`1080×1440`）
1. 准备本次专属的卡片文案 JSON（自定义每张卡的标题、步骤/问答/对比文案，不再千篇一律），运行 [scripts/render_carousel.py](./scripts/render_carousel.py)：
   - 支持 **4 套静奢皮肤轮换**：`ivory_gold`（香槟暖白）、`french_mocha`（法式奶咖）、`rose_taupe`（莫兰迪藕灰）、`pearl_noir`（珍珠黑金）；
   - 支持 **3 种图组混排**：
     - `3card`：新 AI 叠字封面 + 透明流程卡 + 避坑对比卡
     - `hybrid_photo`：新 AI 叠字封面 + **第 2 张全新 AI 实景图（轻标题框）** + 定制干货/避坑卡（**最推荐，真实感最高**）
     - `editorial_qa`：新 AI 叠字封面 + 美容院同款避坑问答卡 + 同城预约流程卡
```bash
# 示例：用新生成的 AI 封面 + 新生成的全穿衣轮廓图 + 莫兰迪藕灰皮肤 + 自定义卡片文案
python scripts/render_carousel.py \
  --city 杭州 \
  --theme rose_taupe \
  --layout hybrid_photo \
  --base-image ./output/run1/ai_cover.png \
  --second-image ./output/run1/ai_silhouette.png \
  --card-config ./output/run1/cards.json \
  --out-dir ./output/run1/slides
```
2. 验收输出目录下 3 张 `1080×1440` 图片清晰、居中、无乱码裁切。

### 第 5 步：联动本地 `xhs-all-in-one` 带城市定位发布与验真
1. **本地平台入口**：`D:\projects\xhs-all-in-one\start_xhs.bat`（自动检查并启动 `127.0.0.1:8000` 后端与 `127.0.0.1:5173` 前端，发布中心：`http://127.0.0.1:5173/platforms/xhs/publish`）。
2. 复制最终 3 张图片至 `D:\projects\xhs-all-in-one\backend\app\storage\media\<unique_name>.png`。
3. 核验 `platform_accounts` 活跃 Creator 账号有效，并用 `api.get_location_info(city)` 确认城市 POI 非空。
4. 调用 `create_direct_publish_job(..., auto_publish=True, location=city)` 同步入库并 API 秒发（默认测款可先私密 `is_private=True`，用户要求看效果/公开则设为 `is_private=False`）；若遇 `HTTP 461` 切前端「🚀 MCP 防封环境全自动发布」人工过一次滑块/扫码即可恢复 API 秒发。
5. 发布后调用 `api.get_posted_notes_page()` 核验 `external_note_id`、`tab_status=1`（已过审）与 `permission_code`。

### 第 6 步：登记防重台账 + 承接投流与私信
1. 发布成功后，立即将本次组合记录进防重台账，确保下一篇自动避开：
```bash
python scripts/history_and_preflight.py record \
  --city 佛山 \
  --persona kos_fitter \
  --pain salon_no_card \
  --image-scene female_stylist \
  --theme french_mocha \
  --layout hybrid_photo \
  --title "璐比玛斯定制款！佛山美容院同款免费上门试" \
  --note-id 6b0a7e20000000002a02813c \
  --prompt-summary "sunlit Foshan apartment female fitting stylist in cream blazer"
```
2. 聚光投流与私信防空跑按 [8 城聚光投流与私信防空跑 SOP](./references/juguang-and-dm-playbook.md) 执行。

---

## 目录索引
- [references/copywriting-templates.md](./references/copywriting-templates.md) — 4 视角文案引擎 + 6 套含「璐比玛斯定制款/美容院同款」吸睛标题公式 + 8 城本地化表 + 双重合规词表
- [references/image-prompts.md](./references/image-prompts.md) — 每次不重样的 4 维动态 3:4 生图提示词生成器规范（0 露肤）
- [references/juguang-and-dm-playbook.md](./references/juguang-and-dm-playbook.md) — 8 城排线、聚光含「美容院同款内衣」四层搜索词矩阵与防空跑私信话术
- [scripts/history_and_preflight.py](./scripts/history_and_preflight.py) — 本地发布历史查重、防撞车抽签、100 分合规预检、真实话题检查与发帖台账工具
- [scripts/render_carousel.py](./scripts/render_carousel.py) — 多皮肤（4 套配色）、多版式（纯图卡/AI 实景混排/避坑问答）、JSON 自定义文案的 1080×1440 图文卡生成器
- [examples/demo-foshan-salon-note.json](./examples/demo-foshan-salon-note.json) — 实测公开过审（`6b0a7e20000000002a02813c`）的佛山「美容院同款 · 璐比玛斯定制款」完整范例
- [examples/demo-8cities-note.json](./examples/demo-8cities-note.json) — 实测过审的 8 城通发版完整范例
