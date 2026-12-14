#!/usr/bin/env python3
"""
Live Per-Post Hand-Drawn Xiaohongshu Doodle Generator (`xhs` branch v3.4).

Generates a 100% fresh, non-repeating cute hand-drawn ink-and-crayon vignette on pure
solid #FFFFFF white background via Codex CLI native `image_generation` for every
`doodle_hook_cover` post — eliminating static 4-doodle template repetition.

Post-processing automatically normalizes near-white borders to pure (255, 255, 255)
and trims outer margins so CSS `mix-blend-mode: multiply` melts seamlessly onto
`cream_sage` / `warm_oat` / `pale_mint` cover cards with zero rectangular seam.

Usage:
  python scripts/generate_cq_doodle.py --stage xiaoshengchu --headline "重庆没三对口，还能冲哪些初中？" --out output/doodle.png
  python scripts/generate_cq_doodle.py --brief "A smiling Chinese kid holding a violin and sketchbook..." --out output/doodle.png
"""

from __future__ import annotations

import argparse
import os
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops

SKILL_ROOT = Path(__file__).resolve().parent.parent
CODEX_GEN_DIR = Path.home() / ".codex" / "generated_images"

# Diverse fallback scene seeds so even without a custom brief, no two posts repeat the same pose/props
STAGE_SCENE_SEEDS: dict[str, list[str]] = {
    "youshengxiao": [
        "A cute young Chinese mother in a soft sage knit sweater gently holding her kindergarten child's hand while looking thoughtfully at a little miniature schoolhouse model and a glowing golden paintbrush floating nearby",
        "A cheerful 6-year-old Chinese kindergartener wearing a yellow backpack, holding a colorful crayon in one hand and a tiny wooden xylophone mallet in the other, surrounded by three tiny floating musical notes and stars",
        "A slightly puzzled young Chinese father with round glasses holding a small folded paper school brochure while a cute paper sailboat and a small artist palette float gently above his hand",
        "A cute little Chinese girl in a pastel apricot dress wearing a tiny backpack, cheerfully hugging a sketchbook and a mini ballet slipper with soft sparkles around her",
        "A thoughtful young Chinese mom sitting at a small table looking through a magnifying glass at a blank wooden calendar block while a tiny toy trumpet and paintbrush rest beside it",
    ],
    "xiaoshengchu": [
        "A cute Chinese elementary student in a dusty-blue hoodie carrying a canvas art tube on their back, happily holding up a tiny gleaming ribbon medal and a pair of paintbrushes",
        "A slightly overwhelmed young Chinese parent in a warm oatmeal cardigan holding a compass in one hand and looking at two little forked stepping-stone paths leading toward a cozy campus archway",
        "A focused 10-year-old Chinese student in a mint vest holding a small violin on one side and a neat blank notebook on the other, surrounded by floating musical notes and tiny warm stars",
        "A curious young Chinese mom wearing round glasses comparing a floating wooden lottery dice on her left palm and a golden trophy plus calligraphy brush on her right palm",
        "A confident Chinese primary school kid in a soft cream sweater joyfully sketching on an easel with a tiny dancing ribbon and music clef floating playfully behind",
        "A thoughtful Chinese dad scratching his head with one hand while holding a magnifying glass to inspect three floating rolled-up blank award scrolls tied with warm red ribbons",
    ],
}

STYLE_LOCK = (
    "Cute modern Xiaohongshu editorial hand-drawn doodle illustration vignette. "
    "Chunky warm charcoal-brown ink crayon outlines with soft hand-colored pastel watercolor/marker fills "
    "(muted sage green, warm butter yellow, soft terracotta, dusty sky blue, cream). "
    "Charming simple expressive anime-storybook face, cozy relatable everyday Chinese family vibe, clean single centered vignette. "
    "CRITICAL BACKGROUND RULE: Pure flat solid #FFFFFF pure white background ONLY, NO paper texture, NO cream tint, NO floor shadow, NO frame, NO border, NO circular badge. "
    "CRITICAL ZERO-TEXT RULE: ABSOLUTELY ZERO text, ZERO letters, ZERO Chinese characters, ZERO English words, ZERO numbers, ZERO question marks, ZERO speech bubbles, ZERO watermarks anywhere in the image. "
    "Leave clean white breathing space around all sides of the character/objects."
)


