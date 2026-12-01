---
name: nobeemas-xhs-fitting-pro
description: >-
  Pro branch (v1.2) of the Xiaohongshu female body-sculpting (体雕/体雕衣) multi-persona skill.
  Generates high-variety, anti-template-clone, brand-free, anti-fake-buyer guides across 3 distinct
  account personas — 量体师 (measurer), 设计师 (designer), and 身材老师 (body_coach) — drawing randomly
  from a wide 24-topic female innerwear & body-sculpting pool (not limited to 背夹款 vs 腰夹款: covers
  分码配比, 软尺自测, 平角裤防卷边, 文胸侧比与空杯排查, 无骨走线与六角网孔, 连体 vs 分体,
  旗袍/真丝/针织防透印, 穿戴松紧误区与拨调手法, 洗护保型, 产后温和恢复, 久坐/带娃, 弹性预算,
  and 背夹/腰夹) with 5 randomized writing formats, Codex 5D photo library, and xhs-all-in-one publishing.
  Use whenever the user asks for Pro 体雕文案, 量体师/设计师/身材老师多账号随机文案, 按体型/围度/面料/工艺/预算/场景/穿戴习惯写体雕笔记,
  or invoking the pro-skill branch.
---

# 女性体雕多账号随机顾问 Pro Skill v1.2（`pro-skill` 分支 · 3 大定位 · 24 主题宽随机池）

本 Skill 为 `nobeemas-xhs-fitting-skill` 仓库的 **`pro-skill` 女性体雕多账号随机内容分支**（独立挂载为 `nobeemas-xhs-fitting-pro` 与 `main` 分支共存）。

---

## 核心铁律（v1.2 升级重点）

1. **3 大独立账号定位（`--persona`），口吻与选题彻底区隔**：
   - **`measurer`（量体师）**：软尺数据感，专攻腰臀差分码、居家自测围度、胸底盘/空杯跑杯排查、腰长选连体/分体、腿围配高腰平角裤等；
   - **`designer`（设计师）**：打版与面料工艺视角，专攻内衬走线防刺人、裤脚/腰头防卷剪裁、六角网孔透气度、文胸侧比/U型背力学、真丝/旗袍防透印、洗护保型与价位成本拆解；
   - **`body_coach`（身材老师）**：温和陪伴视角，专攻“越紧穿越久越管用”误区纠偏、穿戴拨调顺序、久坐办公8小时、全职妈妈带娃舒适穿法、产后温和恢复与春夏防吃灰。
2. **彻底放开「仅限背夹款 vs 腰夹款」限制，24 主题宽池高随机**：
   - 背夹款/腰夹款仅作为随机池中的部分主题，不再强制每篇必写；
   - 每次 `suggest` 自动在 **3 账号定位 × 24 细分主题 × 5 种文章版式 × 5 种侧重锚点 × 5 维动态图** 间按账号独立防重抽签（默认含 25% 跨池主题融合，可用 `--strict-persona-pool` 严格锁定单人设 8 题）。
3. **100% 聚焦女性受众 + 弹性经济预算观**：
   - 严禁西服/西装类目；场景聚焦旗袍、修身针织裙、真丝衬衫、礼服、职场久坐、居家带娃与日常聚餐；
   - 谈及预算坚持真诚专业观：**线条修饰效果和价格没有直接关系，按自己的经济条件丰俭由人**——条件一般选几百块剪裁合身的款一样能穿，条件宽裕选更亲肤柔软、透气不刺人的好面料；
   - **严禁每篇复读固定数字价位模板或千篇一律的 `1️⃣2️⃣3️⃣` 结构！**
4. **零风控红线 + 单张无硬广图**：
   - 严禁伪装买家演故事、严禁品牌名/城市名/西服词/医疗词（含“脂肪”）/极限词/导流词/“无滤镜实拍”入文，不生成评论区或私信话术；
   - 每篇仅配 **1 张 `1080×1440`（3:4）居家单图**（默认 `clean` 纯无字，取自 `image_library/` 或 Codex 5 维重绘）。

---

## 端到端 5 步执行流

