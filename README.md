# 女性体雕多账号随机顾问 Pro Skill v1.2（`pro-skill` 分支）

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂分支结构、3 大账号定位、24 主题宽随机池、本地 `xhs-all-in-one` 路径、Codex 图片库命令与过检样板。

面向女性用户的 **多账号随机内容体雕专业顾问分支**（v1.2 全面放开“仅限背夹款 vs 腰夹款”的限制），围绕 **3 大账号定位 × 24 个细分主题 × 5 种随机版式** 输出差异化、高信任、零模板味的小红书干货：

1. **量体师 (`--persona measurer`)**：软尺数据感——腰臀差分码配平角裤、居家自测3围、大胸空杯跑杯排查、副乳与底围/侧比、产后上腹围防顶胃、腰长选连体/分体、腿围与假胯宽等；
2. **设计师 (`--persona designer`)**：打版与面料工艺视角——内衬无骨走线防刺人、平角裤/腰头防卷剪裁、六角高弹网孔透气度、文胸宽侧比/U型背力学、真丝/旗袍防透印、洗护保型与价位成本拆解等；
3. **身材老师 (`--persona body_coach`)**：温柔陪伴与作息视角——“越紧穿越久越管用”误区纠偏、穿戴拨调顺序、久坐8小时不顶胃、全职妈妈带娃无束缚、产后温和恢复、春夏防吃灰与社交穿搭等。

> 仍 100% 坚守：**女性受众（无西服/西装）**、**弹性经济观（效果与价格无直接关系，丰俭由人）**、**严禁伪装买家/品牌名/医疗词/极限词/导流词**、**单张 3:4 居家无字图**。

## 快速命令

```bash
# 1. 全随机或按账号定位抽签（人设 × 24主题宽池 × 5版式 × 5锚点 × 5维动态图）
python scripts/history_and_preflight.py suggest
python scripts/history_and_preflight.py suggest --persona measurer
python scripts/history_and_preflight.py suggest --persona designer
python scripts/history_and_preflight.py suggest --persona body_coach

# 2. 自动化预检（宽主题相关性 + 禁西服/品牌/医疗 + 防伪装买家 + 100分合规 + 实时话题）
python scripts/history_and_preflight.py audit --draft examples/demo-v12-measurer-pear-sizing.json --check-topics

# 3. 从 Codex 5 维图片库取图或批量扩库
python scripts/image_library.py pick --mark-used
python scripts/image_library.py generate --count 3
```
