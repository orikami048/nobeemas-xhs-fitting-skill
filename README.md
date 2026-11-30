# 体雕专业选款顾问 Pro Skill（`pro-skill` 分支）

本分支为 `nobeemas-xhs-fitting-skill` 的 **Pro 专业决策推荐分支**，专注从专业顾问视角围绕仅有的 **2 大核心款式（1. 背夹款 / 2. 腰夹款）**，按 **6 大专业维度**输出强推荐干货：

1. **按体型选 (`by_body_type`)**：苹果型 / 梨形 / 圆肩厚背 / 大胸副乳 / 产后
2. **按面料选 (`by_fabric`)**：亲肤不刺人 / 高弹透气网孔 / 防卷边回弹（穿得久才有效）
3. **按经济预算选 (`by_budget`)**：单件 200-300 元入门 vs 三件套 1000 左右一步到位
4. **按使用场景选 (`by_scene`)**：经常穿西服 / 职业套装 / 旗袍礼服 / 聚餐吃席
5. **按工作性质选 (`by_occupation_sitting`)**：每天久坐 8 小时上班族 / 伏案办公 / 开车
6. **全职家庭主妇 (`by_housewife`)**：居家带娃做家务抬手弯腰多怎么选

## 快速命令

```bash
# 1. 自动轮换 6 大专业维度，或用 --dimension 指定维度
python scripts/history_and_preflight.py suggest
python scripts/history_and_preflight.py suggest --dimension by_scene
python scripts/history_and_preflight.py suggest --dimension by_housewife

# 2. 自动化硬预检（背夹/腰夹必含 + 防伪装买家 + 舒适度/1对1老师/价格三锚点 + 100分合规 + 实时话题）
python scripts/history_and_preflight.py audit --draft examples/demo-pro-suit-scene.json --check-topics

# 3. 从 Codex 5 维图片库取图或批量扩库
python scripts/image_library.py pick --mark-used
python scripts/image_library.py generate --count 3
```

## 分支与挂载关系
- **`main` 分支**：通用坦荡干货流 Skill（v5.1，`C:\Users\kami\.gemini\config\skills\nobeemas-xhs-fitting\`）
- **`pro-skill` 分支**：体雕专业选款顾问 Pro Skill（`C:\Users\kami\.gemini\config\skills\nobeemas-xhs-fitting-pro\`）
