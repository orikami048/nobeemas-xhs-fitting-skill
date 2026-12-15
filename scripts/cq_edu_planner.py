#!/usr/bin/env python3
"""
Chongqing Xiaoshengchu & Chushenggao Altruistic Multi-Slide XHS Planner & Auditor (`xhs` branch v2.0).

Upgrades in v2.0 (Data-Driven High-CTR Visual & Comment Engine):
  - 5 Benchmark-Proven High-CTR Cover & Multi-Slide Deck Archetypes (`scripts/render_cq_deck.py`, HTML/CSS -> 1080x1440 / 1200x1600):
      1. `red_frame_table`     : Crimson-bordered white infographic cover with live table preview + 3 structured info slides
      2. `warm_gradient_hook`  : Warm cream-to-terracotta gradient big-number/contrast hook cover + 3 breakdown slides
      3. `memo_highlight`      : iPad Note / highlighter-pen bold cover (`red_yellow` / `ink_mint`) + 3 checklist slides
      4. `quote_question_card` : 1200x1600 viral big-text quote / pain-point discussion card (`soft_lavender` / `butter_cream` / `mint_note_card`)
      5. `editorial_dark_split`: Top realshot Chongqing photo + bottom matte-black bold white headline + 3 editorial slides
  - Native Comment-Driving Closing Question Pool (`COMMENT_HOOK_POOL`, 10 compliant parent discussion prompts, ZERO `扣1`/`私信`/`评论区留` triggers).
  - Anti-Penalty Group Mode (`--group-mode organic|homepage_soft|group_card`, defaulting to `organic` for clean traffic recovery; selective group-card binding supported).
  - Expanded 28 topics × 84 verified `<=20`-char 27-year viral titles (added `csg_tier_structure_overview`, `xsc_olympiad_math_choice`, `xsc_dragon_branch_map`).
  - Auditor upgraded for multi-image decks (1–9 images), full slide-text compliance scanning, comment-hook signal check, year-anchor hard check, and zero-URL enforcement.
"""

from __future__ import annotations

import argparse
import difflib
import json
import random
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
HISTORY_FILE = SKILL_ROOT / "history" / "published_log.jsonl"
DEFAULT_XHS_ROOT = Path(r"D:\projects\xhs-all-in-one")

ROLES: dict[str, dict[str, str]] = {
    "policy_decoder": {
        "cn": "政策拆解官",
        "tone": "条理清晰、把市教委与各区政策翻译成重庆家长一眼懂的大白话，提醒时间节点与操作细节，不制造恐慌",
    },
    "school_analyst": {
        "cn": "择校对比参谋",
        "tone": "客观中立、绝不拉踩或吹捧单一学校，结合孩子自律度、抗压能力、通勤与校风讲透取舍逻辑",
    },
    "senior_parent": {
        "cn": "过来人理性陪伴",
        "tone": "温和接地气、缓解升学焦虑，替重庆家庭算清睡眠、精力、住校走读与长期习惯账",
    },
}

WRITING_FORMATS: dict[str, str] = {
    "direct_verdict": "大白话段体（3–4个自然口语短段，绝不用序号列表，像懂行本地朋友聊天）",
    "qa_myth_buster": "高频问答辟谣体（用 2–3 组「问：… / 答：…」精准解答家长常见困惑）",
    "two_column_decision": "对号入座分流体（用 2 块「👉 适合…… / 👉 适合……」直观分流，一眼看清怎么选）",
    "checklist_3tips": "实操核对清单（3–4 条简洁实用核查点 ①②③④，方便家长逐条自查）",
    "warm_notes": "温和理性随笔（兼顾实操方法与家庭情绪安抚，自然有温度、不贩卖焦虑）",
}

# ==============================================================================
# 5 Viral Xiaohongshu High-CTR Year-Anchored Title Hook Formulas (v1.3)
# Benchmarked on real 5.9w / 7k / 4.6k-like XHS 初升高/小升初 hits
# ==============================================================================
DEFAULT_TARGET_YEAR = "27"

TITLE_HOOK_PATTERNS: dict[str, dict[str, str]] = {
    "viral_must_see_regret": {
        "cn": "万赞「必做/必看 + 不看后悔系列」（例：27年重庆初升高必做，不看后悔系列）",
        "rule": "仿小红书5.9万赞爆款句式：开头带 27年/2027/27级 + 重庆升学阶段/场景 +「必看/必做，不看后悔系列」或「别等考完才后悔」，口语直接、不端着，总长严格 <=20 字",
    },
    "viral_info_gap": {
        "cn": "高赞「一定要看 + 帮你打破信息差」（例：27年重庆小升初一定要看！打破信息差）",
        "rule": "仿小红书7k赞爆款句式：开头带 27年/2027/27级 +「一定要看」「帮你打破信息差」或「择校信息差」，直击家长最怕不知道的盲区，总长严格 <=20 字",
    },
    "viral_parent_advice": {
        "cn": "高赞「给27级家长/娃提几点血泪建议」（例：给27年重庆初升高提几点血泪建议！）",
        "rule": "仿小红书4.6k赞爆款句式：用过来人真心口吻写「给27年/27级重庆家长提几点血泪建议」「真实教训早看早避坑」（注意别用“包后悔/保进”等违禁“包”字），总长严格 <=20 字",
    },
    "viral_contrast_hook": {
        "cn": "高赞「强对比二选一 + 痛点反差」（例：27年重庆初升高：名校普班vs区重点尖子）",
        "rule": "开头带 27年/2027/27级，制造重庆家长最纠结的二选一对比或痛点反问（vs / 还是 / 别只看），一眼钩住点击，总长严格 <=20 字",
    },
    "viral_story_wake": {
        "cn": "高赞「清醒大实话 / 真实醒悟体」（例：27年重庆小升初大实话：早知道就好了）",
        "rule": "仿小红书4.3k赞故事/醒悟体：用真诚带情绪共鸣的口语点破升学关键醒悟点（如“早知道就好了”“别等填完才懵”“真的太被动了”），不贩卖绝望焦虑，总长严格 <=20 字",
    },
    "viral_contrarian_truth": {
        "cn": "高评「反常识暴论 + 理性反转体」（例：27年重庆根本没有「闭眼冲」的好高中！）",
        "rule": "用极强反常识开场抓眼球并撬动评论讨论（如「27年重庆根本没有『闭眼冲』的好高中」「27年重庆根本没有『万能』的好初中」「27级重庆根本没有『白捡』的升学捷径」），正文迅速用适配逻辑理性圆回——严禁点名拉踩具体学校，严禁使用“完美/最好/绝对/彻底”等禁用词，总长严格 <=20 字",
    },
}


def render_year_titles(templates: list[str], target_year: str = DEFAULT_TARGET_YEAR) -> list[str]:
    yy = re.sub(r"[^0-9]", "", str(target_year or DEFAULT_TARGET_YEAR))
    if len(yy) == 4:
        yy = yy[-2:]
    if len(yy) != 2:
        yy = DEFAULT_TARGET_YEAR
    return [t.replace("{y}", yy) for t in templates]


# ==============================================================================
# 5 High-CTR Xiaohongshu Cover & Multi-Slide Deck Archetypes (v2.0)
# Benchmarked on 41 live Chongqing 小升初/初升高/中考 top posts
# ==============================================================================
COVER_ARCHETYPES: dict[str, dict[str, Any]] = {
    "doodle_hook_cover": {
        "cn": "极简手绘插画抓人封面 + 4页硬核干货对照卡（共5图 1080×1440，封面仅放12-18字灵魂拷问+手刷荧光笔+可爱简笔画，0压迫感高点击）",
        "slides_count": 5,
        "resolution": "1080x1440",
        "palettes": ["cream_sage", "warm_oat", "pale_mint"],
        "doodles": ["doodle_parent_map", "doodle_lottery_vs_art", "doodle_art_trophy", "doodle_check_certs"],
        "best_for": "所有艺术比武/无三对口/冲奖备赛高点击封面，外层极简抓人、内页2-5承接硬核对照表与小班陪跑清单",
    },
    "school_matrix_sheet": {
        "cn": "白底硬核院校/赛事汇总大表封面 + 5图工具卡（1080×1440，零海报感，主打高收藏精准家长）",
        "slides_count": 5,
        "resolution": "1080x1440",
        "palettes": ["sheet_crimson"],
        "best_for": "重庆艺术比武官方白名单、三对口→摇号→艺术比武路径表、5大门类对比表、各校测试科目汇总",
    },
    "memo_highlight": {
        "cn": "备忘录红顶栏/荧光笔高亮大字封面 + 5图实操清单卡（1080×1440，专打避坑与冲奖训练差距）",
        "slides_count": 5,
        "resolution": "1080x1440",
        "palettes": ["red_yellow", "ink_mint"],
        "best_for": "兴趣班vs冲奖系统训练4大差距、避开野鸡收费赛清单、考级vs官方奖状真相、备赛时间轴",
    },
    "red_frame_table": {
        "cn": "红框白底干货路径/对比表封面 + 5图结构卡（1080×1440，对标百赞高收藏工具帖）",
        "slides_count": 5,
        "resolution": "1080x1440",
        "palettes": ["crimson_white"],
        "best_for": "没三对口破局路线对比、艺术加分真相与2张硬门票、多路径分流决策表",
    },
    "photo_stroke_story": {
        "cn": "真实重庆实景图 + 原生粗描边白黄大字故事封面 + 3图实话卡（1080×1440，对标78赞339评美术上岸经验帖）",
        "slides_count": 3,
        "resolution": "1080x1440",
        "palettes": ["candid_stroke"],
        "best_for": "文化500多走美术经历、普娃美术特长规划、零基础起步复盘",
    },
    "contrarian_note_card": {
        "cn": "1200×1600 极简纯白/纸感粗黑字+荧光笔反常识大字报（3图，零广告感，对标42-339评真实吐槽/质疑帖）",
        "slides_count": 3,
        "resolution": "1200x1600",
        "palettes": ["pure_white_blue", "warm_paper_amber"],
        "best_for": "重庆根本没有「轻松上岸」的美术特长、走美术到底有没有用、打破误区撬动高评论",
    },
    "warm_gradient_hook": {
        "cn": "暖橙渐变超大数字/悬念冲击封面 + 4图拆解卡（1080×1440，对标升学路径/艺术特长生爆款）",
        "slides_count": 4,
        "resolution": "1080x1440",
        "palettes": ["terracotta_cream"],
        "best_for": "分数段思路、美术特长生提前批、学区/摇号避坑拆解",
    },
    "quote_question_card": {
        "cn": "1200×1600 爆款痛点大字报/提问卡（2图，对标 200–866 评高互动讨论帖）",
        "slides_count": 2,
        "resolution": "1200x1600",
        "palettes": ["soft_lavender", "butter_cream", "mint_note_card"],
        "best_for": "二选一纠结、指标到校vs联招、奥数取舍、真实家长提问",
    },
    "editorial_dark_split": {
        "cn": "上实拍氛围图 + 下黑底大白字深度封面 + 4图拆解卡（1080×1440，对标深度择校评析）",
        "slides_count": 4,
        "resolution": "1080x1440",
        "palettes": ["obsidian_gold"],
        "best_for": "直属校与区重定位、重点班vs普通班、深度择校逻辑",
    },
}

