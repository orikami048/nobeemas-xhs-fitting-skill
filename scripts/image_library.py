#!/usr/bin/env python3
"""
Reusable Safe Photo Library Manager & Batch Codex Generator (Pro v1.3).

Manages `image_library/photos/` and `image_library/manifest.json`:
  - Supports Pro v1.3 0-skin / full-outerwear safe visual modes (`mannequin_atelier`,
    `wardrobe_flatlay`, `full_outerwear_ootd`, `fabric_macro_flatlay`)
  - Tracks `visual_mode` & `cleavage_blur_box` per photo so `pick --safe-only` selects
    0-skin/full-outerwear photos first, and legacy try-on photos automatically tell you the
    exact cleavage-only light motion blur coordinates to pass to `render_single_shot.py`.

Usage:
  python scripts/image_library.py list
  python scripts/image_library.py pick --safe-only --mark-used
  python scripts/image_library.py generate --count 2 --visual-mode mannequin_atelier
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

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
        return {"version": "1.3", "updated_at": "", "items": []}
    return json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))


def save_manifest(data: dict[str, Any]) -> None:
    LIB_DIR.mkdir(parents=True, exist_ok=True)
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    data["version"] = "1.3"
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
    visual_mode: str = "mannequin_atelier",
    cleavage_blur_box: str = "",
    source: str = "codex_image_generation",
    note: str = "",
) -> dict[str, Any]:
    manifest = load_manifest()
    items = manifest.setdefault("items", [])
    item_id = next_id(items)
    slug = f"{item_id}_{visual_mode}_{realshot_scene}.jpg"
    dst = PHOTOS_DIR / slug
    normalize_to_library_jpg(src_image, dst)

    entry = {
        "id": item_id,
        "file": f"image_library/photos/{slug}",
        "source": source,
        "visual_mode": visual_mode,
        "requires_cleavage_motion_blur": visual_mode == "legacy_tryon",
        "cleavage_blur_box": cleavage_blur_box,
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
        "safe_v13_count": sum(1 for x in items if x.get("visual_mode", "legacy_tryon") != "legacy_tryon"),
        "unused": sum(1 for x in items if x.get("used_count", 0) == 0),
        "items": [
            {
                "id": x["id"],
                "file": x["file"],
                "visual_mode": x.get("visual_mode", "legacy_tryon"),
                "requires_cleavage_motion_blur": x.get("requires_cleavage_motion_blur", x.get("visual_mode", "legacy_tryon") == "legacy_tryon"),
                "cleavage_blur_box": x.get("cleavage_blur_box", ""),
                "garment_style": x.get("garment_style"),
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
    pool = list(items)
    if args.safe_only:
        pool = [x for x in pool if x.get("visual_mode", "legacy_tryon") != "legacy_tryon"]
    if args.visual_mode:
        pool = [x for x in pool if x.get("visual_mode", "legacy_tryon") == args.visual_mode]
    if args.garment:
        pool = [x for x in pool if x.get("garment_style") == args.garment]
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
        visual_mode=args.visual_mode,
        cleavage_blur_box=args.cleavage_blur_box,
        source=args.source,
        note=args.note,
    )
    print(json.dumps(entry, ensure_ascii=False, indent=2))


def cmd_generate(args: argparse.Namespace) -> None:
    manifest = load_manifest()
    existing = manifest.get("items", [])
    recent_vmodes = [x.get("visual_mode", "") for x in existing[-3:]]
    recent_garments = [x.get("garment_style", "") for x in existing[-4:]]
    recent_models = [x.get("model_archetype", "") for x in existing[-4:]]
    recent_styles = [x.get("photo_style", "") for x in existing[-4:]]

    created = []
    tmp_dir = SKILL_ROOT / "output" / "_codex_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for i in range(args.count):
        vmode = args.visual_mode or preflight.pick_fresh(list(preflight.VISUAL_MODES.keys()), recent_vmodes)
        garment = args.garment or preflight.pick_fresh(list(preflight.GARMENT_SPECS.keys()), recent_garments)
        model = preflight.pick_fresh(list(preflight.MODEL_SPECS.keys()), recent_models)
        style = preflight.pick_fresh(list(preflight.PHOTO_STYLE_SPECS.keys()), recent_styles)

        if vmode == "mannequin_atelier":
            scene, pose = "atelier_wood_studio", "mannequin_34_back"
        elif vmode == "wardrobe_flatlay":
            scene, pose = "walkin_closet_wood", "wardrobe_folded_neat"
        elif vmode == "fabric_macro_flatlay":
            scene, pose = "linen_worktable_flatlay", "macro_fabric_detail"
        else:
            scene = random.choice(["sunny_balcony_curtain", "fitting_room_warm"])
            pose = "outerwear_medium_full"

        prompt = preflight.build_dynamic_prompt(garment, model, scene, style, pose, "clean", visual_mode=vmode)
        ref_abs = None if vmode == "full_outerwear_ootd" else (SKILL_ROOT / preflight.GARMENT_SPECS[garment]["ref"])
        tmp_png = tmp_dir / f"gen_{i+1}_{int(datetime.now().timestamp())}.png"

        print(f"[{i+1}/{args.count}] Generating safe v1.3 photo via Codex: {vmode} | {garment} | {scene} | {style}", flush=True)
        codex_gen.generate_via_codex(prompt=prompt, out_path=tmp_png, ref_image=ref_abs, timeout_sec=args.timeout)

        entry = add_item_to_library(
            src_image=tmp_png,
            garment_style=garment,
            model_archetype=model if vmode == "full_outerwear_ootd" else "none_no_human",
            realshot_scene=scene,
            photo_style=style,
            pose_angle=pose,
            prompt=prompt,
            visual_mode=vmode,
            source="codex_image_generation",
            note=f"{preflight.VISUAL_MODES[vmode]['cn']} / {preflight.SCENE_SPECS[scene]['cn']}",
        )
        try:
            tmp_png.unlink()
        except Exception:
            pass

        recent_vmodes.append(vmode)
        recent_garments.append(garment)
        recent_models.append(model)
        recent_styles.append(style)
        created.append(entry)
        print(f"  -> Saved {entry['id']}: {entry['file']}", flush=True)

    print(json.dumps({"generated": len(created), "items": created}, ensure_ascii=False, indent=2))


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Safe Photo Library Manager & Batch Codex Generator (Pro v1.3).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List all photos in image_library/manifest.json")
    p_list.set_defaults(func=cmd_list)

    p_pick = sub.add_parser("pick", help="Pick least-used photo from image_library")
    p_pick.add_argument("--safe-only", action="store_true", help="Pick only Pro v1.3 0-skin/full-outerwear safe photos")
    p_pick.add_argument("--visual-mode", type=str, default="", help="Filter by visual_mode")
    p_pick.add_argument("--garment", type=str, default="", help="Optional garment_style filter")
    p_pick.add_argument("--mark-used", action="store_true", help="Increment used_count in manifest")
    p_pick.set_defaults(func=cmd_pick)

    p_gen = sub.add_parser("generate", help="Batch-generate N fresh safe 3:4 photos via Codex CLI into image_library")
    p_gen.add_argument("--count", type=int, default=1, help="Number of fresh photos to generate")
    p_gen.add_argument("--visual-mode", type=str, default="", help="Optional fixed safe visual_mode")
    p_gen.add_argument("--garment", type=str, default="", help="Optional fixed garment_style")
    p_gen.add_argument("--timeout", type=int, default=240, help="Per-image Codex timeout in seconds")
    p_gen.set_defaults(func=cmd_generate)

    p_imp = sub.add_parser("import", help="Import an existing generated image into image_library")
    p_imp.add_argument("--image", type=Path, required=True)
    p_imp.add_argument("--visual-mode", default="mannequin_atelier")
    p_imp.add_argument("--cleavage-blur-box", default="")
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
