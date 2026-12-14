#!/usr/bin/env python3
"""
High-CTR Xiaohongshu Multi-Slide Cover & Card Deck Renderer (`xhs` branch v2.0).

Directly benchmarked on top-performing Chongqing 小升初 / 初升高 / 中考 Xiaohongshu posts:
  1. `red_frame_table`     : Crimson-bordered white infographic cover with live table preview + 2-3 structured slides (1080x1440)
  2. `warm_gradient_hook`  : Warm cream-to-terracotta gradient big-number/contrast cover + 2-3 breakdown slides (1080x1440)
  3. `memo_highlight`      : Note-app / highlighter-pen bold cover (`red_yellow` or `ink_mint`) + 2-3 checklist slides (1080x1440)
  4. `quote_question_card` : 1200x1600 viral big-text quote / pain-point discussion card (`soft_lavender` / `butter_cream` / `mint_note_card`), 1-2 slides
  5. `editorial_dark_split`: Top realshot atmosphere photo + bottom matte-black bold white headline & vertical-bar summary + 2-3 slides (1080x1440)

Usage:
  python scripts/render_cq_deck.py --draft examples/demo-v20-deck-csg-tiers.json --out-dir output/ --prefix demo
  python scripts/render_cq_deck.py --spec deck.json --out-dir output/ --prefix post_01 --xhs-root D:\\projects\\xhs-all-in-one
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import re
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import cq_edu_planner as planner  # noqa: E402

ARCHETYPES = (
    "doodle_hook_cover",
    "school_matrix_sheet",
    "photo_stroke_story",
    "contrarian_note_card",
    "red_frame_table",
    "warm_gradient_hook",
    "memo_highlight",
    "quote_question_card",
    "editorial_dark_split",
)

DOODLE_DIR = SKILL_ROOT / "image_library" / "doodles"
FONT_FILE_KUAILE = SKILL_ROOT / "assets" / "fonts" / "ZCOOLKuaiLe-Regular.ttf"
_CACHED_KUAILE_CSS: str | None = None

FONT_STACK = (
    "'Noto Sans SC', 'Microsoft YaHei', 'PingFang SC', 'Hiragino Sans GB', "
    "'Segoe UI Emoji', 'Apple Color Emoji', sans-serif"
)


def _kuaile_font_face_css() -> str:
    global _CACHED_KUAILE_CSS
    if _CACHED_KUAILE_CSS is not None:
        return _CACHED_KUAILE_CSS
    if FONT_FILE_KUAILE.exists():
        b64 = base64.b64encode(FONT_FILE_KUAILE.read_bytes()).decode("ascii")
        _CACHED_KUAILE_CSS = (
            "@font-face {\n"
            "  font-family: 'ZCOOL KuaiLe';\n"
            f"  src: url('data:font/ttf;base64,{b64}') format('truetype');\n"
            "  font-weight: 400;\n"
            "  font-style: normal;\n"
            "}\n"
        )
    else:
        _CACHED_KUAILE_CSS = ""
    return _CACHED_KUAILE_CSS


def resolve_doodle_path(doodle_name: str | None) -> Path | None:
    name = (doodle_name or "").strip()
    if name:
        p = Path(name)
        if p.exists():
            return p
        for cand in (DOODLE_DIR / name, DOODLE_DIR / f"{name}.png", DOODLE_DIR / f"{name}.jpg"):
            if cand.exists():
                return cand
    for fallback in (
        "doodle_parent_map.png",
        "doodle_lottery_vs_art.png",
        "doodle_art_trophy.png",
        "doodle_check_certs.png",
    ):
        cand = DOODLE_DIR / fallback
        if cand.exists():
            return cand
    return None


def esc(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def apply_highlights(text: str, words: list[str], css_class: str = "hl") -> str:
    """Safely escape text and wrap highlight phrases with <mark class=...>, keeping clean HTML."""
    s = esc(text)
    cleaned = [w.strip() for w in (words or []) if isinstance(w, str) and w.strip()]
    # Longest first so substrings don't clobber longer matches
    cleaned.sort(key=len, reverse=True)
    for w in cleaned:
        ew = esc(w)
        if ew in s:
            s = s.replace(ew, f'<mark class="{css_class}">{ew}</mark>', 1)
    return s


def extract_all_deck_text(deck: dict[str, Any]) -> str:
    parts: list[str] = []
    for k in (
        "cover_kicker",
        "cover_headline",
        "cover_subline",
        "cover_pill",
        "cover_whisper",
        "cover_footer",
        "cover_summary",
    ):
        v = deck.get(k)
        if isinstance(v, str) and v.strip():
            parts.append(v.strip())
    for item in deck.get("cover_tags") or []:
        if isinstance(item, str) and item.strip():
            parts.append(item.strip())
    tbl = deck.get("cover_table") or {}
    if isinstance(tbl, dict):
        for h in tbl.get("headers") or []:
            parts.append(str(h))
        for row in tbl.get("rows") or []:
            if isinstance(row, list):
                parts.extend(str(c) for c in row)
    for slide in deck.get("slides") or []:
        if not isinstance(slide, dict):
            continue
        for k in ("kicker", "title", "subtitle", "footer", "question", "official_note"):
            v = slide.get(k)
            if isinstance(v, str) and v.strip():
                parts.append(v.strip())
        for h in slide.get("headers") or []:
            parts.append(str(h))
        for row in slide.get("rows") or []:
            if isinstance(row, list):
                parts.extend(str(c) for c in row)
        for item in slide.get("items") or []:
            if isinstance(item, dict):
                parts.append(str(item.get("heading", "")))
                parts.append(str(item.get("detail", "")))
                parts.append(str(item.get("tag", "")))
            elif isinstance(item, str):
                parts.append(item)
        for col in slide.get("columns") or []:
            if isinstance(col, dict):
                parts.append(str(col.get("title", "")))
                for b in col.get("bullets") or []:
                    parts.append(str(b))
    return "\n".join(p for p in parts if p)


def audit_deck_text(deck: dict[str, Any], xhs_root: Path | None = None) -> list[str]:
    text = extract_all_deck_text(deck)
    errors: list[str] = []
    low = text.lower()
    if re.search(planner.URL_OR_MD_LINK_REGEX, text, flags=re.IGNORECASE):
        errors.append("卡片文字含外部网址/URL，严禁渲染到图片")
    for label, wordlist, ci in (
        ("拉踩诋毁词", planner.DEFAMATION_BANNED, False),
        ("违规招生谣言词", planner.ILLEGAL_ADMISSION_BANNED, False),
        ("贩卖焦虑词", planner.ANXIETY_MONGERING_BANNED, False),
        ("导流/诱导词", planner.DIVERSION_SALES_BANNED, True),
        ("广告法极限词", planner.AD_LAW_EXTREMES_BANNED, True),
        ("生图元词", planner.PHOTO_META_BANNED, True),
    ):
        for w in wordlist:
            hit = (w.lower() in low) if ci else (w in text)
            if hit:
                errors.append(f"卡片文字命中{label} '{w}'")
    if xhs_root is not None:
        score, comp_issues = planner.run_backend_compliance("", text, xhs_root)
        if score < 100 or comp_issues:
            errors.extend([f"卡片合规校验: {x}" for x in comp_issues])
    return errors


def image_to_data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path))
    mime = mime or "image/jpeg"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def resolve_backdrop_photo(photo_arg: str | None) -> Path | None:
    if photo_arg:
        p = Path(photo_arg)
        if p.exists():
            return p
    default_seed = SKILL_ROOT / "image_library" / "photos" / "cq_001_window_desk.jpg"
    if default_seed.exists():
        return default_seed
    return None


def _base_html(width: int, height: int, extra_css: str, body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {width}px;
    height: {height}px;
    overflow: hidden;
    font-family: {FONT_STACK};
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
  }}
  .page {{
    width: {width}px;
    height: {height}px;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}
  {extra_css}
</style>
</head>
<body>
  <div class="page">
    {body_html}
  </div>
</body>
</html>"""


