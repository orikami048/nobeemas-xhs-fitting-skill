#!/usr/bin/env python3
"""
Body-Sculpting Pro Advisor Skill Planner & Compliance Auditor (Pro Branch v1.1).

Upgrades in v1.1:
  - Removed all men's/suit ("西服/西装") topics -> 100% female high-frequency wearing scenarios
  - Added 5 randomized `writing_format` templates + rotating `anchor_focus` so consecutive posts
    never look like repetitive clones
  - Replaced rigid price numbers ("200-300 / 1000左右") with flexible budget guidance:
    "按自己的经济条件来，效果和价格没有绝对关系；条件一般几百块也能穿，条件好选更舒适亲肤的款"
  - Keeps 2 core styles (背夹款 vs 腰夹款), 6 professional dimensions, anti-fake-buyer guard,
    brand-free / medical-free / 100-score compliance, and 5D Codex visual prompt engine.

Subcommands:
  suggest : Draw fresh Pro dimension + randomized writing_format + anchor_focus + 5D visual prompt
  audit   : Validate Pro draft JSON (背夹/腰夹 + anti-fake-buyer + compliance + live XHS topics)
  record  : Record published Pro note metadata into history/published_log.jsonl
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

PRO_DIMENSIONS: dict[str, dict[str, Any]] = {
    "by_body_type": {
        "cn": "从体型角度专业选款（苹果/梨形/圆肩厚背/大胸副乳）",
        "strong_rec": "圆肩厚背/大胸副乳强推【背夹款】；苹果型/梨形腰腹突出强推【腰夹款】",
        "titles": [
            "体雕只分背夹款和腰夹款！按体型照着选",
            "苹果型vs梨形选体雕：背夹款还是腰夹款？",
            "大胸厚背选背夹，小肚子选腰夹！别买反",
        ],
        "tags": ["体雕", "体雕衣", "背夹", "腰夹", "梨形身材穿搭", "微胖穿搭"],
    },
    "by_fabric": {
        "cn": "从面料角度专业选款（亲肤不刺人/高弹透气/穿得久才有效）",
        "strong_rec": "背夹款重点看后背高弹透气网孔不闷汗；腰夹款重点看前腹亲肤不刺人、久坐不卷边",
        "titles": [
            "体雕衣穿得久才有效！怎么挑不刺人好面料",
            "为什么背夹款易闷、腰夹款易卷？全看面料",
            "选体雕别只看紧！面料刺皮肤穿两天必吃灰",
        ],
        "tags": ["体雕", "体雕衣", "背夹", "腰夹", "内衣分享", "显瘦内搭"],
    },
    "by_budget": {
        "cn": "从经济条件角度选款（丰俭由人：几百块也能穿，预算足选更舒适款）",
        "strong_rec": "效果和价格没有绝对关系！经济条件一般选几百块合身腰夹/背夹就能穿；预算宽裕可选更柔软亲肤、透气不刺人的高舒适款",
        "titles": [
            "体雕越贵越有效吗？按经济条件选款大实话",
            "预算几百块能买体雕吗？背夹腰夹理性指南",
            "选体雕别被溢价吓到！丰俭由人怎么挑才值",
        ],
        "tags": ["体雕", "体雕衣", "腰夹", "背夹", "内衣分享", "收腹内搭"],
    },
    "by_scene": {
        "cn": "从女性高频穿搭场景选款（旗袍/针织裙/真丝衬衫/礼服/聚餐）",
        "strong_rec": "穿旗袍/修身针织裙/真丝衬衫/礼服强推【背夹款】抚平背痕收副乳；聚餐吃席/休闲逛街强推【腰夹款】不顶胃",
        "titles": [
            "穿旗袍和修身裙怎么选体雕？强推背夹款",
            "针织衫显虎背熊腰？选对背夹款侧面薄一圈",
            "穿礼服vs日常聚餐，背夹款腰夹款怎么搭？",
        ],
        "tags": ["体雕", "体雕衣", "旗袍穿搭", "修身连衣裙", "背夹", "显瘦内搭"],
    },
    "by_occupation_sitting": {
        "cn": "从工作性质专业选款（久坐8小时上班族/伏案/开车）",
        "strong_rec": "久坐含胸驼背+穿通勤衬衫针织强推【背夹款】托背挺拔；久坐小肚子突出怕顶胃强推【腰夹款】",
        "titles": [
            "每天久坐8小时怎么选体雕？别穿顶胃款了",
            "久坐含胸+小肚子，上班族选背夹还是腰夹",
            "伏案久坐党体雕指南：不卷边不顶胃这么选",
        ],
        "tags": ["体雕", "体雕衣", "久坐", "职场穿搭", "腰夹", "背夹"],
    },
    "by_housewife": {
        "cn": "全职家庭主妇 / 居家带娃做家务怎么选体雕",
        "strong_rec": "居家抱娃做家务抬手弯腰多强推【腰夹款】零肩臂束缚；喂奶含胸圆肩/接送娃穿针织衫可搭【背夹款】",
        "titles": [
            "全职家庭主妇怎么选体雕？带娃强推这款",
            "在家带娃穿体雕怕勒胳膊？腰夹背夹怎么选",
            "全职妈妈选体雕避坑：不刺人穿得住才有效",
        ],
        "tags": ["体雕", "体雕衣", "全职妈妈", "宝妈穿搭", "产后穿搭", "腰夹"],
    },
}

WRITING_FORMATS: dict[str, str] = {
    "direct_verdict": "直给大白话段体（3个自然口语短段，绝不用 1️⃣2️⃣3️⃣ 序号列表）",
    "qa_myth_buster": "高频问答辟谣体（用 2 组「问：… / 答：…」直接拆解误区，利落清爽）",
    "two_column_decision": "对号入座分流体（分「👉 强推背夹款」「👉 强推腰夹款」两大块，一眼选对）",
    "advisor_notes": "顾问日常随笔体（像形体老师发一条真实工作观察，自然口语有温度）",
    "checklist_3tips": "精炼要点体（短平快 2-3 条干货，不机械套用固定三句话）",
}

ANCHOR_FOCUS_OPTIONS: dict[str, str] = {
    "comfort_only": "本篇重点讲【舒适度不刺人、穿得久才有效】（不必硬塞价位数字）",
    "service_only": "本篇重点讲【1对1 老师指导配码与穿戴，避免自己盲买拉长改变周期】（不必硬塞价位数字）",
    "budget_flexible": "本篇重点讲【按自己经济条件来，效果跟价格没绝对关系：几百块也能穿，条件好选更舒适亲肤的面料】",
    "comfort_and_service": "自然带出【舒适不刺人穿得久】+【1对1 老师指导少走弯路】",
    "comfort_and_budget": "自然带出【按经济条件选、效果不唯价格论】+【条件允许选更舒适不刺人的款】",
}

GARMENT_SPECS: dict[str, dict[str, str]] = {
    "champagne_3pc": {
        "ref": "resources/ref_realshot_champagne.jpg",
        "cn": "香槟米色蕾丝三件套（文胸+腰夹款+高腰平角裤）",
        "en": (
            "champagne-beige tailored 3-piece lace shaping innerwear set "
            "(supportive floral lace bodice with wide straps, structured smoothing "
            "center-lace waist cincher, and high-waist mid-thigh shaping shorts with delicate flat lace hems)"
        ),
    },
    "black_corset_3pc": {
        "ref": "resources/ref_garment_black_corset_3pc.jpg",
        "cn": "纯黑前排扣腰夹三件套（文胸+多排扣腰夹款+斜网纱平角裤）",
        "en": (
            "pure matte-black tailored 3-piece corset shaping innerwear set "
            "(scalloped black lace supportive bodice, structured front hook-and-eye "
            "multi-row waist cincher smoothly contouring the abdomen, and black high-waist "
            "mid-thigh shaping shorts with sheer diagonal mesh thigh panels and scalloped lace hems)"
        ),
    },
    "black_teal_bodysuit": {
        "ref": "resources/ref_garment_black_teal.jpg",
        "cn": "黑色蓝绿刺绣背夹连体款（高背收副乳+一体收腰+大腿网纱防卷边）",
        "en": (
            "black tailored high-back one-piece shaping innerwear bodysuit "
            "(matte black high-elastic fabric, intricate vertical teal-blue and silver-grey "
            "floral lace embroidery running down the center front bodice, smooth waist contouring, "
            "and mid-thigh shorts with sheer black mesh side panels and flat scalloped lace leg hems)"
        ),
    },
    "black_teal_flatlay_set": {
        "ref": "resources/ref_detail_black_teal_flatlay.jpg",
        "cn": "黑色蓝绿刺绣分体套装（细腻蓝绿提花蕾丝+高弹透气网孔）",
        "en": (
            "black tailored 2-piece shaping innerwear set featuring rich teal-blue and silver "
            "botanical lace embroidery across the cups and central smoothing waist panel, paired with "
            "matching black high-waist mid-thigh shaping shorts with breathable elastic mesh"
        ),
    },
}

MODEL_SPECS: dict[str, dict[str, str]] = {
    "postpartum_mom_32": {
        "cn": "32岁全职宝妈真实体型中国女性（162cm/57kg，松散低马尾，自然日常肤感）",
        "en": (
            "a 32-year-old Chinese postpartum mother with a realistic everyday slightly curvy figure "
            "(162cm, 57kg, soft natural shoulders and arms, loose low ponytail), natural everyday skin texture"
        ),
    },
    "office_lady_29": {
        "cn": "29岁职场轻熟中国女性（166cm/53kg，锁骨发，干练修长日常身形）",
        "en": (
            "a 29-year-old Chinese office woman with a realistic slender-but-normal everyday figure "
            "(166cm, 53kg, shoulder-length dark brown hair), authentic natural skin tone"
        ),
    },
    "curvy_busty_35": {
        "cn": "35岁丰满大胸梨形身材中国女性（160cm/59kg，真实丰满曲线，盘发）",
        "en": (
            "a 35-year-old Chinese woman with a realistic curvy full-bust pear-shaped figure "
            "(160cm, 59kg, natural fuller bust and hips neatly contoured by the innerwear, hair pinned up casually)"
        ),
    },
    "petite_chic_27": {
        "cn": "27岁娇小微肉中国女性（157cm/49kg，直发，小基数凸显腰臀比例）",
        "en": (
            "a 27-year-old petite Chinese woman (157cm, 49kg, straight black hair resting over one shoulder) "
            "showing clean waist-to-hip proportion"
        ),
    },
    "elegant_mature_38": {
        "cn": "38岁精致轻熟女性（165cm/55kg，优雅低丸子头+极简细锁骨链，肩背挺拔）",
        "en": (
            "a graceful 38-year-old Chinese woman (165cm, 55kg, neat low bun, thin minimalist gold chain "
            "around her collarbone, upright poised posture)"
        ),
    },
    "bridal_prep_28": {
        "cn": "28岁轻熟女生（164cm/52kg，温柔半扎长发，清透自然肤色）",
        "en": (
            "a 28-year-old Chinese woman (164cm, 52kg, soft half-up dark hair, natural warm skin tone)"
        ),
    },
}

SCENE_SPECS: dict[str, dict[str, str]] = {
    "bedroom_mirror_selfie": {
        "cn": "现代暖色卧室落地全身镜前（背景见米白床品、浅原木地板与纱帘）",
        "en": (
            "inside a lived-in modern Chinese bedroom in front of a tall wooden full-length mirror, "
            "neatly made cream bedding, light oak wood floor, and soft sheer white window curtains in the background"
        ),
    },
    "walkin_closet_wood": {
        "cn": "奶白/浅胡桃木衣帽间衣柜门前（侧旁微露挂着针织连衣裙与真丝衬衫的衣架）",
        "en": (
            "in an everyday home walk-in closet beside matte cream wardrobe doors and a glimpse of "
            "hanging silk blouses and knit dresses on wooden hangers"
        ),
    },
    "sunny_balcony_curtain": {
        "cn": "明亮客厅/卧室白纱帘窗边（自然上午窗光透入，浅暖灰乳胶漆墙面）",
        "en": (
            "standing beside a bright home window with softly billowing white sheer curtains and a "
            "clean warm-grey matte painted wall"
        ),
    },
    "fitting_room_warm": {
        "cn": "居家温馨试衣角（浅杏色墙面 + 柔和暖白顶灯 + 藤编收纳篮/木椅一角）",
        "en": (
            "in a cozy home dressing corner against a soft beige plaster wall with a woven rattan basket "
            "and minimalist wooden chair edge subtly visible at the lower corner"
        ),
    },
    "bedside_morning_light": {
        "cn": "卧室床尾晨光斜射（浅米灰墙面 + 柔和自然窗影）",
        "en": (
            "near the foot of a cozy modern bedroom bed with diagonal morning sunlight casting soft "
            "window shadows across a calm light-greige wall"
        ),
    },
    "half_cardigan_living": {
        "cn": "明亮客厅穿衣镜旁，外披未系扣的米白薄针织开衫/宽松白衬衫半露腰封",
        "en": (
            "in a bright minimalist apartment living room beside a standing mirror, wearing a casually "
            "draped unbuttoned cream fine-knit cardigan or relaxed white cotton shirt over her shoulders "
            "leaving the structured waist cincher and sculpted midsection clearly visible"
        ),
    },
}

PHOTO_STYLE_SPECS: dict[str, dict[str, str]] = {
    "iphone_raw_daylight": {
        "cn": "iPhone 原相机自然窗光抓拍（真实肤质与面料网孔、清透中性白平衡、微颗粒）",
        "en": (
            "raw unedited iPhone 15 camera snapshot in soft natural window daylight, neutral true-to-life "
            "white balance, subtle realistic sensor grain, crisp visible lace and breathable mesh weave"
        ),
    },
    "warm_home_evening": {
        "cn": "傍晚居家暖黄室内顶灯氛围（自然生活暖调与真实阴影）",
        "en": (
            "authentic candid smartphone photo under warm everyday home ceiling lighting in the early "
            "evening, gentle cozy warm color cast, natural soft shadows, zero studio flash"
        ),
    },
    "mirror_casual_snapshot": {
        "cn": "落地镜日常随手拍（略带镜面自然微反光与生活环境纵深）",
        "en": (
            "casual handheld mirror selfie taken on a smartphone, faint authentic mirror depth and "
            "everyday room ambiance, slightly imperfect spontaneous composition, zero commercial polish"
        ),
    },
    "soft_overcast_pastel": {
        "cn": "阴天柔和散射自然光（低对比温柔奶油质感，蕾丝刺绣与缝线极其清晰）",
        "en": (
            "soft diffused overcast window daylight, low-contrast gentle creamy indoor tones, ultra-clear "
            "tactile embroidery, seam lines, and natural skin texture"
        ),
    },
    "morning_sunbeam_crisp": {
        "cn": "上午斜射清晰日光（自然明暗层次，凸显收腰收腹立体曲线）",
        "en": (
            "crisp late-morning natural side sunlight from a home window, clean subtle contrast that "
            "highlights the sculpted waist indentation and flat tummy profile naturally"
        ),
    },
}

POSE_SPECS: dict[str, dict[str, str]] = {
    "mirror_phone_hide_face": {
        "cn": "手持素色手机遮脸对镜正面站立，另一手轻搭腰侧展示收腰线条",
        "en": (
            "holding a plain minimalist smartphone in front of her face to take a mirror selfie "
            "(face naturally obscured by the phone), other hand resting lightly on her sculpted waist"
        ),
    },
    "chin_down_pull_hem": {
        "cn": "齐下巴匿名正面站立，双手自然轻拉腰夹下摆整理，展示平整贴合不卷边",
        "en": (
            "cropped cleanly from the chin/lower lips down (anonymous, no full face), standing naturally "
            "facing forward while both hands gently smooth the bottom hem of the waist cincher"
        ),
    },
    "three_quarter_side_waist": {
        "cn": "齐下巴 3/4 半侧身站姿，直观展现平坦小腹、加宽侧比收副乳与薄背效果",
        "en": (
            "cropped cleanly below the chin (anonymous), modest 3/4 slight-side upright stance clearly "
            "showing the flattened tummy, smoothed underarm side panel, and slimmed upper back"
        ),
    },
    "relaxed_hand_on_hip": {
        "cn": "颈部以下自然正面微侧，单手轻叉腰展示 S 型腰臀差",
        "en": (
            "cropped cleanly from the chin down (anonymous), relaxed natural upright posture angled "
            "slightly with one hand casually resting on her hip to show smooth waist-to-hip shaping"
        ),
    },
    "angled_waist_check": {
        "cn": "齐下巴轻扭腰检查侧面平整度，手指轻抚腰侧面料",
        "en": (
            "cropped cleanly below the chin (anonymous), standing casually with a gentle slight torso "
            "turn as one hand lightly touches the side panel to check smoothness"
        ),
    },
}

OVERLAY_STYLES = ["clean", "clean", "sticker_tag", "bottom_ask", "xhs_outline"]

# --- Pro Branch v1.1 Redlines & Guards ---
BRAND_BANNED = ["璐比玛斯", "nobeemas"]
PHOTO_META_BANNED = ["无滤镜实拍", "素颜实拍", "无滤镜", "实拍"]
OFF_TARGET_BANNED = ["西服", "西装"]

FAKE_BUYER_REGEX = (
    r"已经报警|当场报警|刚从派出所|做完笔录|去美容院退钱|差点被美容院|差点在美容院刷|"
    r"前天去美容院|上个月被美容院|我买过|我之前买过|踩雷过四五条|买过五六件|"
    r"姐妹帮选|姐妹救命|在线听劝|换作你们会选|救命这简直是我本人|求推荐"
)

MEDICAL_EFFICACY_REGEX = (
    r"医疗|医用|医美|疗程|功能因子|燃脂|移脂|移动脂肪|锁脂|游离脂肪|脂肪|"
    r"掉了\s*\d+\s*斤|立瘦|丰胸|根治|包治|替代医院|治疗|通乳腺|推脂|拨筋"
)

OVERLAY_BANNED = [
    "医疗", "医用", "塑形衣", "塑性衣", "不到1000", "不到一千", "一千左右", "两三百",
    "终生免费换新", "终身免费换新", "终生换新", "免费上门", "源头厂",
    "璐比玛斯", "nobeemas", "无滤镜", "实拍", "西服", "西装",
]

GENERAL_BANNED = [
    "最强", "最好", "最高", "最顶", "最牛", "最有效", "最划算",
    "第一名", "顶级", "绝无仅有", "独一无二", "绝对", "完美", "彻底", "100%",
    "点赞", "收藏", "扣1", "扣 1", "评论区留", "评论区扣", "评论区打", "免费送", "免费领",
    "微信", "私信我", "加我", "加v", "vx", "企微", "手机号", "淘宝", "拼多多",
]

PRO_STYLE_BACK_REGEX = r"背夹款|背夹"
PRO_STYLE_WAIST_REGEX = r"腰夹款|腰夹"

# Flexible advisor value insights (at least 1 must appear naturally — no rigid boilerplate!)
INSIGHT_COMFORT_REGEX = r"舒适|舒服|不刺人|刺人|刺皮肤|亲肤|穿得久|穿的久|穿得住|穿不住|坚持"
INSIGHT_SERVICE_REGEX = r"1对1|一对一|老师指导|专业指导|量体指导|老师手把手|老师帮"
INSIGHT_BUDGET_REGEX = r"经济条件|预算|几百块|丰俭由人|价格"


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
    for cand in pool:
        if cand != (recent_used[-1] if recent_used else None):
            return cand
    return pool[0]


def build_dynamic_prompt(
    garment_key: str,
    model_key: str,
    scene_key: str,
    style_key: str,
    pose_key: str,
    overlay_style: str,
) -> str:
    g = GARMENT_SPECS[garment_key]
    m = MODEL_SPECS[model_key]
    sc = SCENE_SPECS[scene_key]
    st = PHOTO_STYLE_SPECS[style_key]
    po = POSE_SPECS[pose_key]

    margin_hint = (
        "clean uncluttered wall margin in the upper 16% of the frame"
        if overlay_style in ("xhs_outline", "sticker_tag")
        else (
            "clean lower 18% leg/background area for subtle bottom text"
            if overlay_style == "bottom_ask"
            else "balanced full-frame natural candid composition"
        )
    )
    return (
        f"Use the provided reference image ONLY for the exact garment construction and lace/mesh details, "
        f"completely replacing the original person, pose, lighting, and background (remove all existing text, "
        f"badges, or studio backdrop). "
        f"Raw, unedited, filter-free 3:4 vertical candid home try-on photograph of {m['en']}, "
        f"wearing the {g['en']}. "
        f"Pose & framing: {po['en']}, modest natural everyday fitting posture (non-suggestive). "
        f"Setting: {sc['en']}. "
        f"Photography & lighting style: {st['en']}. "
        f"Framing note: {margin_hint}. "
        f"CRITICAL NEGATIVES: NO text, NO brand name, NO logo, NO Chinese characters, NO English letters, "
        f"NO '1/5' or '3/3' badge, NO studio backdrop, NO airbrushed plastic AI skin, NO beauty filter, "
        f"NO white borders, NO phone UI bars, NO suggestive pose."
    )


def cmd_suggest(args: argparse.Namespace) -> None:
    ledger = load_jsonl_history()
    db_rows = load_xhs_db_history(args.xhs_root, limit=12)
    recent_ledger = ledger[-4:]

    dims = list(PRO_DIMENSIONS.keys())
    if args.dimension:
        if args.dimension not in PRO_DIMENSIONS:
            raise SystemExit(f"Unknown --dimension '{args.dimension}'. Valid: {', '.join(dims)}")
        dim = args.dimension
    else:
        dim = pick_fresh(dims, [x.get("pro_dimension", "") for x in recent_ledger])

    dim_spec = PRO_DIMENSIONS[dim]
    used_titles = [x.get("title", "") for x in ledger[-15:]] + [r["title"] for r in db_rows]
    title_pick = pick_fresh(dim_spec["titles"], used_titles)

    # Randomize writing format & anchor focus so posts NEVER look like clones!
    w_format = pick_fresh(list(WRITING_FORMATS.keys()), [x.get("writing_format", "") for x in recent_ledger[-3:]])
    if dim == "by_budget":
        a_focus = random.choice(["budget_flexible", "comfort_and_budget"])
    elif dim == "by_fabric":
        a_focus = random.choice(["comfort_only", "comfort_and_budget"])
    else:
        a_focus = pick_fresh(list(ANCHOR_FOCUS_OPTIONS.keys()), [x.get("anchor_focus", "") for x in recent_ledger[-3:]])

    garment = pick_fresh(list(GARMENT_SPECS.keys()), [x.get("garment_style", "") for x in recent_ledger])
    model = pick_fresh(list(MODEL_SPECS.keys()), [x.get("model_archetype", "") for x in recent_ledger])
    scene = pick_fresh(list(SCENE_SPECS.keys()), [x.get("realshot_scene", "") for x in recent_ledger])
    photo_style = pick_fresh(list(PHOTO_STYLE_SPECS.keys()), [x.get("photo_style", "") for x in recent_ledger])
    if scene == "bedroom_mirror_selfie" or photo_style == "mirror_casual_snapshot":
        pose = "mirror_phone_hide_face"
    else:
        non_mirror_poses = [p for p in POSE_SPECS.keys() if p != "mirror_phone_hide_face"]
        pose = pick_fresh(non_mirror_poses, [x.get("pose_angle", "") for x in recent_ledger])

    overlay = pick_fresh(OVERLAY_STYLES, [x.get("overlay_style", "") for x in recent_ledger[-2:]])
    ready_prompt = build_dynamic_prompt(garment, model, scene, photo_style, pose, overlay)

    rec = {
        "mode": "Pro Skill v1.1（女性体雕专业顾问 · 背夹款 vs 腰夹款 · 随机版式防重叠 · 弹性经济观）",
        "image_count": 1,
        "target_body_chars": "200-340 字（硬上限 400 字）",
        "recommended": {
            "pro_dimension": dim,
            "dimension_desc": dim_spec["cn"],
            "writing_format": w_format,
            "writing_format_desc": WRITING_FORMATS[w_format],
            "anchor_focus": a_focus,
            "anchor_focus_desc": ANCHOR_FOCUS_OPTIONS[a_focus],
            "strong_recommendation_logic": dim_spec["strong_rec"],
            "suggested_title": title_pick,
            "all_dimension_titles": dim_spec["titles"],
            "recommended_tags": dim_spec["tags"],
            "garment_style": garment,
            "garment_desc": GARMENT_SPECS[garment]["cn"],
            "reference_image": GARMENT_SPECS[garment]["ref"],
            "model_archetype": model,
            "model_desc": MODEL_SPECS[model]["cn"],
            "realshot_scene": scene,
            "scene_desc": SCENE_SPECS[scene]["cn"],
            "photo_style": photo_style,
            "photo_style_desc": PHOTO_STYLE_SPECS[photo_style]["cn"],
            "pose_angle": pose,
            "pose_desc": POSE_SPECS[pose]["cn"],
            "overlay_style": overlay,
        },
        "v11_variety_rules": {
            "two_styles": "体雕衣聚焦且仅推荐 2 大款式：背夹款 vs 腰夹款",
            "no_template_clones": "严格按本次抽中的 writing_format 与 anchor_focus 行文，不要每篇都套 1️⃣2️⃣3️⃣ 或复读固定价格模板",
            "flexible_budget": "谈到预算时强调：效果与价格无绝对关系，按自己经济条件来——条件一般买几百块也能穿，条件好可选更舒适亲肤的款",
            "female_only": "目标客户为女性，严禁出现西服/西装类目内容",
        },
        "ready_image_prompt": ready_prompt,
        "avoid_recent_titles": [r["title"] for r in db_rows[:6] if r.get("title")],
    }
    print(json.dumps(rec, ensure_ascii=False, indent=2))


def run_backend_compliance(title: str, body: str, xhs_root: Path) -> tuple[int, list[str]]:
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
    for w in GENERAL_BANNED:
        if w in combined:
            issues.append(f"[general_banned] 命中违规/极限/导流词 '{w}'")
            score = max(0, score - 25)

    if not used_backend:
        for pat, label in [
            (r"扣\s*[1-9一二两]|评论区\s*[扣留打]", "诱导互动"),
            (r"私信我|加\s*我|微\s*信|v\s*x|加\s*v", "站外导流"),
        ]:
            if re.search(pat, combined, re.IGNORECASE):
                issues.append(f"[standalone_rule] 命中 {label}")
                score = max(0, score - 25)

    return score, issues


def cmd_audit(args: argparse.Namespace) -> None:
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    title = str(draft.get("title", "")).strip()
    body = str(draft.get("body", "")).strip()
    topics = [str(t).strip().lstrip("#") for t in (draft.get("topics") or []) if str(t).strip()]
    location = str(draft.get("location", "")).strip()
    images = draft.get("images")
    image_prompt = str(draft.get("image_prompt", "")).strip()
    overlay_text = str(draft.get("overlay_text", "")).strip()

    wire_desc = body + "".join(f" #{t}[话题]# " for t in topics)
    score, comp_issues = run_backend_compliance(title, body, args.xhs_root)

    errors: list[str] = []
    warnings: list[str] = []

    if not title:
        errors.append("标题为空")
    elif len(title) > 20:
        errors.append(f"标题超长：{len(title)}/20 字")

    if len(body) > args.max_body_len:
        errors.append(f"正文过长：{len(body)}/{args.max_body_len} 字（Pro 建议 200–340 字）")
    elif len(body) < 110:
        warnings.append(f"正文偏短（{len(body)} 字），建议补充背夹款/腰夹款推荐理由")

    if len(wire_desc) > 1000:
        errors.append(f"正文+话题超长：{len(wire_desc)}/1000 字")

    if images is not None and isinstance(images, list) and len(images) != 1:
        errors.append(f"图片数量不符合规范：当前 {len(images)} 张，发文字笔记仅需 1 张单图")

    if not image_prompt:
        warnings.append("draft.json 未记录 5 维动态生图提示词 `image_prompt`，建议写入便于防重留档")

    if location:
        warnings.append(f"检测到 location='{location}'：面向全国自然流建议留空")

    main_text = title + "\n" + body
    all_text_lower = (main_text + "\n" + " ".join(topics) + "\n" + overlay_text).lower()

    for b in BRAND_BANNED:
        if b.lower() in all_text_lower:
            errors.append(f"全稿禁止提及品牌名称 '{b}'")

    for ot in OFF_TARGET_BANNED:
        if ot in (main_text + "\n" + " ".join(topics)):
            errors.append(f"目标客户为女性，已删除 '{ot}' 类目内容，请改为旗袍/针织裙/修身连衣裙/居家带娃等女性场景")

    for pm in PHOTO_META_BANNED:
        if pm in (main_text + "\n" + overlay_text):
            errors.append(f"主帖或图片叠字禁止出现生图描述词 '{pm}'")
            break

    fake_match = re.search(FAKE_BUYER_REGEX, main_text)
    if fake_match:
        errors.append(
            f"主帖命中「隐藏卖家/伪装消费者/虚构体验」高危词 '{fake_match.group(0)}'！请改为坦荡专业顾问视角"
        )

    med_match = re.search(MEDICAL_EFFICACY_REGEX, main_text + "\n" + " ".join(topics))
    if med_match:
        errors.append(f"主帖/话题命中医疗或功效红线词 '{med_match.group(0)}'")

    # Pro Style Focus check
    has_back = bool(re.search(PRO_STYLE_BACK_REGEX, main_text))
    has_waist = bool(re.search(PRO_STYLE_WAIST_REGEX, main_text))
    if not (has_back or has_waist):
        errors.append("Pro 选款笔记必须明确推荐或对比核心 2 大款式：「背夹款」与「腰夹款」")

    # Flexible advisor insight check: at least 1 insight (no rigid 3-anchor cookie-cutter!)
    insights_hit = {
        "comfort": bool(re.search(INSIGHT_COMFORT_REGEX, main_text)),
        "service": bool(re.search(INSIGHT_SERVICE_REGEX, main_text)),
        "budget": bool(re.search(INSIGHT_BUDGET_REGEX, main_text)),
    }
    if not any(insights_hit.values()):
        errors.append("正文缺少专业选品加分视角（请按本次抽签自然融入舒适度、1对1老师指导或弹性经济观中的 1–2 点）")

    if overlay_text:
        for ow in OVERLAY_BANNED:
            if ow.lower() in overlay_text.lower():
                errors.append(f"图片叠字 `overlay_text` 禁止出现硬广/医疗/价格词 '{ow}'")

    if score < 100 or comp_issues:
        errors.extend(comp_issues)

    db_rows = load_xhs_db_history(args.xhs_root, limit=15)
    for r in db_rows:
        t_sim = difflib.SequenceMatcher(None, title, r["title"]).ratio()
        b_sim = difflib.SequenceMatcher(None, body[:300], (r["body"] or "")[:300]).ratio()
        if t_sim >= 0.72:
            warnings.append(f"标题与历史任务#{r['job_id']}相似度过高 ({t_sim:.2f}): {r['title']}")
        if b_sim >= 0.65:
            warnings.append(f"正文与历史任务#{r['job_id']}相似度过高 ({b_sim:.2f})")

    topic_results: dict[str, Any] = {}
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
            os.chdir(old_cwd)
        except Exception as exc:
            warnings.append(f"实时话题校验跳过: {exc}")

    report = {
        "passed": len(errors) == 0,
        "title_len": len(title),
        "body_len": len(body),
        "max_body_len": args.max_body_len,
        "wire_desc_len": len(wire_desc),
        "compliance_score": score,
        "styles_covered": {"back_clip": has_back, "waist_clip": has_waist},
        "insights_hit": insights_hit,
        "errors": errors,
        "warnings": warnings,
        "topics_verified": topic_results if args.check_topics else "skipped",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["passed"]:
        sys.exit(1)


def cmd_record(args: argparse.Namespace) -> None:
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "scope": "Pro女性体雕专业顾问v1.1",
        "pro_dimension": args.pro_dimension,
        "writing_format": args.writing_format or "",
        "anchor_focus": args.anchor_focus or "",
        "garment_style": args.garment_style,
        "model_archetype": args.model_archetype,
        "realshot_scene": args.realshot_scene,
        "photo_style": args.photo_style,
        "pose_angle": args.pose_angle,
        "overlay_style": args.overlay_style,
        "title": args.title,
        "body_len": args.body_len,
        "note_id": args.note_id or "",
        "prompt_summary": args.prompt_summary or "",
    }
    with HISTORY_FILE.open("a", encoding="utf-8") as fp:
        fp.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print("RECORDED:", json.dumps(entry, ensure_ascii=False))


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Body-Sculpting Pro Advisor Skill v1.1 Planner & Auditor.")
    parser.add_argument("--xhs-root", type=Path, default=DEFAULT_XHS_ROOT, help="Path to local xhs-all-in-one repo")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sug = sub.add_parser("suggest", help="Suggest fresh Pro dimension + randomized writing_format + anchor_focus + 5D visual prompt")
    p_sug.add_argument("--dimension", type=str, default="", help="Optional dimension filter")
    p_sug.set_defaults(func=cmd_suggest)

    p_aud = sub.add_parser("audit", help="Audit Pro v1.1 draft JSON")
    p_aud.add_argument("--draft", type=Path, required=True, help="Path to draft JSON file")
    p_aud.add_argument("--max-body-len", type=int, default=400, help="Max pure body chars (default: 400)")
    p_aud.add_argument("--check-topics", action="store_true", help="Verify topics live against XHS Creator API")
    p_aud.set_defaults(func=cmd_audit)

    p_rec = sub.add_parser("record", help="Record published Pro note metadata")
    p_rec.add_argument("--pro-dimension", required=True)
    p_rec.add_argument("--writing-format", default="")
    p_rec.add_argument("--anchor-focus", default="")
    p_rec.add_argument("--garment-style", required=True)
    p_rec.add_argument("--model-archetype", default="")
    p_rec.add_argument("--realshot-scene", required=True)
    p_rec.add_argument("--photo-style", default="")
    p_rec.add_argument("--pose-angle", default="")
    p_rec.add_argument("--overlay-style", required=True)
    p_rec.add_argument("--title", required=True)
    p_rec.add_argument("--body-len", type=int, default=0)
    p_rec.add_argument("--note-id", default="")
    p_rec.add_argument("--prompt-summary", default="")
    p_rec.set_defaults(func=cmd_record)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