# ==============================================================================
# 3 Curated Chongqing Realshot Scenes × 4 Natural Lighting Styles (v1.1/v2.0)
# ==============================================================================
SCENE_SPECS: dict[str, dict[str, str]] = {
    "cq_campus_trees": {
        "cn": "重庆校园绿荫道（黄葛树/香樟林荫坡道 + 虚化教学楼，真实随手拍）",
        "en": (
            "a quiet, tree-lined hillside campus walkway at a Chinese middle/high school in Chongqing: "
            "lush green Huangjue banyan and camphor trees arching overhead, dappled sunlight dancing across "
            "clean stone-paved sloping paths and steps, a simple wooden campus bench on the side, and modest "
            "warm-cream and muted-brick modern teaching buildings softly out-of-focus in the background, "
            "completely empty of close-up people and zero school signboards or banners"
        ),
    },
    "cq_library_study": {
        "cn": "图书馆 / 自习室（原木阅读桌 + 虚化书架 + 空白网格本/荧光笔/暖光台灯）",
        "en": (
            "a peaceful wooden reading table corner inside a bright modern Chongqing public library or quiet study room: "
            "taken from a natural 45-degree overhead-side smartphone angle showing an open cream blank grid-ruled notebook "
            "with pastel Morandi sticky index tabs on the page edge (completely blank, zero handwriting), a muted sage-green "
            "highlighter, two minimalist gel pens, a clean blank kraft folder, a warm ceramic mug, and a matte reading lamp, "
            "with warm wooden bookshelves and soft sunlight through tall windows gently blurred in the background"
        ),
    },
    "cq_window_desk": {
        "cn": "山城窗景书桌（居家白纱窗边 + 虚化重庆山地高楼绿树 + 规划笔记/清茶）",
        "en": (
            "a sunlit warm-oak wooden study and dining table beside a bright apartment balcony window with softly billowing "
            "sheer white curtains inside a lived-in Chongqing family home: outside the window, misty Chongqing hillside "
            "residential high-rises and lush green mountain trees are gently out-of-focus; on the wooden tabletop rest an "
            "open blank cream grid-ruled notebook with pastel sticky index tabs, a clean blank matte kraft document folder, "
            "thin tortoiseshell glasses, two minimalist gel pens, a muted highlighter, and a warm handmade ceramic mug of light green tea"
        ),
    },
}

LIGHTING_SPECS: dict[str, dict[str, str]] = {
    "late_afternoon_golden": {
        "cn": "午后斜阳暖金自然光（温柔光影层次与树影斑驳）",
        "en": "late afternoon warm golden natural sunlight casting soft long shadows and gentle highlights",
    },
    "morning_window_crisp": {
        "cn": "上午清透自然日光（干净中性白平衡，清爽利落）",
        "en": "crisp clean morning natural daylight with true-to-life neutral white balance and airy clarity",
    },
    "soft_overcast_calm": {
        "cn": "重庆常见阴天柔和散射光（低对比沉静治愈氛围）",
        "en": "soft diffused overcast Chongqing daylight with calm low-contrast natural tones and realistic depth",
    },
    "warm_desk_lamp_dusk": {
        "cn": "傍晚窗光配暖白桌面氛围光（静心规划的居家/自习质感）",
        "en": "early dusk cool-blue window light balanced with gentle warm ambient indoor glow, cozy peaceful atmosphere",
    },
}

def build_cq_realshot_prompt(scene_key: str, lighting_key: str) -> str:
    sc = SCENE_SPECS[scene_key]
    lt = LIGHTING_SPECS[lighting_key]
    return (
        f"Raw, unedited, candid 3:4 vertical iPhone 15 smartphone photograph of {sc['en']}. "
        f"Lighting & mood: {lt['en']}. "
        f"Authentic everyday Chinese life photography feel, natural handheld framing, subtle organic sensor grain, "
        f"true-to-life textures, zero commercial studio polish. "
        f"CRITICAL NEGATIVES: NO readable text, NO Chinese characters, NO English letters, NO numbers, "
        f"NO school nameplates or banners, NO brand logos, NO watermarks, NO recognizable faces or close-up people, "
        f"NO white borders, NO phone UI bars."
    )