def _render_cover_red_frame_table(deck: dict[str, Any], total_slides: int) -> tuple[int, int, str]:
    W, H = 1080, 1440
    headline = str(deck.get("cover_headline") or "27年重庆升学核心攻略").strip()
    subline = str(deck.get("cover_subline") or "").strip()
    pill = str(deck.get("cover_pill") or "重庆家长必存 · 实用对照").strip()
    hl_words = deck.get("highlight_words") or []
    tbl = deck.get("cover_table") or {}
    headers = tbl.get("headers") or []
    rows = (tbl.get("rows") or [])[:6]
    footer = str(deck.get("cover_footer") or "具体政策与招生细则以当年市教委及各区官宣为准").strip()

    # Auto-size headline cleanly
    hl_len = len(headline.replace("\n", ""))
    hl_size = 86 if hl_len <= 11 else (76 if hl_len <= 15 else 66)

    headline_html = "<br/>".join(
        apply_highlights(line, hl_words, "red-accent") for line in headline.splitlines() if line.strip()
    )

    table_html = ""
    if rows:
        th_html = ""
        if headers:
            th_html = "<thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in headers) + "</tr></thead>"
        tr_list = []
        for idx, r in enumerate(rows):
            if not isinstance(r, list):
                continue
            tds = []
            for c_i, cell in enumerate(r):
                cls = ' class="col-first"' if c_i == 0 else ""
                tds.append(f"<td{cls}>{esc(cell)}</td>")
            tr_list.append(f"<tr>{''.join(tds)}</tr>")
        table_html = f"""
        <div class="table-card">
          <table>
            {th_html}
            <tbody>{''.join(tr_list)}</tbody>
          </table>
        </div>
        """
    else:
        tags = deck.get("cover_tags") or []
        if tags:
            rows_html = "".join(
                f'<div class="bullet-preview"><span class="num">{i:02d}</span><span>{esc(t)}</span></div>'
                for i, t in enumerate(tags[:5], 1)
            )
            table_html = f'<div class="table-card preview-list">{rows_html}</div>'

    swipe_tip = f"共 {total_slides} 图 · 左滑看明细 →" if total_slides > 1 else "重庆升学实用整理"
    css = f"""
      .page {{
        background: #FFFFFF;
        border: 22px solid #D92D20;
        padding: 46px 46px 38px 46px;
        justify-content: space-between;
      }}
      .top-area {{ text-align: center; }}
      .headline {{
        font-size: {hl_size}px;
        font-weight: 900;
        color: #16181D;
        line-height: 1.2;
        letter-spacing: -1px;
      }}
      .headline mark.red-accent {{
        background: transparent;
        color: #D92D20;
      }}
      .subline {{
        margin-top: 16px;
        font-size: 36px;
        font-weight: 700;
        color: #4B5563;
        line-height: 1.35;
      }}
      .pill-wrap {{ margin-top: 24px; display: flex; justify-content: center; }}
      .pill {{
        display: inline-block;
        background: #D92D20;
        color: #FFFFFF;
        font-size: 34px;
        font-weight: 800;
        padding: 12px 42px;
        border-radius: 999px;
        letter-spacing: 1px;
      }}
      .table-card {{
        margin-top: 28px;
        flex: 1;
        background: #FFF7F5;
        border: 3px solid #F7C7C1;
        border-radius: 26px;
        padding: 24px 26px;
        display: flex;
        flex-direction: column;
        justify-content: center;
      }}
      table {{
        width: 100%;
        border-collapse: separate;
        border-spacing: 0 18px;
      }}
      thead th {{
        background: #FEE4E2;
        color: #B42318;
        font-size: 30px;
        font-weight: 900;
        padding: 20px 18px;
        text-align: left;
      }}
      thead th:first-child {{ border-radius: 14px 0 0 14px; }}
      thead th:last-child {{ border-radius: 0 14px 14px 0; }}
      tbody tr {{ background: #FFFFFF; }}
      tbody td {{
        font-size: 30px;
        font-weight: 600;
        color: #27272A;
        padding: 24px 18px;
        line-height: 1.42;
        border-top: 1px solid #F8DFDC;
        border-bottom: 1px solid #F8DFDC;
      }}
      tbody td:first-child {{
        border-left: 1px solid #F8DFDC;
        border-radius: 12px 0 0 12px;
        color: #B42318;
        font-weight: 900;
        white-space: nowrap;
      }}
      tbody td:last-child {{
        border-right: 1px solid #F8DFDC;
        border-radius: 0 12px 12px 0;
      }}
      .preview-list {{ gap: 20px; }}
      .bullet-preview {{
        background: #FFFFFF;
        border: 1.5px solid #F7D3CE;
        border-radius: 16px;
        padding: 22px 24px;
        display: flex;
        align-items: center;
        gap: 18px;
        font-size: 32px;
        font-weight: 700;
        color: #1F2937;
      }}
      .bullet-preview .num {{
        background: #D92D20;
        color: #FFF;
        font-size: 26px;
        font-weight: 900;
        padding: 6px 14px;
        border-radius: 10px;
      }}
      .bottom-bar {{
        margin-top: 22px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 16px;
      }}
      .footer-note {{
        font-size: 22px;
        color: #71717A;
        font-weight: 500;
      }}
      .swipe-pill {{
        background: #18181B;
        color: #FFFFFF;
        font-size: 24px;
        font-weight: 700;
        padding: 10px 22px;
        border-radius: 999px;
        white-space: nowrap;
      }}
    """
    body = f"""
      <div class="top-area">
        <div class="headline">{headline_html}</div>
        {f'<div class="subline">{esc(subline)}</div>' if subline else ''}
        <div class="pill-wrap"><span class="pill">{esc(pill)}</span></div>
      </div>
      {table_html}
      <div class="bottom-bar">
        <div class="footer-note">*{esc(footer)}</div>
        <div class="swipe-pill">{esc(swipe_tip)}</div>
      </div>
    """
    return W, H, _base_html(W, H, css, body)


def _render_cover_warm_gradient_hook(deck: dict[str, Any], total_slides: int) -> tuple[int, int, str]:
    W, H = 1080, 1440
    kicker = str(deck.get("cover_kicker") or "27级重庆升学拆解").strip()
    headline = str(deck.get("cover_headline") or "450-630分\n怎么选高中？").strip()
    subline = str(deck.get("cover_subline") or "重庆升学多路径实用梳理").strip()
    tags = [str(t).strip() for t in (deck.get("cover_tags") or []) if str(t).strip()][:4]
    whisper = str(deck.get("cover_whisper") or "很多重庆家长容易忽略这一步").strip()

    lines = [ln.strip() for ln in headline.splitlines() if ln.strip()]
    max_line = max((len(ln) for ln in lines), default=8)
    hl_size = 118 if max_line <= 7 else (100 if max_line <= 10 else 86)

    tags_html = ""
    if tags:
        tags_html = '<div class="tags">' + "".join(f'<span class="tag">{esc(t)}</span>' for t in tags) + "</div>"
    swipe_tip = f"共 {total_slides} 页干货 · 左滑看明细 →" if total_slides > 1 else ""

    css = f"""
      .page {{
        background: linear-gradient(180deg, #FBF8F0 0%, #F7ECDA 52%, #E8A679 80%, #CF632E 100%);
        padding: 72px 68px 66px 68px;
        justify-content: space-between;
        text-align: center;
      }}
      .top-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
      }}
      .kicker-pill {{
        background: rgba(158, 42, 28, 0.11);
        color: #8F2417;
        border: 2px solid rgba(158, 42, 28, 0.22);
        font-size: 30px;
        font-weight: 800;
        padding: 10px 28px;
        border-radius: 999px;
      }}
      .bang-badge {{
        width: 78px;
        height: 78px;
        border-radius: 50%;
        background: linear-gradient(145deg, #F5B041, #C05621);
        color: #FFFDF8;
        font-size: 48px;
        font-weight: 900;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 10px 24px rgba(192, 86, 33, 0.28);
        transform: rotate(10deg);
      }}
      .center-hero {{
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        padding: 20px 0 60px 0;
      }}
      .headline {{
        font-size: {hl_size}px;
        font-weight: 900;
        color: #9A2917;
        line-height: 1.22;
        letter-spacing: -1px;
        text-shadow: 0 4px 16px rgba(154, 41, 23, 0.08);
      }}
      .divider {{
        width: 140px;
        height: 8px;
        border-radius: 99px;
        background: #C95B2B;
        margin: 40px auto 34px auto;
        opacity: 0.8;
      }}
      .subline {{
        font-size: 54px;
        font-weight: 800;
        color: #2A211C;
        line-height: 1.35;
        max-width: 900px;
      }}
      .tags {{
        margin-top: 44px;
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 18px;
        max-width: 900px;
      }}
      .tag {{
        background: rgba(255, 253, 248, 0.86);
        border: 2px solid rgba(154, 41, 23, 0.22);
        color: #6B2819;
        font-size: 30px;
        font-weight: 700;
        padding: 12px 28px;
        border-radius: 16px;
      }}
      .bottom-whisper {{
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 18px;
      }}
      .whisper {{
        font-size: 38px;
        font-weight: 700;
        color: #FFF9F2;
        letter-spacing: 1px;
        text-shadow: 0 2px 10px rgba(80, 20, 0, 0.25);
      }}
      .swipe-chip {{
        background: rgba(255, 255, 255, 0.22);
        border: 2px solid rgba(255, 255, 255, 0.5);
        color: #FFFFFF;
        font-size: 26px;
        font-weight: 700;
        padding: 10px 30px;
        border-radius: 999px;
      }}
    """
    body = f"""
      <div class="top-row">
        <span class="kicker-pill">{esc(kicker)}</span>
        <span class="bang-badge">!</span>
      </div>
      <div class="center-hero">
        <div class="headline">{'<br/>'.join(esc(ln) for ln in lines)}</div>
        <div class="divider"></div>
        <div class="subline">{esc(subline)}</div>
        {tags_html}
      </div>
      <div class="bottom-whisper">
        <div class="whisper">{esc(whisper)}</div>
        {f'<div class="swipe-chip">{esc(swipe_tip)}</div>' if swipe_tip else ''}
      </div>
    """
    return W, H, _base_html(W, H, css, body)


