#!/usr/bin/env python3
"""
Body-Sculpting Pro Advisor Skill Planner & Compliance Auditor (Pro Branch v1.2).

Upgrades in v1.2:
  - Added 3 distinct Account Personas (`--persona`):
      1. `measurer`   (量体师):围度数据、胸底盘/腰臀差/肩宽、精准分码配码逻辑
      2. `designer`   (设计师):打版剪裁、受力分区、防卷边/无骨走线/透气网孔面料工艺与价格拆解
      3. `body_coach` (身材老师):日常作息（久坐/带娃/穿搭）、松紧误区、拨调手法与长期穿得住陪伴
  - Expanded topic pool far beyond "背夹款 vs 腰夹款":
      24 distinct female body-sculpting / shaping innerwear sub-topics (8 per persona) covering
      分码配比、高腰平角裤防卷边、文胸侧比/空杯跑杯、无骨走线与透气网孔、连体 vs 分体、
      穿戴松紧误区与拨调手法、产后温和恢复、春夏闷热防吃灰、洗护保型、以及背夹/腰夹选款。
  - Each account persona randomly rotates across its own topic pool, 5 writing formats, 5 anchor
    focuses, and 5D visual prompts with per-persona anti-duplication history tracking.
  - Lifted the v1.1 hard audit gate requiring every post to mention 背夹/腰夹; replaced with
    broader female body-sculpting domain relevance check while keeping 100% of compliance,
    anti-fake-buyer, brand-free, female-only, and flexible-budget redlines intact.

Subcommands:
  suggest : Draw fresh persona + expanded sub-topic + randomized writing_format + anchor_focus + 5D visual prompt
  audit   : Validate Pro v1.2 draft JSON (domain check + anti-fake-buyer + compliance + live XHS topics)
  record  : Record published Pro note metadata (including persona & topic_id) into history/published_log.jsonl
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

# ==============================================================================
# 1. Account Personas (3 Distinct Voices for Multi-Account Matrix)
# ==============================================================================
PERSONAS: dict[str, dict[str, Any]] = {
    "measurer": {
        "cn": "量体师",
        "tone": "严谨务实、数据感强、拿软尺说话（下胸围/腰节线/腰臀差/胸底盘/大腿根围），直击按体重盲买通码的痛点",
        "preferred_anchors": ["service_only", "comfort_and_service", "comfort_only"],
        "default_tags": ["体雕", "体雕衣", "梨形身材穿搭", "大胸显瘦", "内衣分享", "收腹内搭"],
    },
    "designer": {
        "cn": "设计师",
        "tone": "内衣打版与面料工艺视角、理性审美，擅长拆解剪裁受力分区、无骨走线、防卷边工艺、六角透气网孔与价位成本真相",
        "preferred_anchors": ["comfort_and_budget", "budget_flexible", "comfort_only"],
        "default_tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "旗袍穿搭"],
    },
    "body_coach": {
        "cn": "身材老师",
        "tone": "温柔有温度、无焦虑感、懂女性日常作息（上班伏案/居家带娃/聚餐穿搭），强调穿得住、松紧适度、拨调手法与长期陪伴",
        "preferred_anchors": ["comfort_and_service", "comfort_only", "comfort_and_budget"],
        "default_tags": ["体雕", "体雕衣", "久坐", "全职妈妈", "产后穿搭", "职场穿搭"],
    },
}

# ==============================================================================
# 2. Expanded Pro Dimensions (v1.1 6 Core + v1.2 4 Expanded = 10 Dimensions)
# ==============================================================================
PRO_DIMENSIONS: dict[str, dict[str, Any]] = {
    "by_body_type": {
        "cn": "从体型与围度角度选款（苹果/梨形/圆肩厚背/大胸副乳/腰臀差）",
        "guidance": "结合真实身形比例选款与分码，既可对比背夹/腰夹，也可展开梨形上下分码、胸底盘适配等",
        "tags": ["体雕", "体雕衣", "梨形身材穿搭", "微胖穿搭", "大胸显瘦", "显瘦内搭"],
    },
    "by_fabric": {
        "cn": "从面料与舒适度角度选款（亲肤不刺人/高弹透气网孔/防卷边走线）",
        "guidance": "衣服要穿得久才有效果：重点拆解六角透气网孔、内衬走线贴肤度、坐下防卷边回弹",
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "微胖穿搭"],
    },
    "by_budget": {
        "cn": "从经济条件角度选款（丰俭由人：效果与价格无直接关系）",
        "guidance": "经济条件一般选几百块剪裁合身的款一样能穿；预算宽裕优先为更亲肤柔软、透气不刺人的好面料买单",
        "tags": ["体雕", "体雕衣", "内衣分享", "收腹内搭", "显瘦内搭", "腰夹"],
    },
    "by_scene": {
        "cn": "从女性高频穿搭场景选款（旗袍/修身针织裙/真丝衬衫/礼服/聚餐）",
        "guidance": "聚焦女性日常外衣搭配痛点：防后背勒痕、防蕾丝透印、侧面平整顺滑、聚餐不顶胃",
        "tags": ["体雕", "体雕衣", "旗袍穿搭", "修身连衣裙", "显瘦内搭", "内衣分享"],
    },
    "by_occupation_sitting": {
        "cn": "从工作性质选款（久坐8小时上班族/伏案/开车）",
        "guidance": "围绕久坐含胸圆肩、小肚子堆叠、顶胃卡肋骨与办公室全天透气舒适度给出选款与穿戴建议",
        "tags": ["体雕", "体雕衣", "久坐", "职场穿搭", "收腹内搭", "显瘦内搭"],
    },
    "by_housewife": {
        "cn": "全职家庭主妇 / 居家带娃做家务怎么选",
        "guidance": "抱娃做饭擦地弯腰抬手多，重点讲零肩臂束缚、穿脱省事、产后温和托腹与出汗不刺皮肤",
        "tags": ["体雕", "体雕衣", "全职妈妈", "宝妈穿搭", "产后穿搭", "腰夹"],
    },
    "by_sizing_fit": {
        "cn": "量体配码与尺码避坑（软尺量法/分码配比/空杯跑杯/卡裆卡胯）",
        "guidance": "拆解为什么不能按体重盲买通码：讲清上下围、腰臀差、腰长与1对1量体配码的价值",
        "tags": ["体雕", "体雕衣", "内衣分享", "梨形身材穿搭", "大胸显瘦", "收腹内搭"],
    },
    "by_craft_care": {
        "cn": "打版结构与洗护保型（防卷边剪裁/无骨平缝/连体vs分体/手洗保型）",
        "guidance": "从服装设计视角拆解斜向网纱、加宽侧比、U型美背、防滑裤脚及高弹面料日常洗护延长寿命",
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "背夹"],
    },
    "by_wearing_habits": {
        "cn": "日常穿戴误区与体态习惯（松紧度/拨调手法/每日穿戴时长/春夏防吃灰）",
        "guidance": "纠偏“越紧越管用”的误区，讲解正确穿戴拨调顺序、呼吸自在度与温和长期坚持",
        "tags": ["体雕", "体雕衣", "产后穿搭", "职场穿搭", "内衣分享", "显瘦内搭"],
    },
    "by_garment_types": {
        "cn": "多元单品与组合选款（文胸/腰夹/背夹/高腰平角裤/分体vs连体）",
        "guidance": "不局限于单一二选一，按需求自由讲解文胸承托、平角裤收胯、分体灵活度、连体顺滑度或背夹/腰夹对比",
        "tags": ["体雕", "体雕衣", "背夹", "腰夹", "内衣分享", "收腹内搭"],
    },
}

# ==============================================================================
# 3. Wide Randomized Topic Pool (24 Sub-Topics: 8 per Persona)
# ==============================================================================
TOPIC_POOL: list[dict[str, Any]] = [
    # --- Persona 1: 量体师 (measurer) ---
    {
        "id": "m_pear_split_sizing",
        "persona": "measurer",
        "dimension": "by_sizing_fit",
        "cn": "梨形腰臀差大：为什么别硬穿通码，上下分码配高腰平角裤",
        "angle": "量体师拿软尺测腰臀差发现：同体重腰臀差不同，硬买通码不是卡胯压臀就是腰部松垮，腰腹与高腰平角裤分开配码才贴合。",
        "titles": [
            "量体师提醒：腰臀差大的姐妹别硬穿通码",
            "梨形身材买塑形内搭总卡胯？问题出在通码",
        ],
        "tags": ["体雕", "体雕衣", "梨形身材穿搭", "收腹内搭", "内衣分享", "显瘦内搭"],
    },
    {
        "id": "m_home_measuring_guide",
        "persona": "measurer",
        "dimension": "by_sizing_fit",
        "cn": "居家软尺自测围度：下胸围、腰节线、臀围怎么量才准",
        "angle": "教姐妹用一把软尺量准下胸围、自然腰最细处与臀部最丰满处，避免站姿吸气或尺带歪斜导致买错码。",
        "titles": [
            "量体师教自测：量准这3个围度选码不翻车",
            "别再按体重挑体雕了！软尺自测3步看懂码",
        ],
        "tags": ["体雕", "体雕衣", "内衣分享", "微胖穿搭", "显瘦内搭", "收腹内搭"],
    },
    {
        "id": "m_cup_band_fit",
        "persona": "measurer",
        "dimension": "by_sizing_fit",
        "cn": "大胸/微胖穿文胸体雕总空杯、压胸、跑杯、肩带滑落排查",
        "angle": "从胸底盘宽窄和下胸围松紧度拆解空杯与压胸根源：很多时候不是胸型问题，而是底围偏大、罩杯容积没对齐。",
        "titles": [
            "量体师排查：穿内搭总空杯跑杯，多半量错码",
            "大胸穿塑形文胸总压胸？看懂胸底盘别盲拍",
        ],
        "tags": ["体雕", "体雕衣", "大胸显瘦", "内衣分享", "副乳", "显瘦内搭"],
    },
    {
        "id": "m_underarm_side_fit",
        "persona": "measurer",
        "dimension": "by_body_type",
        "cn": "副乳和后背勒痕：到底是侧比太窄还是底围买小了",
        "angle": "帮人量体时常见误区：以为把底围买紧就能收副乳，结果反而勒出几道印；关键是加宽侧比高度与后背承托宽度匹配上围。",
        "titles": [
            "量体师拆误区：副乳勒出印，不是越紧越收",
            "后背总被内衣勒出断层？量体师看这2个尺寸",
        ],
        "tags": ["体雕", "体雕衣", "副乳", "大胸显瘦", "内衣分享", "显瘦内搭"],
    },
    {
        "id": "m_postpartum_rib_belly",
        "persona": "measurer",
        "dimension": "by_sizing_fit",
        "cn": "产后肋骨偏宽+小腹松垮：量体怎么避开顶胃卡肋骨",
        "angle": "产后妈妈上腹围和下胸围变化大，只看产前旧尺码容易顶胃难受；按当下上腹与下腹围度配软弹收腹内搭更穿得住。",
        "titles": [
            "产后按孕前码买体雕总顶胃？量体师支招",
            "量体师实话：产后挑收腹内搭先量上腹围",
        ],
        "tags": ["体雕", "体雕衣", "产后穿搭", "宝妈穿搭", "收腹内搭", "内衣分享"],
    },
    {
        "id": "m_short_long_torso",
        "persona": "measurer",
        "dimension": "by_garment_types",
        "cn": "腰长偏短/偏长怎么选连体款 vs 分体款，不卡裆不堆褶",
        "angle": "同样身高162cm，躯干腰长能差出好几厘米：腰长偏长硬穿均码连体容易扯肩卡裆，腰长偏短容易腰腹堆褶，分体配码更灵活。",
        "titles": [
            "同身高穿连体款却卡裆？量体师看的是腰长",
            "连体体雕和分体怎么选？量体师教你量腰长",
        ],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "微胖穿搭", "收腹内搭"],
    },
    {
        "id": "m_body_type_back_waist",
        "persona": "measurer",
        "dimension": "by_body_type",
        "cn": "量体围度定款：上围厚背副乳选背夹，腰腹突出选腰夹",
        "angle": "从围度比例快速分流背夹款与腰夹款，说明同样体型仍需看胸底盘与腰臀差做1对1精准配码。",
        "titles": [
            "量体师看围度：选背夹还是腰夹，一眼分清",
            "按身形数据选体雕：背夹腰夹千万别买反",
        ],
        "tags": ["体雕", "体雕衣", "背夹", "腰夹", "梨形身材穿搭", "大胸显瘦"],
    },
    {
        "id": "m_thigh_shorts_fit",
        "persona": "measurer",
        "dimension": "by_body_type",
        "cn": "大腿根有肉、假胯宽：挑高腰平角裤怎么量腿围才不勒痕",
        "angle": "很多人穿修身裙露裤痕或勒出大腿一圈肉，是漏量了大腿根围度；按臀围+腿围配斜网纱高弹平角裤才能顺平假胯宽。",
        "titles": [
            "穿修身裙露裤痕勒大腿？量体师看漏了腿围",
            "假胯宽挑高腰平角裤：这2个围度要对齐",
        ],
        "tags": ["体雕", "体雕衣", "梨形身材穿搭", "修身连衣裙", "显瘦内搭", "内衣分享"],
    },
    # --- Persona 2: 设计师 (designer) ---
    {
        "id": "d_anti_roll_seams",
        "persona": "designer",
        "dimension": "by_fabric",
        "cn": "拆解内搭总卷边、磨红刺皮肤的3处剪裁与走线细节",
        "angle": "从打版工艺看内衬平缝走线、腰头与平角裤脚防卷剪裁（加宽蕾丝平口/斜向网纱），自然带出丰俭由人预算观。",
        "titles": [
            "设计师拆解：内搭总卷边刺皮肤，看这3处",
            "塑形裤一坐就卷成绳？内衣设计师讲透剪裁",
        ],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "微胖穿搭"],
    },
    {
        "id": "d_mesh_breathability",
        "persona": "designer",
        "dimension": "by_fabric",
        "cn": "春夏穿体雕闷不闷汗？六角高弹网孔 vs 密织面料透气拆解",
        "angle": "从面料织法讲透为什么同样有支撑力，有的穿一小时闷出汗疹、有的透气清爽；衣服穿得久才有效，透气度决定留存率。",
        "titles": [
            "设计师聊面料：体雕闷不闷汗看懂网孔织法",
            "夏天穿塑形内搭怕捂汗？挑面料认准这细节",
        ],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "职场穿搭"],
    },
    {
        "id": "d_pricing_craft_truth",
        "persona": "designer",
        "dimension": "by_budget",
        "cn": "体雕几百块和几千块差在哪？设计师讲透版型与面料成本",
        "angle": "坦诚辟谣：线条修饰效果和价格无直接关系；几百块剪裁工整的合身款一样能穿，预算宽裕多花的是亲肤柔软度与细腻网孔工艺。",
        "titles": [
            "设计师说大实话：体雕几百和几千差在哪？",
            "体雕越贵越管用吗？从面料成本讲透预算",
        ],
        "tags": ["体雕", "体雕衣", "内衣分享", "收腹内搭", "显瘦内搭", "腰夹"],
    },
    {
        "id": "d_bra_side_u_back",
        "persona": "designer",
        "dimension": "by_craft_care",
        "cn": "文胸加宽侧比、U型高背和宽肩带的承托力学，为什么外穿显薄",
        "angle": "拆解好版型文胸如何通过宽侧比与高后背分散肩颈压力、抚平背肉断层，穿修身针织衫侧面看起来自然利落。",
        "titles": [
            "大胸穿针织衫显厚？设计师拆解侧比和背片",
            "设计师讲结构：为什么宽肩带高背款更显薄",
        ],
        "tags": ["体雕", "体雕衣", "大胸显瘦", "副乳", "显瘦内搭", "内衣分享"],
    },
    {
        "id": "d_dress_invisible_pairing",
        "persona": "designer",
        "dimension": "by_scene",
        "cn": "穿真丝衬衫、旗袍、修身针织裙怎么避开蕾丝透印和后背断层",
        "angle": "从外衣面料克重与垂坠感出发，教女性挑平纹细蕾丝/光滑网纱拼接内搭，外穿贴身浅色裙装顺滑不显花纹凹凸。",
        "titles": [
            "穿真丝和旗袍怕透内衣印？设计师教你挑款",
            "修身针织裙显勒痕？内搭剪裁避开这2个坑",
        ],
        "tags": ["体雕", "体雕衣", "旗袍穿搭", "修身连衣裙", "显瘦内搭", "内衣分享"],
    },
    {
        "id": "d_onepiece_vs_split",
        "persona": "designer",
        "dimension": "by_garment_types",
        "cn": "连体体雕 vs 分体套装，从打版结构看各自适配场景",
        "angle": "客观对比连体款（上下无接缝、穿礼服旗袍平整）与分体套装（上下自由配码、上厕所穿脱灵活），按穿搭需求选不跟风。",
        "titles": [
            "设计师对比：连体体雕和分体套装怎么选？",
            "分体三件套vs连体款，打版结构差在这几点",
        ],
        "tags": ["体雕", "体雕衣", "内衣分享", "旗袍穿搭", "修身连衣裙", "显瘦内搭"],
    },
    {
        "id": "d_back_waist_structure",
        "persona": "designer",
        "dimension": "by_garment_types",
        "cn": "从受力分区拆解背夹款与腰夹款，以及预算该怎么分配",
        "angle": "用打版受力分区讲清背夹款（肩背腋下包覆）与腰夹款（腰腹环绕支撑）的区别，搭配弹性预算观。",
        "titles": [
            "设计师拆解体雕：背夹腰夹版型面料怎么选",
            "背夹款和腰夹款结构差在哪？设计师一次说清",
        ],
        "tags": ["体雕", "体雕衣", "背夹", "腰夹", "内衣分享", "显瘦内搭"],
    },
    {
        "id": "d_fabric_care_longevity",
        "persona": "designer",
        "dimension": "by_craft_care",
        "cn": "高弹塑形面料怎么手洗晾晒不松垮变形，穿得久才省钱",
        "angle": "分享设计师保养经验：温凉水轻揉、忌机洗暴晒与拧干，保护高弹纤维回弹力，一件合身好内搭能舒服穿很久。",
        "titles": [
            "塑形内搭洗几次就松了？设计师教正确洗护",
            "设计师提醒：高弹体雕衣这样洗晒不易变形",
        ],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "职场穿搭"],
    },
    # --- Persona 3: 身材老师 (body_coach) ---
    {
        "id": "c_tightness_wear_myths",
        "persona": "body_coach",
        "dimension": "by_wearing_habits",
        "cn": "体雕衣是不是越紧、穿越久越管用？拆解2个高频穿戴误区",
        "angle": "身材老师纠偏：勒到喘不过气顶胃不仅难受还挤勒痕、穿两天必吃灰；合适松紧+正确穿戴拨调+长期舒服坚持才是关键。",
        "titles": [
            "身材老师大实话：体雕衣越紧越久越管用？",
            "体雕穿两天就想扔？多半踩了这两个误区",
        ],
        "tags": ["体雕", "体雕衣", "产后穿搭", "宝妈穿搭", "职场穿搭", "内衣分享"],
    },
    {
        "id": "c_wearing_order_adjust",
        "persona": "body_coach",
        "dimension": "by_wearing_habits",
        "cn": "穿戴顺序和拨调手法：为什么同一件内搭有人穿得平整有人显臃肿",
        "angle": "从下往上穿、弯腰轻拨腋下与腰侧、调匀肩带松紧，细节到位体感舒服一半；1对1老师带顺手法少走弯路。",
        "titles": [
            "同样合身的体雕衣，穿戴手法不对差一大截",
            "身材老师教穿法：这3个小动作让内搭更服帖",
        ],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "副乳", "大胸显瘦"],
    },
    {
        "id": "c_office_sitting_8h",
        "persona": "body_coach",
        "dimension": "by_occupation_sitting",
        "cn": "每天久坐办公8小时含胸+小肚子，怎么挑不顶胃的内搭",
        "angle": "贴合上班族工位久坐、敲键盘、开会和午休节奏，重点讲坐下不卡肋骨、不卷边、轻托肩背提醒体态。",
        "titles": [
            "每天久坐8小时选体雕：不顶胃才穿得住",
            "身材老师给上班族建议：久坐含胸这么挑内搭",
        ],
        "tags": ["体雕", "体雕衣", "久坐", "职场穿搭", "收腹内搭", "显瘦内搭"],
    },
    {
        "id": "c_housewife_daily_comfort",
        "persona": "body_coach",
        "dimension": "by_housewife",
        "cn": "全职妈妈抱娃做家务弯腰抬手多，居家穿得住才算数",
        "angle": "理解全职主妇日常抱娃、做饭、收纳的辛苦，选肩臂零束缚、透气不刺皮肤、上厕所省事的舒适内搭。",
        "titles": [
            "全职妈妈带娃选内搭：舒服不卡手才穿得住",
            "身材老师劝宝妈：居家做家务别穿硬邦邦款",
        ],
        "tags": ["体雕", "体雕衣", "全职妈妈", "宝妈穿搭", "产后穿搭", "收腹内搭"],
    },
    {
        "id": "c_schedule_back_waist",
        "persona": "body_coach",
        "dimension": "by_occupation_sitting",
        "cn": "按日常作息选背夹还是腰夹：办公穿搭 vs 居家带娃",
        "angle": "温柔陪伴口吻，帮姐妹按每天活动最多的场景对号选背夹款或腰夹款，兼顾面料不刺人与1对1配码。",
        "titles": [
            "身材老师提醒：体雕选背夹还是腰夹看作息",
            "背夹和腰夹怎么融入日常？按作息挑不吃灰",
        ],
        "tags": ["体雕", "体雕衣", "久坐", "全职妈妈", "背夹", "腰夹"],
    },
    {
        "id": "c_summer_stick_with_it",
        "persona": "body_coach",
        "dimension": "by_fabric",
        "cn": "天热怕闷穿两天就吃灰？身材老师分享舒服坚持下来的方法",
        "angle": "不贩卖焦虑，聊春夏闷热天如何挑亲肤透气网孔、避开粗糙刺人花边，并按自身经济条件量力而行挑舒适款。",
        "titles": [
            "体雕买回家总吃灰？身材老师看透真正原因",
            "天热也想舒服穿得住？挑内搭记住这2个重点",
        ],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "职场穿搭", "收腹内搭"],
    },
    {
        "id": "c_postpartum_gentle_restart",
        "persona": "body_coach",
        "dimension": "by_wearing_habits",
        "cn": "产后想找回体态线条，别急着猛勒，先从舒服合身开始",
        "angle": "给产后宝妈温和安心的建议：拒绝过度紧绷，从亲肤柔软、温和承托、不压迫胃部的合身内搭循序渐进，配合老师指导更安心。",
        "titles": [
            "身材老师致产后妈妈：找回体态别靠硬勒",
            "生完娃腰腹松垮怎么挑内搭？温和穿得住才稳",
        ],
        "tags": ["体雕", "体雕衣", "产后穿搭", "宝妈穿搭", "全职妈妈", "收腹内搭"],
    },
    {
        "id": "c_social_dining_dress",
        "persona": "body_coach",
        "dimension": "by_scene",
        "cn": "周末聚餐吃火锅 vs 穿旗袍修身裙，不同场合怎么搭才自在",
        "angle": "结合女性真实社交生活：重要场合穿旗袍/修身裙注重整体顺滑与肩背挺拔，日常聚餐吃席注重腰腹不顶胃、落座自在。",
        "titles": [
            "穿礼服和聚餐吃席，内搭这样选才自在显利落",
            "身材老师聊穿搭：穿旗袍修身裙别让内搭掉链子",
        ],
        "tags": ["体雕", "体雕衣", "旗袍穿搭", "修身连衣裙", "显瘦内搭", "职场穿搭"],
    },
]

WRITING_FORMATS: dict[str, str] = {
    "direct_verdict": "直给大白话段体（3个自然口语短段，绝不用 1️⃣2️⃣3️⃣ 序号列表）",
    "qa_myth_buster": "高频问答辟谣体（用 2 组「问：… / 答：…」直接拆解误区，利落清爽）",
    "two_column_decision": "对号入座分流体（用 2 块「👉 适合/强推……」直观分流，一眼看懂自己怎么选）",
    "advisor_notes": "职业日常随笔体（按当前账号定位发一条有温度的真实工作观察，自然口语）",
    "checklist_3tips": "精炼要点体（短平快 2-3 条干货，不机械套用固定三句话）",
}

ANCHOR_FOCUS_OPTIONS: dict[str, str] = {
    "comfort_only": "本篇重点讲【舒适度不刺人、穿得久才有效】（不必硬塞价位数字）",
    "service_only": "本篇重点讲【1对1 老师指导量体配码与穿戴，避免自己盲买拉长改变周期】（不必硬塞价位数字）",
    "budget_flexible": "本篇重点讲【按自己经济条件来，效果跟价格没有直接关系：几百块合身款也能穿，条件好选更舒适亲肤的面料】",
    "comfort_and_service": "自然带出【舒适不刺人穿得久】+【1对1 老师指导少走弯路】",
    "comfort_and_budget": "自然带出【按经济条件选、效果不唯价格论】+【条件允许选更舒适亲肤不刺人的款】",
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

# --- Pro Branch v1.2 Redlines & Guards ---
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

# Broader domain relevance (replaces v1.1 rigid 背夹/腰夹-only check)
DOMAIN_RELEVANCE_REGEX = (
    r"体雕|体雕衣|塑形|内搭|背夹|腰夹|文胸|平角裤|收腹|副乳|腰臀|围度|配码|体态|版型|穿戴|网孔|连体|分体"
)

# Informational style/category coverage telemetry
STYLE_TELEMETRY_PATTERNS: dict[str, str] = {
    "back_clip": r"背夹款|背夹",
    "waist_clip": r"腰夹款|腰夹",
    "bra_support": r"文胸|胸底盘|空杯|跑杯|侧比|副乳",
    "shaping_shorts": r"平角裤|收腹裤|假胯宽|腿围|裤脚",
    "split_or_onepiece": r"连体|分体|三件套|套装|分码",
}

# Flexible advisor value insights (at least 1 must appear naturally — no rigid boilerplate!)
INSIGHT_COMFORT_REGEX = r"舒适|舒服|不刺人|刺人|刺皮肤|亲肤|穿得久|穿的久|穿得住|穿不住|坚持|透气|卷边"
INSIGHT_SERVICE_REGEX = r"1对1|一对一|老师指导|专业指导|量体指导|老师手把手|老师帮|量体配码|老师带"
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
    candidates = [x for x in pool if x != (recent_used[-1] if recent_used else None)]
    if candidates:
        return random.choice(candidates)
    return random.choice(pool)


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
    db_rows = load_xhs_db_history(args.xhs_root, limit=15)
    recent_ledger = ledger[-6:]

    # 1. Pick Account Persona
    valid_personas = list(PERSONAS.keys())
    if args.persona:
        if args.persona not in PERSONAS:
            raise SystemExit(f"Unknown --persona '{args.persona}'. Valid: {', '.join(valid_personas)}")
        persona = args.persona
    else:
        persona = pick_fresh(valid_personas, [x.get("persona", "") for x in recent_ledger[-2:]])

    persona_spec = PERSONAS[persona]
    persona_history = [x for x in ledger if x.get("persona") == persona][-8:]

    # 2. Pick Sub-Topic from expanded 24-topic pool (filtered by persona & optional --dimension / --topic)
    pool = TOPIC_POOL
    if args.topic:
        matched = [t for t in TOPIC_POOL if t["id"] == args.topic]
        if not matched:
            valid_ids = ", ".join(t["id"] for t in TOPIC_POOL)
            raise SystemExit(f"Unknown --topic '{args.topic}'. Valid: {valid_ids}")
        topic_item = matched[0]
        if not args.persona:
            persona = topic_item["persona"]
            persona_spec = PERSONAS[persona]
        dim = topic_item["dimension"]
    else:
        if args.dimension:
            if args.dimension not in PRO_DIMENSIONS:
                raise SystemExit(
                    f"Unknown --dimension '{args.dimension}'. Valid: {', '.join(PRO_DIMENSIONS.keys())}"
                )
            # Prefer matching both persona & dimension; fallback to dimension across all personas
            cand_topics = [t for t in pool if t["persona"] == persona and t["dimension"] == args.dimension]
            if not cand_topics:
                cand_topics = [t for t in pool if t["dimension"] == args.dimension]
            dim = args.dimension
        else:
            cand_topics = [t for t in pool if t["persona"] == persona]
            # 25% chance to also pull a cross-persona topic adapted to this persona's voice for extra randomness!
            if not args.strict_persona_pool and random.random() < 0.25:
                cand_topics = list(pool)

        recent_topic_ids = [x.get("topic_id", "") for x in persona_history[-6:]] + [
            x.get("topic_id", "") for x in recent_ledger[-4:]
        ]
        chosen_tid = pick_fresh([t["id"] for t in cand_topics], recent_topic_ids)
        topic_item = next(t for t in cand_topics if t["id"] == chosen_tid)
        dim = args.dimension or topic_item["dimension"]

    dim_spec = PRO_DIMENSIONS[dim]
    used_titles = [x.get("title", "") for x in ledger[-20:]] + [r["title"] for r in db_rows]
    title_pick = pick_fresh(topic_item["titles"], used_titles)

    # 3. Randomize writing format & anchor focus per persona so consecutive posts NEVER clone
    recent_formats = [x.get("writing_format", "") for x in (persona_history[-3:] or recent_ledger[-3:])]
    w_format = pick_fresh(list(WRITING_FORMATS.keys()), recent_formats)

    if dim == "by_budget":
        a_focus = random.choice(["budget_flexible", "comfort_and_budget"])
    elif dim == "by_fabric":
        a_focus = random.choice(["comfort_only", "comfort_and_budget"])
    else:
        anchor_candidates = list(ANCHOR_FOCUS_OPTIONS.keys())
        recent_anchors = [x.get("anchor_focus", "") for x in (persona_history[-3:] or recent_ledger[-3:])]
        a_focus = pick_fresh(anchor_candidates, recent_anchors)

    # 4. Randomize 5D Visual Prompt
    garment = pick_fresh(list(GARMENT_SPECS.keys()), [x.get("garment_style", "") for x in recent_ledger[-4:]])
    model = pick_fresh(list(MODEL_SPECS.keys()), [x.get("model_archetype", "") for x in recent_ledger[-4:]])
    scene = pick_fresh(list(SCENE_SPECS.keys()), [x.get("realshot_scene", "") for x in recent_ledger[-4:]])
    photo_style = pick_fresh(list(PHOTO_STYLE_SPECS.keys()), [x.get("photo_style", "") for x in recent_ledger[-4:]])
    if scene == "bedroom_mirror_selfie" or photo_style == "mirror_casual_snapshot":
        pose = "mirror_phone_hide_face"
    else:
        non_mirror_poses = [p for p in POSE_SPECS.keys() if p != "mirror_phone_hide_face"]
        pose = pick_fresh(non_mirror_poses, [x.get("pose_angle", "") for x in recent_ledger[-4:]])

    overlay = pick_fresh(OVERLAY_STYLES, [x.get("overlay_style", "") for x in recent_ledger[-2:]])
    ready_prompt = build_dynamic_prompt(garment, model, scene, photo_style, pose, overlay)

    rec = {
        "mode": "Pro Skill v1.2（3大账号定位：量体师/设计师/身材老师 × 24主题宽选题随机池 × 5种随机版式 × 弹性经济观）",
        "image_count": 1,
        "target_body_chars": "200-340 字（硬上限 400 字）",
        "recommended": {
            "persona": persona,
            "persona_cn": persona_spec["cn"],
            "persona_tone": persona_spec["tone"],
            "topic_id": topic_item["id"],
            "topic_cn": topic_item["cn"],
            "topic_angle": topic_item["angle"],
            "pro_dimension": dim,
            "dimension_desc": dim_spec["cn"],
            "writing_format": w_format,
            "writing_format_desc": WRITING_FORMATS[w_format],
            "anchor_focus": a_focus,
            "anchor_focus_desc": ANCHOR_FOCUS_OPTIONS[a_focus],
            "suggested_title": title_pick,
            "topic_title_ideas": topic_item["titles"],
            "recommended_tags": topic_item["tags"],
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
        "v12_variety_rules": {
            "wide_topics": "不再局限于每篇必写背夹款 vs 腰夹款，而是按当前账号定位与抽中主题自由展开（围度分码、面料防卷边、文胸侧比、平角裤、穿戴手法、洗护、场景搭配、背夹/腰夹等）",
            "persona_voice": f"本篇请以【{persona_spec['cn']}】专业口吻行文：{persona_spec['tone']}",
            "no_template_clones": "严格按本次抽中的 writing_format 与 anchor_focus 行文，不要每篇套 1️⃣2️⃣3️⃣ 或复读固定价格模板",
            "flexible_budget": "谈到预算时强调：效果与价格无直接关系，按自己经济条件来——条件一般买几百块合身款也能穿，条件好可选更舒适亲肤的面料",
            "female_only": "目标客户 100% 为女性，严禁出现西服/西装类目内容",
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
        warnings.append(f"正文偏短（{len(body)} 字），建议补充专业选款/量体/穿戴细节")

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
            f"主帖命中「隐藏卖家/伪装消费者/虚构体验」高危词 '{fake_match.group(0)}'！请改为坦荡专业人设视角"
        )

    med_match = re.search(MEDICAL_EFFICACY_REGEX, main_text + "\n" + " ".join(topics))
    if med_match:
        errors.append(f"主帖/话题命中医疗或功效红线词 '{med_match.group(0)}'")

    # Pro v1.2 Domain Relevance check (wide female body-sculpting / innerwear scope, not restricted to 背夹/腰夹)
    if not re.search(DOMAIN_RELEVANCE_REGEX, main_text):
        errors.append("正文未体现女性体雕/塑形内搭/量体配码/版型面料/日常穿戴相关专业主题")

    styles_covered = {k: bool(re.search(pat, main_text)) for k, pat in STYLE_TELEMETRY_PATTERNS.items()}

    # Flexible advisor insight check: at least 1 insight (no rigid 3-anchor cookie-cutter!)
    insights_hit = {
        "comfort": bool(re.search(INSIGHT_COMFORT_REGEX, main_text)),
        "service": bool(re.search(INSIGHT_SERVICE_REGEX, main_text)),
        "budget": bool(re.search(INSIGHT_BUDGET_REGEX, main_text)),
    }
    if not any(insights_hit.values()):
        errors.append("正文缺少专业价值视角（请按本次抽签自然融入舒适度、1对1老师指导或弹性经济观中的 1–2 点）")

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
        "skill_version": "pro-v1.2",
        "title_len": len(title),
        "body_len": len(body),
        "max_body_len": args.max_body_len,
        "wire_desc_len": len(wire_desc),
        "compliance_score": score,
        "styles_covered": styles_covered,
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
        "scope": "Pro女性体雕专业顾问v1.2",
        "persona": args.persona or "",
        "topic_id": args.topic_id or "",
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
    parser = argparse.ArgumentParser(description="Body-Sculpting Pro Advisor Skill v1.2 Planner & Auditor.")
    parser.add_argument("--xhs-root", type=Path, default=DEFAULT_XHS_ROOT, help="Path to local xhs-all-in-one repo")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sug = sub.add_parser(
        "suggest",
        help="Suggest fresh persona + expanded sub-topic + randomized writing_format + anchor_focus + 5D visual prompt",
    )
    p_sug.add_argument(
        "--persona",
        type=str,
        default="",
        help="Optional account persona: measurer (量体师) | designer (设计师) | body_coach (身材老师)",
    )
    p_sug.add_argument("--dimension", type=str, default="", help="Optional dimension filter")
    p_sug.add_argument("--topic", type=str, default="", help="Optional specific topic_id from the 24-topic pool")
    p_sug.add_argument(
        "--strict-persona-pool",
        action="store_true",
        help="Restrict random topic draws strictly to the selected persona's 8 topics (disable 25% cross-pool mixing)",
    )
    p_sug.set_defaults(func=cmd_suggest)

    p_aud = sub.add_parser("audit", help="Audit Pro v1.2 draft JSON")
    p_aud.add_argument("--draft", type=Path, required=True, help="Path to draft JSON file")
    p_aud.add_argument("--max-body-len", type=int, default=400, help="Max pure body chars (default: 400)")
    p_aud.add_argument("--check-topics", action="store_true", help="Verify topics live against XHS Creator API")
    p_aud.set_defaults(func=cmd_audit)

    p_rec = sub.add_parser("record", help="Record published Pro note metadata")
    p_rec.add_argument("--persona", default="", help="Account persona: measurer | designer | body_coach")
    p_rec.add_argument("--topic-id", default="", help="Drawn sub-topic ID from TOPIC_POOL")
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
