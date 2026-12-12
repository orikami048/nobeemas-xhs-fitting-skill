#!/usr/bin/env python3
"""
Xiaohongshu Pro v1.7 Single-Photo Finisher (1080x1440) — Strictly Text-Free Clean Mode
with Mandatory Cleavage-Only Horizontal Motion Blur (Single- & Dual-Panel).

Default workflow for Pro v1.7 real-person try-on & before/after split photos:
  - Crops & resizes a freshly generated real-person photo to 1080x1440 (3:4)
  - `--cleavage-motion-blur`: applies a natural horizontal/slight-angle motion blur
    ONLY over the feathered cleavage ellipse (`length=41, angle=5°, gaussian=4.5, feather=20, alpha=252`).
    Strictly leaves the lower pelvic triangle, cup embroidery, and waist lace 100% sharp & untouched!
  - Supports pose-calibrated `--pose-preset` boxes OR explicit `--cleavage-box x1,y1,x2,y2`.
  - STRICTLY TEXT-FREE OUTPUT: never draws any text, price tags, stickers, cards, or captions
    onto the image (`style` is always enforced as `clean`).
  - Subtle smartphone micro-grain for natural candid look.

Usage:
  python scripts/render_single_shot.py \
      --image image_library/photos/lib_009_black_corset_3pc_fitting_room_warm.jpg \
      --style clean \
      --out ./output/note_single.jpg

  python scripts/render_single_shot.py \
      --image ./output/raw_codex.png \
      --style clean \
      --cleavage-motion-blur \
      --pose-preset relaxed_hand_on_hip \
      --out ./output/note_single.jpg
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

try:
    import numpy as np  # type: ignore
except Exception:  # pragma: no cover
    np = None

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REF_IMG = SKILL_ROOT / "resources" / "ref_realshot_champagne.jpg"

W, H = 1080, 1440

# Pose-calibrated normalized cleavage ellipses (x1, y1, x2, y2) — strictly cleavage ONLY, triangle untouched!
POSE_CLEAVAGE_BOXES: dict[str, tuple[float, float, float, float] | list[tuple[float, float, float, float]]] = {
    # v1.4+ strict neck-down / collarbone-down presets
    "neck_down_mirror_waist": (0.44, 0.09, 0.60, 0.20),
    "neck_down_pull_hem": (0.44, 0.08, 0.60, 0.19),
    "three_quarter_side_waist": (0.45, 0.09, 0.61, 0.20),
    "relaxed_hand_on_hip": (0.45, 0.08, 0.60, 0.19),
    "angled_waist_check": (0.49, 0.09, 0.65, 0.20),
    # Legacy aliases preserved for existing library items (lib_001..lib_005)
    "mirror_phone_hide_face": (0.43, 0.21, 0.59, 0.31),
    "chin_down_pull_hem": (0.43, 0.19, 0.60, 0.29),
    # v1.7 side-by-side before/after mirror split (dual-panel cleavage ellipses: left + right halves)
    "mirror_phone_lifted_shirt_split": [(0.20, 0.34, 0.31, 0.41), (0.70, 0.35, 0.81, 0.42)],
}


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


def parse_boxes(spec: str) -> list[tuple[float, float, float, float]]:
    return [parse_box(chunk.strip()) for chunk in spec.split(";") if chunk.strip()]


def format_boxes(
    box: tuple[float, float, float, float] | list[tuple[float, float, float, float]],
) -> str:
    boxes = [box] if isinstance(box, tuple) else list(box)
    return ";".join(",".join(f"{v:.2f}" for v in b) for b in boxes)


def apply_cleavage_motion_blur(
    img: Image.Image,
    box: tuple[float, float, float, float] | list[tuple[float, float, float, float]] = (0.45, 0.08, 0.60, 0.19),
    length: int = 41,
    angle_deg: float = 5.0,
    feather: int = 20,
    alpha: int = 252,
) -> Image.Image:
    """
    Apply a natural directional motion blur ONLY inside the feathered cleavage ellipse(s).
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

    boxes = [box] if isinstance(box, tuple) else list(box)
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    fill_val = max(0, min(255, int(alpha)))
    for x1, y1, x2, y2 in boxes:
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


