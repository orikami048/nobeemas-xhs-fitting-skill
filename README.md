# nobeemas-xhs-fitting-skill

面向 **nobeemas（璐比玛斯）高端调整型内衣「女性量体师免费上门定制」** 业务的小红书内容生产、3:4 高定图文卡合成与本地客资转化 Skill。

> 本 Skill 内的核心图文模板与 3:4 视觉套图已通过小红书官方合规审查（100 分绿灯）并实测发布过审（`tab_status=1`）。

## 包含内容

```text
nobeemas-xhs-fitting-skill/
├── SKILL.md                               # Agent Skill 核心工作流与业务合规铁律
├── references/
│   ├── image-prompts.md                   # 4 套 0 露肤高定 3:4 AI 生图提示词 + 负向词
│   ├── copywriting-templates.md           # 8 城通发版 / 单城模板 / 4 人群切片 / 违禁词平替表
│   └── juguang-and-dm-playbook.md         # 8 城聚光搜索词矩阵 + 免费上门防空跑私信话术
├── scripts/
│   └── render_carousel.py                 # 一键生成 1080×1440 (3:4) 3 连高定小红书图文卡
├── resources/
│   └── cover_base_kit.jpg                 # 高定量体工具箱纯净底图
└── examples/
    ├── demo-8cities-note.json             # 实测发布成功的 JSON 载荷模板
    ├── slide1_cover.png                   # 8 城 Demo 封面图样例
    ├── slide2_process.png                 # 免费上门透明全流程卡样例
    └── slide3_guide.png                   # 通码 vs 定制避坑对比卡样例
```

## 快速使用

### 1. 一键生成单城或 8 城 3:4 小红书图文卡
需要 Python 3.10+ 与 `Pillow`（`pip install pillow`）：

```bash
# 生成 8 城通发版 3 张图卡
python scripts/render_carousel.py --out-dir ./output/8cities

# 生成单城独立版（如杭州、深圳、成都等）
python scripts/render_carousel.py --city 杭州 --out-dir ./output/hangzhou

# 一次性批量生成全部 8 个城市的独立图卡
python scripts/render_carousel.py --batch-8-cities --out-dir ./output/batch
```

### 2. 挂载为 Antigravity / 项目 Skill
- **全局挂载**（所有会话自动发现）：将本仓库克隆或复制到 `~/.gemini/config/skills/nobeemas-xhs-fitting/`
- **项目级挂载**（如 `Spider_XHS` 项目）：克隆到 `<project_root>/skills/nobeemas-xhs-fitting/` 或 `.agents/skills/nobeemas-xhs-fitting/`
