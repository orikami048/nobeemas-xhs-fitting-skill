#!/usr/bin/env python3
"""
Xiaohongshu Pro v1.3 Single-Photo Finisher (1080x1440) with Cleavage-Only Light Motion Blur.

Outputs ONLY ONE 3:4 photo per note (strictly NO medical/commercial/brand/suggestive hard-sell
overlays so the photo stays 100% compliant):
  - Crops & resizes a photo to 1080x1440 (3:4)
  - Optional `--cleavage-motion-blur`: applies a subtle, natural horizontal/slight-angle
    motion blur ONLY over the cleavage ellipse (leaves the lower pelvic triangle completely
    sharp/untouched, preserving cup embroidery and waist lace detail)
  - Subtle smartphone micro-grain for authentic natural look
  - 4 lightweight overlay styles (defaults to `clean` zero-text photo for highest pass rate)

Usage:
  # Standard safe photo (mannequin / wardrobe / full outerwear):
  python scripts/render_single_shot.py --image ./output/raw_codex.png \
      --style clean --out ./output/note_single.jpg

  # Legacy try-on photo with cleavage-only light motion blur (triangle untouched):
  python scripts/render_single_shot.py --image image_library/photos/lib_002_champagne_3pc_bedroom_mirror_selfie.jpg \
      --style clean --cleavage-motion-blur --cleavage-box 0.43,0.19,0.60,0.29 \
      --out ./output/note_single.jpg
"""

from __future__ import annotations

import argparse
import math
import os
import random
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

OVERLAY_HARDSELL_BANNED = [
    "医疗", "医用", "塑形衣", "塑性衣", "不到1000", "不到一千", "一千左右", "两三百",
    "终生免费换新", "终身免费换新", "终生换新", "免费上门", "源头厂",
    "璐比玛斯", "nobeemas", "无滤镜", "实拍", "西服", "西装",
    "大胸", "丰满", "乳沟", "副乳", "软肉", "肉肉", "赘肉", "厚肉",
    "空杯", "压胸", "跑杯", "胸底盘", "卡裆", "大腿根", "拨肉",
]

OUTLINE_SCHEMES: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "yellow_black": ((255, 250, 186), (26, 22, 18)),
    "white_black": ((255, 255, 255), (24, 24, 24)),
    "cream_brown": ((255, 246, 228), (58, 38, 28)),
}


def find_font(bold: bool = True) -> str:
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


