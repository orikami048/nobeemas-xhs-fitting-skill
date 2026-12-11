# 重庆小升初 / 初升高择校 · 高点击多图干货与大字报 Skill（`xhs` 分支 v2.0）

> 🤖 **AI Agent / 新对话快速上手**：直接读取根目录 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可掌握 v2.0 全流程（本分支仅存于 Git 仓库，**不挂载为本地全局 Skill**）。

本分支专注于**重庆本地小升初、初升高择校的高点击、真利他、高评论互动小红书图文**，v2.0 基于真实账号复盘与 41 篇头部热帖对标完成全面重构：

- **5 大高点击封面 & 多图卡片模板（`scripts/render_cq_deck.py`，HTML/CSS → `1080×1440` / `1200×1600`）**：
  1. `red_frame_table`：红框白底表格/梯队封面 + 4 图干货卡；
  2. `warm_gradient_hook`：暖橙渐变超大数字/悬念冲击封面 + 4 图拆解卡；
  3. `memo_highlight`：备忘录红顶栏/荧光笔高亮大字封面（`red_yellow` / `ink_mint`）+ 4 图清单卡；
  4. `quote_question_card`：`1200×1600` 痛点大字报/提问卡（`soft_lavender` / `butter_cream` / `mint_note_card`），2 图强撬评论；
  5. `editorial_dark_split`：上实拍重庆氛围图 + 下黑底大白字深度封面 + 4 图卡。
- **28 选题 × 84 条 27 年爆款标题 + 10 条原生家长互动提问（0 `扣1`/导流词）**；
- **防降权群策略**：默认 `--group-mode organic`（纯干货自然流恢复权重），也支持 `homepage_soft`（主页群文件软钩子）与 `group_card`（稀疏挂群卡片）；
- **全量图文双合规审计**：`cq_edu_planner.py audit` 同时扫描标题、正文与全部 `deck` 图片文字，100% 过本地 `compliance.py` 100 分。

## 快速命令

```bash
# 1. 随机抽取 27 年爆款标题钩子 + 28 选题 + 5 大高点击封面原型 + 互动提问
python scripts/cq_edu_planner.py suggest --year 27

# 2. v2.0 正文 + 卡片文字全量合规审计
python scripts/cq_edu_planner.py audit --draft examples/demo-v20-deck-csg-tiers.json

# 3. 极速渲染 1–4 张高点击封面与多图信息卡（内置合规预检）
python scripts/render_cq_deck.py --draft examples/demo-v20-deck-csg-tiers.json --out-dir output/slides --prefix post_01
```
