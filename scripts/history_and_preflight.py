#!/usr/bin/env python3
"""
Body-Sculpting Pro Advisor Skill Planner & Compliance Auditor (Pro Branch v1.7).

Upgrades in v1.7 (Dual Real-Person Modes incl. Before/After Lifted-Shirt Split + Dual Compliant Funneling + Clean Text-Free Photos):
  1. **Dual Compliant Homepage-Group Soft-Hook Pool (双轨合规主页群软钩子池 · 12 变体防重)**:
     - Track A (`sizing_chart` — 主页群文件「软尺自测 & 配码对照表」自取): points high-intent buyers to
       `resources/home-measuring-and-sizing-chart.md` uploaded in the Xiaohongshu native homepage group files;
     - Track B (`checkin_group` — 「细分痛点」轻打卡陪伴群): routes office-sitting / postpartum / fitted-dress
       audiences to targeted posture & measurement check-in companion groups (`resources/painpoint-posture-checkin-playbook.md`);
     - Smart auto-routing by persona & dimension (量体师/设计师 leans `sizing_chart`, 身材老师 leans `checkin_group`,
       overridable via `--hook-type sizing_chart|checkin_group|none` or `--no-soft-hook`);
     - 100% passes `xhs-all-in-one` `compliance.py` (ZERO `进群`/`加群`/`免费领`/`免费送`/`私发`/`私信我`/`扣1`/`评论区留`/`微信`).
  2. **Price Anchors & Value-Comparison Strategy (价格锚点 · 正文多做价位对比攻略)**:
     - Expands TOPIC_POOL to 30 desensitized topics across 量体师/设计师/身材老师 and elevates multi-tier price
       comparisons (百元通码 vs 两三百单件 / 千元档套装 vs 线下 3980–6980 高溢价) in the **post copy**.
  3. **Strong Paragraph Rhythm & Symbol Break Formatting (强段落感 · 符号断句防阅读疲劳)**:
     - All 5 randomized writing formats enforce airy short paragraphs (4–6 short blocks separated by blank lines,
       <=75 chars/paragraph) paired with clean visual break symbols (`💰`/`▪️`/`👉`/`💡`/`📌`/`✔️`/`⚠️`/`｜`/`——`).
  4. **Strictly Text-Free Clean Cover Photos + v1.4/v1.3 Compliance Redlines**:
     - All generated & rendered cover photos strictly enforce `--style clean` (ZERO text, ZERO price numbers,
       ZERO stickers/cards/captions/watermarks on images), strict neck-down sculpted-figure 5D real-person
       photography + cleavage-only horizontal motion blur (`length=41, angle=5°, gaussian=4.5, feather=20, alpha=252`,
       pelvic triangle 100% untouched), and strict anti-suggestive body/flesh word blocking.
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
# 1. Account Personas (3 Distinct Voices — 100% Desensitized, Default Real-Person Try-On)
# ==============================================================================
PERSONAS: dict[str, dict[str, Any]] = {
    "measurer": {
        "cn": "量体师",
        "tone": "严谨务实、数据感强、拿软尺说话（下围/腰节线/腰臀差/肩宽/躯干腰长），善用清晰价位对比帮做攻略的姐妹避开按体重盲买通码与虚高门店溢价",
        "preferred_anchors": ["price_tier_compare", "price_and_service", "budget_flexible_anchor"],
        "preferred_visual_modes": ["real_person_tryon"],
        "default_tags": ["体雕", "体雕衣", "梨形身材穿搭", "显瘦内搭", "内衣分享", "收腹内搭"],
    },
    "designer": {
        "cn": "设计师",
        "tone": "内衣打版与面料工艺视角、理性审美，擅长算清成本账（对比百元通码/两三百单件/千元档套装/线下3980–6980溢价）并拆解剪裁受力分区、无骨平缝走线、防卷边与六角透气网孔",
        "preferred_anchors": ["price_tier_compare", "price_and_comfort", "budget_flexible_anchor"],
        "preferred_visual_modes": ["real_person_tryon"],
        "default_tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "旗袍穿搭"],
    },
    "body_coach": {
        "cn": "身材老师",
        "tone": "温柔有温度、无焦虑感、懂女性日常作息与做性价比攻略的顾虑，善用通俗价位锚点对比强调穿得住、松紧适度、整理贴合手法与少花试错冤枉钱",
        "preferred_anchors": ["price_and_comfort", "price_and_service", "price_tier_compare"],
        "preferred_visual_modes": ["real_person_tryon"],
        "default_tags": ["体雕", "体雕衣", "久坐", "全职妈妈", "产后穿搭", "职场穿搭"],
    },
}

# ==============================================================================
# 2. Expanded Pro Dimensions (10 Dimensions — 100% Desensitized)
# ==============================================================================
PRO_DIMENSIONS: dict[str, dict[str, Any]] = {
    "by_body_type": {
        "cn": "从体型与围度角度选款（苹果/梨形/圆肩厚背/上身偏厚实/腰臀差）",
        "guidance": "结合真实身形比例选款与分码，既可对比背夹/腰夹，也可展开梨形上下分码、上身承托贴合度等",
        "tags": ["体雕", "体雕衣", "梨形身材穿搭", "微胖穿搭", "显瘦内搭", "收腹内搭"],
    },
    "by_fabric": {
        "cn": "从面料与舒适度角度选款（亲肤不刺人/高弹透气网孔/防卷边走线）",
        "guidance": "衣服要穿得久才有效果：重点拆解六角透气网孔、内衬走线贴肤度、坐下防卷边回弹",
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "微胖穿搭"],
    },
    "by_budget": {
        "cn": "从价格锚点与性价比攻略选款（百元通码 vs 两三百单件/千元档套装 vs 3980/6980线下溢价）",
        "guidance": "小红书姐妹都是来做性价比攻略的：多做清晰多档价位对比，拆解6980/3980高价溢价真相，说明单件两三百/套装千元档把版型与舒适度兼顾好就很有性价比，丰俭由人不交智商税",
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
        "cn": "量体配码与尺码避坑（软尺量法/分码配比/移位上滑/拉扯不适）",
        "guidance": "拆解为什么不能按体重盲买通码：讲清下围、腰臀差、躯干腰长与1对1量体配码的价值",
        "tags": ["体雕", "体雕衣", "内衣分享", "梨形身材穿搭", "显瘦内搭", "收腹内搭"],
    },
    "by_craft_care": {
        "cn": "打版结构与洗护保型（防卷边剪裁/无骨平缝/连体vs分体/手洗保型）",
        "guidance": "从服装设计视角拆解斜向网纱、加宽侧边、U型高背、防滑裤口及高弹面料日常洗护延长寿命",
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "背夹"],
    },
    "by_wearing_habits": {
        "cn": "日常穿戴误区与体态习惯（松紧度/整理贴合手法/每日穿戴节奏/春夏防吃灰）",
        "guidance": "纠偏“越紧越管用”的误区，讲解正确穿戴整理顺序、呼吸自在度与温和长期坚持",
        "tags": ["体雕", "体雕衣", "产后穿搭", "职场穿搭", "内衣分享", "显瘦内搭"],
    },
    "by_garment_types": {
        "cn": "多元单品与组合选款（文胸/腰夹/背夹/高腰平角裤/分体vs连体）",
        "guidance": "不局限于单一二选一，按需求自由讲解文胸承托、平角裤收胯、分体灵活度、连体顺滑度或背夹/腰夹对比",
        "tags": ["体雕", "体雕衣", "背夹", "腰夹", "内衣分享", "收腹内搭"],
    },
}

# ==============================================================================
# 3. Wide Randomized Topic Pool (24 Desensitized Sub-Topics)
# ==============================================================================
TOPIC_POOL: list[dict[str, Any]] = [
    # --- Persona 1: 量体师 (measurer) ---
    {
        "id": "m_pear_split_sizing",
        "persona": "measurer",
        "dimension": "by_sizing_fit",
        "cn": "梨形腰臀差大：为什么别硬穿通码，上下分码配高腰平角裤",
        "angle": "量体师拿软尺测腰臀差发现：同体重腰臀差不同，硬买通码不是卡胯紧绷就是腰部松垮，腰腹与高腰平角裤分开配码才贴合。",
        "titles": ["量体师提醒：腰臀差大的姐妹别硬穿通码", "梨形身材买塑形内搭总卡胯？问题出在通码"],
        "tags": ["体雕", "体雕衣", "梨形身材穿搭", "收腹内搭", "内衣分享", "显瘦内搭"],
    },
    {
        "id": "m_home_measuring_guide",
        "persona": "measurer",
        "dimension": "by_sizing_fit",
        "cn": "居家软尺自测围度：下围、腰节线、臀围怎么量才准",
        "angle": "教姐妹用一把软尺量准下围、自然腰节线与臀围，避免站姿吸气或尺带歪斜导致买错码。",
        "titles": ["量体师教自测：量准这3个围度选码不翻车", "别再按体重挑体雕了！软尺自测3步看懂码"],
        "tags": ["体雕", "体雕衣", "内衣分享", "微胖穿搭", "显瘦内搭", "收腹内搭"],
    },
    {
        "id": "m_upper_fit_alignment",
        "persona": "measurer",
        "dimension": "by_sizing_fit",
        "cn": "上身偏厚实穿内搭总移位上滑、肩带滑落排查",
        "angle": "从下围贴合度和版型承托面积拆解移位与不贴合根源：很多时候不是体型问题，而是下围偏松、版型容积没对齐。",
        "titles": ["量体师排查：穿内搭总移位上滑，多半量错码", "上身偏厚穿内搭总勒肩？量准下围别盲拍"],
        "tags": ["体雕", "体雕衣", "显瘦内搭", "内衣分享", "微胖穿搭", "职场穿搭"],
    },
    {
        "id": "m_side_back_contour",
        "persona": "measurer",
        "dimension": "by_body_type",
        "cn": "腋下侧边线条与后背勒痕：到底是侧边太窄还是下围买小了",
        "angle": "帮人量体时常见误区：以为把下围买紧就能收顺侧面，结果外穿针织衫反而勒出断层；关键是加宽侧边高度与后背承托宽度。",
        "titles": ["量体师拆误区：后背勒出印，不是越紧越顺", "穿修身衫后背总有断层？量体师看这2个尺寸"],
        "tags": ["体雕", "体雕衣", "显瘦内搭", "内衣分享", "修身连衣裙", "微胖穿搭"],
    },
    {
        "id": "m_postpartum_rib_belly",
        "persona": "measurer",
        "dimension": "by_sizing_fit",
        "cn": "产后肋骨偏宽+小腹松垮：量体怎么避开顶胃卡肋骨",
        "angle": "产后妈妈上腹围和下围变化大，只看产前旧尺码容易顶胃难受；按当下上腹与下腹围度配软弹收腹内搭更穿得住。",
        "titles": ["产后按孕前码买体雕总顶胃？量体师支招", "量体师实话：产后挑收腹内搭先量上腹围"],
        "tags": ["体雕", "体雕衣", "产后穿搭", "宝妈穿搭", "收腹内搭", "内衣分享"],
    },
    {
        "id": "m_short_long_torso",
        "persona": "measurer",
        "dimension": "by_garment_types",
        "cn": "躯干腰长偏短/偏长怎么选连体款 vs 分体款，不拉扯不堆褶",
        "angle": "同样身高162cm，躯干腰长能差出好几厘米：腰长偏长硬穿均码连体容易扯肩紧绷，腰长偏短容易腰腹堆褶，分体配码更灵活。",
        "titles": ["同身高穿连体款却扯肩？量体师看的是腰长", "连体体雕和分体怎么选？量体师教你量腰长"],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "微胖穿搭", "收腹内搭"],
    },
    {
        "id": "m_body_type_back_waist",
        "persona": "measurer",
        "dimension": "by_body_type",
        "cn": "量体围度定款：圆肩厚背选背夹，腰腹突出选腰夹",
        "angle": "从围度比例快速分流背夹款与腰夹款，说明同样体型仍需看下围与腰臀差做1对1精准配码。",
        "titles": ["量体师看围度：选背夹还是腰夹，一眼分清", "按身形数据选体雕：背夹腰夹千万别买反"],
        "tags": ["体雕", "体雕衣", "背夹", "腰夹", "梨形身材穿搭", "显瘦内搭"],
    },
    {
        "id": "m_hip_shorts_fit",
        "persona": "measurer",
        "dimension": "by_body_type",
        "cn": "假胯宽、穿修身裙露裤痕：挑高腰平角裤怎么对齐腿围与胯宽",
        "angle": "很多人穿修身裙露裤痕或裤口紧绷，是漏量了腿围；按胯宽+腿围配斜网纱高弹平角裤才能顺平假胯宽。",
        "titles": ["穿修身裙露裤痕显紧绷？量体师看漏了腿围", "假胯宽挑高腰平角裤：这2个围度要对齐"],
        "tags": ["体雕", "体雕衣", "梨形身材穿搭", "修身连衣裙", "显瘦内搭", "内衣分享"],
    },
    {
        "id": "m_price_tier_guide",
        "persona": "measurer",
        "dimension": "by_budget",
        "cn": "做攻略必看：百元通码、两三百单件、6980体雕的尺码与成本差在哪",
        "angle": "按价位梯队用软尺与版型数据对比：百元通码难贴合易吃灰，两三百单件/千元档套装配准围度就足够稳，线下3980–6980多半贵在门店与层层提成。",
        "titles": ["体雕卖6980是智商税吗？量体师拆解3档价", "做体雕攻略必看：百元、千元和6980差在哪"],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "梨形身材穿搭"],
    },
    {
        "id": "m_budget_split_buy",
        "persona": "measurer",
        "dimension": "by_budget",
        "cn": "预算几百到一千怎么配码？量体师教你先挑合身单件不花冤枉钱",
        "angle": "帮理性做攻略的姐妹算性价比账：预算有限不用硬冲大几千套餐，按围度痛点先配两三百核心单件或千元档合身套装，配合1对1量体一次穿对更省钱。",
        "titles": ["买体雕花几百就够了吗？量体师教你省钱配码", "避开大几千溢价！几百到千元体雕怎么挑更值"],
        "tags": ["体雕", "体雕衣", "腰夹", "背夹", "内衣分享", "收腹内搭"],
    },
    # --- Persona 2: 设计师 (designer) ---
    {
        "id": "d_anti_roll_seams",
        "persona": "designer",
        "dimension": "by_fabric",
        "cn": "拆解内搭总卷边、磨红刺皮肤的3处剪裁与走线细节",
        "angle": "从打版工艺看内衬平缝走线、腰头与平角裤口防卷剪裁（加宽蕾丝平口/斜向网纱），自然带出丰俭由人预算观。",
        "titles": ["设计师拆解：内搭总卷边刺皮肤，看这3处", "塑形裤一坐就卷成绳？内衣设计师讲透剪裁"],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "微胖穿搭"],
    },
    {
        "id": "d_mesh_breathability",
        "persona": "designer",
        "dimension": "by_fabric",
        "cn": "春夏穿体雕闷不闷汗？六角高弹网孔 vs 密织面料透气拆解",
        "angle": "从面料织法讲透为什么同样有支撑力，有的穿一小时闷出汗疹、有的透气清爽；衣服穿得久才有效，透气度决定留存率。",
        "titles": ["设计师聊面料：体雕闷不闷汗看懂网孔织法", "夏天穿塑形内搭怕捂汗？挑面料认准这细节"],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "职场穿搭"],
    },
    {
        "id": "d_pricing_craft_truth",
        "persona": "designer",
        "dimension": "by_budget",
        "cn": "体雕几百块和几千块差在哪？设计师讲透版型与面料成本",
        "angle": "坦诚辟谣：线条修饰效果和价格无直接关系；几百块剪裁工整的合身款一样能穿，预算宽裕多花的是亲肤柔软度与细腻网孔工艺。",
        "titles": ["设计师说大实话：体雕几百和几千差在哪？", "体雕越贵越管用吗？从面料成本讲透预算"],
        "tags": ["体雕", "体雕衣", "内衣分享", "收腹内搭", "显瘦内搭", "腰夹"],
    },
    {
        "id": "d_wide_side_u_back",
        "persona": "designer",
        "dimension": "by_craft_care",
        "cn": "上身偏厚穿针织衫显壮？设计师拆解加宽侧边与U型高背力学",
        "angle": "拆解好版型内搭如何通过加宽侧边、U型高后背与宽肩带分散受力面积、抚平外衣背影断层，穿修身针织衫侧面更利落。",
        "titles": ["上身偏厚穿针织衫显壮？设计师拆解版型", "设计师讲结构：为什么宽肩带高背款更显薄"],
        "tags": ["体雕", "体雕衣", "显瘦内搭", "内衣分享", "修身连衣裙", "微胖穿搭"],
    },
    {
        "id": "d_dress_invisible_pairing",
        "persona": "designer",
        "dimension": "by_scene",
        "cn": "穿真丝衬衫、旗袍、修身针织裙怎么避开蕾丝透印和后背断层",
        "angle": "从外衣面料克重与垂坠感出发，教女性挑平纹细蕾丝/光滑网纱拼接内搭，外穿贴身浅色裙装顺滑不显花纹凹凸。",
        "titles": ["穿真丝和旗袍怕透内衣印？设计师教你挑款", "修身针织裙显勒痕？内搭剪裁避开这2个坑"],
        "tags": ["体雕", "体雕衣", "旗袍穿搭", "修身连衣裙", "显瘦内搭", "内衣分享"],
    },
    {
        "id": "d_onepiece_vs_split",
        "persona": "designer",
        "dimension": "by_garment_types",
        "cn": "连体体雕 vs 分体套装，从打版结构看各自适配场景",
        "angle": "客观对比连体款（上下无接缝、穿礼服旗袍平整）与分体套装（上下自由配码、上厕所穿脱灵活），按穿搭需求选不跟风。",
        "titles": ["设计师对比：连体体雕和分体套装怎么选？", "分体三件套vs连体款，打版结构差在这几点"],
        "tags": ["体雕", "体雕衣", "内衣分享", "旗袍穿搭", "修身连衣裙", "显瘦内搭"],
    },
    {
        "id": "d_back_waist_structure",
        "persona": "designer",
        "dimension": "by_garment_types",
        "cn": "从受力分区拆解背夹款与腰夹款，以及预算该怎么分配",
        "angle": "用打版受力分区讲清背夹款（肩背与侧边承托）与腰夹款（腰腹环绕支撑）的区别，搭配弹性预算观。",
        "titles": ["设计师拆解体雕：背夹腰夹版型面料怎么选", "背夹款和腰夹款结构差在哪？设计师一次说清"],
        "tags": ["体雕", "体雕衣", "背夹", "腰夹", "内衣分享", "显瘦内搭"],
    },
    {
        "id": "d_fabric_care_longevity",
        "persona": "designer",
        "dimension": "by_craft_care",
        "cn": "高弹塑形面料怎么手洗晾晒不松垮变形，穿得久才省钱",
        "angle": "分享设计师保养经验：温凉水轻揉、忌机洗暴晒与拧干，保护高弹纤维回弹力，一件合身好内搭能舒服穿很久。",
        "titles": ["塑形内搭洗几次就松了？设计师教正确洗护", "设计师提醒：高弹体雕衣这样洗晒不易变形"],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "职场穿搭"],
    },
    {
        "id": "d_6980_tax_breakdown",
        "persona": "designer",
        "dimension": "by_budget",
        "cn": "6980体雕是智商税吗？设计师拆解线下高溢价 vs 千元档面料成本",
        "angle": "从打版与纱线供应链说大实话：线下动辄3980/6980甚至上万，溢价主要在房租和营销；同等高弹透气网孔和平缝剪裁，千元档套装或两三百单件就能做到亲肤耐穿。",
        "titles": ["6980体雕是智商税吗？设计师算笔成本账", "3980和千元档体雕差在哪？设计师拆解溢价"],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭", "腰夹"],
    },
    {
        "id": "d_300_vs_3000_fabric",
        "persona": "designer",
        "dimension": "by_budget",
        "cn": "300块和3000块体雕面料差在哪？看懂这3处不交智商税",
        "angle": "对比几十块廉价密织、300元左右高弹透气单件与3000元高价款的面料网孔、内衬平缝与防卷工艺，教做攻略的姐妹把每一分预算都花在舒适度与版型上。",
        "titles": ["300和3000体雕差在哪？看懂3处不交智商税", "体雕价位差十倍？设计师带你对比面料和剪裁"],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "修身连衣裙", "收腹内搭"],
    },
    # --- Persona 3: 身材老师 (body_coach) ---
    {
        "id": "c_tightness_wear_myths",
        "persona": "body_coach",
        "dimension": "by_wearing_habits",
        "cn": "体雕衣是不是越紧、穿越久越管用？拆解2个高频穿戴误区",
        "angle": "身材老师纠偏：勒到喘不过气顶胃不仅难受还显外衣勒痕、穿两天必吃灰；合适松紧+正确穿戴整理+长期舒服坚持才是关键。",
        "titles": ["身材老师大实话：体雕衣越紧越久越管用？", "体雕穿两天就想扔？多半踩了这两个误区"],
        "tags": ["体雕", "体雕衣", "产后穿搭", "宝妈穿搭", "职场穿搭", "内衣分享"],
    },
    {
        "id": "c_wearing_order_adjust",
        "persona": "body_coach",
        "dimension": "by_wearing_habits",
        "cn": "穿戴顺序和整理贴合手法：为什么同一件内搭有人平整有人起皱",
        "angle": "从下往上顺平裤口、整理侧边与后背面料、调匀肩带松紧，细节到位体感舒服一半；1对1老师带顺手法少走弯路。",
        "titles": ["同样合身的体雕衣，穿戴手法不对差一大截", "身材老师教穿法：这3个小动作让内搭更服帖"],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "职场穿搭", "修身连衣裙"],
    },
    {
        "id": "c_office_sitting_8h",
        "persona": "body_coach",
        "dimension": "by_occupation_sitting",
        "cn": "每天久坐办公8小时含胸+小肚子，怎么挑不顶胃的内搭",
        "angle": "贴合上班族工位久坐、敲键盘、开会和午休节奏，重点讲坐下不卡肋骨、不卷边、轻托肩背提醒体态。",
        "titles": ["每天久坐8小时选体雕：不顶胃才穿得住", "身材老师给上班族建议：久坐含胸这么挑内搭"],
        "tags": ["体雕", "体雕衣", "久坐", "职场穿搭", "收腹内搭", "显瘦内搭"],
    },
    {
        "id": "c_housewife_daily_comfort",
        "persona": "body_coach",
        "dimension": "by_housewife",
        "cn": "全职妈妈抱娃做家务弯腰抬手多，居家穿得住才算数",
        "angle": "理解全职主妇日常抱娃、做饭、收纳的辛苦，选肩臂零束缚、透气不刺皮肤、上厕所省事的舒适内搭。",
        "titles": ["全职妈妈带娃选内搭：舒服不卡手才穿得住", "身材老师劝宝妈：居家做家务别穿硬邦邦款"],
        "tags": ["体雕", "体雕衣", "全职妈妈", "宝妈穿搭", "产后穿搭", "收腹内搭"],
    },
    {
        "id": "c_schedule_back_waist",
        "persona": "body_coach",
        "dimension": "by_occupation_sitting",
        "cn": "按日常作息选背夹还是腰夹：办公穿搭 vs 居家带娃",
        "angle": "温柔陪伴口吻，帮姐妹按每天活动最多的场景对号选背夹款或腰夹款，兼顾面料不刺人与1对1配码。",
        "titles": ["身材老师提醒：体雕选背夹还是腰夹看作息", "背夹和腰夹怎么融入日常？按作息挑不吃灰"],
        "tags": ["体雕", "体雕衣", "久坐", "全职妈妈", "背夹", "腰夹"],
    },
    {
        "id": "c_summer_stick_with_it",
        "persona": "body_coach",
        "dimension": "by_fabric",
        "cn": "天热怕闷穿两天就吃灰？身材老师分享舒服坚持下来的方法",
        "angle": "不贩卖焦虑，聊春夏闷热天如何挑亲肤透气网孔、避开粗糙刺人花边，并按自身经济条件量力而行挑舒适款。",
        "titles": ["体雕买回家总吃灰？身材老师看透真正原因", "天热也想舒服穿得住？挑内搭记住这2个重点"],
        "tags": ["体雕", "体雕衣", "内衣分享", "显瘦内搭", "职场穿搭", "收腹内搭"],
    },
    {
        "id": "c_postpartum_gentle_restart",
        "persona": "body_coach",
        "dimension": "by_wearing_habits",
        "cn": "产后想找回体态线条，别急着猛勒，先从舒服合身开始",
        "angle": "给产后宝妈温和安心的建议：拒绝过度紧绷，从亲肤柔软、温和承托、不压迫胃部的合身内搭循序渐进，配合老师指导更安心。",
        "titles": ["身材老师致产后妈妈：找回体态别靠硬勒", "生完娃腰腹松垮怎么挑内搭？温和穿得住才稳"],
        "tags": ["体雕", "体雕衣", "产后穿搭", "宝妈穿搭", "全职妈妈", "收腹内搭"],
    },
    {
        "id": "c_social_dining_dress",
        "persona": "body_coach",
        "dimension": "by_scene",
        "cn": "周末聚餐吃火锅 vs 穿旗袍修身裙，不同场合怎么搭才自在",
        "angle": "结合女性真实社交生活：重要场合穿旗袍/修身裙注重整体顺滑与肩背挺拔，日常聚餐吃席注重腰腹不顶胃、落座自在。",
        "titles": ["穿礼服和聚餐吃席，内搭这样选才自在显利落", "身材老师聊穿搭：旗袍聚餐内搭这么选自在"],
        "tags": ["体雕", "体雕衣", "旗袍穿搭", "修身连衣裙", "显瘦内搭", "职场穿搭"],
    },
    {
        "id": "c_cost_perf_guide",
        "persona": "body_coach",
        "dimension": "by_budget",
        "cn": "小红书高性价比体雕攻略：避开百元吃灰款和6980门店溢价坑",
        "angle": "站在陪伴日常穿戴的角度做实用性价比攻略：百元通码刺皮肤穿两天必吃灰，6980高价门槛太高没必要硬冲；两三百单件或千元档套装挑亲肤透气+有人指导配码才真省心。",
        "titles": ["做体雕攻略别踩坑：避开百元吃灰和6980溢价", "高性价比体雕怎么选？身材老师讲透3档预算"],
        "tags": ["体雕", "体雕衣", "内衣分享", "收腹内搭", "职场穿搭", "产后穿搭"],
    },
    {
        "id": "c_value_wear_choice",
        "persona": "body_coach",
        "dimension": "by_budget",
        "cn": "花几百块穿出好体态：日常单件 vs 千元档套装怎么搭更值",
        "angle": "帮上班族和宝妈把钱花在刀刃上：单件两三百先解决最在意的腰腹或肩背痛点，预算够再配千元档三件套，丰俭由人、穿得住才是真划算。",
        "titles": ["体雕真要花大几千吗？身材老师给你算笔账", "单件两三百vs千元套装，日常怎么选更值？"],
        "tags": ["体雕", "体雕衣", "背夹", "腰夹", "职场穿搭", "全职妈妈"],
    },
]

WRITING_FORMATS: dict[str, str] = {
    "price_tier_guide": "价位梯队符号对比体（4–6个呼吸感短段，空行隔开，用 💰/▪️/👉 拆解3档价位对比 + 1句理性性价比总结，绝不写大段文字墙）",
    "qa_myth_buster": "短行符号问答体（用 ❓/💡 或 问/答 分2组问答，每组答复拆为短句换行 + 空行隔开，一眼扫完不累眼）",
    "two_column_decision": "对号分流呼吸感体（用 👉/✔️/⚠️ 直观分2–3块，每块独立空行 + 用「｜」或「——」做句内断句）",
    "advisor_notes": "职业随笔短段体（4–5个轻盈口语短段，每段≤65字且空行隔开，用 📌/▫️ 点出价格对比与选款核心）",
    "checklist_3tips": "符号要点攻略体（开篇1句钩子 + 空行 + 用 ①②③ 或 ▪️/✦ 列3条短要点，每条之间留空行 + 结尾1句点题）",
}

ANCHOR_FOCUS_OPTIONS: dict[str, str] = {
    "price_tier_compare": "【主力价格锚点对比】用清晰价位梯队做性价比对比（如：几十元百元通码易刺肤卷边吃灰 vs 两三百单件/千元档套装剪裁舒适性价比超高 vs 线下3980–6980门店高溢价）",
    "price_and_comfort": "【价格锚点 + 舒适度】拆解3980/6980高价多花在门店营销，点明衣服要穿得久才有效，几百元单件或千元档套装把亲肤透气不刺人做到位就非常值",
    "price_and_service": "【价格锚点 + 1对1老师指导】对比自己盲买通码反复踩雷花冤枉钱 vs 合理预算（单件两三百/套装千元档）配1对1老师量体配码一次穿合身，少交试错学费",
    "budget_flexible_anchor": "【丰俭由人 + 具体价位带攻略】线条修饰效果与价格无直接关系：入门单件200–400元、成套千元档、预算宽裕升级高支亲肤网纱，拒绝盲冲6980虚高溢价",
    "comfort_and_service": "【舒适度 + 1对1指导（轻价格调剂）】自然带出亲肤不刺人穿得久 + 1对1老师量体少走弯路，可顺带一句别盲买高溢价或低质通码",
}

PRICE_ANCHOR_TIERS: dict[str, str] = {
    "low_tier": "几十元–99元通码：面料偏硬易刺皮肤、一坐就卷边变形，买两三条吃灰反而花冤枉钱",
    "value_tier": "单件200–400元 / 三件套千元档（800–1200元）：透气六角网孔 + 平缝防卷剪裁 + 精准配码，日常穿得住、高性价比稳妥区间",
    "high_markup_tier": "线下门店/美容院 3980–6980元甚至上万：核心差价多在门店房租、层层提成与包装溢价，非高预算没必要硬冲",
}

# ==============================================================================
# 4. Pro v1.4 Visual Modes (DEFAULT = real_person_tryon + Cleavage-Only Light Motion Blur!)
# ==============================================================================
VISUAL_MODES: dict[str, dict[str, str]] = {
    "real_person_tryon": {
        "cn": "主力模式 A · 真人 5 维脖子以下好身材居家试穿实拍 + 仅乳沟区轻量水平运动模糊（三角区不处理）",
        "post_process": "render_single_shot.py --style clean --cleavage-motion-blur --pose-preset <pose>",
    },
    "before_after_split": {
        "cn": "主力模式 B · 左右同框穿戴前后对镜掀衣实拍对比（日常微胖/产后真实女性 + 举手机遮脸 + 同扇门同件掀衣 + 左自然小腹 vs 右穿体雕腰夹流畅收腰 + 双图仅乳沟区运动模糊，零文字）",
        "post_process": "render_single_shot.py --style clean --cleavage-motion-blur --pose-preset mirror_phone_lifted_shirt_split",
    },
    "mannequin_atelier": {
        "cn": "可选备用 · 亚麻打版人台（0 真人皮肤）",
        "post_process": "render_single_shot.py --style clean",
    },
    "wardrobe_flatlay": {
        "cn": "可选备用 · 衣橱木衣架外衣同框 + 台面整齐叠放内搭（0 真人皮肤）",
        "post_process": "render_single_shot.py --style clean",
    },
    "full_outerwear_ootd": {
        "cn": "可选备用 · 真人完整外衣穿搭中全景（0 露内衣）",
        "post_process": "render_single_shot.py --style clean",
    },
    "fabric_macro_flatlay": {
        "cn": "可选备用 · 静物平铺与六角透气网孔微距（0 真人皮肤）",
        "post_process": "render_single_shot.py --style clean",
    },
}

GARMENT_SPECS: dict[str, dict[str, str]] = {
    "champagne_3pc": {
        "ref": "resources/ref_realshot_champagne.jpg",
        "cn": "香槟米色蕾丝三件套（宽肩带承托+腰夹+高腰平角裤）",
        "en": (
            "champagne-beige tailored 3-piece lace shaping innerwear set "
            "(supportive floral lace bodice with wide straps, structured smoothing "
            "center-lace waist cincher, and high-waist mid-thigh shaping shorts with delicate flat lace hems)"
        ),
    },
    "black_corset_3pc": {
        "ref": "resources/ref_garment_black_corset_3pc.jpg",
        "cn": "纯黑前排扣腰夹三件套（高弹网纱+多排扣腰夹+平口平角裤）",
        "en": (
            "pure matte-black tailored 3-piece corset shaping innerwear set "
            "(scalloped black lace supportive bodice, structured front hook-and-eye "
            "multi-row waist cincher smoothly contouring the abdomen, and black high-waist "
            "mid-thigh shaping shorts with sheer diagonal mesh thigh panels and scalloped lace hems)"
        ),
    },
    "black_teal_bodysuit": {
        "ref": "resources/ref_garment_black_teal.jpg",
        "cn": "黑色蓝绿刺绣高背连体款（高背加宽包覆+透气网纱）",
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
        "cn": "32岁自律瑜伽产后极佳身材中国女性（166cm/48kg，直角肩精致锁骨、纤细紧致手臂、小蛮腰与流畅沙漏腰臀比、修长紧致大腿）",
        "en": (
            "a fit 32-year-old Chinese woman with an enviable sculpted hourglass figure "
            "(166cm, 48kg, delicate straight shoulders, defined collarbones, slender toned arms, "
            "narrow cinched waist, flat toned abdomen, smooth shapely rounded hips, and slender straight toned thighs), "
            "authentic natural skin texture"
        ),
        "outerwear_en": (
            "a warm fit 32-year-old Chinese mother with a soft low ponytail, FULLY AND MODESTLY DRESSED in a complete "
            "opaque warm-oatmeal crew-neck long-sleeve fitted fine-knit midi dress reaching below the knees"
        ),
    },
    "office_lady_29": {
        "cn": "29岁高挑健身职场模特身材中国女性（170cm/50kg，直角肩锁骨、纤细手臂、极细蜂腰与饱满流畅翘臀曲线、笔直修长美腿）",
        "en": (
            "a tall, fit 29-year-old Chinese woman with a graceful model-proportioned hourglass silhouette "
            "(170cm, 50kg, crisp straight shoulders, delicate collarbones, slender toned arms, "
            "sharply defined slim waist, flat taut tummy, smooth shapely hip curve, and long slender toned thighs), "
            "authentic natural skin tone"
        ),
        "outerwear_en": (
            "a poised fit 29-year-old Chinese office woman with shoulder-length dark brown hair, FULLY AND MODESTLY DRESSED "
            "in a fully buttoned ivory long-sleeve silk blouse tucked cleanly into a tailored high-waist camel midi skirt"
        ),
    },
    "curvy_pear_35": {
        "cn": "35岁黄金腰臀比自律轻熟沙漏身材中国女性（167cm/50kg，纤瘦肩臂、极致纤细腰身、饱满紧致曲线胯臀、匀称修长紧致大腿）",
        "en": (
            "a fit 35-year-old Chinese woman with a striking high-contrast sculpted hourglass figure "
            "(167cm, 50kg, narrow graceful shoulders, defined collarbones, slender toned arms, "
            "tiny cinched waist, flat toned midsection, shapely lifted rounded hip curve, and firm slender thighs), "
            "authentic natural skin texture"
        ),
        "outerwear_en": (
            "a graceful fit 35-year-old Chinese woman with hair pinned up neatly, FULLY AND MODESTLY DRESSED in a complete "
            "opaque sage-green tailored modern qipao midi dress with modest mandarin collar and three-quarter sleeves"
        ),
    },
    "petite_chic_27": {
        "cn": "27岁精致小骨架黄金比例中国女性（163cm/45kg，精致锁骨直角肩、极细小蛮腰、饱满柔和臀线、纤细紧致大腿）",
        "en": (
            "a slender 27-year-old Chinese woman with refined petite-model hourglass proportions "
            "(163cm, 45kg, delicate narrow shoulders, defined collarbones, slim toned arms, "
            "ultra-trim cinched waist, flat toned tummy, graceful rounded hip proportion, and slender straight thighs), "
            "authentic natural skin texture"
        ),
        "outerwear_en": (
            "a slender 27-year-old petite Chinese woman with straight black hair, FULLY AND MODESTLY DRESSED in a fitted "
            "cream-beige crew-neck long-sleeve knit top paired with tailored high-waist warm-taupe trousers"
        ),
    },
    "elegant_mature_38": {
        "cn": "38岁长期普拉提优雅紧致身材中国女性（168cm/49kg，挺拔直角肩+极简细锁骨链、纤细修长手臂、紧致小蛮腰与流畅S曲线）",
        "en": (
            "a poised, Pilates-toned 38-year-old Chinese woman with an enviable slender hourglass figure "
            "(168cm, 49kg, upright straight shoulders, thin minimalist gold chain around her collarbone, "
            "slender sculpted arms, trim cinched waist, flat toned stomach, smooth graceful hip contour, "
            "and long toned thighs), authentic natural skin texture"
        ),
        "outerwear_en": (
            "a graceful fit 38-year-old Chinese woman with a neat low bun, FULLY AND MODESTLY DRESSED in an opaque "
            "warm-taupe long-sleeve crew-neck fitted ribbed-knit midi dress holding a ceramic mug casually"
        ),
    },
    "bridal_prep_28": {
        "cn": "28岁备婚纤细紧致模特身材中国女性（169cm/48kg，清透自然肤色、精致锁骨、纤瘦手臂、巴掌腰与饱满沙漏曲线、笔直纤细双腿）",
        "en": (
            "a fit 28-year-old Chinese woman with a sculpted model-like hourglass figure "
            "(169cm, 48kg, delicate collarbones and straight shoulders, slender toned arms, "
            "very narrow cinched waist, flat smooth abdomen, graceful shapely hip curve, "
            "and slender straight toned thighs), natural clear warm skin tone"
        ),
        "outerwear_en": (
            "a graceful fit 28-year-old Chinese woman with soft half-up dark hair, FULLY AND MODESTLY DRESSED in a modest "
            "pale-apricot long-sleeve fitted tea-length dress with clean smooth tailoring"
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
        "cn": "明亮客厅穿衣镜旁，外披未系扣的米白薄针织开衫/宽松白衬衫自然展示腰封",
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
        "cn": "落地镜日常随手拍（仅拍脖子以下至大腿中下段，带镜面自然微反光与生活环境纵深）",
        "en": (
            "casual smartphone torso-to-thighs mirror snapshot strictly cropped below the neck (phone out of frame, "
            "faint authentic mirror depth and everyday room ambiance, natural spontaneous composition, zero commercial polish)"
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
            "highlights the sculpted waist indentation and smooth tummy profile naturally"
        ),
    },
}

POSE_SPECS: dict[str, dict[str, str]] = {
    "neck_down_mirror_waist": {
        "cn": "脖子以下（锁骨至大腿中下段）对镜正面站立，绝不露颈部以上，单手轻搭纤腰展示沙漏收腰曲线",
        "en": (
            "STRICTLY cropped cleanly at the base of the neck / collarbone line (ZERO head, ZERO face, ZERO chin, "
            "ZERO jawline, ZERO hair, ZERO phone near face), framing from collarbones/shoulders down to mid-thigh/upper knees; "
            "standing gracefully upright facing a mirror with one slender hand resting lightly on her narrow cinched waist "
            "to highlight the sculpted hourglass curve"
        ),
        "cleavage_box": "0.44,0.09,0.60,0.20",
    },
    "neck_down_pull_hem": {
        "cn": "脖子以下（锁骨至大腿中下段）正面优雅站立，双手自然轻理腰夹下摆，展现纤细小蛮腰与服帖不卷边",
        "en": (
            "STRICTLY cropped cleanly at the base of the neck / collarbone line (ZERO head, ZERO face, ZERO chin, "
            "ZERO jawline, ZERO hair), framing from collarbones/shoulders down to mid-thigh/upper knees; "
            "standing upright facing forward while both slender hands gently smooth the bottom hem of the waist cincher "
            "to showcase the tiny cinched waist and sleek flat fit"
        ),
        "cleavage_box": "0.44,0.08,0.60,0.19",
    },
    "three_quarter_side_waist": {
        "cn": "脖子以下（锁骨至大腿中下段）3/4 优雅半侧身站姿，突出平坦紧致小腹、纤细手臂与沙漏腰臀曲线",
        "en": (
            "STRICTLY cropped cleanly at the base of the neck / collarbone line (ZERO head, ZERO face, ZERO chin, "
            "ZERO jawline, ZERO hair), framing from collarbones/shoulders down to mid-thigh/upper knees; "
            "graceful 3/4 slight-side upright stance clearly showing the flat toned tummy, narrow cinched waist, "
            "slender toned arms, and smooth lifted hip silhouette"
        ),
        "cleavage_box": "0.45,0.09,0.61,0.20",
    },
    "relaxed_hand_on_hip": {
        "cn": "脖子以下（锁骨至大腿中下段）正面微侧，单手轻叉纤腰突出精致直角肩锁骨与迷人沙漏腰臀比",
        "en": (
            "STRICTLY cropped cleanly at the base of the neck / collarbone line (ZERO head, ZERO face, ZERO chin, "
            "ZERO jawline, ZERO hair), framing from collarbones/shoulders down to mid-thigh/upper knees; "
            "poised natural upright posture angled slightly with one slender hand resting lightly on her hip "
            "to emphasize the sculpted hourglass waist-to-hip proportion"
        ),
        "cleavage_box": "0.45,0.08,0.60,0.19",
    },
    "angled_waist_check": {
        "cn": "脖子以下（锁骨至大腿中下段）轻转身微扭腰，手指轻抚腰侧面料展示纤瘦腰线与流畅曲线",
        "en": (
            "STRICTLY cropped cleanly at the base of the neck / collarbone line (ZERO head, ZERO face, ZERO chin, "
            "ZERO jawline, ZERO hair), framing from collarbones/shoulders down to mid-thigh/upper knees; "
            "standing gracefully with a gentle torso turn as one slender hand lightly touches the side waist panel "
            "to showcase the sleek contoured silhouette"
        ),
        "cleavage_box": "0.49,0.09,0.65,0.20",
    },
}

OVERLAY_STYLES = ["clean"]

# ==============================================================================
# 4.5 Pro v1.7 Before/After Split Mirror-Selfie Dynamic Pools (`before_after_split`)
# Authentic relatable everyday Chinese women (56-67kg), phone hiding face, lifted everyday
# outer shirt, identical home door/wardrobe background in both halves, ZERO text/labels.
# ==============================================================================
BEFORE_AFTER_MODELS: dict[str, dict[str, str]] = {
    "apple_everyday_168_67": {
        "cn": "168cm/134斤日常苹果型轻熟女性（自然中长黑茶发，左图自然圆润微鼓小腹、右图收出流畅沙漏腰线）",
        "en": (
            "a relatable everyday 30-year-old Chinese woman (168cm, 67kg, natural medium-length dark brown straight hair "
            "parted softly, light natural fair-warm skin, realistic everyday soft arms and thighs, thin beaded bracelet "
            "on one wrist)"
        ),
        "before_body": (
            "a realistic natural soft slightly protruding rounded lower belly and straighter un-cinched everyday apple-shape "
            "midsection with natural skin texture and natural belly button"
        ),
        "after_body": (
            "a visibly flatter, smoothly contoured abdomen and sleeker naturally cinched hourglass waistline with believable "
            "everyday garment compression"
        ),
    },
    "postpartum_mom_163_60": {
        "cn": "163cm/120斤产后居家宝妈真实身形（齐肩深棕微卷发，左图下腹微松垮显小肚腩、右图温和托腹收平腰线）",
        "en": (
            "a relatable 33-year-old Chinese postpartum mother (163cm, 60kg, natural shoulder-length dark brown hair, "
            "authentic natural skin texture, everyday soft figure, delicate thin gold necklace)"
        ),
        "before_body": (
            "a realistic soft relaxed postpartum lower belly bulge and gently widened everyday waistline with natural "
            "unretouched skin texture"
        ),
        "after_body": (
            "a noticeably smoother, gently lifted lower abdomen and tidy cinched natural waistline with authentic fabric fit"
        ),
    },
    "pear_office_166_64": {
        "cn": "166cm/128斤久坐职场梨形女性（锁骨发自然披散，左图久坐腰腹微圆配宽胯、右图收紧中段凸显腰臀流畅比例）",
        "en": (
            "a relatable 29-year-old Chinese office woman (166cm, 64kg, natural collarbone-length black hair, realistic "
            "everyday pear-shaped proportions with fuller hips and soft thighs, simple watch or hair tie on wrist)"
        ),
        "before_body": (
            "a realistic soft sitting-desk lower tummy fullness and straighter un-sculpted waist above fuller hips"
        ),
        "after_body": (
            "a sleekly tucked-in flatter tummy, cleanly defined narrow waist, and smoothly contoured upper hips with "
            "natural clothing tension"
        ),
    },
    "petite_soft_160_56": {
        "cn": "160cm/112斤小个子圆润腰腹女生（自然披肩黑发，左图腰腹偏直微鼓、右图腰节线清晰利落）",
        "en": (
            "a relatable petite 27-year-old Chinese woman (160cm, 56kg, natural shoulder-length black hair with soft "
            "wispy strands, authentic everyday slightly curvy petite build, simple silver bracelet)"
        ),
        "before_body": (
            "a realistic soft rounded lower stomach and less-defined straight waist typical of everyday relaxed posture"
        ),
        "after_body": (
            "a neatly smoothed flat stomach and distinct higher natural waistline creating a balanced petite hourglass curve"
        ),
    },
    "mature_curvy_167_66": {
        "cn": "167cm/132斤36岁优雅轻熟居家女性（自然低扎/锁骨直发，左图自然放松微圆腰腹、右图穿着贴合收紧中段轮廓）",
        "en": (
            "a relatable 36-year-old Chinese woman (167cm, 66kg, neat dark brown collarbone-length hair, warm natural "
            "skin tone, realistic everyday mature curvy build, minimalist thin wrist bracelet)"
        ),
        "before_body": (
            "a realistic soft relaxed middle tummy fullness and fuller everyday waist typical of a 36-year-old woman"
        ),
        "after_body": (
            "a comfortably flattened smooth midsection and poised natural hourglass curve with crisp fabric tailoring"
        ),
    },
}

BEFORE_AFTER_OUTER_TOPS: dict[str, dict[str, str]] = {
    "sky_blue_cotton_shirt": {
        "cn": "浅蓝日常纯棉衬衫（卷袖掀至上胸处）",
        "en": "an unbuttoned casual sky-blue cotton button-up shirt with sleeves pushed to mid-forearm, lifted and gathered neatly across her upper chest with one hand",
    },
    "cream_knit_cardigan": {
        "cn": "奶白日常薄针织开衫（单手轻掀至上胸处）",
        "en": "an everyday soft cream-white thin ribbed knit cardigan lifted and held neatly across her upper chest with one hand",
    },
    "blue_stripe_shirt": {
        "cn": "蓝白细条纹日常棉衬衫（掀至上胸处）",
        "en": "a relaxed casual blue-and-white fine-striped cotton shirt lifted and bunched cleanly across her upper chest with one hand",
    },
    "oatmeal_sweatshirt": {
        "cn": "浅燕麦日常薄卫衣/针织套头衫（下摆掀起至上胸处）",
        "en": "a casual everyday oatmeal-beige soft cotton pullover top with its hem lifted and held neatly across her upper chest with one hand",
    },
    "sage_cotton_shirt": {
        "cn": "浅豆绿宽松棉麻衬衫（单手轻掀至上胸处）",
        "en": "a relaxed everyday muted sage-green cotton-linen button-up shirt lifted and gathered naturally across her upper chest with one hand",
    },
}

BEFORE_AFTER_PHONE_CASES: list[str] = [
    "a matte pastel lavender-pink smartphone case",
    "a plain matte cream-beige smartphone case",
    "a soft matte dusty-rose smartphone case",
    "a minimalist frosted translucent white smartphone case",
    "a muted matte sage-grey smartphone case",
]

BEFORE_AFTER_SCENES: dict[str, dict[str, str]] = {
    "wood_bedroom_door": {
        "cn": "居家浅暖棕木纹卧室门前（左侧可见银色门把手，门缝笔直零畸变）",
        "en": "standing directly in front of a plain warm-taupe wood-grain Chinese apartment bedroom door with a brushed silver lever door handle visible on the left edge, completely straight vertical door panel lines",
    },
    "cream_wardrobe_door": {
        "cn": "居家奶白哑光定制衣柜门前（柜缝笔直零畸变）",
        "en": "standing directly in front of plain matte cream-white built-in home wardrobe doors with thin straight vertical cabinet seams and zero distortion",
    },
    "light_oak_interior_door": {
        "cn": "原木色居家室内门与浅灰墙角前（门框线条笔直零畸变）",
        "en": "standing directly in front of a plain light-oak Chinese home interior door with a simple matte metallic lever handle and straight unwarped door frame",
    },
    "bedroom_wall_curtain": {
        "cn": "居家浅暖灰卧室墙面与白纱帘一角（墙角与门框笔直零畸变）",
        "en": "standing in front of a calm plain matte warm-greige bedroom wall with the straight vertical edge of a white sheer curtain and wooden doorframe unwarped behind her",
    },
}

# ==============================================================================
# 5. Pro Branch v1.5 Compliance & Anti-Suggestive Redlines (100% Preserved from v1.3/v1.4)
# ==============================================================================
BRAND_BANNED = ["璐比玛斯", "nobeemas"]
PHOTO_META_BANNED = ["无滤镜实拍", "素颜实拍", "无滤镜", "实拍"]
OFF_TARGET_BANNED = ["西服", "西装"]

SUGGESTIVE_BODY_REGEX = (
    r"大胸|巨胸|爆乳|丰满|乳沟|事业线|深\s*v|胸型|胸底盘|胸部|压胸|空杯|跑杯|"
    r"副乳|软肉|肉肉|赘肉|厚肉|卡裆|勒大腿|大腿根|压扁臀|臀线|拨肉|把肉拨|挤出肉"
)
SUGGESTIVE_TOPIC_BANNED = ["大胸显瘦", "副乳"]

FAKE_BUYER_REGEX = (
    r"已经报警|当场报警|刚从派出所|做完笔录|去美容院退钱|差点被美容院|差点在美容院刷|"
    r"前天去美容院|上个月被美容院|我买过|我之前买过|踩雷过四五条|买过五六件|"
    r"姐妹帮选|姐妹救命|在线听劝|换作你们会选|救命这简直是我本人|求推荐"
)

MEDICAL_EFFICACY_REGEX = (
    r"医疗|医用|医美|疗程|功能因子|燃脂|移脂|移动脂肪|锁脂|游离脂肪|脂肪|"
    r"掉了\s*\d+\s*斤|立瘦|丰胸|根治|包治|替代医院|治疗|通乳腺|推脂|拨筋"
)

GENERAL_BANNED = [
    "最强", "最好", "最高", "最顶", "最牛", "最有效", "最划算",
    "第一名", "顶级", "绝无仅有", "独一无二", "绝对", "完美", "彻底", "100%",
    "点赞", "收藏", "扣1", "扣 1", "评论区留", "评论区扣", "评论区打",
    "免费送", "免费领", "免费领取", "私发", "回复领取", "主页有惊喜",
    "进群", "加群", "微信", "私信我", "加我", "加v", "vx", "企微", "手机号", "淘宝", "拼多多",
]

# ==============================================================================
# 5.5 Pro v1.6 Dual Compliant Homepage-Group Soft-Hook Pool (12 Variants)
# Track A (sizing_chart): 主页群文件「软尺自测 & 配码对照表」自取
# Track B (checkin_group): 「细分痛点」轻打卡陪伴群（久坐/产后/旗袍修身裙）
# STRICT REDLINE: Zero 进群/加群/免费领/免费送/私发/私信我/扣1/评论区留/点赞/收藏/微信
# ==============================================================================
SIZING_CHART_RESOURCE = "resources/home-measuring-and-sizing-chart.md"
CHECKIN_PLAYBOOK_RESOURCE = "resources/painpoint-posture-checkin-playbook.md"

SOFT_HOOK_POOL: list[dict[str, str]] = [
    # --- Track A: sizing_chart (主页群文件·软尺自测与配码对照表自取) ---
    {
        "id": "hook_chart_tape_guide",
        "type": "sizing_chart",
        "persona_fit": "measurer",
        "resource": SIZING_CHART_RESOURCE,
        "text": "📌 整理好的《居家软尺自测图解与分码对照表》已放在主页交流群文件里，买前想先核对围度的姐妹随时自取。",
    },
    {
        "id": "hook_chart_pear_split",
        "type": "sizing_chart",
        "persona_fit": "measurer",
        "resource": SIZING_CHART_RESOURCE,
        "text": "📌 梨形与腰臀差偏大的上下分码对照表，我顺手放在主页交流群文件里了，拿不准尺码的姐妹去主页翻一下就行。",
    },
    {
        "id": "hook_chart_torso_fit",
        "type": "sizing_chart",
        "persona_fit": "measurer",
        "resource": SIZING_CHART_RESOURCE,
        "text": "📌 包含下围、自然腰节线与躯干腰长的软尺自测表，已归档在主页姐妹交流群文件里，需要对照配码可以自取。",
    },
    {
        "id": "hook_chart_style_matrix",
        "type": "sizing_chart",
        "persona_fit": "general",
        "resource": SIZING_CHART_RESOURCE,
        "text": "📌 背夹、腰夹与高腰平角裤的身形对号自查表已放在主页群文件里方便自取，挑款前对照一眼少踩不少雷。",
    },
    {
        "id": "hook_chart_fabric_budget",
        "type": "sizing_chart",
        "persona_fit": "designer",
        "resource": SIZING_CHART_RESOURCE,
        "text": "📌 完整的《居家软尺自测与3档价位面料自查表》已传在主页交流群文件里，做性价比攻略时翻一下能省不少试错钱。",
    },
    {
        "id": "hook_chart_seam_check",
        "type": "sizing_chart",
        "persona_fit": "designer",
        "resource": SIZING_CHART_RESOURCE,
        "text": "📌 怕挑错码又怕花冤枉钱的姐妹，我把软尺量法与平缝防卷自查表放主页群文件里了，按需去主页自取即可。",
    },
    # --- Track B: checkin_group (细分痛点·轻打卡陪伴群) ---
    {
        "id": "hook_checkin_office_sitting",
        "type": "checkin_group",
        "persona_fit": "body_coach",
        "resource": CHECKIN_PLAYBOOK_RESOURCE,
        "text": "📌 平时和久坐上班姐妹在主页「14天不含胸体态轻打卡群」互相提醒坐姿、记围度，想找搭子的去主页看一眼就行。",
    },
    {
        "id": "hook_checkin_postpartum",
        "type": "checkin_group",
        "persona_fit": "body_coach",
        "resource": CHECKIN_PLAYBOOK_RESOURCE,
        "text": "📌 产后和带娃姐妹在主页「21天围度记录与舒适穿搭打卡群」里一起互相监督不焦虑，想找同频搭子可以去主页看看。",
    },
    {
        "id": "hook_checkin_dress_qipao",
        "type": "checkin_group",
        "persona_fit": "general",
        "resource": CHECKIN_PLAYBOOK_RESOURCE,
        "text": "📌 备婚或想把旗袍修身裙穿利落的姐妹，主页「30天线条与体态轻打卡群」里有每日记录卡，平时大家一起打卡交流。",
    },
    {
        "id": "hook_checkin_daily_comfort",
        "type": "checkin_group",
        "persona_fit": "body_coach",
        "resource": CHECKIN_PLAYBOOK_RESOURCE,
        "text": "📌 一个人穿容易半途吃灰，主页的体态与围度轻打卡交流群里每天有30秒温和拉伸和穿戴交流，想找搭子去主页就能看到。",
    },
    {
        "id": "hook_checkin_waist_log",
        "type": "checkin_group",
        "persona_fit": "general",
        "resource": CHECKIN_PLAYBOOK_RESOURCE,
        "text": "📌 我把《初始围度记录卡》和每日体态轻打卡模板放在主页交流群里了，想跟着同频姐妹一起记录线条变化的去主页自取。",
    },
    {
        "id": "hook_checkin_anti_slouch",
        "type": "checkin_group",
        "persona_fit": "body_coach",
        "resource": CHECKIN_PLAYBOOK_RESOURCE,
        "text": "📌 久坐圆肩、穿修身衣总显厚重的姐妹，主页体态轻打卡交流群里大家每天一起提醒挺背收腹、顺手交流舒适内搭经验。",
    },
]

SOFT_HOOK_SIGNAL_REGEX = (
    r"主页.*(?:交流群|群文件|打卡群|打卡交流群|自取)|"
    r"(?:交流群|打卡群).*?(?:文件|自取|记录卡|搭子|打卡)|"
    r"(?:对照表|自测表|自查表|记录卡|打卡模板).*(?:主页|自取|群文件|交流群)"
)

DOMAIN_RELEVANCE_REGEX = (
    r"体雕|体雕衣|塑形|内搭|背夹|腰夹|文胸|平角裤|收腹|腰臀|围度|配码|体态|版型|穿戴|网孔|连体|分体|肩背|侧边"
)

STYLE_TELEMETRY_PATTERNS: dict[str, str] = {
    "back_clip": r"背夹款|背夹|高后背|U型高背",
    "waist_clip": r"腰夹款|腰夹|收腹",
    "upper_support": r"文胸|侧边|宽肩带|下围|承托",
    "shaping_shorts": r"平角裤|假胯宽|腿围|裤口",
    "split_or_onepiece": r"连体|分体|三件套|套装|分码",
}

INSIGHT_COMFORT_REGEX = r"舒适|舒服|不刺人|刺人|刺皮肤|亲肤|穿得久|穿的久|穿得住|穿不住|坚持|透气|卷边"
INSIGHT_SERVICE_REGEX = r"1对1|一对一|老师指导|专业指导|量体指导|老师手把手|老师帮|量体配码|老师带"
INSIGHT_BUDGET_REGEX = r"经济条件|预算|几百块|几百|两三百|丰俭由人|价格|价位|性价比|溢价|智商税|千元|百元|3980|6980|\d{3,4}元?"
INSIGHT_PRICE_ANCHOR_REGEX = r"几百|两三百|200|300|400|500|800|千元|1000|3000|3980|6980|几千|上万|百元|性价比|溢价|智商税|价位"
FORMATTING_SYMBOL_REGEX = r"[▪▫▸▹✦•●◆◇🔹🔸📌💡👉👇✅✔️⚠️💰❓①②③④⑤⑥｜]|——"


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
    overlay_style: str = "clean",
    visual_mode: str = "real_person_tryon",
    outer_top_key: str = "sky_blue_cotton_shirt",
    phone_case: str = "",
) -> str:
    g = GARMENT_SPECS[garment_key]
    m = MODEL_SPECS.get(model_key, MODEL_SPECS["postpartum_mom_32"])
    sc = SCENE_SPECS.get(scene_key, SCENE_SPECS["bedroom_mirror_selfie"])
    st = PHOTO_STYLE_SPECS[style_key]
    po = POSE_SPECS.get(pose_key, POSE_SPECS["relaxed_hand_on_hip"])

    if visual_mode == "before_after_split":
        ba_m = BEFORE_AFTER_MODELS.get(model_key, BEFORE_AFTER_MODELS["apple_everyday_168_67"])
        ba_sc = BEFORE_AFTER_SCENES.get(scene_key, BEFORE_AFTER_SCENES["wood_bedroom_door"])
        ba_top = BEFORE_AFTER_OUTER_TOPS.get(outer_top_key, BEFORE_AFTER_OUTER_TOPS["sky_blue_cotton_shirt"])
        case_desc = phone_case or random.choice(BEFORE_AFTER_PHONE_CASES)
        return (
            f"Raw, unedited, filter-free 3:4 vertical side-by-side BEFORE/AFTER mirror-selfie comparison photograph, "
            f"cleanly split vertically down the exact center into TWO equal 50%/50% halves (LEFT half and RIGHT half) "
            f"separated only by a razor-thin natural split seam — ZERO text, ZERO labels, ZERO borders, ZERO arrows. "
            f"STRICT CONTINUITY ACROSS BOTH HALVES: Both the LEFT half and the RIGHT half MUST show the EXACT SAME "
            f"person ({ba_m['en']}), identical hair strands, identical body height and camera distance (framing from "
            f"top of head down to mid-thighs), identical one hand holding {case_desc} directly in front of her face "
            f"(completely concealing her eyes, nose, and mouth for privacy), identical other hand lifting and bunching "
            f"{ba_top['en']}, identical jewelry/bracelet, identical everyday indoor lighting, and identical background "
            f"({ba_sc['en']}) with 100% straight, unwarped vertical door and wall lines in BOTH halves. "
            f"LEFT HALF (Before putting on shaping waist cincher): Wearing a plain modest full-coverage wireless black "
            f"cotton everyday top/sports bra (no deep cleavage) and basic low-rise black cotton safety shorts, naturally "
            f"showing {ba_m['before_body']} (NO waist cincher, NO corset, completely authentic everyday look). "
            f"RIGHT HALF (After putting on the shaping garment): Use the provided reference image ONLY for the exact "
            f"garment construction, color, hook-and-eye closure, and lace/mesh details of the {g['en']}. The EXACT SAME "
            f"woman in the exact same pose and lifted outer shirt now wears the {g['en']} with a modest conservative "
            f"high-coverage upper neckline tucked neatly under her lifted outer shirt (no deep cleavage focus), clearly "
            f"showing {ba_m['after_body']} — authentic realistic fabric compression and crisp hook-and-eye/lace detail "
            f"while keeping the background door and wall lines completely straight and unwarped. "
            f"Photography & lighting style: everyday candid iPhone mirror selfie under soft flat home indoor ceiling light, "
            f"true-to-life slightly muted home color tone, subtle natural smartphone grain, zero studio flash, zero AI polish. "
            f"CRITICAL NEGATIVES: NO text, NO 'Before' or 'After' words, NO Chinese characters, NO English letters, "
            f"NO numbers, NO prices, NO price tags, NO arrows, NO stickers, NO Xiaohongshu app UI, NO '1/6' counter, "
            f"NO phone status bar, NO watermarks, NO logos, NO visible eyes/nose/mouth (face fully hidden behind phone), "
            f"NO deep cleavage focus, NO suggestive pose, NO bent or warped door/wall lines, NO white borders, "
            f"NO airbrushed plastic AI skin, NO beauty filter."
        )

    if visual_mode == "real_person_tryon":
        return (
            f"Use the provided reference image ONLY for the exact garment construction and lace/mesh details, "
            f"completely replacing the original person, pose, lighting, and background (remove all existing text, "
            f"badges, or studio backdrop). "
            f"HARD FRAMING RULE — NOTHING ABOVE THE NECK: The top edge of this 3:4 vertical photograph MUST cut "
            f"cleanly at the base of the neck / collarbone line so ONLY the body from collarbones/shoulders down "
            f"to mid-thigh/upper knees is visible (STRICTLY headless: ZERO head, ZERO face, ZERO chin, ZERO jawline, "
            f"ZERO mouth, ZERO upper neck, ZERO hair or ponytail in frame). "
            f"Raw, unedited, filter-free 3:4 vertical candid home try-on photograph of {m['en']}, "
            f"wearing the {g['en']}. "
            f"Pose & framing: {po['en']}, poised graceful upright fitting posture showcasing a sleek sculpted "
            f"hourglass waist-to-hip figure (modest natural everyday try-on, non-suggestive, conservative neckline coverage). "
            f"Setting: {sc['en']}. "
            f"Photography & lighting style: {st['en']}. "
            f"CRITICAL NEGATIVES: NO head, NO face, NO chin, NO jawline, NO mouth, NO lips, NO ears, NO hair, "
            f"NO ponytail, NO upper neck above collarbones, NO phone held near face, NO thick or heavy arms/thighs/waist, "
            f"NO deep cleavage focus, NO suggestive pose, NO text, NO prices, NO price tags, NO numbers, "
            f"NO currency symbols, NO captions, NO text overlays, NO stickers, NO cards, NO watermarks, NO labels, "
            f"NO brand name, NO logo, NO Chinese characters, NO English letters, NO '1/5' or '3/3' badge, "
            f"NO studio backdrop, NO airbrushed plastic AI skin, NO beauty filter, NO white borders, NO phone UI bars."
        )
    if visual_mode == "mannequin_atelier":
        return (
            f"Photorealistic 3:4 vertical natural daylight photograph inside a bright minimalist fashion atelier studio. "
            f"ZERO real human person, ZERO human skin. "
            f"A classic headless faceless beige raw-linen dressmaker tailoring mannequin on a light oak wooden tripod stand "
            f"is dressed in the {g['en']} from the reference image, angled 3/4 rear-side with a cream measuring tape around the neck. "
            f"Photography style: {st['en']}. "
            f"CRITICAL NEGATIVES: NO real human person, NO human skin, NO face, NO text, NO prices, NO price tags, NO numbers, NO captions, NO stickers, NO logo, NO watermark."
        )
    if visual_mode == "wardrobe_flatlay":
        return (
            f"Photorealistic 3:4 vertical natural daylight photograph of a tidy sunlit minimalist home walk-in closet. "
            f"ZERO real human person, ZERO human skin. Wooden hangers hold an ivory silk shirt, sage qipao, and oatmeal knit dress above a dresser "
            f"where the {g['en']} from the reference image is neatly square-folded beside a cream measuring tape. "
            f"Photography style: {st['en']}. CRITICAL NEGATIVES: NO real human person, NO skin, NO text, NO prices, NO price tags, NO numbers, NO captions, NO stickers, NO logo, NO watermark."
        )
    if visual_mode == "fabric_macro_flatlay":
        return (
            f"Photorealistic 3:4 vertical 45-degree overhead macro flat-lay photograph on a soft oatmeal linen oak table. "
            f"ZERO real human person, ZERO human skin. Close-up of the neatly folded {g['en']} highlighting hexagonal breathable mesh "
            f"and flat seams beside a soft tailor measuring tape. Photography style: {st['en']}. "
            f"CRITICAL NEGATIVES: NO real human person, NO skin, NO text, NO prices, NO price tags, NO numbers, NO captions, NO stickers, NO logo, NO watermark."
        )
    # full_outerwear_ootd
    return (
        f"Photorealistic 3:4 vertical candid everyday lifestyle OOTD photograph of {m['outerwear_en']}, "
        f"standing naturally in {sc['en']}. Complete modest opaque outerwear coverage from neckline to below the knees "
        f"(ZERO visible underwear, ZERO exposed midriff). Medium-full head-to-knees shot, upright poised shoulders. "
        f"Photography style: {st['en']}. CRITICAL NEGATIVES: NO lingerie, NO bare torso, NO text, NO prices, NO price tags, NO numbers, NO captions, NO stickers, NO logo, NO watermark."
    )


def cmd_suggest(args: argparse.Namespace) -> None:
    ledger = load_jsonl_history()
    db_rows = load_xhs_db_history(args.xhs_root, limit=15)
    recent_ledger = ledger[-6:]

    valid_personas = list(PERSONAS.keys())
    if args.persona:
        if args.persona not in PERSONAS:
            raise SystemExit(f"Unknown --persona '{args.persona}'. Valid: {', '.join(valid_personas)}")
        persona = args.persona
    else:
        persona = pick_fresh(valid_personas, [x.get("persona", "") for x in recent_ledger[-2:]])

    persona_spec = PERSONAS[persona]
    persona_history = [x for x in ledger if x.get("persona") == persona][-8:]

    pool = TOPIC_POOL
    if args.topic:
        matched = [t for t in TOPIC_POOL if t["id"] == args.topic]
        if not matched:
            raise SystemExit(f"Unknown --topic '{args.topic}'.")
        topic_item = matched[0]
        if not args.persona:
            persona = topic_item["persona"]
            persona_spec = PERSONAS[persona]
        dim = topic_item["dimension"]
    else:
        if args.dimension:
            if args.dimension not in PRO_DIMENSIONS:
                raise SystemExit(f"Unknown --dimension '{args.dimension}'.")
            cand_topics = [t for t in pool if t["persona"] == persona and t["dimension"] == args.dimension]
            if not cand_topics:
                cand_topics = [t for t in pool if t["dimension"] == args.dimension]
            dim = args.dimension
        else:
            cand_topics = [t for t in pool if t["persona"] == persona]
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

    recent_formats = [x.get("writing_format", "") for x in (persona_history[-3:] or recent_ledger[-3:])]
    w_format = pick_fresh(list(WRITING_FORMATS.keys()), recent_formats)

    if dim == "by_budget":
        a_focus = random.choice(["price_tier_compare", "price_and_comfort", "budget_flexible_anchor"])
    elif dim == "by_fabric":
        a_focus = random.choice(["price_and_comfort", "price_tier_compare"])
    else:
        recent_anchors = [x.get("anchor_focus", "") for x in (persona_history[-3:] or recent_ledger[-3:])]
        # ~85% prioritize price-anchor & comparison focuses for XHS shopping-guide intent
        primary_price_anchors = ["price_tier_compare", "price_and_comfort", "price_and_service", "budget_flexible_anchor"]
        if random.random() < 0.85:
            a_focus = pick_fresh(primary_price_anchors, recent_anchors)
        else:
            a_focus = pick_fresh(list(ANCHOR_FOCUS_OPTIONS.keys()), recent_anchors)

    # Pro v1.7 Visual Modes: supports `real_person_tryon`, `before_after_split`, `auto` (rotates both), plus 0-skin backups
    valid_vmodes = [*VISUAL_MODES.keys(), "auto"]
    req_vmode = (args.visual_mode or "real_person_tryon").strip()
    if req_vmode == "auto":
        recent_vmodes = [x.get("visual_mode", "") for x in recent_ledger[-2:]]
        visual_mode = pick_fresh(["before_after_split", "real_person_tryon"], recent_vmodes)
    elif req_vmode in VISUAL_MODES:
        visual_mode = req_vmode
    else:
        raise SystemExit(f"Unknown --visual-mode '{req_vmode}'. Valid: {', '.join(valid_vmodes)}")

    garment = pick_fresh(list(GARMENT_SPECS.keys()), [x.get("garment_style", "") for x in recent_ledger[-4:]])
    photo_style = pick_fresh(list(PHOTO_STYLE_SPECS.keys()), [x.get("photo_style", "") for x in recent_ledger[-4:]])
    outer_top = ""
    outer_top_desc = ""
    phone_case = ""

    if visual_mode == "before_after_split":
        model = pick_fresh(list(BEFORE_AFTER_MODELS.keys()), [x.get("model_archetype", "") for x in recent_ledger[-4:]])
        scene = pick_fresh(list(BEFORE_AFTER_SCENES.keys()), [x.get("realshot_scene", "") for x in recent_ledger[-4:]])
        outer_top = random.choice(list(BEFORE_AFTER_OUTER_TOPS.keys()))
        outer_top_desc = BEFORE_AFTER_OUTER_TOPS[outer_top]["cn"]
        phone_case = random.choice(BEFORE_AFTER_PHONE_CASES)
        pose = "mirror_phone_lifted_shirt_split"
        model_desc = BEFORE_AFTER_MODELS[model]["cn"]
        scene_desc = BEFORE_AFTER_SCENES[scene]["cn"]
        pose_desc = f"左右同框对镜举手机遮脸 + 单手掀衣（{outer_top_desc}）前后对比"
    else:
        model = pick_fresh(list(MODEL_SPECS.keys()), [x.get("model_archetype", "") for x in recent_ledger[-4:]])
        scene = pick_fresh(list(SCENE_SPECS.keys()), [x.get("realshot_scene", "") for x in recent_ledger[-4:]])
        if scene == "bedroom_mirror_selfie" or photo_style == "mirror_casual_snapshot":
            pose = "neck_down_mirror_waist"
        else:
            non_mirror_poses = [p for p in POSE_SPECS.keys() if p != "neck_down_mirror_waist"]
            pose = pick_fresh(non_mirror_poses, [x.get("pose_angle", "") for x in recent_ledger[-4:]])
        model_desc = MODEL_SPECS[model]["cn"]
        scene_desc = SCENE_SPECS[scene]["cn"]
        pose_desc = POSE_SPECS[pose]["cn"]

    # Strictly enforce clean text-free cover images (ZERO text or price overlays on images)
    overlay = "clean"
    overlay_headline = ""
    overlay_subline = ""
    overlay_position = ""

    # Pro v1.6 Dual Compliant Homepage-Group Soft-Hook Routing
    hook_mode = "none" if args.no_soft_hook else (args.hook_type or "")
    if hook_mode == "none":
        soft_hook = {"id": "", "type": "none", "persona_fit": "", "resource": "", "text": ""}
    else:
        if hook_mode in ("sizing_chart", "checkin_group"):
            chosen_type = hook_mode
        else:
            # Smart persona & dimension routing:
            # - body_coach / daily sitting / housewife / wearing habits / dress scene -> prioritize checkin_group (~75%)
            # - measurer / designer / sizing / budget / fabric / garment craft -> prioritize sizing_chart (~75%)
            if persona == "body_coach" or dim in ("by_occupation_sitting", "by_housewife", "by_wearing_habits"):
                chosen_type = "checkin_group" if random.random() < 0.78 else "sizing_chart"
            elif dim == "by_scene":
                chosen_type = "checkin_group" if random.random() < 0.55 else "sizing_chart"
            else:
                chosen_type = "sizing_chart" if random.random() < 0.75 else "checkin_group"

        pool_by_type = [h for h in SOFT_HOOK_POOL if h["type"] == chosen_type]
        persona_matched = [h for h in pool_by_type if h["persona_fit"] in (persona, "general")]
        cand_hooks = persona_matched or pool_by_type
        recent_hook_ids = [x.get("soft_hook_id", "") for x in recent_ledger[-5:] if x.get("soft_hook_id")]
        chosen_hook_id = pick_fresh([h["id"] for h in cand_hooks], recent_hook_ids)
        soft_hook = next(h for h in cand_hooks if h["id"] == chosen_hook_id)

    ready_prompt = build_dynamic_prompt(
        garment,
        model,
        scene,
        photo_style,
        pose,
        overlay,
        visual_mode=visual_mode,
        outer_top_key=outer_top or "sky_blue_cotton_shirt",
        phone_case=phone_case,
    )
    needs_ref = visual_mode != "full_outerwear_ootd"
    needs_cleavage_blur = visual_mode in ("real_person_tryon", "before_after_split")
    if visual_mode == "before_after_split":
        cleavage_box = "0.20,0.34,0.31,0.41;0.70,0.35,0.81,0.42"
    elif needs_cleavage_blur and pose in POSE_SPECS:
        cleavage_box = POSE_SPECS[pose]["cleavage_box"]
    else:
        cleavage_box = ""

    post_cmd = (
        f"python scripts/render_single_shot.py --image <raw_img> --style clean "
        f"--cleavage-motion-blur --pose-preset {pose} --out output/note_single.jpg"
        if needs_cleavage_blur
        else "python scripts/render_single_shot.py --image <raw_img> --style clean --out output/note_single.jpg"
    )

    rec = {
        "mode": "Pro Skill v1.7（双主力纯净无字实拍含左右掀衣对比 + 双轨合规主页群软钩子 + 正文价格锚点多档对比 + 段落感符号断句）",
        "image_count": 1,
        "target_body_chars": "240-360 字（含结尾合规软钩子，硬上限 420 字；拆成 4–6 个呼吸感短段，空行隔开 + 符号断句）",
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
            "price_anchor_tiers": PRICE_ANCHOR_TIERS,
            "suggested_title": title_pick,
            "topic_title_ideas": topic_item["titles"],
            "recommended_tags": topic_item["tags"],
            "soft_hook_type": soft_hook["type"],
            "soft_hook_id": soft_hook["id"],
            "soft_hook_text": soft_hook["text"],
            "soft_hook_resource": soft_hook["resource"],
            "visual_mode": visual_mode,
            "visual_mode_desc": VISUAL_MODES[visual_mode]["cn"],
            "attach_garment_ref": needs_ref,
            "cleavage_motion_blur_required": needs_cleavage_blur,
            "recommended_cleavage_box": cleavage_box,
            "garment_style": garment,
            "garment_desc": GARMENT_SPECS[garment]["cn"],
            "reference_image": GARMENT_SPECS[garment]["ref"] if needs_ref else "",
            "model_archetype": model,
            "model_desc": model_desc,
            "realshot_scene": scene,
            "scene_desc": scene_desc,
            "photo_style": photo_style,
            "photo_style_desc": PHOTO_STYLE_SPECS[photo_style]["cn"],
            "pose_angle": pose,
            "pose_desc": pose_desc,
            "outer_top": outer_top,
            "outer_top_desc": outer_top_desc,
            "overlay_style": overlay,
            "overlay_headline": overlay_headline,
            "overlay_subline": overlay_subline,
            "overlay_position": overlay_position,
            "post_process_cmd_hint": post_cmd,
        },
        "v15_rules": {
            "dual_compliant_soft_hook": "正文结尾自然融入 1 句合规主页软钩子（双轨随机：主页群文件《居家软尺自测与配码对照表》自取，或细分痛点体态/围度轻打卡陪伴群）；严禁改写成「进群/加群/免费领/免费送/私发/私信我/扣1/评论区留/点赞/收藏/微信」等平台高危拦截词。",
            "price_anchors_first": "小红书用户核心来做性价比攻略：正文优先融入清晰的价格锚点与多档价位对比（几十元通码 vs 两三百单件/千元档套装 vs 线下3980/6980高溢价），帮读者算清性价比账、拒绝智商税。",
            "paragraph_rhythm_and_symbols": "强段落感排版：全文拆为 4–6 个呼吸感短段（每段建议 25–75 字，空行隔开，严禁 120+ 字大段文字墙），搭配克制清晰的断句符号（💰/▪️/👉/💡/📌/✔️/⚠️/①②③/｜/——）。",
            "cover_text_overlay": "严禁在图片上叠加任何文字或价格标签！所有封面图统一输出纯净无字实拍图（--style clean），仅保留脖子以下好身材构图与仅乳沟区水平运动模糊。",
            "real_person_with_cleavage_motion_blur": "生图默认采用 5 维真人居家试穿实拍（严格脖子以下无头无脸 + 纤细高腰臀比好身材），出图后必须通过 render_single_shot.py --cleavage-motion-blur 仅对乳沟区做适度水平运动模糊（length=41, angle=5°, gaussian=4.5, feather=20, alpha=252），下腹三角区保持 100% 清晰不模糊！",
            "no_suggestive_body_words": "严禁出现：大胸/丰满/乳沟/副乳/软肉/肉肉/赘肉/厚肉/空杯/压胸/跑杯/胸底盘/胸部/卡裆/大腿根/臀线/拨肉，及话题 #大胸显瘦 #副乳",
            "safe_replacements": "用服装工程/体态词替代：上身偏厚实、腋下侧边线条、后背轮廓、上身承托移位、下围贴合度、下摆上滑、裤口紧绷、整理贴合",
            "wide_topics": "3 大账号定位 × 30 脱敏主题宽随机池，覆盖价格对比攻略、量体配码、面料工艺与日常穿戴",
            "flexible_budget": "既做清晰价位对比，也坚持理性丰俭由人，不贩卖焦虑",
            "female_only": "100% 女性受众，严禁西服/西装",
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

    sug_matches = sorted(set(re.findall(SUGGESTIVE_BODY_REGEX, main_text + "\n" + overlay_text, re.IGNORECASE)))
    if sug_matches:
        errors.append(
            f"命中 Pro v1.5 小红书「易引发不当联想」高危身体/肉感词 {sug_matches}！"
            f"请替换为服装工程/体态安全词（如：上身偏厚实、腋下侧边线条、后背轮廓、上身承托移位、下围贴合度、下摆上滑、整理贴合）"
        )
    for st_tag in SUGGESTIVE_TOPIC_BANNED:
        if st_tag in topics:
            errors.append(f"话题 '#{st_tag}' 易触发敏感联想限流，请替换为 #显瘦内搭 / #修身连衣裙 / #微胖穿搭 / #内衣分享")

    fake_match = re.search(FAKE_BUYER_REGEX, main_text)
    if fake_match:
        errors.append(
            f"主帖命中「隐藏卖家/伪装消费者/虚构体验」高危词 '{fake_match.group(0)}'！请改为坦荡专业人设视角"
        )

    med_match = re.search(MEDICAL_EFFICACY_REGEX, main_text + "\n" + " ".join(topics))
    if med_match:
        errors.append(f"主帖/话题命中医疗或功效红线词 '{med_match.group(0)}'")

    if not re.search(DOMAIN_RELEVANCE_REGEX, main_text):
        errors.append("正文未体现女性体雕/塑形内搭/量体配码/版型面料/日常穿戴相关专业主题")

    # Pro v1.5 Paragraph Rhythm & Break-Symbol Check (防大段文字阅读疲劳)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    non_empty_lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    max_line_len = max((len(ln) for ln in non_empty_lines), default=0)
    max_para_len = max((len(p) for p in paragraphs), default=0)
    has_break_symbols = bool(re.search(FORMATTING_SYMBOL_REGEX, body))

    if len(paragraphs) < 2 and len(body) >= 120:
        errors.append("正文缺少空行分段（段落感不足），请拆分为 4–6 个呼吸感短段并加入符号断句")
    elif max_line_len > 130:
        errors.append(f"单行文字过长（{max_line_len} 字，易造成阅读疲劳），请拆成更短段落并加符号断句")
    else:
        if len(paragraphs) < 3 and len(body) >= 150:
            warnings.append(f"当前仅 {len(paragraphs)} 个空行分段，Pro v1.5 建议拆为 4–6 个短段增强呼吸感")
        if max_line_len > 90:
            warnings.append(f"最长单行达 {max_line_len} 字，建议控制在 75 字以内并用空行或符号断句")
    if not has_break_symbols:
        warnings.append("正文未检测到断句视觉符号（建议适当使用 💰/▪️/👉/💡/📌/✔️/⚠️/①②③/｜/—— 提升易读性）")

    styles_covered = {k: bool(re.search(pat, main_text)) for k, pat in STYLE_TELEMETRY_PATTERNS.items()}

    insights_hit = {
        "price_anchor": bool(re.search(INSIGHT_PRICE_ANCHOR_REGEX, main_text)),
        "comfort": bool(re.search(INSIGHT_COMFORT_REGEX, main_text)),
        "service": bool(re.search(INSIGHT_SERVICE_REGEX, main_text)),
        "budget": bool(re.search(INSIGHT_BUDGET_REGEX, main_text)),
    }
    if not any(insights_hit.values()):
        errors.append("正文缺少专业价值视角（请按本次抽签自然融入价格锚点对比、舒适度或1对1老师指导中的 1–2 点）")
    elif not insights_hit["price_anchor"]:
        warnings.append("正文未出现明显价格锚点/价位对比（Pro v1.5 建议结合小红书做攻略需求，多做百元/千元档/3980-6980价位对比）")

    meta = draft.get("meta") if isinstance(draft.get("meta"), dict) else {}
    meta_overlay_style = str(meta.get("overlay_style", "")).strip()
    meta_overlay_head = str(meta.get("overlay_headline", "")).strip()
    meta_overlay_sub = str(meta.get("overlay_subline", "")).strip()

    if overlay_text or meta_overlay_head or meta_overlay_sub:
        errors.append("图片严禁叠加任何文字或价格标签！请将 overlay_text / overlay_headline / overlay_subline 全部留空，并将 overlay_style 设为 clean")
    if meta_overlay_style and meta_overlay_style != "clean":
        errors.append(f"图片严禁叠字！检测到 meta.overlay_style='{meta_overlay_style}'，必须为 'clean'")

    soft_hook_detected = bool(re.search(SOFT_HOOK_SIGNAL_REGEX, body))
    if not soft_hook_detected and str(meta.get("soft_hook_type", "")).strip() != "none":
        warnings.append(
            "正文未检测到合规主页群软钩子（v1.6 建议结尾自然附 1 句主页群文件自测表自取或细分痛点轻打卡群软钩子，严禁写进群/加群/免费领/扣1/私信我）"
        )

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
        "skill_version": "pro-v1.7",
        "title_len": len(title),
        "body_len": len(body),
        "max_body_len": args.max_body_len,
        "wire_desc_len": len(wire_desc),
        "compliance_score": score,
        "layout_check": {
            "paragraph_count": len(paragraphs),
            "max_line_len": max_line_len,
            "max_paragraph_len": max_para_len,
            "has_break_symbols": has_break_symbols,
            "has_overlay_text": bool(overlay_text),
            "soft_hook_detected": soft_hook_detected,
        },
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
        "scope": "Pro女性体雕专业顾问v1.7",
        "persona": args.persona or "",
        "topic_id": args.topic_id or "",
        "visual_mode": args.visual_mode or "real_person_tryon",
        "cleavage_motion_blur_applied": bool(args.cleavage_motion_blur),
        "pro_dimension": args.pro_dimension,
        "writing_format": args.writing_format or "",
        "anchor_focus": args.anchor_focus or "",
        "soft_hook_type": args.soft_hook_type or "",
        "soft_hook_id": args.soft_hook_id or "",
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
    parser = argparse.ArgumentParser(description="Body-Sculpting Pro Advisor Skill v1.7 Planner & Auditor.")
    parser.add_argument("--xhs-root", type=Path, default=DEFAULT_XHS_ROOT, help="Path to local xhs-all-in-one repo")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sug = sub.add_parser(
        "suggest",
        help="Suggest fresh persona + price-anchor topic + dual compliant soft-hook + clean text-free 5D real-person prompt",
    )
    p_sug.add_argument("--persona", type=str, default="", help="measurer | designer | body_coach")
    p_sug.add_argument("--dimension", type=str, default="", help="Optional dimension filter")
    p_sug.add_argument("--topic", type=str, default="", help="Optional specific topic_id")
    p_sug.add_argument(
        "--visual-mode",
        type=str,
        default="real_person_tryon",
        help="Visual mode: real_person_tryon (default) | before_after_split (2-panel mirror comparison) | auto (rotates both) | mannequin_atelier | wardrobe_flatlay | full_outerwear_ootd | fabric_macro_flatlay",
    )
    p_sug.add_argument(
        "--hook-type",
        type=str,
        default="",
        choices=["", "sizing_chart", "checkin_group", "none"],
        help="Dual funnel soft-hook track: empty=auto by persona/topic | sizing_chart | checkin_group | none",
    )
    p_sug.add_argument("--no-soft-hook", action="store_true", help="Disable homepage-group soft-hook recommendation")
    p_sug.add_argument("--no-overlay", action="store_true", help="Always enabled by default (images are strictly text-free clean)")
    p_sug.add_argument("--strict-persona-pool", action="store_true")
    p_sug.set_defaults(func=cmd_suggest)

    p_aud = sub.add_parser("audit", help="Audit Pro v1.7 draft JSON")
    p_aud.add_argument("--draft", type=Path, required=True)
    p_aud.add_argument("--max-body-len", type=int, default=420)
    p_aud.add_argument("--check-topics", action="store_true")
    p_aud.set_defaults(func=cmd_audit)

    p_rec = sub.add_parser("record", help="Record published Pro v1.7 note metadata")
    p_rec.add_argument("--persona", default="")
    p_rec.add_argument("--topic-id", default="")
    p_rec.add_argument("--visual-mode", default="real_person_tryon")
    p_rec.add_argument("--cleavage-motion-blur", action="store_true")
    p_rec.add_argument("--pro-dimension", required=True)
    p_rec.add_argument("--writing-format", default="")
    p_rec.add_argument("--anchor-focus", default="")
    p_rec.add_argument("--soft-hook-type", default="")
    p_rec.add_argument("--soft-hook-id", default="")
    p_rec.add_argument("--garment-style", required=True)
    p_rec.add_argument("--model-archetype", default="")
    p_rec.add_argument("--realshot-scene", required=True)
    p_rec.add_argument("--photo-style", default="")
    p_rec.add_argument("--pose-angle", default="")
    p_rec.add_argument("--overlay-style", default="clean")
    p_rec.add_argument("--title", required=True)
    p_rec.add_argument("--body-len", type=int, default=0)
    p_rec.add_argument("--note-id", default="")
    p_rec.add_argument("--prompt-summary", default="")
    p_rec.set_defaults(func=cmd_record)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