def _render_cover_memo_highlight(deck: dict[str, Any], total_slides: int) -> tuple[int, int, str]:
    W, H = 1080, 1440
    variant = str(deck.get("palette") or "red_yellow").strip()
    headline = str(deck.get("cover_headline") or "27年重庆升学\n避坑实操清单").strip()
    subline = str(deck.get("cover_subline") or "").strip()
    kicker = str(deck.get("cover_kicker") or "27级重庆家长必看").strip()
    hl_words = deck.get("highlight_words") or []
    tags = [str(t).strip() for t in (deck.get("cover_tags") or []) if str(t).strip()][:3]

    lines = [ln.strip() for ln in headline.splitlines() if ln.strip()]
    total_chars = sum(len(ln) for ln in lines)
    hl_size = 104 if total_chars <= 18 else (92 if total_chars <= 24 else 80)
    headline_html = "<br/>".join(apply_highlights(ln, hl_words, "marker") for ln in lines)
    swipe_tip = f"共 {total_slides} 页清单 · 左滑继续看 →" if total_slides > 1 else "重庆升学实操笔记"

    if variant == "ink_mint":
        css = f"""
          .page {{
            background: #FAFCFB;
            background-image: linear-gradient(rgba(16,185,129,0.06) 1px, transparent 1px),
                              linear-gradient(90deg, rgba(16,185,129,0.06) 1px, transparent 1px);
            background-size: 44px 44px;
            padding: 72px 68px 60px 68px;
            justify-content: space-between;
          }}
          .kicker {{
            display: inline-flex;
            align-items: center;
            gap: 12px;
            font-size: 34px;
            font-weight: 800;
            color: #065F46;
            background: #D1FAE5;
            padding: 12px 28px;
            border-radius: 16px;
            align-self: flex-start;
          }}
          .hero {{
            flex: 1;
            display: flex;
            flex-direction: column;
            justify-content: center;
            padding: 20px 0;
          }}
          .headline {{
            font-size: {hl_size}px;
            font-weight: 900;
            color: #18181B;
            line-height: 1.36;
            letter-spacing: -0.5px;
          }}
          .headline mark.marker {{
            background: linear-gradient(180deg, transparent 36%, #86EFAC 36%, #86EFAC 92%, transparent 92%);
            color: #111827;
            padding: 0 8px;
            border-radius: 6px;
          }}
          .subline {{
            margin-top: 40px;
            font-size: 40px;
            font-weight: 700;
            color: #374151;
            line-height: 1.48;
            border-left: 8px solid #10B981;
            padding-left: 24px;
          }}
          .bottom-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-top: 2px dashed #CBD5E1;
            padding-top: 28px;
          }}
          .tag-row {{ display: flex; gap: 14px; flex-wrap: wrap; }}
          .tag {{
            background: #FFFFFF;
            border: 2px solid #A7F3D0;
            color: #047857;
            font-size: 26px;
            font-weight: 700;
            padding: 8px 20px;
            border-radius: 12px;
          }}
          .swipe {{
            font-size: 28px;
            font-weight: 800;
            color: #065F46;
            white-space: nowrap;
          }}
        """
        body = f"""
          <div class="kicker">📌 {esc(kicker)}</div>
          <div class="hero">
            <div class="headline">{headline_html}</div>
            {f'<div class="subline">{esc(subline)}</div>' if subline else ''}
          </div>
          <div class="bottom-row">
            <div class="tag-row">{''.join(f'<span class="tag">{esc(t)}</span>' for t in tags)}</div>
            <div class="swipe">{esc(swipe_tip)}</div>
          </div>
        """
    else:
        # red_yellow iPad Note style (benchmarked on 重庆初升高签约的三大天坑)
        css = f"""
          .page {{
            background: #FFFFFF;
            background-image: radial-gradient(#E5E7EB 1.6px, transparent 1.6px);
            background-size: 32px 32px;
          }}
          .note-topbar {{
            height: 82px;
            background: #EE4D55;
            padding: 0 38px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            color: rgba(255,255,255,0.92);
            font-size: 30px;
            font-weight: 700;
          }}
          .note-subbar {{
            height: 68px;
            background: #FFF9F9;
            border-bottom: 2px solid #F3E5E5;
            padding: 0 42px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            color: #9CA3AF;
            font-size: 26px;
            font-weight: 700;
          }}
          .note-body {{
            flex: 1;
            padding: 64px 68px 54px 68px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
          }}
          .kicker {{
            font-size: 32px;
            font-weight: 800;
            color: #B45309;
            background: #FEF3C7;
            padding: 10px 26px;
            border-radius: 12px;
            align-self: flex-start;
          }}
          .headline {{
            font-size: {hl_size}px;
            font-weight: 900;
            color: #DC2626;
            line-height: 1.34;
            letter-spacing: -0.5px;
          }}
          .headline mark.marker {{
            background: linear-gradient(180deg, transparent 22%, #FFE55C 22%, #FFE55C 90%, transparent 90%);
            color: #B91C1C;
            padding: 0 10px;
            border-radius: 8px;
          }}
          .subline {{
            margin-top: 32px;
            font-size: 40px;
            font-weight: 700;
            color: #374151;
            line-height: 1.48;
          }}
          .bottom-bar {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-top: 26px;
            border-top: 2px solid #F3F4F6;
          }}
          .tags {{ display: flex; gap: 14px; flex-wrap: wrap; }}
          .tag {{
            background: #FEF2F2;
            color: #B91C1C;
            font-size: 26px;
            font-weight: 700;
            padding: 10px 22px;
            border-radius: 12px;
          }}
          .swipe-pill {{
            background: #DC2626;
            color: #FFFFFF;
            font-size: 28px;
            font-weight: 800;
            padding: 12px 28px;
            border-radius: 999px;
            white-space: nowrap;
          }}
        """
        body = f"""
          <div class="note-topbar">
            <span>‹ &nbsp; 重庆升学备忘录</span>
            <span>{esc(kicker)}</span>
          </div>
          <div class="note-subbar">
            <span>Aa &nbsp;&nbsp; ☑ &nbsp;&nbsp; ✎ &nbsp;&nbsp; ⊞</span>
            <span>重点标黄 · 建议先看</span>
          </div>
          <div class="note-body">
            <div class="kicker">⚠️ {esc(kicker)}</div>
            <div>
              <div class="headline">{headline_html}</div>
              {f'<div class="subline">{esc(subline)}</div>' if subline else ''}
            </div>
            <div class="bottom-bar">
              <div class="tags">{''.join(f'<span class="tag">{esc(t)}</span>' for t in tags)}</div>
              <div class="swipe-pill">{esc(swipe_tip)}</div>
            </div>
          </div>
        """
    return W, H, _base_html(W, H, css, body)


