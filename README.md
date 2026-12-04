# 重庆小升初 / 初升高择校 · 可复用利他图文 Skill（`xhs` 分支 v1.1）

> 🤖 **AI Agent / 新对话快速上手**：直接读取根目录 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可掌握分支定位、3 大重庆实拍场景、Codex 生图脚本与合规预检命令（本分支仅存于 Git 仓库，**不挂载为本地全局 Skill**）。

本分支专注于**重庆本地小升初、初升高择校与升学规划的可复用小红书利他图文**，支持 **图文模式（默认）** 与 **纯文字模式（`--mode text_only`）**：

- **3 大纯净重庆实拍图场景（Codex 原生生成 `1080×1440`）**：
  1. **重庆校园绿荫道 (`cq_campus_trees`)**：黄葛树/香樟林荫坡道 + 虚化教学楼，0 校牌文字/0 人脸隐私；
  2. **图书馆 / 自习室 (`cq_library_study`)**：安静原木长桌 + 虚化书架 + 空白网格本/荧光笔/台灯；
  3. **山城窗景书桌 (`cq_window_desk`)**：白纱帘阳台窗外虚化重庆山地高楼绿树 + 规划笔记本/清茶；
- **24 个随机利他选题（小升初 12 + 初升高 12）× 3 口吻 × 5 版式**；
- **强合规红线**：零拉踩学校、零保进/密考谣言、零贩卖焦虑、零私信/微信/扣1导流。

## 快速命令

```bash
# 1. 随机抽取主题 + 重庆实拍场景提示词
python scripts/cq_edu_planner.py suggest
python scripts/cq_edu_planner.py suggest --stage xiaoshengchu --scene cq_campus_trees

# 2. 调用本地 Codex 生成 3:4 重庆实拍图
python scripts/generate_cq_photo.py --scene cq_campus_trees --out output/campus.jpg
python scripts/generate_cq_photo.py --scene cq_library_study --out output/library.jpg
python scripts/generate_cq_photo.py --scene cq_window_desk --out output/desk.jpg

# 3. 封面轻后期（默认 clean 纯实拍无字；可选 title_bar 简洁标题条）
python scripts/render_cq_cover.py --image output/desk.jpg --style clean --out output/cover.jpg

# 4. 利他与合规预检
python scripts/cq_edu_planner.py audit --draft examples/demo-csg-branch-code-paired.json
```
