---
name: cq-edu-xhs-text
description: >-
  Chongqing Xiaoshengchu (重庆小升初) and Chushenggao / Zhongkao (重庆初升高) reusable altruistic (利他)
  Xiaohongshu photo+text skill (`xhs` branch v1.2, repo-only). Upgrades v1.1 with a 10-variant
  compliant homepage parent-group file soft-hook pool (`主页家长交流群文件自取`, 100% passing
  compliance.py with zero 进群/免费领/扣1 triggers) and archives the full 2026 Chongqing Parent
  School-Selection Whitepaper (`resources/2026-cq-parent-school-guide-whitepaper.md`). Retains
  authentic 3:4 (1080x1440) Chongqing realshot photos via Codex CLI across 3 curated scenes
  (cq_campus_trees / cq_library_study / cq_window_desk), 24 randomized topics, 3 helpful voices,
  and 5 writing formats (plus `--mode text_only`).
  Use whenever the user asks for 重庆小升初择校图文, 重庆初升高选校实拍图与文案, 重庆升学利他小红书笔记,
  or invoking the `xhs` branch.
---

# 重庆小升初 / 初升高择校 · 可复用利他图文 Skill（`xhs` 分支 v1.2）

本 Skill 仅维护在 `orikami048/nobeemas-xhs-fitting-skill` 仓库的独立 **`xhs` 分支**（**不挂载为本地全局 Skill**），定位为**重庆本地小升初 / 初升高择校的真利他图文复用系统**。

---

## 核心铁律（v1.2 合规群文件软钩子 + 家长白皮书入库升级）

1. **合规「主页家长交流群文件自取」随机软钩子（100 分过审，0 诱导限流）**：
   - 配套近 2 万字深度调研资料已归档至 [resources/2026-cq-parent-school-guide-whitepaper.md](./resources/2026-cq-parent-school-guide-whitepaper.md)（可直接上传至小红书主页群文件承接）；
   - `suggest` 默认按阶段（小升初 / 初升高 / 通用）从 **10 条合规软钩子池** 中防重抽签，在正文结尾自然提示「完整对照文档已放在主页的家长交流群文件里方便自取」，并抛一个低门槛讨论问题（如所在区、模考分段）；
   - **绝对红线**：严禁改写成 **`进群`、`加群`、`免费领`、`免费领取`、`免费送`、`私发`、`私信我`、`扣1`、`评论区留`、`点赞收藏`、`微信`**——以上词汇会同时触发小红书 2026 站外导流/诱导互动限流与本地 `compliance.py` 高危扣分拦截（如需完全无钩子纯内容，可传 `--no-soft-hook`）。
2. **双模式复用（默认 `photo_text` 单图实拍 + 利他正文，向下兼容 `--mode text_only`）**：
   - 每篇图文配 **1 张 `1080×1440`（3:4）重庆生活实拍图**（默认 `clean` 纯无字实拍，零乱码文字、零校牌侵权、零人脸隐私）+ **标题（≤20 字）+ 利他干货正文（280–650 字，硬上限 900 字）+ 4–6 个重庆升学话题**；
   - 不附带任何私信强导流话术。
3. **3 大纯净重庆实拍图场景（Codex 原生生图 × 4 种自然光线防重轮换）**：
   - **`cq_campus_trees`（重庆校园绿荫道）**：黄葛树/香樟林荫坡道 + 虚化教学楼，0 校牌/0 人脸；
   - **`cq_library_study`（图书馆 / 自习室）**：原木阅读桌 + 虚化书架 + 空白网格本/荧光笔/台灯；
   - **`cq_window_desk`（山城窗景书桌）**：白纱帘阳台窗外虚化重庆山地高楼绿树 + 原木桌笔记/文件夹/清茶。