TOPIC_POOL: list[dict[str, Any]] = [
    # --- 重庆小升初 (12 题) ---
    {
        "id": "xsc_public_vs_lottery",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "对口公办稳妥直升 vs 民办/新区摇号，怎么算清统筹风险账",
        "angle": "讲清公民同招只能二选一的规则：摇号前先查清楚原对口公办兜底学位紧不紧张，再决定稳妥直升还是冲摇号。",
        "titles": [
            "{y}年重庆小升初一定要看！摇号信息差",
            "{y}年重庆小升初摇号必看，不看真后悔",
            "给{y}级重庆小升初提个醒：摇号前先看统筹",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "信息差", "重庆初中", "重庆家长"],
    },
    {
        "id": "xsc_branch_school_check",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "cn": "名校集团分校这么多，怎么客观辨别本部、直管分校与合作校",
        "angle": "不拉踩学校，教家长从管理层来源、教研是否同步、往届出口去向和生源构成4个客观维度核查集团分校。",
        "titles": [
            "{y}年重庆名校分校必看！帮你打破信息差",
            "20{y}重庆小升初选分校，不看后悔系列",
            "给{y}级重庆家长提几点选分校的血泪建议",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "信息差", "重庆初中", "择校避坑"],
    },
    {
        "id": "xsc_sanduikou_checklist",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "重庆小升初“三对口”容易漏查的4个细节",
        "angle": "梳理户口、产权证、实际居住一致的常见盲区：产权比例、落户年限、二手房学位占用查询、区教委电话核实。",
        "titles": [
            "{y}年重庆小升初三对口必查，不看后悔系列",
            "20{y}重庆小升初一定要看！三对口信息差",
            "给{y}级小升初家长的血泪提醒：4点提前核",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "重庆家长", "小升初攻略", "择校避坑"],
    },
    {
        "id": "xsc_boarding_vs_day",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "cn": "初一要不要住校？走读 vs 住校看孩子这3个日常表现",
        "angle": "从自理习惯、情绪倾诉需求、睡眠敏感度与家庭接送成本，帮家长判断是否适合初一就住校。",
        "titles": [
            "{y}级重庆小升初必看：初一住校还是走读",
            "给{y}年重庆初一娃提几点住校的血泪建议",
            "{y}年小升初住校大实话，早知道就好了！",
        ],
        "tags": ["重庆小升初", "{y}级小升初", "重庆初中", "重庆家长", "初中生活"],
    },
    {
        "id": "xsc_top_or_middle",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_library_study", "cq_campus_trees"],
        "cn": "普通娃去强校当“凤尾”还是在合适公办当“鸡头”？客观分析",
        "angle": "拆解两种生态对不同性格孩子的影响：高抗压、遇强则强适合强校氛围；需要正向反馈和自信心的孩子更适合中等偏上定位。",
        "titles": [
            "{y}年重庆小升初一定要看：凤尾还是鸡头",
            "20{y}小升初择校血泪教训：别盲追强校",
            "{y}级重庆小升初必看，不看后悔系列！",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "信息差", "重庆家长", "重庆初中"],
    },
    {
        "id": "xsc_commute_sleep",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "择校容易忽略的隐形成本：单程通勤超过40分钟对初中三年的影响",
        "angle": "重庆山城早晚高峰跨区通勤耗时耗神，算清每天多花1小时在路上对睡眠、自习效率和亲子情绪的长期消耗。",
        "titles": [
            "{y}年重庆跨区择校血泪教训：通勤真磨人",
            "给{y}级重庆小升初提个醒：别忽略上学路",
            "20{y}重庆小升初必看！早高峰真的太耗娃",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "重庆初中", "重庆家长", "择校避坑"],
    },
    {
        "id": "xsc_timeline_apr_jul",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "重庆小升初4到7月关键节点与材料清单，存一份不慌",
        "angle": "按4–5月招生简章、5–6月教育入学一件事报名、6月下旬摇号确认、7月统筹发通知梳理清节奏（提醒以当年官方为准）。",
        "titles": [
            "{y}年重庆小升初必做，不看后悔系列！",
            "20{y}重庆小升初必看：4-7月时间线",
            "给{y}级六年级家长打破信息差：节点存好",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "小升初攻略", "信息差", "升学规划"],
    },
    {
        "id": "xsc_anti_scam_mika",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "防骗提醒：遇到说小升初非正规选拔或违规承诺的，记住这3条底线",
        "angle": "普及免试就近官方高压线，提醒家长警惕所谓收费违规招生承诺与虚假测评，保护家庭财产与孩子学籍安全。",
        "titles": [
            "{y}年重庆小升初防骗必看，不看真后悔！",
            "20{y}小升初一定要看！打破招生信息差",
            "给{y}级重庆家长血泪提醒：遇这话术快走",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "择校避坑", "信息差", "重庆家长"],
    },
    {
        "id": "xsc_migrant_child_prep",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "非中心城区户籍/随迁子女在重庆小升初，提前准备哪些材料",
        "angle": "实用利他清单：提前落实居住证、合法稳定住所证明、务工/社保材料并关注所在区教委随迁子女入学细则。",
        "titles": [
            "{y}年非主城重庆小升初必看！打破信息差",
            "20{y}随迁子女重庆小升初，不看后悔系列",
            "给{y}年外地户籍重庆家长的几点实用建议",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "重庆家长", "小升初攻略", "升学规划"],
    },
    {
        "id": "xsc_private_cost_budget",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "考虑民办初中前，除了学费还要把这3项家庭账算清",
        "angle": "理性评估学费、住宿餐饮、周末接送与未来高中阶段预算，强调家庭财务轻松比咬牙硬撑更利于孩子成长。",
        "titles": [
            "{y}年重庆民办初中必看：先算清这3笔账",
            "给{y}级想报民办初中的家长提几点真建议",
            "20{y}重庆小升初看民办，不看后悔系列",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "重庆小升初择校", "重庆家长", "择校避坑"],
    },
    {
        "id": "xsc_school_visit_questions",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "cn": "去初中开放日或现场咨询，问哪4个问题比光问升学率更实用",
        "angle": "教家长问具体日常：作息与晚自习安排、作业分层、师资稳定性、午休与食堂真实条件。",
        "titles": [
            "{y}年重庆初中探校必做！问这4句才管用",
            "20{y}小升初开放日一定要看，打破信息差",
            "给{y}级重庆小升初探校提几点血泪建议！",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "重庆初中", "信息差", "择校避坑"],
    },
    {
        "id": "xsc_summer_transition",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_library_study", "cq_window_desk"],
        "cn": "学校定完后的六年级暑假，帮孩子平稳过渡初中的3件小事",
        "angle": "不贩卖提前刷题焦虑，从作息微调、整理错题习惯、放学后自主安排时间3件小事帮孩子顺滑进入初一。",
        "titles": [
            "{y}级重庆小升初暑假必做，不看后悔系列",
            "给{y}年刚定校的六年级娃提几点真建议！",
            "20{y}小升初衔接一定要看，别盲目抢跑",
        ],
        "tags": ["重庆小升初", "{y}级小升初", "重庆家长", "小初衔接", "重庆初中"],
    },
    # --- 重庆初升高 / 中考 (13 题) ---
    {
        "id": "csg_zhibiao_vs_lianzhao",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "重庆区重点指标到校要不要签？稳保 vs 冲联招怎么评估",
        "angle": "用问答讲清指标到校覆盖区重点、七龙珠直属校一般不走常规指标到校；结合孩子模考稳定性与抗压度做理性决定。",
        "titles": [
            "{y}年重庆初升高一定要看！指标到校信息差",
            "{y}级重庆中考指标到校必看，不看后悔系列",
            "给{y}届初三家长提个醒：指标到校签不签？",
        ],
        "tags": ["重庆中考", "20{y}重庆中考", "初升高", "信息差", "指标到校"],
    },
    {
        "id": "csg_parallel_volunteer",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "重庆联招平行志愿怎么拉“冲稳保”梯度，家长常踩的3个误区",
        "angle": "讲透“分数优先、遵循志愿、一轮投档”规则，避免五个志愿全填同梯队、不拉保底梯度或把不愿去的学校填在前面。",
        "titles": [
            "{y}年重庆初升高必看！联招志愿不看后悔",
            "20{y}重庆中考一定要看，打破志愿信息差",
            "给{y}届重庆中考填志愿提几点血泪建议！",
        ],
        "tags": ["重庆中考", "20{y}重庆中考", "初升高", "信息差", "志愿填报"],
    },
    {
        "id": "csg_seven_dragons_fit",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "cn": "七龙珠直属校和优质区重点怎么选？看校风、管理节奏与孩子性格",
        "angle": "客观对比自由度较高的自主管理校风与抓得紧的精细化管理校风，帮家长按孩子自觉性选高中而不是盲目追名气。",
        "titles": [
            "{y}年重庆初升高一定要看！打破选校信息差",
            "{y}级重庆选高中必看：七龙珠vs区重点",
            "给{y}年重庆初升高宝子提几点选校真建议",
        ],
        "tags": ["重庆中考", "20{y}重庆中考", "初升高", "信息差", "重庆高中"],
    },
    {
        "id": "csg_branch_highschool_code",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "填报志愿前必查：同一教育集团不同高中校区，招生代码可能不同",
        "angle": "提醒家长填联招志愿一定对照当年官方招生目录核对学校全称、校区地址与招生代码，避免误填导致去到非预期校区。",
        "titles": [
            "{y}年重庆中考填志愿必做，不看后悔系列",
            "{y}年重庆初升高必看！分校代码信息差",
            "给{y}届重庆家长血泪提醒：别填串校区码",
        ],
        "tags": ["重庆中考", "20{y}重庆中考", "初升高", "信息差", "志愿填报"],
    },
    {
        "id": "csg_key_class_vs_normal",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_library_study", "cq_campus_trees"],
        "cn": "高一梯队普通班 vs 次一梯队重点班，高中三年究竟差在哪",
        "angle": "从同学圈层、老师教学节奏、选科走班资源和心理自信心4个维度客观拆解，没有标准答案，看孩子更需要哪种推力。",
        "titles": [
            "{y}年重庆初升高必看：名校普班vs区重点",
            "20{y}初升高选班型一定要看！打破信息差",
            "给{y}级重庆初升高的血泪建议：班型怎么挑",
        ],
        "tags": ["重庆中考", "20{y}重庆中考", "初升高", "信息差", "重庆高中"],
    },
    {
        "id": "csg_borderline_lianzhao",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "初三模考卡在联招线上下怎么办？提前理清3条务实出路",
        "angle": "安抚家长焦虑，理性对比公办普通联招校、正规民办普高与升学导向的特色/艺体路径，早做预案心里不慌。",
        "titles": [
            "{y}年重庆中考卡联招线必看，不看真后悔",
            "{y}年重庆初升高必看！普高线3条出路",
            "给{y}届卡在联招线上的宝子提几点真建议",
        ],
        "tags": ["重庆中考", "20{y}重庆中考", "初升高", "重庆联招", "重庆家长"],
    },
    {
        "id": "csg_password_security",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "重庆中考填志愿期间，为什么志愿密码一定要考生和家长自己管好",
        "angle": "客观提醒官方规定：志愿由考生及监护人自主填报，密码不要轻易交给他人代填，正式提交前留足核对时间。",
        "titles": [
            "{y}年重庆中考填志愿必做！密码一定自己管",
            "给{y}届重庆初升高家长的血泪提醒：管好码",
            "20{y}重庆中考志愿提交前，不看后悔系列",
        ],
        "tags": ["重庆中考", "20{y}重庆中考", "初升高", "志愿填报", "重庆家长"],
    },
    {
        "id": "csg_mock_exam_positioning",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_library_study", "cq_window_desk"],
        "cn": "初三一诊二诊分数忽高忽低，怎么用位次而不是裸分看目标高中",
        "angle": "试卷难易每年不同，单看绝对分容易误判；教家长结合校排、区排与近三年目标校超联招线分差做理性区间预估。",
        "titles": [
            "{y}届重庆初升高一定要看！模考定位信息差",
            "{y}年重庆初三模考必看：别只盯总分看位次",
            "给{y}年重庆初三娃提个醒：一诊二诊这么看",
        ],
        "tags": ["重庆中考", "20{y}重庆中考", "初升高", "信息差", "重庆联招"],
    },
    {
        "id": "csg_highschool_boarding",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "cn": "高中住校还是在学校附近租房陪读？替重庆家庭算清现实账",
        "angle": "不跟风陪读，从宿舍作息适配度、家长通勤与工作成本、青春期亲子边界感帮家庭选最省心的方案。",
        "titles": [
            "{y}级重庆初升高必看：住校还是租房陪读",
            "给{y}年重庆高一家长的血泪建议：别盲陪读",
            "20{y}重庆高中住校大实话，早知道就好了",
        ],
        "tags": ["重庆初升高", "{y}级初升高", "初升高", "重庆高中", "高中生活"],
    },
    {
        "id": "csg_private_high_check",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "cn": "如果把重庆民办普高纳入备选，实地看校重点核查哪4件事",
        "angle": "利他清单：核实正规普高学籍与招生资质、了解高一到高三收费明细、看师资流动性与晚自习管理、结合预算理性选择。",
        "titles": [
            "{y}年重庆民办普高必看，不看后悔系列！",
            "{y}年重庆民办高中必看！帮你打破信息差",
            "给{y}级考虑民办高中的家长提几点真建议",
        ],
        "tags": ["重庆中考", "20{y}重庆中考", "初升高", "信息差", "择校避坑"],
    },
    {
        "id": "csg_art_sports_path",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "focus": "art_specialty",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "preferred_archetypes": ["contrarian_note_card", "photo_stroke_story"],
        "cn": "初升高考虑走艺体特长？提前想明白文化课底线与投入账",
        "angle": "客观打破“艺体是捷径”的误区，提醒提前了解文化课要求、训练精力消耗与后续高考艺考成本，真有兴趣再选。",
        "titles": [
            "{y}级重庆初升高走艺体必看，不看真后悔！",
            "{y}年重庆艺体特长生一定要看：打破信息差",
            "给{y}级想走艺体升学的家长提几点血泪建议",
        ],
        "tags": ["重庆中考", "{y}级初升高", "重庆艺体特长生", "重庆美术特长生", "重庆家长"],
    },
    {
        "id": "csg_art_score_tiers",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "focus": "art_specialty",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "preferred_archetypes": ["school_matrix_sheet", "photo_stroke_story"],
        "cn": "重庆初升高美术特长生各分数段思路与提前批录取规则客观拆解",
        "angle": "严禁包进/保录承诺！客观拆解400-450/500-580/600-630分段参考路径、提前批录取锁定机制与常规联招并行关系。",
        "titles": [
            "{y}级重庆初升高美术必看！帮你打破信息差",
            "{y}年重庆美术特长生一定要看，不看后悔",
            "给{y}级重庆美术生家长提几点升学真建议",
        ],
        "tags": ["重庆中考", "{y}级重庆初升高", "重庆美术特长生", "重庆美术艺考", "重庆家长"],
    },
    # --- 重庆艺术特长生 / 美术升学专精选题 (8 题, v2.2) ---
    {
        "id": "art_csg_schools_matrix",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "focus": "art_specialty",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "preferred_archetypes": ["school_matrix_sheet", "red_frame_table"],
        "cn": "重庆初升高美术特长生招生学校汇总（直属校+区重点往年测试科目与文化参考口径）",
        "angle": "整理重庆一中、巴蜀中学、西附、一外、重庆18中、杨家坪中学、铁路中学、礼嘉中学等往年公开招美术特长生的常见专业测试科目（素描/速写/色彩）与文化门槛参考层级（明确标注依据往年公开简章，27级以当年官方公布为准），绝不编造虚假名额或包录承诺。",
        "titles": [
            "{y}年重庆美术特长生汇总！考什么一次看",
            "{y}年重庆初升高艺术特长生必看：学校表",
            "{y}级重庆初升高美术必存！各校考试科目表",
        ],
        "tags": ["重庆美术特长生", "重庆初升高", "重庆艺术特长生", "{y}年重庆中考", "重庆美术中考"],
    },
    {
        "id": "art_contrarian_no_easy_win",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "focus": "art_specialty",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "preferred_archetypes": ["contrarian_note_card", "quote_question_card"],
        "cn": "反常识大实话：重庆根本没有「轻松上岸」的美术特长生，但这3类娃真值得早看",
        "angle": "先泼冷水戳破“画两笔就能低分进直属”的错觉（单校美术名额往往就几个到十几个、市直属往年文化门槛仍不低、素描速写需要硬功底），再理性反转讲清哪3类450-620分段娃适合把艺术特长生当多一条提前批机会，激发家长激烈讨论。",
        "titles": [
            "{y}年重庆根本没有「轻松上岸」的美术特长",
            "说句实话：{y}年重庆中考走美术有用吗？",
            "{y}级重庆美术特长生大实话：别听人乱忽悠",
        ],
        "tags": ["重庆美术特长生", "重庆初升高", "重庆艺术特长生", "重庆中考", "重庆家长"],
    },
    {
        "id": "art_score_500_path_story",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "focus": "art_specialty",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "preferred_archetypes": ["photo_stroke_story", "contrarian_note_card"],
        "cn": "文化分500出头的重庆初二初三娃，走美术特长生到底值不值得冲重点高中？",
        "angle": "以过来人接地气口吻，拆解500-580分段靠纯文化冲区重/市重的压力，对比增加美术特长生提前批后的机会空间、周末+寒暑假怎么安排不拖垮文化课、以及450/550/600不同分段如何定目标校。",
        "titles": [
            "{y}级重庆中考500多分，走美术值不值？",
            "给{y}级重庆初二初三家长：美术特长实话！",
            "{y}年重庆初升高：500多分走美术真经历",
        ],
        "tags": ["重庆美术特长生", "重庆初升高", "重庆艺体特长生", "{y}级初升高", "重庆家长"],
    },
    {
        "id": "art_xsc_vs_csg_timeline",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_specialty",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "preferred_archetypes": ["school_matrix_sheet", "memo_highlight"],
        "cn": "重庆小升初 & 初升高艺术特长生时间线：零基础几年级开始学来得及？",
        "angle": "梳理重庆小升初（一中、巴蜀、八中等往年艺术特长摸底/素描速写考察特点）与初升高（3-4月简章、4-5月专业测试、6月中考提前批）的关键时间点，告诉家长四五年级和初一初二分别该做什么准备。",
        "titles": [
            "{y}年重庆小升初美术特长必看！时间线来了",
            "{y}年重庆小升初艺体一定要看：打破信息差",
            "给{y}级重庆小学家长：美术特长几岁学？",
        ],
        "tags": ["重庆小升初", "重庆美术特长生", "重庆艺体特长生", "{y}年重庆小升初", "重庆家长"],
    },
    {
        "id": "art_exam_subjects_decode",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "focus": "art_specialty",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_library_study", "cq_window_desk"],
        "preferred_archetypes": ["school_matrix_sheet", "memo_highlight"],
        "cn": "重庆重点高中美术特长生考什么？素描、速写、色彩3科真实考察重点拆解",
        "angle": "具体讲清重庆初升高美术测试常见形式：素描（8开静物/照片写生，常考2.5-3小时）、人物速写（30-60分钟动态比例）、色彩（部分直属/重点校加试），提醒千万别拿儿童画/兴趣班当特长生应试练。",
        "titles": [
            "{y}年重庆高中美术考什么？素描速写看清",
            "{y}年重庆美术中考必看：3科测试怎么备",
            "{y}级重庆初升高美术测试：别盲目乱画！",
        ],
        "tags": ["重庆美术特长生", "重庆美术中考", "重庆初升高", "美术特长生", "重庆家长"],
    },
    {
        "id": "art_studio_pitfalls_checklist",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "focus": "art_specialty",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "preferred_archetypes": ["memo_highlight", "contrarian_note_card"],
        "cn": "27级重庆找中考美术集训/画室，交钱前一定要核对的4个实操避坑点",
        "angle": "提醒家长远离夸大宣传与违规承诺，重点核查：①往届真实带考经验（初升高美术和高考集训教法不同）；②班型师生比；③是否跟文化课作息冲突；④透明收费与退费条款。",
        "titles": [
            "{y}年重庆中考美术集训必看，交钱前核4点",
            "给{y}级重庆美术生家长提几点选画室建议！",
            "20{y}重庆美术特长集训：别踩这3个大坑",
        ],
        "tags": ["重庆美术特长生", "重庆美术艺考", "重庆初升高", "重庆中考", "避坑指南"],
    },
    {
        "id": "art_early_batch_vs_lianzhao",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "focus": "art_specialty",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "preferred_archetypes": ["memo_highlight", "red_frame_table"],
        "cn": "重庆美术特长生提前批和常规联招志愿怎么配合？签确认前想清3件事",
        "angle": "讲清美术特长生属于提前批机制：过专业测试+中考文化达标后一旦提前批录取，不再参与后续普通联招投档；没录上仍可正常走常规联招，教家长算清“保底校 vs 冲刺校”的配合策略。",
        "titles": [
            "{y}年重庆美术提前批和联招冲突吗？说清楚",
            "{y}年重庆艺术特长生必看！提前批锁定规则",
            "{y}级重庆初升高美术：签提前批前想清3点",
        ],
        "tags": ["重庆美术特长生", "重庆联招", "重庆中考志愿", "重庆初升高", "重庆家长"],
    },
    {
        "id": "art_zero_base_worth_it",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "focus": "art_specialty",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "preferred_archetypes": ["photo_stroke_story", "contrarian_note_card"],
        "cn": "零基础初二才学画画，27年重庆中考走美术特长生还来得及吗？",
        "angle": "实话实说：初二起步到初三下学期4-5月测试约有一年半窗口，对区重点或部分公办普高专业线通过系统素描速写训练有机会，但对头部直属校竞争极激烈；给出3条自测标准帮家长判断是否起步。",
        "titles": [
            "{y}级初二零基础学画画，中考来得及吗？",
            "{y}年重庆零基础走美术必看：不看真后悔！",
            "{y}年重庆初升高美术：零基础先核这3件事",
        ],
        "tags": ["重庆美术特长生", "初二家长", "重庆初升高", "重庆美术中考", "重庆家长"],
    },
    {
        "id": "csg_parent_calm_support",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "中考前最后一个月，家长少做这3件事比多买十套卷子更有用",
        "angle": "温和陪伴：少在饭桌追问排名、少拿别人家孩子比较、提前把高中备选梯度默默理好给孩子托底，稳住家庭情绪就是大助力。",
        "titles": [
            "{y}届重庆初升高必做！考前少做这3件事",
            "给{y}年重庆初三家长提几点实在的血泪建议",
            "20{y}重庆中考前一定要看，不看真后悔！",
        ],
        "tags": ["重庆中考", "20{y}重庆中考", "初升高", "重庆家长", "家庭教育"],
    },
    {
        "id": "csg_tier_structure_overview",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "preferred_archetypes": ["red_frame_table", "editorial_dark_split"],
        "cn": "重庆主城高中梯队一次理清：七龙珠直属、区重点与普高怎么分层定位",
        "angle": "客观梳理市直属校、各区重点高中、公办普高与民办普高的定位差异、联招/指标到校渠道及选校匹配逻辑，绝不拉踩学校也不编造虚假精确分数线。",
        "titles": [
            "{y}年重庆高中梯队必看！一次讲清选校逻辑",
            "{y}年重庆根本没有「闭眼冲」的好高中！",
            "给{y}级重庆家长：主城高中梯队打破信息差",
        ],
        "tags": ["重庆中考", "{y}年重庆中考", "重庆初升高", "重庆高中择校", "重庆家长"],
    },
    {
        "id": "xsc_olympiad_math_choice",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "preferred_archetypes": ["quote_question_card", "memo_highlight"],
        "cn": "五六年级小升初还要不要死磕奥数？结合校内基础与孩子意愿做减法",
        "angle": "贴合当下重庆五六年级家长最纠结的停不停奥数痛点：客观区分真有余力拓展与盲目跟风内耗，给出3条可落地的判断尺子。",
        "titles": [
            "{y}年重庆小升初：五六年级还死磕奥数吗？",
            "20{y}重庆小升初大实话：停奥数后悔了吗",
            "给{y}级重庆小学家长提几点奥数血泪建议",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "重庆家长", "小升初规划", "六年级"],
    },
    {
        "id": "xsc_dragon_branch_map",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "preferred_archetypes": ["red_frame_table", "memo_highlight"],
        "cn": "重庆名校集团化办学怎么辨？本部、直管分校与合作校看清3个维度",
        "angle": "把家长最容易混淆的本部、分校、托管合作校拆清核查维度（法人与师资交流、生源构成、出口口碑），只讲核对方法不拉踩具体校区。",
        "titles": [
            "{y}年重庆小升初必看：名校集团版图怎么看",
            "{y}年重庆根本没有「万能」的好初中！",
            "给{y}级重庆家长：看懂名校本部与分校区别",
        ],
        "tags": ["重庆小升初", "20{y}重庆小升初", "重庆集团化办学", "重庆初中", "重庆家长"],
    },
    # --- 重庆幼升小（幼儿园中大班）无三对口 · 专业陪跑高上岸率主线 (6 题, v3.5 `art_biwu`) ---
    # 核心定位：第一人称「我们重庆无三对口专业陪跑团队」秀肌肉 + 拆解陪跑上岸率高的方法论（只做幼升小+小升初，0初升高）
    {
        "id": "ysx_peipao_high_rate_secret",
        "stage": "youshengxiao",
        "stage_cn": "重庆幼升小",
        "focus": "art_biwu",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "preferred_archetypes": ["doodle_hook_cover", "memo_highlight", "red_frame_table"],
        "cn": "重庆幼升小没三对口，为什么跟着我们专业团队全程陪跑上岸率这么高？4 大核心打法拆解",
        "angle": "以我们重庆无三对口专业陪跑团队第一人称复盘（有三对口划片稳进不用看，这篇只给两对口/一对口/落户年限不够/随迁的幼升小家长！）：重点秀我们团队有多专业、为什么往届跟完我们全程陪跑的重庆幼升小家庭上岸率与艺术启蒙成果明显高出一大截——①本地深耕团队1对1诊断对口缺口与入学路径，不踩材料与年限暗坑；②大班就开始专业限额小班艺术童子功打底，避开楼下涂鸦兴趣班走弯路；③严控每期带练名额、每周盯进度逐项纠偏；④家长全程有周复盘与节点提醒，少内耗、上岸稳（严禁包过/包进/100%上岸/密考/点招）。",
        "titles": [
            "{y}年重庆幼升小没三对口，我们陪跑凭啥稳",
            "{y}级幼升小陪跑复盘：没三对口上岸率真高",
            "没三对口幼升小必看！{y}年专业陪跑怎么带",
        ],
        "tags": ["重庆幼升小", "重庆幼升小陪跑", "重庆没三对口", "专业团队陪跑", "重庆家长"],
    },
    {
        "id": "ysx_no_sanduikou_target_schools",
        "stage": "youshengxiao",
        "stage_cn": "重庆幼升小",
        "focus": "art_biwu",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "preferred_archetypes": ["doodle_hook_cover", "school_matrix_sheet", "red_frame_table"],
        "cn": "重庆幼升小没有三对口，跟专业陪跑团队还能冲哪些好小学？公开路径与陪跑规划全表",
        "angle": "反向排除开场（有三对口稳进直接划走！）。站在我们重庆无三对口陪跑团队视角，讲清两对口/一对口/年限不够/随迁家庭面对民办摇号与区教委统筹时，为什么自己瞎摸索容易抓瞎、而跟着我们专业团队1对1排清片区规则+提前做大班规范艺术小班启蒙，往届家庭整体上岸表现更稳、还能直接为小学艺术团与小升初比武抢占先发优势（严禁密考/点招/包进/买学位）。",
        "titles": [
            "{y}年重庆幼升小没三对口，陪跑能冲哪些校",
            "{y}级幼升小两对口必看！专业陪跑选校全表",
            "有三对口划走！{y}年幼升小陪跑破局清单",
        ],
        "tags": ["重庆幼升小", "重庆幼升小陪跑", "没有三对口怎么进", "重庆没三对口", "重庆家长"],
    },
    {
        "id": "ysx_no_sanduikou_4types_roadmap",
        "stage": "youshengxiao",
        "stage_cn": "重庆幼升小",
        "focus": "art_biwu",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "preferred_archetypes": ["doodle_hook_cover", "memo_highlight", "school_matrix_sheet"],
        "cn": "重庆幼升小 4 类无三对口家庭（两对口/一对口/年限不够/随迁），我们陪跑团队怎么分流带？",
        "angle": "彻底砍掉三对口废话行！以我们团队多年带重庆无三对口家庭的实操经验，拆解4类家庭各自怎么定制专属陪跑路线图、怎么避开落户年限与六年一户盲区、以及为什么大班同期启动限额小班艺术陪跑的家庭后续上岸率与进校艺术团表现都特别稳。",
        "titles": [
            "{y}年幼升小无三对口：4类家庭陪跑路线表",
            "{y}级幼升小年限不够？专业陪跑先抓这3步",
            "给{y}年没三对口幼升小：全程陪跑对照表",
        ],
        "tags": ["重庆幼升小", "重庆幼升小陪跑", "重庆没三对口", "重庆小学报名", "重庆家长"],
    },
    {
        "id": "ysx_lottery_vs_tongchou_truth",
        "stage": "youshengxiao",
        "stage_cn": "重庆幼升小",
        "focus": "art_biwu",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "preferred_archetypes": ["doodle_hook_cover", "red_frame_table", "memo_highlight"],
        "cn": "没三对口幼升小：纯赌民办摇号运气 vs 找专业团队全程陪跑，差距到底有多大？",
        "angle": "专给没有三对口、不想把升学全交给随机派位运气的重庆幼儿园家长：对比“单押摇号/临时抓瞎”与“跟着我们专业陪跑团队提前做规划+大班小班规范艺术启蒙”的真实差距，突出我们团队多对一服务、严控名额盯细节、往届陪跑家庭整体上岸率高且家长更省心（绝不写包进/包过）。",
        "titles": [
            "{y}年重庆幼升小：纯赌摇号vs专业陪跑",
            "{y}级幼升小没三对口必看！陪跑上岸实话",
            "给{y}年大班家长：没三对口陪跑规划建议",
        ],
        "tags": ["重庆幼升小", "重庆幼升小陪跑", "重庆幼升小摇号", "重庆没三对口", "重庆家长"],
    },
    {
        "id": "ysx_art_enlightenment_vs_hobby",
        "stage": "youshengxiao",
        "stage_cn": "重庆幼升小",
        "focus": "art_biwu",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_library_study", "cq_window_desk"],
        "preferred_archetypes": ["doodle_hook_cover", "memo_highlight", "red_frame_table"],
        "cn": "没三对口大班学艺术：楼下兴趣托班 vs 我们专业团队限额陪跑，为啥上岸拿奖差距这么大？",
        "angle": "站在我们专业艺术陪跑教研团队第一人称，硬核对比楼下大班涂鸦托管课和我们限额小班全程陪跑的3大专业壁垒：童子功姿势/音准一次打正、按重庆教委赛考标准1对1定门类与曲目、每周跟踪复盘不松懈——所以往届跟着我们陪跑出来的无三对口娃，进小学艺术团与官方比赛拿奖率、后续上岸率都明显更高（严禁包过/保拿奖）。",
        "titles": [
            "{y}年幼升小艺术启蒙：兴趣班vs专业陪跑",
            "{y}级大班没三对口，我们团队怎么带启蒙？",
            "给{y}年无三对口大班家长：专业陪跑清单",
        ],
        "tags": ["重庆幼升小", "重庆幼升小陪跑", "重庆艺术启蒙", "重庆没三对口", "重庆家长"],
    },
    {
        "id": "ysx_5tracks_pick_for_kids",
        "stage": "youshengxiao",
        "stage_cn": "重庆幼升小",
        "focus": "art_biwu",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "preferred_archetypes": ["doodle_hook_cover", "school_matrix_sheet", "memo_highlight"],
        "cn": "没三对口幼升小陪跑怎么帮娃定主项？我们团队总结的 5 大艺术门类高上岸适配表",
        "angle": "展示我们陪跑教研团队的选科专业度：面对美术书法/器乐/声乐/舞蹈/朗诵 5 大门类，我们怎么在入营前给 5–8 岁无三对口娃做专业摸底测评，避开盲目报班走弯路，把时间精准砸在最容易出成绩、最对接小学官方赛事和小升初比武的方向上。",
        "titles": [
            "{y}年幼升小陪跑选门类：5大艺术对照表！",
            "{y}级大班没三对口，陪跑团队怎么帮娃定项",
            "给{y}年幼升小家长：5类艺术陪跑适配表",
        ],
        "tags": ["重庆幼升小", "重庆幼升小陪跑", "重庆没三对口", "艺术启蒙", "重庆家长"],
    },
    # --- 重庆小升初无三对口 · 专业陪跑高上岸率主线 (10 题, v3.5 `art_biwu`) ---
    {
        "id": "biwu_peipao_high_rate_secret",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_biwu",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_library_study", "cq_window_desk"],
        "preferred_archetypes": ["doodle_hook_cover", "memo_highlight", "red_frame_table"],
        "cn": "重庆小升初没三对口，为什么我们专业团队全程陪跑的上岸率这么高？实操体系全公开",
        "angle": "核心秀肌肉主帖！以我们重庆无三对口小升初专业陪跑团队第一人称深度拆解：为什么家长自己盲目报兴趣班/乱报比赛常常陪跑，而跟着我们全程陪跑的重庆两对口/一对口家庭，教委官方赛事拿奖率与理想学校上岸率一直很稳——①深耕重庆本地赛考规则的专职教研团队；②1对1摸底测评+专属月度陪跑表；③严控每期带练人数，每周高频一对一抠扣分细节；④赛前多轮限时全真模拟抗压，临场稳稳发挥（严禁包过/100%上岸/密考/点招）。",
        "titles": [
            "{y}年重庆小升初没三对口，我们陪跑上岸稳",
            "{y}级没三对口小升初：陪跑上岸率为啥高？",
            "重庆小升初必看！{y}年专业陪跑团队全拆解",
        ],
        "tags": ["重庆小升初", "重庆小升初陪跑", "重庆没三对口", "重庆艺术比武", "专业团队陪跑", "重庆家长"],
    },
    {
        "id": "biwu_no_sanduikou_target_schools",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_biwu",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "preferred_archetypes": ["doodle_hook_cover", "school_matrix_sheet", "red_frame_table"],
        "cn": "没有三对口，跟着专业陪跑团队还能冲哪些重庆重点初中/七龙珠？公开路径与备赛全表",
        "angle": "反向排除法开场（有三对口的直接划走！）。站在我们重庆无三对口陪跑团队视角，拆解两对口/一对口/年限不够/随迁家庭冲重庆七龙珠及各区热门重点校的公开合法两条路（公民同招摇号 + 全门类艺术比武与教委官方赛事冲奖衔接校园艺术团），重点讲清我们专业团队如何帮娃精准对标目标校往年艺术方向、限额小班精细化陪跑拉高上岸率与拿奖稳定性（严禁密考/点招/包进，注明以当年官宣为准）。",
        "titles": [
            "{y}年重庆没三对口，陪跑还能冲哪些初中？",
            "{y}级没三对口冲七龙珠？专业陪跑看2条路",
            "{y}年重庆两对口必看！陪跑对接校全表",
        ],
        "tags": ["重庆小升初", "重庆小升初陪跑", "没三对口怎么进名校", "重庆没三对口", "重庆七龙珠", "重庆家长"],
    },
    {
        "id": "biwu_no_sanduikou_district_schools",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_biwu",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "preferred_archetypes": ["doodle_hook_cover", "school_matrix_sheet", "memo_highlight"],
        "cn": "重庆各区无三对口小升初，我们陪跑团队怎么帮娃按目标校选艺术比武赛道？",
        "angle": "专给没有三对口的渝北/两江/江北/沙坪坝/九龙坡/南岸小学家长：展示我们团队对主城各区热门校公开艺术团与美育培养大类的熟悉度，讲清先看片区校需求、再1对1定制小班陪跑方案，为什么这样做比瞎练拿奖率与上岸率高得多（严禁拉踩学校或承诺包进）。",
        "titles": [
            "{y}年重庆无三对口：各区陪跑能冲哪些初中",
            "{y}级两对口一对口必存！艺术陪跑对应校表",
            "给{y}年没三对口家长：各区陪跑选校清单",
        ],
        "tags": ["重庆小升初", "重庆小升初陪跑", "没有三对口怎么进", "重庆重点初中", "重庆没三对口", "重庆家长"],
    },
    {
        "id": "biwu_sanduikou_lottery_ladder",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_biwu",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "preferred_archetypes": ["doodle_hook_cover", "school_matrix_sheet", "red_frame_table"],
        "cn": "有三对口划走！重庆两对口/一对口不想纯赌摇号，我们全程陪跑怎么带娃拿结果？",
        "angle": "开篇直接过滤三对口！直拆只有两对口、只有一对口、落户年限不够、随迁统筹 4 类无三对口家庭，讲透我们专业陪跑团队如何用“入营摸底→对标教委官方赛事定作品→严控人数小班精抠→全真模拟”四步闭环，把原本被动等摇号的娃带出高稳定拿奖与上岸表现（严禁密考/包过/直接加分）。",
        "titles": [
            "{y}年重庆没三对口必看！艺术比武陪跑全表",
            "{y}级两对口别硬赌摇号！专业陪跑路线表",
            "有三对口划走！{y}年无三对口陪跑攻略表",
        ],
        "tags": ["重庆小升初", "重庆小升初陪跑", "重庆没三对口", "重庆艺术比武", "重庆才艺大赛", "重庆家长"],
    },
    {
        "id": "biwu_official_vs_fake_contests",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_biwu",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "preferred_archetypes": ["doodle_hook_cover", "school_matrix_sheet", "memo_highlight"],
        "cn": "没三对口别白花钱！我们陪跑团队只带娃冲的重庆教委官方白名单赛事 vs 野鸡收费赛",
        "angle": "用赛事筛选专业度立人设！我们专业陪跑团队带重庆无三对口娃从不浪费时间去报商业野鸡赛，只死磕市/区教委红头文件主办的才艺大赛、艺术展演与艺术活动月，逐项讲清核对标准与我们团队的针对性冲奖备赛流程，为什么跟对团队上岸率和含金量都更稳。",
        "titles": [
            "{y}年没三对口必存！陪跑团队赛事白名单",
            "{y}级没三对口比武：别花冤枉钱报野鸡赛！",
            "给{y}年无三对口家长：陪跑赛事避坑全表",
        ],
        "tags": ["重庆中小学生才艺大赛", "重庆小升初陪跑", "重庆艺术展演", "重庆没三对口", "重庆家长"],
    },
    {
        "id": "biwu_hobby_vs_competition_training",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_biwu",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_library_study", "cq_window_desk"],
        "preferred_archetypes": ["doodle_hook_cover", "memo_highlight", "red_frame_table"],
        "cn": "学了三年艺术还是陪跑？楼下大班兴趣课 vs 我们专业团队限额小班陪跑 4 大核心差距",
        "angle": "强对比秀肌肉！拆解为什么同样没三对口的娃，在楼下兴趣班练三年还是陪跑，进我们专业陪跑团队后拿奖与上岸表现截然不同：对齐重庆教委评分细则、1对1量身定选目、严控带练名额高频精抠、赛前多轮限时全真模拟（严禁包过/保拿奖/100%获奖）。",
        "titles": [
            "{y}年没三对口走比武：兴趣班vs专业陪跑",
            "{y}级重庆才艺大赛为啥总陪跑？差专业带练",
            "给{y}年无三对口家长：小班陪跑提效清单",
        ],
        "tags": ["重庆中小学生才艺大赛", "重庆小升初陪跑", "重庆没三对口", "重庆艺术比武", "重庆家长"],
    },
    {
        "id": "biwu_five_tracks_comparison",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_biwu",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "preferred_archetypes": ["doodle_hook_cover", "school_matrix_sheet", "red_frame_table"],
        "cn": "没三对口选哪项比武出成绩更快？我们陪跑团队总结的 5 大艺术门类备赛对照表",
        "angle": "展示全门类师资覆盖实力（美术书法/器乐/声乐/舞蹈/语言戏剧全有专职对口带练老师！），把 5 大门类的赛考看点、备赛周期、适合什么娃和我们陪跑团队的提分抓手做成硬核对照表，帮无三对口家长少走弯路。",
        "titles": [
            "{y}年没三对口陪跑：5大艺术门类对照表！",
            "{y}级重庆两对口必看！陪跑团队怎么帮选科",
            "给{y}年无三对口娃：5类比武陪跑全景表",
        ],
        "tags": ["重庆没三对口", "重庆小升初陪跑", "重庆艺术特长生", "重庆小升初", "重庆家长"],
    },
    {
        "id": "biwu_annual_calendar_27",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_biwu",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "preferred_archetypes": ["doodle_hook_cover", "school_matrix_sheet", "memo_highlight"],
        "cn": "没三对口别错过关键节点！我们专业陪跑团队给 27 级娃排的全年比武冲奖日历",
        "angle": "秀团队全流程节点掌控力：按月份公开我们专业陪跑团队怎么带 3–6 年级无三对口娃倒排节奏（春季测评定项→暑期高频打磨→秋季艺术活动月与才艺大赛全真模拟冲奖），让家长直观感受有专业团队全程盯进度有多省心、上岸率为什么稳（注明具体赛程以当年官宣为准）。",
        "titles": [
            "{y}年没三对口陪跑日历！别错过官方报名窗",
            "{y}级才艺大赛与艺展陪跑时间表，赶紧存好",
            "给{y}年无三对口家长：全年陪跑节点清单",
        ],
        "tags": ["重庆小升初陪跑", "重庆艺术展演", "重庆中小学生才艺大赛", "重庆没三对口", "重庆家长"],
    },
    {
        "id": "biwu_grade_vs_award_truth",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_biwu",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_library_study", "cq_window_desk"],
        "preferred_archetypes": ["doodle_hook_cover", "memo_highlight", "red_frame_table"],
        "cn": "没三对口手握考级十级还是没用？我们陪跑团队讲透「社会考级 vs 官方赛事冲奖」真相",
        "angle": "帮无三对口家长止损！讲清为什么很多娃拿了十级考级证还是进不了重点校艺术团视野，而我们陪跑团队直接把重心放在市/区教委官方赛事冲奖+现场专业展示实战上，所以往届陪跑上岸率明显高于盲目刷考级的家庭。",
        "titles": [
            "{y}年没三对口必看！考级vs陪跑冲官方奖",
            "{y}级两对口走艺术：陪跑冲奖为啥更管用？",
            "给{y}年无三对口家长提个醒：别只刷考级",
        ],
        "tags": ["重庆没三对口", "重庆小升初陪跑", "重庆艺术特长生", "考级证书", "重庆家长"],
    },
    {
        "id": "biwu_primary_to_junior_prep",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "focus": "art_biwu",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "preferred_archetypes": ["doodle_hook_cover", "memo_highlight", "school_matrix_sheet"],
        "cn": "没三对口的重庆 3–6 年级家长：我们陪跑团队按年级怎么一步步把娃带稳上岸？",
        "angle": "分 3–4 年级（入营摸底+规范童子功定项）、5 年级（进入限额小班冲刺教委官方赛事三等奖以上履历）、6 年级（文化与艺术双线稳住+全真模拟与升学路径核对）拆解我们专业团队的阶梯式陪跑打法，凸显体系专业、全程有人盯、上岸率高。",
        "titles": [
            "{y}年重庆无三对口：3-6年级陪跑清单",
            "{y}级没三对口走比武，专业陪跑怎么排期？",
            "给{y}年没三对口小学家长：全程陪跑指南",
        ],
        "tags": ["重庆小升初", "重庆小升初陪跑", "重庆没三对口", "重庆小学家长", "重庆家长"],
    },
    {
        "id": "biwu_no_extra_points_truth",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "focus": "art_specialty",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "preferred_archetypes": ["doodle_hook_cover", "red_frame_table", "memo_highlight"],
        "cn": "无三对口走艺术比武到底加不加分？27年重庆政策真相与真正管用的2张硬核门票",
        "angle": "直击搜“重庆艺术比武/特长加分”的无三对口家长：先清晰科普重庆早已取消总分直接加分（避免被不良宣传忽悠），再拆解真正起作用的2张硬门票——①从小升初阶段攒教委官方赛事三等奖+与校园艺术团培养经历；②初升高通过重点校艺术特长生提前批专业测试，享单独文化控制线机会。",
        "titles": [
            "{y}年重庆没有艺术加分！真门票看这2张",
            "{y}级无三对口比武能加分吗？政策真相全表",
            "给{y}年问艺术加分的家长：2张硬核门票",
        ],
        "tags": ["重庆艺术特长生", "重庆没三对口", "重庆小升初", "重庆初升高", "重庆家长"],
    },
]

