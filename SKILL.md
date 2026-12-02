---
name: cq-edu-xhs-text
description: >-
  Chongqing Xiaoshengchu (重庆小升初) and Chushenggao / Zhongkao (重庆初升高) pure-text,
  altruistic (利他) Xiaohongshu school-selection & admission guide skill (`xhs` branch v1.0).
  Generates calm, practical, zero-anxiety, zero-sales-pitch pure-text notes covering Chongqing
  school policies (公民同招, 三对口, 摇号统筹, 联招平行志愿, 七龙珠直属校 vs 分校 vs 区重点,
  指标到校, 走读/住校, 普高线边缘规划) across 24 randomized topics, 3 helpful voices, and 5 writing
  formats with automated anti-anxiety/anti-defamation/anti-diversion compliance audit.
  Use whenever the user asks for 重庆小升初择校文案, 重庆初升高选校文章, 重庆升学纯文字小红书笔记,
  or invoking the `xhs` branch.
---

# 重庆小升初 / 初升高择校 · 纯文字利他干货 Skill（`xhs` 分支 v1.0）

本 Skill 位于 `orikami048/nobeemas-xhs-fitting-skill` 仓库的独立 **`xhs` 分支**，定位为**纯文字、真利他、接地气的重庆本地升学择校经验分享**。

---

## 核心铁律（纯文字 · 真利他）

1. **先纯文字（`text_only: true`）**：
   - 仅产出「标题（≤20 字）+ 纯文字干货正文（建议 280–650 字，硬上限 900 字）+ 4–6 个精准重庆升学话题标签」；
   - 不生图、不配图、不附带任何评论区话术或私信引流脚本。
2. **100% 利他与去焦虑立场**：
   - 站在普通重庆家长/学生的真实处境写文章，帮读者**理清政策、看懂取舍、少走弯路、稳住心态**；
   - 强调**“没有放之四海而皆准的唯一好校，只有更匹配自家孩子性格、通勤、抗压能力和家庭节奏的学校”**；
   - 涉及历年招生细则、具体时间节点或录取线时，必须客观提醒**“以当年重庆市教委及各区教育局官方公告为准”**。
3. **24 个随机宽选题 × 3 种口吻 × 5 种版式（绝不机械套模板）**：
   - **双阶段**：`xiaoshengchu`（重庆小升初 12 题） / `chushenggao`（重庆初升高 12 题）；
   - **3 种利他口吻 (`--role`)**：`policy_decoder`（政策拆解官）/ `school_analyst`（择校对比参谋）/ `senior_parent`（过来人理性陪伴）；
   - **5 种纯文字版式 (`writing_format`)**：`direct_verdict`（大白话段体）/ `qa_myth_buster`（高频问答辟谣）/ `two_column_decision`（对号入座分流）/ `checklist_3tips`（实操核对清单）/ `warm_notes`（温和理性随笔）。
4. **零风控与零恶意红线（`audit` 自动硬拦截）**：
   - **严禁拉踩/诋毁具体学校**：禁用“垃圾校”“千万别去”“毁孩子”“最差学校”“水校”等情绪拉踩词；
   - **严禁违规招生谣言**：禁用“内部指标”“保进名校”“密考包过”“走关系进”“花钱买学位”“暗箱操作”；
   - **严禁贩卖升学焦虑**：禁用“输在起跑线”“一考定终身”“不上重点就完了”“考不上普高就没出路”；
   - **严禁导流、卖课与诱导互动**：禁用“私信我”“扣1”“评论区留”“加微信”“vx”“进群领资料”“免费送真题”“报班提分”“点赞收藏”；
   - **严禁广告法极限词与虚假承诺**：禁用“100%录取”“最好”“最强”“第一名”“绝对”“包上岸”。

---

## 3 步极简执行流（纯文字阶段）

### 第 1 步：随机抽题（升学阶段 × 角色口吻 × 24 主题 × 5 版式）
```bash
# 全随机抽签（自动按历史防重）
python scripts/cq_edu_planner.py suggest

# 按阶段 / 角色指定抽签
python scripts/cq_edu_planner.py suggest --stage xiaoshengchu --role policy_decoder
python scripts/cq_edu_planner.py suggest --stage chushenggao --role school_analyst
python scripts/cq_edu_planner.py suggest --role senior_parent
```

### 第 2 步：按抽中主题与版式撰写纯文字干货 + 自动化预检
1. 参考 [重庆小升初与初升高择校知识矩阵](./references/cq-school-guide-matrix.md) 写出真诚实用的纯文字内容，保存为 `draft.json`；
2. 运行预检（校验字数、纯文字格式、反焦虑/反拉踩/反谣言/反导流、利他价值点与后端 100 分合规）：
```bash
python scripts/cq_edu_planner.py audit --draft output/draft.json
```

### 第 3 步：登记防重台账（可选，用于追踪多篇不重样）
```bash
python scripts/cq_edu_planner.py record \
  --stage xiaoshengchu \
  --role policy_decoder \
  --topic-id xsc_public_vs_lottery \
  --writing-format two_column_decision \
  --title "重庆小升初纠结摇号？先算清统筹这笔账" \
  --body-len 438
```

---

## 目录索引
- [references/cq-school-guide-matrix.md](./references/cq-school-guide-matrix.md) — 重庆小升初/初升高政策基线、24 利他选题库、3 口吻 × 5 版式与避坑红线
- [scripts/cq_edu_planner.py](./scripts/cq_edu_planner.py) — 纯文字随机抽签器 + 反焦虑/反拉踩/反导流合规审计器 + 防重台账
- [examples/demo-xsc-public-vs-lottery.json](./examples/demo-xsc-public-vs-lottery.json) — 范例 1（小升初 · 政策拆解 · 对号入座分流）
- [examples/demo-xsc-branch-school-check.json](./examples/demo-xsc-branch-school-check.json) — 范例 2（小升初 · 择校参谋 · 4步实操清单）
- [examples/demo-csg-zhibiao-vs-lianzhao.json](./examples/demo-csg-zhibiao-vs-lianzhao.json) — 范例 3（初升高 · 择校参谋 · 高频问答拆解）
- [examples/demo-csg-parallel-volunteer.json](./examples/demo-csg-parallel-volunteer.json) — 范例 4（初升高 · 过来人陪伴 · 温和实操段体）
