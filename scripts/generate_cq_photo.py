#!/usr/bin/env python3
"""
Reusable Codex CLI Realshot Photo Generator for Chongqing Education XHS Skill (`xhs` branch v1.1).

Generates authentic, uncluttered 3:4 (1080x1440) candid smartphone realshot photos across 3 curated
Chongqing scenes with ZERO garbled text, ZERO school signboards, and ZERO recognizable faces:
  1. `cq_campus_trees`  : 重庆校园绿荫道（黄葛树/香樟林荫坡道 + 虚化教学楼）
  2. `cq_library_study` : 图书馆 / 自习室（原木书桌 + 虚化书架 + 空白网格本/荧光笔）
  3. `cq_window_desk`   : 山城窗景书桌（居家白纱窗边 + 虚化重庆山地高楼绿树 + 笔记/茶杯）

Usage:
  python scripts/generate_cq_photo.py --scene cq_campus_trees --out output/campus.jpg
  python scripts/generate_cq_photo.py --scene cq_library_study --lighting warm_desk_lamp_dusk --out output/library.jpg
  python scripts/generate_cq_photo.py --scene cq_window_desk --out output/desk.jpg
  python scripts/generate_cq_photo.py --prompt "Custom 3:4 prompt..." --out output/custom.jpg
"""

from __future__ import annotations

import argparse
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from PIL import Image

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import cq_edu_planner as planner  # noqa: E402

CODEX_GEN_DIR = Path.home() / ".codex" / "generated_images"
W, H = 1080, 1440


def find_codex_exe() -> str:
    for cand in ("codex.cmd", "codex.exe", "codex"):
        found = shutil.which(cand)
        if found:
            return found
    fallback = Path.home() / "AppData" / "Roaming" / "npm" / "codex.cmd"
    if fallback.exists():
        return str(fallback)
    raise FileNotFoundError("Codex CLI (`codex`) not found in PATH.")


def snapshot_generated_images() -> dict[Path, float]:
    if not CODEX_GEN_DIR.exists():
        return {}
    return {
        p: p.stat().st_mtime
        for p in CODEX_GEN_DIR.rglob("*")
        if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
    }


def normalize_3_4(src: Path, dst: Path) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGB")
    iw, ih = im.size
    tr = W / H
    if iw / ih > tr:
        nw = int(ih * tr)
        im = im.crop(((iw - nw) // 2, 0, (iw + nw) // 2, ih))
    else:
        nh = int(iw / tr)
        im = im.crop((0, (ih - nh) // 2, iw, (ih + nh) // 2))
    im = im.resize((W, H), Image.Resampling.LANCZOS)
    if dst.suffix.lower() in (".jpg", ".jpeg"):
        im.save(dst, "JPEG", quality=93, subsampling=0, optimize=True)
    else:
        im.save(dst, "PNG", optimize=True)
    return dst


def generate_cq_photo(prompt: str, out_path: Path, timeout_sec: int = 240) -> Path:
    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    before = snapshot_generated_images()
    start_ts = time.time()

    codex_exe = find_codex_exe()
    last_msg_file = out_path.parent / f".codex_cq_{int(start_ts)}_{random.randint(100, 999)}.txt"

    instruction = (
        "You MUST use your built-in `image_generation` tool right now to generate ONE fresh "
        "3:4 vertical photorealistic candid image matching the detailed prompt below. "
        "Do NOT write Python code to draw an image; call the native `image_generation` tool directly. "
        "After generating the image, reply ONLY with the exact local file path of the generated image.\n\n"
        f"IMAGE PROMPT:\n{prompt}\n"
    )

    cmd = [
        codex_exe,
        "exec",
        "--skip-git-repo-check",
        "--ephemeral",
        "-c", "features.image_generation=true",
        "-s", "read-only",
        "-C", str(out_path.parent),
        "-o", str(last_msg_file),
        "-",
    ]
    proc = subprocess.run(
        cmd,
        input=instruction,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=timeout_sec,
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
            f"Codex exec finished (rc={proc.returncode}) but no newly generated image was found.\n"
            f"LAST_MSG: {last_msg[:400]}\nSTDERR: {(proc.stderr or '')[-500:]}"
        )

    return normalize_3_4(chosen, out_path)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Generate 1 fresh 3:4 Chongqing realshot photo via Codex CLI (xhs v1.1).")
    parser.add_argument(
        "--scene",
        type=str,
        default="",
        choices=["", *planner.SCENE_SPECS.keys()],
        help="Scene preset: cq_campus_trees | cq_library_study | cq_window_desk (random if omitted)",
    )
    parser.add_argument(
        "--lighting",
        type=str,
        default="",
        choices=["", *planner.LIGHTING_SPECS.keys()],
        help="Lighting preset (random if omitted)",
    )
    parser.add_argument("--prompt", type=str, default="", help="Optional custom prompt (overrides --scene/--lighting)")
    parser.add_argument("--out", type=Path, required=True, help="Destination JPG/PNG path (normalized to 1080x1440)")
    parser.add_argument("--timeout", type=int, default=240, help="Codex timeout seconds (default: 240)")
    args = parser.parse_args()

    if args.prompt.strip():
        prompt = args.prompt.strip()
        meta_label = "custom"
    else:
        scene = args.scene or random.choice(list(planner.SCENE_SPECS.keys()))
        lighting = args.lighting or random.choice(list(planner.LIGHTING_SPECS.keys()))
        prompt = planner.build_cq_realshot_prompt(scene, lighting)
        meta_label = f"{scene} / {lighting}"

    saved = generate_cq_photo(prompt=prompt, out_path=args.out, timeout_sec=args.timeout)
    print(f"CQ_REALSHOT_GENERATED [{meta_label}]: {saved}")


if __name__ == "__main__":
    main()