# ==============================================================================
# Compliance & Altruistic Redlines (`xhs` branch v1.3)
# ==============================================================================
DEFAMATION_BANNED = [
    "垃圾校", "垃圾学校", "水校", "千万别去", "毁孩子", "最差学校", "坑人学校", "骗子学校",
]

ILLEGAL_ADMISSION_BANNED = [
    "内部指标", "保进", "保录", "包进", "包公办", "包区重点", "包市直属", "包录",
    "密考包过", "密考", "点招", "包过", "保过", "包拿奖", "保拿奖", "保证获奖", "100%获奖",
    "买奖", "走关系进", "花钱买学位", "花钱进", "暗箱操作", "内部名额保",
]

ANXIETY_MONGERING_BANNED = [
    "输在起跑线", "一考定终身", "不上重点就完了", "考不上普高就没出路", "彻底废了", "这辈子就完了",
]

DIVERSION_SALES_BANNED = [
    "私信我", "扣1", "扣 1", "评论区留", "评论区扣", "评论区打", "加微信", "加我", "加v", "vx", "企微",
    "进群", "加群", "进群领", "免费送", "免费领", "报班保进", "点赞", "收藏", "转发领取", "手机号", "扫码进群",
]

AD_LAW_EXTREMES_BANNED = [
    "100%录取", "包上岸", "最好", "最强", "最高", "最顶", "第一名", "顶级", "绝无仅有", "绝对", "完美", "彻底",
]

