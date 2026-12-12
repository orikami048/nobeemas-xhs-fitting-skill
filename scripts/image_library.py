#!/usr/bin/env python3
"""
Reusable 5D Real-Person Photo Library Manager & Batch Codex Generator (Pro v1.5).

Pro v1.5 Default Workflow:
  - `generate` defaults to `--visual-mode real_person_tryon` (strict neck-down sculpted-figure 5D real
    Chinese female home try-on via Codex CLI with garment reference) AND AUTOMATICALLY applies
    **cleavage-only horizontal motion blur** (`length=41, angle=5°, gaussian=4.5, feather=20, alpha=252`)
    calibrated to the drawn pose while leaving the lower pelvic triangle 100% sharp & untouched!
  - Library base photos AND final published cover images stay 100% text-free (ZERO text, ZERO price tags,
    ZERO cover overlays) with cleavage-only horizontal motion blur baked in.
  - `pick` defaults to picking real-person try-on photos (with `--real-person-only` or `--visual-mode`),
    and reports whether `cleavage_motion_blur_applied` is already baked in or needs `render_single_shot.py --cleavage-motion-blur`.

Usage:
  python scripts/image_library.py list
  python scripts/image_library.py pick --real-person-only --mark-used
  python scripts/image_library.py generate --count 2
  python scripts/image_library.py generate --count 1 --garment champagne_3pc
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
        return {"version": "1.5", "updated_at": "", "items": []}
    return json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))


def save_manifest(data: dict[str, Any]) -> None:
    LIB_DIR.mkdir(parents=True, exist_ok=True)
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    data["version"] = "1.5"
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


def normalize_to_library_jpg(
    src: Path,
    dst: Path,
    apply_cleavage_blur: bool = False,
    cleavage_box_str: str = "0.45,0.08,0.60,0.19",
) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    img = single_shot.fit_3_4(src)
    if apply_cleavage_blur:
        boxes = single_shot.parse_boxes(cleavage_box_str)
        is_multi = len(boxes) > 1
        img = single_shot.apply_cleavage_motion_blur(
            img,
            box=boxes,
            length=31 if is_multi else 41,
            angle_deg=5.0,
            feather=14 if is_multi else 20,
            alpha=252,
        )
    img.save(dst, "JPEG", quality=93, subsampling=0, optimize=True)


def add_item_to_library(
    src_image: Path,
    garment_style: str,
    model_archetype: str,
    realshot_scene: str,
    photo_style: str,
    pose_angle: str,
    prompt: str,
    visual_mode: str = "real_person_tryon",
    apply_cleavage_blur: bool = True,
    cleavage_blur_box: str = "",
    source: str = "codex_image_generation",
    note: str = "",
) -> dict[str, Any]:
    manifest = load_manifest()
    items = manifest.setdefault("items", [])
    item_id = next_id(items)
    slug = f"{item_id}_{garment_style}_{realshot_scene}.jpg"
    dst = PHOTOS_DIR / slug

    is_tryon = visual_mode in ("real_person_tryon", "before_after_split")
    default_box = (
        "0.20,0.34,0.31,0.41;0.70,0.35,0.81,0.42"
        if visual_mode == "before_after_split"
        else preflight.POSE_SPECS.get(pose_angle, {}).get("cleavage_box", "0.45,0.08,0.60,0.19")
    )
    box_str = cleavage_blur_box or default_box
    should_blur = is_tryon and apply_cleavage_blur
    normalize_to_library_jpg(src_image, dst, apply_cleavage_blur=should_blur, cleavage_box_str=box_str)

    entry = {
        "id": item_id,
        "file": f"image_library/photos/{slug}",
        "source": source,
        "visual_mode": visual_mode,
        "cleavage_motion_blur_applied": should_blur,
        "requires_cleavage_motion_blur": is_tryon and not should_blur,
        "cleavage_blur_box": box_str if is_tryon else "",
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
        "version": manifest.get("version", "1.4"),
        "total": len(items),
        "real_person_count": sum(
            1 for x in items if x.get("visual_mode") in ("real_person_tryon", "before_after_split", "legacy_tryon")
        ),
        "unused": sum(1 for x in items if x.get("used_count", 0) == 0),
        "items": [
            {
                "id": x["id"],
                "file": x["file"],
                "visual_mode": x.get("visual_mode", "real_person_tryon"),
                "cleavage_motion_blur_applied": x.get("cleavage_motion_blur_applied", False),
                "requires_cleavage_motion_blur": x.get("requires_cleavage_motion_blur", False),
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
    if args.real_person_only:
        pool = [x for x in pool if x.get("visual_mode") in ("real_person_tryon", "before_after_split", "legacy_tryon")]
    elif args.safe_only:
        pool = [x for x in pool if x.get("visual_mode") not in ("real_person_tryon", "before_after_split", "legacy_tryon")]
    if args.visual_mode:
        pool = [x for x in pool if x.get("visual_mode") == args.visual_mode]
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
        apply_cleavage_blur=not args.no_cleavage_blur,
        cleavage_blur_box=args.cleavage_blur_box,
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

    vmode = args.visual_mode or "real_person_tryon"
    created = []
    tmp_dir = SKILL_ROOT / "output" / "_codex_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for i in range(args.count):
        garment = args.garment or preflight.pick_fresh(list(preflight.GARMENT_SPECS.keys()), recent_garments)
        style = preflight.pick_fresh(list(preflight.PHOTO_STYLE_SPECS.keys()), recent_styles)
        outer_top = "sky_blue_cotton_shirt"
        if vmode == "before_after_split":
            model = preflight.pick_fresh(list(preflight.BEFORE_AFTER_MODELS.keys()), recent_models)
            scene = preflight.pick_fresh(list(preflight.BEFORE_AFTER_SCENES.keys()), recent_scenes)
            outer_top = random.choice(list(preflight.BEFORE_AFTER_OUTER_TOPS.keys()))
            pose = "mirror_phone_lifted_shirt_split"
            note_text = (
                f"{preflight.BEFORE_AFTER_MODELS[model]['cn']} / {preflight.BEFORE_AFTER_SCENES[scene]['cn']} / "
                f"{preflight.BEFORE_AFTER_OUTER_TOPS[outer_top]['cn']}（左右同框穿戴前后对镜实拍对比·纯净无字）"
            )
        else:
            model = preflight.pick_fresh(list(preflight.MODEL_SPECS.keys()), recent_models)
            scene = preflight.pick_fresh(list(preflight.SCENE_SPECS.keys()), recent_scenes)
            if scene == "bedroom_mirror_selfie" or style == "mirror_casual_snapshot":
                pose = "neck_down_mirror_waist"
            else:
                non_mirror = [p for p in preflight.POSE_SPECS.keys() if p != "neck_down_mirror_waist"]
                pose = preflight.pick_fresh(non_mirror, recent_poses)
            note_text = (
                f"{preflight.MODEL_SPECS[model]['cn']} / {preflight.SCENE_SPECS[scene]['cn']}（脖子以下无头无脸·仅乳沟轻量运动模糊）"
                if vmode == "real_person_tryon"
                else f"{preflight.VISUAL_MODES[vmode]['cn']}"
            )

        prompt = preflight.build_dynamic_prompt(
            garment, model, scene, style, pose, "clean", visual_mode=vmode, outer_top_key=outer_top
        )
        ref_abs = None if vmode == "full_outerwear_ootd" else (SKILL_ROOT / preflight.GARMENT_SPECS[garment]["ref"])
        tmp_png = tmp_dir / f"gen_{i+1}_{int(datetime.now().timestamp())}.png"

        print(f"[{i+1}/{args.count}] Generating Pro photo via Codex: {vmode} | {garment} | {model} | {scene} | {pose}", flush=True)
        codex_gen.generate_via_codex(prompt=prompt, out_path=tmp_png, ref_image=ref_abs, timeout_sec=args.timeout)

        entry = add_item_to_library(
            src_image=tmp_png,
            garment_style=garment,
            model_archetype=model,
            realshot_scene=scene,
            photo_style=style,
            pose_angle=pose,
            prompt=prompt,
            visual_mode=vmode,
            apply_cleavage_blur=(vmode in ("real_person_tryon", "before_after_split") and not args.no_cleavage_blur),
            source="codex_image_generation",
            note=note_text,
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
        print(f"  -> Saved {entry['id']}: {entry['file']} (cleavage_blur={entry['cleavage_motion_blur_applied']})", flush=True)

    print(json.dumps({"generated": len(created), "items": created}, ensure_ascii=False, indent=2))


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="5D Real-Person Photo Library Manager & Batch Codex Generator (Pro v1.5).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List all photos in image_library/manifest.json")
    p_list.set_defaults(func=cmd_list)

    p_pick = sub.add_parser("pick", help="Pick least-used photo from image_library")
    p_pick.add_argument("--real-person-only", action="store_true", help="Pick only real-person try-on photos (recommended default in v1.4)")
    p_pick.add_argument("--safe-only", action="store_true", help="Pick only 0-skin backup photos")
    p_pick.add_argument("--visual-mode", type=str, default="", help="Filter by visual_mode")
    p_pick.add_argument("--garment", type=str, default="", help="Optional garment_style filter")
    p_pick.add_argument("--mark-used", action="store_true", help="Increment used_count in manifest")
    p_pick.set_defaults(func=cmd_pick)

    p_gen = sub.add_parser("generate", help="Batch-generate N fresh 3:4 real-person try-on photos via Codex CLI (auto cleavage-only motion blur)")
    p_gen.add_argument("--count", type=int, default=1)
    p_gen.add_argument("--visual-mode", type=str, default="real_person_tryon")
    p_gen.add_argument("--garment", type=str, default="")
    p_gen.add_argument("--no-cleavage-blur", action="store_true", help="Skip automatic cleavage-only motion blur during import")
    p_gen.add_argument("--timeout", type=int, default=240)
    p_gen.set_defaults(func=cmd_generate)

    p_imp = sub.add_parser("import", help="Import an existing generated image into image_library")
    p_imp.add_argument("--image", type=Path, required=True)
    p_imp.add_argument("--visual-mode", default="real_person_tryon")
    p_imp.add_argument("--no-cleavage-blur", action="store_true")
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