def _render_cover_quote_question(deck: dict[str, Any], total_slides: int) -> tuple[int, int, str]:
    W, H = 1200, 1600
    variant = str(deck.get("palette") or "soft_lavender").strip()
    headline = str(deck.get("cover_headline") or "27年重庆升学，你最纠结哪一步？").strip()
    subline = str(deck.get("cover_subline") or "").strip()
    kicker = str(deck.get("cover_kicker") or "27级重庆家长实话").strip()
    hl_words = deck.get("highlight_words") or []

    clean_len = len(headline.replace("\n", ""))
    hl_size = 94 if clean_len <= 18 else (84 if clean_len <= 28 else 74)
    headline_html = "<br/>".join(apply_highlights(ln, hl_words, "qhl") for ln in headline.splitlines() if ln.strip())
    swipe_tip = f"左滑看过来人 3 个参考视角 ({total_slides}图)" if total_slides > 1 else ""

    if variant == "mint_note_card":
        css = f"""
          .page {{
            background: linear-gradient(160deg, #22C58B 0%, #15A572 100%);
            padding: 58px 54px;
            justify-content: center;
            align-items: center;
          }}
          .card {{
            width: 100%;
            height: 100%;
            background: #FFFFFF;
            border-radius: 40px;
            box-shadow: 0 24px 60px rgba(6, 78, 59, 0.22);
            padding: 56px 68px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
          }}
          .card-head {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            color: #10B981;
            font-size: 30px;
            font-weight: 800;
            border-bottom: 2px solid #ECFDF5;
            padding-bottom: 24px;
          }}
          .hero {{
            flex: 1;
            display: flex;
            flex-direction: column;
            justify-content: center;
          }}
          .pill {{
            display: inline-block;
            align-self: flex-start;
            background: #ECFDF5;
            color: #047857;
            font-size: 32px;
            font-weight: 800;
            padding: 10px 26px;
            border-radius: 14px;
            margin-bottom: 36px;
          }}
          .headline {{
            font-size: {hl_size}px;
            font-weight: 900;
            color: #18181B;
            line-height: 1.44;
          }}
          .headline mark.qhl {{
            background: linear-gradient(180deg, transparent 58%, #A7F3D0 58%, #A7F3D0 96%, transparent 96%);
            color: #064E3B;
            padding: 0 8px;
          }}
          .subline {{
            margin-top: 38px;
            font-size: 40px;
            font-weight: 600;
            color: #52525B;
            line-height: 1.5;
          }}
          .card-foot {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            color: #6B7280;
            font-size: 28px;
            font-weight: 700;
            border-top: 2px solid #F3F4F6;
            padding-top: 24px;
          }}
        """
        body = f"""
          <div class="card">
            <div class="card-head">
              <span>• • •</span>
              <span>{esc(kicker)}</span>
            </div>
            <div class="hero">
              <span class="pill">💬 真实讨论</span>
              <div class="headline">{headline_html}</div>
              {f'<div class="subline">{esc(subline)}</div>' if subline else ''}
            </div>
            <div class="card-foot">
              <span>重庆升学笔记</span>
              <span>{esc(swipe_tip or '聊聊你的真实看法')}</span>
            </div>
          </div>
        """
    else:
        if variant == "butter_cream":
            bg, quote_c, hl_c, text_c, foot_c = "#FBF8EE", "#E6DEC3", "#9CE4B6", "#272720", "#8B846F"
        else:
            bg, quote_c, hl_c, text_c, foot_c = "#EDE9FB", "#D2C8F0", "#FFBF5E", "#23232B", "#797196"
        css = f"""
          .page {{
            background: {bg};
            padding: 96px 96px 86px 96px;
            justify-content: space-between;
          }}
          .quote-mark {{
            font-size: 220px;
            line-height: 0.72;
            font-weight: 900;
            color: {quote_c};
            font-family: Georgia, serif;
            user-select: none;
          }}
          .hero {{
            flex: 1;
            display: flex;
            flex-direction: column;
            justify-content: center;
            padding: 16px 0 40px 0;
          }}
          .headline {{
            font-size: {hl_size}px;
            font-weight: 800;
            color: {text_c};
            line-height: 1.5;
            letter-spacing: 0.5px;
          }}
          .headline mark.qhl {{
            background: linear-gradient(180deg, transparent 58%, {hl_c} 58%, {hl_c} 95%, transparent 95%);
            color: {text_c};
            padding: 0 3px;
          }}
          .subline {{
            margin-top: 46px;
            font-size: 40px;
            font-weight: 600;
            color: {foot_c};
            line-height: 1.55;
          }}
          .foot {{
            display: flex;
            justify-content: space-between;
            align-items: center;
          }}
          .foot-tag {{
            font-size: 30px;
            font-weight: 700;
            color: {foot_c};
          }}
          .foot-bar {{
            width: 84px;
            height: 12px;
            border-radius: 99px;
            background: {quote_c};
          }}
        """
        body = f"""
          <div class="quote-mark">“</div>
          <div class="hero">
            <div class="headline">{headline_html}</div>
            {f'<div class="subline">{esc(subline)}</div>' if subline else ''}
          </div>
          <div class="foot">
            <span class="foot-tag">{esc(swipe_tip or kicker)}</span>
            <span class="foot-bar"></span>
          </div>
        """
    return W, H, _base_html(W, H, css, body)


def _render_cover_editorial_dark_split(
    deck: dict[str, Any], total_slides: int, backdrop_path: Path | None
) -> tuple[int, int, str]:
    W, H = 1080, 1440
    headline = str(deck.get("cover_headline") or "27年重庆高中梯队\n到底怎么看？").strip()
    summary = str(deck.get("cover_summary") or deck.get("cover_subline") or "不吹不黑，把重庆直属校与区重点的升学逻辑一次说清。").strip()
    kicker = str(deck.get("cover_kicker") or "重庆升学深度拆解").strip()
    hl_words = deck.get("highlight_words") or []

    lines = [ln.strip() for ln in headline.splitlines() if ln.strip()]
    max_line = max((len(ln) for ln in lines), default=10)
    hl_size = 86 if max_line <= 11 else (76 if max_line <= 15 else 68)
    headline_html = "<br/>".join(apply_highlights(ln, hl_words, "gold") for ln in lines)
    swipe_tip = f"共 {total_slides} 图 · 左滑看明细 →" if total_slides > 1 else ""

    bg_style = (
        f"background-image: url('{image_to_data_uri(backdrop_path)}'); background-size: cover; background-position: center;"
        if backdrop_path and backdrop_path.exists()
        else "background: linear-gradient(135deg, #22352C 0%, #3E594B 55%, #1E2924 100%);"
    )
    css = f"""
      .page {{ background: #101214; }}
      .top-photo {{
        height: 590px;
        position: relative;
        {bg_style}
      }}
      .top-photo::after {{
        content: "";
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg, rgba(16,18,20,0.18) 0%, rgba(16,18,20,0.45) 65%, #101214 100%);
      }}
      .kicker-float {{
        position: absolute;
        top: 44px;
        left: 56px;
        z-index: 2;
        background: rgba(16, 18, 20, 0.72);
        border: 1.5px solid rgba(255, 255, 255, 0.28);
        color: #F4F4F5;
        font-size: 28px;
        font-weight: 700;
        padding: 10px 24px;
        border-radius: 999px;
      }}
      .bottom-panel {{
        flex: 1;
        padding: 28px 64px 58px 64px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
      }}
      .headline {{
        font-size: {hl_size}px;
        font-weight: 900;
        color: #FFFFFF;
        line-height: 1.3;
        letter-spacing: 0.5px;
      }}
      .headline mark.gold {{
        background: transparent;
        color: #FBBF24;
      }}
      .summary-box {{
        margin-top: 44px;
        border-left: 7px solid #FFFFFF;
        padding-left: 28px;
        font-size: 36px;
        font-weight: 500;
        color: #D4D4D8;
        line-height: 1.62;
      }}
      .foot-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-top: 1px solid rgba(255,255,255,0.14);
        padding-top: 26px;
        color: #A1A1AA;
        font-size: 26px;
        font-weight: 600;
      }}
    """
    body = f"""
      <div class="top-photo">
        <div class="kicker-float">{esc(kicker)}</div>
      </div>
      <div class="bottom-panel">
        <div>
          <div class="headline">{headline_html}</div>
          <div class="summary-box">{esc(summary)}</div>
        </div>
        <div class="foot-row">
          <span>27级重庆家长参考</span>
          <span>{esc(swipe_tip)}</span>
        </div>
      </div>
    """
    return W, H, _base_html(W, H, css, body)


