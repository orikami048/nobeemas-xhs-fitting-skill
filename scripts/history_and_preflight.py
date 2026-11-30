#!/usr/bin/env python3
"""
Xiaohongshu Professional Advisor / KOS Guide Planner, 9-Category 139-Title Bank Loader,
5D Dynamic Visual Prompt Builder, Anti-Fake-Buyer & 3-Anchor Compliance Auditor (v5.0).

Why v5.0:
  Xiaohongshu strictly throttles vertical seller accounts that pretend to be buyers
  ("隐藏卖家身份 / 第一人称买家口吻 / 虚构美容院消费经历 / 前后对比营销故事 / 伪装求助").
  v5.0 shifts to a transparent, objective fitting-advisor / selection-guide perspective
  while systematically embedding the 3 core product/service/price anchors:
    1. Comfort anchor   : 衣服要穿得久才有效果；面料必须亲肤舒适、不刺人、不卷边才穿得住
    2. Service anchor   : 自己随便买没有详细的 1对1 老师指导，容易踩雷且改变周期拉长
    3. Price anchor     : 单件（文胸/腰夹/裤子）200-300元、三件套 1000左右性价比超高（避开“最”字）

Subcommands:
  suggest : Draw fresh topic category, inspiration from topic-bank.md, advisor angle,
            broad verified tags, and 5D visual prompt (`ready_image_prompt`)
  audit   : Enforce anti-fake-buyer guard + 3 mandatory anchors + brand-free +
            100-score compliance + single photo + comment Q&A + live XHS topics
  record  : Append published note metadata to history/published_log.jsonl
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
TOPIC_BANK_FILE = SKILL_ROOT / "references" / "topic-bank.md"
DEFAULT_XHS_ROOT = Path(r"D:\projects\xhs-all-in-one")

ADVISOR_ANGLES = [
    "guide_3pitfalls",      # 身材痛点 3 个选款误区干货拆解
    "price_tier_guide",     # 几十 vs 两三百/一千左右 vs 几千上万，3档价位客观选购指南
    "comfort_vs_effect",    # 为什么买回来总吃灰？舒适度不刺人+1对1指导决定穿戴周期
    "style_match_advisor",  # 顾问教你挑：连体 vs 三件套 / 单件文胸腰夹裤子按身形配码
]

CATEGORY_BROAD_TAGS: dict[str, list[str]] = {
    "salon_expose": ["内衣分享", "避雷", "显瘦内搭", "微胖穿搭", "收腹内搭", "梨形身材穿搭"],
    "bridal_urgent": ["备婚日记", "微胖新娘", "婚纱内搭", "伴娘服", "显瘦内搭", "梨形身材穿搭"],
    "postpartum_mom": ["产后穿搭", "产后妈妈", "微胖穿搭", "显瘦内搭", "小肚子", "收腹内搭"],
    "social_outfit": ["微胖穿搭", "梨形身材穿搭", "修身连衣裙", "旗袍穿搭", "显瘦内搭", "收腹内搭"],
    "pitfall_rant": ["避雷", "微胖穿搭", "显瘦内搭", "收腹内搭", "内衣分享", "梨形身材穿搭"],
    "arm_flab": ["拜拜肉", "微胖穿搭", "显瘦内搭", "大胸显瘦", "备婚日记", "修身连衣裙"],
    "side_bust": ["副乳", "大胸显瘦", "显瘦内搭", "内衣分享", "微胖穿搭", "婚纱内搭"],
    "mom_butt": ["妈妈臀", "扁平臀", "假胯宽", "梨形身材穿搭", "显瘦内搭", "微胖穿搭"],
    "thigh_belly": ["梨形身材穿搭", "小肚子", "假胯宽", "微胖穿搭", "显瘦内搭", "收腹内搭"],
}

GARMENT_SPECS: dict[str, dict[str, str]] = {
    "champagne_3pc": {
        "ref": "resources/ref_realshot_champagne.jpg",
        "cn": "香槟米色蕾丝量体三件套（文胸+腰夹+高腰平角裤）",
        "en": (
            "champagne-beige tailored 3-piece lace shaping innerwear set "
            "(supportive floral lace underwire bodice with wide straps, structured smoothing "
            "center-lace waist cincher, and high-waist mid-thigh shaping shorts with delicate flat lace hems)"
        ),
    },
    "black_corset_3pc": {
        "ref": "resources/ref_garment_black_corset_3pc.jpg",
        "cn": "纯黑前排扣束腰三件套（文胸+多排扣腰夹+斜网纱平角裤）",
        "en": (
            "pure matte-black tailored 3-piece corset shaping innerwear set "
            "(scalloped black lace supportive bodice, structured front hook-and-eye "
            "multi-row waist cincher smoothly contouring the abdomen, and black high-waist "
            "mid-thigh shaping shorts with sheer diagonal mesh thigh panels and scalloped lace hems)"
        ),
    },
    "black_teal_bodysuit": {
        "ref": "resources/ref_garment_black_teal.jpg",
        "cn": "黑色蓝绿花卉刺绣连体修身内搭（一体收腰+大腿网纱拼接防卷边）",
        "en": (
            "black tailored one-piece shaping innerwear bodysuit "
            "(matte black high-elastic fabric, intricate vertical teal-blue and silver-grey "
            "floral lace embroidery running down the center front bodice, smooth waist contouring, "
            "and mid-thigh shorts with sheer black mesh side panels and flat scalloped lace leg hems)"
        ),
    },
    "black_teal_flatlay_set": {
        "ref": "resources/ref_detail_black_teal_flatlay.jpg",
        "cn": "黑色蓝绿刺绣分体修身内搭套装（细腻蓝绿提花蕾丝+高弹透气网孔）",
        "en": (
            "black tailored 2-piece shaping innerwear set featuring rich teal-blue and silver "
            "botanical lace embroidery across the cups and central smoothing waist panel, paired with "
            "matching black high-waist mid-thigh shaping shorts with breathable elastic mesh"
        ),
    },
}

MODEL_SPECS: dict[str, dict[str, str]] = {
    "postpartum_mom_32": {
        "cn": "32岁产后微胖真实体型中国女性（162cm/57kg，松散低马尾，自然日常肤感）",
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
        "cn": "38岁精致轻熟宝妈（165cm/55kg，优雅低丸子头+极简细锁骨链，肩背挺拔）",
        "en": (
            "a graceful 38-year-old Chinese woman (165cm, 55kg, neat low bun, thin minimalist gold chain "
            "around her collarbone, upright poised posture)"
        ),
    },
    "bridal_prep_28": {
        "cn": "28岁备婚女生（164cm/52kg，温柔半扎长发，清透自然肤色）",
        "en": (
            "a 28-year-old Chinese bride-to-be (164cm, 52kg, soft half-up dark hair, natural warm skin tone)"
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
        "cn": "奶白/浅胡桃木衣帽间衣柜门前（侧旁微露挂着日常白衬衫与针织衫的衣架）",
        "en": (
            "in an everyday home walk-in closet beside matte cream wardrobe doors and a glimpse of "
            "hanging white shirts and knitwear on wooden hangers"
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
    "bathroom_tile_pull": {
        "cn": "普通中式家装哑光白/浅灰瓷砖墙前（一侧露出磨砂铝框门窗边缘）",
        "en": (
            "in an ordinary modern Chinese home bathroom/dressing area against matte off-white ceramic "
            "wall tiles with faint grout lines and the edge of a frosted aluminum glass door frame"
        ),
    },
    "bedside_morning_light": {
        "cn": "卧室床尾晨光斜射（浅米灰墙面 + 极简木框挂画边缘 + 柔和自然窗影）",
        "en": (
            "near the foot of a cozy modern bedroom bed with diagonal morning sunlight casting soft "
            "window shadows across a calm light-greige wall"
        ),
    },
    "half_cardigan_living": {
        "cn": "明亮现代客厅穿衣镜旁，外披一件未系扣的米白薄针织开衫/宽松白衬衫半露腰封",
        "en": (
            "in a bright minimalist apartment living room beside a standing mirror, wearing a casually "
            "draped unbuttoned cream fine-knit cardigan over her shoulders that leaves the structured "
            "innerwear waist cincher and sculpted midsection clearly visible"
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
        "cn": "傍晚居家暖黄室内顶灯氛围（自然生活暖调与真实阴影，极强真实生活感）",
        "en": (
            "authentic candid smartphone photo under warm everyday home ceiling lighting in the early "
            "evening, gentle cozy warm color cast, natural soft shadows, zero studio flash"
        ),
    },
    "mirror_casual_snapshot": {
        "cn": "落地镜日常随手拍（略带镜面自然微反光与生活环境纵深，毫无广告感）",
        "en": (
            "casual handheld mirror selfie taken on a smartphone, faint authentic mirror depth and "
            "everyday room ambiance, slightly imperfect spontaneous composition, zero commercial polish"
        ),
    },
    "soft_overcast_pastel": {
        "cn": "阴天柔和散射自然光（低对比温柔奶油质感，蕾丝刺绣与剪裁缝线极其清晰）",
        "en": (
            "soft diffused overcast window daylight, low-contrast gentle creamy indoor tones, ultra-clear "
            "tactile embroidery, seam lines, and natural skin texture"
        ),
    },
    "morning_sunbeam_crisp": {
        "cn": "上午斜射清晰日光（自然明暗层次，直观凸显收腰收腹立体曲线）",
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
        "cn": "齐下巴匿名正面站立，双手自然轻拉腰封下摆整理，展示平整贴合不卷边",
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
        "cn": "颈部以下自然正面微侧，单手轻叉腰、另一手自然垂放，大方展示 S 型腰臀差",
        "en": (
            "cropped cleanly from the chin down (anonymous), relaxed natural upright posture angled "
            "slightly with one hand casually resting on her hip to show smooth waist-to-hip shaping"
        ),
    },
    "angled_waist_check": {
        "cn": "齐下巴轻扭腰检查侧面平整度，手指轻抚腰侧面料，生活试穿感拉满",
        "en": (
            "cropped cleanly below the chin (anonymous), standing casually with a gentle slight torso "
            "turn as one hand lightly touches the side panel to check smoothness"
        ),
    },
}

OVERLAY_STYLES = ["clean", "clean", "sticker_tag", "bottom_ask", "xhs_outline"]

# --- v5.0 Redlines & Guards ---
BRAND_BANNED = ["璐比玛斯", "nobeemas"]
PHOTO_META_BANNED = ["无滤镜实拍", "素颜实拍", "无滤镜", "实拍"]

# Anti-Fake-Buyer / Anti-Hidden-Seller Guard (directly prevents Xiaohongshu moderation notice!)
FAKE_BUYER_REGEX = (
    r"已经报警|当场报警|刚从派出所|做完笔录|去美容院退钱|差点被美容院|差点在美容院刷|"
    r"前天去美容院|上个月被美容院|我买过|我之前买过|踩雷过四五条|买过五六件|"
    r"姐妹帮选|姐妹救命|在线听劝|换作你们会选|救命这简直是我本人|求推荐"
)

# Medical & illegal efficacy redlines
MEDICAL_EFFICACY_REGEX = (
    r"医疗|医用|医美|疗程|功能因子|燃脂|移脂|移动脂肪|锁脂|游离脂肪|脂肪|"
    r"掉了\s*\d+\s*斤|立瘦|丰胸|根治|包治|替代医院|治疗|通乳腺|推脂|拨筋"
)

# Forbidden on image overlay text (no medical/product/price hard-sell words on photo!)
OVERLAY_BANNED = [
    "医疗", "医用", "塑形衣", "塑性衣", "不到1000", "不到一千", "一千左右", "两三百",
    "终生免费换新", "终身免费换新", "终生换新", "免费上门", "源头厂",
    "璐比玛斯", "nobeemas", "无滤镜", "实拍",
]

# General ad-law & diversion redlines (note: catches 最高/最好/最强 so "性价比最高" -> "性价比超高"!)
GENERAL_BANNED = [
    "最强", "最好", "最高", "最顶", "最牛", "最有效", "最划算",
    "第一名", "顶级", "绝无仅有", "独一无二", "绝对", "完美", "彻底", "100%",
    "点赞", "收藏", "扣1", "扣 1", "评论区留", "评论区扣", "评论区打", "免费送", "免费领",
    "微信", "私信我", "加我", "加v", "vx", "企微", "手机号", "淘宝", "拼多多",
]

# --- 3 Mandatory Product/Service/Price Anchors in v5.0 Main Post ---
ANCHOR_COMFORT_REGEX = r"舒适|舒服|不刺人|刺人|刺皮肤|亲肤|穿得久|穿的久|穿得住|穿不住|坚持"
ANCHOR_SERVICE_REGEX = r"1对1|一对一|老师指导|专业指导|量体指导|老师手把手|老师帮"
ANCHOR_PRICE_REGEX = r"200.{0,2}300|两三百|2-3百|23百|二三百|一千左右|1000左右|千元左右|不到1000|不到一千"

# Conversion info in comment_script.main_reply (transparent advisor Q&A)
COMMENT_FITTING_REGEX = r"免费上门|上门量|上门试"
COMMENT_LIFETIME_REGEX = r"终生免费换新|终身免费换新"


def load_topic_bank() -> dict[str, list[str]]:
    bank: dict[str, list[str]] = {}
    if not TOPIC_BANK_FILE.exists():
        return bank
    cur_cat: str | None = None
    for raw in TOPIC_BANK_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        m = re.match(r"^##\s+\[([a-z0-9_]+)\]", line)
        if m:
            cur_cat = m.group(1)
            bank.setdefault(cur_cat, [])
            continue
        if cur_cat and line.startswith("- "):
            title = line[2:].strip()
            if title:
                bank[cur_cat].append(title)
    return bank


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
    bank = load_topic_bank()
    ledger = load_jsonl_history()
    db_rows = load_xhs_db_history(args.xhs_root, limit=12)

    recent_ledger = ledger[-4:]
    categories = list(bank.keys()) or list(CATEGORY_BROAD_TAGS.keys())
    if args.category:
        if args.category not in bank:
            raise SystemExit(f"Unknown --category '{args.category}'. Valid: {', '.join(categories)}")
        cat = args.category
    else:
        cat = pick_fresh(categories, [x.get("topic_category", "") for x in recent_ledger])

    advisor_angle = pick_fresh(ADVISOR_ANGLES, [x.get("advisor_angle", "") for x in recent_ledger[-3:]])
    used_seeds = [x.get("seed_title", "") for x in ledger[-25:]] + [r["title"] for r in db_rows]
    seed_pool = bank.get(cat, [])
    seed_title = pick_fresh(seed_pool, used_seeds) if seed_pool else ""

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
        "mode": "v5.0 坦荡专业干货流（防隐藏卖家风控 + 舒适度/1对1老师指导/单件2-3百与三件套一千左右三大锚点）",
        "image_count": 1,
        "target_body_chars": "200-320 字（硬上限 380 字）",
        "topic_bank_total_titles": sum(len(v) for v in bank.values()),
        "recommended": {
            "topic_category": cat,
            "advisor_angle": advisor_angle,
            "seed_topic_inspiration": seed_title,
            "recommended_broad_tags": CATEGORY_BROAD_TAGS.get(cat, ["微胖穿搭", "显瘦内搭", "梨形身材穿搭", "收腹内搭"]),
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
        "v5_mandatory_anchors": {
            "1_comfort": "强调「衣服要穿得久才有效果」，必须舒适亲肤不刺人、不卷边，刺皮肤穿不住就白买了",
            "2_service": "强调「自己随便买没有详细的 1对1 老师指导，容易选错码且改变周期拉长」（影射找专业老师服务）",
            "3_price": "清晰给出客观价位锚点：单件（文胸/腰夹/裤子）200-300元、三件套 1000左右性价比超高（严禁写“最高”）",
            "anti_fake_buyer": "严禁伪装消费者写第一人称消费故事、虚构去美容院经历或伪装求助，必须站在坦荡专业选品/搭配顾问视角输出干货",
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
            issues.append(f"[general_banned] 命中违规/极限/导流词 '{w}'（如“性价比最高”请改为“性价比超高”）")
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
    comment_script = draft.get("comment_script") or {}
    reader_q = str(comment_script.get("reader_question") or comment_script.get("alt_question") or "").strip() if isinstance(comment_script, dict) else ""
    advisor_r = str(comment_script.get("advisor_reply") or comment_script.get("main_reply") or "").strip() if isinstance(comment_script, dict) else ""

    wire_desc = body + "".join(f" #{t}[话题]# " for t in topics)
    score, comp_issues = run_backend_compliance(title, body, args.xhs_root)

    errors: list[str] = []
    warnings: list[str] = []

    if not title:
        errors.append("标题为空")
    elif len(title) > 20:
        errors.append(f"标题超长：{len(title)}/20 字")

    if len(body) > args.max_body_len:
        errors.append(
            f"正文过长：{len(body)}/{args.max_body_len} 字（v5.0 坦荡干货流建议 200–320 字）"
        )
    elif len(body) < 110:
        warnings.append(f"正文偏短（{len(body)} 字），建议写透舒适度、1对1老师指导与价位锚点（目标 200–320 字）")

    if len(wire_desc) > 1000:
        errors.append(f"正文+话题超长：{len(wire_desc)}/1000 字")

    if images is not None and isinstance(images, list) and len(images) != 1:
        errors.append(f"图片数量不符合规范：当前 {len(images)} 张，发文字笔记仅需 1 张单图")

    if not image_prompt:
        warnings.append("draft.json 未记录 5 维动态生图提示词 `image_prompt`，建议写入便于防重留档")

    if location:
        warnings.append(f"检测到 location='{location}'：面向全国自然流建议留空")

    main_text = title + "\n" + body
    all_text_lower = (main_text + "\n" + " ".join(topics) + "\n" + overlay_text + "\n" + reader_q + "\n" + advisor_r).lower()

    # 1. Brand-free check
    for b in BRAND_BANNED:
        if b.lower() in all_text_lower:
            errors.append(f"全稿禁止提及品牌名称 '{b}'（已按去品牌化要求禁用）")

    # 2. Photo-meta banned check
    for pm in PHOTO_META_BANNED:
        if pm in (main_text + "\n" + overlay_text):
            errors.append(f"主帖或图片叠字禁止出现生图描述词 '{pm}'（“无滤镜实拍”仅用于生图提示词）")
            break

    # 3. Anti-Fake-Buyer / Anti-Hidden-Seller Guard (critical for Xiaohongshu moderation!)
    fake_match = re.search(FAKE_BUYER_REGEX, main_text)
    if fake_match:
        errors.append(
            f"主帖命中「隐藏卖家/伪装消费者/虚构体验」高危词 '{fake_match.group(0)}'！"
            "垂类号严禁装买家演故事或发求助，请改为坦荡专业选品干货视角"
        )

    # 4. Medical & efficacy banned check
    med_match = re.search(MEDICAL_EFFICACY_REGEX, main_text + "\n" + " ".join(topics))
    if med_match:
        errors.append(
            f"主帖/话题命中医疗或功效红线词 '{med_match.group(0)}'，请改用舒适度、版型承托与穿搭线条描述"
        )

    # 5. Mandatory 3 Core Product/Service/Price Anchors in Main Post
    if not re.search(ANCHOR_COMFORT_REGEX, main_text):
        errors.append("正文缺少【舒适度锚点】（需写明衣服要穿得久才有效果、亲肤舒适不刺人）")
    if not re.search(ANCHOR_SERVICE_REGEX, main_text):
        errors.append("正文缺少【1对1 老师服务锚点】（需写明自己随便买没有详细 1对1 老师指导、改变周期拉长）")
    if not re.search(ANCHOR_PRICE_REGEX, main_text):
        errors.append("正文缺少【价格区间锚点】（需写明单件文胸/腰夹/裤子 200-300 元、三件套 1000 左右性价比超高）")

    # 6. Image overlay guard
    if overlay_text:
        for ow in OVERLAY_BANNED:
            if ow.lower() in overlay_text.lower():
                errors.append(f"图片叠字 `overlay_text` 禁止出现硬广/医疗/价格词 '{ow}'（封面只放纯无字或纯身材痛点干货标题）")

    # 7. Transparent advisor Q&A comment script check
    if not reader_q or not advisor_r:
        errors.append("缺少评论区顾问答疑脚本 `comment_script`（需提供 `reader_question` 与 `advisor_reply`）")
    else:
        c_score, c_issues = run_backend_compliance("", reader_q + "\n" + advisor_r, args.xhs_root)
        if c_score < 100 or c_issues:
            errors.extend([f"[comment_script]{i}" for i in c_issues])
        if not re.search(COMMENT_FITTING_REGEX, advisor_r):
            errors.append("评论区顾问回复缺少「全国免费上门量体试穿」说明")
        if not re.search(COMMENT_LIFETIME_REGEX, advisor_r):
            errors.append("评论区顾问回复缺少「终生免费换新」说明")

    if score < 100 or comp_issues:
        errors.extend(comp_issues)

    # Dedup similarity check against recent DB posts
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
        "has_comment_script": bool(reader_q and advisor_r),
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
        "scope": "全国坦荡专业干货流",
        "topic_category": args.topic_category,
        "advisor_angle": args.advisor_angle or "",
        "seed_title": args.seed_title or "",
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
    parser = argparse.ArgumentParser(description="XHS v5.0 Professional Advisor Guide & 3-Anchor Compliance Planner.")
    parser.add_argument("--xhs-root", type=Path, default=DEFAULT_XHS_ROOT, help="Path to local xhs-all-in-one repo")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sug = sub.add_parser("suggest", help="Suggest fresh advisor angle + topic + 5D visual prompt")
    p_sug.add_argument("--category", type=str, default="", help="Optional category filter")
    p_sug.set_defaults(func=cmd_suggest)

    p_aud = sub.add_parser("audit", help="Audit v5.0 draft JSON (anti-fake-buyer + 3 anchors + compliance + live topics)")
    p_aud.add_argument("--draft", type=Path, required=True, help="Path to draft JSON file")
    p_aud.add_argument("--max-body-len", type=int, default=380, help="Max pure body chars (default: 380)")
    p_aud.add_argument("--check-topics", action="store_true", help="Verify topics live against XHS Creator API")
    p_aud.set_defaults(func=cmd_audit)

    p_rec = sub.add_parser("record", help="Record published note metadata (category + advisor angle + 5D visual dims)")
    p_rec.add_argument("--topic-category", required=True)
    p_rec.add_argument("--advisor-angle", default="")
    p_rec.add_argument("--seed-title", default="")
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
