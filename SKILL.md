---
name: nobeemas-xhs-fitting
description: >-
  Generate Xiaohongshu (小红书) compliant, brand-free professional fitting-advisor guides
  (坦荡专业干货流 · 防隐藏卖家/伪装买家风控) with 3 mandatory product/service/price anchors:
  (1) comfort & non-itchy fabric so users can wear long-term ("衣服要穿得久才有效果，绝不能刺人"),
  (2) 1-on-1 fitting specialist guidance to shorten results timeline ("避免自己随便买拉长改变周期"),
  and (3) transparent value-tier pricing ("单件文胸/腰夹/裤子 200-300元、三件套 1000左右性价比超高"),
  paired with comment Q&A (全国免费上门量体试穿 + 终生免费换新), a 9-category 139-title topic bank,
  and a Codex CLI 5D dynamic photo generator & reusable image library.
  Use whenever the user asks for 小红书干货文案, 防隐藏卖家限流, 塑身内搭/三件套/腰夹选品指南,
  Codex 5D 生图/图片库扩库, or publishing via local xhs-all-in-one.
---

# 小红书坦荡专业干货流 × 三大锚点 × Codex 图片库 Skill (v5.0)

面向 **量体定制修身内搭（单件文胸/腰夹/裤子 & 三件套）** 垂类账号的 **「防“隐藏卖家/伪装买家”限流 + 三大核心产品服务价格锚点 + Codex 5 维可复用图片库」** 小红书全自动内容与直发 Skill。

> **为什么升级到 v5.0？**
> 小红书审核严打垂类账号**“故意隐藏卖家身份、以第一人称买家口吻描述消费体验、虚构美容院经历、前后对比故事、伪装消费者求助”**。v5.0 全面切换为 **「坦荡专业选品干货 / 搭配顾问视角」**，既 0 违规拿自然流，又精准植入**舒适度、1对1 老师指导、单件/三件套价位**三大转化锚点！

---

## 核心铁律（每次执行必读）

1. **坦荡专业顾问视角（彻底杜绝「隐藏卖家 / 伪装买家」限流）**：
   - 严禁装路人写“我买过/踩雷过四五条/昨天去美容院报警/姐妹帮选/求推荐”等虚构消费故事；
   - 统一以 **「身材搭配顾问 / 量体选品行内人」** 客观拆解身材误区、舒适度原理、价位档次与款式匹配，自然建立专业信任。
2. **每篇正文必自然融入「三大核心锚点」（200–320 字，硬上限 380 字）**：
   - **① 舒适度锚点**：强调 **「衣服要穿得久才有效果」**，尤其三件套必须重舒适度、亲肤**不刺人**、透气不勒胃不卷边；面料刺皮肤根本穿不住，买回来全白搭。
   - **② 1对1 老师服务锚点**：点破 **「自己随便买一条没有详细的 1对1 老师量体与穿戴指导，不仅容易选错码，改变周期还会被拉长」**（自然影射找专业老师 1对1 服务）。
   - **③ 精准产品与价格锚点**：避开几十块刺人通码和美容院几千上万高溢价，客观给出黄金性价比区间——**单件（文胸 / 腰夹 / 裤子）200–300 元、三件套 1000 左右性价比超高**（注意严禁用“最高”，改用“超高/超稳”过广告法）。
3. **品牌归零 + 无医疗词 + 无生图元词 + 单图封面干净**：
   - 全稿（标题、正文、话题、封面叠字、评论答疑）**严禁提及任何品牌名**、**严禁城市名**、**严禁医疗/医用/燃脂/脂肪/移脂/掉秤**、**严禁把“无滤镜实拍/实拍”写入文案**；
   - 每篇仅配 **1 张 `1080×1440`（3:4）居家试穿单图**，优先 `clean` 纯无字，叠字严禁放医疗/价格/品牌词。
4. **评论区坦荡顾问答疑（`comment_script`）**：
   - 每篇必配 `reader_question` + `advisor_reply`，坦荡答疑释放 **「全国女老师 1对1 免费上门量体试穿感受舒适度不刺人 + 单件 200-300 / 三件套 1000 左右 + 终生免费换新」**（严禁微信/vx/私信我/扣1）。

---

## 端到端 6 步可复用执行流

### 第 1 步：话题库抽签 + 顾问切入视角 + 5 维动态生图提示词
```bash
python scripts/history_and_preflight.py suggest
# 或指定赛道（mom_butt / postpartum_mom / side_bust / bridal_urgent / thigh_belly / arm_flab / social_outfit / pitfall_rant / salon_expose）
python scripts/history_and_preflight.py suggest --category mom_butt
```

