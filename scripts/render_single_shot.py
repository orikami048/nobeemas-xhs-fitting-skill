#!/usr/bin/env python3
"""
Xiaohongshu Pro v1.5 Single-Photo Finisher (1080x1440) with Cleavage-Only Motion Blur
& Randomized Casual / Price-Anchor Cover Text Overlays.

Default workflow for Pro v1.5 real-person try-on photos:
  - Crops & resizes a freshly generated real-person photo to 1080x1440 (3:4)
  - `--cleavage-motion-blur`: applies a natural horizontal/slight-angle motion blur
    ONLY over the feathered cleavage ellipse (`length=41, angle=5°, gaussian=4.5, feather=20, alpha=252`).
    Strictly leaves the lower pelvic triangle, cup embroidery, and waist lace 100% sharp & untouched!
  - Supports pose-calibrated `--pose-preset` boxes OR explicit `--cleavage-box x1,y1,x2,y2`.
  - Pro v1.5 High-CTR Cover Text Overlays (default non-blocking `lower` band):
      * `casual_note`: Xiaohongshu-native slightly tilted cream/dark handwritten-feel note sticker
      * `price_hook_card`: Frosted price-anchor question card with highlighted price numerals (e.g. "6980是智商税吗？")
      * `xhs_outline` / `sticker_tag` / `bottom_ask` / `clean`
      * `--random-overlay`: automatically picks a fresh price-anchor / casual cover hook & style
  - Subtle smartphone micro-grain for natural candid look.

Usage:
  python scripts/render_single_shot.py \
      --image image_library/photos/lib_009_black_corset_3pc_fitting_room_warm.jpg \
      --style price_hook_card \
      --headline "6980是智商税吗？" \
      --subline "体雕价位拆解 · 做攻略必看" \
      --position lower \
      --out ./output/note_single.jpg

  python scripts/render_single_shot.py \
      --image ./output/raw_codex.png \
      --cleavage-motion-blur \
      --pose-preset relaxed_hand_on_hip \
      --random-overlay \
      --out ./output/note_single.jpg
"""

from __future__ import annotations

import argparse
import math
import os
import random
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

try:
    import numpy as np  # type: ignore
except Exception:  # pragma: no cover
    np = None

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REF_IMG = SKILL_ROOT / "resources" / "ref_realshot_champagne.jpg"

W, H = 1080, 1440

# Pose-calibrated normalized cleavage ellipses (x1, y1, x2, y2) — strictly cleavage ONLY, triangle untouched!
POSE_CLEAVAGE_BOXES: dict[str, tuple[float, float, float, float]] = {
    # v1.4 strict neck-down / collarbone-down presets
    "neck_down_mirror_waist": (0.44, 0.09, 0.60, 0.20),
    "neck_down_pull_hem": (0.44, 0.08, 0.60, 0.19),
    "three_quarter_side_waist": (0.45, 0.09, 0.61, 0.20),
    "relaxed_hand_on_hip": (0.45, 0.08, 0.60, 0.19),
    "angled_waist_check": (0.49, 0.09, 0.65, 0.20),
    # Legacy aliases preserved for existing library items (lib_001..lib_005)
    "mirror_phone_hide_face": (0.43, 0.21, 0.59, 0.31),
    "chin_down_pull_hem": (0.43, 0.19, 0.60, 0.29),
}

OVERLAY_HARDSELL_BANNED = [
    "医疗", "医用", "医美", "塑形衣", "塑性衣", "燃脂", "脂肪", "立瘦", "治疗", "丰胸",
    "终生免费换新", "终身免费换新", "终生换新", "免费上门", "源头厂",
    "加微信", "私信我", "扣1", "最划算", "最好", "最高", "第一名",
    "璐比玛斯", "nobeemas", "无滤镜", "实拍", "西服", "西装",
    "大胸", "丰满", "乳沟", "副乳", "软肉", "肉肉", "赘肉", "厚肉",
    "空杯", "压胸", "跑杯", "胸底盘", "胸部", "卡裆", "大腿根", "拨肉",
]