def render_single(
    src_image: Path,
    out_path: Path,
    style: str = "clean",
    headline: str = "",
    subline: str = "",
    position: str = "",
    color_scheme: str = "",
    phone_grain: float = 0.08,
    allow_raw_text: bool = False,
    cleavage_motion_blur: bool = False,
    cleavage_box: tuple[float, float, float, float] | list[tuple[float, float, float, float]] = (0.45, 0.08, 0.60, 0.19),
    motion_length: int = 41,
    motion_angle: float = 5.0,
    motion_feather: int = 20,
    motion_alpha: int = 252,
    tilt_deg: float | None = None,
) -> Path:
    """
    Render a strictly text-free 1080x1440 (3:4) cover photo.
    Any legacy overlay arguments (`style != "clean"`, `headline`, `subline`) are ignored
    so no text or price numbers can ever be drawn onto the image.
    """
    if (style and style != "clean") or headline.strip() or subline.strip():
        print(
            "[render_single_shot] Notice: cover text overlays are disabled; "
            "ignoring overlay arguments and outputting a clean text-free photo.",
            file=sys.stderr,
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

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() in (".jpg", ".jpeg"):
        img.save(out_path, "JPEG", quality=93, subsampling=0, optimize=True)
    else:
        img.save(out_path, "PNG", optimize=True)
    return out_path


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="Render 1 clean text-free 3:4 Xiaohongshu photo (Pro v1.7, single/dual-panel cleavage-only motion blur)."
    )
    parser.add_argument("--image", type=Path, default=DEFAULT_REF_IMG, help="Path to source image")
    parser.add_argument(
        "--style",
        type=str,
        default="clean",
        help="Enforced as 'clean' (text overlays are disabled)",
    )
    parser.add_argument(
        "--random-overlay",
        action="store_true",
        help="Deprecated no-op: cover text overlays are disabled",
    )
    parser.add_argument("--headline", type=str, default="", help="Deprecated no-op: cover text overlays are disabled")
    parser.add_argument("--subline", type=str, default="", help="Deprecated no-op: cover text overlays are disabled")
    parser.add_argument("--position", type=str, default="", help="Deprecated no-op")
    parser.add_argument("--color-scheme", type=str, default="", help="Deprecated no-op")
    parser.add_argument("--tilt", type=float, default=None, help="Deprecated no-op")
    parser.add_argument("--seed", type=int, default=None, help="Deprecated no-op")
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
    parser.add_argument("--motion-length", type=int, default=None, help="Blur length (default: 41 single-panel, 31 dual-panel)")
    parser.add_argument("--motion-angle", type=float, default=5.0)
    parser.add_argument("--motion-feather", type=int, default=None, help="Mask feather (default: 20 single-panel, 14 dual-panel)")
    parser.add_argument("--motion-alpha", type=int, default=252)
    parser.add_argument("--allow-raw-text", action="store_true", help="Deprecated no-op")
    parser.add_argument("--out", type=Path, default=Path("./output/note_single.jpg"))
    args = parser.parse_args()

    if not args.image.exists():
        raise FileNotFoundError(f"Input image not found: {args.image}")

    if args.random_overlay:
        print(
            "[render_single_shot] Notice: --random-overlay is disabled; outputting a clean text-free photo.",
            file=sys.stderr,
        )

    if args.cleavage_box.strip():
        boxes = parse_boxes(args.cleavage_box)
        box: tuple[float, float, float, float] | list[tuple[float, float, float, float]] = boxes[0] if len(boxes) == 1 else boxes
    elif args.pose_preset:
        box = POSE_CLEAVAGE_BOXES[args.pose_preset]
    else:
        box = (0.45, 0.08, 0.60, 0.19)

    is_multi = isinstance(box, list) and len(box) > 1
    m_len = args.motion_length if args.motion_length is not None else (31 if is_multi else 41)
    m_feather = args.motion_feather if args.motion_feather is not None else (14 if is_multi else 20)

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
        cleavage_box=box,
        motion_length=m_len,
        motion_angle=args.motion_angle,
        motion_feather=m_feather,
        motion_alpha=args.motion_alpha,
        tilt_deg=args.tilt,
    )
    print(
        f"GENERATED_SINGLE_SHOT: {out_file.resolve()} "
        f"(style=clean, cleavage_motion_blur={args.cleavage_motion_blur})"
    )


if __name__ == "__main__":
    main()