4. **100% 利他与零风控红线（`audit` 自动硬拦截）**：
   - 24 细分选题（小升初 12 + 初升高 12）× 3 口吻（`policy_decoder` / `school_analyst` / `senior_parent`）× 5 版式随机防重；
   - 严禁拉踩学校、严禁密考/保进/内部指标谣言、严禁贩卖焦虑、严禁卖课导流与诱导互动、严禁极限词；
   - 涉及具体政策、招生代码与时间节点，统一提醒**以当年重庆市教委及各区教育局官方公告为准**。

---

## 4 步可复用执行流

### 第 1 步：随机抽签（阶段 × 口吻 × 24 主题 × 版式 × 重庆 3 场景实拍提示词）
```bash
# 默认图文模式（自动分配场景 + 输出 ready_image_prompt）
python scripts/cq_edu_planner.py suggest

# 按阶段 / 角色 / 实拍场景精准抽签
python scripts/cq_edu_planner.py suggest --stage xiaoshengchu --scene cq_campus_trees
python scripts/cq_edu_planner.py suggest --stage chushenggao --role policy_decoder --scene cq_window_desk
python scripts/cq_edu_planner.py suggest --scene cq_library_study

# 若只需要纯文字模式
python scripts/cq_edu_planner.py suggest --mode text_only
```

### 第 2 步：调用 Codex 生成 3:4 重庆实拍图（并可选轻后期）
```bash
# 自动按 3 大重庆场景生成并标准化为 1080x1440 JPG
python scripts/generate_cq_photo.py --scene cq_campus_trees --out output/cq_realshot.jpg
python scripts/generate_cq_photo.py --scene cq_library_study --out output/cq_realshot.jpg
python scripts/generate_cq_photo.py --scene cq_window_desk --out output/cq_realshot.jpg

# 轻后期（默认 clean 纯实拍无字；可选 title_bar 简洁标题条）
python scripts/render_cq_cover.py --image output/cq_realshot.jpg --style clean --out output/cq_cover.jpg
```

### 第 3 步：撰写利他文案并运行 100 分合规审计
```bash
python scripts/cq_edu_planner.py audit --draft output/draft.json
```

### 第 4 步：登记台账防重
```bash
python scripts/cq_edu_planner.py record \
  --stage chushenggao \
  --role policy_decoder \
  --topic-id csg_branch_highschool_code \
  --writing-format warm_notes \
  --realshot-scene cq_window_desk \
  --lighting-style late_afternoon_golden \
  --soft-hook-id hook_csg_score_diff_map \
  --title "重庆中考填志愿必核：同集团分校代码不同" \
  --body-len 536
```

---

## 目录索引
- [resources/2026-cq-parent-school-guide-whitepaper.md](./resources/2026-cq-parent-school-guide-whitepaper.md) — **2026 重庆小升初·初升高家长深度择校白皮书（近 2 万字完全版，可直接放主页群文件）**
- [references/cq-school-guide-matrix.md](./references/cq-school-guide-matrix.md) — 重庆小升初/初升高政策基线、24 利他选题库、3 口吻 × 5 版式 × 10 条合规群文件软钩子
- [references/cq-visual-prompts.md](./references/cq-visual-prompts.md) — 重庆 3 大实拍图场景规范（校园绿荫道 / 图书馆自习室 / 山城窗景书桌）
- [scripts/cq_edu_planner.py](./scripts/cq_edu_planner.py) — 图文/纯文字随机抽签器（含软钩子防重）+ 利他合规预检 + 台账
- [scripts/generate_cq_photo.py](./scripts/generate_cq_photo.py) — Codex 原生 3:4 重庆实拍图生成器
- [scripts/render_cq_cover.py](./scripts/render_cq_cover.py) — 3:4 封面轻后期器（`clean` / `title_bar`）
- [examples/demo-v12-soft-hook-group-file.json](./examples/demo-v12-soft-hook-group-file.json) — v1.2 含合规主页群文件软钩子的成稿范例
- [examples/demo-csg-branch-code-paired.json](./examples/demo-csg-branch-code-paired.json) — v1.1 图文成稿范例（含实拍样张 `image_library/photos/cq_001_window_desk.jpg`）
