---
name: cq-edu-xhs-text
description: >-
  Chongqing Xiaoshengchu (重庆小升初) and Chushenggao / Zhongkao (重庆初升高) reusable high-CTR
  altruistic Xiaohongshu multi-slide deck & big-text skill (`xhs` branch v2.0, repo-only).
  Benchmarked on 41 live Chongqing top posts, v2.0 upgrades from single no-text scenery photos
  to 5 high-CTR HTML/CSS-rendered cover & carousel archetypes (`red_frame_table`,
  `warm_gradient_hook`, `memo_highlight`, `quote_question_card`, `editorial_dark_split`)
  with 2–4 scannable info slides, native compliant comment-driving closing questions
  (breaking 0-comment cold-start), anti-penalty `--group-mode organic|homepage_soft|group_card`,
  28 topics × 84 verified 27-year viral titles, and full copy+slide compliance auditing.
  Use whenever the user asks for 重庆小升初择校图文, 重庆初升高干货卡片与大字报,
  27年重庆升学高点击多图笔记, or invoking the `xhs` branch.
---

# 重庆小升初 / 初升高择校 & 艺术特长生 · 高点击多图干货 Skill（`xhs` 分支 v2.2）

本 Skill 仅维护在 `orikami048/nobeemas-xhs-fitting-skill` 仓库的独立 **`xhs` 分支**（**不挂载为本地全局 Skill**），定位为**重庆本地艺术/美术特长生 + 小升初/初升高择校的高点击、真利他、高评论多图复用系统**。

---

## v2.2 核心升级（重庆艺术/美术特长生垂类深耕 · 去广告海报感）

1. **新增 3 套“零广告感”艺术特长生爆款封面原型（共 8 套可选，`scripts/render_cq_deck.py`）**：
   - **`school_matrix_sheet`（白底硬核院校汇总大表 + 4 图，1080×1440）**：对标 280 赞 283 藏《重庆市艺术特长生初升高招生情况汇总》，纯白文档表格风格，直接展示重庆各直属/区重点往年美术考核科目（素描/速写/色彩）与文化参考口径。
   - **`photo_stroke_story`（真实重庆实景 + 原生粗描边白黄大字 + 3 图，1080×1440）**：对标 78 赞 339 评《普娃美术上岸珠珠校》，完全像真人手机打字分享经历，零机构海报味。
   - **`contrarian_note_card`（1200×1600 极简白纸粗黑字 + 荧光笔反常识大字报 + 3 图）**：专配「重庆根本没有……」反常识暴论与真实质疑，强撬评论区讨论。
   - 保留 v2.0 全部 5 套原型（`red_frame_table` / `warm_gradient_hook` / `memo_highlight` / `quote_question_card` / `editorial_dark_split`）。
2. **新增 `--focus art_specialty` 垂直赛道（10 个艺术特长生硬核选题 × 30 条 27 年标题，全库共 36 选题 × 108 标题）**：
   - 聚焦重庆初升高/小升初美术特长生：招生学校汇总表、反常识大实话（重庆根本没有「轻松上岸」的美术特长）、500 多分走美术值不值、素描/速写/色彩 3 科真实考情、初二零基础起步时间线、提前批与联招配合、画室集训避坑 4 点。

1. **5 大对标头部爆款的高点击封面 & 多图卡片原型（`scripts/render_cq_deck.py`）**：
   彻底告别低点击的“单张无字 AI 风景图”，改为本地 Playwright + Noto Sans SC 极速渲染（1–3 秒/篇，0 乱码、0 视觉撞图）：
   - **`red_frame_table`（红框白底表格/梯队封面 + 4 图，1080×1440）**：对标百赞高收藏表格帖，封面直接放大红大黑标题 + 精简对照表预览，图 2–4 承接核对清单/两栏对比/互动卡。
   - **`warm_gradient_hook`（暖橙渐变超大数字/悬念封面 + 4 图，1080×1440）**：对标艺术特长生与升学多路径爆款，暖米到暖橙渐变 + 巨幅分段数字/悬念钩子 + 底部轻提示。
   - **`memo_highlight`（备忘录红顶栏 / 荧光笔高亮大字封面 + 4 图，1080×1440）**：`red_yellow`（红顶栏+黄荧光笔）与 `ink_mint`（网格纸+薄荷绿荧光笔）双配色轮换，专打避坑与信息差。
   - **`quote_question_card`（1200×1600 痛点大字报/提问卡，2 图）**：对标 200–866 评高互动讨论帖（`soft_lavender` / `butter_cream` / `mint_note_card` 3 配色），一眼戳中重庆家长真纠结。
   - **`editorial_dark_split`（上实拍氛围图 + 下黑底大白字深度封面 + 4 图，1080×1440）**：复用本地干净重庆实拍底图 + 深黑大白字与竖线摘要，适合直属 vs 区重深度拆解。
