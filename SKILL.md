---
name: nobeemas-xhs-fitting-pro
description: >-
  Pro branch of the Xiaohongshu body-sculpting (体雕/体雕衣) advisor skill. Generates
  authoritative, brand-free, anti-fake-buyer compliant strong-recommendation guides comparing
  ONLY the 2 core body-sculpting styles — 背夹款 (back-support shaper) vs 腰夹款 (waist-cincher) —
  across 6 professional decision dimensions: (1) body type (体型), (2) fabric & non-itchy comfort (面料),
  (3) budget/economics (经济预算: 单件200-300 / 三件套1000左右), (4) wearing scenario (使用场景如经常穿西服),
  (5) occupation/sedentary office work (工作久坐族), and (6) full-time housewife/stay-at-home mom (全职家庭主妇),
  paired with 1-on-1 teacher guidance anchor, Codex 5D photo library, and xhs-all-in-one publishing.
  Use whenever the user asks for Pro 体雕选款推荐, 背夹款还是腰夹款, 穿西服/久坐/全职主妇/按体型/按面料/按预算怎么选体雕,
  or invoking the pro-skill branch.
---

# 体雕专业选款顾问 Pro Skill（`pro-skill` 分支 · 背夹款 vs 腰夹款 · 6 维强推荐）

本 Skill 为 `nobeemas-xhs-fitting-skill` 仓库的 **`pro-skill` 专业分支**（可独立挂载为 `nobeemas-xhs-fitting-pro` 与 `main` 分支共存）。

核心定位：**站在资深体雕选款顾问的坦荡专业视角**，聚焦体雕衣仅有的 **2 大核心款式（1. 背夹款 / 2. 腰夹款）**，从 **6 大专业决策维度**直接给出清晰、有说服力的**强推荐方案**，同时全面内置防「隐藏卖家/伪装买家」限流校验、三大核心锚点与 Codex 5 维图片库。

---

## 核心业务铁律（每次执行必读）

1. **款式严格收敛为 2 大核心款（所有推荐必须清晰落脚）**：
   - **① 背夹款**：高后背加宽包覆 + 收副乳 + 托肩背提气场，外穿修身衣/西服无断层；
   - **② 腰夹款**：聚焦腰腹收紧 + 解放双肩与手臂 + 穿脱与上厕所极灵活，适合久坐、带娃做家务或单件入门。
2. **6 大专业强推荐维度轮换（不靠演戏，靠专业决策建立强信任）**：
   - `by_body_type`：按**体型**选（苹果型/梨形/圆肩厚背/大胸副乳/产后）
   - `by_fabric`：按**面料**选（高弹透气六角网孔 / 亲肤不刺人内衬 / 防卷边回弹）
   - `by_budget`：按**经济预算**选（单件 200-300 元入门 vs 三件套 1000 左右一步到位）
   - `by_scene`：按**使用场景**选（如经常穿西服/职业套装/白衬衫/旗袍礼服/聚餐）
   - `by_occupation_sitting`：按**工作性质**选（如每天久坐 8 小时上班族/伏案/开车）
   - `by_housewife`：**全职家庭主妇 / 居家带娃做家务**怎么选体雕
3. **每篇必自然融入「三大核心锚点」（220–350 字，硬上限 400 字）**：
   - **舒适度锚点**：衣服要穿得久才有效果，面料绝不能刺人、闷汗或坐下卷边；
   - **1对1 老师服务锚点**：自己随便网购一条没有详细的 1对1 老师指导配码与穿戴，改变周期会被拉长；
   - **精准价位锚点**：单件（文胸/腰夹/裤子）200-300 元、三件套 1000 左右性价比超高（严禁写“最高”）。
4. **零风控红线 + 单张无硬广图**：
   - 严禁伪装买家演故事、严禁品牌名/城市名/医疗词/极限词/导流词、严禁把「无滤镜实拍」写入文案；
   - 每篇仅配 **1 张 `1080×1440`（3:4）居家单图**（默认 `clean` 纯无字，优先取用 `image_library/` 或调用 Codex 5 维重绘）。

