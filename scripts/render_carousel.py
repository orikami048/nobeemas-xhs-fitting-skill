#!/usr/bin/env python3
"""
Nobeemas (璐比玛斯) 3:4 Xiaohongshu Carousel Generator (1080x1440 PNG).

Generates 3 quiet-luxury, 100%-compliant Xiaohongshu slides:
  1. slide1_cover.png   - Editorial fitting-kit cover with top pill & city strip
  2. slide2_process.png - Transparent 4-step free in-home female stylist process
  3. slide3_guide.png   - Standard sizing vs. 1-on-1 custom fitting guide & 4 personas

Usage:
  python scripts/render_carousel.py --out-dir ./output/8cities
  python scripts/render_carousel.py --city 杭州 --out-dir ./output/hangzhou
  python scripts/render_carousel.py --batch-8-cities --out-dir ./output/batch
"""

import argparse
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_COVER_SRC = SKILL_ROOT / "resources" / "cover_base_kit.jpg"
DEFAULT_8_CITIES = ["杭州", "宁波", "深圳", "佛山", "成都", "厦门", "青岛", "长沙"]

W, H = 1080, 1440

# Quiet-luxury palette: warm ivory, champagne gold, espresso ink
BG_IVORY = (249, 246, 241)
CARD_BG = (255, 253, 249)
GOLD = (176, 141, 87)
GOLD_LIGHT = (232, 220, 200)
INK_DARK = (44, 37, 32)
INK_MED = (102, 89, 78)
INK_SOFT = (146, 133, 121)
ACCENT_SOFT = (242, 235, 225)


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
    line_gap: int = 14,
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


def make_slide1(
    cover_src: Path,
    out_dir: Path,
    pill_text: str,
    main_title: str,
    subtitle: str,
    city_line: str,
    brand_footer: str,
) -> Path:
    img = Image.open(cover_src).convert("RGBA")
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
    img = img.resize((W, H), Image.Resampling.LANCZOS)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Top editorial pill (auto-sized width with comfortable padding)
    pill_font = load_font(32, True)
    pill_tw = od.textbbox((0, 0), pill_text, font=pill_font)[2]
    pill_w = max(560, min(W - 120, pill_tw + 110))
    pill_h = 74
    px = (W - pill_w) // 2
    py = 68
    od.rounded_rectangle([px, py, px + pill_w, py + pill_h], radius=37, fill=(44, 37, 32, 198))
    draw_centered(od, pill_text, py + 17, pill_font, (249, 244, 236, 255))

    # Bottom luxury frosted magazine band
    band_top = H - 365
    od.rectangle([0, band_top, W, H], fill=(249, 246, 241, 240))
    od.line([(90, band_top + 2), (W - 90, band_top + 2)], fill=(176, 141, 87, 255), width=3)

    draw_centered(od, main_title, band_top + 42, load_font(66, True), INK_DARK + (255,))
    draw_centered(od, subtitle, band_top + 138, load_font(31, False), INK_MED + (255,))
    od.line([(390, band_top + 206), (W - 390, band_top + 206)], fill=GOLD + (200,), width=2)
    draw_centered(od, city_line, band_top + 232, load_font(29, True), GOLD + (255,))
    draw_centered(od, brand_footer, band_top + 292, load_font(24, False), INK_SOFT + (255,))

    out = Image.alpha_composite(img, overlay).convert("RGB")
    out_path = out_dir / "slide1_cover.png"
    out.save(out_path, "PNG", optimize=True)
    return out_path