def _render_cover_doodle_hook(deck: dict[str, Any], total_slides: int) -> tuple[int, int, str]:
    """Minimalist ultra-magnetic Xiaohongshu cover: 12-18 char hand-lettered hook + organic marker highlight + cute hand-drawn doodle (v3.1)."""
    W, H = 1080, 1440
    variant = str(deck.get("palette") or "cream_sage").strip()
    headline = str(deck.get("cover_headline") or "重庆没三对口，\n走艺术比武是不是\n纯纯陪跑？").strip()
    hl_words = deck.get("highlight_words") or ["重庆"]
    doodle_path = resolve_doodle_path(str(deck.get("doodle") or ""))

    lines = [ln.strip() for ln in headline.splitlines() if ln.strip()]
    max_ln = max((len(x) for x in lines), default=8)
    hl_size = 114 if max_ln <= 7 else (102 if max_ln <= 8 else (92 if max_ln <= 10 else 80))
    hl_html = "<br/>".join(apply_highlights(ln, hl_words, "brush") for ln in lines)

    if variant == "warm_oat":
        bg, mark_c, ink, cue_c = "#FAF4E7", "#FAD374", "#27231E", "#9E9582"
    elif variant == "pale_mint":
        bg, mark_c, ink, cue_c = "#EFF7F2", "#9BE6C5", "#202A26", "#81968B"
    else:
        # cream_sage — exact breathable warm butter-sage paper aesthetic
        bg, mark_c, ink, cue_c = "#F5F6E8", "#F5DF5C", "#242421", "#939484"

    doodle_html = ""
    if doodle_path and doodle_path.exists():
        doodle_html = f'<img class="doodle-img" src="{image_to_data_uri(doodle_path)}" alt="" />'

    swipe_tip = f"共 {total_slides} 图 · 干货表在后面 →" if total_slides > 1 else ""
    font_css = _kuaile_font_face_css()
    css = f"""
      {font_css}
      .page {{
        background: {bg};
        padding: 132px 76px 52px 76px;
        justify-content: space-between;
        align-items: center;
      }}
      .headline-wrap {{
        width: 100%;
        max-width: 928px;
        text-align: left;
      }}
      .headline {{
        font-family: 'ZCOOL KuaiLe', 'Noto Sans SC', 'Microsoft YaHei', sans-serif;
        font-size: {hl_size}px;
        font-weight: 400;
        color: {ink};
        line-height: 1.4;
        letter-spacing: 2px;
        -webkit-text-stroke: 2.2px {ink};
        position: relative;
        z-index: 2;
      }}
      .headline mark.brush {{
        position: relative;
        display: inline;
        background: transparent;
        color: {ink};
        z-index: 1;
        padding: 0 2px;
      }}
      .headline mark.brush::before {{
        content: "";
        position: absolute;
        left: -12px;
        right: -10px;
        top: 6%;
        bottom: 4%;
        background: {mark_c};
        border-radius: 26px 14px 28px 16px;
        transform: rotate(-1.2deg);
        z-index: -1;
        box-shadow: 0 3px 0 rgba(0,0,0,0.025), inset 0 -6px 0 rgba(255,255,255,0.2);
      }}
      .doodle-stage {{
        flex: 1;
        width: 100%;
        display: flex;
        align-items: flex-end;
        justify-content: center;
        padding-top: 12px;
        padding-bottom: 18px;
      }}
      .doodle-img {{
        height: 615px;
        max-width: 820px;
        width: auto;
        object-fit: contain;
        mix-blend-mode: multiply;
        filter: contrast(1.05);
      }}
      .foot-cue {{
        width: 100%;
        display: flex;
        justify-content: flex-end;
        font-size: 25px;
        font-weight: 700;
        color: {cue_c};
        letter-spacing: 0.5px;
      }}
    """
    body = f"""
      <div class="headline-wrap">
        <div class="headline">{hl_html}</div>
      </div>
      <div class="doodle-stage">
        {doodle_html}
      </div>
      <div class="foot-cue">{esc(swipe_tip)}</div>
    """
    return W, H, _base_html(W, H, css, body)


def _render_cover_school_matrix_sheet(deck: dict[str, Any], total_slides: int) -> tuple[int, int, str]:
    """Benchmarked on 280L/283C Chongqing Art Specialty school summary sheets — zero ad feel, pure utility."""
    W, H = 1080, 1440
    headline = str(deck.get("cover_headline") or "重庆市艺术特长生\n27级初升高报考汇总").strip()
    pill = str(deck.get("cover_pill") or "市直属 + 区重点 · 往年公开简章口径整理").strip()
    hl_words = deck.get("highlight_words") or ["艺术特长生", "美术特长生"]
    tbl = deck.get("cover_table") or {}
    headers = tbl.get("headers") or ["区域/层级", "参考学校", "往年测试科目", "文化参考口径"]
    rows = (tbl.get("rows") or [])[:9]
    footer = str(deck.get("cover_footer") or "注：依据往年各校公开简章整理，27级具体名额、科目与文化要求以当年市教委及各校官方简章为准。").strip()

    lines = [ln.strip() for ln in headline.splitlines() if ln.strip()]
    hl_html = "<br/>".join(apply_highlights(ln, hl_words, "red-box") for ln in lines)

    th_html = "<thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in headers) + "</tr></thead>"
    tr_html = []
    for r in rows:
        if not isinstance(r, list):
            continue
        tds = []
        for idx, c in enumerate(r):
            cls = ' class="c0"' if idx == 0 else (' class="c1"' if idx == 1 else "")
            tds.append(f"<td{cls}>{esc(c)}</td>")
        tr_html.append(f"<tr>{''.join(tds)}</tr>")

    row_count = max(1, len(tr_html))
    cell_font = 25 if row_count >= 8 else (27 if row_count >= 6 else 29)
    cell_pad = 18 if row_count >= 8 else (24 if row_count >= 6 else 28)
    swipe_tip = f"共 {total_slides} 页明细 · 左滑看分段策略 →" if total_slides > 1 else ""

    css = f"""
      .page {{
        background: #FFFFFF;
        padding: 46px 42px 34px 42px;
        justify-content: space-between;
      }}
      .top-title {{ text-align: center; }}
      .headline {{
        font-size: 70px;
        font-weight: 900;
        color: #111111;
        line-height: 1.28;
        letter-spacing: -0.5px;
      }}
      .headline mark.red-box {{
        background: #C81E1E;
        color: #FFFFFF;
        padding: 2px 18px;
        border-radius: 10px;
        margin: 0 4px;
      }}
      .sub-strip {{
        margin-top: 18px;
        display: inline-block;
        background: #B91C1C;
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 800;
        padding: 8px 32px;
        border-radius: 8px;
      }}
      .sheet-wrap {{
        margin-top: 24px;
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: center;
      }}
      table {{
        width: 100%;
        border-collapse: collapse;
        border: 2.5px solid #27272A;
      }}
      thead th {{
        background: #FDE8E8;
        color: #991B1B;
        font-size: 24px;
        font-weight: 900;
        padding: 15px 10px;
        border: 1.5px solid #52525B;
        text-align: center;
      }}
      tbody tr:nth-child(even) {{ background: #FAFAFA; }}
      tbody td {{
        font-size: {cell_font}px;
        font-weight: 600;
        color: #18181B;
        padding: {cell_pad}px 10px;
        border: 1.5px solid #71717A;
        line-height: 1.32;
        text-align: center;
      }}
      tbody td.c0 {{
        background: #FFF5F5;
        color: #991B1B;
        font-weight: 900;
        white-space: nowrap;
      }}
      tbody td.c1 {{ font-weight: 900; color: #111827; }}
      .foot-bar {{
        margin-top: 16px;
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        gap: 14px;
      }}
      .footnote {{
        font-size: 20px;
        color: #6B7280;
        font-weight: 500;
        line-height: 1.4;
        flex: 1;
      }}
      .swipe {{
        background: #18181B;
        color: #FFFFFF;
        font-size: 22px;
        font-weight: 800;
        padding: 9px 20px;
        border-radius: 8px;
        white-space: nowrap;
      }}
    """
    body = f"""
      <div class="top-title">
        <div class="headline">{hl_html}</div>
        <div class="sub-strip">{esc(pill)}</div>
      </div>
      <div class="sheet-wrap">
        <table>{th_html}<tbody>{''.join(tr_html)}</tbody></table>
      </div>
      <div class="foot-bar">
        <div class="footnote">*{esc(footer)}</div>
        {f'<div class="swipe">{esc(swipe_tip)}</div>' if swipe_tip else ''}
      </div>
    """
    return W, H, _base_html(W, H, css, body)


