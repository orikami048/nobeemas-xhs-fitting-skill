# 体雕专业选款顾问 Pro Skill v1.1（`pro-skill` 分支）

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂分支结构、业务铁律、本地 `xhs-all-in-one` 路径、Codex 图片库命令与过检样板。

面向女性用户的 **体雕专业选款顾问分支**，围绕仅有的 **2 大核心款式（1. 背夹款 / 2. 腰夹款）**，按 **6 大女性专业维度 × 5 种随机文章版式** 输出高信任、不重样的选款指南：

1. **按体型 (`by_body_type`)**：苹果型 / 梨形 / 圆肩厚背 / 大胸副乳
2. **按面料 (`by_fabric`)**：亲肤不刺人 / 高弹透气网孔 / 防卷边回弹
3. **按经济条件 (`by_budget`)**：丰俭由人——效果跟价格没有绝对关系，经济条件一般买几百块也能穿，条件宽裕选更舒适透气的款
4. **按女性穿搭场景 (`by_scene`)**：旗袍 / 修身针织裙 / 真丝衬衫 / 礼服 / 聚餐吃席（已删除西服类目）
5. **按工作性质 (`by_occupation_sitting`)**：每天久坐 8 小时上班族 / 伏案 / 开车
6. **全职家庭主妇 (`by_housewife`)**：居家带娃做家务抬手弯腰多怎么选

## 快速命令

```bash
# 1. 随机抽取（维度 × 5种文章版式 × 侧重锚点 × 5维动态图）
python scripts/history_and_preflight.py suggest
python scripts/history_and_preflight.py suggest --dimension by_budget

# 2. 自动化预检（背夹/腰夹 + 禁西服 + 防伪装买家 + 100分合规 + 实时话题）
python scripts/history_and_preflight.py audit --draft examples/demo-pro-budget-choice.json --check-topics

# 3. 从 Codex 5 维图片库取图或批量扩库
python scripts/image_library.py pick --mark-used
python scripts/image_library.py generate --count 3
```
