---
name: cq-edu-xhs-text
description: >-
  Chongqing Art Competition & School-Selection High-Bookmark Multi-Slide Xiaohongshu Skill
  (`xhs` branch v3.0, repo-only). Centers on the `--focus art_biwu` funnel for Chongqing parents
  without 三对口 (两对口/一对口/随迁) looking beyond lottery luck toward official Education Commission
  art competitions (重庆中小学生才艺大赛 / 艺术展演 / 艺术活动月) and systematic small-group coaching
  across all disciplines (美术书法 / 声乐 / 器乐 / 舞蹈 / 朗诵主持). Produces 100% 5-slide high-bookmark
  utility decks (`school_matrix_sheet`, `memo_highlight`, `red_frame_table`), enforces strict policy &
  ad-law compliance (blocks 包过/保奖/直接加分/密考/点招/进群/扣1), and uses `--group-policy sparse`
  (1 in 3 posts bound to official group card + comment-driving questions).
  Use whenever the user asks for 重庆艺术比武图文, 重庆无三对口艺术特长备赛攻略, 重庆才艺大赛多图干货,
  or invoking the `xhs` branch.
---

# 重庆「无三对口 / 摇号 → 艺术比武与官方赛事备赛」高收藏多图 Skill（`xhs` 分支 v3.0）

本 Skill 仅维护在 `orikami048/nobeemas-xhs-fitting-skill` 仓库的独立 **`xhs` 分支**（**不挂载为本地全局 Skill**）。

---

## v3.0 核心升级（`--focus art_biwu` 默认主线）

1. **精准获客主线（先从专业备赛培训切入，严守政策红线）**：
   - **重庆择校三层逻辑**：有三对口稳读对口公办 → 无三对口（两对口/一对口/随迁）面临公民同招电脑随机摇号（未中看统筹） → 提前走 **「全门类艺术特长系统备赛 + 市/区教委官方艺术赛事（才艺大赛/艺术展演/艺术活动月）冲奖」** 破局。
   - **全门类通吃**：覆盖美术书法、器乐、声乐、舞蹈、语言戏剧 5 大门类。
   - **高信任商业表达（合规转化）**：突出**熟悉重庆赛考评分标准的专业师资团队 + 严控每期带练人数的小班精细化陪跑 + 1对1选目与考前全真模拟**，让孩子把赛考发挥练稳；同时 `audit` 自动硬拦截 `包过 / 保过 / 包拿奖 / 100%获奖 / 直接加分 / 密考 / 点招 / 包进 / 进群 / 扣1`。
2. **v3.1 黄金设计组合：「极简手绘抓人封面 (`doodle_hook_cover`)」×「4 页硬核干货对照卡」**：
   - **封面（图 1）**：彻底精简信息量！大留白奶油米绿/燕麦/薄荷纸底 + 圆润手写体（内置开源 `ZCOOL KuaiLe`）仅放 **1 句 12–18 字扎心灵魂拷问** + 手刷质感荧光笔高亮 + 一幅可爱粗线手绘插画（内置 4 幅专属手绘插画库 `image_library/doodles/`，0 广告压迫感、0.3 秒抓停手指）；
   - **内页（图 2–5）**：点进来左滑立刻承接高收藏硬核干货（三对口→摇号→艺术比武路径表 / 全门类 5 大赛项看点表 / 专业团队限额小班陪跑 3 大关键差 / 行动自查与精准评论提问卡）；
   - 同时保留 `school_matrix_sheet`、`memo_highlight`、`red_frame_table` 等全套 9 套封面原型与 44 选题 × 132 标题。
3. **防降权稀疏挂群策略（`--group-policy sparse` 默认）**：
   - 每 3 篇里仅 1 篇最全汇总表挂载官方群卡片（如 `群资料领取`），其余 2 篇纯干货保自然流量权重；全部帖子末尾必带 1 句精准家长提问（问区县/年级/艺术门类），在评论区自然承接高意向家长。

---

## 4 步执行流（v3.0）

```bash
# 1. 抽取 v3.0 艺术比武主线选题（默认 --focus art_biwu，5图硬核多图）
python scripts/cq_edu_planner.py suggest --year 27 --focus art_biwu

# 2. 全量合规审计（标题 + 正文 + 5 页卡片 deck 全文字，100分过审）
python scripts/cq_edu_planner.py audit --draft examples/demo-v30-art-biwu-5slides.json

# 3. 极速渲染 5 张 1080x1440 高清工具卡
python scripts/render_cq_deck.py --draft examples/demo-v30-art-biwu-5slides.json --out-dir output/v30_slides --prefix demo

# 4. 批量发布（默认 --focus art_biwu + --group-policy sparse 每3篇挂1篇群卡）
python D:\projects\xhs-all-in-one\scripts\publish_cq_edu_batch.py --count 3 --dry-run
```

## 目录索引
- [references/cq-art-biwu-matrix.md](./references/cq-art-biwu-matrix.md) — **v3.0 重庆三对口→摇号→艺术比武全门类政策与小班陪跑合规表达基线**
- [examples/demo-v30-art-biwu-5slides.json](./examples/demo-v30-art-biwu-5slides.json) — **v3.0 5 图硬核多图完整范例**
- [scripts/cq_edu_planner.py](./scripts/cq_edu_planner.py) — v3.0 抽签器（44 选题 × 132 标题，含 8 个 `art_biwu` 主线题）+ 全量合规审计
- [scripts/render_cq_deck.py](./scripts/render_cq_deck.py) — 8 套封面原型 + 5 图多页卡片渲染引擎
- [resources/2026-cq-parent-school-guide-whitepaper.md](./resources/2026-cq-parent-school-guide-whitepaper.md) — 2026 重庆择校白皮书（群文件承接资料）
