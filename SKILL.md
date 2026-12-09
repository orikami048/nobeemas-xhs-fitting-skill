---
name: cq-edu-xhs-text
description: >-
  Chongqing Xiaoshengchu (重庆小升初) and Chushenggao / Zhongkao (重庆初升高) reusable altruistic (利他)
  Xiaohongshu photo+text skill (`xhs` branch v1.3, repo-only). Upgrades v1.2 with high-CTR 2027
  year-anchored viral XHS title hooks (`27年 / 2027 / 27级 / 27届` × 5 proven viral patterns like
  `必做，不看后悔系列`, `一定要看，帮你打破信息差`, `提几点血泪建议`, across 25 topics × 75 titles,
  including `csg_art_score_tiers`), hard year-anchor & zero-URL auditing, while retaining v1.2's
  10-variant compliant parent-group file soft-hook pool, archived 2026 Chongqing whitepaper
  (`resources/2026-cq-parent-school-guide-whitepaper.md`), and 3-scene 3:4 Codex realshot photos
  (cq_campus_trees / cq_library_study / cq_window_desk).
  Use whenever the user asks for 重庆小升初择校图文, 重庆初升高选校实拍图与文案, 27年重庆升学爆款利他笔记,
  or invoking the `xhs` branch.
---

# 重庆小升初 / 初升高择校 · 可复用利他图文 Skill（`xhs` 分支 v1.3）

本 Skill 仅维护在 `orikami048/nobeemas-xhs-fitting-skill` 仓库的独立 **`xhs` 分支**（**不挂载为本地全局 Skill**），定位为**重庆本地小升初 / 初升高择校的高点击、真利他图文复用系统**。

---

## 核心铁律（v1.3 27 年爆款钩子标题 + v1.2 群文件软钩子 & 白皮书）

1. **v1.3 对标小红书万赞爆款的年份钩子标题（硬规则，默认 `--year 27` -> `27年 / 2027 / 27级 / 27届`）**：
   - 标题严格 **`<= 20` 字**，且必须前置时间/届别锚点（`27年 / 2027 / 27级 / 27届`），精准截获当届重庆家长搜索与推荐流点击；
   - 随机轮换 **5 大对标小红书万赞/高赞爆款的合规标题公式**（25 个选题内置 75 条 `<=20` 字预审爆款参考标题）：
     1. `viral_must_see_regret`（万赞「必做/必看 + 不看后悔系列」，例：`27年重庆初升高必做，不看后悔系列`）
     2. `viral_info_gap`（高赞「一定要看 + 帮你打破信息差」，例：`27年重庆小升初一定要看！摇号信息差`）
     3. `viral_parent_advice`（高赞「给27级家长/娃提几点血泪建议」，例：`给27届重庆中考填志愿提几点血泪建议！`）
     4. `viral_contrast_hook`（高赞「强对比二选一」，例：`27年重庆初升高必看：名校普班vs区重点`）
     5. `viral_story_wake`（高赞「清醒大实话 / 真实醒悟体」，例：`27年小升初住校大实话，早知道就好了！`）
   - `audit` 自动硬拦截“标题缺年份锚点”与“正文/标题含外链 URL（如 `http://`、`utm_source`）”，并对偏平标题给出钩子提醒（兼容旧稿可加 `--no-require-year`）。
2. **v1.2 合规「群文件 / 官群卡片自取」随机软钩子（100 分过审，0 诱导限流）**：
   - 配套近 2 万字深度调研资料已归档至 [resources/2026-cq-parent-school-guide-whitepaper.md](./resources/2026-cq-parent-school-guide-whitepaper.md)（可直接上传小红书官方群文件承接）；
   - `suggest` 默认按阶段从 **10 条合规软钩子池** 中防重抽签；同时支持通过小红书官方「关联群聊 (`business_binds.groupBind`)」挂群时，自然指向「笔记下方关联的交流群 / 下方群卡片查看自取」；
   - **绝对红线**：严禁出现 **`进群`、`加群`、`免费领`、`免费领取`、`免费送`、`私发`、`私信我`、`扣1`、`评论区留`、`点赞`、`收藏`、`微信`**。
3. **双模式复用 & 3 大纯净重庆实拍图场景（Codex 原生 `1080×1440` × 4 种自然光防重）**：
   - **`cq_campus_trees`（重庆校园绿荫道）**：黄葛树/香樟林荫坡道 + 虚化教学楼，0 校牌/0 人脸；
   - **`cq_library_study`（图书馆 / 自习室）**：原木阅读桌 + 虚化书架 + 空白网格本/荧光笔/台灯；
   - **`cq_window_desk`（山城窗景书桌）**：白纱帘阳台窗外虚化重庆山地高楼绿树 + 原木桌笔记/文件夹/清茶。
