#!/usr/bin/env python3
"""
Lightweight 3:4 Cover Finisher for Chongqing Education XHS Skill (`xhs` branch v1.1).

Styles:
  - clean     : Pure candid 1080x1440 realshot photo with subtle smartphone texture (recommended default!)
  - title_bar : Subtle frosted pill title bar at upper-top or lower-bottom for clean info cards
                (strictly blocks anxiety, defamation, illegal admission, and diversion words)

Usage:
  python scripts/render_cq_cover.py --image output/cq_realshot.jpg --style clean --out output/cover.jpg
  python scripts/render_cq_cover.py --image output/cq_realshot.jpg --style title_bar --headline "重庆中考填志愿：先核对分校代码" --out output/cover.jpg
"""

from __future__ import annotations

import argparse
import os
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import cq_edu_planner as planner  # noqa: E402

W, H = 1080, 1440


def find_font(bold: bool = True) -> str:
    cands = (
        [
            r"C:\Windows\Fonts\msyhbd.ttc",
            r"C:\Windows\Fonts\simhei.ttf",
            "/System/Library/Fonts/PingFang.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\msyh.ttc",
            "/System/Library/Fonts/PingFang.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        ]
    )
    for p in cands:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("No Chinese TrueType font found.")


def fit_3_4(src: Path) -> Image.Image:
    im = Image.open(src).convert("RGB")
    iw, ih = im.size
    tr = W / H
    if iw / ih > tr:
        nw = int(ih * tr)
        im = im.crop(((iw - nw) // 2, 0, (iw + nw) // 2, ih))
    else:
        nh = int(iw / tr)
        im = im.crop((0, (ih - nh) // 2, iw, (ih + nh) // 2))
    return im.resize((W, H), Image.Resampling.LANCZOS)


def subtle_grain(img: Image.Image, strength: float = 0.06) -> Image.Image:
    if strength <= 0:
        return img
    img = ImageEnhance.Contrast(img).enhance(1.015)
    gw, gh = W // 2, H // 2
    rng = random.Random(2026)
    amp = max(2, int(18 * min(strength, 1.0)))
    raw = bytes(max(0, min(255, 128 + rng.randint(-amp, amp))) for _ in range(gw * gh))
    n = Image.frombytes("L", (gw, gh), raw).resize((W, H), Image.Resampling.BILINEAR)
    return Image.blend(img, Image.merge("RGB", (n, n, n)), min(0.05, strength * 0.6))


def check_overlay_clean(text: str) -> None:
    low = text.lower()
    banned = (
        planner.DEFAMATION_BANNED
        + planner.ILLEGAL_ADMISSION_BANNED
        + planner.ANXIETY_MONGERING_BANNED
        + planner.DIVERSION_SALES_BANNED
        + planner.AD_LAW_EXTREMES_BANNED
        + planner.PHOTO_META_BANNED
    )
    for w in banned:
        if w.lower() in low:
            raise ValueError(f"封面叠字命中禁用词 '{w}'，请改为温和利他表述")


def draw_title_bar(base: Image.Image, headline: str, subline: str = "", position: str = "top") -> Image.Image:
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)

    size = 44 if len(headline) <= 14 else 38
    font = ImageFont.truetype(find_font(True), size)
    bb = od.textbbox((0, 0), headline, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw = min(W - 88, tw + 84)
    ph = th + 48
    px = (W - pw) // 2
    py = 82 if position == "top" else (H - ph - 120)

    od.rounded_rectangle([px, py, px + pw, py + ph], radius=24, fill=(32, 34, 30, 185))
    od.text(((W - tw) // 2, py + 20), headline, font=font, fill=(252, 249, 242, 255))

    if subline.strip():
        sfont = ImageFont.truetype(find_font(False), 30)
        sb = od.textbbox((0, 0), subline, font=sfont)
        stw, sth = sb[2] - sb[0], sb[3] - sb[1]
        spw = min(W - 108, stw + 56)
        sph = sth + 24
        spx = (W - spw) // 2
        spy = py + ph + 14
        od.rounded_rectangle([spx, spy, spx + spw, spy + sph], radius=16, fill=(255, 252, 246, 215))
        od.text(((W - stw) // 2, spy + 10), subline, font=sfont, fill=(45, 42, 38, 255))

    return Image.alpha_composite(img, ov).convert("RGB")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Render clean 3:4 cover photo for Chongqing education notes (xhs v1.1).")
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--style", default="clean", choices=["clean", "title_bar"])
    parser.add_argument("--headline", default="")
    parser.add_argument("--subline", default="")
    parser.add_argument("--position", default="top", choices=["top", "bottom"])
    parser.add_argument("--grain", type=float, default=0.06)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    if not args.image.exists():
        raise FileNotFoundError(f"Source image not found: {args.image}")

    img = subtle_grain(fit_3_4(args.image), args.grain)
    if args.style == "title_bar" and args.headline.strip():
        check_overlay_clean(args.headline + " " + args.subline)
        final = draw_title_bar(img, args.headline.strip(), args.subline.strip(), args.position)
    else:
        final = img

    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.out.suffix.lower() in (".jpg", ".jpeg"):
        final.save(args.out, "JPEG", quality=93, subsampling=0, optimize=True)
    else:
        final.save(args.out, "PNG", optimize=True)
    print(f"CQ_COVER_RENDERED: {args.out.resolve()}")


if __name__ == "__main__":
    main()