OUTLINE_SCHEMES: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "yellow_black": ((255, 246, 158), (24, 20, 16)),
    "white_black": ((255, 255, 255), (24, 24, 24)),
    "cream_brown": ((255, 246, 228), (58, 38, 28)),
    "coral_white": ((255, 232, 214), (42, 22, 18)),
}

CASUAL_OVERLAY_POOL: list[tuple[str, str]] = [
    ("6980是智商税吗？", "体雕价位拆解 · 做攻略必看"),
    ("3980和几百块差在哪？", "设计师算笔成本账"),
    ("体雕真要花大几千吗？", "理性性价比攻略"),
    ("300和3000差在哪？", "别为门店溢价买单"),
    ("花几百块就够穿了吗？", "量体师说句大实话"),
    ("6980的体雕到底值不值？", "先看懂面料与版型"),
    ("百元和千元档怎么选？", "避开吃灰款和溢价坑"),
    ("做体雕攻略必看这3档价", "钱花在刀刃上"),
    ("几百块能穿出好线条吗？", "关键看尺码与贴合度"),
    ("单件两三百 vs 千元套装", "按预算怎么搭更省心"),
    ("体雕越贵越管用吗？", "丰俭由人理性避坑"),
    ("预算有限怎么挑体雕？", "这3处细节比价格更重要"),
    ("别再按体重盲买通码！", "省下试错冤枉钱"),
    ("一坐就卷边还花大几千？", "挑款先看这3处走线"),
    ("买回家总吃灰太亏了！", "舒服穿得住才算值"),
    ("同款版型差价好几倍？", "看懂网孔和剪裁不踩坑"),
]

RANDOM_OVERLAY_STYLES = [
    "casual_note",
    "price_hook_card",
    "xhs_outline",
    "sticker_tag",
    "bottom_ask",
]

PRICE_TOKEN_RE = re.compile(r"(\d{2,5}(?:[-~]\d{2,5})?元?|几百块?|两三百|百元|千元档?|大几千|上万|3档价|3处)")


