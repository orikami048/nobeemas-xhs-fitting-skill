#!/usr/bin/env python3
"""
Codex CLI Native Image Generator Bridge for Xiaohongshu Stealth-Seeding Skill (v4.1).

Calls local `codex exec` (with `image_generation` stable feature enabled) attaching a garment
reference photo (`-i <ref>`) and a 5D dynamic prompt (different model x scene x lighting x
pose x garment), then retrieves the freshly generated PNG from `~/.codex/generated_images/`
and saves it to `--out`.

Usage:
  python scripts/generate_via_codex.py \
      --ref resources/ref_garment_black_corset_3pc.jpg \
      --prompt "Raw unedited 3:4 candid bedroom mirror selfie..." \
      --out ./output/raw_codex.png
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

CODEX_GEN_DIR = Path.home() / ".codex" / "generated_images"


def snapshot_generated_images() -> dict[Path, float]:
    if not CODEX_GEN_DIR.exists():
        return {}
    return {
        p: p.stat().st_mtime
        for p in CODEX_GEN_DIR.rglob("*")
        if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
    }


def find_codex_exe() -> str:
    for cand in ("codex.cmd", "codex.exe", "codex"):
        found = shutil.which(cand)
        if found:
            return found
    ps1 = Path.home() / "AppData" / "Roaming" / "npm" / "codex.cmd"
    if ps1.exists():
        return str(ps1)
    raise FileNotFoundError("Codex CLI (`codex`) not found in PATH.")


def generate_via_codex(
    prompt: str,
    out_path: Path,
    ref_image: Path | None = None,
    timeout_sec: int = 240,
) -> Path:
    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    before = snapshot_generated_images()
    start_ts = time.time()

    codex_exe = find_codex_exe()
    last_msg_file = out_path.parent / f".codex_last_{int(start_ts)}.txt"

    instruction = (
        "You MUST use your built-in `image_generation` tool right now to generate ONE fresh "
        "3:4 vertical photorealistic image matching the detailed prompt below. "
        "Do NOT write Python code to draw or crop an image; call the native `image_generation` tool directly. "
        "If a reference image is attached, use it ONLY as a visual reference for the garment design/color/embroidery, "
        "and generate a COMPLETELY NEW person, pose, camera angle, lighting, and home room background. "
        "STRICTLY obey every framing and body-proportion instruction in the IMAGE PROMPT (when neck-down / "
        "collarbone-down framing is specified, NEVER pull back the camera to show the head, face, chin, jawline, "
        "upper neck, hair, or a phone held in front of the face; when a side-by-side 2-panel before/after mirror "
        "split is specified, render TWO seamless equal vertical halves of the EXACT SAME woman, hair, phone case, "
        "lifted outer shirt, home door/background, and lighting with straight unwarped door/wall lines and ZERO text). "
        "STRICTLY PURE PHOTOGRAPH ONLY — ZERO TEXT ON IMAGE: Never render ANY text, price numbers, price tags, "
        "currency symbols, captions, stickers, cards, watermarks, logos, badges, Chinese characters, or English "
        "letters anywhere on the generated image. "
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
    ]
    if ref_image is not None:
        ref_abs = ref_image.resolve()
        if not ref_abs.exists():
            raise FileNotFoundError(f"Reference image not found: {ref_abs}")
        cmd += ["-i", str(ref_abs)]
    cmd.append("-")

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

    # 1. Prefer exact path reported by THIS Codex run (safe under parallel execution)
    combined_out = last_msg + "\n" + (proc.stdout or "") + "\n" + (proc.stderr or "")
    for m in re.finditer(r"([A-Za-z]:\\[^\s\"'<>|]+?\.(?:png|jpg|jpeg|webp))", combined_out):
        cand = Path(m.group(1))
        if cand.exists() and (ref_image is None or cand.resolve() != ref_image.resolve()):
            chosen = cand
            break

    # 2. Fallback: newest newly created image in ~/.codex/generated_images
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
            f"LAST_MSG: {last_msg[:500]}\nSTDERR: {(proc.stderr or '')[-600:]}"
        )

    shutil.copy2(chosen, out_path)
    return out_path


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Generate 1 fresh 3:4 photo using Codex CLI native image_generation.")
    parser.add_argument("--prompt", type=str, required=True, help="5D dynamic image generation prompt")
    parser.add_argument("--ref", type=Path, default=None, help="Optional garment reference image path")
    parser.add_argument("--out", type=Path, required=True, help="Destination image path")
    parser.add_argument("--timeout", type=int, default=240, help="Subprocess timeout in seconds")
    args = parser.parse_args()

    saved = generate_via_codex(
        prompt=args.prompt,
        out_path=args.out,
        ref_image=args.ref,
        timeout_sec=args.timeout,
    )
    print(f"CODEX_GENERATED_IMAGE: {saved}")


if __name__ == "__main__":
    main()
