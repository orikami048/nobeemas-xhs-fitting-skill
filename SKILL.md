---
name: cq-edu-xhs-text
description: >-
  Chongqing No-三对口 Dual-Stage (幼升小 + 小升初 ONLY) Art-Biwu Multi-Slide Xiaohongshu Skill
  (`xhs` branch v3.3, repo-only). Strictly focused on TWO stages ONLY — 重庆幼升小 (幼儿园中大班)
  and 重庆小升初 (小学 3–6 年级) — for families WITHOUT 三对口 (两对口/一对口/落户年限不够/随迁),
  actively filtering out 三对口 families. Answers high-intent search queries ("没有三对口怎么进
  热门小学/重点初中") and converts to compliant small-group art enlightenment & official competition
  coaching (才艺大赛/艺术展演/艺术活动月). Features minimalist hand-drawn doodle hook covers
  (`doodle_hook_cover` + 4 custom doodles + ZCOOL KuaiLe font) paired with 4 dense inner utility
  slides, strict compliance gates, and `--group-policy sparse`.
  Use whenever the user asks for 重庆幼升小没三对口攻略, 重庆小升初艺术比武图文, 没有三对口怎么进重庆好学校,
  or invoking the `xhs` branch.
---

# 重庆「无三对口 · 幼升小/小升初专业陪跑团队」高转化多图 Skill（`xhs` 分支 v3.5）

本 Skill 仅维护在 `orikami048/nobeemas-xhs-fitting-skill` 仓库的独立 **`xhs` 分支**（**不挂载为本地全局 Skill**）。

---

## v3.5 核心升级（75% 专业陪跑秀肌肉 + 高上岸率拆解 × 篇篇现画插画）

1. **内容重心彻底转向「专业陪跑团队 + 高上岸率」第一人称获客**：
   - 不再做冷冰冰的第三方政策科普！以**我们重庆无三对口（幼升小 + 小升初）专业陪跑团队**第一人称发声，75% 篇幅硬核展示团队专业度（本地深耕教研 + 1对1摸底定方案 + 严控每期带练名额 + 每周一对一纠偏 + 赛前多轮全真模拟）与**往届陪跑高上岸率/高稳定拿奖表现**；
   - 合规表达护账号：突出「陪跑上岸率高 / 拿奖很稳 / 少走弯路」，同时硬拦截 `包过 / 保进 / 包上岸 / 100%上岸 / 100%获奖 / 最好 / 第一名 / 密考 / 点招 / 进群 / 扣1 / 私信我`。
2. **篇篇全新现画手绘插画（`scripts/generate_cq_doodle.py`，`--doodle-mode fresh` 默认开启）**：
   - 每发一篇 `doodle_hook_cover` 实时调用 Codex 现画 1 张全新纯白底蜡笔手绘插画并自动去灰边裁切溶底，彻底杜绝主页复图降权。
3. **双学段严格收口（`art_biwu` = 6 题幼升小 + 10 题小升初，共 16 题；0 题初升高）**：
   - **板块一：重庆幼升小（幼儿园中大班，5 题）**——专打无三对口（两对口/一对口/年限不够/随迁）：拆解「没三对口还能进哪些好小学」「4 类无三对口入学核查表」「民办摇号 vs 统筹真相」「大班专业规范艺术启蒙 vs 涂鸦兴趣班」「5 大艺术门类选哪项」。
   - **板块二：重庆小升初（小学 3–6 年级，9 题）**——专打无三对口不想硬赌摇号：拆解「没三对口还能进哪些重点初中/七龙珠」「各区艺术比武对应校表」「4 类无三对口破局全表」「官方赛事真假清单」「兴趣班 vs 小班冲奖训练」「考级 vs 官方奖状真相」「3–6 年级备赛清单」。
   - **人群铁律**：有三对口划片稳进的家庭不会来找资源，封面、正文与表格彻底过滤三对口无效科普；全门类通吃（美术书法/器乐/声乐/舞蹈/朗诵）+ 合规切入「专业团队严控人数小班陪跑」；硬拦截 `包过 / 保过 / 包拿奖 / 100%获奖 / 直接加分 / 密考 / 点招 / 包进 / 买学位 / 进群 / 扣1`。
2. **「外层极简手绘抓人 (`doodle_hook_cover`)」×「内页 4 页硬核对照卡」**：
   - **图 1 封面**：奶油米绿 / 暖燕麦 / 淡薄荷大留白底 + 圆润手写粗体 `ZCOOL KuaiLe` 10–18 字无三对口发问 + 贴字手刷荧光笔 + 4 款定制蜡笔插画；
   - **图 2–5 内页**：匹配封面森林橄榄/暖琥珀/深青绿配色，砍掉三对口废话行，直接给两对口/一对口/年限不够/随迁家庭可收藏对照表 + 精准筛人提问。
3. **防降权稀疏挂群（`--group-policy sparse` 默认）**：每 3 篇自动均衡覆盖「幼升小 + 小升初」，前 2 篇手绘封面走纯自然流护权重，第 3 篇挂官方群卡片（`群资料领取`）。

---

## 4 步执行流（v3.3）

```bash
# 1. 抽取 v3.3 无三对口双主线选题（仅幼升小/小升初，可加 --stage youshengxiao 或 xiaoshengchu）
python scripts/cq_edu_planner.py suggest --year 27 --focus art_biwu

# 2. 全量合规审计（幼升小 / 小升初 5 页完整样张均 100/100 过审）
python scripts/cq_edu_planner.py audit --draft examples/demo-v33-ysx-no-sanduikou-5slides.json
python scripts/cq_edu_planner.py audit --draft examples/demo-v32-no-sanduikou-schools-5slides.json

# 3. 极速渲染 5 张 1080x1440 高清工具卡
python scripts/render_cq_deck.py --draft examples/demo-v33-ysx-no-sanduikou-5slides.json --out-dir output/v33_slides --prefix demo

# 4. 批量发布（自动均衡抽幼升小 + 小升初，0 初升高）
python D:\projects\xhs-all-in-one\scripts\publish_cq_edu_batch.py --count 3 --dry-run
```

## 目录索引
- [references/cq-art-biwu-matrix.md](./references/cq-art-biwu-matrix.md) — **v3.3 幼升小+小升初无三对口人群铁律 + 重点校合法路径 + 小班陪跑合规基线**
- [examples/demo-v33-ysx-no-sanduikou-5slides.json](./examples/demo-v33-ysx-no-sanduikou-5slides.json) — **v3.3 幼升小「没三对口能进哪些好小学」5 图范例**
- [examples/demo-v32-no-sanduikou-schools-5slides.json](./examples/demo-v32-no-sanduikou-schools-5slides.json) — **v3.2 小升初「没三对口能进哪些重点初中」5 图范例**
- [scripts/cq_edu_planner.py](./scripts/cq_edu_planner.py) — v3.3 抽签器（51 选题 × 153 标题，含 14 个 `art_biwu` 幼升小/小升初主线题）+ 全量合规审计
- [scripts/generate_cq_doodle.py](./scripts/generate_cq_doodle.py) — **v3.4 篇篇 AI 现画全新纯白底蜡笔手绘插画 + 自动去灰边裁切引擎**
- [scripts/render_cq_deck.py](./scripts/render_cq_deck.py) — 9 套封面原型（主推 `doodle_hook_cover`）+ 5 图多页卡片渲染引擎
- [resources/2026-cq-parent-school-guide-whitepaper.md](./resources/2026-cq-parent-school-guide-whitepaper.md) — 2026 重庆择校白皮书（群文件承接资料）