def make_slide2(out_dir: Path, footer_title: str, city_line: str) -> Path:
    img = Image.new("RGB", (W, H), BG_IVORY)
    d = ImageDraw.Draw(img)
    d.rectangle([38, 38, W - 38, H - 38], outline=GOLD_LIGHT, width=3)

    draw_centered(d, "PRIVATE FITTING SERVICE", 86, load_font(24, False), GOLD)
    draw_centered(d, "免费上门量体 · 透明全流程", 132, load_font(54, True), INK_DARK)
    draw_centered(d, "全程女性资深量体师上门  ·  安心私密  ·  可只测不买", 214, load_font(28, False), INK_MED)
    d.line([(240, 274), (W - 240, 274)], fill=GOLD, width=2)

    steps = [
        ("01", "同城预约 · 精准沟通需求", "确认所在城区与核心穿衣困扰（产后胸型变化、副乳外扩、大胸显壮或礼服穿搭），提前匹配携带多款版型样衣。"),
        ("02", "女性资深量体师 · 持证上门", "佩戴规范工牌、携带独立洁净封存样衣与专业量具上门，女士独处空间或家人陪同均可，全程守护个人隐私。"),
        ("03", "多维精测 · 现场试穿体验", "超越常规2项尺码，细测底盘宽度、胸距、胸位高低、肩背厚薄等数据，现场试穿感受人体工学分段微压与承托感。"),
        ("04", "透明定制 · 不强推不办卡", "明码标价，不满意可只测不买并获赠专属胸型选码参考；定制款涵盖后期体型变化调码维护，穿得长久更省心。"),
    ]

    cy = 315
    for num, title, desc in steps:
        box_h = 205
        d.rounded_rectangle([84, cy, W - 84, cy + box_h], radius=22, fill=CARD_BG, outline=GOLD_LIGHT, width=2)
        d.rounded_rectangle([118, cy + 32, 194, cy + 108], radius=16, fill=ACCENT_SOFT)
        d.text((134, cy + 48), num, font=load_font(36, True), fill=GOLD)
        d.text((224, cy + 30), title, font=load_font(34, True), fill=INK_DARK)
        draw_wrapped(d, desc, 224, cy + 84, W - 340, load_font(25, False), INK_MED, line_gap=10)
        cy += box_h + 26

    fy = H - 178
    d.rounded_rectangle([84, fy, W - 84, fy + 102], radius=18, fill=INK_DARK)
    draw_centered(d, footer_title, fy + 16, load_font(25, False), GOLD_LIGHT)
    draw_centered(d, city_line, fy + 54, load_font(28, True), (255, 250, 244))

    out_path = out_dir / "slide2_process.png"
    img.save(out_path, "PNG", optimize=True)
    return out_path


def make_slide3(out_dir: Path) -> Path:
    img = Image.new("RGB", (W, H), BG_IVORY)
    d = ImageDraw.Draw(img)
    d.rectangle([38, 38, W - 38, H - 38], outline=GOLD_LIGHT, width=3)

    draw_centered(d, "FITTING GUIDE", 86, load_font(24, False), GOLD)
    draw_centered(d, "为什么买对尺码依然总踩雷？", 132, load_font(52, True), INK_DARK)
    draw_centered(d, "通码网购  VS  1对1女性量体师私人定制", 212, load_font(28, False), INK_MED)
    d.line([(240, 270), (W - 240, 270)], fill=GOLD, width=2)

    col_y, col_h = 310, 470
    d.rounded_rectangle([84, col_y, 520, col_y + col_h], radius=22, fill=(244, 240, 235), outline=(220, 212, 202), width=2)
    d.text((126, col_y + 34), "普通通码选购", font=load_font(34, True), fill=INK_MED)
    d.line([(126, col_y + 92), (478, col_y + 92)], fill=(215, 206, 196), width=2)
    left_items = [
        "• 仅参考上下胸围 2 个数字",
        "• 忽略胸底盘宽窄与胸距差异",
        "• 容易空杯、压胸、跑杯滑肩",
        "• 穿修身衣侧边易显副乳勒痕",
        "• 买错难退换，衣柜反复闲置",
    ]
    ly = col_y + 122
    for it in left_items:
        ly = draw_wrapped(d, it, 122, ly, 360, load_font(25, False), INK_SOFT, line_gap=8) + 14

    d.rounded_rectangle([560, col_y, W - 84, col_y + col_h], radius=22, fill=CARD_BG, outline=GOLD, width=3)
    d.text((602, col_y + 34), "1对1上门量体定制", font=load_font(34, True), fill=GOLD)
    d.line([(602, col_y + 92), (W - 126, col_y + 92)], fill=GOLD_LIGHT, width=2)
    right_items = [
        "✓ 细测胸底盘、胸距、背厚等多维数据",
        "✓ 现场试穿多版型，直观感受承托度",
        "✓ 加宽侧比与分段微压，贴合不移位",
        "✓ 外穿针织衫、衬衫、礼服轮廓平整",
        "✓ 港系院线高定工艺，含后期调码售后",
    ]
    ry = col_y + 122
    for it in right_items:
        ry = draw_wrapped(d, it, 598, ry, 360, load_font(25, False), INK_DARK, line_gap=8) + 14

    sy = 824
    d.text((92, sy), "这 4 类姐妹特别适合预约免费上门体验", font=load_font(34, True), fill=INK_DARK)
    personas = [
        ("产后恢复期妈妈", "居家不便出门，重新评估胸型变化与柔和承托"),
        ("大胸 / 副乳困扰", "实体店难选码、试穿尴尬，在家轻松试到合身款"),
        ("备婚新娘 / 礼服穿搭", "婚纱、旗袍、敬酒服需要隐形贴合的精细版型"),
        ("注重效率的职场女性", "省去反复逛街踩雷时间，看重高质感与长期耐穿"),
    ]
    py = sy + 64
    for i, (pt, pd) in enumerate(personas):
        col, row = i % 2, i // 2
        bx = 84 + col * 476
        by = py + row * 170
        d.rounded_rectangle([bx, by, bx + 436, by + 146], radius=18, fill=CARD_BG, outline=GOLD_LIGHT, width=2)
        d.text((bx + 26, by + 22), pt, font=load_font(28, True), fill=GOLD)
        draw_wrapped(d, pd, bx + 26, by + 66, 384, load_font(23, False), INK_MED, line_gap=6)

    draw_centered(d, "千元级至套装高定档位  ·  明码标价  ·  不强推不办卡", H - 108, load_font(26, True), INK_MED)

    out_path = out_dir / "slide3_guide.png"
    img.save(out_path, "PNG", optimize=True)
    return out_path