### 第 1 步：按账号定位随机抽签（人设 × 宽主题 × 版式 × 锚点 × 5 维图）
```bash
# 全自动轮换账号定位 + 24 主题随机抽签
python scripts/history_and_preflight.py suggest

# 指定账号定位：measurer (量体师) | designer (设计师) | body_coach (身材老师)
python scripts/history_and_preflight.py suggest --persona measurer
python scripts/history_and_preflight.py suggest --persona designer
python scripts/history_and_preflight.py suggest --persona body_coach

# 可选：指定维度 (--dimension) 或指定具体主题 (--topic) 或严格锁定单人设题池 (--strict-persona-pool)
python scripts/history_and_preflight.py suggest --persona designer --dimension by_fabric --strict-persona-pool
```

### 第 2 步：按抽中的 `persona` + `topic_angle` + `writing_format` 写 200–340 字干货 + 预检
1. 读取 [女性体雕多账号随机内容矩阵 Pro v1.2](./references/pro-selection-matrix.md)，按抽中人设口吻与随机版式现写，写入 `draft.json`。
2. 运行自动化预检（校验女性体雕专业相关性、禁西服/品牌/医疗/极限/导流、防伪装买家、100 分合规、单图与实时话题；已放开 v1.1 强制背夹/腰夹硬门槛）：
```bash
python scripts/history_and_preflight.py audit --draft output/draft.json --check-topics
```

### 第 3 步：取图或用 Codex 重绘全新 3:4 居家单图
```bash
python scripts/image_library.py pick --mark-used
# 或扩充图片库
python scripts/image_library.py generate --count 3
```

### 第 4 步：单图轻后期（默认 `clean` 纯无字）
```bash
python scripts/render_single_shot.py --image ./image_library/photos/lib_002_champagne_3pc_bedroom_mirror_selfie.jpg --style clean --out ./output/run1/note_single.jpg
```

### 第 5 步：通过本地 `xhs-all-in-one` 全国直发并登记台账
```bash
python scripts/history_and_preflight.py record \
  --persona measurer \
  --topic-id m_pear_split_sizing \
  --pro-dimension by_sizing_fit \
  --writing-format direct_verdict \
  --anchor-focus service_only \
  --garment-style black_corset_3pc \
  --model-archetype curvy_busty_35 \
  --realshot-scene walkin_closet_wood \
  --photo-style iphone_raw_daylight \
  --pose-angle three_quarter_side_waist \
  --overlay-style clean \
  --title "量体师提醒：腰臀差大的姐妹别硬穿通码" \
  --body-len 324 \
  --note-id <external_note_id>
```

---

## 目录索引
- [references/pro-selection-matrix.md](./references/pro-selection-matrix.md) — 3 大账号定位 × 24 主题宽随机池 × 10 维度 × 5 种随机版式指南
- [references/image-prompts.md](./references/image-prompts.md) — 五维动态单图生图规范与 Codex 执行指南
- [scripts/history_and_preflight.py](./scripts/history_and_preflight.py) — Pro v1.2 多账号随机抽签 + 自动化合规预检 + 台账记录
- [scripts/image_library.py](./scripts/image_library.py) & [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) — Codex 批量重绘与 5 维图片库管理器
- [examples/demo-v12-measurer-pear-sizing.json](./examples/demo-v12-measurer-pear-sizing.json) — v1.2 范例（量体师 · 梨形腰臀差分码 · 大白话段体）
- [examples/demo-v12-designer-fabric-seams.json](./examples/demo-v12-designer-fabric-seams.json) — v1.2 范例（设计师 · 卷边与走线拆解 · 3条要点体）
- [examples/demo-v12-body-coach-wear-myths.json](./examples/demo-v12-body-coach-wear-myths.json) — v1.2 范例（身材老师 · 松紧与拨调误区 · 问答辟谣体）
- [examples/demo-pro-dress-scene.json](./examples/demo-pro-dress-scene.json) / [demo-pro-budget-choice.json](./examples/demo-pro-budget-choice.json) / [demo-pro-housewife.json](./examples/demo-pro-housewife.json) — v1.1 背夹/腰夹主题范例（仍完全兼容）
