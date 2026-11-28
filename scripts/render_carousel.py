#!/usr/bin/env python3
"""
Nobeemas (璐比玛斯) 3:4 Xiaohongshu Dynamic Carousel Generator (v2.0, 1080x1440 PNG).

Supports:
  - 4 quiet-luxury color themes: ivory_gold, french_mocha, rose_taupe, pearl_noir
  - 3 layouts:
      * 3card        : Cover + Process Card + Comparison/Personas Card
      * hybrid_photo : Cover + Second AI Real-Scene Photo (with editorial caption) + Guide/QA Card
      * editorial_qa : Cover + Salon-Grade Q&A Card + Process Card
  - Full custom card text via --card-config <cards.json> so every post has unique visuals & copy.

Usage:
  python scripts/render_carousel.py --city 佛山 --theme french_mocha --layout editorial_qa --out-dir ./output/foshan
  python scripts/render_carousel.py --city 杭州 --theme rose_taupe --layout hybrid_photo \
      --base-image ./ai_cover.png --second-image ./ai_scene.png --card-config ./cards.json --out-dir ./output/hz
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any
from PIL import Image, ImageDraw, ImageFont

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_COVER_SRC = SKILL_ROOT / "resources" / "cover_base_kit.jpg"
DEFAULT_8_CITIES = ["杭州", "宁波", "深圳", "佛山", "成都", "厦门", "青岛", "长沙"]

W, H = 1080, 1440

THEMES: dict[str, dict[str, tuple[int, int, int]]] = {
    "ivory_gold": {
        "bg": (249, 246, 241),
        "card_bg": (255, 253, 249),
        "muted_card": (244, 240, 235),
        "muted_border": (220, 212, 202),
        "accent": (176, 141, 87),
        "accent_light": (232, 220, 200),
        "accent_soft": (242, 235, 225),
        "ink_dark": (44, 37, 32),
        "ink_med": (102, 89, 78),
        "ink_soft": (146, 133, 121),
        "pill_bg": (44, 37, 32),
        "pill_text": (249, 244, 236),
        "footer_bg": (44, 37, 32),
        "footer_sub": (232, 220, 200),
        "footer_main": (255, 250, 244),
    },
    "french_mocha": {
        "bg": (246, 240, 233),
        "card_bg": (253, 249, 244),
        "muted_card": (237, 229, 220),
        "muted_border": (211, 198, 184),
        "accent": (148, 104, 68),
        "accent_light": (222, 205, 188),
        "accent_soft": (238, 226, 214),
        "ink_dark": (54, 40, 31),
        "ink_med": (107, 86, 72),
        "ink_soft": (150, 130, 115),
        "pill_bg": (64, 46, 35),
        "pill_text": (250, 244, 237),
        "footer_bg": (58, 42, 32),
        "footer_sub": (225, 208, 190),
        "footer_main": (255, 249, 242),
    },
    "rose_taupe": {
        "bg": (248, 244, 243),
        "card_bg": (254, 251, 250),
        "muted_card": (240, 234, 233),
        "muted_border": (219, 209, 207),
        "accent": (158, 114, 112),
        "accent_light": (227, 211, 209),
        "accent_soft": (243, 233, 232),
        "ink_dark": (52, 43, 44),
        "ink_med": (108, 94, 95),
        "ink_soft": (150, 136, 137),
        "pill_bg": (62, 49, 51),
        "pill_text": (252, 247, 246),
        "footer_bg": (58, 46, 48),
        "footer_sub": (232, 215, 213),
        "footer_main": (255, 250, 249),
    },
    "pearl_noir": {
        "bg": (244, 242, 239),
        "card_bg": (252, 251, 249),
        "muted_card": (235, 232, 227),
        "muted_border": (208, 203, 196),
        "accent": (166, 133, 76),
        "accent_light": (218, 207, 186),
        "accent_soft": (237, 231, 220),
        "ink_dark": (28, 27, 26),
        "ink_med": (84, 80, 75),
        "ink_soft": (132, 126, 119),
        "pill_bg": (26, 25, 24),
        "pill_text": (246, 239, 226),
        "footer_bg": (26, 25, 24),
        "footer_sub": (219, 200, 165),
        "footer_main": (255, 252, 246),
    },
}


def find_font(bold: bool = False) -> str:
    candidates = (
        [
            r"C:\Windows\Fonts\msyhbd.ttc",
            r"C:\Windows\Fonts\simhei.ttf",
            r"C:\Windows\Fonts\Dengb.ttf",
            "/System/Library/Fonts/PingFang.ttc",
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\msyh.ttc",
            r"C:\Windows\Fonts\Deng.ttf",
            r"C:\Windows\Fonts\simsun.ttc",
            "/System/Library/Fonts/PingFang.ttc",
            "/System/Library/Fonts/STHeiti Light.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(
        "No Chinese TrueType font found. Please install Microsoft YaHei / PingFang / NotoSansCJK."
    )


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(find_font(bold), size)


def fit_3_4(src: Path) -> Image.Image:
    img = Image.open(src).convert("RGBA")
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


def draw_centered(draw: ImageDraw.ImageDraw, text: str, y: int, font: ImageFont.FreeTypeFont, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, y), text, font=font, fill=fill)
    return bbox[3] - bbox[1]


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    y: int,
    max_w: int,
    font: ImageFont.FreeTypeFont,
    fill,
    line_gap: int = 12,
) -> int:
    lines: list[str] = []
    cur = ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        test = cur + ch
        if draw.textbbox((0, 0), test, font=font)[2] <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    cy = y
    for ln in lines:
        draw.text((x, cy), ln, font=font, fill=fill)
        lh = draw.textbbox((0, 0), ln or "国", font=font)[3]
        cy += lh + line_gap
    return cy


def make_slide_cover(
    cover_src: Path,
    out_path: Path,
    theme: dict[str, tuple[int, int, int]],
    pill_text: str,
    main_title: str,
    subtitle: str,
    city_line: str,
    brand_footer: str,
) -> Path:
    img = fit_3_4(cover_src)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    pill_font = load_font(31, True)
    pill_tw = od.textbbox((0, 0), pill_text, font=pill_font)[2]
    pill_w = max(540, min(W - 100, pill_tw + 110))
    pill_h = 74
    px = (W - pill_w) // 2
    py = 68
    od.rounded_rectangle([px, py, px + pill_w, py + pill_h], radius=37, fill=theme["pill_bg"] + (205,))
    draw_centered(od, pill_text, py + 17, pill_font, theme["pill_text"] + (255,))

    band_top = H - 365
    od.rectangle([0, band_top, W, H], fill=theme["bg"] + (242,))
    od.line([(90, band_top + 2), (W - 90, band_top + 2)], fill=theme["accent"] + (255,), width=3)

    title_size = 64 if len(main_title) <= 11 else 54
    draw_centered(od, main_title, band_top + 42, load_font(title_size, True), theme["ink_dark"] + (255,))
    draw_centered(od, subtitle, band_top + 138, load_font(30, False), theme["ink_med"] + (255,))
    od.line([(390, band_top + 206), (W - 390, band_top + 206)], fill=theme["accent"] + (200,), width=2)
    draw_centered(od, city_line, band_top + 232, load_font(28, True), theme["accent"] + (255,))
    draw_centered(od, brand_footer, band_top + 292, load_font(24, False), theme["ink_soft"] + (255,))

    out = Image.alpha_composite(img, overlay).convert("RGB")
    out.save(out_path, "PNG", optimize=True)
    return out_path


def make_slide_photo_caption(
    photo_src: Path,
    out_path: Path,
    theme: dict[str, tuple[int, int, int]],
    kicker: str,
    caption_title: str,
    caption_body: str,
) -> Path:
    img = fit_3_4(photo_src)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    box_h = 260
    by = H - box_h - 60
    od.rounded_rectangle(
        [64, by, W - 64, by + box_h],
        radius=26,
        fill=theme["bg"] + (235,),
        outline=theme["accent"] + (210,),
        width=2,
    )
    od.text((104, by + 30), kicker, font=load_font(22, True), fill=theme["accent"] + (255,))
    od.text((104, by + 68), caption_title, font=load_font(40, True), fill=theme["ink_dark"] + (255,))
    draw_wrapped(od, caption_body, 104, by + 132, W - 208, load_font(26, False), theme["ink_med"] + (255,), line_gap=10)

    out = Image.alpha_composite(img, overlay).convert("RGB")
    out.save(out_path, "PNG", optimize=True)
    return out_path


def make_slide_process(
    out_path: Path,
    theme: dict[str, tuple[int, int, int]],
    kicker: str,
    heading: str,
    subheading: str,
    steps: list[tuple[str, str, str]],
    footer_title: str,
    city_line: str,
) -> Path:
    img = Image.new("RGB", (W, H), theme["bg"])
    d = ImageDraw.Draw(img)
    d.rectangle([38, 38, W - 38, H - 38], outline=theme["accent_light"], width=3)

    draw_centered(d, kicker, 86, load_font(24, False), theme["accent"])
    draw_centered(d, heading, 132, load_font(52, True), theme["ink_dark"])
    draw_centered(d, subheading, 214, load_font(27, False), theme["ink_med"])
    d.line([(240, 274), (W - 240, 274)], fill=theme["accent"], width=2)

    cy = 315
    for num, title, desc in steps[:4]:
        box_h = 205
        d.rounded_rectangle([84, cy, W - 84, cy + box_h], radius=22, fill=theme["card_bg"], outline=theme["accent_light"], width=2)
        d.rounded_rectangle([118, cy + 32, 194, cy + 108], radius=16, fill=theme["accent_soft"])
        d.text((134, cy + 48), num, font=load_font(36, True), fill=theme["accent"])
        d.text((224, cy + 30), title, font=load_font(33, True), fill=theme["ink_dark"])
        draw_wrapped(d, desc, 224, cy + 84, W - 340, load_font(24, False), theme["ink_med"], line_gap=10)
        cy += box_h + 26

    fy = H - 178
    d.rounded_rectangle([84, fy, W - 84, fy + 102], radius=18, fill=theme["footer_bg"])
    draw_centered(d, footer_title, fy + 16, load_font(24, False), theme["footer_sub"])
    draw_centered(d, city_line, fy + 54, load_font(27, True), theme["footer_main"])

    img.save(out_path, "PNG", optimize=True)
    return out_path


def make_slide_qa(
    out_path: Path,
    theme: dict[str, tuple[int, int, int]],
    kicker: str,
    heading: str,
    subheading: str,
    qa_items: list[tuple[str, str]],
    footer_note: str,
) -> Path:
    img = Image.new("RGB", (W, H), theme["bg"])
    d = ImageDraw.Draw(img)
    d.rectangle([38, 38, W - 38, H - 38], outline=theme["accent_light"], width=3)

    draw_centered(d, kicker, 86, load_font(24, False), theme["accent"])
    draw_centered(d, heading, 132, load_font(50, True), theme["ink_dark"])
    draw_centered(d, subheading, 210, load_font(27, False), theme["ink_med"])
    d.line([(240, 268), (W - 240, 268)], fill=theme["accent"], width=2)

    cy = 306
    for idx, (q, a) in enumerate(qa_items[:4], 1):
        box_h = 216
        d.rounded_rectangle([84, cy, W - 84, cy + box_h], radius=22, fill=theme["card_bg"], outline=theme["accent_light"], width=2)
        d.rounded_rectangle([114, cy + 28, 178, cy + 72], radius=12, fill=theme["accent"])
        d.text((126, cy + 34), f"Q{idx}", font=load_font(26, True), fill=(255, 252, 248))
        d.text((198, cy + 30), q, font=load_font(31, True), fill=theme["ink_dark"])
        draw_wrapped(d, a, 118, cy + 92, W - 236, load_font(24, False), theme["ink_med"], line_gap=10)
        cy += box_h + 24

    draw_centered(d, footer_note, H - 108, load_font(25, True), theme["accent"])
    img.save(out_path, "PNG", optimize=True)
    return out_path


def make_slide_guide(
    out_path: Path,
    theme: dict[str, tuple[int, int, int]],
    kicker: str,
    heading: str,
    subheading: str,
    left_title: str,
    left_items: list[str],
    right_title: str,
    right_items: list[str],
    persona_heading: str,
    personas: list[tuple[str, str]],
    bottom_note: str,
) -> Path:
    img = Image.new("RGB", (W, H), theme["bg"])
    d = ImageDraw.Draw(img)
    d.rectangle([38, 38, W - 38, H - 38], outline=theme["accent_light"], width=3)

    draw_centered(d, kicker, 86, load_font(24, False), theme["accent"])
    draw_centered(d, heading, 132, load_font(50, True), theme["ink_dark"])
    draw_centered(d, subheading, 212, load_font(27, False), theme["ink_med"])
    d.line([(240, 270), (W - 240, 270)], fill=theme["accent"], width=2)

    col_y, col_h = 310, 470
    d.rounded_rectangle([84, col_y, 520, col_y + col_h], radius=22, fill=theme["muted_card"], outline=theme["muted_border"], width=2)
    d.text((126, col_y + 34), left_title, font=load_font(32, True), fill=theme["ink_med"])
    d.line([(126, col_y + 92), (478, col_y + 92)], fill=theme["muted_border"], width=2)
    ly = col_y + 122
    for it in left_items[:5]:
        ly = draw_wrapped(d, it, 122, ly, 360, load_font(24, False), theme["ink_soft"], line_gap=8) + 14

    d.rounded_rectangle([560, col_y, W - 84, col_y + col_h], radius=22, fill=theme["card_bg"], outline=theme["accent"], width=3)
    d.text((602, col_y + 34), right_title, font=load_font(32, True), fill=theme["accent"])
    d.line([(602, col_y + 92), (W - 126, col_y + 92)], fill=theme["accent_light"], width=2)
    ry = col_y + 122
    for it in right_items[:5]:
        ry = draw_wrapped(d, it, 598, ry, 360, load_font(24, False), theme["ink_dark"], line_gap=8) + 14

    sy = 824
    d.text((92, sy), persona_heading, font=load_font(33, True), fill=theme["ink_dark"])
    py = sy + 64
    for i, (pt, pd) in enumerate(personas[:4]):
        col, row = i % 2, i // 2
        bx = 84 + col * 476
        by = py + row * 170
        d.rounded_rectangle([bx, by, bx + 436, by + 146], radius=18, fill=theme["card_bg"], outline=theme["accent_light"], width=2)
        d.text((bx + 26, by + 22), pt, font=load_font(27, True), fill=theme["accent"])
        draw_wrapped(d, pd, bx + 26, by + 66, 384, load_font(22, False), theme["ink_med"], line_gap=6)

    draw_centered(d, bottom_note, H - 108, load_font(25, True), theme["ink_med"])
    img.save(out_path, "PNG", optimize=True)
    return out_path


DEFAULT_STEPS = [
    ("01", "同城预约 · 沟通穿衣困扰", "确认所在城区与穿衣需求（产后胸型变化、副乳显壮或礼服穿搭），提前配齐美容院同款版型样衣箱。"),
    ("02", "女性资深量体师 · 持证上门", "全程女老师佩戴工牌上门，携带独立洁净封存样衣与专业量具，家里独处或家人陪同都安心私密。"),
    ("03", "多维精测 · 现场试穿体验", "细测胸底盘宽度、胸距、胸位与肩背厚薄，现场试穿感受人体工学分段微压与外穿修身衣平滑度。"),
    ("04", "明码标价 · 不办美容院大卡", "免费体验不强推不办卡，不合适可只测不买并获赠选码参考；定制款含后期体型变化调码维护售后。"),
]

DEFAULT_QA = [
    ("和普通通码内衣差在哪里？", "普通通码只看上下胸围 2 个数，容易空杯勒副乳；我们主打高端美容院同款港系私人定制线（nobeemas 璐比玛斯），按胸底盘、胸距、背厚多维精测配版。"),
    ("上门量体是女老师吗？安全吗？", "100% 全程女性资深量体师持规范工牌上门，携带独立洁净封存样衣箱，在家卧室独处或家人陪同都安心。"),
    ("免费上门会不会硬推办几万大卡？", "绝不办美容院大卡、明码标价不强推！试穿体验完全免费，不满意可以只测不买，我们照样为您整理一份专属选码参考。"),
    ("定制价位与透气度怎么样？", "采用高弹透气网孔面料与精致蕾丝，日常穿不闷汗；客单属千元级至套装定制档位，含后期体型变化调码维护，穿得长久更省心。"),
]

DEFAULT_LEFT_ITEMS = [
    "• 仅参考上下胸围 2 个数字",
    "• 忽略胸底盘宽窄与胸距差异",
    "• 容易空杯、压胸、跑杯滑肩",
    "• 穿修身衣侧边易显副乳勒痕",
    "• 买错难退换，衣柜反复闲置",
]

DEFAULT_RIGHT_ITEMS = [
    "✓ 细测胸底盘、胸距、背厚等多维数据",
    "✓ 美容院同款样衣上门，现场套外衣看轮廓",
    "✓ 加宽侧比与分段微压，透气不闷汗",
    "✓ 不用办美容院大卡，明码标价可只测不买",
    "✓ 璐比玛斯同源工艺，含后期调码售后",
]

DEFAULT_PERSONAS = [
    ("产后恢复期妈妈", "居家不便出门，重新评估胸型变化与柔和承托"),
    ("大胸 / 副乳困扰", "实体店难选码、试穿尴尬，在家轻松试到合身款"),
    ("备婚新娘 / 礼服穿搭", "婚纱、旗袍、敬酒服需要隐形贴合的精细版型"),
    ("不想办美容院大卡", "喜欢高端院线版型品质，但拒绝推销办卡套路"),
]


def render_set(
    out_dir: Path,
    cover_src: Path,
    city: str | None = None,
    cities: list[str] | None = None,
    theme_name: str = "ivory_gold",
    layout: str = "3card",
    second_image: Path | None = None,
    main_title: str = "美容院同款 · 免费上门试用",
    subtitle: str = "璐比玛斯高定版型1对1试穿 · 不办美容院大卡",
    brand_footer: str = "高端美容院同款工艺  |  nobeemas 璐比玛斯私人定制线",
    card_config: dict[str, Any] | None = None,
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    theme = THEMES.get(theme_name, THEMES["ivory_gold"])
    cfg = card_config or {}

    if city:
        default_pill = f"{city}开启 · 女性资深量体师免费上门试用"
        default_city_line = f"{city}核心城区开放预约 · 每日限约 3 位免费试用"
        default_footer_title = f"{city}同城女性专属 · 美容院同款免费上门试用"
    else:
        target_cities = cities or DEFAULT_8_CITIES
        default_pill = f"{len(target_cities)}城开启 · 女性资深量体师免费上门试用"
        default_city_line = " · ".join(target_cities)
        default_footer_title = f"首批 {len(target_cities)} 城核心城区开放免费试用（单城每日限额）"

    cover_cfg = cfg.get("cover", {})
    pill_text = cover_cfg.get("pill_text", default_pill)
    final_title = cover_cfg.get("main_title", main_title)
    final_subtitle = cover_cfg.get("subtitle", subtitle)
    city_line = cover_cfg.get("city_line", default_city_line)
    final_brand_footer = cover_cfg.get("brand_footer", brand_footer)

    p1 = make_slide_cover(
        cover_src,
        out_dir / "slide1_cover.png",
        theme,
        pill_text,
        final_title,
        final_subtitle,
        city_line,
        final_brand_footer,
    )

    proc_cfg = cfg.get("process", {})
    raw_steps = proc_cfg.get("steps")
    steps = [(s[0], s[1], s[2]) for s in raw_steps] if raw_steps else DEFAULT_STEPS

    qa_cfg = cfg.get("qa", {})
    raw_qa = qa_cfg.get("items")
    qa_items = [(item[0], item[1]) for item in raw_qa] if raw_qa else DEFAULT_QA

    guide_cfg = cfg.get("guide", {})
    raw_personas = guide_cfg.get("personas")
    personas = [(p[0], p[1]) for p in raw_personas] if raw_personas else DEFAULT_PERSONAS

    if layout == "hybrid_photo" and second_image and second_image.exists():
        photo_cfg = cfg.get("photo_slide", {})
        p2 = make_slide_photo_caption(
            second_image,
            out_dir / "slide2_scene.png",
            theme,
            photo_cfg.get("kicker", "PRIVATE ATELIER AT HOME"),
            photo_cfg.get("title", "在家试穿美容院同款 · 轮廓平整不闷汗"),
            photo_cfg.get("body", "女性资深量体师携独立封存样衣上门，现场套上自己的修身针织衫或白衬衫，直观感受加宽侧比与分段微压承托。"),
        )
        p3 = make_slide_guide(
            out_dir / "slide3_guide.png",
            theme,
            guide_cfg.get("kicker", "FITTING GUIDE"),
            guide_cfg.get("heading", "为什么买对尺码依然总踩雷？"),
            guide_cfg.get("subheading", "普通通码网购  VS  美容院同款 1对1 定制"),
            guide_cfg.get("left_title", "普通通码选购"),
            guide_cfg.get("left_items", DEFAULT_LEFT_ITEMS),
            guide_cfg.get("right_title", "美容院同款私定"),
            guide_cfg.get("right_items", DEFAULT_RIGHT_ITEMS),
            guide_cfg.get("persona_heading", "这 4 类姐妹特别适合预约免费上门体验"),
            personas,
            guide_cfg.get("bottom_note", "千元级至套装高定档位  ·  明码标价  ·  不办美容院大卡"),
        )
        return [p1, p2, p3]

    if layout == "editorial_qa":
        p2 = make_slide_qa(
            out_dir / "slide2_qa.png",
            theme,
            qa_cfg.get("kicker", "HONEST Q&A"),
            qa_cfg.get("heading", "关于免费上门量体 · 4 句大实话"),
            qa_cfg.get("subheading", "高端美容院同款体验  ·  提前透明说清绝无套路"),
            qa_items,
            qa_cfg.get("footer_note", f"{city_line}  ·  明码标价不强推"),
        )
        p3 = make_slide_process(
            out_dir / "slide3_process.png",
            theme,
            proc_cfg.get("kicker", "PRIVATE FITTING SERVICE"),
            proc_cfg.get("heading", "免费上门量体 · 透明全流程"),
            proc_cfg.get("subheading", "全程女性资深量体师上门  ·  安心私密  ·  可只测不买"),
            steps,
            proc_cfg.get("footer_title", default_footer_title),
            city_line,
        )
        return [p1, p2, p3]

    # Default: 3card
    p2 = make_slide_process(
        out_dir / "slide2_process.png",
        theme,
        proc_cfg.get("kicker", "PRIVATE FITTING SERVICE"),
        proc_cfg.get("heading", "免费上门量体 · 透明全流程"),
        proc_cfg.get("subheading", "全程女性资深量体师上门  ·  安心私密  ·  可只测不买"),
        steps,
        proc_cfg.get("footer_title", default_footer_title),
        city_line,
    )
    p3 = make_slide_guide(
        out_dir / "slide3_guide.png",
        theme,
        guide_cfg.get("kicker", "FITTING GUIDE"),
        guide_cfg.get("heading", "为什么买对尺码依然总踩雷？"),
        guide_cfg.get("subheading", "普通通码网购  VS  美容院同款 1对1 定制"),
        guide_cfg.get("left_title", "普通通码选购"),
        guide_cfg.get("left_items", DEFAULT_LEFT_ITEMS),
        guide_cfg.get("right_title", "美容院同款私定"),
        guide_cfg.get("right_items", DEFAULT_RIGHT_ITEMS),
        guide_cfg.get("persona_heading", "这 4 类姐妹特别适合预约免费上门体验"),
        personas,
        guide_cfg.get("bottom_note", "千元级至套装高定档位  ·  明码标价  ·  不办美容院大卡"),
    )
    return [p1, p2, p3]


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 3:4 dynamic quiet-luxury Xiaohongshu carousel cards (v2.0).")
    parser.add_argument("--city", type=str, default=None, help="Single city mode (e.g., 佛山)")
    parser.add_argument("--cities", type=str, default=None, help="Comma-separated cities for multi-city mode")
    parser.add_argument("--batch-8-cities", action="store_true", help="Render separate folders for all 8 cities")
    parser.add_argument("--theme", type=str, default="ivory_gold", choices=list(THEMES.keys()), help="Color palette theme")
    parser.add_argument("--layout", type=str, default="3card", choices=["3card", "hybrid_photo", "editorial_qa"], help="Slide composition layout")
    parser.add_argument("--base-image", type=Path, default=DEFAULT_COVER_SRC, help="Path to fresh 3:4 AI cover image")
    parser.add_argument("--second-image", type=Path, default=None, help="Optional 2nd fresh AI photo for hybrid_photo layout")
    parser.add_argument("--card-config", type=Path, default=None, help="Optional JSON file overriding all slide texts")
    parser.add_argument("--title", type=str, default="美容院同款 · 免费上门试用", help="Main cover headline")
    parser.add_argument("--subtitle", type=str, default="璐比玛斯高定版型1对1试穿 · 不办美容院大卡", help="Cover subtitle")
    parser.add_argument("--brand-footer", type=str, default="高端美容院同款工艺  |  nobeemas 璐比玛斯私人定制线", help="Cover brand footer")
    parser.add_argument("--out-dir", type=Path, default=Path("./output"), help="Output directory")
    args = parser.parse_args()

    if not args.base_image.exists():
        raise FileNotFoundError(f"Base cover image not found: {args.base_image}")

    card_cfg = json.loads(args.card_config.read_text(encoding="utf-8")) if args.card_config else None

    if args.batch_8_cities:
        theme_keys = list(THEMES.keys())
        for idx, c in enumerate(DEFAULT_8_CITIES):
            t_name = theme_keys[idx % len(theme_keys)] if args.theme == "ivory_gold" else args.theme
            paths = render_set(
                args.out_dir / c,
                args.base_image,
                city=c,
                theme_name=t_name,
                layout=args.layout,
                second_image=args.second_image,
                main_title=args.title,
                subtitle=args.subtitle,
                brand_footer=args.brand_footer,
                card_config=card_cfg,
            )
            print(f"[{c}] ({t_name}/{args.layout}) generated {len(paths)} slides -> {args.out_dir / c}")
    else:
        city_list = [x.strip() for x in args.cities.split(",") if x.strip()] if args.cities else None
        paths = render_set(
            args.out_dir,
            args.base_image,
            city=args.city,
            cities=city_list,
            theme_name=args.theme,
            layout=args.layout,
            second_image=args.second_image,
            main_title=args.title,
            subtitle=args.subtitle,
            brand_footer=args.brand_footer,
            card_config=card_cfg,
        )
        print("GENERATED:", [str(p) for p in paths])


if __name__ == "__main__":
    main()