def load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(find_font(bold), size)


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
    box: tuple[float, float, float, float] = (0.43, 0.19, 0.60, 0.29),
    length: int = 27,
    angle_deg: float = 5.0,
    feather: int = 18,
    alpha: int = 245,
) -> Image.Image:
    """
    Apply a subtle, natural directional motion blur ONLY inside the feathered cleavage ellipse.
    Leaves the lower pelvic triangle and surrounding cup embroidery completely sharp and untouched.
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
        # Light smoothing removes micro stepping from integer pixel shifts
        motion_img = motion_img.filter(ImageFilter.GaussianBlur(radius=2.5))
    else:
        # Pure-PIL fallback if numpy is unavailable
        motion_img = img.filter(ImageFilter.GaussianBlur(radius=max(6.0, length * 0.35)))

    x1, y1, x2, y2 = box
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    fill_val = max(0, min(255, int(alpha)))
    draw.ellipse([int(x1 * w), int(y1 * h), int(x2 * w), int(y2 * h)], fill=fill_val)
    if feather > 0:
        mask = mask.filter(ImageFilter.GaussianBlur(radius=feather))
    return Image.composite(motion_img, img, mask)


def apply_candid_phone_feel(img: Image.Image, grain_strength: float = 0.10) -> Image.Image:
    """Subtle smartphone-camera texture so synthesized photos look naturally candid."""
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


def draw_xhs_outline(
    base: Image.Image,
    headline: str,
    subline: str,
    position: str,
    color_scheme: str,
) -> Image.Image:
    img = base.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    fill_rgb, stroke_rgb = OUTLINE_SCHEMES.get(color_scheme, OUTLINE_SCHEMES["yellow_black"])
    main_size = 76 if len(headline) <= 10 else (64 if len(headline) <= 14 else 54)
    main_font = load_font(main_size, bold=True)
    sub_font = load_font(38, bold=True)

    lines = wrap_lines(od, headline, main_font, W - 120)
    y_map = {"top": 62, "upper": 145, "bottom": H - 240}
    cy = y_map.get(position, 62)

    for ln in lines:
        bbox = od.textbbox((0, 0), ln, font=main_font, stroke_width=8)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (W - tw) // 2
        od.text((x + 3, cy + 4), ln, font=main_font, fill=(0, 0, 0, 110), stroke_width=8, stroke_fill=(0, 0, 0, 110))
        od.text(
            (x, cy),
            ln,
            font=main_font,
            fill=fill_rgb + (255,),
            stroke_width=8,
            stroke_fill=stroke_rgb + (255,),
        )
        cy += th + 16

    if subline:
        cy += 6
        sbbox = od.textbbox((0, 0), subline, font=sub_font, stroke_width=5)
        stw = sbbox[2] - sbbox[0]
        sx = (W - stw) // 2
        od.text(
            (sx, cy),
            subline,
            font=sub_font,
            fill=(255, 255, 255, 255),
            stroke_width=5,
            stroke_fill=stroke_rgb + (245,),
        )

    return Image.alpha_composite(img, overlay).convert("RGB")


def draw_sticker_tag(base: Image.Image, headline: str, subline: str, position: str) -> Image.Image:
    img = base.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    main_size = 46 if len(headline) <= 13 else 38
    main_font = load_font(main_size, bold=True)
    bbox = od.textbbox((0, 0), headline, font=main_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    pad_x, pad_y = 44, 24
    pw = min(W - 80, tw + pad_x * 2)
    ph = th + pad_y * 2
    px = (W - pw) // 2
    py = 78 if position in ("top", "upper") else (H - 220)

    od.rounded_rectangle([px, py, px + pw, py + ph], radius=24, fill=(28, 24, 22, 188))
    od.text(((W - tw) // 2, py + pad_y - 4), headline, font=main_font, fill=(255, 250, 236, 255))

    if subline:
        sub_font = load_font(32, bold=False)
        sb = od.textbbox((0, 0), subline, font=sub_font)
        stw, sth = sb[2] - sb[0], sb[3] - sb[1]
        spw = min(W - 100, stw + 56)
        sph = sth + 24
        spx = (W - spw) // 2
        spy = py + ph + 16
        od.rounded_rectangle([spx, spy, spx + spw, spy + sph], radius=18, fill=(255, 252, 246, 215))
        od.text(((W - stw) // 2, spy + 10), subline, font=sub_font, fill=(42, 34, 30, 255))

    return Image.alpha_composite(img, overlay).convert("RGB")


def draw_bottom_ask(base: Image.Image, headline: str, subline: str) -> Image.Image:
    img = base.convert("RGBA")
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    band_h = 300
    for i in range(band_h):
        alpha = int(155 * (i / band_h) ** 1.4)
        gd.line([(0, H - band_h + i), (W, H - band_h + i)], fill=(18, 16, 15, alpha))
    img = Image.alpha_composite(img, grad)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    main_size = 54 if len(headline) <= 13 else 46
    main_font = load_font(main_size, bold=True)
    lines = wrap_lines(od, headline, main_font, W - 120)

    total_h = len(lines) * (main_size + 14) + (46 if subline else 0)
    cy = H - total_h - 68
    for ln in lines:
        b = od.textbbox((0, 0), ln, font=main_font)
        tw = b[2] - b[0]
        x = (W - tw) // 2
        od.text((x + 2, cy + 3), ln, font=main_font, fill=(0, 0, 0, 150))
        od.text((x, cy), ln, font=main_font, fill=(255, 255, 255, 255))
        cy += main_size + 14

    if subline:
        sub_font = load_font(32, bold=False)
        sb = od.textbbox((0, 0), subline, font=sub_font)
        stw = sb[2] - sb[0]
        od.text(((W - stw) // 2, cy + 4), subline, font=sub_font, fill=(242, 236, 224, 240))

    return Image.alpha_composite(img, overlay).convert("RGB")


def render_single(
    src_image: Path,
    out_path: Path,
    style: str = "clean",
    headline: str = "",
    subline: str = "",
    position: str = "top",
    color_scheme: str = "yellow_black",
    phone_grain: float = 0.08,
    allow_raw_text: bool = False,
    cleavage_motion_blur: bool = False,
    cleavage_box: tuple[float, float, float, float] = (0.43, 0.19, 0.60, 0.29),
    motion_length: int = 27,
    motion_angle: float = 5.0,
    motion_feather: int = 18,
    motion_alpha: int = 245,
) -> Path:
    if not allow_raw_text and style != "clean":
        combined_overlay = (headline + " " + subline).lower()
        for bad in OVERLAY_HARDSELL_BANNED:
            if bad.lower() in combined_overlay:
                raise ValueError(
                    f"图片叠字禁止包含硬广/医疗/品牌/敏感词 '{bad}'（Pro v1.3 封面默认 clean 纯无字）"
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
    parser = argparse.ArgumentParser(description="Render 1 single 3:4 Xiaohongshu photo (Pro v1.3).")
    parser.add_argument("--image", type=Path, default=DEFAULT_REF_IMG, help="Path to source image")
    parser.add_argument(
        "--style",
        type=str,
        default="clean",
        choices=["clean", "xhs_outline", "sticker_tag", "bottom_ask"],
        help="Single-photo overlay style (default: clean)",
    )
    parser.add_argument("--headline", type=str, default="", help="Short neutral headline (NO banned/sensitive words)")
    parser.add_argument("--subline", type=str, default="", help="Optional short sub-line")
    parser.add_argument("--position", type=str, default="top", choices=["top", "upper", "bottom"])
    parser.add_argument(
        "--color-scheme",
        type=str,
        default="yellow_black",
        choices=list(OUTLINE_SCHEMES.keys()),
        help="Color scheme for xhs_outline style",
    )
    parser.add_argument(
        "--phone-grain",
        type=float,
        default=0.08,
        help="Subtle smartphone sensor grain (0 to disable, default 0.08)",
    )
    parser.add_argument(
        "--cleavage-motion-blur",
        action="store_true",
        help="Apply light feathered horizontal motion blur ONLY over the cleavage ellipse (pelvic triangle untouched)",
    )
    parser.add_argument(
        "--cleavage-box",
        type=str,
        default="0.43,0.19,0.60,0.29",
        help="Normalized x1,y1,x2,y2 ellipse for cleavage motion blur (default: 0.43,0.19,0.60,0.29)",
    )
    parser.add_argument("--motion-length", type=int, default=27, help="Motion blur kernel length in pixels (default: 27)")
    parser.add_argument("--motion-angle", type=float, default=5.0, help="Motion blur angle in degrees (default: 5.0)")
    parser.add_argument("--motion-feather", type=int, default=18, help="Alpha mask feather radius in pixels (default: 18)")
    parser.add_argument("--motion-alpha", type=int, default=245, help="Peak blend opacity 0-255 (default: 245)")
    parser.add_argument("--allow-raw-text", action="store_true", help="Bypass overlay guard (not recommended)")
    parser.add_argument("--out", type=Path, default=Path("./output/note_single.jpg"), help="Single output image path")
    args = parser.parse_args()

    if not args.image.exists():
        raise FileNotFoundError(f"Input image not found: {args.image}")

    out_file = render_single(
        src_image=args.image,
        out_path=args.out,
        style=args.style,
        headline=args.headline,
        subline=args.subline,
        position=args.position,
        color_scheme=args.color_scheme,
        phone_grain=args.phone_grain,
        allow_raw_text=args.allow_raw_text,
        cleavage_motion_blur=args.cleavage_motion_blur,
        cleavage_box=parse_box(args.cleavage_box),
        motion_length=args.motion_length,
        motion_angle=args.motion_angle,
        motion_feather=args.motion_feather,
        motion_alpha=args.motion_alpha,
    )
    print(f"GENERATED_SINGLE_SHOT: {out_file.resolve()}")


if __name__ == "__main__":
    main()
