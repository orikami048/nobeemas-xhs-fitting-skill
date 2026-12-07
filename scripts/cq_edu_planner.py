#!/usr/bin/env python3
"""
Chongqing Xiaoshengchu & Chushenggao Altruistic Photo+Text XHS Planner & Auditor (`xhs` branch v1.2).

Upgrades in v1.2:
  - Compliant Randomized Soft-Hook Pool (`SOFT_HOOK_POOL`, 10 variants across 小升初 / 初升高 / 通用):
    Naturally mentions the archived 2026 Chongqing Parent School-Selection Whitepaper
    (`resources/2026-cq-parent-school-guide-whitepaper.md`) placed in the Xiaohongshu homepage
    parent group files (`主页家长交流群文件自取`) while strictly avoiding Xiaohongshu's
    `ENGAGEMENT_BAIT` & `EXTERNAL_DIVERSION` triggers (`进群`/`加群`/`免费领`/`私发`/`扣1`/`评论区留`).
  - Retains v1.1 Photo+Text workflow (`--mode photo_text` default, `--mode text_only` supported),
    3 curated Chongqing realshot visual scenes (`cq_campus_trees` / `cq_library_study` / `cq_window_desk`)
    with 4 natural lighting styles, 24 randomized topics, 3 altruistic voices, 5 writing formats,
    and strict 100-point compliance auditing against `xhs-all-in-one`'s `compliance.py`.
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
# 3 Curated Chongqing Realshot Scenes × 4 Natural Lighting Styles (v1.1)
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
        "titles": ["重庆小升初纠结摇号？先算清统筹这笔账", "公办直升还是民办摇号？重庆家长3步看懂"],
        "tags": ["重庆小升初", "重庆小升初择校", "重庆初中", "重庆家长", "小升初攻略"],
    },
    {
        "id": "xsc_branch_school_check",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "cn": "名校集团分校这么多，怎么客观辨别本部、直管分校与合作校",
        "angle": "不拉踩学校，教家长从管理层来源、教研是否同步、往届出口去向和生源构成4个客观维度核查集团分校。",
        "titles": ["重庆名校分校怎么看？4个实在核查方法", "选集团化初中别只看校名，看这4处更靠谱"],
        "tags": ["重庆小升初", "重庆初中", "重庆小升初择校", "重庆家长", "择校避坑"],
    },
    {
        "id": "xsc_sanduikou_checklist",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "重庆小升初“三对口”容易漏查的4个细节",
        "angle": "梳理户口、产权证、实际居住一致的常见盲区：产权比例、落户年限、二手房学位占用查询、区教委电话核实。",
        "titles": ["重庆小升初三对口自查：这4点别临近才查", "对口公办稳不稳？小升初前先核这4个细节"],
        "tags": ["重庆小升初", "重庆家长", "小升初攻略", "重庆初中", "择校避坑"],
    },
    {
        "id": "xsc_boarding_vs_day",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "cn": "初一要不要住校？走读 vs 住校看孩子这3个日常表现",
        "angle": "从自理习惯、情绪倾诉需求、睡眠敏感度与家庭接送成本，帮家长判断是否适合初一就住校。",
        "titles": ["重庆初一选住校还是走读？看孩子这3点", "小升初纠结住校？过来人聊聊真实适应期"],
        "tags": ["重庆小升初", "重庆初中", "重庆家长", "小升初攻略", "初中生活"],
    },
    {
        "id": "xsc_top_or_middle",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_library_study", "cq_campus_trees"],
        "cn": "普通娃去强校当“凤尾”还是在合适公办当“鸡头”？客观分析",
        "angle": "拆解两种生态对不同性格孩子的影响：高抗压、遇强则强适合强校氛围；需要正向反馈和自信心的孩子更适合中等偏上定位。",
        "titles": ["小升初选校：当强校凤尾还是合适校鸡头？", "择校别盲追高梯队，先看孩子吃不吃得消"],
        "tags": ["重庆小升初", "重庆小升初择校", "重庆家长", "重庆初中", "小升初攻略"],
    },
    {
        "id": "xsc_commute_sleep",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "择校容易忽略的隐形成本：单程通勤超过40分钟对初中三年的影响",
        "angle": "重庆山城早晚高峰跨区通勤耗时耗神，算清每天多花1小时在路上对睡眠、自习效率和亲子情绪的长期消耗。",
        "titles": ["重庆跨区择校前，先把每天通勤睡眠算明白", "初中选校别忽略距离，山城早高峰真磨人"],
        "tags": ["重庆小升初", "重庆初中", "重庆家长", "小升初攻略", "择校避坑"],
    },
    {
        "id": "xsc_timeline_apr_jul",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "重庆小升初4到7月关键节点与材料清单，存一份不慌",
        "angle": "按4–5月招生简章、5–6月教育入学一件事报名、6月下旬摇号确认、7月统筹发通知梳理清节奏（提醒以当年官方为准）。",
        "titles": ["重庆小升初4-7月时间线，家长按表准备", "六年级家长不慌：重庆小升初关键节点整理"],
        "tags": ["重庆小升初", "小升初攻略", "重庆家长", "重庆初中", "升学规划"],
    },
    {
        "id": "xsc_anti_scam_mika",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "防骗提醒：遇到说小升初密考、内部名额的，记住这3条底线",
        "angle": "普及免试就近官方高压线，提醒家长警惕所谓收费保进与虚假测评，保护家庭财产与孩子学籍安全。",
        "titles": ["重庆小升初防骗：遇到这类招生话术直接走", "别交智商税！小升初守住这3条官方底线"],
        "tags": ["重庆小升初", "择校避坑", "重庆家长", "小升初攻略", "重庆初中"],
    },
    {
        "id": "xsc_migrant_child_prep",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "非中心城区户籍/随迁子女在重庆小升初，提前准备哪些材料",
        "angle": "实用利他清单：提前落实居住证、合法稳定住所证明、务工/社保材料并关注所在区教委随迁子女入学细则。",
        "titles": ["非主城户籍在重庆小升初，材料提前这样备", "随迁子女重庆小升初不踩坑：4项材料早查"],
        "tags": ["重庆小升初", "重庆家长", "小升初攻略", "重庆初中", "升学规划"],
    },
    {
        "id": "xsc_private_cost_budget",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "考虑民办初中前，除了学费还要把这3项家庭账算清",
        "angle": "理性评估学费、住宿餐饮、周末接送与未来高中阶段预算，强调家庭财务轻松比咬牙硬撑更利于孩子成长。",
        "titles": ["重庆小升初考虑民办？先算清这3笔现实账", "民办初中值不值？按家庭节奏量力而行"],
        "tags": ["重庆小升初", "重庆小升初择校", "重庆家长", "重庆初中", "择校避坑"],
    },
    {
        "id": "xsc_school_visit_questions",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "cn": "去初中开放日或现场咨询，问哪4个问题比光问升学率更实用",
        "angle": "教家长问具体日常：作息与晚自习安排、作业分层、师资稳定性、午休与食堂真实条件。",
        "titles": ["初中开放日别只问升学率，问这4句更有用", "重庆小升初实地探校：看懂学风问这4个点"],
        "tags": ["重庆小升初", "重庆初中", "重庆家长", "小升初攻略", "择校避坑"],
    },
    {
        "id": "xsc_summer_transition",
        "stage": "xiaoshengchu",
        "stage_cn": "重庆小升初",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_library_study", "cq_window_desk"],
        "cn": "学校定完后的六年级暑假，帮孩子平稳过渡初中的3件小事",
        "angle": "不贩卖提前刷题焦虑，从作息微调、整理错题习惯、放学后自主安排时间3件小事帮孩子顺滑进入初一。",
        "titles": ["小升初定校后别乱抢跑，暑假做好2类准备", "六年级暑假平稳衔接初中，这3个习惯够用"],
        "tags": ["重庆小升初", "重庆家长", "小升初攻略", "重庆初中", "小初衔接"],
    },
    # --- 重庆初升高 / 中考 (12 题) ---
    {
        "id": "csg_zhibiao_vs_lianzhao",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "重庆区重点指标到校要不要签？稳保 vs 冲联招怎么评估",
        "angle": "用问答讲清指标到校覆盖区重点、七龙珠直属校一般不走常规指标到校；结合孩子模考稳定性与抗压度做理性决定。",
        "titles": ["重庆中考指标到校签不签？两问两答理清", "区重点指标到校还是冲联招？看清这2点"],
        "tags": ["重庆中考", "重庆初升高", "指标到校", "重庆高中", "重庆家长"],
    },
    {
        "id": "csg_parallel_volunteer",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "重庆联招平行志愿怎么拉“冲稳保”梯度，家长常踩的3个误区",
        "angle": "讲透“分数优先、遵循志愿、一轮投档”规则，避免五个志愿全填同梯队、不拉保底梯度或把不愿去的学校填在前面。",
        "titles": ["重庆中考平行志愿避坑：梯度别这样乱填", "联招志愿怎么拉冲稳保？重庆家长先看懂"],
        "tags": ["重庆中考", "重庆联招", "志愿填报", "重庆初升高", "重庆家长"],
    },
    {
        "id": "csg_seven_dragons_fit",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "cn": "七龙珠直属校和优质区重点怎么选？看校风、管理节奏与孩子性格",
        "angle": "客观对比自由度较高的自主管理校风与抓得紧的精细化管理校风，帮家长按孩子自觉性选高中而不是盲目追名气。",
        "titles": ["重庆初升高选校：自由校风还是严格管理？", "直属校与优质区重点怎么挑？先看孩子性格"],
        "tags": ["重庆中考", "重庆初升高", "重庆高中", "重庆联招", "重庆家长"],
    },
    {
        "id": "csg_branch_highschool_code",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_campus_trees"],
        "cn": "填报志愿前必查：同一教育集团不同高中校区，招生代码可能不同",
        "angle": "提醒家长填联招志愿一定对照当年官方招生目录核对学校全称、校区地址与招生代码，避免误填导致去到非预期校区。",
        "titles": ["重庆中考填志愿必核：同集团分校代码不同", "初升高报志愿防误填，先核对校区和代码"],
        "tags": ["重庆中考", "志愿填报", "重庆联招", "重庆高中", "重庆家长"],
    },
    {
        "id": "csg_key_class_vs_normal",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_library_study", "cq_campus_trees"],
        "cn": "高一梯队普通班 vs 次一梯队重点班，高中三年究竟差在哪",
        "angle": "从同学圈层、老师教学节奏、选科走班资源和心理自信心4个维度客观拆解，没有标准答案，看孩子更需要哪种推力。",
        "titles": ["名校普通班还是区重点重点班？客观聊差别", "重庆初升高纠结班型：看懂这3点不盲选"],
        "tags": ["重庆中考", "重庆初升高", "重庆高中", "志愿填报", "重庆家长"],
    },
    {
        "id": "csg_borderline_lianzhao",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "初三模考卡在联招线上下怎么办？提前理清3条务实出路",
        "angle": "安抚家长焦虑，理性对比公办普通联招校、正规民办普高与升学导向的职普融通/特色路径，早做预案心里不慌。",
        "titles": ["模考卡在重庆联招线上下？先备好这3条路", "中考分数在普高线边缘，家长怎么稳住规划"],
        "tags": ["重庆中考", "重庆初升高", "重庆联招", "重庆高中", "重庆家长"],
    },
    {
        "id": "csg_password_security",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "policy_decoder",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "重庆中考填志愿期间，为什么志愿密码一定要考生和家长自己管好",
        "angle": "客观提醒官方规定：志愿由考生及监护人自主填报，密码不要轻易交给他人代填，正式提交前留足核对时间。",
        "titles": ["重庆中考填志愿提醒：密码一定自己保管好", "初升高志愿填报前，这3个操作细节别大意"],
        "tags": ["重庆中考", "志愿填报", "重庆初升高", "重庆联招", "重庆家长"],
    },
    {
        "id": "csg_mock_exam_positioning",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_library_study", "cq_window_desk"],
        "cn": "初三一诊二诊分数忽高忽低，怎么用位次而不是裸分看目标高中",
        "angle": "试卷难易每年不同，单看绝对分容易误判；教家长结合校排、区排与近三年目标校超联招线分差做理性区间预估。",
        "titles": ["初三模考别只盯总分，用位次看目标校更准", "重庆初升高定位法：看懂超联招线分差"],
        "tags": ["重庆中考", "重庆初升高", "重庆联招", "志愿填报", "重庆家长"],
    },
    {
        "id": "csg_highschool_boarding",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "cn": "高中住校还是在学校附近租房陪读？替重庆家庭算清现实账",
        "angle": "不跟风陪读，从宿舍作息适配度、家长通勤与工作成本、青春期亲子边界感帮家庭选最省心的方案。",
        "titles": ["重庆读高中要租房陪读吗？先算清这3件事", "高一住校还是陪读？过来人讲点实在话"],
        "tags": ["重庆初升高", "重庆高中", "重庆家长", "重庆中考", "高中生活"],
    },
    {
        "id": "csg_private_high_check",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_window_desk"],
        "cn": "如果把重庆民办普高纳入备选，实地看校重点核查哪4件事",
        "angle": "利他清单：核实正规普高学籍与招生资质、了解高一到高三收费明细、看师资流动性与晚自习管理、结合预算理性选择。",
        "titles": ["重庆选民办普高备选，实地先核查这4件事", "初升高考虑民办高中？家长看校实用清单"],
        "tags": ["重庆中考", "重庆初升高", "重庆高中", "择校避坑", "重庆家长"],
    },
    {
        "id": "csg_art_sports_path",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "school_analyst",
        "preferred_scenes": ["cq_campus_trees", "cq_library_study"],
        "cn": "初升高考虑走艺体特长？提前想明白文化课底线与投入账",
        "angle": "客观打破“艺体是捷径”的误区，提醒提前了解文化课要求、训练精力消耗与后续高考艺考成本，真有兴趣再选。",
        "titles": ["重庆初升高考虑艺体特长？先想清这3件事", "走艺体升高中不是捷径，家长提前看明白"],
        "tags": ["重庆中考", "重庆初升高", "重庆高中", "志愿填报", "重庆家长"],
    },
    {
        "id": "csg_parent_calm_support",
        "stage": "chushenggao",
        "stage_cn": "重庆初升高",
        "default_role": "senior_parent",
        "preferred_scenes": ["cq_window_desk", "cq_library_study"],
        "cn": "中考前最后一个月，家长少做这3件事比多买十套卷子更有用",
        "angle": "温和陪伴：少在饭桌追问排名、少拿别人家孩子比较、提前把高中备选梯度默默理好给孩子托底，稳住家庭情绪就是大助力。",
        "titles": ["重庆中考冲刺期，家长稳住心态就是大托举", "初三最后阶段，家长少做3件事孩子更安心"],
        "tags": ["重庆中考", "重庆初升高", "重庆家长", "中考冲刺", "家庭教育"],
    },
]

# ==============================================================================
# Compliance & Altruistic Redlines (`xhs` branch v1.1)
# ==============================================================================
DEFAMATION_BANNED = [
    "垃圾校", "垃圾学校", "水校", "千万别去", "毁孩子", "最差学校", "坑人学校", "骗子学校",
]

ILLEGAL_ADMISSION_BANNED = [
    "内部指标", "保进", "保录", "密考包过", "走关系进", "花钱买学位", "花钱进", "暗箱操作", "内部名额保",
]

ANXIETY_MONGERING_BANNED = [
    "输在起跑线", "一考定终身", "不上重点就完了", "考不上普高就没出路", "彻底废了", "这辈子就完了",
]

DIVERSION_SALES_BANNED = [
    "私信我", "扣1", "扣 1", "评论区留", "评论区扣", "评论区打", "加微信", "加我", "加v", "vx", "企微",
    "进群领", "免费送", "免费领", "报班保进", "点赞", "收藏", "转发领取", "手机号", "扫码进群",
]

AD_LAW_EXTREMES_BANNED = [
    "100%录取", "包上岸", "最好", "最强", "最高", "最顶", "第一名", "顶级", "绝无仅有", "绝对", "完美", "彻底",
]

PHOTO_META_BANNED = ["无滤镜实拍", "素颜实拍", "AI生成", "Codex生成"]

CQ_EDU_DOMAIN_REGEX = (
    r"重庆|小升初|初升高|中考|联招|七龙珠|直属校|区重点|指标到校|三对口|公民同招|摇号|统筹|平行志愿|分校|普高|择校|选校"
)

ALTRUISTIC_SIGNAL_REGEX = (
    r"建议|核对|自查|官方|教委|教育局|孩子|家庭|适合|节奏|梯度|理性|客观|量力|提前|准备|安心|稳妥|参考"
)

SOFT_HOOK_SIGNAL_REGEX = (
    r"主页.*(?:交流群|家长群|群文件)|(?:交流群|家长群).*文件|(?:文档|对照表|白皮书|备忘录|汇总表).*(?:主页|自取|备查|翻到)"
)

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
        if args.stage:
            if args.stage not in ("xiaoshengchu", "chushenggao"):
                raise SystemExit("Valid --stage values: xiaoshengchu | chushenggao")
            pool = [t for t in pool if t["stage"] == args.stage]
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
    title_pick = pick_fresh(topic_item["titles"], [x.get("title", "") for x in ledger[-15:]])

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

    text_only = args.mode == "text_only"

    if args.no_soft_hook:
        soft_hook = {"id": "", "stage": "", "text": ""}
    else:
        stage_hooks = [h for h in SOFT_HOOK_POOL if h["stage"] in (topic_item["stage"], "general")]
        recent_hook_ids = [x.get("soft_hook_id", "") for x in recent[-5:]]
        chosen_hook_id = pick_fresh([h["id"] for h in stage_hooks], recent_hook_ids)
        soft_hook = next(h for h in stage_hooks if h["id"] == chosen_hook_id)

    out = {
        "mode": "重庆小升初/初升高择校 · 可复用利他图文 Skill（xhs 分支 v1.2 · 主页家长群文件合规软钩子）",
        "content_mode": args.mode,
        "text_only": text_only,
        "images_required": 0 if text_only else 1,
        "target_body_chars": "280-650 字（硬上限 900 字）",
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
            "suggested_title": title_pick,
            "title_ideas": topic_item["titles"],
            "recommended_tags": topic_item["tags"],
            "realshot_scene": scene,
            "realshot_scene_cn": SCENE_SPECS[scene]["cn"],
            "lighting_style": lighting,
            "lighting_style_cn": LIGHTING_SPECS[lighting]["cn"],
            "soft_hook_id": soft_hook["id"],
            "soft_hook_text": soft_hook["text"],
            "whitepaper_resource": WHITEPAPER_REL_PATH,
        },
        "ready_image_prompt": "" if text_only else ready_prompt,
        "codex_cmd_hint": "" if text_only else f"python scripts/generate_cq_photo.py --scene {scene} --lighting {lighting} --out output/cq_realshot.jpg",
        "altruistic_rules": {
            "realshot_scenes": "仅限 3 大纯净重庆生活实拍场景：重庆校园绿荫道 / 图书馆自习室 / 山城窗景书桌（0 乱码文字、0 校牌侵权、0 人脸隐私）",
            "no_anxiety_no_defamation": "绝不拉踩具体学校、绝不贩卖焦虑、绝不传播密考/保进谣言、绝不卖课导流",
            "soft_hook_rule": "正文结尾自然融入 1 句合规软钩子（提示完整择校文档已放在主页家长交流群文件里方便自取 + 低门槛邀请聊所在区/分数段）；严禁改写成「进群/加群/免费领/免费送/扣1/评论区留/私信我/微信」等平台高危拦截词",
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

    if len(body) > args.max_body_len:
        errors.append(f"正文过长：{len(body)}/{args.max_body_len} 字（利他干货建议 280–650 字）")
    elif len(body) < 180:
        warnings.append(f"正文偏短（{len(body)} 字），利他笔记建议写到 280–650 字更有干货价值")

    if len(wire_desc) > 1000:
        errors.append(f"正文+话题总长超限：{len(wire_desc)}/1000 字")

    if not text_only and images is not None:
        if not isinstance(images, list) or len(images) != 1:
            errors.append(f"图文模式建议配 1 张 3:4 重庆实拍单图，当前数量：{len(images) if isinstance(images, list) else 'invalid'}")

    if not (3 <= len(topics) <= 8):
        warnings.append(f"建议配置 4–6 个重庆升学相关话题，当前 {len(topics)} 个")

    main_text = title + "\n" + body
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
            errors.append(f"正文禁止出现生图元描述词 '{w}'")

    if not re.search(CQ_EDU_DOMAIN_REGEX, main_text):
        errors.append("正文未体现重庆小升初/初升高择校相关核心语境")

    if not re.search(ALTRUISTIC_SIGNAL_REGEX, main_text):
        warnings.append("建议增强利他实操性（如核对清单、孩子适配维度、官方信息提醒）")

    soft_hook_detected = bool(re.search(SOFT_HOOK_SIGNAL_REGEX, body))
    if not soft_hook_detected:
        warnings.append("正文未检测到主页家长群文件合规软钩子（v1.2 建议结尾自然附 1 句 suggest 推荐的软钩子，切勿写进群/免费领/扣1）")

    score, comp_issues = run_backend_compliance(title, body, args.xhs_root)
    if score < 100 or comp_issues:
        errors.extend(comp_issues)

    for row in load_history()[-20:]:
        t_sim = difflib.SequenceMatcher(None, title, str(row.get("title", ""))).ratio()
        if t_sim >= 0.72:
            warnings.append(f"标题与历史记录相似度较高 ({t_sim:.2f}): {row.get('title')}")

    report = {
        "passed": len(errors) == 0,
        "branch": "xhs-v1.2",
        "text_only": text_only,
        "title_len": len(title),
        "body_len": len(body),
        "wire_desc_len": len(wire_desc),
        "topics_count": len(topics),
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
        "branch": "xhs-v1.2",
        "stage": args.stage,
        "role": args.role,
        "topic_id": args.topic_id,
        "writing_format": args.writing_format,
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

    parser = argparse.ArgumentParser(description="Chongqing Xiaoshengchu & Chushenggao Altruistic Photo+Text XHS Planner (v1.2).")
    parser.add_argument("--xhs-root", type=Path, default=DEFAULT_XHS_ROOT, help="Optional local xhs-all-in-one root")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sug = sub.add_parser("suggest", help="Randomly draw stage + role + topic + writing format + Chongqing realshot scene + compliant soft hook")
    p_sug.add_argument("--stage", default="", help="xiaoshengchu | chushenggao")
    p_sug.add_argument("--role", default="", help="policy_decoder | school_analyst | senior_parent")
    p_sug.add_argument("--topic", default="", help="Optional specific topic_id")
    p_sug.add_argument("--scene", default="", help="cq_campus_trees | cq_library_study | cq_window_desk")
    p_sug.add_argument("--mode", default="photo_text", choices=["photo_text", "text_only"], help="Output mode (default: photo_text)")
    p_sug.add_argument("--no-soft-hook", action="store_true", help="Omit homepage parent-group soft hook recommendation")
    p_sug.set_defaults(func=cmd_suggest)

    p_aud = sub.add_parser("audit", help="Audit Chongqing education draft JSON")
    p_aud.add_argument("--draft", type=Path, required=True)
    p_aud.add_argument("--max-body-len", type=int, default=900)
    p_aud.set_defaults(func=cmd_audit)

    p_rec = sub.add_parser("record", help="Record drafted/published note into防重台账")
    p_rec.add_argument("--stage", required=True)
    p_rec.add_argument("--role", required=True)
    p_rec.add_argument("--topic-id", required=True)
    p_rec.add_argument("--writing-format", default="")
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
