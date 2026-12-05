# 女性体雕多账号随机顾问 Pro Skill v1.5（`pro-skill` 分支 · 价格锚点对比 · 强段落感断句 · 封面随笔文字 · 脖子以下好身材实拍）

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 Pro v1.5 规则（价格锚点多档对比、短段符号断句、封面随机随笔/价格锚点叠字、脖子以下好身材实拍 + 仅乳沟区水平运动模糊、v1.3 文案脱敏硬拦截与本地 `xhs-all-in-one` 路径）。

面向女性用户的 **多账号随机内容体雕专业顾问分支**（**v1.5** 聚焦小红书高性价比攻略心智与高点击率封面）：

1. **价格锚点 + 多档价位对比（3 大账号定位 × 30 脱敏随机主题）**：
   - `measurer`（量体师）/ `designer`（设计师）/ `body_coach`（身材老师）各自升级为 10 大脱敏主题，约 85% 抽签默认强化**多档价位锚点对比**（百元通码吃灰 vs 单件两三百/套装千元档稳穿 vs 线下 3980–6980 门店高溢价）。
2. **强段落感 + 符号断句防阅读疲劳（`audit` 自动把关）**：
   - 全文拆分为 4–6 个呼吸感短段（空行隔开、单段建议 ≤75 字），搭配克制清晰的视觉符号（`💰` / `▪️` / `👉` / `💡` / `📌` / `✔️` / `⚠️` / `①②③` / `｜` / `——`），`audit` 自动拦截无空行长段与超长文字墙。
3. **封面图随机叠加随笔 / 价格锚点文字（提升点击率与观看率）**：
   - `render_single_shot.py` 新增小红书原生 **`casual_note`**（微倾暖调随笔便签）与 **`price_hook_card`**（磨砂价格锚点提问卡，自动高亮数字如 **`6980是智商税吗？`**），支持 `--random-overlay` 一键随机并在下三分之一安全区排布，不遮挡腰臀曲线。
4. **严格脖子以下好身材 5 维真人实拍 + 仅乳沟区水平运动模糊 + 文案脱敏硬拦截**：
   - 默认模式 `real_person_tryon`：通过 Codex CLI 生成严格脖子以下（锁骨至大腿中下段）高腰臀比好身材实拍图，并自动对**仅乳沟椭圆区域做适度水平运动模糊**（`length=41, angle=5°, gaussian=4.5, feather=20, alpha=252`），**下腹三角区 100% 保持清晰不模糊**；
   - 完整保留 v1.3 反不当联想敏感词硬拦截、反伪装买家、品牌归零与 100 分合规校验。

## 快速命令

```bash
# 1. 按账号定位随机抽签（人设 × 30脱敏主题 × 价格锚点 × 段落版式 × 封面随笔文案 × 真人5维实拍）
python scripts/history_and_preflight.py suggest --persona designer

# 2. 自动化合规预检（含价格锚点统计 + 段落感与断句符号检测 + 反敏感硬拦截 + 实时话题）
python scripts/history_and_preflight.py audit --draft examples/demo-v15-price-anchor-6980.json --check-topics

# 3. 批量生成新真人实拍底图（自动仅乳沟运动模糊入库，底图无字可复用），再一键渲染带价格锚点文字的封面成品
python scripts/image_library.py generate --count 2
python scripts/render_single_shot.py --image image_library/photos/lib_009_black_corset_3pc_fitting_room_warm.jpg --style price_hook_card --headline "6980是智商税吗？" --subline "体雕价位拆解 · 做攻略必看" --position lower --out output/note_single.jpg
```