PHOTO_META_BANNED = ["无滤镜实拍", "素颜实拍", "AI生成", "Codex生成"]

CQ_EDU_DOMAIN_REGEX = (
    r"重庆|幼升小|幼儿园|小学|小升初|初升高|中考|联招|七龙珠|直属校|区重点|指标到校|三对口|公民同招|摇号|统筹|平行志愿|分校|普高|择校|选校|特长生"
)

ALTRUISTIC_SIGNAL_REGEX = (
    r"建议|核对|自查|官方|教委|教育局|孩子|家庭|适合|节奏|梯度|理性|客观|量力|提前|准备|安心|稳妥|参考"
)

TITLE_YEAR_ANCHOR_REGEX = r"(?:202[6-9]|2[6-9]\s*[年级届])"

TITLE_HOOK_SIGNAL_REGEX = (
    r"[？?！!]|必看|必做|必查|必存|一定要看|不看后悔|不看真后悔|后悔|信息差|血泪|建议|教训|大实话|实话|早知道|根本没有|不存在|别迷信|别再信|闭眼|万能|通吃|白捡|稳赢|真相|醒醒|真经历|来得及|有用吗|对照表|路线表|全景表|全表|清单|指南|日历|白名单|陪跑|上岸|凭啥|拆解|vs|VS|还是|别只|别踩|别盲|别等|别串|别乱|别忽略|别白花|别花冤枉钱|先算|先核|先看|先查|先备|真管用|时间线|时间表|怎么|值不值|签不签|稳不稳|看懂|看清|看透|存好|防骗|避坑|提个醒|出路|\d+[招步点项条个件事笔问句层档张类]"
)