def find_font(bold: bool = True, style_kind: str = "sans") -> str:
    if style_kind == "casual":
        candidates = [
            r"C:\Windows\Fonts\simkai.ttf",
            r"C:\Windows\Fonts\NotoSerifSC-VF.ttf",
            r"C:\Windows\Fonts\msyhbd.ttc",
            "/System/Library/Fonts/STKaiti.ttc",
            "/System/Library/Fonts/PingFang.ttc",
            "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
        ]
    elif style_kind == "serif":
        candidates = [
            r"C:\Windows\Fonts\NotoSerifSC-VF.ttf",
            r"C:\Windows\Fonts\simkai.ttf",
            r"C:\Windows\Fonts\msyhbd.ttc",
            "/System/Library/Fonts/Songti.ttc",
            "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
        ]
    elif bold:
        candidates = [
            r"C:\Windows\Fonts\msyhbd.ttc",
            r"C:\Windows\Fonts\Dengb.ttf",
            r"C:\Windows\Fonts\simhei.ttf",
            "/System/Library/Fonts/PingFang.ttc",
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        ]
    else:
        candidates = [
            r"C:\Windows\Fonts\msyh.ttc",
            r"C:\Windows\Fonts\Deng.ttf",
            r"C:\Windows\Fonts\simsun.ttc",
            "/System/Library/Fonts/PingFang.ttc",
            "/System/Library/Fonts/STHeiti Light.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        ]
    for p in candidates:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(
        "No Chinese TrueType font found. Please install Microsoft YaHei / PingFang / NotoSansCJK."
    )


def load_font(size: int, bold: bool = True, style_kind: str = "sans") -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(find_font(bold=bold, style_kind=style_kind), size)


def fit_3_4(src: Path) -> Image.Image:
    img = Image.open(src).convert("RGB")
    iw, ih = img.size
    target_ratio = W / H
    cur_ratio = iw / ih
    if cur_ratio > target_ratio:
        new_w = int(ih * target_ratio)
        left = (iw - new_w) // 2
        img = img.crop((left, 0, left + new_w, ih))
    else:
        new_h = int(iw / target_ratio)
        top = (ih - new_h) // 2
        img = img.crop((0, top, iw, top + new_h))
    return img.resize((W, H), Image.Resampling.LANCZOS)


def parse_box(spec: str) -> tuple[float, float, float, float]:
    parts = [float(p.strip()) for p in spec.split(",") if p.strip()]
    if len(parts) != 4:
        raise ValueError(f"Expected 4 comma-separated floats (x1,y1,x2,y2), got: {spec!r}")
    x1, y1, x2, y2 = parts
    if not (0.0 <= x1 < x2 <= 1.0 and 0.0 <= y1 < y2 <= 1.0):
        raise ValueError(f"Normalized box values must satisfy 0<=x1<x2<=1 and 0<=y1<y2<=1, got: {parts}")
    return x1, y1, x2, y2


def apply_cleavage_motion_blur(
    img: Image.Image,
    box: tuple[float, float, float, float] = (0.45, 0.08, 0.60, 0.19),
    length: int = 41,
    angle_deg: float = 5.0,
    feather: int = 20,
    alpha: int = 252,
) -> Image.Image:
    """
    Apply a natural directional motion blur ONLY inside the feathered cleavage ellipse.
    Strictly leaves the lower pelvic triangle, cup embroidery, and waist lace sharp and untouched.
    """
    w, h = img.size
    length = max(3, int(length))
    if np is not None:
        arr = np.asarray(img, dtype=np.float32)
        rad = math.radians(angle_deg)
        dx, dy = math.cos(rad), math.sin(rad)
        acc = np.zeros_like(arr)
        half = length // 2
        offsets = range(-half, half + 1)
        for t in offsets:
            sx = int(round(t * dx))
            sy = int(round(t * dy))
            acc += np.roll(np.roll(arr, sy, axis=0), sx, axis=1)
        motion_img = Image.fromarray(np.clip(acc / len(offsets), 0, 255).astype(np.uint8), mode="RGB")
        motion_img = motion_img.filter(ImageFilter.GaussianBlur(radius=4.5))
    else:
        motion_img = img.filter(ImageFilter.GaussianBlur(radius=max(8.0, length * 0.4)))

    x1, y1, x2, y2 = box
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    fill_val = max(0, min(255, int(alpha)))
    draw.ellipse([int(x1 * w), int(y1 * h), int(x2 * w), int(y2 * h)], fill=fill_val)
    if feather > 0:
        mask = mask.filter(ImageFilter.GaussianBlur(radius=feather))
    return Image.composite(motion_img, img, mask)


def apply_candid_phone_feel(img: Image.Image, grain_strength: float = 0.08) -> Image.Image:
    if grain_strength <= 0:
        return img
    img = ImageEnhance.Contrast(img).enhance(1.02)
    gw, gh = W // 2, H // 2
    rng = random.Random(42)
    amp = max(2, int(22 * min(grain_strength, 1.0)))
    noise_bytes = bytes(max(0, min(255, 128 + rng.randint(-amp, amp))) for _ in range(gw * gh))
    noise = Image.frombytes("L", (gw, gh), noise_bytes).resize((W, H), Image.Resampling.BILINEAR)
    noise_rgb = Image.merge("RGB", (noise, noise, noise))
    alpha = min(0.08, 0.05 * (grain_strength / 0.12))
    return Image.blend(img, noise_rgb, alpha)


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for raw in text.split("\n"):
        cur = ""
        for ch in raw:
            test = cur + ch
            if draw.textbbox((0, 0), test, font=font)[2] <= max_w:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = ch
        if cur:
            lines.append(cur)
    return lines or [""]


def draw_highlighted_text_line(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    base_fill: tuple[int, int, int, int],
    highlight_fill: tuple[int, int, int, int],
    stroke_width: int = 0,
    stroke_fill: tuple[int, int, int, int] = (0, 0, 0, 0),
    shadow_offset: tuple[int, int] | None = (2, 3),
    shadow_fill: tuple[int, int, int, int] = (0, 0, 0, 120),
) -> None:
    """Draw a single text line while highlighting price numerals / anchor tokens."""
    cursor_x = x
    parts = PRICE_TOKEN_RE.split(text)
    for part in parts:
        if not part:
            continue
        is_hl = bool(PRICE_TOKEN_RE.fullmatch(part))
        fill = highlight_fill if is_hl else base_fill
        if shadow_offset is not None:
            sx, sy = shadow_offset
            draw.text(
                (cursor_x + sx, y + sy),
                part,
                font=font,
                fill=shadow_fill,
                stroke_width=stroke_width,
                stroke_fill=shadow_fill if stroke_width else None,
            )
        draw.text(
            (cursor_x, y),
            part,
            font=font,
            fill=fill,
            stroke_width=stroke_width,
            stroke_fill=stroke_fill if stroke_width else None,
        )
        adv = draw.textlength(part, font=font)
        cursor_x += int(round(adv))


def draw_xhs_outline(base: Image.Image, headline: str, subline: str, position: str, color_scheme: str) -> Image.Image:
    img = base.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    fill_rgb, stroke_rgb = OUTLINE_SCHEMES.get(color_scheme, OUTLINE_SCHEMES["yellow_black"])
    main_size = 74 if len(headline) <= 10 else (62 if len(headline) <= 14 else 52)
    main_font = load_font(main_size, bold=True)
    sub_font = load_font(36, bold=True)

    lines = wrap_lines(od, headline, main_font, W - 120)
    y_map = {
        "top": 62,
        "upper": 145,
        "upper_left": 78,
        "upper_right": 78,
        "lower": H - 310,
        "bottom": H - 235,
    }
    cy = y_map.get(position, H - 310)

    for ln in lines:
        bbox = od.textbbox((0, 0), ln, font=main_font, stroke_width=8)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        if position == "upper_left":
            x = 56
        elif position == "upper_right":
            x = max(56, W - tw - 56)
        else:
            x = (W - tw) // 2
        od.text((x + 3, cy + 4), ln, font=main_font, fill=(0, 0, 0, 115), stroke_width=8, stroke_fill=(0, 0, 0, 115))
        od.text((x, cy), ln, font=main_font, fill=fill_rgb + (255,), stroke_width=8, stroke_fill=stroke_rgb + (255,))
        cy += th + 16

    if subline:
        cy += 6
        sbbox = od.textbbox((0, 0), subline, font=sub_font, stroke_width=5)
        stw = sbbox[2] - sbbox[0]
        if position == "upper_left":
            sx = 56
        elif position == "upper_right":
            sx = max(56, W - stw - 56)
        else:
            sx = (W - stw) // 2
        od.text((sx, cy), subline, font=sub_font, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=stroke_rgb + (245,))

    return Image.alpha_composite(img, overlay).convert("RGB")


def draw_casual_note(
    base: Image.Image,
    headline: str,
    subline: str,
    position: str = "lower",
    color_scheme: str = "cream_brown",
    tilt_deg: float | None = None,
) -> Image.Image:
    """
    Pro v1.5 Xiaohongshu-native casual handwritten/note sticker overlay.
    Placed cleanly in non-blocking safe areas (default `lower` band) with gentle organic tilt.
    """
    img = base.convert("RGBA")
    main_size = 56 if len(headline) <= 10 else (48 if len(headline) <= 14 else 42)
    main_font = load_font(main_size, bold=True, style_kind="sans")
    sub_font = load_font(30, bold=False, style_kind="sans")

    tmp = ImageDraw.Draw(Image.new("RGBA", (W, H), (0, 0, 0, 0)))
    max_text_w = W - 210 if position in ("lower", "bottom", "top", "upper") else int(W * 0.54)
    lines = wrap_lines(tmp, headline, main_font, max_text_w)

    line_metrics = []
    max_lw = 0
    total_th = 0
    for ln in lines:
        b = tmp.textbbox((0, 0), ln, font=main_font)
        lw, lh = b[2] - b[0], b[3] - b[1]
        line_metrics.append((ln, lw, lh, b[1]))
        max_lw = max(max_lw, lw)
        total_th += lh + 14
    total_th = max(0, total_th - 14)

    sub_w = sub_h = sub_top = 0
    if subline:
        sb = tmp.textbbox((0, 0), subline, font=sub_font)
        sub_w, sub_h, sub_top = sb[2] - sb[0], sb[3] - sb[1], sb[1]

    pad_x, pad_y = 42, 28
    accent_bar_w = 10
    card_w = min(W - 96, max(max_lw, sub_w) + pad_x * 2 + accent_bar_w + 18)
    card_h = total_th + pad_y * 2 + (sub_h + 18 if subline else 0)

    is_dark = color_scheme == "yellow_black"
    if is_dark:
        bg_rgba = (26, 23, 21, 208)
        border_rgba = (255, 236, 168, 120)
        accent_rgba = (255, 226, 122, 255)
        text_rgba = (255, 252, 244, 255)
        hl_rgba = (255, 228, 118, 255)
        sub_rgba = (232, 224, 208, 235)
    else:
        bg_rgba = (255, 251, 243, 228)
        border_rgba = (224, 204, 178, 180)
        accent_rgba = (218, 122, 82, 255)
        text_rgba = (42, 32, 26, 255)
        hl_rgba = (196, 76, 42, 255)
        sub_rgba = (108, 88, 74, 245)

    pad_canvas = 44
    card_img = Image.new("RGBA", (card_w + pad_canvas * 2, card_h + pad_canvas * 2), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card_img)

    # Soft drop shadow
    shadow = Image.new("RGBA", card_img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle(
        [pad_canvas + 4, pad_canvas + 8, pad_canvas + card_w + 4, pad_canvas + card_h + 8],
        radius=26,
        fill=(18, 14, 10, 95),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=12))
    card_img = Image.alpha_composite(card_img, shadow)
    cd = ImageDraw.Draw(card_img)

    # Main note card
    cd.rounded_rectangle(
        [pad_canvas, pad_canvas, pad_canvas + card_w, pad_canvas + card_h],
        radius=24,
        fill=bg_rgba,
        outline=border_rgba,
        width=2,
    )
    # Left casual highlighter accent bar
    cd.rounded_rectangle(
        [pad_canvas + 22, pad_canvas + 22, pad_canvas + 22 + accent_bar_w, pad_canvas + card_h - 22],
        radius=5,
        fill=accent_rgba,
    )

    text_x = pad_canvas + 22 + accent_bar_w + 22
    cy = pad_canvas + pad_y
    for ln, _lw, lh, top_off in line_metrics:
        draw_highlighted_text_line(
            cd,
            text_x,
            cy - top_off,
            ln,
            main_font,
            base_fill=text_rgba,
            highlight_fill=hl_rgba,
            shadow_offset=None,
        )
        cy += lh + 14

    if subline:
        cy += 4
        cd.text((text_x, cy - sub_top), subline, font=sub_font, fill=sub_rgba)

    if tilt_deg is None:
        tilt_deg = random.choice([-2.0, -1.3, 1.3, 2.0])
    if abs(tilt_deg) > 0.05:
        card_img = card_img.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=True)

    cw, ch = card_img.size
    if position == "upper_left":
        px, py = 24, 24
    elif position == "upper_right":
        px, py = W - cw - 24, 24
    elif position == "top":
        px, py = (W - cw) // 2, 34
    elif position == "upper":
        px, py = (W - cw) // 2, 110
    elif position == "bottom":
        px, py = (W - cw) // 2, H - ch - 38
    else:  # "lower" — sweet spot on lower thigh safe band
        px, py = (W - cw) // 2, H - ch - 96

    px = max(8, min(W - cw - 8, px))
    py = max(8, min(H - ch - 8, py))
    img.alpha_composite(card_img, (px, py))
    return img.convert("RGB")


