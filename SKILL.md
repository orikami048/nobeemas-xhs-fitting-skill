---
name: nobeemas-xhs-fitting-pro
description: >-
  Pro branch (v1.1) of the Xiaohongshu female body-sculpting (体雕/体雕衣) advisor skill.
  Generates high-variety, anti-template-clone, brand-free, anti-fake-buyer strong-recommendation
  guides comparing ONLY the 2 core styles — 背夹款 vs 腰夹款 — across 6 female-focused decision
  dimensions (体型、面料舒适度、弹性经济预算、女性高频穿搭如旗袍/针织裙/礼服、久坐上班族、全职家庭主妇)
  with 5 randomized writing formats, flexible budget philosophy ("效果与价格无绝对关系，按经济条件来"),
  Codex 5D photo library, and xhs-all-in-one publishing.
  Use whenever the user asks for Pro 体雕选款推荐, 背夹款还是腰夹款, 按体型/面料/经济条件/旗袍针织裙/久坐/全职主妇怎么选体雕,
  or invoking the pro-skill branch.
---

# 体雕专业选款顾问 Pro Skill v1.1（`pro-skill` 分支 · 5 种随机版式 · 弹性预算观）

本 Skill 为 `nobeemas-xhs-fitting-skill` 仓库的 **`pro-skill` 女性体雕专业选款分支**（独立挂载为 `nobeemas-xhs-fitting-pro` 与 `main` 分支共存）。

---

## 核心铁律（v1.1 升级重点）

1. **目标客户 100% 聚焦女性（已彻底删除西服/西装类目）**：
   - 使用场景全面聚焦女性高频穿着：**旗袍、修身针织裙、真丝衬衫、缎面礼服、日常通勤连衣裙、周末聚餐吃席**。
2. **仅聚焦 2 大核心款式（强推荐清晰落脚）**：
   - **① 背夹款**：高后背加宽包覆 + 收副乳 + 肩背挺拔承托，外穿旗袍/修身裙/针织衫平整无断层；
   - **② 腰夹款**：聚焦腰腹稳收 + 解放肩臂 + 穿脱上厕所极灵活，适合久坐防顶胃、带娃做家务、聚餐吃席。
3. **文字高度随机化，绝不每篇套同一版型**：
   - 每次 `suggest` 自动在 **5 种完全不同的文章结构**（`direct_verdict` 大白话段体 / `qa_myth_buster` 问答辟谣体 / `two_column_decision` 两栏对号入座 / `advisor_notes` 顾问随笔 / `checklist_3tips` 精炼要点）与 **5 种侧重锚点** 间随机轮换；
   - **严禁每篇都机械复读“单件两三百、三件套一千左右”或千篇一律的 `1️⃣2️⃣3️⃣` 模板！**
4. **弹性经济预算观（丰俭由人，不卡死价位）**：
   - 聊到预算时传达真诚可信的专业观：**效果跟价格没有直接关系，关键看版型合不合身、穿得舒不舒服、能不能坚持穿得久**；
   - **按自己的经济条件来**：经济条件一般买个几百块钱的合身款一样可以穿；经济条件宽裕就选面料更亲肤柔软、透气不刺人的高舒适款。
5. **零风控红线 + 单张无硬广图**：
   - 严禁伪装买家演故事、严禁品牌名/城市名/西服词/医疗词/极限词/导流词/“无滤镜实拍”入文；
   - 每篇仅配 **1 张 `1080×1440`（3:4）居家单图**（默认 `clean` 纯无字，取自 `image_library/` 或 Codex 5 维重绘）。

---

## 端到端 5 步执行流

### 第 1 步：随机抽取 Pro 维度 + 文章版式 + 侧重锚点 + 5 维提示词
```bash
# 全 6 维 × 5 版式自动防重随机抽签
python scripts/history_and_preflight.py suggest

# 或指定维度：by_body_type | by_fabric | by_budget | by_scene | by_occupation_sitting | by_housewife
python scripts/history_and_preflight.py suggest --dimension by_budget
```

### 第 2 步：严格按抽中的 `writing_format` 与 `anchor_focus` 写 200–340 字干货 + 预检
1. 读取 [体雕专业选款顾问矩阵 Pro v1.1](./references/pro-selection-matrix.md)，按抽中的随机版式现写（避免版型重合），写入 `draft.json`。
2. 运行自动化预检（校验含背夹/腰夹、禁西服/西装、防伪装买家、100 分合规、单图与实时话题）：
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
  --pro-dimension by_budget \
  --writing-format qa_myth_buster \
  --anchor-focus budget_flexible \
  --garment-style champagne_3pc \
  --model-archetype postpartum_mom_32 \
  --realshot-scene bedroom_mirror_selfie \
  --photo-style warm_home_evening \
  --pose-angle relaxed_hand_on_hip \
  --overlay-style clean \
  --title "体雕越贵越有效吗？按经济条件选款大实话" \
  --body-len 285 \
  --note-id <external_note_id>
```

---

## 目录索引
- [references/pro-selection-matrix.md](./references/pro-selection-matrix.md) — 2 大款式 × 6 大女性维度 × 5 种随机版式防重叠指南
- [references/image-prompts.md](./references/image-prompts.md) — 五维动态单图生图规范与 Codex 执行指南
- [scripts/history_and_preflight.py](./scripts/history_and_preflight.py) — Pro v1.1 维度/版式/锚点随机抽签 + 硬预检
- [scripts/image_library.py](./scripts/image_library.py) & [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) — Codex 批量重绘与 5 维图片库管理器
- [examples/demo-pro-dress-scene.json](./examples/demo-pro-dress-scene.json) — 范例 1（对号入座分流版式）：穿旗袍和修身裙怎么选体雕
- [examples/demo-pro-budget-choice.json](./examples/demo-pro-budget-choice.json) — 范例 2（问答辟谣版式）：按经济条件理性选体雕
- [examples/demo-pro-housewife.json](./examples/demo-pro-housewife.json) — 范例 3（大白话段体版式）：全职家庭主妇带娃怎么选体雕