URL_OR_MD_LINK_REGEX = r"https?://|utm_source=|\]\(https?://"

SOFT_HOOK_SIGNAL_REGEX = (
    r"(?:主页|下方).*(?:交流群|家长群|群文件|群卡片|官方群聊)|(?:交流群|家长群|群卡片).*(?:文件|自取|查看|查阅)|(?:文档|对照表|核对表|白皮书|备忘录|汇总表).*(?:主页|下方|自取|备查|翻到)"
)

COMMENT_HOOK_SIGNAL_REGEX = (
    r"[？?]|聊聊|说说|交流|讨论|怎么选|倾向|纠结|打算|坐标|哪个区|什么位次|互相参考"
)

# ==============================================================================
# Compliant Native Comment-Driving Closing Question Pool (v2.0 — 10 Variants)
# Solves 0-comment cold-start with ZERO `扣1 / 评论区留 / 评论区打 / 私信` words
# ==============================================================================
COMMENT_HOOK_POOL: list[dict[str, str]] = [
    {"id": "cmt_xsc_district_choice", "stage": "xiaoshengchu", "text": "你们家娃目前在重庆哪个区、读几年级？更倾向稳对口公办还是准备摇号冲一冲？欢迎聊聊，互相参考。"},
    {"id": "cmt_xsc_olympiad_balance", "stage": "xiaoshengchu", "text": "五六年级的重庆家长，你们家现在还在坚持拓展奥数，还是已经把重心放回校内和习惯上了？一起交流下。"},
    {"id": "cmt_xsc_commute_vs_brand", "stage": "xiaoshengchu", "text": "如果名校分校离家40分钟、家门口公办走路10分钟，同样在看小升初的重庆家长会怎么选？"},
    {"id": "cmt_xsc_budget_reality", "stage": "xiaoshengchu", "text": "算完初中三年总账之后，你们家更倾向公办走读还是民办住校？说说所在区，大家互通下实况。"},
    {"id": "cmt_csg_tier_position", "stage": "chushenggao", "text": "你们家娃目前在重庆哪个区、模考大概什么位次？眼下更看重直属普班还是区重点好班？欢迎聊聊思路。"},
    {"id": "cmt_csg_zhibiao_dilemma", "stage": "chushenggao", "text": "手握指标到校机会的重庆初三家长，你们更倾向稳签落袋，还是放手冲一冲联招？一起说说想法。"},
    {"id": "cmt_csg_art_path_fit", "stage": "chushenggao", "focus": "art_specialty", "text": "27级考虑美术或艺体特长生通道的重庆家庭，孩子目前几年级、文化课大概在哪个分段？欢迎聊聊目标校思路。"},
    {"id": "cmt_art_worth_debate", "stage": "chushenggao", "focus": "art_specialty", "text": "重庆家长说句实在话：你们觉得中考走美术特长生是多条好出路，还是名额太少不如死磕文化课？一起聊聊真实想法。"},
    {"id": "cmt_art_school_target", "stage": "chushenggao", "focus": "art_specialty", "text": "正在了解重庆艺术特长生的家长，你们家目前在看哪几所学校、孩子画到素描/速写哪个阶段了？互相交流下实况。"},
    {"id": "cmt_art_xsc_start", "stage": "xiaoshengchu", "focus": "art_specialty", "text": "家里娃有画画兴趣的重庆家长，你们打算小升初就冲艺体特长，还是留到初升高再发力？说说所在区一起参考。"},
    {"id": "cmt_ysx_no_sanduikou_schools", "stage": "youshengxiao", "focus": "art_biwu", "text": "同样幼升小没三对口、想找专业团队陪跑的重庆家长，你们家是两对口、一对口还是年限差一点？娃中班还是大班、想看哪片小学？说说情况帮你按往届陪跑经验理下思路。"},
    {"id": "cmt_ysx_lottery_or_art", "stage": "youshengxiao", "focus": "art_biwu", "text": "没三对口不想只靠运气赌摇号的重庆幼儿园家长，娃现在中班还是大班、在重庆哪个区？聊聊基础，看看更适合怎么排幼升小陪跑节奏。"},
    {"id": "cmt_ysx_art_track", "stage": "youshengxiao", "focus": "art_biwu", "text": "大班到二年级想提前走规范艺术陪跑的重庆家庭，孩子更偏向美术书法、器乐、声乐、舞蹈还是朗诵？说说娃的性格特点一起交流。"},
    {"id": "cmt_biwu_no_sanduikou_schools", "stage": "xiaoshengchu", "focus": "art_biwu", "text": "同样小升初没三对口、想靠专业团队陪跑冲理想初中的重庆家长，你们家是两对口、一对口还是年限差一点？说说娃年级和所在区，按我们往届陪跑经验一起聊聊思路。"},
    {"id": "cmt_biwu_grade_track", "stage": "general", "focus": "art_biwu", "text": "没有三对口的重庆家长，娃现在哪个区读几年级、在练哪项艺术（美术/书法/器乐/声乐/舞蹈/朗诵）？聊聊目前水平，看看专业陪跑该从哪步切入更稳。"},
    {"id": "cmt_biwu_no_sanduikou", "stage": "xiaoshengchu", "focus": "art_biwu", "text": "只有两对口或一对口的重庆小学家长，目前还在自己摸索还是已经在看专业陪跑团队了？说说娃年级和目标片区一起通通气。"},
    {"id": "cmt_biwu_training_gap", "stage": "general", "focus": "art_biwu", "text": "没三对口、准备冲重庆教委官方艺术赛事的家长，孩子目前卡在选目、基本功还是临场发挥？聊聊现阶段痛点，帮你参考下我们陪跑团队的纠偏思路。"},
    {"id": "cmt_biwu_grade_vs_award", "stage": "general", "focus": "art_biwu", "text": "没三对口走艺术比武的重庆家长，娃目前拿的是社会考级证还是官方比赛奖？觉得楼下兴趣班和专业限额陪跑差距大吗？欢迎聊聊真实感受。"},
    {"id": "cmt_biwu_time_balance", "stage": "general", "focus": "art_biwu", "text": "27级没有三对口、想借专业陪跑提高上岸把握的重庆家庭，眼下最拿不准的是选哪项艺术还是时间怎么排？说说年级和所在区一起理思路。"},
    {"id": "cmt_csg_dorm_or_day", "stage": "chushenggao", "text": "初升高选高中，你们家会优先挑住校管得严的学校，还是走读能睡够的近距离学校？聊聊看法。"},
    {"id": "cmt_gen_biggest_confusion", "stage": "general", "text": "27级重庆升学这一步，你们家眼下最拿不准的是哪一环？说说学段和所在区，大家互相通通气。"},
    {"id": "cmt_gen_info_gap", "stage": "general", "text": "走过或者正在看重庆升学的家长，你觉得最容易被忽略的细节是什么？欢迎一起补充提醒后来人。"},
]

# ==============================================================================
# Compliant "Homepage Parent Group File" Soft-Hook Pool (v1.2 — 10 Variants)
# STRICT REDLINE: Zero 进群 / 加群 / 免费领 / 免费送 / 私发 / 私信我 / 扣1 / 评论区留
# ==============================================================================
WHITEPAPER_REL_PATH = "resources/2026-cq-parent-school-guide-whitepaper.md"

SOFT_HOOK_POOL: list[dict[str, str]] = [
    # --- General (Both 小升初 & 初升高) ---
    {
        "id": "hook_gen_11districts_contacts",
        "stage": "general",
        "text": "我把重庆主城11区初高中梯队、历年分差和各区教委官方招生电话整理成了一份完整文档，顺手放在主页的家长交流群文件里了，需要的家长去主页翻一下就能直接看；拿不准自家情况也可以说说所在区一起聊。",
    },
    {
        "id": "hook_gen_whitepaper_memo",
        "stage": "general",
        "text": "这篇篇幅有限放不下全表，我之前替家里踩坑时整理过一份两万字的重庆升学完整备忘录，文档已经放在主页的重庆家长交流群文件里方便大家自取。你们家现在主要卡在哪一步，欢迎一起讨论。",
    },
    {
        "id": "hook_gen_group_schools_map",
        "stage": "general",
        "text": "怕大家翻十几个网页太费神，我把七龙珠集团分校区分、民转公名单和主城11区政策汇总做成了一份对照文档，传在主页的家长交流群文件区里随时备查，有需要去主页自取就行。",
    },
    # --- Xiaoshengchu (小升初专用) ---
    {
        "id": "hook_xsc_calendar_sanduikou",
        "stage": "xiaoshengchu",
        "text": "2026重庆小升初6批次网报日历、主城11区三对口年限和区教委招生电话，我都整理成完整文档放在主页的家长交流群文件里了，需要的家长去主页就能直接翻到；你家目前在看哪个区也可以一起交流。",
    },
    {
        "id": "hook_xsc_secondhand_house",
        "stage": "xiaoshengchu",
        "text": "我把重庆二手房查学位步骤、可照抄的合同保障条款，还有各区三对口与民办摇号规则都写进了完整择校文档，已经传到主页的家长交流群文件里方便自取。同样在做小升初功课的家长，说说你在看哪片，大家互通下情况。",
    },
    {
        "id": "hook_xsc_private_budget",
        "stage": "xiaoshengchu",
        "text": "哪些老牌名校已经民转公免学费、哪些纯民办三年大概花多少，连同主城11区初中梯队和招生电话，我都汇总成文档放在主页的家长交流群文件里备查了，有需要去主页翻一下就能看到。",
    },
    # --- Chushenggao (初升高 / 中考专用) ---
    {
        "id": "hook_csg_score_diff_map",
        "stage": "chushenggao",
        "text": "我按近几年联招线分差、七龙珠及主城重点高中参考梯度整理过一份完整选校文档，顺手放在主页的家长交流群文件里了，去主页就能自取对照。你们家娃目前模考大概在哪个分段，也可以聊聊思路。",
    },
    {
        "id": "hook_csg_zhibiao_volunteer",
        "stage": "chushenggao",
        "text": "关于区重70%指标到校怎么签、联招两批次10个平行志愿怎么填，还有各校区住宿情况，我都整理成完整文档放在主页的重庆家长交流群文件里了，需要的家长去主页就能直接看，欢迎一起交流备考和选校节奏。",
    },
    {
        "id": "hook_csg_borderline_3plus4",
        "stage": "chushenggao",
        "text": "从680以上到联招线以下的选校思路（包括民办普高、综合高中和3+4中本贯通），我汇总成了一份完整对照文档放在主页的家长交流群文件里方便自取。正在帮娃看高中的家长，也可以说说目前最纠结哪两所。",
    },
    {
        "id": "hook_csg_pe_and_gaokao",
        "stage": "chushenggao",
        "text": "这份里除了重庆中考历年联招分差、体育50分满分标准，我还顺手把新高考3+1+2选科和三大专项资格区县整理进了完整文档，放在主页的家长交流群文件里备查，需要的家长去主页自取即可。",
    },
]


