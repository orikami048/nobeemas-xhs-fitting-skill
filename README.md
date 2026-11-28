# 免费上门试用｜美容院同款璐比玛斯小红书自动推流 Skill (v2.1)

面向 **高端美容院同款 · nobeemas（璐比玛斯）定制内衣「女性量体师免费上门试用 / 试穿」** 业务的小红书**每次不重样（吸睛标题 + 动态文案 + 动态 AI 生图 + 多皮肤图卡）**全自动生产与发布 Skill。

> 本 Skill 的 8 城版与佛山「美容院同款 · 璐比玛斯定制款」版均已通过本地 `compliance.py` 100 分绿灯校验，并在小红书实测带城市 POI 公开过审（`tab_status=1`）。

## 核心升级亮点
- **吸睛标题强钩子**：内置 8 套严格 ≤ 20 字的高点击标题公式，直打「**免费上门试用 / 试穿**」「**璐比玛斯定制款**」「**美容院同款**」「**不办美容院大卡**」，同时 100% 避开`免费送/领`违规红线。
- **每次文字不重样**：内置 `scripts/history_and_preflight.py`，自动读取本机 `D:\projects\xhs-all-in-one\data\spider_xhs.db` + `history/published_log.jsonl`，排除近期用过的视角、痛点、标题句式、AI 场景与配色，防止账号被判重复搬运限流。
- **每次图片不重样**：支持先现写全新 0 露肤 3:4 提示词调用内置生图工具产出新图，再由升级版 `scripts/render_carousel.py` 配合 **4 套静奢配色皮肤**（`ivory_gold` / `french_mocha` / `rose_taupe` / `pearl_noir`）、**3 种图组版式**（含 AI 实景图混排 `hybrid_photo`）与 **JSON 自定义卡片文案**渲染独一无二的 1080×1440 套图。
- **强化「美容院同款 + 璐比玛斯定制款」转化反差**：标题直出高点击核心词，正文主打「不用办美容院几万块大卡，在家免费体验同款版型与 1对1 量体」。
- **深度联动 `xhs-all-in-one`**：内置 `D:\projects\xhs-all-in-one\start_xhs.bat` 启动路径、本地 `compliance.py` 100 分预检、小红书真实话题 `get_topic()` 命中检查与城市 POI 绑定发布。

## 目录结构

```text
nobeemas-xhs-fitting-skill/
├── SKILL.md                               # Agent Skill v2.0 端到端 6 步工作流
├── README.md                              # 使用文档与 CLI 命令速查
├── references/
│   ├── copywriting-templates.md           # 4 视角文案引擎 + 6 套吸睛标题 + 8 城本地化 + 合规词库
│   ├── image-prompts.md                   # 每次不重样的 4 维动态 3:4 生图提示词矩阵（0 露肤）
│   └── juguang-and-dm-playbook.md         # 8 城聚光投流词矩阵（含美容院同款词层）+ 私信筛客 SOP
├── scripts/
│   ├── history_and_preflight.py           # 查重抽签 / 100分合规预检 / 真实话题校验 / 发帖台账
│   └── render_carousel.py                 # 4 套配色 × 3 种版式 × JSON自定义文案的 3:4 图卡渲染器
├── resources/
│   └── cover_base_kit.jpg                 # 离线兜底纯净底图（在线优先用动态 AI 新生图）
└── examples/
    ├── demo-foshan-salon-note.json        # 佛山「美容院同款·璐比玛斯定制款」实测公开过审范例
    ├── demo-8cities-note.json             # 8 城通发版实测过审范例
    ├── custom-cards-example.json          # 动态自定义卡片文案 JSON 样例
    ├── slide1_cover.png
    ├── slide2_process.png
    └── slide3_guide.png
```

## 快速命令速查

需要 Python 3.10+ 与 `Pillow`（`pip install pillow`）：

```bash
# 1. 查历史发帖并抽取本次不重样的（视角 × 痛点 × AI图风 × 配色 × 版式）
python scripts/history_and_preflight.py suggest --city 佛山

# 2. 对新写好的 JSON 稿件做 100 分合规 + 字数 + 查重 + 小红书真实话题校验
python scripts/history_and_preflight.py audit --draft examples/demo-foshan-salon-note.json --check-topics

# 3. 换肤 + 自定义 JSON 文案 + AI 实景混排生成 3:4 套图（4 皮肤可选：ivory_gold / french_mocha / rose_taupe / pearl_noir）
python scripts/render_carousel.py \
  --city 佛山 \
  --theme french_mocha \
  --layout editorial_qa \
  --card-config examples/custom-cards-example.json \
  --out-dir ./output/foshan_mocha

# 4. 登记发布台账（供下次调用自动避重）
python scripts/history_and_preflight.py record \
  --city 佛山 --persona kos_fitter --pain salon_no_card \
  --image-scene atelier_kit --theme ivory_gold --layout 3card \
  --title "璐比玛斯定制款！佛山美容院同款免费上门试" \
  --note-id 6b0a7e20000000002a02813c
```

## 挂载与本地发布联动
- **全局挂载（所有会话自动发现）**：同步至 `C:\Users\kami\.gemini\config\skills\nobeemas-xhs-fitting\`
- **本地小红书平台一键启动**：运行 `D:\projects\xhs-all-in-one\start_xhs.bat`（后端 `8000` + 前端 `5173`，发布中心 `http://127.0.0.1:5173/platforms/xhs/publish`）