def find_codex_exe() -> str:
    for cand in ("codex.cmd", "codex.exe", "codex"):
        found = shutil.which(cand)
        if found:
            return found
    fallback = Path.home() / "AppData" / "Roaming" / "npm" / "codex.cmd"
    if fallback.exists():
        return str(fallback)
    raise FileNotFoundError("Codex CLI (`codex`) not found in PATH.")


def read_default_codex_model() -> str:
    cfg = Path.home() / ".codex" / "config.toml"
    if not cfg.exists():
        return ""
    try:
        text = cfg.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'^\s*model\s*=\s*"([^"]+)"', text, flags=re.MULTILINE)
        return m.group(1).strip() if m else ""
    except Exception:
        return ""


def snapshot_generated_images() -> dict[Path, float]:
    if not CODEX_GEN_DIR.exists():
        return {}
    return {
        p: p.stat().st_mtime
        for p in CODEX_GEN_DIR.rglob("*")
        if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
    }


def build_doodle_prompt(stage: str = "", topic_id: str = "", headline: str = "", brief: str = "") -> str:
    clean_brief = (brief or "").strip()
    if clean_brief:
        scene = clean_brief
    else:
        pool = STAGE_SCENE_SEEDS.get(stage) or (
            STAGE_SCENE_SEEDS["youshengxiao"] + STAGE_SCENE_SEEDS["xiaoshengchu"]
        )
        scene = random.choice(pool)
        if headline.strip():
            scene += f" (thematically inspired by the mood of: {headline.strip()[:36]}, expressed purely visually with ZERO text)"
    variation_seed = random.choice([
        "soft friendly smile or mildly curious expression",
        "warm relatable slightly puzzled expression",
        "energetic hopeful upbeat expression",
        "calm focused determined expression",
    ])
    return (
        f"Subject vignette: {scene}. Mood detail: {variation_seed}. "
        f"Unique fresh hand-drawn pose and composition.\n{STYLE_LOCK}"
    )