### 第 2 步：写 200–320 字坦荡专业干货正文 + 自动化硬预检
1. 读取 [v5.0 坦荡专业干货引擎](./references/copywriting-templates.md)，按抽签的 `advisor_angle` + 身材主题写出 ≤20 字干货标题、200–320 字含三大锚点正文、4–6 个泛流量标签与 `comment_script`，写入 `draft.json`。
2. 运行自动化硬预检（自动拦截“隐藏卖家/伪装买家”高危句式、校验三大锚点齐全、100 分合规、0 品牌词、单图与实时话题全命中）：
```bash
python scripts/history_and_preflight.py audit --draft output/draft.json --check-topics
```

### 第 3 步：用 Codex 重绘全新 3:4 单图或从图片库防重取图
```bash
# 方式 A：批量/单张调用本地 Codex CLI 原生生图额度扩充图片库（5 维自动避重）
python scripts/image_library.py generate --count 1
python scripts/image_library.py generate --count 5

# 方式 B：从已有图片库零等待挑选最少使用的新图
python scripts/image_library.py list
python scripts/image_library.py pick --mark-used
```

### 第 4 步：单图轻后期（默认 `clean` 纯无字，输出唯一 1 张 `1080×1440` JPG）
```bash
python scripts/render_single_shot.py \
  --image ./image_library/photos/lib_001_black_corset_3pc_walkin_closet_wood.jpg \
  --style clean \
  --out ./output/run1/note_single.jpg
```

### 第 5 步：联动本地 `xhs-all-in-one` 全国自然流直发与验真
1. 复制最终 **1 张图片** 至 `D:\projects\xhs-all-in-one\backend\app\storage\media\<unique_name>.jpg`。
2. 调用 `create_direct_publish_job(..., asset_paths=[single_img], location=None, is_private=False, auto_publish=True, skip_compliance=False)` 同步入库并公开直发，调用 `api.get_posted_notes_page()` 验真。

### 第 6 步：登记防重台账 + 评论区坦荡答疑与私信承接
```bash
python scripts/history_and_preflight.py record \
  --topic-category mom_butt \
  --advisor-angle guide_3pitfalls \
  --garment-style black_teal_bodysuit \
  --model-archetype curvy_busty_35 \
  --realshot-scene sunny_balcony_curtain \
  --photo-style soft_overcast_pastel \
  --pose-angle three_quarter_side_waist \
  --overlay-style clean \
  --title "瘦到110斤还显妈妈臀？3个选款误区别踩" \
  --body-len 286 \
  --note-id <external_note_id>
```
评论区与私信话术按 [v5.0 坦荡答疑与全国上门私信 SOP](./references/natural-traffic-and-dm-playbook.md) 执行。

---

## 目录索引
- [references/copywriting-templates.md](./references/copywriting-templates.md) — v5.0 坦荡专业干货引擎 + 舒适度/1对1老师/价格三大锚点 + 防隐藏卖家红线对照表
- [references/topic-bank.md](./references/topic-bank.md) — 9 大板块 139 条身材与穿搭痛点灵感库（`suggest` 动态读取）
- [references/image-prompts.md](./references/image-prompts.md) — 五维动态单图生图规范与 Codex 执行指南
- [references/natural-traffic-and-dm-playbook.md](./references/natural-traffic-and-dm-playbook.md) — 评论区坦荡顾问答疑 + 全国免费上门（单件 2-3 百 / 三件套 1000 左右 + 终生免费换新）私信 SOP
- [scripts/history_and_preflight.py](./scripts/history_and_preflight.py) — 防隐藏卖家风控校验 / 三大锚点必检 / 5 维提示词抽签 / 100 分合规与实时话题审计
- [scripts/image_library.py](./scripts/image_library.py) & [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) — Codex 批量重绘与 5 维图片库管理器
- [image_library/manifest.json](./image_library/manifest.json) — 首批 5 张已验证 Codex 高清居家单图库
- [scripts/render_single_shot.py](./scripts/render_single_shot.py) — 单张 `1080×1440` 轻后期（硬拦截硬广/医疗/价格叠字）
- [examples/demo-mom-butt-guide.json](./examples/demo-mom-butt-guide.json) — v5.0 范例 1：瘦到 110 斤妈妈臀 3 个选款误区（可直接用于修改复审！）
- [examples/demo-price-comfort-guide.json](./examples/demo-price-comfort-guide.json) — v5.0 范例 2：单件 200-300 / 三件套 1000 左右 + 舒适度与 1对1 老师指导选品指南