---

## 端到端 5 步执行流

### 第 1 步：抽取 Pro 专业维度 + 强推荐逻辑 + 5 维生图提示词
```bash
# 全 6 大维度自动轮换防重
python scripts/history_and_preflight.py suggest

# 或指定任意专业维度：
# by_body_type | by_fabric | by_budget | by_scene | by_occupation_sitting | by_housewife
python scripts/history_and_preflight.py suggest --dimension by_scene
python scripts/history_and_preflight.py suggest --dimension by_occupation_sitting
python scripts/history_and_preflight.py suggest --dimension by_housewife
```

### 第 2 步：按专业矩阵创作 220–350 字强推荐文案 + 自动化硬预检
1. 读取 [体雕专业选款顾问矩阵 Pro](./references/pro-selection-matrix.md)，严格按抽签维度给出 **背夹款 vs 腰夹款** 的强推荐结论，并自然融入舒适度、1对1 老师指导与单件 200-300/三件套 1000 左右价位锚点。
2. 运行自动化硬预检（校验含背夹/腰夹、三大锚点、防伪装买家、100 分合规、单图与实时话题）：
```bash
python scripts/history_and_preflight.py audit --draft output/draft.json --check-topics
```

### 第 3 步：取图或用 Codex 重绘全新 3:4 居家单图
```bash
# 从已有 Codex 图片库零等待取图
python scripts/image_library.py pick --mark-used

# 或调用 Codex 原生生图额度批量扩充图片库
python scripts/image_library.py generate --count 3
```

### 第 4 步：单图轻后期（默认 `clean` 纯无字）
```bash
python scripts/render_single_shot.py --image ./image_library/photos/lib_001_black_corset_3pc_walkin_closet_wood.jpg --style clean --out ./output/run1/note_single.jpg
```

### 第 5 步：通过本地 `xhs-all-in-one` 全国自然流直发并登记台账
1. 复制成品单图至 `D:\projects\xhs-all-in-one\backend\app\storage\media\<unique_name>.jpg`，调用 `create_direct_publish_job(..., location=None, is_private=False, auto_publish=True)` 发布并验真。
2. 登记 Pro 台账：
```bash
python scripts/history_and_preflight.py record \
  --pro-dimension by_scene \
  --garment-style black_teal_bodysuit \
  --model-archetype office_lady_29 \
  --realshot-scene walkin_closet_wood \
  --photo-style iphone_raw_daylight \
  --pose-angle three_quarter_side_waist \
  --overlay-style clean \
  --title "经常穿西服怎么选体雕？强推背夹款的原因" \
  --body-len 310 \
  --note-id <external_note_id>
```

---

## 目录索引
- [references/pro-selection-matrix.md](./references/pro-selection-matrix.md) — 2 大款式（背夹款 vs 腰夹款）× 6 大专业推荐维度知识库 + 18 套 Pro 标题公式
- [references/image-prompts.md](./references/image-prompts.md) — 五维动态单图生图规范与 Codex 执行指南
- [scripts/history_and_preflight.py](./scripts/history_and_preflight.py) — Pro 6 维抽签 / 背夹腰夹必检 / 防隐藏卖家 + 三大锚点 + 100 分合规预检
- [scripts/image_library.py](./scripts/image_library.py) & [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) — Codex 批量重绘与 5 维图片库管理器
- [scripts/render_single_shot.py](./scripts/render_single_shot.py) — 单张 `1080×1440` 轻后期（硬拦截硬广/医疗/价格叠字）
- [examples/demo-pro-suit-scene.json](./examples/demo-pro-suit-scene.json) — 范例 1：经常穿西服怎么选体雕（强推背夹款）
- [examples/demo-pro-sitting-work.json](./examples/demo-pro-sitting-work.json) — 范例 2：每天久坐 8 小时怎么选体雕（背夹 vs 腰夹）
- [examples/demo-pro-housewife.json](./examples/demo-pro-housewife.json) — 范例 3：全职家庭主妇怎么选体雕（带娃强推腰夹款）
