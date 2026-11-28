#!/usr/bin/env python3
"""
Anti-Duplication Planner, Compliance Auditor, Topic Verifier, and Publish History Ledger
for nobeemas-xhs-fitting Skill (v2.0).

Subcommands:
  suggest : Scan local xhs-all-in-one DB + Skill JSONL ledger and recommend a fresh
            non-repeating (persona x pain x image_scene x theme x layout x title_formula)
  audit   : Validate draft JSON (title <= 20, wire desc <= 1000, dual 100-score compliance,
            similarity against recent posts, and optional live XHS get_topic check)
  record  : Append a published post record to history/published_log.jsonl
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import random
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
HISTORY_FILE = SKILL_ROOT / "history" / "published_log.jsonl"
DEFAULT_XHS_ROOT = Path(r"D:\projects\xhs-all-in-one")

PERSONAS = ["kos_fitter", "client_review", "salon_insider", "city_service"]
PAINS = ["salon_no_card", "postpartum", "full_bust_side", "bridal_qipao", "humid_breathable"]
IMAGE_SCENES = ["atelier_kit", "female_stylist", "clothed_silhouette", "couture_mannequin"]
THEMES = ["ivory_gold", "french_mocha", "rose_taupe", "pearl_noir"]
LAYOUTS = ["hybrid_photo", "editorial_qa", "3card"]
TITLE_FORMULAS = [
    "T1: 璐比玛斯定制款！{城市}美容院同款免费上门试",
    "T2: {城市}免费上门试用！美容院同款璐比玛斯定制",
    "T3: 不用去美容院！{城市}免费上门试用璐比玛斯款",
    "T4: {城市}姐妹别办大卡！美容院同款免费上门试用",
    "T5: 美容院同款璐比玛斯定制款｜{城市}免费上门试",
    "T6: {城市}穿衬衫显副乳？美容院同款免费上门试用",
    "T7: {城市}产后别乱买内衣！美容院同款免费上门试",
    "T8: {城市}备婚试纱急救！璐比玛斯定制免费上门试",
]

EXTRA_BANNED = [
    "脂肪", "移动脂肪", "锁脂", "游离脂肪", "丰胸", "根治", "下垂",
    "矫正", "治疗", "医美", "医疗级", "疗程", "乳腺", "推脂", "拨筋",
    "最", "第一", "顶级", "绝对", "完美", "彻底", "100%",
    "点赞", "收藏", "扣1", "扣 1", "评论区留", "评论区扣", "免费送", "免费领",
    "微信", "私信我", "加我", "加v", "vx", "企微", "手机号", "淘宝", "拼多多",
]


def load_jsonl_history() -> list[dict[str, Any]]:
    if not HISTORY_FILE.exists():
        return []
    rows = []
    for line in HISTORY_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
    return rows


def load_xhs_db_history(xhs_root: Path, limit: int = 15) -> list[dict[str, Any]]:
    db_path = xhs_root / "data" / "spider_xhs.db"
    if not db_path.exists():
        return []
    try:
        conn = sqlite3.connect(str(db_path))
        cur = conn.execute(
            "SELECT id, title, body, status, external_note_id, published_at, publish_options "
            "FROM publish_jobs ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        rows = []
        for r in cur.fetchall():
            rows.append({
                "job_id": r[0],
                "title": r[1] or "",
                "body": r[2] or "",
                "status": r[3] or "",
                "external_note_id": r[4] or "",
                "published_at": r[5] or "",
                "publish_options": r[6] or "{}",
            })
        conn.close()
        return rows
    except Exception:
        return []


def pick_fresh(pool: list[str], recent_used: list[str]) -> str:
    unused = [x for x in pool if x not in recent_used]
    if unused:
        return random.choice(unused)
    # Least recently used fallback
    for cand in pool:
        if cand != (recent_used[-1] if recent_used else None):
            return cand
    return pool[0]


def cmd_suggest(args: argparse.Namespace) -> None:
    ledger = load_jsonl_history()
    db_rows = load_xhs_db_history(args.xhs_root, limit=12)

    recent_ledger = ledger[-3:]
    rec = {
        "city": args.city,
        "recommended": {
            "persona": pick_fresh(PERSONAS, [x.get("persona", "") for x in recent_ledger]),
            "pain": pick_fresh(PAINS, [x.get("pain", "") for x in recent_ledger]),
            "image_scene": pick_fresh(IMAGE_SCENES, [x.get("image_scene", "") for x in recent_ledger]),
            "theme": pick_fresh(THEMES, [x.get("theme", "") for x in recent_ledger]),
            "layout": pick_fresh(LAYOUTS, [x.get("layout", "") for x in recent_ledger]),
            "title_formula": pick_fresh(TITLE_FORMULAS, [x.get("title_formula", "") for x in recent_ledger]),
        },
        "avoid_recent_titles": [r["title"] for r in db_rows[:8] if r.get("title")],
        "avoid_recent_combos": [
            {
                "city": x.get("city"),
                "persona": x.get("persona"),
                "pain": x.get("pain"),
                "image_scene": x.get("image_scene"),
                "theme": x.get("theme"),
                "layout": x.get("layout"),
            }
            for x in recent_ledger
        ],
    }
    print(json.dumps(rec, ensure_ascii=False, indent=2))


def run_compliance(title: str, body: str, xhs_root: Path) -> tuple[bool, int, list[str]]:
    issues: list[str] = []
    score = 100
    used_backend = False

    if (xhs_root / "backend" / "app" / "core" / "compliance.py").exists():
        try:
            sys.path.insert(0, str(xhs_root))
            from backend.app.core.compliance import audit_content  # type: ignore

            rep = audit_content(title, body)
            score = rep.score
            used_backend = True
            for iss in rep.issues:
                issues.append(f"[compliance.py:{iss.severity}] {iss.location}命中'{iss.matched_text}'({iss.rule_name})")
        except Exception as exc:
            issues.append(f"[warn] Could not load backend compliance.py: {exc}")

    combined = (title + "\n" + body).lower()
    for w in EXTRA_BANNED:
        if w in combined:
            issues.append(f"[extra_banned] 命中内衣/美容院扩展禁词 '{w}'")
            score = max(0, score - 25)

    if not used_backend:
        for pat, label in [
            (r"扣\s*[1-9一二两]|评论区\s*[扣留打]", "诱导互动"),
            (r"私信我|加\s*我|微\s*信|v\s*x|加\s*v", "站外导流"),
        ]:
            if re.search(pat, combined, re.IGNORECASE):
                issues.append(f"[standalone_rule] 命中 {label}")
                score = max(0, score - 25)

    return (score == 100 and len(issues) == 0), score, issues


def cmd_audit(args: argparse.Namespace) -> None:
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    title = str(draft.get("title", "")).strip()
    body = str(draft.get("body", "")).strip()
    topics = [str(t).strip().lstrip("#") for t in (draft.get("topics") or []) if str(t).strip()]
    location = str(draft.get("location", "")).strip()

    wire_desc = body + "".join(f" #{t}[话题]# " for t in topics)
    ok_comp, score, issues = run_compliance(title, body, args.xhs_root)

    errors: list[str] = []
    if not title:
        errors.append("标题为空")
    elif len(title) > 20:
        errors.append(f"标题超长：{len(title)}/20 字")
    if len(wire_desc) > 1000:
        errors.append(f"正文+话题超长：{len(wire_desc)}/1000 字（纯正文 {len(body)} 字）")
    if not ok_comp:
        errors.extend(issues)

    # Similarity dedup check against recent DB posts
    sim_warnings: list[str] = []
    db_rows = load_xhs_db_history(args.xhs_root, limit=15)
    for r in db_rows:
        t_sim = difflib.SequenceMatcher(None, title, r["title"]).ratio()
        b_sim = difflib.SequenceMatcher(None, body[:400], (r["body"] or "")[:400]).ratio()
        if t_sim >= 0.72:
            sim_warnings.append(f"标题与历史任务#{r['job_id']}相似度过高 ({t_sim:.2f}): {r['title']}")
        if b_sim >= 0.65:
            sim_warnings.append(f"正文开头与历史任务#{r['job_id']}相似度过高 ({b_sim:.2f})")

    topic_results: dict[str, Any] = {}
    poi_result: Any = None
    if args.check_topics and (args.xhs_root / "backend").exists():
        try:
            sys.path.insert(0, str(args.xhs_root))
            old_cwd = os.getcwd()
            os.chdir(str(args.xhs_root))
            from backend.app.core.database import SessionLocal  # type: ignore
            from backend.app.models.platform_account import PlatformAccount  # type: ignore
            from backend.app.api.publish import _get_latest_account_cookies  # type: ignore
            from backend.app.adapters.xhs.creator_api_adapter import XhsCreatorApiAdapter  # type: ignore

            db = SessionLocal()
            acct = (
                db.query(PlatformAccount)
                .filter(PlatformAccount.platform == "xhs", PlatformAccount.sub_type == "creator", PlatformAccount.status == "active")
                .order_by(PlatformAccount.id.desc())
                .first()
            )
            if acct is not None:
                api = XhsCreatorApiAdapter(_get_latest_account_cookies(db, acct.id))._api()
                for kw in topics:
                    ok_t, _, tdata = api.get_topic(kw)
                    dtos = ((tdata or {}).get("data") or {}).get("topic_info_dtos") or []
                    topic_results[kw] = dtos[0].get("name") if (ok_t and dtos) else None
                    if not topic_results[kw]:
                        errors.append(f"话题 '#{kw}' 未命中真实小红书话题，请替换")
                if location:
                    ok_l, _, ldata = api.get_location_info(location)
                    pois = ((ldata or {}).get("data") or {}).get("poi_list") or []
                    poi_result = pois[0].get("name") if (ok_l and pois) else None
                    if not poi_result:
                        errors.append(f"地点 '{location}' 未命中有效小红书 POI")
            os.chdir(old_cwd)
        except Exception as exc:
            sim_warnings.append(f"实时话题/POI校验跳过: {exc}")

    report = {
        "passed": len(errors) == 0,
        "title_len": len(title),
        "body_len": len(body),
        "wire_desc_len": len(wire_desc),
        "compliance_score": score,
        "errors": errors,
        "dedup_warnings": sim_warnings,
        "topics_verified": topic_results if args.check_topics else "skipped",
        "poi_verified": poi_result if args.check_topics else "skipped",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["passed"]:
        sys.exit(1)


def cmd_record(args: argparse.Namespace) -> None:
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "city": args.city,
        "persona": args.persona,
        "pain": args.pain,
        "image_scene": args.image_scene,
        "theme": args.theme,
        "layout": args.layout,
        "title": args.title,
        "title_formula": args.title_formula or "",
        "note_id": args.note_id or "",
        "prompt_summary": args.prompt_summary or "",
    }
    with HISTORY_FILE.open("a", encoding="utf-8") as fp:
        fp.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print("RECORDED:", json.dumps(entry, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="Nobeemas XHS anti-duplication & preflight auditor.")
    parser.add_argument("--xhs-root", type=Path, default=DEFAULT_XHS_ROOT, help="Path to local xhs-all-in-one repo")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sug = sub.add_parser("suggest", help="Suggest fresh non-repeating combo for a city")
    p_sug.add_argument("--city", type=str, required=True, help="Target city (e.g., 佛山)")
    p_sug.set_defaults(func=cmd_suggest)

    p_aud = sub.add_parser("audit", help="Audit draft JSON for compliance, length, dedup, and real XHS topics")
    p_aud.add_argument("--draft", type=Path, required=True, help="Path to draft JSON file")
    p_aud.add_argument("--check-topics", action="store_true", help="Verify topics & POI live against XHS Creator API")
    p_aud.set_defaults(func=cmd_audit)

    p_rec = sub.add_parser("record", help="Record published note metadata to local anti-duplication ledger")
    p_rec.add_argument("--city", required=True)
    p_rec.add_argument("--persona", required=True)
    p_rec.add_argument("--pain", required=True)
    p_rec.add_argument("--image-scene", required=True)
    p_rec.add_argument("--theme", required=True)
    p_rec.add_argument("--layout", required=True)
    p_rec.add_argument("--title", required=True)
    p_rec.add_argument("--title-formula", default="")
    p_rec.add_argument("--note-id", default="")
    p_rec.add_argument("--prompt-summary", default="")
    p_rec.set_defaults(func=cmd_record)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