def render_set(
    out_dir: Path,
    cover_src: Path,
    city: str | None = None,
    cities: list[str] | None = None,
    main_title: str = "终于穿对合身内衣",
    subtitle: str = "1对1私人胸型精测与版型试穿 · 不强推不办卡",
    brand_footer: str = "港系院线高定工艺  |  nobeemas 璐比玛斯私人定制线",
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    if city:
        pill_text = f"{city}开启 · 女性资深量体师免费上门"
        city_line = f"{city}核心城区开放预约 · 每日限约 3 位免费体验"
        footer_title = f"{city}同城女性专属免费上门量体服务"
    else:
        target_cities = cities or DEFAULT_8_CITIES
        pill_text = f"{len(target_cities)}城开启 · 女性资深量体师免费上门"
        city_line = " · ".join(target_cities)
        footer_title = f"首批 {len(target_cities)} 城核心城区开放免费预约（单城每日限额）"

    p1 = make_slide1(cover_src, out_dir, pill_text, main_title, subtitle, city_line, brand_footer)
    p2 = make_slide2(out_dir, footer_title, city_line)
    p3 = make_slide3(out_dir)
    return [p1, p2, p3]


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 3:4 quiet-luxury Xiaohongshu carousel cards.")
    parser.add_argument("--city", type=str, default=None, help="Single city mode (e.g., 杭州)")
    parser.add_argument("--cities", type=str, default=None, help="Comma-separated cities for multi-city mode")
    parser.add_argument("--batch-8-cities", action="store_true", help="Render separate folders for all 8 cities")
    parser.add_argument("--base-image", type=Path, default=DEFAULT_COVER_SRC, help="Path to clean cover photo")
    parser.add_argument("--title", type=str, default="终于穿对合身内衣", help="Main cover headline")
    parser.add_argument("--subtitle", type=str, default="1对1私人胸型精测与版型试穿 · 不强推不办卡", help="Cover subtitle")
    parser.add_argument("--out-dir", type=Path, default=Path("./output"), help="Output directory")
    args = parser.parse_args()

    if not args.base_image.exists():
        raise FileNotFoundError(f"Base cover image not found: {args.base_image}")

    if args.batch_8_cities:
        for c in DEFAULT_8_CITIES:
            paths = render_set(args.out_dir / c, args.base_image, city=c, main_title=args.title, subtitle=args.subtitle)
            print(f"[{c}] generated {len(paths)} slides -> {args.out_dir / c}")
    else:
        city_list = [x.strip() for x in args.cities.split(",") if x.strip()] if args.cities else None
        paths = render_set(
            args.out_dir,
            args.base_image,
            city=args.city,
            cities=city_list,
            main_title=args.title,
            subtitle=args.subtitle,
        )
        print("GENERATED:", [str(p) for p in paths])


if __name__ == "__main__":
    main()