def draw_price_hook_card(
    base: Image.Image,
    headline: str,
    subline: str,
    position: str = "lower",
) -> Image.Image:
    """
    Pro v1.5 High-CTR Price-Anchor Question Card (frosted dark glass + bright yellow price highlights).
    Designed for lower safe area so sculpted waist-to-hip silhouette stays 100% unobstructed.
    """
    img = base.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    main_size = 62 if len(headline) <= 10 else (54 if len(headline) <= 14 else 46)
    main_font = load_font(main_size, bold=True, style_kind="sans")
    sub_font = load_font(30, bold=True, style_kind="sans")

    lines = wrap_lines(od, headline, main_font, W - 180)
    line_metrics = []
    max_lw = 0
    total_th = 0
    for ln in lines:
        b = od.textbbox((0, 0), ln, font=main_font)
        lw, lh = b[2] - b[0], b[3] - b[1]
        line_metrics.append((ln, lw, lh, b[1]))
        max_lw = max(max_lw, lw)
        total_th += lh + 14
    total_th = max(0, total_th - 14)

    sub_text = subline.strip() or "理性做攻略 · 拒绝智商税"
    sb = od.textbbox((0, 0), sub_text, font=sub_font)
    sub_w, sub_h, sub_top = sb[2] - sb[0], sb[3] - sb[1], sb[1]

    pad_x, pad_y = 48, 30
    pill_h = sub_h + 20
    pill_w = min(W - 180, sub_w + 48)
    card_w = min(W - 88, max(max_lw, pill_w) + pad_x * 2)
    card_h = pill_h + 22 + total_th + pad_y * 2

    px = (W - card_w) // 2
    if position in ("top", "upper"):
        py = 54 if position == "top" else 130
    elif position == "bottom":
        py = H - card_h - 54
    else:  # "lower"
        py = H - card_h - 115

    # Soft frosted backdrop blur behind card
    crop_box = (px, py, px + card_w, py + card_h)
    frosted = base.crop(crop_box).filter(ImageFilter.GaussianBlur(radius=14)).convert("RGBA")
    mask_round = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(mask_round).rounded_rectangle([0, 0, card_w, card_h], radius=28, fill=255)
    img.paste(frosted, (px, py), mask_round)

    # Dark translucent glaze + subtle warm gold border
    od.rounded_rectangle(
        [px, py, px + card_w, py + card_h],
        radius=28,
        fill=(22, 19, 18, 178),
        outline=(255, 232, 152, 165),
        width=2,
    )

    # Eyebrow pill
    epx = (W - pill_w) // 2
    epy = py + pad_y
    od.rounded_rectangle(
        [epx, epy, epx + pill_w, epy + pill_h],
        radius=pill_h // 2,
        fill=(255, 224, 114, 240),
    )
    od.text(((W - sub_w) // 2, epy + (pill_h - sub_h) // 2 - sub_top), sub_text, font=sub_font, fill=(32, 24, 16, 255))

    # Main headline with highlighted price numerals
    cy = epy + pill_h + 22
    for ln, lw, lh, top_off in line_metrics:
        lx = (W - lw) // 2
        draw_highlighted_text_line(
            od,
            lx,
            cy - top_off,
            ln,
            main_font,
            base_fill=(255, 255, 255, 255),
            highlight_fill=(255, 230, 118, 255),
            shadow_offset=(2, 3),
            shadow_fill=(0, 0, 0, 145),
        )
        cy += lh + 14

    return Image.alpha_composite(img, overlay).convert("RGB")


def draw_sticker_tag(base: Image.Image, headline: str, subline: str, position: str) -> Image.Image:
    img = base.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    main_size = 48 if len(headline) <= 13 else 40
    main_font = load_font(main_size, bold=True)
    bbox = od.textbbox((0, 0), headline, font=main_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    pad_x, pad_y = 44, 24
    pw = min(W - 80, tw + pad_x * 2)
    ph = th + pad_y * 2
    px = (W - pw) // 2
    if position in ("top", "upper"):
        py = 72 if position == "top" else 135
    elif position == "bottom":
        py = H - 210
    else:
        py = H - 285

    od.rounded_rectangle([px, py, px + pw, py + ph], radius=24, fill=(26, 22, 20, 198), outline=(255, 242, 204, 110), width=2)
    draw_highlighted_text_line(
        od,
        (W - tw) // 2,
        py + pad_y - 4,
        headline,
        main_font,
        base_fill=(255, 250, 238, 255),
        highlight_fill=(255, 226, 118, 255),
        shadow_offset=None,
    )

    if subline:
        sub_font = load_font(32, bold=False)
        sb = od.textbbox((0, 0), subline, font=sub_font)
        stw, sth = sb[2] - sb[0], sb[3] - sb[1]
        spw = min(W - 100, stw + 56)
        sph = sth + 24
        spx = (W - spw) // 2
        spy = py + ph + 16
        od.rounded_rectangle([spx, spy, spx + spw, spy + sph], radius=18, fill=(255, 252, 246, 225))
        od.text(((W - stw) // 2, spy + 10), subline, font=sub_font, fill=(42, 34, 30, 255))

    return Image.alpha_composite(img, overlay).convert("RGB")


def draw_bottom_ask(base: Image.Image, headline: str, subline: str) -> Image.Image:
    img = base.convert("RGBA")
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    band_h = 330
    for i in range(band_h):
        alpha = int(172 * (i / band_h) ** 1.35)
        gd.line([(0, H - band_h + i), (W, H - band_h + i)], fill=(18, 16, 15, alpha))
    img = Image.alpha_composite(img, grad)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    main_size = 58 if len(headline) <= 12 else 48
    main_font = load_font(main_size, bold=True)
    lines = wrap_lines(od, headline, main_font, W - 120)

    total_h = len(lines) * (main_size + 14) + (48 if subline else 0)
    cy = H - total_h - 68
    for ln in lines:
        b = od.textbbox((0, 0), ln, font=main_font)
        x = (W - (b[2] - b[0])) // 2
        draw_highlighted_text_line(
            od,
            x,
            cy,
            ln,
            main_font,
            base_fill=(255, 255, 255, 255),
            highlight_fill=(255, 232, 122, 255),
            shadow_offset=(2, 3),
            shadow_fill=(0, 0, 0, 155),
        )
        cy += main_size + 14

    if subline:
        sub_font = load_font(32, bold=False)
        sb = od.textbbox((0, 0), subline, font=sub_font)
        od.text(((W - (sb[2] - sb[0])) // 2, cy + 6), subline, font=sub_font, fill=(246, 238, 224, 245))

    return Image.alpha_composite(img, overlay).convert("RGB")


def render_single(
    src_image: Path,
    out_path: Path,
    style: str = "casual_note",
    headline: str = "",
    subline: str = "",
    position: str = "lower",
    color_scheme: str = "cream_brown",
    phone_grain: float = 0.08,
    allow_raw_text: bool = False,
    cleavage_motion_blur: bool = False,
    cleavage_box: tuple[float, float, float, float] = (0.45, 0.08, 0.60, 0.19),
    motion_length: int = 41,
    motion_angle: float = 5.0,
    motion_feather: int = 20,
    motion_alpha: int = 252,
    tilt_deg: float | None = None,
) -> Path:
    if not allow_raw_text and style != "clean":
        combined_overlay = (headline + " " + subline).lower()
        for bad in OVERLAY_HARDSELL_BANNED:
            if bad.lower() in combined_overlay:
                raise ValueError(
                    f"图片叠字禁止包含硬广/医疗/品牌/敏感词 '{bad}'（Pro v1.5 仅允许合规价格锚点提问与干货随笔叠字）"
                )

    img = fit_3_4(src_image)

    if cleavage_motion_blur:
        img = apply_cleavage_motion_blur(
            img,
            box=cleavage_box,
            length=motion_length,
            angle_deg=motion_angle,
            feather=motion_feather,
            alpha=motion_alpha,
        )

    if phone_grain > 0:
        img = apply_candid_phone_feel(img, phone_grain)

    if style == "clean" or not headline.strip():
        final = img
    elif style == "casual_note":
        final = draw_casual_note(img, headline.strip(), subline.strip(), position, color_scheme, tilt_deg=tilt_deg)
    elif style == "price_hook_card":
        final = draw_price_hook_card(img, headline.strip(), subline.strip(), position)
    elif style == "xhs_outline":
        final = draw_xhs_outline(img, headline.strip(), subline.strip(), position, color_scheme)
    elif style == "sticker_tag":
        final = draw_sticker_tag(img, headline.strip(), subline.strip(), position)
    elif style == "bottom_ask":
        final = draw_bottom_ask(img, headline.strip(), subline.strip())
    else:
        raise ValueError(f"Unsupported style: {style}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() in (".jpg", ".jpeg"):
        final.save(out_path, "JPEG", quality=93, subsampling=0, optimize=True)
    else:
        final.save(out_path, "PNG", optimize=True)
    return out_path


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Render 1 single 3:4 Xiaohongshu photo (Pro v1.5).")
    parser.add_argument("--image", type=Path, default=DEFAULT_REF_IMG, help="Path to source image")
    parser.add_argument(
        "--style",
        type=str,
        default="clean",
        choices=["clean", "casual_note", "price_hook_card", "xhs_outline", "sticker_tag", "bottom_ask"],
    )
    parser.add_argument(
        "--random-overlay",
        action="store_true",
        help="Automatically pick a random Pro v1.5 price-anchor/casual headline, subline, style, and safe position",
    )
    parser.add_argument("--headline", type=str, default="")
    parser.add_argument("--subline", type=str, default="")
    parser.add_argument(
        "--position",
        type=str,
        default="lower",
        choices=["lower", "bottom", "top", "upper", "upper_left", "upper_right"],
    )
    parser.add_argument("--color-scheme", type=str, default="cream_brown", choices=list(OUTLINE_SCHEMES.keys()))
    parser.add_argument("--tilt", type=float, default=None, help="Optional rotation angle in degrees for casual_note")
    parser.add_argument("--seed", type=int, default=None, help="Optional RNG seed for --random-overlay")
    parser.add_argument("--phone-grain", type=float, default=0.08)
    parser.add_argument(
        "--cleavage-motion-blur",
        action="store_true",
        help="Apply feathered horizontal motion blur ONLY over the cleavage ellipse (pelvic triangle untouched)",
    )
    parser.add_argument(
        "--pose-preset",
        type=str,
        default="",
        choices=["", *POSE_CLEAVAGE_BOXES.keys()],
        help="Optional pose-calibrated cleavage ellipse preset (ignored if --cleavage-box is explicitly provided)",
    )
    parser.add_argument(
        "--cleavage-box",
        type=str,
        default="",
        help="Explicit normalized x1,y1,x2,y2 ellipse for cleavage motion blur (overrides --pose-preset)",
    )
    parser.add_argument("--motion-length", type=int, default=41)
    parser.add_argument("--motion-angle", type=float, default=5.0)
    parser.add_argument("--motion-feather", type=int, default=20)
    parser.add_argument("--motion-alpha", type=int, default=252)
    parser.add_argument("--allow-raw-text", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("./output/note_single.jpg"))
    args = parser.parse_args()

    if not args.image.exists():
        raise FileNotFoundError(f"Input image not found: {args.image}")

    if args.seed is not None:
        random.seed(args.seed)

    style = args.style
    headline = args.headline
    subline = args.subline
    position = args.position
    color_scheme = args.color_scheme

    if args.random_overlay:
        if style == "clean":
            style = random.choice(RANDOM_OVERLAY_STYLES)
        if not headline.strip():
            h_pick, s_pick = random.choice(CASUAL_OVERLAY_POOL)
            headline = h_pick
            if not subline.strip():
                subline = s_pick if random.random() < 0.8 else ""
        if color_scheme == "cream_brown" and style in ("casual_note", "xhs_outline"):
            color_scheme = random.choice(list(OUTLINE_SCHEMES.keys()))

    if args.cleavage_box.strip():
        box = parse_box(args.cleavage_box)
    elif args.pose_preset:
        box = POSE_CLEAVAGE_BOXES[args.pose_preset]
    else:
        box = (0.45, 0.08, 0.60, 0.19)

    out_file = render_single(
        src_image=args.image,
        out_path=args.out,
        style=style,
        headline=headline,
        subline=subline,
        position=position,
        color_scheme=color_scheme,
        phone_grain=args.phone_grain,
        allow_raw_text=args.allow_raw_text,
        cleavage_motion_blur=args.cleavage_motion_blur,
        cleavage_box=box,
        motion_length=args.motion_length,
        motion_angle=args.motion_angle,
        motion_feather=args.motion_feather,
        motion_alpha=args.motion_alpha,
        tilt_deg=args.tilt,
    )
    print(
        f"GENERATED_SINGLE_SHOT: {out_file.resolve()} "
        f"(style={style}, headline={headline!r}, subline={subline!r}, position={position})"
    )


if __name__ == "__main__":
    main()
