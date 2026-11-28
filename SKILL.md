---
name: nobeemas-xhs-fitting
description: >-
  Generate 100%-compliant Xiaohongshu (Little Red Book) copywriting, 3:4 quiet-luxury
  visual assets, carousel info-cards, Juguang local lead-gen keywords, and free
  in-home fitting screening scripts for nobeemas (璐比玛斯) bespoke adjustment lingerie
  across tier-1/new-tier-1 Chinese cities (杭州、宁波、深圳、佛山、成都、厦门、青岛、长沙).
  Use this skill whenever the user asks to create XHS promo notes, generate 3:4
  fitting visuals/cards, localize city-specific posts, audit underwear ad compliance,
  or publish bespoke lingerie demos to Xiaohongshu.
---

# Nobeemas (璐比玛斯) 小红书免费上门量体定制运营 Skill

将高客单调整型内衣（nobeemas 璐比玛斯高端定制线）的**「完全免费 · 女性资深量体师上门 1对1 量体试穿」**业务，转化为小红书 100 分绿灯合规图文笔记、3:4 高定视觉图卡与本地客资转化闭环的标准工作流。

## 核心业务铁律（执行任何步骤前必读）

1. **降维转化**：线上不直接卖数千元内衣，只卖低门槛钩子——**「同城女性资深量体师免费上门 1对1 量体与版型试穿（明码标价、不强推不办卡、可只测不买）」**。
2. **避开线上标品比价坑**：标题与首图聚焦**“女性量体师免费上门 + 私人定制服务 + 穿衣轮廓改善”**；品牌名（`nobeemas 璐比玛斯高端定制线`）仅在正文合规背书及聚光搜索词后台承接，避免用户去淘宝搜出百元通码串货款产生误解。
3. **零露肤 + 零违禁词（100 分绿灯标准）**：
   - **画面**：严禁真人只穿内衣特写胸部/副乳前后对比；一律使用**高定工具箱与面料静物、干练职业装女量体师形象、全穿衣修身针织衫/礼服轮廓、干货排版图文卡**。
   - **文案**：严禁出现医疗/疗效暗示（脂肪流体力学、移动脂肪、锁脂、丰胸、治下垂、矫正驼背）、极限词（最、第一、顶级、绝对、完美、100%）、诱导互动/暗号（点赞、收藏、评论区扣 1）及站外导流（微信、加 V、vx、手机号、淘宝）。
4. **免费上门防空跑筛客**：正文自然透出**“千元级至套装定制档位 + 后期体型变化调码售后”**，并配合私信「问区域 + 问痛点 + 温和透价」三步筛选后再排线派单。

---

## 标准执行步骤

### 第 1 步：确定投放城市与人群切片
- 首批 8 个高 ROI 核心城市：**杭州、宁波、深圳、佛山、成都、厦门、青岛、长沙**。
- 为本次笔记选定 1 个投放模式（**8 城通发版** 或 **单城深耕版**）与 1 个主打痛点切片：
  1. 产后恢复期妈妈（居家不便出门、胸型变化）
  2. 大胸 / 副乳明显（实体店难选码、穿修身衣显壮）
  3. 备婚新娘 / 旗袍礼服穿搭（急需服帖版型支撑）
  4. 忙碌职场女性 / 老板娘（重私密、省心、长期耐穿）

### 第 2 步：生成 100 分绿灯合规文案
- 读取 [文案模板与违禁词平替库](./references/copywriting-templates.md)。
- 严格校验输出满足：
  - **标题 ≤ 20 个字**（小红书硬限制），含「城市/8城 + 女性量体师免费上门 + 痛点/结果」。
  - **正文 500–850 字**（加上话题标签后严格 ≤ 1000 字），包含：痛点共鸣 $\rightarrow$ 多维测量专业差异 $\rightarrow$ 免费上门透明流程（安全/不强推）$\rightarrow$ 千元级高定定位筛客 $\rightarrow$ 合规自然交流结尾。
  - **话题标签 5–7 个**，无诱导/导流词。

### 第 3 步：生成 3:4 配图（AI 底图 + 自动化高定图文卡）
- **方式 A（AI 生图）**：从 [3:4 高定视觉生图提示词库](./references/image-prompts.md) 选择对应风格提示词，生成纯净无文字 3:4 暖白/香槟金高定摄影底图。
- **方式 B（一键批量合成 3 张 1080×1440 图文卡，推荐）**：运行 [scripts/render_carousel.py](./scripts/render_carousel.py)，自动将纯净底图合成带高定排版封面的 3 连图卡（封面 + 免费上门透明流程卡 + 通码 vs 定制避坑卡）：
  ```bash
  # 生成 8 城通发版 3 张图卡
  python scripts/render_carousel.py --out-dir ./output/8cities

  # 生成单城深耕版（例如：杭州 / 深圳 / 成都）
  python scripts/render_carousel.py --city 杭州 --out-dir ./output/hangzhou
  ```
- **验收**：确认输出目录下存在 `slide1_cover.png`、`slide2_process.png`、`slide3_guide.png`，分辨率均为 `1080x1440`（3:4 比例）且无乱码裁切。

### 第 4 步：发布至小红书（适配 Spider_XHS Operations）
- 参考实测已跑通示例 [examples/demo-8cities-note.json](./examples/demo-8cities-note.json)。
- 在本地 `Spider_XHS Operations` 发布中心（`/platforms/xhs/publish`）点击 **`📝 新建图文并直发`**：
  1. 填入标题、正文、标签，点击对应城市胶囊填入地点定位，按 `1 -> 2 -> 3` 顺序选中生成的 3 张图卡；
  2. 首条测款可先选「私密」确认成片，确认无误直接选「公开」并点击 **`⚡ 一键校验并直发小红书`**（对应 `POST /api/publish/jobs/direct-create`）；
  3. 若账号首次触发小红书 `HTTP 461` 安全验证，切到 **`🚀 MCP 防封环境全自动发布`** 在可见浏览器中手动扫码/划滑块完成一次验证后，API 直发即可恢复秒发。

### 第 5 步：配置同城聚光投流与私信筛客
- 读取 [8 城聚光投流与私信防空跑 SOP](./references/juguang-and-dm-playbook.md)，按城市配置 4 层搜索词矩阵（信息流 50% + 搜索 50%，仅圈核心高消费区/月子中心 10–15 公里）及客服 3 分钟秒回筛客话术。

---

## 目录索引
- [references/image-prompts.md](./references/image-prompts.md) — 4 套 0 露肤高定 3:4 AI 生图提示词与审核避坑清单
- [references/copywriting-templates.md](./references/copywriting-templates.md) — 8 城通发版 + 单城模板 + 4 类人群切片 + 违禁词平替表
- [references/juguang-and-dm-playbook.md](./references/juguang-and-dm-playbook.md) — 8 城选城梯度、聚光搜索词矩阵与免费上门防空跑私信 SOP
- [scripts/render_carousel.py](./scripts/render_carousel.py) — Python Pillow 3:4 小红书图文卡一键生成脚本（支持单城与多城批量）
- [resources/cover_base_kit.jpg](./resources/cover_base_kit.jpg) — 暖白香槟金高定量体工具箱纯净底图
- [examples/demo-8cities-note.json](./examples/demo-8cities-note.json) — 实测过审发布的完整笔记载荷样例
