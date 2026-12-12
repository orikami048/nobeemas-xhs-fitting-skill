---
name: cq-edu-xhs-text
description: >-
  Chongqing No-三对口 Art-Biwu & Official-Contest Multi-Slide Xiaohongshu Skill
  (`xhs` branch v3.2, repo-only). Laser-focused on the `--focus art_biwu` funnel for Chongqing
  families WITHOUT 三对口 (两对口/一对口/落户年限不够/随迁) — actively filtering out 三对口
  families who enter directly by zoning — and answering high-intent queries like "没有三对口怎么进
  重点初中/七龙珠" via compliant official art competitions (才艺大赛/艺术展演/艺术活动月) and
  small-group coaching across all 5 art disciplines. Features minimalist hand-drawn doodle hook covers
  (`doodle_hook_cover` + 4 custom doodles + ZCOOL KuaiLe font) paired with 4 dense inner utility
  slides, strict compliance gates, and `--group-policy sparse`.
  Use whenever the user asks for 重庆没三对口艺术比武图文, 没有三对口怎么进重庆重点校, 重庆才艺大赛多图干货,
  or invoking the `xhs` branch.
---

# 重庆「无三对口专属 · 艺术比武与官方赛事备赛」高点击多图 Skill（`xhs` 分支 v3.2）

本 Skill 仅维护在 `orikami048/nobeemas-xhs-fitting-skill` 仓库的独立 **`xhs` 分支**（**不挂载为本地全局 Skill**）。

---

## v3.2 核心升级（老板精准获客口径 + 极简手绘抓人封面）

1. **100% 锁死「无三对口」精准人群，主动过滤三对口路人**：
   - **核心洞察**：有三对口的家庭划片直接稳进，不会来找比武和培训资源；真正主动搜攻略、找资源的几乎全是 **两对口 / 一对口 / 落户年限差一两年 / 随迁统筹** 的重庆小学（3–6 年级）家庭。
   - **新增高搜索选题组**：新增 `biwu_no_sanduikou_target_schools`（没有三对口还能进哪些重点初中/七龙珠？公开合法 2 条路）与 `biwu_no_sanduikou_district_schools`（主城各区无三对口艺术比武对应校表），`art_biwu` 扩充至 **10 题（46 总选题 × 138 校验标题）**，90% 聚焦小升初无三对口核心战场。
   - **全门类通吃 + 合规培训转化**：覆盖美术书法、器乐、声乐、舞蹈、语言戏剧 5 大门类；突出**熟悉重庆教委赛事评分标准的专业师资团队 + 严控每期带练人数的小班精细化陪跑 + 1对1选目与考前全真模拟**；硬拦截 `包过 / 保过 / 包拿奖 / 100%获奖 / 直接加分 / 密考 / 点招 / 包进 / 进群 / 扣1`。
2. **「外层极简手绘抓人 (`doodle_hook_cover`)」×「内页 4 页硬核对照卡」**：
   - **图 1 封面**：大留白奶油米绿 / 暖燕麦 / 淡薄荷底 + 圆润手写粗体 `ZCOOL KuaiLe` 仅放 **1 句 10–18 字无三对口痛点发问** + 贴字手刷荧光笔 + 4 款定制蜡笔手绘插画（`image_library/doodles/`），零广告压迫感；
   - **图 2–5 内页**：自动匹配封面色系（奶油底配森林橄榄绿），彻底砍掉三对口无效行，直拆 4 类无三对口破局表 / 目标校艺术方向表 / 专业团队小班限额陪跑差距 / 自查与精准筛人提问。
3. **防降权稀疏挂群策略（`--group-policy sparse` 默认）**：
   - 每 3 篇仅第 3 篇挂载官方群卡片（`群资料领取`），前 2 篇极简手绘封面走纯自然流护权重；结尾精准提问筛线索（问：**两对口还是一对口？娃几年级？在练哪项艺术？**）。

---

## 4 步执行流（v3.2）

```bash
# 1. 抽取 v3.2 无三对口艺术比武选题（默认 --focus art_biwu，5图高点击多图）
python scripts/cq_edu_planner.py suggest --year 27 --focus art_biwu

# 2. 全量合规审计（标题 + 正文 + 5 页卡片 deck 全文字，100分过审）
python scripts/cq_edu_planner.py audit --draft examples/demo-v32-no-sanduikou-schools-5slides.json

# 3. 极速渲染 5 张 1080x1440 高清工具卡
python scripts/render_cq_deck.py --draft examples/demo-v32-no-sanduikou-schools-5slides.json --out-dir output/v32_slides --prefix demo

# 4. 批量发布（默认 --focus art_biwu + --group-policy sparse，不强行切初升高）
python D:\projects\xhs-all-in-one\scripts\publish_cq_edu_batch.py --count 3 --dry-run
```

## 目录索引
- [references/cq-art-biwu-matrix.md](./references/cq-art-biwu-matrix.md) — **v3.2 无三对口精准人群铁律 + 重点校公开合法路径 + 小班陪跑合规基线**
- [examples/demo-v32-no-sanduikou-schools-5slides.json](./examples/demo-v32-no-sanduikou-schools-5slides.json) — **v3.2「没三对口还能进哪些重点初中」5 图完整范例**
- [scripts/cq_edu_planner.py](./scripts/cq_edu_planner.py) — v3.2 抽签器（46 选题 × 138 标题，含 10 个无三对口 `art_biwu` 主线题）+ 全量合规审计
- [scripts/render_cq_deck.py](./scripts/render_cq_deck.py) — 9 套封面原型（主推 `doodle_hook_cover`）+ 5 图多页卡片渲染引擎
- [resources/2026-cq-parent-school-guide-whitepaper.md](./resources/2026-cq-parent-school-guide-whitepaper.md) — 2026 重庆择校白皮书（群文件承接资料）