4. **100% 利他与零风控红线（`audit` 自动硬拦截）**：
   - **25 细分选题**（小升初 12 + 初升高 13，含 `csg_art_score_tiers` 27级重庆初升高美术特长生各分数段思路与提前批机制）× 3 口吻 × 5 版式 × 5 爆款标题公式；
   - 严禁拉踩学校、严禁密考/保进/包公办/包区重点/包市直属/内部指标承诺、严禁贩卖焦虑、严禁外链 URL、严禁极限词；
   - 涉及具体政策、招生代码与时间节点，统一提醒**以当年重庆市教委及各区教育局官方公告为准**。

---

## 4 步可复用执行流

### 第 1 步：随机抽签（年份 × 爆款标题钩子 × 阶段 × 口吻 × 25 主题 × 版式 × 重庆 3 场景 × 群文件软钩子）
```bash
python scripts/cq_edu_planner.py suggest --year 27
python scripts/cq_edu_planner.py suggest --year 27 --stage xiaoshengchu --scene cq_campus_trees
python scripts/cq_edu_planner.py suggest --year 27 --stage chushenggao --role policy_decoder --scene cq_window_desk
python scripts/cq_edu_planner.py suggest --year 27 --topic csg_art_score_tiers --scene cq_library_study
python scripts/cq_edu_planner.py suggest --mode text_only
```

### 第 2 步：调用 Codex 生成 3:4 重庆实拍图（并可选轻后期）
```bash
python scripts/generate_cq_photo.py --scene cq_campus_trees --out output/cq_realshot.jpg
python scripts/generate_cq_photo.py --scene cq_library_study --out output/cq_realshot.jpg
python scripts/generate_cq_photo.py --scene cq_window_desk --out output/cq_realshot.jpg

python scripts/render_cq_cover.py --image output/cq_realshot.jpg --style clean --out output/cq_cover.jpg
```

### 第 3 步：撰写利他文案并运行 v1.3 100 分合规审计
> 提示：通过 Codex CLI 写文案时务必带 `--ignore-user-config -c web_search=disabled`，防止联网自动插入 `utm_source=openai` 外链。
```bash
python scripts/cq_edu_planner.py audit --draft examples/demo-v13-viral-27-title-group-card.json
```

### 第 4 步：登记台账防重
```bash
python scripts/cq_edu_planner.py record \
  --stage chushenggao \
  --role policy_decoder \
  --topic-id csg_branch_highschool_code \
  --writing-format warm_notes \
  --title-hook viral_must_see_regret \
  --realshot-scene cq_window_desk \
  --lighting-style late_afternoon_golden \
  --soft-hook-id hook_csg_score_diff_map \
  --title "27年重庆中考填志愿必做，不看后悔系列" \
  --body-len 529
```

---

## 目录索引
- [resources/2026-cq-parent-school-guide-whitepaper.md](./resources/2026-cq-parent-school-guide-whitepaper.md) — **2026 重庆小升初·初升高家长深度择校白皮书（近 2 万字完全版，可直接放官方群文件）**
- [references/cq-school-guide-matrix.md](./references/cq-school-guide-matrix.md) — 重庆小升初/初升高政策基线、25 利他选题库、5 爆款年份标题公式 × 3 口吻 × 5 版式 × 10 条合规群文件软钩子
- [references/cq-visual-prompts.md](./references/cq-visual-prompts.md) — 重庆 3 大实拍图场景规范（校园绿荫道 / 图书馆自习室 / 山城窗景书桌）
- [scripts/cq_edu_planner.py](./scripts/cq_edu_planner.py) — v1.3 爆款年份标题 & 软钩子抽签器 + 利他合规预检 + 台账
- [scripts/generate_cq_photo.py](./scripts/generate_cq_photo.py) — Codex 原生 3:4 重庆实拍图生成器
- [scripts/render_cq_cover.py](./scripts/render_cq_cover.py) — 3:4 封面轻后期器（`clean` / `title_bar`）
- [examples/demo-v13-viral-27-title-group-card.json](./examples/demo-v13-viral-27-title-group-card.json) — v1.3 爆款 27 年标题 + 群卡片软钩子成稿范例
- [examples/demo-v12-soft-hook-group-file.json](./examples/demo-v12-soft-hook-group-file.json) — v1.2 主页群文件软钩子成稿范例
- [examples/demo-csg-branch-code-paired.json](./examples/demo-csg-branch-code-paired.json) — v1.1 图文成稿范例（含实拍样张 `image_library/photos/cq_001_window_desk.jpg`）