def _render_cover_photo_stroke_story(
    deck: dict[str, Any], total_slides: int, backdrop_path: Path | None
) -> tuple[int, int, str]:
    """Benchmarked on 78L/92C/339cmt real-parent story cover — candid Chongqing photo + heavy-outlined native app text."""
    W, H = 1080, 1440
    headline = str(deck.get("cover_headline") or "文化分500出头\n走重庆美术特长生\n到底值不值？").strip()
    subline = str(deck.get("cover_subline") or "").strip()
    hl_words = deck.get("highlight_words") or []
    lines = [ln.strip() for ln in headline.splitlines() if ln.strip()]
    max_ln = max((len(x) for x in lines), default=8)
    hl_size = 106 if max_ln <= 8 else (92 if max_ln <= 11 else 80)

    rendered_lines = []
    for i, ln in enumerate(lines):
        # Alternate crisp white and warm yellow like native Xiaohongshu story covers
        cls = "ln-yellow" if (i == 1 or any(w in ln for w in hl_words)) else "ln-white"
        rendered_lines.append(f'<div class="stroke-line {cls}">{esc(ln)}</div>')

    bg_style = (
        f"background-image: url('{image_to_data_uri(backdrop_path)}'); background-size: cover; background-position: center;"
        if backdrop_path and backdrop_path.exists()
        else "background: linear-gradient(160deg, #4B6B8A 0%, #7FA1BC 50%, #3E5469 100%);"
    )
    swipe_tip = f"过来人实话 · 左滑看 {total_slides} 图 →" if total_slides > 1 else ""
    css = f"""
      .page {{
        {bg_style}
        justify-content: center;
        align-items: center;
        padding: 72px 54px;
      }}
      .scrim {{
        position: absolute;
        inset: 0;
        background: radial-gradient(circle at 50% 48%, rgba(12,16,22,0.34) 0%, rgba(12,16,22,0.52) 100%);
      }}
      .center-stack {{
        position: relative;
        z-index: 2;
        text-align: center;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 20px;
        width: 100%;
      }}
      .stroke-line {{
        font-size: {hl_size}px;
        font-weight: 900;
        line-height: 1.24;
        letter-spacing: 1px;
        -webkit-text-stroke: 12px #141416;
        paint-order: stroke fill;
        text-shadow: 0 10px 26px rgba(0, 0, 0, 0.48);
      }}
      .ln-white {{ color: #FFFFFF; }}
      .ln-yellow {{ color: #FFE866; }}
      .sub-pill {{
        margin-top: 24px;
        background: rgba(20, 20, 22, 0.76);
        border: 2px solid rgba(255, 255, 255, 0.35);
        color: #F9FAFB;
        font-size: 34px;
        font-weight: 800;
        padding: 14px 34px;
        border-radius: 999px;
        max-width: 920px;
      }}
      .bottom-cue {{
        position: absolute;
        bottom: 44px;
        right: 48px;
        z-index: 2;
        background: rgba(20, 20, 22, 0.72);
        color: #FFFFFF;
        font-size: 26px;
        font-weight: 700;
        padding: 10px 24px;
        border-radius: 999px;
      }}
    """
    body = f"""
      <div class="scrim"></div>
      <div class="center-stack">
        {''.join(rendered_lines)}
        {f'<div class="sub-pill">{esc(subline)}</div>' if subline else ''}
      </div>
      {f'<div class="bottom-cue">{esc(swipe_tip)}</div>' if swipe_tip else ''}
    """
    return W, H, _base_html(W, H, css, body)


def _render_cover_contrarian_note(deck: dict[str, Any], total_slides: int) -> tuple[int, int, str]:
    """Benchmarked on native zero-ad-feel white/paper big-text cards with sky-blue/amber marker strokes (42-339 cmts)."""
    W, H = 1200, 1600
    variant = str(deck.get("palette") or "pure_white_blue").strip()
    headline = str(deck.get("cover_headline") or "说句大实话：\n重庆根本没有\n「轻松上岸」的美术特长生").strip()
    subline = str(deck.get("cover_subline") or "").strip()
    hl_words = deck.get("highlight_words") or ["根本没有"]

    lines = [ln.strip() for ln in headline.splitlines() if ln.strip()]
    max_ln = max((len(x) for x in lines), default=10)
    hl_size = 96 if max_ln <= 8 else (84 if max_ln <= 10 else (72 if max_ln <= 12 else 64))
    hl_html = "<br/>".join(apply_highlights(ln, hl_words, "stroke") for ln in lines)

    if variant == "warm_paper_amber":
        bg, mark_c, ink, sub_c = "#FCFAF4", "#FDE047", "#1C1917", "#57534E"
    else:
        bg, mark_c, ink, sub_c = "#FFFFFF", "#BAE6FD", "#111827", "#6B7280"

    swipe_tip = f"左滑看真实拆解（共{total_slides}图） →" if total_slides > 1 else ""
    css = f"""
      .page {{
        background: {bg};
        padding: 110px 76px 86px 76px;
        justify-content: space-between;
      }}
      .top-spacer {{ height: 24px; }}
      .hero {{
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: center;
      }}
      .headline {{
        font-size: {hl_size}px;
        font-weight: 900;
        color: {ink};
        line-height: 1.48;
        letter-spacing: -0.5px;
      }}
      .headline mark.stroke {{
        background: linear-gradient(180deg, transparent 42%, {mark_c} 42%, {mark_c} 94%, transparent 94%);
        color: {ink};
        padding: 0 6px;
        border-radius: 6px;
      }}
      .subline {{
        margin-top: 52px;
        font-size: 40px;
        font-weight: 700;
        color: {sub_c};
        line-height: 1.56;
      }}
      .foot {{
        display: flex;
        justify-content: flex-end;
        font-size: 28px;
        font-weight: 700;
        color: #9CA3AF;
      }}
    """
    body = f"""
      <div class="top-spacer"></div>
      <div class="hero">
        <div class="headline">{hl_html}</div>
        {f'<div class="subline">{esc(subline)}</div>' if subline else ''}
      </div>
      <div class="foot">{esc(swipe_tip)}</div>
    """
    return W, H, _base_html(W, H, css, body)


