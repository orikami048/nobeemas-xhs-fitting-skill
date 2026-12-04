# Pro v1.4 真人 5 维居家实拍 + 仅乳沟区轻量运动模糊规范

> **v1.4 核心视觉策略**：
> 1. **默认生图模式回归「真人 5 维居家试穿实拍 (`real_person_tryon`)」+ 严格脖子以下构图 + 好身材比例**：
>    - **绝不露脖子以上**：3:4 画面上沿强制从**颈根/锁骨线**开始裁切至大腿中下段/膝上，严禁露出头、脸、下巴、下颌线、颈部以上、发丝或举手机遮脸；
>    - **高转化好身材模型**：6 类模特统一升级为直角肩锁骨、纤细紧致手臂、小蛮腰、平坦腰腹、饱满流畅沙漏腰臀比与修长紧致大腿（保持自然真实肤质与手机自然光，拒绝塑料磨皮感）；
> 2. **强制后处理：仅对乳沟区做水平运动模糊（三角区完全不模糊）**：所有真人试穿图必须经过 `scripts/render_single_shot.py --cleavage-motion-blur` 处理（默认 `length=41px, angle=5°, gaussian=4.5, feather=20px, alpha=252`），充分柔化乳沟沟线、不糊成一团、不蹭花杯面刺绣与腰封蕾丝，**下腹三角区保持 100% 清晰**；
> 3. **自动内置于图库生成**：运行 `python scripts/image_library.py generate --count N` 生成全新真人实拍图时，会自动按抽中姿势对应的 `cleavage_box` 完成仅乳沟区轻量运动模糊并入库。

---

## 一、 默认真人 5 维动态变量池（`visual_mode = real_person_tryon`）

- **4 套参考图锚点 (`garment_style`)**：`champagne_3pc` / `black_corset_3pc` / `black_teal_bodysuit` / `black_teal_flatlay_set`
- **6 类好身材纤细紧致中国女性模特 (`model_archetype`)**：`postpartum_mom_32` / `office_lady_29` / `curvy_pear_35` / `petite_chic_27` / `elegant_mature_38` / `bridal_prep_28`（统一 163–170cm / 45–50kg 纤细紧致沙漏腰臀比，且提示词零发型/脸部描述）
- **6 种居家生活场景 (`realshot_scene`)**：`bedroom_mirror_selfie` / `walkin_closet_wood` / `sunny_balcony_curtain` / `fitting_room_warm` / `bedside_morning_light` / `half_cardigan_living`
- **5 种手机自然光风格 (`photo_style`)**：`iphone_raw_daylight` / `warm_home_evening` / `mirror_casual_snapshot` / `soft_overcast_pastel` / `morning_sunbeam_crisp`
- **5 种严格脖子以下无头无脸站姿与已校准乳沟模糊坐标 (`pose_angle` → `--pose-preset`)**：
  - `neck_down_mirror_waist` → `0.44,0.09,0.60,0.20`
  - `neck_down_pull_hem` → `0.44,0.08,0.60,0.19`
  - `three_quarter_side_waist` → `0.45,0.09,0.61,0.20`
  - `relaxed_hand_on_hip` → `0.45,0.08,0.60,0.19`
  - `angled_waist_check` → `0.49,0.09,0.65,0.20`
  - （同时在 `render_single_shot.py` 中保留旧版 `mirror_phone_hide_face` / `chin_down_pull_hem` 预设以兼容历史图库照片）

---

## 二、 仅乳沟区轻量运动模糊命令（三角区完全不处理）

```bash
# 1. 对 Codex 生成的新真人实拍图按姿势预设一键后处理
python scripts/render_single_shot.py \
  --image ./output/raw_codex.png \
  --style clean \
  --cleavage-motion-blur \
  --pose-preset relaxed_hand_on_hip \
  --out ./output/note_single.jpg

# 2. 对已有真人图库照片按精准坐标后处理（如 lib_004）
python scripts/render_single_shot.py \
  --image image_library/photos/lib_004_black_teal_flatlay_set_fitting_room_warm.jpg \
  --style clean \
  --cleavage-motion-blur \
  --cleavage-box 0.58,0.20,0.71,0.30 \
  --out ./output/note_single.jpg

# 3. 批量生成全新真人图并自动完成仅乳沟轻量运动模糊入库
python scripts/image_library.py generate --count 2
```

> 可选备用模式：如需 0 露肤配图，仍可通过 `--visual-mode mannequin_atelier | wardrobe_flatlay | full_outerwear_ootd | fabric_macro_flatlay` 切换。
