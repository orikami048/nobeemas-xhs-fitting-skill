# 女性体雕多账号随机顾问 Pro Skill v1.3（`pro-skill` 分支 · 图文双防敏感版）

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂分支结构、v1.3 文案脱敏硬拦截、4 大 0 露肤安全视觉模式、乳沟区轻量运动模糊命令与过检样板。

面向女性用户的 **多账号防敏感随机内容体雕专业顾问分支**（**v1.3** 针对小红书「易引发不当联想」图文联合审核做双重加固）：

1. **文案反敏感脱敏硬拦截**：`audit` 自动拦截 `大胸 / 丰满 / 乳沟 / 副乳 / 软肉 / 肉肉 / 赘肉 / 厚肉 / 空杯 / 压胸 / 跑杯 / 胸底盘 / 卡裆 / 大腿根 / 臀线 / 拨肉` 与高危话题 `#大胸显瘦` `#副乳`，全量改用服装工程与体态安全词；
2. **图片双重安全机制**：
   - **默认 4 大 0 露肤安全视觉模式**：`mannequin_atelier`（亚麻打版人台）/ `wardrobe_flatlay`（衣橱挂拍叠放）/ `full_outerwear_ootd`（真人完整外衣中全景）/ `fabric_macro_flatlay`（面料微距）；
   - **旧试穿图乳沟区轻量运动模糊**：`render_single_shot.py --cleavage-motion-blur` 仅对乳沟椭圆做轻量水平运动模糊（`length=27, angle=5°`），**三角区保持清晰不处理**；
3. **3 大账号定位 × 24 脱敏随机主题 × 5 种随机版式**：`measurer`（量体师）/ `designer`（设计师）/ `body_coach`（身材老师），完全放开“仅限背夹 vs 腰夹”限制，坚守女性受众、弹性经济观与 100 分合规。

## 快速命令

```bash
# 1. 按账号定位随机抽签（人设 × 24脱敏主题 × 5版式 × 0露肤安全生图提示词）
python scripts/history_and_preflight.py suggest --persona measurer
python scripts/history_and_preflight.py suggest --persona designer
python scripts/history_and_preflight.py suggest --persona body_coach

# 2. v1.3 自动化预检（含反不当联想敏感词硬拦截 + 100分合规 + 实时话题）
python scripts/history_and_preflight.py audit --draft examples/demo-v12-designer-fabric-seams.json --check-topics

# 3. 优先取 v1.3 安全图库照片，或对旧试穿图加乳沟区轻量运动模糊
python scripts/image_library.py pick --safe-only --mark-used
python scripts/render_single_shot.py --image image_library/photos/lib_002_champagne_3pc_bedroom_mirror_selfie.jpg --style clean --cleavage-motion-blur --cleavage-box 0.43,0.19,0.60,0.29 --out output/note_single.jpg
```