2. **原生高评论互动提问池（`COMMENT_HOOK_POOL`，10 条防重，打破 0 评论冷启动）**：
   - 每篇正文末尾及末页卡片必带 1 个具体、自然的重庆家长提问（问所在区/年级/位次/取舍方向），严禁使用 `扣1` / `评论区留` / `评论区打` / `评论区扣` / `私信我`。
3. **防降权群策略（`--group-mode organic | homepage_soft | group_card`，默认 `organic`）**：
   - 实测数据显示 0 粉新号篇篇硬挂群卡片 + 导群词会让公域流量暴跌 77%。v2.0 默认 `organic`（纯干货自然流，不挂群不提群，靠主页简介与置顶承接）；跑出自然流后再按需使用 `--group-mode homepage_soft` 或稀疏挂群（如每 3–4 篇仅 1 篇挂群）。
4. **28 选题 × 84 条 27 年爆款标题（含第 6 大「反常识反转体」钩子）+ 全量图文双审计**：
   - 新增 `viral_contrarian_truth`（反常识暴论+理性反转体，如 `27年重庆根本没有「闭眼冲」的好高中！` / `27年重庆根本没有「万能」的好初中！`，配合大字报/荧光笔封面极强撬动点击与评论，正文迅速用适配逻辑理性圆回、绝不点名拉踩学校）；
   - 新增 `csg_tier_structure_overview`（重庆主城高中梯队）、`xsc_olympiad_math_choice`（五六年级奥数取舍）、`xsc_dragon_branch_map`（名校集团化办学版图）；
   - `audit` 同时校验**标题 + 正文 + 全部卡片 `deck` 渲染文字**，100% 过本地 `compliance.py` 100 分，严禁拉踩、严禁编造精确分数线、严禁 `包公办`/`包录`/`进群`/`加群`/`免费领`/`扣1` 及外链 URL。

---

## 4 步可复用执行流（v2.0）

### 第 1 步：随机抽签（阶段 × 28 选题 × 爆款标题钩子 × 5 大封面原型 × 评论提问）
```bash
python scripts/cq_edu_planner.py suggest --year 27
python scripts/cq_edu_planner.py suggest --year 27 --stage chushenggao --cover-archetype red_frame_table
python scripts/cq_edu_planner.py suggest --year 27 --topic csg_art_score_tiers --cover-archetype warm_gradient_hook
python scripts/cq_edu_planner.py suggest --year 27 --stage xiaoshengchu --cover-archetype quote_question_card
```

### 第 2 步：撰写文案与多页 `deck` JSON 并运行 v2.0 全量合规审计
> 通过 Codex CLI 写稿时务必带 `--ignore-user-config -c web_search=disabled`，禁止联网注入外链。
```bash
python scripts/cq_edu_planner.py audit --draft examples/demo-v20-deck-csg-tiers.json
```

### 第 3 步：一键渲染高点击封面 + 多图滑动卡（1–4 张）
```bash
python scripts/render_cq_deck.py --draft examples/demo-v20-deck-csg-tiers.json --out-dir output/slides --prefix post_01
```
> 如需使用 `editorial_dark_split` 搭配新实拍顶图或兼容 v1.x 纯实拍流，可继续调用 `scripts/generate_cq_photo.py` 与 `scripts/render_cq_cover.py`。

### 第 4 步：登记防重台账
```bash
python scripts/cq_edu_planner.py record \
  --stage chushenggao --role school_analyst --topic-id csg_tier_structure_overview \
  --writing-format warm_notes --title-hook viral_must_see_regret \
  --cover-archetype red_frame_table --cover-palette crimson_white --slides-count 4 \
  --group-mode organic --comment-hook-id cmt_csg_tier_position \
  --title "27年重庆高中梯队必看！一次讲清选校逻辑" --body-len 368
```

---

## 目录索引
- [scripts/render_cq_deck.py](./scripts/render_cq_deck.py) — **v2.0 高点击 5 大封面与多图卡片渲染器（HTML/CSS -> 1080×1440 / 1200×1600，内置全图文字合规预检）**
- [scripts/cq_edu_planner.py](./scripts/cq_edu_planner.py) — v2.0 抽签器（28 选题 × 5 封面原型 × 10 评论钩子）+ 正文/卡片全量合规审计 + 台账
- [examples/demo-v20-deck-csg-tiers.json](./examples/demo-v20-deck-csg-tiers.json) — v2.0 多图干货卡成稿范例
- [resources/2026-cq-parent-school-guide-whitepaper.md](./resources/2026-cq-parent-school-guide-whitepaper.md) — 2026 重庆家长择校白皮书（近 2 万字，适合主页群文件承接）
- [references/cq-school-guide-matrix.md](./references/cq-school-guide-matrix.md) — 重庆升学政策基线与选题矩阵
- [scripts/generate_cq_photo.py](./scripts/generate_cq_photo.py) & [scripts/render_cq_cover.py](./scripts/render_cq_cover.py) — 保留的实拍底图生成与轻后期工具
