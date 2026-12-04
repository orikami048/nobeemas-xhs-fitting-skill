# Pro v1.4 真人 5 维居家实拍 + 仅乳沟区轻量运动模糊规范

> **v1.4 核心视觉策略**：
> 1. **默认生图模式回归「真人 5 维居家试穿实拍 (`real_person_tryon`)」**：保持真人真实日常穿搭/试穿的高转化种草感（6 类真实中国女性体型 × 6 种居家实景 × 5 种自然手机光线 × 5 种匿名站姿 × 4 套参考款式）；
> 2. **强制后处理：仅对乳沟区做轻量水平运动模糊（三角区完全不模糊）**：所有真人试穿图必须经过 `scripts/render_single_shot.py --cleavage-motion-blur` 处理（默认 `length=27px, angle=5°, feather=18px, alpha=245`），只柔化乳沟沟线、不糊成一团、不蹭花杯面刺绣与腰封蕾丝，**下腹三角区保持 100% 清晰**；
> 3. **自动内置于图库生成**：运行 `python scripts/image_library.py generate --count N` 生成全新真人实拍图时，会自动按抽中姿势对应的 `cleavage_box` 完成仅乳沟区轻量运动模糊并入库。

---

## 一、 默认真人 5 维动态变量池（`visual_mode = real_person_tryon`）

- **4 套参考图锚点 (`garment_style`)**：`champagne_3pc` / `black_corset_3pc` / `black_teal_bodysuit` / `black_teal_flatlay_set`
- **6 类真实日常女性模特 (`model_archetype`)**：`postpartum_mom_32` / `office_lady_29` / `curvy_pear_35` / `petite_chic_27` / `elegant_mature_38` / `bridal_prep_28`
- **6 种居家生活场景 (`realshot_scene`)**：`bedroom_mirror_selfie` / `walkin_closet_wood` / `sunny_balcony_curtain` / `fitting_room_warm` / `bedside_morning_light` / `half_cardigan_living`
- **5 种手机自然光风格 (`photo_style`)**：`iphone_raw_daylight` / `warm_home_evening` / `mirror_casual_snapshot` / `soft_overcast_pastel` / `morning_sunbeam_crisp`
- **5 种匿名站姿与已校准乳沟模糊坐标 (`pose_angle` → `--pose-preset`)**：
  - `mirror_phone_hide_face` → `0.43,0.21,0.59,0.31`
  - `chin_down_pull_hem` → `0.43,0.19,0.60,0.29`
  - `three_quarter_side_waist` → `0.44,0.20,0.60,0.30`
  - `relaxed_hand_on_hip` → `0.43,0.19,0.60,0.29`
  - `angled_waist_check` → `0.52,0.20,0.68,0.30`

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