def _theme_tokens(archetype: str, palette: str = "") -> dict[str, str]:
    if archetype == "doodle_hook_cover":
        if palette == "pale_mint":
            return {"bg": "#F7FBF9", "border": "#0F766E", "accent": "#0F766E", "soft": "#ECFDF5", "soft_border": "#A7F3D0", "ink": "#1C2421"}
        if palette == "warm_oat":
            return {"bg": "#FCF9F2", "border": "#B45309", "accent": "#B45309", "soft": "#FEF3C7", "soft_border": "#FDE68A", "ink": "#27221C"}
        return {"bg": "#FAFAF2", "border": "#2E5A44", "accent": "#2E5A44", "soft": "#F3F7EC", "soft_border": "#D5DFC8", "ink": "#222620"}
    if archetype == "school_matrix_sheet":
        return {"bg": "#FFFFFF", "border": "#B91C1C", "accent": "#B91C1C", "soft": "#FFF5F5", "soft_border": "#FECACA", "ink": "#111827"}
    if archetype == "photo_stroke_story":
        return {"bg": "#FBFBF9", "border": "#1F2937", "accent": "#1F2937", "soft": "#F3F4F6", "soft_border": "#D1D5DB", "ink": "#111827"}
    if archetype == "contrarian_note_card":
        if palette == "warm_paper_amber":
            return {"bg": "#FCFAF4", "border": "#D97706", "accent": "#B45309", "soft": "#FEF3C7", "soft_border": "#FDE68A", "ink": "#1C1917"}
        return {"bg": "#FFFFFF", "border": "#0284C7", "accent": "#0369A1", "soft": "#F0F9FF", "soft_border": "#BAE6FD", "ink": "#111827"}
    if archetype == "red_frame_table":
        return {"bg": "#FFFFFF", "border": "#D92D20", "accent": "#D92D20", "soft": "#FFF5F5", "soft_border": "#F7C7C1", "ink": "#18181B"}
    if archetype == "warm_gradient_hook":
        return {"bg": "#FBF7EE", "border": "#C95B2B", "accent": "#A6331C", "soft": "#FFF9F2", "soft_border": "#EFCBB4", "ink": "#271F1B"}
    if archetype == "memo_highlight":
        if palette == "ink_mint":
            return {"bg": "#FAFCFB", "border": "#10B981", "accent": "#047857", "soft": "#ECFDF5", "soft_border": "#A7F3D0", "ink": "#111827"}
        return {"bg": "#FFFFFF", "border": "#EE4D55", "accent": "#DC2626", "soft": "#FFF9EB", "soft_border": "#FDE68A", "ink": "#18181B"}
    if archetype == "quote_question_card":
        if palette == "butter_cream":
            return {"bg": "#FBF8EE", "border": "#D6CEB2", "accent": "#2F6B48", "soft": "#FFFFFF", "soft_border": "#E5DEC5", "ink": "#26261E"}
        if palette == "mint_note_card":
            return {"bg": "#F4FBF8", "border": "#19B77B", "accent": "#047857", "soft": "#FFFFFF", "soft_border": "#A7F3D0", "ink": "#18181B"}
        return {"bg": "#F2EFFC", "border": "#8B7CE0", "accent": "#5B4BC4", "soft": "#FFFFFF", "soft_border": "#D8D0F5", "ink": "#23232B"}
    # editorial_dark_split
    return {"bg": "#F8F8F7", "border": "#18181B", "accent": "#18181B", "soft": "#FFFFFF", "soft_border": "#E4E4E7", "ink": "#18181B"}


def _render_inner_slide(
    slide: dict[str, Any],
    *,
    archetype: str,
    palette: str,
    page_num: int,
    total_slides: int,
) -> tuple[int, int, str]:
    W, H = (1200, 1600) if archetype in ("quote_question_card", "contrarian_note_card") else (1080, 1440)
    t = _theme_tokens(archetype, palette)
    layout = str(slide.get("layout") or "checklist").strip()
    kicker = str(slide.get("kicker") or f"第 {page_num} 页 · 关键拆解").strip()
    title = str(slide.get("title") or "核心要点").strip()
    subtitle = str(slide.get("subtitle") or "").strip()
    footer = str(slide.get("footer") or "具体细则以当年重庆市教委及各区官宣为准").strip()

    content_html = ""
    if layout == "table":
        headers = slide.get("headers") or []
        rows = (slide.get("rows") or [])[:7]
        th = "<thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in headers) + "</tr></thead>" if headers else ""
        trs = []
        for r in rows:
            if not isinstance(r, list):
                continue
            tds = "".join(f"<td>{esc(c)}</td>" for c in r)
            trs.append(f"<tr>{tds}</tr>")
        content_html = f'<div class="tbl-wrap"><table>{th}<tbody>{"".join(trs)}</tbody></table></div>'
    elif layout == "two_column":
        cols = (slide.get("columns") or [])[:2]
        cards = []
        for idx, col in enumerate(cols):
            if not isinstance(col, dict):
                continue
            ctitle = str(col.get("title") or f"方向 {idx + 1}")
            bullets = col.get("bullets") or []
            b_html = "".join(f"<li>{esc(b)}</li>" for b in bullets[:5])
            tone_cls = "col-a" if idx == 0 else "col-b"
            cards.append(f'<div class="col-card {tone_cls}"><div class="col-title">{esc(ctitle)}</div><ul>{b_html}</ul></div>')
        content_html = f'<div class="two-col-stack">{"".join(cards)}</div>'
    elif layout == "summary_cta":
        items = slide.get("items") or []
        bullets = []
        for idx, it in enumerate(items[:4], 1):
            if isinstance(it, dict):
                h_txt = str(it.get("heading", ""))
                d_txt = str(it.get("detail", ""))
                bullets.append(
                    f'<div class="sum-item"><span class="badge">✓</span><div><div class="sum-h">{esc(h_txt)}</div>'
                    f'{f"<div class=sum-d>{esc(d_txt)}</div>" if d_txt else ""}</div></div>'
                )
            else:
                bullets.append(f'<div class="sum-item"><span class="badge">✓</span><div class="sum-h">{esc(it)}</div></div>')
        question = str(slide.get("question") or "").strip()
        official = str(slide.get("official_note") or "").strip()
        q_html = f'<div class="question-box"><div class="q-label">💬 欢迎在下方聊聊</div><div class="q-text">{esc(question)}</div></div>' if question else ""
        o_html = f'<div class="official-box">📌 {esc(official)}</div>' if official else ""
        content_html = f'<div class="sum-list">{"".join(bullets)}</div>{o_html}{q_html}'
    else:
        # checklist (default)
        items = slide.get("items") or []
        cards = []
        for idx, it in enumerate(items[:4], 1):
            if isinstance(it, dict):
                h_txt = str(it.get("heading", ""))
                d_txt = str(it.get("detail", ""))
                tag = str(it.get("tag", ""))
            else:
                h_txt, d_txt, tag = str(it), "", ""
            cards.append(
                f'<div class="chk-card">'
                f'  <div class="chk-top"><span class="chk-num">{idx:02d}</span><span class="chk-h">{esc(h_txt)}</span>'
                f'  {f"<span class=chk-tag>{esc(tag)}</span>" if tag else ""}</div>'
                f'  {f"<div class=chk-d>{esc(d_txt)}</div>" if d_txt else ""}'
                f'</div>'
            )
        content_html = f'<div class="chk-list">{"".join(cards)}</div>'

    border_rule = f"border: 18px solid {t['border']};" if archetype == "red_frame_table" else f"border-top: 18px solid {t['border']};"
    css = f"""
      .page {{
        background: {t['bg']};
        {border_rule}
        padding: 52px 54px 42px 54px;
        justify-content: space-between;
      }}
      .hdr {{ border-bottom: 3px solid {t['soft_border']}; padding-bottom: 24px; }}
      .hdr-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }}
      .kicker {{
        background: {t['accent']};
        color: #FFFFFF;
        font-size: 26px;
        font-weight: 800;
        padding: 8px 22px;
        border-radius: 999px;
      }}
      .pg-ind {{ font-size: 28px; font-weight: 800; color: #71717A; }}
      .title {{ font-size: 56px; font-weight: 900; color: {t['ink']}; line-height: 1.24; }}
      .subtitle {{ margin-top: 12px; font-size: 30px; font-weight: 600; color: #52525B; line-height: 1.4; }}
      .main {{ flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 24px; padding: 26px 0; }}
      .chk-list {{ display: flex; flex-direction: column; gap: 22px; }}
      .chk-card {{
        background: #FFFFFF;
        border: 2.5px solid {t['soft_border']};
        border-radius: 22px;
        padding: 26px 28px;
        box-shadow: 0 6px 18px rgba(0,0,0,0.03);
      }}
      .chk-top {{ display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }}
      .chk-num {{
        background: {t['accent']};
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 900;
        padding: 6px 15px;
        border-radius: 12px;
      }}
      .chk-h {{ font-size: 36px; font-weight: 900; color: {t['ink']}; flex: 1; line-height: 1.3; }}
      .chk-tag {{
        background: {t['soft']};
        color: {t['accent']};
        font-size: 24px;
        font-weight: 800;
        padding: 6px 16px;
        border-radius: 10px;
      }}
      .chk-d {{ margin-top: 14px; font-size: 30px; font-weight: 500; color: #3F3F46; line-height: 1.54; }}
      .tbl-wrap {{
        background: #FFFFFF;
        border: 2.5px solid {t['soft_border']};
        border-radius: 24px;
        padding: 20px;
      }}
      table {{ width: 100%; border-collapse: separate; border-spacing: 0 15px; }}
      thead th {{
        background: {t['accent']};
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 800;
        padding: 20px 16px;
        text-align: left;
      }}
      thead th:first-child {{ border-radius: 12px 0 0 12px; }}
      thead th:last-child {{ border-radius: 0 12px 12px 0; }}
      tbody tr {{ background: {t['soft']}; }}
      tbody td {{
        font-size: 28px;
        font-weight: 600;
        color: #27272A;
        padding: 24px 16px;
        line-height: 1.44;
      }}
      tbody td:first-child {{
        font-weight: 900;
        color: {t['accent']};
        border-radius: 12px 0 0 12px;
        white-space: nowrap;
      }}
      tbody td:last-child {{ border-radius: 0 12px 12px 0; }}
      .two-col-stack {{ display: flex; flex-direction: column; gap: 28px; }}
      .col-card {{
        background: #FFFFFF;
        border-radius: 24px;
        padding: 30px 32px;
        border: 2.5px solid {t['soft_border']};
      }}
      .col-card.col-a {{ border-left: 14px solid {t['accent']}; }}
      .col-card.col-b {{ border-left: 14px solid #2563EB; }}
      .col-title {{ font-size: 38px; font-weight: 900; color: {t['ink']}; margin-bottom: 18px; }}
      .col-card ul {{ list-style: none; display: flex; flex-direction: column; gap: 14px; }}
      .col-card li {{ font-size: 30px; font-weight: 600; color: #3F3F46; line-height: 1.48; padding-left: 28px; position: relative; }}
      .col-card li::before {{ content: "▪"; position: absolute; left: 0; color: {t['accent']}; font-size: 28px; }}
      .col-card.col-b li::before {{ color: #2563EB; }}
      .sum-list {{ display: flex; flex-direction: column; gap: 20px; }}
      .sum-item {{
        display: flex;
        align-items: flex-start;
        gap: 18px;
        background: #FFFFFF;
        border: 2px solid {t['soft_border']};
        border-radius: 20px;
        padding: 22px 26px;
      }}
      .badge {{
        background: {t['accent']};
        color: #FFFFFF;
        font-size: 26px;
        font-weight: 900;
        width: 44px;
        height: 44px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        margin-top: 4px;
      }}
      .sum-h {{ font-size: 34px; font-weight: 800; color: {t['ink']}; line-height: 1.35; }}
      .sum-d {{ margin-top: 8px; font-size: 28px; font-weight: 500; color: #52525B; line-height: 1.48; }}
      .official-box {{
        background: {t['soft']};
        border: 2px dashed {t['soft_border']};
        border-radius: 16px;
        padding: 18px 24px;
        font-size: 26px;
        font-weight: 600;
        color: #52525B;
        line-height: 1.45;
      }}
      .question-box {{
        background: {t['accent']};
        color: #FFFFFF;
        border-radius: 24px;
        padding: 28px 32px;
      }}
      .q-label {{ font-size: 26px; font-weight: 800; opacity: 0.9; margin-bottom: 10px; }}
      .q-text {{ font-size: 36px; font-weight: 900; line-height: 1.42; }}
      .ftr {{
        border-top: 2px solid {t['soft_border']};
        padding-top: 18px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 24px;
        color: #71717A;
        font-weight: 600;
      }}
    """
    body = f"""
      <div class="hdr">
        <div class="hdr-top">
          <span class="kicker">{esc(kicker)}</span>
          <span class="pg-ind">{page_num} / {total_slides}</span>
        </div>
        <div class="title">{esc(title)}</div>
        {f'<div class="subtitle">{esc(subtitle)}</div>' if subtitle else ''}
      </div>
      <div class="main">
        {content_html}
      </div>
      <div class="ftr">
        <span>{esc(footer)}</span>
        <span>{'左滑继续 →' if page_num < total_slides else '欢迎聊聊你家情况'}</span>
      </div>
    """
    return W, H, _base_html(W, H, css, body)