def clean_white_and_trim(src: Path, dst: Path, max_dim: int = 860) -> Path:
    """Normalize near-white background to pure #FFFFFF for CSS multiply blending and trim margins."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGB")
    arr = np.array(im, dtype=np.int16)

    # Sample the 4 corners to handle slight warm/cool paper casts automatically
    h, w, _ = arr.shape
    m = max(4, min(16, h // 20, w // 20))
    corners = np.concatenate([
        arr[:m, :m].reshape(-1, 3),
        arr[:m, -m:].reshape(-1, 3),
        arr[-m:, :m].reshape(-1, 3),
        arr[-m:, -m:].reshape(-1, 3),
    ], axis=0)
    bg_rgb = np.median(corners, axis=0)

    # Pure white for both absolute near-white pixels and outer-background-like light pixels
    dist = np.abs(arr - bg_rgb).max(axis=2)
    is_light = (arr[:, :, 0] > 218) & (arr[:, :, 1] > 218) & (arr[:, :, 2] > 212)
    near_white = (arr[:, :, 0] > 238) & (arr[:, :, 1] > 238) & (arr[:, :, 2] > 238)
    bg_mask = near_white | ((dist < 18) & is_light)
    arr[bg_mask] = 255

    clean = Image.fromarray(arr.astype(np.uint8), mode="RGB")

    # Trim outer white margin cleanly
    white_bg = Image.new("RGB", clean.size, (255, 255, 255))
    diff = ImageChops.difference(clean, white_bg)
    bbox = diff.getbbox()
    if bbox:
        pad = 14
        x0 = max(0, bbox[0] - pad)
        y0 = max(0, bbox[1] - pad)
        x1 = min(clean.width, bbox[2] + pad)
        y1 = min(clean.height, bbox[3] + pad)
        clean = clean.crop((x0, y0, x1, y1))

    # Keep crisp size without bloated PNG weight
    if max(clean.size) > max_dim:
        clean.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

    clean.save(dst, "PNG", optimize=True)
    return dst


def generate_cq_doodle(prompt: str, out_path: Path, timeout_sec: int = 240, codex_model: str = "") -> Path:
    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    before = snapshot_generated_images()
    start_ts = time.time()

    codex_exe = find_codex_exe()
    effective_model = codex_model.strip() or read_default_codex_model()
    last_msg_file = out_path.parent / f".codex_doodle_{int(start_ts)}_{random.randint(100, 999)}.txt"

    instruction = (
        "You MUST use your built-in `image_generation` tool right now to generate ONE fresh "
        "square (1:1) hand-drawn doodle illustration on a PURE SOLID WHITE (#FFFFFF) background "
        "with ZERO text/letters/numbers anywhere. "
        "Do NOT write Python code to draw an image; call the native `image_generation` tool directly. "
        "After generating the image, reply ONLY with the exact local file path of the generated image.\n\n"
        f"IMAGE PROMPT:\n{prompt}\n"
    )

    cmd = [
        codex_exe,
        "exec",
        "--ignore-user-config",
        "--skip-git-repo-check",
        "--ephemeral",
        "--disable", "apps",
        "--disable", "plugins",
        "-c", "web_search=disabled",
        "-c", "features.image_generation=true",
        "-s", "read-only",
        "-C", str(out_path.parent),
        "-o", str(last_msg_file),
    ]
    if effective_model:
        cmd.extend(["-m", effective_model])
    cmd.append("-")

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"

    proc = subprocess.run(
        cmd,
        input=instruction,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=timeout_sec,
        env=env,
    )

    last_msg = last_msg_file.read_text(encoding="utf-8", errors="replace").strip() if last_msg_file.exists() else ""
    try:
        if last_msg_file.exists():
            last_msg_file.unlink()
    except Exception:
        pass

    chosen: Path | None = None
    combined = last_msg + "\n" + (proc.stdout or "") + "\n" + (proc.stderr or "")
    for m in re.finditer(r"([A-Za-z]:\\[^\s\"'<>|]+?\.(?:png|jpg|jpeg|webp))", combined):
        cand = Path(m.group(1))
        if cand.exists():
            chosen = cand
            break

    if chosen is None:
        after = snapshot_generated_images()
        new_files = [
            (p, mt)
            for p, mt in after.items()
            if p not in before or mt > before[p] or mt >= start_ts - 2
        ]
        new_files.sort(key=lambda kv: kv[1], reverse=True)
        if new_files:
            chosen = new_files[0][0]

    if chosen is None:
        raise RuntimeError(
            f"Codex doodle generation finished (rc={proc.returncode}) but no newly generated image was found.\n"
            f"LAST_MSG: {last_msg[:400]}\nSTDERR: {(proc.stderr or '')[-500:]}"
        )

    return clean_white_and_trim(chosen, out_path)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Generate 1 fresh pure-white hand-drawn XHS cover doodle via Codex CLI (xhs v3.4).")
    parser.add_argument("--stage", default="", help="youshengxiao | xiaoshengchu")
    parser.add_argument("--topic-id", default="", help="Optional topic_id context")
    parser.add_argument("--headline", default="", help="Optional cover headline mood context")
    parser.add_argument("--brief", default="", help="Custom visual scene description (zero text inside scene)")
    parser.add_argument("--out", type=Path, required=True, help="Output cleaned PNG path")
    parser.add_argument("--model", default="", help="Optional Codex model override")
    parser.add_argument("--timeout", type=int, default=240, help="Codex timeout seconds (default: 240)")
    args = parser.parse_args()

    prompt = build_doodle_prompt(
        stage=args.stage,
        topic_id=args.topic_id,
        headline=args.headline,
        brief=args.brief,
    )
    saved = generate_cq_doodle(prompt=prompt, out_path=args.out, timeout_sec=args.timeout, codex_model=args.model)
    print(f"CQ_DOODLE_GENERATED: {saved}")


if __name__ == "__main__":
    main()
