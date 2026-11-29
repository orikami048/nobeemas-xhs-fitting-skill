#!/usr/bin/env python3
"""
Reusable 5D Realistic Photo Library Manager & Batch Codex Generator (v4.2).

Manages `image_library/photos/` and `image_library/manifest.json` so every freshly generated
Codex photo is permanently cataloged with its 5 visual dimensions
(garment_style x model_archetype x realshot_scene x photo_style x pose_angle) and usage counts.

Subcommands:
  list     : Show all photos in the library with usage counts and 5D tags
  pick     : Pick the least-used / unused photo (optional --garment filter, --mark-used)
  generate : Batch-generate N brand-new 3:4 photos via Codex CLI (5D anti-dup prompt),
             resize cleanly to 1080x1440 JPG, and register into image_library/manifest.json
  import   : Import an existing generated PNG/JPG into image_library/photos + manifest.json

Usage:
  python scripts/image_library.py list
  python scripts/image_library.py pick --mark-used
  python scripts/image_library.py generate --count 3
  python scripts/image_library.py generate --count 1 --garment black_corset_3pc
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from datetime import datetime
from pathlib import Path
from typing import Any
from PIL import Image

SKILL_ROOT = Path(__file__).resolve().parent.parent
LIB_DIR = SKILL_ROOT / "image_library"
PHOTOS_DIR = LIB_DIR / "photos"
MANIFEST_FILE = LIB_DIR / "manifest.json"

sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import generate_via_codex as codex_gen  # noqa: E402
import history_and_preflight as preflight  # noqa: E402
import render_single_shot as single_shot  # noqa: E402


def load_manifest() -> dict[str, Any]:
    if not MANIFEST_FILE.exists():
        return {"version": "4.2", "updated_at": "", "items": []}
    return json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))


def save_manifest(data: dict[str, Any]) -> None:
    LIB_DIR.mkdir(parents=True, exist_ok=True)
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    data["version"] = "4.2"
    data["updated_at"] = datetime.now().isoformat(timespec="seconds")
    MANIFEST_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def next_id(items: list[dict[str, Any]]) -> str:
    max_num = 0
    for it in items:
        raw = str(it.get("id", ""))
        if raw.startswith("lib_"):
            try:
                max_num = max(max_num, int(raw.split("_")[1]))
            except ValueError:
                pass
    return f"lib_{max_num + 1:03d}"


def normalize_to_library_jpg(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    img = single_shot.fit_3_4(src)
    img.save(dst, "JPEG", quality=93, subsampling=0, optimize=True)


def add_item_to_library(
    src_image: Path,
    garment_style: str,
    model_archetype: str,
    realshot_scene: str,
    photo_style: str,
    pose_angle: str,
    prompt: str,
    source: str = "codex_image_generation",
    note: str = "",
) -> dict[str, Any]:
    manifest = load_manifest()
    items = manifest.setdefault("items", [])
    item_id = next_id(items)
    slug = f"{item_id}_{garment_style}_{realshot_scene}.jpg"
    dst = PHOTOS_DIR / slug
    normalize_to_library_jpg(src_image, dst)

    entry = {
        "id": item_id,
        "file": f"image_library/photos/{slug}",
        "source": source,
        "garment_style": garment_style,
        "model_archetype": model_archetype,
        "realshot_scene": realshot_scene,
        "photo_style": photo_style,
        "pose_angle": pose_angle,
        "used_count": 0,
        "last_used_at": "",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "note": note,
        "prompt": prompt,
    }
    items.append(entry)
    save_manifest(manifest)
    return entry


def cmd_list(args: argparse.Namespace) -> None:
    manifest = load_manifest()
    items = manifest.get("items", [])
    summary = {
        "total": len(items),
        "unused": sum(1 for x in items if x.get("used_count", 0) == 0),
        "items": [
            {
                "id": x["id"],
                "file": x["file"],
                "garment_style": x.get("garment_style"),
                "model_archetype": x.get("model_archetype"),
                "realshot_scene": x.get("realshot_scene"),
                "photo_style": x.get("photo_style"),
                "pose_angle": x.get("pose_angle"),
                "used_count": x.get("used_count", 0),
                "note": x.get("note", ""),
            }
            for x in items
        ],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def cmd_pick(args: argparse.Namespace) -> None:
    manifest = load_manifest()
    items = manifest.get("items", [])
    if args.garment:
        pool = [x for x in items if x.get("garment_style") == args.garment]
    else:
        pool = list(items)
    if not pool:
        raise SystemExit("No matching photos in image_library. Run `image_library.py generate --count 1` first.")

    min_used = min(x.get("used_count", 0) for x in pool)
    candidates = [x for x in pool if x.get("used_count", 0) == min_used]
    chosen = random.choice(candidates)

    if args.mark_used:
        chosen["used_count"] = int(chosen.get("used_count", 0)) + 1
        chosen["last_used_at"] = datetime.now().isoformat(timespec="seconds")
        save_manifest(manifest)

    out = dict(chosen)
    out["abs_path"] = str((SKILL_ROOT / chosen["file"]).resolve())
    print(json.dumps(out, ensure_ascii=False, indent=2))


def cmd_import(args: argparse.Namespace) -> None:
    if not args.image.exists():
        raise FileNotFoundError(f"Image not found: {args.image}")
    entry = add_item_to_library(
        src_image=args.image,
        garment_style=args.garment,
        model_archetype=args.model,
        realshot_scene=args.scene,
        photo_style=args.style,
        pose_angle=args.pose,
        prompt=args.prompt,
        source=args.source,
        note=args.note,
    )
    print(json.dumps(entry, ensure_ascii=False, indent=2))


def cmd_generate(args: argparse.Namespace) -> None:
    manifest = load_manifest()
    existing = manifest.get("items", [])
    recent_garments = [x.get("garment_style", "") for x in existing[-4:]]
    recent_models = [x.get("model_archetype", "") for x in existing[-4:]]
    recent_scenes = [x.get("realshot_scene", "") for x in existing[-4:]]
    recent_styles = [x.get("photo_style", "") for x in existing[-4:]]
    recent_poses = [x.get("pose_angle", "") for x in existing[-4:]]

    created = []
    tmp_dir = SKILL_ROOT / "output" / "_codex_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for i in range(args.count):
        garment = args.garment or preflight.pick_fresh(list(preflight.GARMENT_SPECS.keys()), recent_garments)
        model = preflight.pick_fresh(list(preflight.MODEL_SPECS.keys()), recent_models)
        scene = preflight.pick_fresh(list(preflight.SCENE_SPECS.keys()), recent_scenes)
        style = preflight.pick_fresh(list(preflight.PHOTO_STYLE_SPECS.keys()), recent_styles)
        if scene == "bedroom_mirror_selfie" or style == "mirror_casual_snapshot":
            pose = "mirror_phone_hide_face"
        else:
            non_mirror = [p for p in preflight.POSE_SPECS.keys() if p != "mirror_phone_hide_face"]
            pose = preflight.pick_fresh(non_mirror, recent_poses)

        prompt = preflight.build_dynamic_prompt(garment, model, scene, style, pose, "clean")
        ref_abs = SKILL_ROOT / preflight.GARMENT_SPECS[garment]["ref"]
        tmp_png = tmp_dir / f"gen_{i+1}_{int(datetime.now().timestamp())}.png"

        print(f"[{i+1}/{args.count}] Generating via Codex: {garment} | {model} | {scene} | {style} | {pose}", flush=True)
        codex_gen.generate_via_codex(prompt=prompt, out_path=tmp_png, ref_image=ref_abs, timeout_sec=args.timeout)

        entry = add_item_to_library(
            src_image=tmp_png,
            garment_style=garment,
            model_archetype=model,
            realshot_scene=scene,
            photo_style=style,
            pose_angle=pose,
            prompt=prompt,
            source="codex_image_generation",
            note=f"{preflight.MODEL_SPECS[model]['cn']} / {preflight.SCENE_SPECS[scene]['cn']}",
        )
        try:
            tmp_png.unlink()
        except Exception:
            pass

        recent_garments.append(garment)
        recent_models.append(model)
        recent_scenes.append(scene)
        recent_styles.append(style)
        recent_poses.append(pose)
        created.append(entry)
        print(f"  -> Saved {entry['id']}: {entry['file']}", flush=True)

    print(json.dumps({"generated": len(created), "items": created}, ensure_ascii=False, indent=2))


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="5D Realistic Photo Library Manager & Batch Codex Generator (v4.2).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List all photos in image_library/manifest.json")
    p_list.set_defaults(func=cmd_list)

    p_pick = sub.add_parser("pick", help="Pick least-used photo from image_library")
    p_pick.add_argument("--garment", type=str, default="", help="Optional garment_style filter")
    p_pick.add_argument("--mark-used", action="store_true", help="Increment used_count in manifest")
    p_pick.set_defaults(func=cmd_pick)

    p_gen = sub.add_parser("generate", help="Batch-generate N fresh 3:4 photos via Codex CLI into image_library")
    p_gen.add_argument("--count", type=int, default=1, help="Number of fresh photos to generate")
    p_gen.add_argument("--garment", type=str, default="", help="Optional fixed garment_style")
    p_gen.add_argument("--timeout", type=int, default=240, help="Per-image Codex timeout in seconds")
    p_gen.set_defaults(func=cmd_generate)

    p_imp = sub.add_parser("import", help="Import an existing generated image into image_library")
    p_imp.add_argument("--image", type=Path, required=True)
    p_imp.add_argument("--garment", required=True)
    p_imp.add_argument("--model", required=True)
    p_imp.add_argument("--scene", required=True)
    p_imp.add_argument("--style", required=True)
    p_imp.add_argument("--pose", required=True)
    p_imp.add_argument("--prompt", default="")
    p_imp.add_argument("--source", default="codex_image_generation")
    p_imp.add_argument("--note", default="")
    p_imp.set_defaults(func=cmd_import)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
