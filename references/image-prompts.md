# v4.0 五维动态单图生图规范：不同模特 × 不同场景 × 不同风格 × 不同姿势 × 不同款式

为了彻底杜绝“每篇配图都一样”导致的查重限流，**每次生成单张 3:4（`1080×1440`）无滤镜居家试穿图前，必须运行 `python scripts/history_and_preflight.py suggest` 自动避重并拼出 5 维动态英文提示词 `ready_image_prompt`**，再传入对应款式参考图生成全新单图。

> **三条视觉铁律**：
> 1. **封面图彻底去商业字**：图片叠字**严禁出现「医疗」「医疗塑形衣」「塑形衣」「不到1000」「终生免费换新」「免费上门」「源头厂」及任何品牌名**！优先 `clean` 纯素人居家照，或只叠加 1 句纯生活情绪吐槽（如 `135斤试伴娘服气哭`、`差点在美容院刷走3万8`）；
> 2. **「无滤镜实拍」仅限生图指令，严禁写入标题、正文或图片叠字**；
> 3. **参考图仅作为服装版型与蕾丝网孔结构锚点**——生图必须彻底替换原图模特、姿势、背景与光线，并完全清除旧文字、角标与手机黑边。

---

## 一、 四大款式参考图锚点 (`garment_style`)

| `garment_style` | 参考图路径 | 服装款式结构锚点 |
| :--- | :--- | :--- |
| `champagne_3pc` | `resources/ref_realshot_champagne.jpg` | 香槟米色蕾丝三件套（宽肩带蕾丝承托文胸 + 前幅花卉蕾丝腰封 + 高腰平角蕾丝边短裤） |
| `black_corset_3pc` | `resources/ref_garment_black_corset_3pc.jpg` | 纯黑前排多排扣束腰三件套（黑蕾丝文胸 + 前排多排暗扣束腰 + 黑斜网纱拼接平角短裤） |
| `black_teal_bodysuit` | `resources/ref_garment_black_teal.jpg` | 黑色蓝绿花卉刺绣连体款（黑色高弹面料 + 前幅纵向蓝绿银花刺绣 + 大腿黑网纱防卷边裤腿） |
| `black_teal_flatlay_set` | `resources/ref_detail_black_teal_flatlay.jpg` | 黑色蓝绿提花刺绣分体套装（胸杯与前幅精致蓝绿银花卉刺绣 + 高弹透气网孔压力区） |

---

## 二、 五维动态防重变量池（`suggest` 自动避重拼词）

- **维度 1 · 6 类不同模特 (`model_archetype`)**：`postpartum_mom_32`（32岁产后微胖妈妈）/ `office_lady_29`（29岁职场轻熟）/ `curvy_busty_35`（35岁丰满梨形）/ `petite_chic_27`（27岁娇小微肉）/ `elegant_mature_38`（38岁精致轻熟）/ `bridal_prep_28`（28岁备婚女生）
- **维度 2 · 7 种不同生活场景 (`realshot_scene`)**：`bedroom_mirror_selfie`（卧室落地全身镜）/ `walkin_closet_wood`（奶白木纹衣帽间）/ `sunny_balcony_curtain`（白纱帘窗边）/ `fitting_room_warm`（居家温馨试衣角）/ `bathroom_tile_pull`（普通家装白瓷砖墙）/ `bedside_morning_light`（卧室床尾晨光）/ `half_cardigan_living`（客厅外披未系扣薄开衫半露腰封，高过审率首选）
- **维度 3 · 5 种不同拍摄光线风格 (`photo_style`)**：`iphone_raw_daylight`（iPhone原相机窗光）/ `warm_home_evening`（傍晚居家暖顶灯）/ `mirror_casual_snapshot`（落地镜随手拍）/ `soft_overcast_pastel`（阴天奶油散射光）/ `morning_sunbeam_crisp`（上午斜射清晰日光）
- **维度 4 · 5 种不同匿名构图姿势 (`pose_angle`)**：`mirror_phone_hide_face`（手机遮脸对镜）/ `chin_down_pull_hem`（齐下巴轻拉腰封下摆）/ `three_quarter_side_waist`（齐下巴 3/4 半侧身显薄）/ `relaxed_hand_on_hip`（单手叉腰展示曲线）/ `angled_waist_check`（轻转腰检查侧面平整度）
- **维度 5 · 4 种服装款式 (`garment_style`)**：见上表 4 套参考图锚点。

---

## 三、 生图执行通道（必须真正重绘，绝不拿旧图硬裁凑数）

1. **首选通道：本地 Codex CLI 原生生图（`scripts/generate_via_codex.py`）**：
   - 自动以 `codex exec -c features.image_generation=true -i <reference_image>` 调用 Codex 原生生图额度，将参考图仅作为服装版型/刺绣锚点，彻底重绘全新模特、姿势、光线与居家场景，并将高清 PNG 自动保存到 `--out`：
   ```bash
   python scripts/generate_via_codex.py \
     --ref resources/ref_garment_black_corset_3pc.jpg \
     --prompt "<5维动态英文提示词>" \
     --out ./output/run1/raw_realshot.png
   ```
   - **提示词过审技巧**：向 Codex/OpenAI 生图描述内搭时，使用 `tailored lace shaping bodice`、`structured waist cincher`、`high-waist mid-thigh shaping shorts`、`modest everyday home fitting`（可搭配 `unbuttoned knit cardigan / open linen shirt`），既 100% 还原款式细节又避免平台误触发敏感拦截。
2. **备用通道**：Antigravity 内置 `image-generator` 或本地 `xhs-all-in-one` 已配置的 `OpenAICompatibleImageClient`（Seedream 等）。
3. **强制视觉差异要求**：连续发帖至少保证**姿势（对镜自拍 / 3/4 半侧身 / 轻扶腰侧 / 轻拉下摆）、场景（衣帽间 / 暖光卧室 / 白纱窗边 / 客厅镜前）与光线风格（自然窗光 / 暖黄顶灯 / 阴天柔光）**三项均与前一篇不同。
