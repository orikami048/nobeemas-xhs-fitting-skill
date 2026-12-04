# 女性体雕多账号随机顾问 Pro Skill v1.4（`pro-skill` 分支 · 真人 5 维实拍 · 仅乳沟区轻量运动模糊）

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 Pro v1.4 规则、真人 5 维实拍 + 仅乳沟区轻量运动模糊命令、v1.3 文案脱敏硬拦截与本地 `xhs-all-in-one` 路径。

面向女性用户的 **多账号随机内容体雕专业顾问分支**（**v1.4** 融合真实高转化视觉与双重过审安全）：

1. **生图回归真人 5 维居家实拍（严格脖子以下无头无脸 + 好身材比例）+ 仅乳沟区轻量运动模糊**：
   - 默认模式 `real_person_tryon`：通过 Codex CLI 生成全新 5 维真人居家试穿实拍图（6 类纤细紧致高腰臀比好身材女性 × 6 居家场景 × 5 自然手机光 × 5 严格脖子以下/锁骨至大腿中下段无头无脸姿势 × 4 参考款式，严禁露出脖子以上任何部位）；
   - 后处理固定走 `render_single_shot.py --cleavage-motion-blur --pose-preset <pose>`（`length=41, angle=5°, gaussian=4.5, feather=20, alpha=252`），**仅对乳沟椭圆区域做适度增强的水平运动模糊，下腹三角区 100% 保持清晰不模糊**；
   - `image_library.py generate` 入库新真人图时自动完成仅乳沟轻量运动模糊。
2. **文案反敏感脱敏硬拦截（完整沿用 v1.3）**：
   - `audit` 自动拦截 `大胸 / 丰满 / 乳沟 / 副乳 / 软肉 / 肉肉 / 赘肉 / 厚肉 / 空杯 / 压胸 / 跑杯 / 胸底盘 / 卡裆 / 大腿根 / 臀线 / 拨肉` 与高危话题 `#大胸显瘦` `#副乳`，全量改用服装工程与体态安全词。
3. **3 大账号定位 × 24 脱敏随机主题 × 5 种随机版式**：`measurer`（量体师）/ `designer`（设计师）/ `body_coach`（身材老师），100% 女性受众、弹性经济观与 100 分合规。

## 快速命令

```bash
# 1. 按账号定位随机抽签（人设 × 24脱敏主题 × 5版式 × 真人5维实拍提示词 + 乳沟模糊命令）
python scripts/history_and_preflight.py suggest --persona designer

# 2. 自动化合规预检（含反不当联想敏感词硬拦截 + 100分合规 + 实时话题）
python scripts/history_and_preflight.py audit --draft examples/demo-v12-designer-fabric-seams.json --check-topics

# 3. 批量生成新真人实拍图（自动仅乳沟轻量运动模糊入库），或对单张原图后处理
python scripts/image_library.py generate --count 2
python scripts/render_single_shot.py --image image_library/photos/lib_002_champagne_3pc_bedroom_mirror_selfie.jpg --style clean --cleavage-motion-blur --pose-preset relaxed_hand_on_hip --out output/note_single.jpg
```
