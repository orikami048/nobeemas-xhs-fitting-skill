# 重庆小升初 / 初升高择校 · 可复用利他图文 Skill（`xhs` 分支 v1.3）

> 🤖 **AI Agent / 新对话快速上手**：直接读取根目录 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可掌握分支定位、v1.3 对标万赞爆款的 27 年标题钩子公式、v1.2 合规群文件软钩子池与 2026 家长白皮书、3 大重庆实拍场景与合规预检命令（本分支仅存于 Git 仓库，**不挂载为本地全局 Skill**）。

本分支专注于**重庆本地小升初、初升高择校与升学规划的可复用小红书利他图文**，支持 **图文模式（默认）** 与 **纯文字模式（`--mode text_only`）**：

- **v1.3 新增 · 对标小红书万赞爆款的 27 年标题钩子引擎（默认 `--year 27` -> `27年 / 2027 / 27级 / 27届`）**：
  - 5 大爆款合规标题公式（必做不看后悔系列 / 一定要看打破信息差 / 给27级提几点血泪建议 / 强对比二选一 / 清醒大实话），25 选题内置 75 条预审 `<=20` 字标题；
  - `audit` 硬校验标题时间锚点与零外链 URL（拦截 `http://`、`utm_source`），并提醒优化偏平标题；
- **v1.2 保留 · 合规「主页群文件 / 官方群卡片自取」软钩子池（10 条防重）+ 2026 白皮书资料库**：
  - 仓库内置近 2 万字深度调研资料 [resources/2026-cq-parent-school-guide-whitepaper.md](./resources/2026-cq-parent-school-guide-whitepaper.md)；
  - 每篇抽签默认匹配 1 条 100% 过本地 `compliance.py` 100 分审核的自然软钩子，严禁 `进群`/`加群`/`免费领`/`私发`/`扣1`/`评论区留`。
- **3 大纯净重庆实拍图场景（Codex 原生生成 `1080×1440`）**：
  1. **重庆校园绿荫道 (`cq_campus_trees`)**：黄葛树/香樟林荫坡道 + 虚化教学楼，0 校牌文字/0 人脸隐私；
  2. **图书馆 / 自习室 (`cq_library_study`)**：安静原木长桌 + 虚化书架 + 空白网格本/荧光笔/台灯；
  3. **山城窗景书桌 (`cq_window_desk`)**：白纱帘阳台窗外虚化重庆山地高楼绿树 + 规划笔记本/清茶；
- **25 个随机利他选题（小升初 12 + 初升高 13，含 27 级美术特长生分段与提前批路径）× 3 口吻 × 5 版式 × 5 爆款标题公式**。

## 快速命令

```bash
# 1. 随机抽取 27 年爆款标题钩子 + 主题 + 重庆实拍场景 + 合规软钩子
python scripts/cq_edu_planner.py suggest --year 27
python scripts/cq_edu_planner.py suggest --year 27 --stage xiaoshengchu --scene cq_campus_trees

# 2. 调用本地 Codex 生成 3:4 重庆实拍图
python scripts/generate_cq_photo.py --scene cq_campus_trees --out output/campus.jpg
python scripts/generate_cq_photo.py --scene cq_library_study --out output/library.jpg
python scripts/generate_cq_photo.py --scene cq_window_desk --out output/desk.jpg

# 3. 封面轻后期（默认 clean 纯实拍无字；可选 title_bar 简洁标题条）
python scripts/render_cq_cover.py --image output/desk.jpg --style clean --out output/cover.jpg

# 4. v1.3 利他与合规预检（含年份锚点、零外链、软钩子与 compliance.py 100 分校验）
python scripts/cq_edu_planner.py audit --draft examples/demo-v13-viral-27-title-group-card.json
```
