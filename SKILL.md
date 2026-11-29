---
name: nobeemas-xhs-fitting
description: >-
  Generate high-stealth, zero-ad, brand-free Xiaohongshu (小红书) soft-sell seeding posts
  (隐形种草文案 / 软广) paired with comment-section conversion scripts (评论区小号提问 + 主号回复
  释放不到1000拿下 / 全国免费上门量体试穿 / 终生免费换新), powered by a 9-category 140+ viral
  topic bank and a 5D dynamic single-photo generator (different model/scene/lighting/pose/garment
  every post, NO medical/commercial text on cover images).
  Use whenever the user asks for 小红书软广, 隐形种草, 去广告化文案, 评论区埋钩子,
  身材管理器/塑身衣/显瘦内搭 C-end UGC notes, 美容院避坑维权流/备婚产后急救帖,
  or publishing organic stealth notes via local xhs-all-in-one.
---

# 小红书隐形种草软广全链路 Skill (v4.0 · `xhs-stealth-seeding`)

面向 **量体定制修身内搭（身材管理器/收腹内搭）** 的 **「主帖零商业感吃大盘自然流 + 评论区埋钩子精准收割 + 五维动态单图」** 可复用小红书运营 Skill。

核心架构：**「9 大板块 140+ 爆款话题库动态抽签 + 主帖纯 C 端软广（160–280 字 · 零品牌 · 零医疗/B端词 · 泛流量标签）+ 评论区小号/主号接力转化（不到 1000 拿下 / 全国免费上门试穿 / 终生免费换新）+ 五维动态无滤镜居家单图（图片绝不放商业/医疗词）」**。

---

## 核心软广铁律（每次执行必读）

1. **主帖与评论区严格分流（绝对不能串场）**：
   - **主帖只吃自然流**：严禁出现任何品牌名、城市名、`医疗/医用/塑形衣`、`燃脂/移脂/脂肪/掉秤`、`不到1000`、`终生免费换新`、`全国免费上门`、`源头厂`、`客服`、`包邮`、`无滤镜实拍/实拍`；
   - **产品隐形伪装**：正文一律口语化称为 **「专门量体做的内搭」「量体定制的修身内搭」「无痕收腹内搭」**，只写肉眼可见与身体可感的真实细节（`侧面薄一圈`、`小肚子稳稳收平`、`副乳收干净`、`坐下吃席不卷边不顶胃`）；
   - **转化全放评论区**：每篇草稿**必须配套 `comment_script`（`alt_question` 小号提问 + `main_reply` 主号回复）**，在主号回复里自然释放 **「不到 1000 就拿下了 + 全国女老师免费上门量体试穿 + 终生免费换新」**（仍保持 100 分合规，绝不写微信/vx/私信我/扣1）。
2. **图片上绝不放硬广/医疗字，且每篇换新模特/新场景/新风格**：
   - 每篇仅配 **1 张 3:4（`1080×1440`）无滤镜居家单图**；
   - `suggest` 自动按 **5 维防重变量（6 模特 × 7 居家场景 × 5 拍摄光线 × 5 匿名姿势 × 4 参考图款式）** 生成全新英文生图提示词 `ready_image_prompt`；
   - 封面单图默认 **`clean` 纯无字**，若需叠字也**只能放 1 句纯生活情绪吐槽**（如 `差点在美容院交3万8学费…`、`135斤试伴娘服气哭`），脚本内置硬拦截，严禁把 `医疗`/`塑形衣`/`不到1000`/`终生免费换新`/`免费上门`/品牌名 印到图上！
3. **9 大板块 140+ 话题库开箱复用**：
   - 全部 9 大类爆款标题沉淀在 [references/topic-bank.md](./references/topic-bank.md)（美容院维权揭黑 / 备婚婚礼急迫 / 产后宝妈 / 社交高光修身穿搭 / 避坑吐槽 / 拜拜肉 / 副乳 / 妈妈臀 / 大腿粗+肚子大）；
   - `suggest` 直接读取该文件防重抽签（支持 `--category <分类ID>` 指定赛道），后续往 `topic-bank.md` 追加任何新标题都会自动生效，零改代码即可复用！
4. **泛流量标签 + 全国大盘自然流**：
   - 仅使用穿搭/身材/场景泛流量标签（4–6 个，如 `#微胖穿搭` `#梨形身材穿搭` `#显瘦内搭` `#备婚日记` `#美容院避坑`），排除 B 端/工厂/品牌/城市标签，发布时 `location=None` 面向全国大盘。

---

## 端到端 6 步可复用执行流

### 第 1 步：话题库抽签 + 5 维动态生图提示词生成
运行 [scripts/history_and_preflight.py](./scripts/history_and_preflight.py)（不传 `--category` 时在 9 大板块间自动轮换防重）：
```bash
# 全 9 大板块自动避重抽签
python scripts/history_and_preflight.py suggest

# 或指定某个赛道（salon_expose / bridal_urgent / postpartum_mom / social_outfit / pitfall_rant / arm_flab / side_bust / mom_butt / thigh_belly）
python scripts/history_and_preflight.py suggest --category salon_expose
```
获取本次不撞车的：`topic_category`、`seed_title_inspiration`、`recommended_broad_tags`、5 维视觉参数与完整 `ready_image_prompt`。

### 第 2 步：写 160–280 字纯软广主帖 + 评论区埋钩子脚本 + 自动化硬预检
1. 读取 [v4.0 隐形种草软广文案引擎](./references/copywriting-templates.md)，将抽到的灵感标题微调为 **≤ 20 字强钩子标题**，写出 160–280 字零商业感主帖、4–6 个泛流量标签、以及配套的 `comment_script`（`alt_question` + `main_reply`），写入 `output/<run_id>/draft.json`（连同 `image_prompt` 与可选 `overlay_text`）。
2. 运行自动化双层硬预检（强制拦截主帖/封面里的商业词、医疗词、品牌词、生图描述词，同时校验评论区 `main_reply` 必须完整承接「不到 1000 + 免费上门 + 终生免费换新」且 100 分合规 + 实时话题全命中）：
```bash
python scripts/history_and_preflight.py audit --draft output/draft.json --check-topics
```

