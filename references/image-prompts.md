# Pro v1.5 脖子以下好身材 5 维实拍 + 仅乳沟区运动模糊 + 纯净无字出图规范

> **v1.5 核心视觉策略**：
> 1. **默认生图模式回归「真人 5 维居家试穿实拍 (`real_person_tryon`)」+ 严格脖子以下构图 + 好身材比例**：
>    - **绝不露脖子以上**：3:4 画面上沿强制从**颈根/锁骨线**开始裁切至大腿中下段/膝上，严禁露出头、脸、下巴、下颌线、颈部以上、发丝或举手机遮脸；
>    - **高转化好身材模型**：6 类模特统一升级为直角肩锁骨、纤细紧致手臂、小蛮腰、平坦腰腹、饱满流畅沙漏腰臀比与修长紧致大腿（保持自然真实肤质与手机自然光，拒绝塑料磨皮感）；
> 2. **强制后处理：仅对乳沟区做水平运动模糊（三角区完全不模糊）**：所有真人试穿图必须经过 `scripts/render_single_shot.py --style clean --cleavage-motion-blur` 处理（默认 `length=41px, angle=5°, gaussian=4.5, feather=20px, alpha=252`），充分柔化乳沟沟线、不糊成一团、不蹭花杯面刺绣与腰封蕾丝，**下腹三角区保持 100% 清晰**；
> 3. **严格纯净无字图片铁律（ZERO TEXT ON IMAGE）**：
>    - 无论是 Codex 生图原图、图库底图（`image_library/photos/lib_*.jpg`）还是最终发帖成品图，**严禁画面上出现任何文字、价格数字、价签、卡片、贴纸、字幕或水印**；
>    - `render_single_shot.py` 已禁用一切文字叠加逻辑，强制输出 `--style clean` 纯净无字 1080×1440 照片。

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

## 二、 仅乳沟区运动模糊 + 纯净无字封面成品命令（三角区完全不处理，严禁叠字）

```bash
# 1. 对已模糊的图库底图（如 lib_009）直接输出纯净无字 3:4 封面成品
python scripts/render_single_shot.py \
  --image image_library/photos/lib_009_black_corset_3pc_fitting_room_warm.jpg \
  --style clean \
  --out ./output/note_single.jpg

# 2. 对 Codex 新生原图一键完成「仅乳沟运动模糊 + 纯净无字封面成品」
python scripts/render_single_shot.py \
  --image ./output/raw_codex.png \
  --style clean \
  --cleavage-motion-blur \
  --pose-preset relaxed_hand_on_hip \
  --out ./output/note_single.jpg

# 3. 批量生成全新真人纯净无字底图并自动完成仅乳沟运动模糊入库
python scripts/image_library.py generate --count 2
```

> 可选备用模式：如需 0 露肤配图，仍可通过 `--visual-mode mannequin_atelier | wardrobe_flatlay | full_outerwear_ootd | fabric_macro_flatlay` 切换。