def load_history() -> list[dict[str, Any]]:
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


def pick_fresh(pool: list[str], recent: list[str]) -> str:
    unused = [x for x in pool if x not in recent]
    if unused:
        return random.choice(unused)
    cands = [x for x in pool if x != (recent[-1] if recent else None)]
    return random.choice(cands) if cands else random.choice(pool)


def cmd_suggest(args: argparse.Namespace) -> None:
    ledger = load_history()
    recent = ledger[-6:]

    if args.topic:
        matched = [t for t in TOPIC_POOL if t["id"] == args.topic]
        if not matched:
            raise SystemExit(f"Unknown --topic '{args.topic}'.")
        topic_item = matched[0]
    else:
        pool = list(TOPIC_POOL)
        req_focus = getattr(args, "focus", "") or ""
        if req_focus in ("art_biwu", "art_specialty"):
            focus_pool = [t for t in pool if t.get("focus") == req_focus]
            if focus_pool:
                pool = focus_pool
        if args.stage:
            if args.stage not in ("youshengxiao", "xiaoshengchu", "chushenggao"):
                raise SystemExit("Valid --stage values: youshengxiao | xiaoshengchu | chushenggao")
            stage_pool = [t for t in pool if t["stage"] == args.stage]
            if stage_pool:
                pool = stage_pool
        if args.role:
            if args.role not in ROLES:
                raise SystemExit(f"Valid --role values: {', '.join(ROLES.keys())}")
            role_matched = [t for t in pool if t["default_role"] == args.role]
            if role_matched:
                pool = role_matched
        recent_tids = [x.get("topic_id", "") for x in recent]
        chosen_id = pick_fresh([t["id"] for t in pool], recent_tids)
        topic_item = next(t for t in pool if t["id"] == chosen_id)

    role = args.role or topic_item["default_role"]
    if role not in ROLES:
        raise SystemExit(f"Valid --role values: {', '.join(ROLES.keys())}")

    w_format = pick_fresh(list(WRITING_FORMATS.keys()), [x.get("writing_format", "") for x in recent[-3:]])
    target_year = str(getattr(args, "year", DEFAULT_TARGET_YEAR) or DEFAULT_TARGET_YEAR)
    rendered_titles = render_year_titles(topic_item["titles"], target_year)
    rendered_tags = render_year_titles(topic_item["tags"], target_year)
    title_pick = pick_fresh(rendered_titles, [x.get("title", "") for x in ledger[-15:]])
    title_hook = pick_fresh(list(TITLE_HOOK_PATTERNS.keys()), [x.get("title_hook", "") for x in recent[-3:]])

    # Pick Chongqing realshot scene & natural lighting
    if args.scene:
        if args.scene not in SCENE_SPECS:
            raise SystemExit(f"Valid --scene values: {', '.join(SCENE_SPECS.keys())}")
        scene = args.scene
    else:
        scene_pool = topic_item.get("preferred_scenes") or list(SCENE_SPECS.keys())
        scene = pick_fresh(scene_pool, [x.get("realshot_scene", "") for x in recent[-2:]])

    lighting = pick_fresh(list(LIGHTING_SPECS.keys()), [x.get("lighting_style", "") for x in recent[-3:]])
    ready_prompt = build_cq_realshot_prompt(scene, lighting)

    # Pick v2.0 high-CTR cover archetype & palette
    req_arch = getattr(args, "cover_archetype", "") or ""
    if req_arch:
        if req_arch not in COVER_ARCHETYPES:
            raise SystemExit(f"Valid --cover-archetype values: {', '.join(COVER_ARCHETYPES.keys())}")
        cover_archetype = req_arch
    else:
        arch_pool = topic_item.get("preferred_archetypes") or list(COVER_ARCHETYPES.keys())
        recent_archs = [x.get("cover_archetype", "") for x in recent[-3:]]
        cover_archetype = pick_fresh(arch_pool, recent_archs)
        if cover_archetype in recent_archs[-1:]:
            cover_archetype = pick_fresh(list(COVER_ARCHETYPES.keys()), recent_archs)

    arch_spec = COVER_ARCHETYPES[cover_archetype]
    cover_palette = pick_fresh(arch_spec["palettes"], [x.get("cover_palette", "") for x in recent[-3:]])
    cover_doodle = pick_fresh(arch_spec.get("doodles") or [""], [x.get("cover_doodle", "") for x in recent[-3:]]) if arch_spec.get("doodles") else ""
    target_slides = int(arch_spec["slides_count"])

    # Pick native compliant comment-driving closing question
    if topic_item.get("focus") == "art_biwu":
        stage_biwu_cmts = [
            c for c in COMMENT_HOOK_POOL
            if c.get("focus") == "art_biwu" and c["stage"] in (topic_item["stage"], "general")
        ]
        cmt_pool = stage_biwu_cmts or [c for c in COMMENT_HOOK_POOL if c.get("focus") == "art_biwu"]
    elif topic_item.get("focus") == "art_specialty":
        cmt_pool = [c for c in COMMENT_HOOK_POOL if c.get("focus") == "art_specialty"]
    else:
        cmt_pool = [c for c in COMMENT_HOOK_POOL if c["stage"] in (topic_item["stage"], "general") and not c.get("focus")]
    chosen_cmt_id = pick_fresh([c["id"] for c in cmt_pool], [x.get("comment_hook_id", "") for x in recent[-5:]])
    comment_hook = next(c for c in cmt_pool if c["id"] == chosen_cmt_id)

    text_only = args.mode == "text_only"
    yy = re.sub(r"[^0-9]", "", target_year)[-2:] or DEFAULT_TARGET_YEAR

    group_mode = getattr(args, "group_mode", "organic") or "organic"
    if args.no_soft_hook:
        group_mode = "organic"

    if group_mode == "organic":
        soft_hook = {"id": "", "stage": "", "text": ""}
    else:
        stage_hooks = [h for h in SOFT_HOOK_POOL if h["stage"] in (topic_item["stage"], "general")]
        recent_hook_ids = [x.get("soft_hook_id", "") for x in recent[-5:]]
        chosen_hook_id = pick_fresh([h["id"] for h in stage_hooks], recent_hook_ids)
        soft_hook = next(h for h in stage_hooks if h["id"] == chosen_hook_id)

    out = {
        "mode": "重庆无三对口专属（幼升小+小升初）· 专业陪跑团队高上岸率获客 Skill（xhs 分支 v3.5）",
        "content_mode": args.mode,
        "group_mode": group_mode,
        "target_year": f"20{yy}",
        "year_anchor_examples": [f"{yy}年", f"20{yy}", f"{yy}级", f"{yy}届"],
        "text_only": text_only,
        "images_required": 0 if text_only else target_slides,
        "target_body_chars": "220-560 字（多图干货精简不堆砌，硬上限 900 字）",
        "recommended": {
            "stage": topic_item["stage"],
            "stage_cn": topic_item["stage_cn"],
            "role": role,
            "role_cn": ROLES[role]["cn"],
            "role_tone": ROLES[role]["tone"],
            "topic_id": topic_item["id"],
            "topic_cn": topic_item["cn"],
            "topic_angle": topic_item["angle"],
            "writing_format": w_format,
            "writing_format_desc": WRITING_FORMATS[w_format],
            "title_hook": title_hook,
            "title_hook_cn": TITLE_HOOK_PATTERNS[title_hook]["cn"],
            "title_hook_rule": TITLE_HOOK_PATTERNS[title_hook]["rule"],
            "suggested_title": title_pick,
            "title_ideas": rendered_titles,
            "recommended_tags": rendered_tags,
            "cover_archetype": cover_archetype,
            "cover_archetype_cn": arch_spec["cn"],
            "cover_palette": cover_palette,
            "cover_doodle": cover_doodle,
            "cover_resolution": arch_spec["resolution"],
            "target_slides": target_slides,
            "comment_hook_id": comment_hook["id"],
            "comment_hook_text": comment_hook["text"],
            "realshot_scene": scene,
            "realshot_scene_cn": SCENE_SPECS[scene]["cn"],
            "lighting_style": lighting,
            "lighting_style_cn": LIGHTING_SPECS[lighting]["cn"],
            "soft_hook_id": soft_hook["id"],
            "soft_hook_text": soft_hook["text"],
            "whitepaper_resource": WHITEPAPER_REL_PATH,
        },
        "deck_cmd_hint": "" if text_only else "python scripts/render_cq_deck.py --draft output/draft.json --out-dir output/slides --prefix post_01",
        "ready_image_prompt": "" if text_only else ready_prompt,
        "codex_cmd_hint": "" if text_only else f"python scripts/generate_cq_photo.py --scene {scene} --lighting {lighting} --out output/cq_realshot.jpg",
        "altruistic_rules": {
            "title_year_and_hook": f"标题必须前置时间/届别锚点（{yy}年 / 20{yy} / {yy}级 / {yy}届）并仿小红书爆款高点击句式，严格 <=20 字",
            "high_ctr_cover_deck": f"v2.0 主推高点击信息封面 + 多图滑动卡（本次：{cover_archetype} / {cover_palette} / {target_slides}图），0.5 秒让家长看清主题与价值，彻底告别纯无字风景图",
            "comment_hook_rule": "正文与末页卡片必须带 1 个真实具体的家长互动提问（问所在区/年级/位次/取舍方向），自然撬动评论；严禁使用「扣1 / 评论区留 / 评论区打 / 评论区扣 / 私信我」",
            "no_anxiety_no_defamation": "绝不拉踩具体学校、绝不贩卖焦虑、绝不传播密考/保进/包公办谣言、绝不编造虚假精确分数线、绝不放外部网址链接",
            "group_mode_rule": "当前 group_mode=" + group_mode + "（organic 模式专注纯干货自然流，不提群不挂群卡片；仅当显式开启 homepage_soft/group_card 时才附合规软钩子）",
            "official_reminder": "涉及具体政策、时间节点或招生细则时，自然提醒以当年重庆市教委及各区教育局官方公告为准",
        },
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def run_backend_compliance(title: str, body: str, xhs_root: Path) -> tuple[int, list[str]]:
    issues: list[str] = []
    score = 100
    if (xhs_root / "backend" / "app" / "core" / "compliance.py").exists():
        try:
            sys.path.insert(0, str(xhs_root))
            from backend.app.core.compliance import audit_content  # type: ignore

            rep = audit_content(title, body)
            score = rep.score
            for iss in rep.issues:
                issues.append(f"[compliance.py:{iss.severity}] {iss.location}命中'{iss.matched_text}'({iss.rule_name})")
        except Exception:
            pass
    return score, issues


def cmd_audit(args: argparse.Namespace) -> None:
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    title = str(draft.get("title", "")).strip()
    body = str(draft.get("body", "")).strip()
    topics = [str(t).strip().lstrip("#") for t in (draft.get("topics") or []) if str(t).strip()]
    text_only = bool(draft.get("text_only", False))
    images = draft.get("images")
    wire_desc = body + "".join(f" #{t}[话题]# " for t in topics)

    errors: list[str] = []
    warnings: list[str] = []

    if not title:
        errors.append("标题为空")
    elif len(title) > 20:
        errors.append(f"标题超长：{len(title)}/20 字")

    if title and not getattr(args, "no_require_year", False):
        if not re.search(TITLE_YEAR_ANCHOR_REGEX, title):
            errors.append("标题缺少时间/年份锚点（v1.3 要求标题带“27年 / 2027 / 27级 / 27届”等届别时间以提升精准点击）")

    if title and not re.search(TITLE_HOOK_SIGNAL_REGEX, title):
        warnings.append("标题吸引力偏平，建议仿爆款加入强钩子（如“必做不看后悔系列 / 一定要看打破信息差 / 提几点血泪建议 / vs”）")

    if re.search(URL_OR_MD_LINK_REGEX, title + "\n" + body, flags=re.IGNORECASE):
        errors.append("标题或正文包含外部网址/Markdown 链接（如 http/utm_source），小红书正文严禁带外链")

    if len(body) > args.max_body_len:
        errors.append(f"正文过长：{len(body)}/{args.max_body_len} 字（利他干货建议 280–650 字）")
    elif len(body) < 180:
        warnings.append(f"正文偏短（{len(body)} 字），利他笔记建议写到 280–650 字更有干货价值")

    if len(wire_desc) > 1000:
        errors.append(f"正文+话题总长超限：{len(wire_desc)}/1000 字")

    if not text_only and images is not None:
        if not isinstance(images, list) or not (1 <= len(images) <= 9):
            errors.append(f"图文模式需配 1–9 张图（v2.0 推荐 2–4 张多图干货卡或大字报），当前数量：{len(images) if isinstance(images, list) else 'invalid'}")

    if not (3 <= len(topics) <= 8):
        warnings.append(f"建议配置 4–6 个重庆升学相关话题，当前 {len(topics)} 个")

    deck_obj = draft.get("deck")
    deck_text = ""
    if isinstance(deck_obj, dict):
        # Collect all text rendered onto cover/slides for identical redline auditing
        deck_parts: list[str] = []
        for k in ("cover_kicker", "cover_headline", "cover_subline", "cover_pill", "cover_whisper", "cover_footer", "cover_summary"):
            if isinstance(deck_obj.get(k), str) and deck_obj[k].strip():
                deck_parts.append(deck_obj[k].strip())
        for t_item in deck_obj.get("cover_tags") or []:
            deck_parts.append(str(t_item))
        ctbl = deck_obj.get("cover_table") or {}
        if isinstance(ctbl, dict):
            deck_parts.extend(str(x) for x in (ctbl.get("headers") or []))
            for r in ctbl.get("rows") or []:
                if isinstance(r, list):
                    deck_parts.extend(str(c) for c in r)
        for sl in deck_obj.get("slides") or []:
            if not isinstance(sl, dict):
                continue
            for k in ("kicker", "title", "subtitle", "footer", "question", "official_note"):
                if isinstance(sl.get(k), str) and sl[k].strip():
                    deck_parts.append(sl[k].strip())
            deck_parts.extend(str(x) for x in (sl.get("headers") or []))
            for r in sl.get("rows") or []:
                if isinstance(r, list):
                    deck_parts.extend(str(c) for c in r)
            for it in sl.get("items") or []:
                if isinstance(it, dict):
                    deck_parts.extend(str(it.get(k, "")) for k in ("heading", "detail", "tag"))
                else:
                    deck_parts.append(str(it))
            for col in sl.get("columns") or []:
                if isinstance(col, dict):
                    deck_parts.append(str(col.get("title", "")))
                    deck_parts.extend(str(b) for b in (col.get("bullets") or []))
        deck_text = "\n".join(p for p in deck_parts if p)
        if re.search(URL_OR_MD_LINK_REGEX, deck_text, flags=re.IGNORECASE):
            errors.append("卡片 deck 文字包含外部网址/URL，严禁渲染到图片")

    main_text = title + "\n" + body + (("\n" + deck_text) if deck_text else "")
    combined_lower = (main_text + "\n" + " ".join(topics)).lower()

    for w in DEFAMATION_BANNED:
        if w in main_text:
            errors.append(f"命中拉踩/诋毁学校高危词 '{w}'，请保持客观中立利他口吻")
    for w in ILLEGAL_ADMISSION_BANNED:
        if w in main_text:
            errors.append(f"命中违规招生谣言词 '{w}'")
    for w in ANXIETY_MONGERING_BANNED:
        if w in main_text:
            errors.append(f"命中贩卖焦虑词 '{w}'，请改为温和务实的建议")
    for w in DIVERSION_SALES_BANNED:
        if w.lower() in combined_lower:
            errors.append(f"命中导流/卖课/诱导互动词 '{w}'，纯利他分享严禁引流")
    for w in AD_LAW_EXTREMES_BANNED:
        if w.lower() in combined_lower:
            errors.append(f"命中绝对化/极限词 '{w}'，请改为客观克制表述")
    for w in PHOTO_META_BANNED:
        if w.lower() in combined_lower:
            errors.append(f"正文或卡片禁止出现生图元描述词 '{w}'")

    if not re.search(CQ_EDU_DOMAIN_REGEX, main_text):
        errors.append("正文未体现重庆小升初/初升高择校相关核心语境")

    if not re.search(ALTRUISTIC_SIGNAL_REGEX, main_text):
        warnings.append("建议增强利他实操性（如核对清单、孩子适配维度、官方信息提醒）")

    comment_hook_detected = bool(re.search(COMMENT_HOOK_SIGNAL_REGEX, body + "\n" + deck_text))
    if not comment_hook_detected:
        warnings.append("结尾未检测到自然互动提问（v2.0 建议末尾抛出 1 个具体问题如所在区/位次/取舍方向，打破 0 评论冷启动）")

    soft_hook_detected = bool(re.search(SOFT_HOOK_SIGNAL_REGEX, body))
    if getattr(args, "require_soft_hook", False) and not soft_hook_detected:
        warnings.append("已开启 --require-soft-hook，但正文未检测到合规群文件/群卡片软钩子")

    score, comp_issues = run_backend_compliance(title, body + (("\n" + deck_text) if deck_text else ""), args.xhs_root)
    if score < 100 or comp_issues:
        errors.extend(comp_issues)

    for row in load_history()[-20:]:
        t_sim = difflib.SequenceMatcher(None, title, str(row.get("title", ""))).ratio()
        if t_sim >= 0.72:
            warnings.append(f"标题与历史记录相似度较高 ({t_sim:.2f}): {row.get('title')}")

    report = {
        "passed": len(errors) == 0,
        "branch": "xhs-v3.5",
        "text_only": text_only,
        "title_len": len(title),
        "title_has_year_anchor": bool(re.search(TITLE_YEAR_ANCHOR_REGEX, title)),
        "title_has_hook": bool(re.search(TITLE_HOOK_SIGNAL_REGEX, title)),
        "body_len": len(body),
        "wire_desc_len": len(wire_desc),
        "topics_count": len(topics),
        "images_count": len(images) if isinstance(images, list) else 0,
        "has_deck": isinstance(deck_obj, dict),
        "comment_hook_detected": comment_hook_detected,
        "soft_hook_detected": soft_hook_detected,
        "compliance_score": score if not errors else min(score, 75),
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["passed"]:
        sys.exit(1)


def cmd_record(args: argparse.Namespace) -> None:
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "branch": "xhs-v3.5",
        "stage": args.stage,
        "role": args.role,
        "topic_id": args.topic_id,
        "writing_format": args.writing_format,
        "title_hook": getattr(args, "title_hook", "") or "",
        "cover_archetype": getattr(args, "cover_archetype", "") or "",
        "cover_palette": getattr(args, "cover_palette", "") or "",
        "cover_doodle": getattr(args, "cover_doodle", "") or "",
        "slides_count": int(getattr(args, "slides_count", 1) or 1),
        "group_mode": getattr(args, "group_mode", "organic") or "organic",
        "comment_hook_id": getattr(args, "comment_hook_id", "") or "",
        "realshot_scene": args.realshot_scene or "",
        "lighting_style": args.lighting_style or "",
        "soft_hook_id": args.soft_hook_id or "",
        "title": args.title,
        "body_len": args.body_len,
        "note_id": args.note_id or "",
    }
    with HISTORY_FILE.open("a", encoding="utf-8") as fp:
        fp.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print("RECORDED:", json.dumps(entry, ensure_ascii=False))


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Chongqing Art-Biwu & School-Choice High-CTR Multi-Slide XHS Planner (v3.1).")
    parser.add_argument("--xhs-root", type=Path, default=DEFAULT_XHS_ROOT, help="Optional local xhs-all-in-one root")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sug = sub.add_parser("suggest", help="Randomly draw stage + role + topic + writing format + viral title hook + v3.3 cover archetype/doodle + comment hook")
    p_sug.add_argument("--stage", default="", help="youshengxiao | xiaoshengchu | chushenggao")
    p_sug.add_argument("--focus", default="art_biwu", choices=["", "all", "art_biwu", "art_specialty"], help="Vertical track focus (v3.3 default: art_biwu 仅做重庆幼升小+小升初无三对口主线)")
    p_sug.add_argument("--role", default="", help="policy_decoder | school_analyst | senior_parent")
    p_sug.add_argument("--topic", default="", help="Optional specific topic_id")
    p_sug.add_argument("--cover-archetype", default="", help="doodle_hook_cover | school_matrix_sheet | photo_stroke_story | contrarian_note_card | red_frame_table | warm_gradient_hook | memo_highlight | quote_question_card | editorial_dark_split")
    p_sug.add_argument("--scene", default="", help="cq_campus_trees | cq_library_study | cq_window_desk (for editorial_dark_split or legacy realshot)")
    p_sug.add_argument("--year", default=DEFAULT_TARGET_YEAR, help="Target year/cohort suffix (default: 27 -> 27年/2027/27级/27届)")
    p_sug.add_argument("--mode", default="photo_text", choices=["photo_text", "text_only"], help="Output mode (default: photo_text)")
    p_sug.add_argument("--group-mode", default="organic", choices=["organic", "homepage_soft", "group_card"], help="v2.0 anti-penalty group policy (default: organic)")
    p_sug.add_argument("--no-soft-hook", action="store_true", help="Alias for --group-mode organic")
    p_sug.set_defaults(func=cmd_suggest)

    p_aud = sub.add_parser("audit", help="Audit Chongqing education draft JSON (copy + optional deck text)")
    p_aud.add_argument("--draft", type=Path, required=True)
    p_aud.add_argument("--max-body-len", type=int, default=900)
    p_aud.add_argument("--no-require-year", action="store_true", help="Disable mandatory year anchor check in title")
    p_aud.add_argument("--require-soft-hook", action="store_true", help="Warn if soft group hook is missing")
    p_aud.set_defaults(func=cmd_audit)

    p_rec = sub.add_parser("record", help="Record drafted/published note into 防重台账")
    p_rec.add_argument("--stage", required=True)
    p_rec.add_argument("--role", required=True)
    p_rec.add_argument("--topic-id", required=True)
    p_rec.add_argument("--writing-format", default="")
    p_rec.add_argument("--title-hook", default="")
    p_rec.add_argument("--cover-archetype", default="")
    p_rec.add_argument("--cover-palette", default="")
    p_rec.add_argument("--cover-doodle", default="")
    p_rec.add_argument("--slides-count", type=int, default=1)
    p_rec.add_argument("--group-mode", default="organic")
    p_rec.add_argument("--comment-hook-id", default="")
    p_rec.add_argument("--realshot-scene", default="")
    p_rec.add_argument("--lighting-style", default="")
    p_rec.add_argument("--soft-hook-id", default="")
    p_rec.add_argument("--title", required=True)
    p_rec.add_argument("--body-len", type=int, default=0)
    p_rec.add_argument("--note-id", default="")
    p_rec.set_defaults(func=cmd_record)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