### 第 3 步：用 Codex 重绘全新 3:4 居家单图或从图片库零等待取图
1. **方式 A（推荐 · 批量/单张重绘并自动入图片库）**：运行 [scripts/image_library.py](./scripts/image_library.py)，自动按 5 维避重调用本地 Codex CLI 原生 `image_generation` 重绘不同模特、不同姿势、不同场景与光线的新图，裁为高清 `1080×1440` JPG 存入 `image_library/photos/` 并写入 `image_library/manifest.json`：
   ```bash
   # 生成 1 张（或 --count 5 批量扩充图片库）
   python scripts/image_library.py generate --count 1
   python scripts/image_library.py generate --count 5
   ```
2. **方式 B（图片库已有未使用图时 · 零等待防重取图）**：
   ```bash
   python scripts/image_library.py list
   python scripts/image_library.py pick --mark-used
   ```
3. **方式 C（单次自定义 5 维提示词直出）**：直接运行 [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) 传入 `--ref` 与自定义 `--prompt`；若内置 `image-generator` 或 `xhs-all-in-one` 图像模型有额度亦可无缝切换。

### 第 4 步：单图轻后期（默认 `clean` 纯无字，仅输出 1 张 `1080×1440` JPG）
运行 [scripts/render_single_shot.py](./scripts/render_single_shot.py)（内置硬拦截，严禁印医疗/价格/品牌词到图上）：
```bash
# 推荐：纯无字高隐蔽度居家照
python scripts/render_single_shot.py --image ./output/run1/raw_realshot.png --style clean --out ./output/run1/note_single.jpg

# 或仅叠 1 句纯情绪吐槽短句
python scripts/render_single_shot.py \
  --image ./output/run1/raw_realshot.png \
  --style sticker_tag \
  --headline "差点在美容院交3万8学费…" \
  --out ./output/run1/note_single.jpg
```

### 第 5 步：联动本地 `xhs-all-in-one` 全国自然流直发与验真
1. 复制最终 **1 张图片** 至 `D:\projects\xhs-all-in-one\backend\app\storage\media\<unique_name>.jpg`。
2. 调用 `create_direct_publish_job(..., asset_paths=[single_img], location=None, is_private=False, auto_publish=True)` 发布**纯软广主帖**（不含 `comment_script`），并调用 `api.get_posted_notes_page()` 验真 `external_note_id`。

### 第 6 步：登记防重台账 + 输出评论区埋钩子脚本落子转化
1. 登记 9 大话题与 5 维视觉台账：
```bash
python scripts/history_and_preflight.py record \
  --topic-category salon_expose \
  --seed-title "差点在美容院花8千办卡，还好闺蜜一个电话拦住了我" \
  --garment-style champagne_3pc \
  --model-archetype postpartum_mom_32 \
  --realshot-scene bedroom_mirror_selfie \
  --photo-style warm_home_evening \
  --pose-angle mirror_phone_hide_face \
  --overlay-style clean \
  --title "差点在美容院刷走3万8，还好闺蜜拦住了" \
  --body-len 228 \
  --note-id <external_note_id>
```
2. 向运营者输出本次配套的 **`comment_script`（小号提问 + 主号回复）**，发帖后 5–15 分钟内在评论区落子，承接全国私信按 [评论区与全国上门私信 SOP](./references/natural-traffic-and-dm-playbook.md) 执行。

---

## 目录索引
- [references/topic-bank.md](./references/topic-bank.md) — 9 大板块 140+ 爆款标题话题库（可直接追加扩充，`suggest` 动态读取）
- [references/copywriting-templates.md](./references/copywriting-templates.md) — `xhs-stealth-seeding` 隐形种草软广结构、产品伪装词库、泛流量标签与评论区埋钩子模板
- [references/image-prompts.md](./references/image-prompts.md) — 五维动态单图生图规范（6 模特 × 7 场景 × 5 风格 × 5 姿势 × 4 款式参考图）
- [references/natural-traffic-and-dm-playbook.md](./references/natural-traffic-and-dm-playbook.md) — 评论区黄金落子节奏与全国免费上门私信 4 步承接 SOP
- [scripts/history_and_preflight.py](./scripts/history_and_preflight.py) — 话题库抽签 / 5 维提示词生成器 / 主帖零广+评论转化双层硬审计 / 台账
- [scripts/image_library.py](./scripts/image_library.py) — 5 维可复用图片库管理与批量 Codex 生图入库工具（`generate --count N` / `pick --mark-used` / `list` / `import`）
- [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) — 本地 Codex CLI 原生 `image_generation` 桥接脚本（传 5 维提示词 + 款式参考图，自动重绘不同模特/姿势/场景/光线新图）
- [image_library/manifest.json](./image_library/manifest.json) — 已重绘沉淀的高清 `1080×1440` 居家试穿图库清单（含 5 维标签与使用次数防重）
- [scripts/render_single_shot.py](./scripts/render_single_shot.py) — 单张 3:4 居家实拍轻后期（内置封面去硬广/去医疗词硬拦截）
- [examples/demo-salon-expose.json](./examples/demo-salon-expose.json) — v4.0 范例 1：美容院天价避坑维权流（含评论区转化脚本）
- [examples/demo-bridal-urgent.json](./examples/demo-bridal-urgent.json) — v4.0 范例 2：备婚 48 小时急救流（含评论区转化脚本）