def render_deck(
    deck: dict[str, Any],
    *,
    out_dir: Path,
    prefix: str,
    photo_path: Path | None = None,
    xhs_root: Path | None = None,
    img_format: str = "jpg",
) -> list[Path]:
    archetype = str(deck.get("archetype") or "red_frame_table").strip()
    if archetype not in ARCHETYPES:
        raise ValueError(f"Unsupported archetype '{archetype}'. Choose from: {', '.join(ARCHETYPES)}")

    # Compliance gate on ALL rendered text before producing images
    deck_errors = audit_deck_text(deck, xhs_root=xhs_root)
    if deck_errors:
        raise ValueError("卡片文字合规预检未通过: " + " | ".join(deck_errors))

    palette = str(deck.get("palette") or "").strip()
    slides = [s for s in (deck.get("slides") or []) if isinstance(s, dict)]
    total_slides = 1 + len(slides)

    # Build HTML pages
    pages: list[tuple[int, int, str]] = []
    if archetype == "doodle_hook_cover":
        pages.append(_render_cover_doodle_hook(deck, total_slides))
    elif archetype == "school_matrix_sheet":
        pages.append(_render_cover_school_matrix_sheet(deck, total_slides))
    elif archetype == "photo_stroke_story":
        pages.append(_render_cover_photo_stroke_story(deck, total_slides, photo_path))
    elif archetype == "contrarian_note_card":
        pages.append(_render_cover_contrarian_note(deck, total_slides))
    elif archetype == "red_frame_table":
        pages.append(_render_cover_red_frame_table(deck, total_slides))
    elif archetype == "warm_gradient_hook":
        pages.append(_render_cover_warm_gradient_hook(deck, total_slides))
    elif archetype == "memo_highlight":
        pages.append(_render_cover_memo_highlight(deck, total_slides))
    elif archetype == "quote_question_card":
        pages.append(_render_cover_quote_question(deck, total_slides))
    elif archetype == "editorial_dark_split":
        pages.append(_render_cover_editorial_dark_split(deck, total_slides, photo_path))

    for i, sl in enumerate(slides, start=2):
        pages.append(
            _render_inner_slide(
                sl,
                archetype=archetype,
                palette=palette,
                page_num=i,
                total_slides=total_slides,
            )
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    ext = "png" if img_format.lower() == "png" else "jpg"
    out_paths: list[Path] = []

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = None
        last_err: Exception | None = None
        for ch in ("msedge", "chrome", None):
            try:
                kw: dict[str, Any] = {"headless": True}
                if ch:
                    kw["channel"] = ch
                browser = p.chromium.launch(**kw)
                break
            except Exception as exc:
                last_err = exc
        if browser is None:
            raise RuntimeError(f"无法启动 Playwright Chromium/Edge 渲染卡片: {last_err}")

        try:
            for idx, (w, h, doc_html) in enumerate(pages, start=1):
                page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                page.set_content(doc_html, wait_until="load")
                out_file = out_dir / f"{prefix}_{idx:02d}.{ext}"
                if ext == "png":
                    page.screenshot(path=str(out_file), type="png")
                else:
                    page.screenshot(path=str(out_file), type="jpeg", quality=93)
                page.close()
                out_paths.append(out_file.resolve())
        finally:
            browser.close()

    return out_paths


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Render high-CTR Xiaohongshu cover & slide deck (xhs v3.1).")
    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--spec", type=Path, help="Deck JSON file")
    src_group.add_argument("--draft", type=Path, help="Full draft JSON containing a 'deck' object")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for rendered slide images")
    parser.add_argument("--prefix", default="slide", help="Filename prefix (produces <prefix>_01.jpg ...)")
    parser.add_argument("--photo", default="", help="Optional backdrop photo path for editorial_dark_split")
    parser.add_argument("--doodle", default="", help="Optional freshly generated doodle PNG path for doodle_hook_cover")
    parser.add_argument("--format", default="jpg", choices=["jpg", "png"])
    parser.add_argument("--xhs-root", type=Path, default=planner.DEFAULT_XHS_ROOT)
    args = parser.parse_args()

    raw_obj = json.loads((args.spec or args.draft).read_text(encoding="utf-8"))
    deck = raw_obj.get("deck") if args.draft else raw_obj
    if not isinstance(deck, dict):
        raise SystemExit("JSON 中缺少合法的 'deck' 对象")

    if args.doodle.strip():
        deck["doodle"] = args.doodle.strip()

    photo_path = resolve_backdrop_photo(args.photo or str(deck.get("backdrop_photo") or ""))
    paths = render_deck(
        deck,
        out_dir=args.out_dir,
        prefix=args.prefix,
        photo_path=photo_path,
        xhs_root=args.xhs_root,
        img_format=args.format,
    )
    print(json.dumps({"rendered": [str(p) for p in paths], "count": len(paths)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
