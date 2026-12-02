# Pro v1.3 安全视觉生图与后处理规范（0 露肤 4 大安全模式 + 乳沟区轻量运动模糊）

> **为什么升级 v1.3 视觉规范？**
> 小红书视觉审核模型对非认证账号发布的「真人裸露皮肤直接穿内衣/体雕衣 + 齐下巴切头构图」极易判定为「刻意聚焦敏感部位 / 易引发不当联想」并限流推荐与搜索。
> 因此 **Pro v1.3 彻底淘汰旧版裸身切头生图模板**，新建 **4 类 0 露肤 / 完整外衣高过审生图模式**，并为需要复用旧试穿图的场景内置 **「仅乳沟区轻量水平运动模糊（三角区不处理）」** 一键后处理。

---

## 一、 4 大安全视觉模式（`--visual-mode`）

| 模式 ID | 画面说明 | 过审风险 | 最佳适配账号 |
| :--- | :--- | :--- | :--- |
| **`mannequin_atelier`（方案 B · 亚麻打版人台）** | 阳光工作室无脸米色亚麻裁剪人台 3/4 侧背穿样衣（展示高后背/宽侧边/网孔结构），颈挂软尺，配木桌色卡 | **极低（0 真人皮肤）** | **设计师 / 量体师首选** |
| **`wardrobe_flatlay`（方案 C · 衣橱木衣架 + 外衣同框）** | 原木衣架挂真丝衬衫/旗袍/修身针织裙，台面整齐叠放内搭（方叠不展开杯型）与软尺 | **极低（0 真人皮肤）** | **设计师 / 量体师 / 穿搭场景帖** |
| **`full_outerwear_ootd`（方案 D · 真人完整外衣穿搭）** | 真人穿**完整遮盖的日常外衣**（长袖修身针织裙、全扣真丝衬衫、改良旗袍），头到膝中全景自然站姿，**0 露内衣 / 0 露腰 / 0 切头** | **极低（正常 OOTD 审过）** | **身材老师 / 职场与宝妈日常帖** |
| **`fabric_macro_flatlay`（方案 A · 平铺静物与网孔微距）** | 45° 俯拍六角高弹透气网孔、平缝无骨走线与平口蕾丝细节，旁配软尺与面料色卡 | **极低（0 真人皮肤）** | **设计师面料/工艺帖** |

---

## 二、 乳沟区轻量运动模糊后处理（复用旧试穿图时必用）

当确实需要复用旧图库真人试穿图（`lib_001`–`lib_005`）或展示实拍上身图时，**必须**通过 `scripts/render_single_shot.py` 开启**仅乳沟区轻量水平运动模糊**（**三角区保持清晰不处理**，避免过度重度高斯模糊显得刻意，同时抹平乳沟线条、不蹭花杯面刺绣）：

```bash
# 默认参数：length=27px, angle=5°, feather=18px, alpha=245（仅模糊乳沟椭圆，三角区不处理）
python scripts/render_single_shot.py \
  --image image_library/photos/lib_002_champagne_3pc_bedroom_mirror_selfie.jpg \
  --style clean \
  --cleavage-motion-blur \
  --cleavage-box 0.43,0.19,0.60,0.29 \
  --out ./output/note_single.jpg
```

- 旧图库已校准 `cleavage_blur_box`（记录在 `image_library/manifest.json`）：
  - `lib_002`（香槟三件套）：`0.43,0.19,0.60,0.29`
  - `lib_004`（黑底蓝绿分体）：`0.58,0.20,0.71,0.30`
- 如使用其他角度实拍图，可先按 `x1,y1,x2,y2`（0–1 归一化比例）精准对齐乳沟中央椭圆后再输出。

---

## 三、 Codex 原生生图命令

```bash
# 1. 从图库优先抽取 v1.3 安全 0 露肤图（lib_006+）
python scripts/image_library.py pick --safe-only --mark-used

# 2. 按安全模式批量生成全新 3:4 样张入库
python scripts/image_library.py generate --count 2 --visual-mode mannequin_atelier
python scripts/image_library.py generate --count 1 --visual-mode full_outerwear_ootd
```

> **提示**：生成 `full_outerwear_ootd`（方案 D 真人完整外衣）时**不要附带内衣参考图**（`image_library.py` 已自动设为 `ref=None`），防止生图模型把参考图里的内衣带到外衣画面中。
