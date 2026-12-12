#!/usr/bin/env python3
"""
Xiaohongshu Pro v1.7 Automated Scheduled Publishing Pipeline.

Runs the full end-to-end Pro v1.7 workflow unattended:
  0. Single-instance lockfile + Account Safety Guard (prevents posting to excluded accounts like '学徒')
  1. Optional random jitter (default 0–8 min in live mode; skipped in --dry-run / --no-jitter)
  2. Draw fresh persona/topic/format/price-anchor/soft-hook/5D-visual plan via `history_and_preflight.py suggest`
  3. Generate compliant 240–360 char Pro v1.7 copy via local `codex exec --output-schema`
     and verify via `history_and_preflight.py audit --check-topics` (auto-retry up to N times on errors)
  4. Acquire 3:4 real-person photo (`fresh` via Codex CLI + garment `--ref`, `library`, or `hybrid`),
     apply mandatory cleavage-only horizontal motion blur (pelvic triangle untouched) via
     `render_single_shot.py --style clean` (STRICTLY text-free image, ZERO text/prices on photo)
  5. Publish directly via local `xhs-all-in-one` (`XhsCreatorApiAdapter` + SQLite `PublishJob`,
     works headless even if the web UI is not running)
  6. Record metadata into `history/published_log.jsonl` and archive clean base photo to `image_library`

Usage:
  # List Xiaohongshu creator accounts currently bound in xhs-all-in-one
  python scripts/auto_publish.py --list-accounts

  # Full dry-run (runs suggest -> Codex copy -> audit -> Codex photo -> clean blur; does NOT publish)
  python scripts/auto_publish.py --dry-run

  # Live run using config/schedule_config.json
  python scripts/auto_publish.py --slot 0830
"""

from __future__ import annotations

import argparse
import ctypes
import json
import logging
import os
import random
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
DEFAULT_CONFIG_PATH = SKILL_ROOT / "config" / "schedule_config.json"
DEFAULT_XHS_ROOT = Path(r"D:\projects\xhs-all-in-one")
DEFAULT_XHS_PYTHON = DEFAULT_XHS_ROOT / "venv" / "Scripts" / "python.exe"
LOCK_FILE = SKILL_ROOT / "output" / "auto_publish.lock"
LOGS_DIR = SKILL_ROOT / "logs"
RUNS_DIR = SKILL_ROOT / "output" / "runs"

sys.path.insert(0, str(SCRIPTS_DIR))
import generate_via_codex as codex_gen  # noqa: E402
import history_and_preflight as preflight  # noqa: E402
import image_library as img_lib  # noqa: E402
import render_single_shot as single_shot  # noqa: E402


DEFAULT_CONFIG: dict[str, Any] = {
    "enabled": True,
    "task_name": "NobeemasXhsProAutoPublish",
    "schedule_times": ["08:30", "11:30", "17:30", "22:00"],
    "jitter_minutes": 8,
    "persona": "",
    "image_mode": "fresh",
    "visual_mode": "real_person_tryon",
    "soft_hook_type": "",
    "archive_generated_to_library": True,
    "account_id": None,
    "account_name": "",
    "exclude_account_names": ["学徒"],
    "is_private": False,
    "check_topics": True,
    "max_copy_retries": 3,
    "copy_timeout_sec": 180,
    "image_timeout_sec": 240,
    "xhs_root": str(DEFAULT_XHS_ROOT),
    "xhs_python": str(DEFAULT_XHS_PYTHON),
}

DRAFT_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["title", "body", "topics"],
    "properties": {
        "title": {
            "type": "string",
            "description": "小红书标题，严格 <= 20 个字，禁止敏感词、品牌名、极限词、导流词",
        },
        "body": {
            "type": "string",
            "description": "小红书正文，200-340字，拆成4-6个呼吸感短段（段间用空行\\n\\n隔开），使用💰/▪️/👉/💡/📌/✔️/⚠️/①②③/｜/——等清晰断句符号",
        },
        "topics": {
            "type": "array",
            "items": {"type": "string"},
            "minItems": 4,
            "maxItems": 6,
            "description": "4-6个不带#号的合规小红书话题词，必须从允许的安全话题池中挑选",
        },
    },
}

SAFE_XHS_TOPICS: list[str] = [
    "体雕",
    "体雕衣",
    "背夹",
    "腰夹",
    "旗袍穿搭",
    "修身连衣裙",
    "职场穿搭",
    "全职妈妈",
    "宝妈穿搭",
    "产后穿搭",
    "久坐",
    "梨形身材穿搭",
    "微胖穿搭",
    "显瘦内搭",
    "收腹内搭",
    "内衣分享",
]


def setup_logger(run_id: str) -> logging.Logger:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOGS_DIR / f"auto_publish_{datetime.now().strftime('%Y-%m-%d')}.log"
    logger = logging.getLogger("nobeemas_auto_publish")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    fmt = logging.Formatter(
        fmt=f"[%(asctime)s] [%(levelname)s] [{run_id}] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger


def load_config(config_path: Path) -> dict[str, Any]:
    cfg = dict(DEFAULT_CONFIG)
    if config_path.exists():
        user_cfg = json.loads(config_path.read_text(encoding="utf-8"))
        if isinstance(user_cfg, dict):
            cfg.update(user_cfg)
    return cfg


def is_pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        STILL_ACTIVE = 259
        handle = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return False
        try:
            exit_code = ctypes.c_ulong()
            if ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                return exit_code.value == STILL_ACTIVE
            return False
        finally:
            ctypes.windll.kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


class RunLock:
    """Single-instance lockfile with stale-PID cleanup."""

    def __init__(self, path: Path, max_age_sec: int = 2700) -> None:
        self.path = path
        self.max_age_sec = max_age_sec
        self.acquired = False

    def acquire(self, logger: logging.Logger) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(2):
            try:
                fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                with os.fdopen(fd, "w", encoding="utf-8") as fp:
                    json.dump(
                        {"pid": os.getpid(), "started_at": datetime.now().isoformat(timespec="seconds")},
                        fp,
                        ensure_ascii=False,
                    )
                self.acquired = True
                return
            except FileExistsError:
                stale = False
                try:
                    age = time.time() - self.path.stat().st_mtime
                    info = json.loads(self.path.read_text(encoding="utf-8"))
                    old_pid = int(info.get("pid", -1))
                    if age > self.max_age_sec or not is_pid_alive(old_pid):
                        stale = True
                        logger.warning("Cleaning stale lockfile (pid=%s, age=%.0fs)", old_pid, age)
                except Exception:
                    stale = True
                if stale:
                    try:
                        self.path.unlink()
                    except Exception:
                        pass
                else:
                    raise RuntimeError(
                        f"Another auto_publish.py instance is already running (lock: {self.path})."
                    )
        raise RuntimeError(f"Failed to acquire lockfile: {self.path}")

    def release(self) -> None:
        if self.acquired:
            try:
                self.path.unlink()
            except Exception:
                pass
            self.acquired = False


def resolve_python_exe(cfg: dict[str, Any]) -> str:
    cand = Path(str(cfg.get("xhs_python") or DEFAULT_XHS_PYTHON))
    if cand.exists():
        return str(cand)
    return sys.executable


def query_xhs_accounts(xhs_root: Path) -> list[dict[str, Any]]:
    db_path = xhs_root / "data" / "spider_xhs.db"
    if not db_path.exists():
        return []
    conn = sqlite3.connect(str(db_path))
    try:
        rows = conn.execute(
            """
            SELECT a.id, a.user_id, a.platform, a.sub_type, a.nickname, a.status, a.updated_at,
                   (SELECT COUNT(*) FROM account_cookie_versions c WHERE c.platform_account_id = a.id) AS cookie_cnt
            FROM platform_accounts a
            WHERE a.platform = 'xhs'
            ORDER BY a.id DESC
            """
        ).fetchall()
        return [
            {
                "id": r[0],
                "user_id": r[1],
                "platform": r[2],
                "sub_type": r[3],
                "nickname": r[4] or "",
                "status": r[5] or "",
                "updated_at": r[6] or "",
                "cookie_versions": int(r[7] or 0),
            }
            for r in rows
        ]
    finally:
        conn.close()


def select_target_account(
    accounts: list[dict[str, Any]],
    account_id: int | None,
    account_name: str,
    exclude_names: list[str],
) -> tuple[dict[str, Any] | None, str]:
    creators = [a for a in accounts if a["sub_type"] == "creator" and a["status"] == "active"]
    if not creators:
        return None, "未在 xhs-all-in-one 中找到状态为 active 的小红书 Creator 账号，请先启动 xhs-all-in-one 扫码登录体雕号。"

    exclude_set = {x.strip() for x in exclude_names if x and x.strip()}

    if account_id is not None:
        matched = [a for a in creators if a["id"] == account_id]
        if not matched:
            return None, f"指定的 account_id={account_id} 不存在或不是 active 的小红书 Creator 账号。"
        acct = matched[0]
        if acct["nickname"] in exclude_set:
            return (
                None,
                f"安全拦截：account_id={account_id}（昵称「{acct['nickname']}」）在防误发排除列表 {sorted(exclude_set)} 中！",
            )
        if acct["cookie_versions"] <= 0:
            return None, f"账号「{acct['nickname']}」(id={acct['id']}) 缺少有效 Cookie，请重新扫码登录。"
        return acct, ""

    if account_name.strip():
        target = account_name.strip()
        if target in exclude_set:
            return None, f"安全拦截：account_name=「{target}」在防误发排除列表 {sorted(exclude_set)} 中！"
        matched = [a for a in creators if a["nickname"] == target]
        if not matched:
            avail = ", ".join(f"{a['nickname']}(id={a['id']})" for a in creators)
            return None, f"未找到昵称为「{target}」的活跃 Creator 账号。当前在线账号: {avail}"
        acct = matched[0]
        if acct["cookie_versions"] <= 0:
            return None, f"账号「{acct['nickname']}」(id={acct['id']}) 缺少有效 Cookie，请重新扫码登录。"
        return acct, ""

    eligible = [a for a in creators if a["nickname"] not in exclude_set and a["cookie_versions"] > 0]
    if not eligible:
        avail = ", ".join(f"{a['nickname']}(id={a['id']}, cookies={a['cookie_versions']})" for a in creators)
        return (
            None,
            f"安全拦截：当前仅检测到被排除或无 Cookie 的账号 [{avail}]（防误发排除列表: {sorted(exclude_set)}）。"
            f"请先在 xhs-all-in-one 登录体雕账号，或在 config/schedule_config.json 中显式配置 account_name / account_id。",
        )
    return eligible[0], ""


def run_suggest(
    py_exe: str,
    xhs_root: Path,
    persona: str,
    visual_mode: str,
    soft_hook_type: str = "",
) -> dict[str, Any]:
    cmd = [
        py_exe,
        str(SCRIPTS_DIR / "history_and_preflight.py"),
        "--xhs-root",
        str(xhs_root),
        "suggest",
        "--visual-mode",
        visual_mode,
    ]
    if persona.strip():
        cmd += ["--persona", persona.strip()]
    if soft_hook_type.strip():
        cmd += ["--hook-type", soft_hook_type.strip()]

    proc = subprocess.run(
        cmd,
        cwd=str(SKILL_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"suggest failed (rc={proc.returncode}): {proc.stderr or proc.stdout}")
    return json.loads(proc.stdout)


def build_copywriter_prompt(
    suggest: dict[str, Any],
    attempt: int,
    prev_draft: dict[str, Any] | None = None,
    prev_audit: dict[str, Any] | None = None,
) -> str:
    rec = suggest["recommended"]
    tiers = rec.get("price_anchor_tiers") or {}
    avoid_titles = suggest.get("avoid_recent_titles") or []
    rec_tags = rec.get("recommended_tags") or []

    retry_block = ""
    if attempt > 1 and prev_draft and prev_audit:
        errs = prev_audit.get("errors") or []
        warns = prev_audit.get("warnings") or []
        retry_block = (
            "\n\n【重要：上一版草稿未通过合规/去重预检，请彻底修正以下问题后重新输出】\n"
            f"- 上一版标题: {prev_draft.get('title', '')}\n"
            f"- 必须消除的错误 (errors): {json.dumps(errs, ensure_ascii=False)}\n"
            f"- 需注意的警告 (warnings): {json.dumps(warns, ensure_ascii=False)}\n"
        )

    soft_hook_type = str(rec.get("soft_hook_type") or "")
    soft_hook_text = str(rec.get("soft_hook_text") or "").strip()
    soft_hook_line = (
        f"- 结尾合规主页群软钩子（类型={soft_hook_type}，请在正文最后一段自然融入或直接参考使用，严禁改写成 进群/加群/免费领/免费送/私发/私信我/扣1/评论区留/点赞/收藏/微信）：\n  {soft_hook_text}"
        if soft_hook_text
        else "- 结尾软钩子：本篇不添加群引流软钩子，保持纯干货收尾。"
    )

    return f"""你现在是小红书女性体雕专业顾问内容创作者（Pro Skill v1.7）。请严格按本次抽签方案，现写 1 篇全新原创、高性价比攻略心智、100% 合规脱敏的小红书图文笔记，并严格按 JSON Schema 输出结果（只输出 JSON，不要输出任何额外说明或代码块标记）。

【本次抽签参数】
- 账号定位：{rec['persona_cn']}（{rec['persona']}）
- 说话口吻：{rec['persona_tone']}
- 选题主题：{rec['topic_cn']}（topic_id={rec['topic_id']}）
- 切入角度：{rec['topic_angle']}
- 维度方向：{rec['dimension_desc']}
- 正文版式：{rec['writing_format']} —— {rec['writing_format_desc']}
- 价格/价值锚点侧重：{rec['anchor_focus']} —— {rec['anchor_focus_desc']}
- 参考三档价位锚点（用自己的自然口语重述，不要生搬硬套）：
  * 低价通码：{tiers.get('low_tier', '')}
  * 高性价比区间：{tiers.get('value_tier', '')}
  * 线下高溢价：{tiers.get('high_markup_tier', '')}
- 参考标题灵感（请原创微调或另起同主题高点击标题，<=20字）：{rec['suggested_title']} / {json.dumps(rec.get('topic_title_ideas', []), ensure_ascii=False)}
- 建议优先使用的话题词（从中选4-6个，仅限安全话题池）：{json.dumps(rec_tags, ensure_ascii=False)}
- 允许的安全话题白名单：{json.dumps(SAFE_XHS_TOPICS, ensure_ascii=False)}
{soft_hook_line}
- 严禁雷同的近期标题：{json.dumps(avoid_titles, ensure_ascii=False)}

【Pro v1.7 绝对硬红线（触碰任意一条即判失败）】
1. **字数与强段落感排版**：
   - 标题 <= 20 个字符（不含多余标点堆砌）。
   - 正文（含结尾软钩子）严格控制在 **240–360 字**（绝对不能超 400 字，不能少于 160 字）。
   - 正文必须拆分为 **4–6 个呼吸感短段**，每段之间用空行（`\\n\\n`）隔开；每行/每段建议 25–72 字，严禁出现超过 100 字的单行文字墙！
   - 必须自然使用 3–5 个清晰断句视觉符号（`💰` / `▪️` / `👉` / `💡` / `📌` / `✔️` / `⚠️` / `①②③` / `｜` / `——`）。
   - 正文中**不要**自带 `#话题#` 标签（话题单独放在 `topics` 数组里，发布器会自动挂载）。
2. **价格锚点 + 合规主页软钩子**：
   - 正文必须自然融入清晰的价格锚点/价位对比（如几十元通码 vs 单件两三百/千元档套装 vs 线下3980/6980溢价）或理性预算/舒适度/1对1量体指导，不贩卖身材焦虑；
   - 若本次抽签提供了结尾软钩子，最后一段自然带出「主页交流群文件自取」或「主页细分痛点体态/围度轻打卡群」，严禁出现 `进群` / `加群` / `免费领` / `私发` 等限流词。
3. **严禁小红书「易引发不当联想」高危身体/肉感词（标题与正文全禁！）**：
   - 绝对禁用：`大胸`、`巨胸`、`爆乳`、`丰满`、`乳沟`、`事业线`、`深V`、`胸型`、`胸底盘`、`胸部`、`压胸`、`空杯`、`跑杯`、`副乳`、`软肉`、`肉肉`、`赘肉`、`厚肉`、`卡裆`、`勒大腿`、`大腿根`、`压扁臀`、`臀线`、`拨肉`、`把肉拨`、`挤出肉`；
   - 严禁话题：`大胸显瘦`、`副乳`；
   - 必须改用安全服装工程/体态词：`上身偏厚实`、`腋下侧边线条`、`后背轮廓`、`上身承托移位`、`下围贴合度`、`下摆上滑`、`裤口紧绷`、`整理贴合`。
4. **反伪装买家 / 反医疗 / 反品牌 / 反广告法极限词 / 反导流（全稿全禁！）**：
   - 坦荡用「{rec['persona_cn']}」专业视角分享，严禁伪装消费者（禁`我买过`、`踩雷过`、`去美容院退钱`、`姐妹帮选`、`求推荐`、`在线听劝`）；
   - 严禁任何品牌名（`璐比玛斯`、`nobeemas`）、城市名、男性/西服词（`西服`、`西装`）、生图词（`无滤镜`、`实拍`）；
   - 严禁医疗/功效/脂肪词（`医疗`、`医用`、`医美`、`疗程`、`燃脂`、`移脂`、`脂肪`、`立瘦`、`丰胸`、`根治`、`治疗`）；
   - 严禁广告法极限词（`最强`、`最好`、`最高`、`最顶`、`最划算`、`第一名`、`顶级`、`绝对`、`完美`、`彻底`、`100%`）；
   - 严禁任何导流/互动诱导词（`进群`、`加群`、`扣1`、`评论区留`、`点赞`、`收藏`、`免费送`、`免费领`、`私发`、`私信我`、`微信`、`vx`、`加我`、`加v`、`淘宝`、`拼多多`、`免费上门`、`终生免费换新`、`源头厂`）。
5. **100% 女性受众、全国自然流**：不提任何城市或地区名。{retry_block}
"""


def extract_json_object(raw_text: str) -> dict[str, Any]:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if m:
        obj = json.loads(m.group(0))
        if isinstance(obj, dict):
            return obj
    raise ValueError(f"Unable to parse JSON object from Codex output: {raw_text[:400]}")


def generate_copy_via_codex(
    prompt: str,
    run_dir: Path,
    attempt: int,
    timeout_sec: int = 180,
) -> dict[str, Any]:
    codex_exe = codex_gen.find_codex_exe()
    schema_file = run_dir / "draft_schema.json"
    schema_file.write_text(json.dumps(DRAFT_JSON_SCHEMA, ensure_ascii=False, indent=2), encoding="utf-8")
    last_msg_file = run_dir / f"codex_copy_attempt_{attempt}.json"

    cmd = [
        codex_exe,
        "exec",
        "--skip-git-repo-check",
        "--ephemeral",
        "-s",
        "read-only",
        "-C",
        str(run_dir),
        "--output-schema",
        str(schema_file),
        "-o",
        str(last_msg_file),
        "-",
    ]
    proc = subprocess.run(
        cmd,
        input=prompt,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=timeout_sec,
    )
    raw = last_msg_file.read_text(encoding="utf-8", errors="replace").strip() if last_msg_file.exists() else ""
    if not raw:
        raw = (proc.stdout or "").strip()
    if proc.returncode != 0 and not raw:
        raise RuntimeError(f"codex exec copywriting failed (rc={proc.returncode}): {(proc.stderr or '')[-600:]}")
    return extract_json_object(raw)


def sanitize_topics(raw_topics: list[Any], fallback_tags: list[str]) -> list[str]:
    safe_set = set(SAFE_XHS_TOPICS)
    cleaned: list[str] = []
    for t in raw_topics or []:
        s = str(t).strip().lstrip("#").strip()
        if s in safe_set and s not in cleaned:
            cleaned.append(s)
    for t in fallback_tags or []:
        s = str(t).strip().lstrip("#").strip()
        if s in safe_set and s not in cleaned:
            cleaned.append(s)
        if len(cleaned) >= 5:
            break
    for t in ("体雕", "体雕衣", "内衣分享", "显瘦内搭", "收腹内搭"):
        if len(cleaned) >= 5:
            break
        if t not in cleaned:
            cleaned.append(t)
    return cleaned[:6]


def run_audit(
    py_exe: str,
    xhs_root: Path,
    draft_path: Path,
    check_topics: bool,
) -> tuple[bool, dict[str, Any]]:
    cmd = [
        py_exe,
        str(SCRIPTS_DIR / "history_and_preflight.py"),
        "--xhs-root",
        str(xhs_root),
        "audit",
        "--draft",
        str(draft_path),
    ]
    if check_topics:
        cmd.append("--check-topics")

    proc = subprocess.run(
        cmd,
        cwd=str(SKILL_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=90,
    )
    out = (proc.stdout or "").strip()
    try:
        report = extract_json_object(out)
    except Exception as exc:
        raise RuntimeError(
            f"audit did not return valid JSON (rc={proc.returncode}): stdout={out[:400]} stderr={(proc.stderr or '')[:400]}"
        ) from exc
    return bool(report.get("passed")) and proc.returncode == 0, report


def build_draft_payload(
    copy_obj: dict[str, Any],
    suggest: dict[str, Any],
    is_private: bool,
) -> dict[str, Any]:
    rec = suggest["recommended"]
    title = str(copy_obj.get("title", "")).strip()
    body = str(copy_obj.get("body", "")).strip()
    body = re.sub(r"\r\n?", "\n", body)
    topics = sanitize_topics(copy_obj.get("topics") or [], rec.get("recommended_tags") or [])

    return {
        "title": title,
        "body": body,
        "topics": topics,
        "location": "",
        "images": ["output/note_single.jpg"],
        "overlay_text": "",
        "image_prompt": suggest.get("ready_image_prompt", ""),
        "is_private": bool(is_private),
        "meta": {
            "persona": rec["persona"],
            "topic_id": rec["topic_id"],
            "pro_dimension": rec["pro_dimension"],
            "writing_format": rec["writing_format"],
            "anchor_focus": rec["anchor_focus"],
            "soft_hook_type": rec.get("soft_hook_type", ""),
            "soft_hook_id": rec.get("soft_hook_id", ""),
            "garment_style": rec["garment_style"],
            "model_archetype": rec["model_archetype"],
            "realshot_scene": rec["realshot_scene"],
            "photo_style": rec["photo_style"],
            "pose_angle": rec["pose_angle"],
            "overlay_style": "clean",
            "visual_mode": rec["visual_mode"],
            "cleavage_motion_blur_required": bool(rec.get("cleavage_motion_blur_required", True)),
        },
    }


def generate_and_audit_copy(
    py_exe: str,
    xhs_root: Path,
    suggest: dict[str, Any],
    run_dir: Path,
    is_private: bool,
    check_topics: bool,
    max_retries: int,
    timeout_sec: int,
    logger: logging.Logger,
) -> tuple[dict[str, Any], dict[str, Any]]:
    prev_draft: dict[str, Any] | None = None
    prev_audit: dict[str, Any] | None = None
    draft_path = run_dir / "draft.json"

    for attempt in range(1, max_retries + 1):
        logger.info("Step 2 [%d/%d]: Generating Pro v1.7 copy via Codex CLI...", attempt, max_retries)
        prompt = build_copywriter_prompt(suggest, attempt, prev_draft, prev_audit)
        copy_obj = generate_copy_via_codex(prompt, run_dir, attempt, timeout_sec=timeout_sec)
        draft = build_draft_payload(copy_obj, suggest, is_private=is_private)
        draft_path.write_text(json.dumps(draft, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        passed, report = run_audit(py_exe, xhs_root, draft_path, check_topics=check_topics)
        (run_dir / f"audit_attempt_{attempt}.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        # Treat high similarity warnings as retryable unless last attempt
        sim_warnings = [w for w in (report.get("warnings") or []) if "相似度过高" in str(w)]
        if passed and not sim_warnings:
            logger.info(
                "Audit PASSED on attempt %d: score=%s, title_len=%s, body_len=%s, paragraphs=%s",
                attempt,
                report.get("compliance_score"),
                report.get("title_len"),
                report.get("body_len"),
                (report.get("layout_check") or {}).get("paragraph_count"),
            )
            (run_dir / "audit.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            return draft, report

        if passed and sim_warnings and attempt == max_retries:
            logger.warning("Audit passed on final attempt with similarity warning: %s", sim_warnings)
            (run_dir / "audit.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            return draft, report

        logger.warning(
            "Audit retry needed (attempt %d/%d): errors=%s sim_warnings=%s",
            attempt,
            max_retries,
            report.get("errors"),
            sim_warnings,
        )
        prev_draft = draft
        prev_audit = report

    raise RuntimeError(
        f"Copy failed Pro v1.7 audit after {max_retries} attempts: {(prev_audit or {}).get('errors')}"
    )


def pick_library_photo(prefer_neck_down: bool = True, visual_mode: str = "") -> dict[str, Any]:
    manifest = img_lib.load_manifest()
    items = manifest.get("items", [])
    real_items = [
        x for x in items if x.get("visual_mode") in ("real_person_tryon", "before_after_split", "legacy_tryon")
    ]
    if visual_mode in ("real_person_tryon", "before_after_split"):
        filtered = [x for x in real_items if x.get("visual_mode") == visual_mode]
        if filtered:
            real_items = filtered
    if not real_items:
        raise RuntimeError("No real-person photos in image_library/manifest.json")
    pool = real_items
    if prefer_neck_down:
        v14_plus = [
            x
            for x in real_items
            if x.get("cleavage_motion_blur_applied") or x.get("visual_mode") == "before_after_split"
        ]
        if v14_plus:
            pool = v14_plus
    min_used = min(int(x.get("used_count", 0)) for x in pool)
    candidates = [x for x in pool if int(x.get("used_count", 0)) == min_used]
    chosen = random.choice(candidates)
    out = dict(chosen)
    out["abs_path"] = str((SKILL_ROOT / chosen["file"]).resolve())
    return out


def mark_library_item_used(item_id: str) -> None:
    manifest = img_lib.load_manifest()
    for it in manifest.get("items", []):
        if it.get("id") == item_id:
            it["used_count"] = int(it.get("used_count", 0)) + 1
            it["last_used_at"] = datetime.now().isoformat(timespec="seconds")
            break
    img_lib.save_manifest(manifest)


def resolve_effective_image_mode(image_mode: str, skip_image_gen: bool) -> str:
    if skip_image_gen:
        return "library"
    if image_mode == "hybrid":
        # Morning & noon slots (<15:00) generate fresh; evening slots rotate from library
        return "fresh" if datetime.now().hour < 15 else "library"
    return image_mode


def prepare_cover_image(
    suggest: dict[str, Any],
    draft: dict[str, Any],
    run_dir: Path,
    effective_mode: str,
    image_timeout_sec: int,
    logger: logging.Logger,
) -> dict[str, Any]:
    rec = suggest["recommended"]
    meta = draft["meta"]
    out_jpg = run_dir / "note_single.jpg"

    raw_photo_path: Path
    library_item: dict[str, Any] | None = None
    need_blur = False
    cleavage_box = single_shot.POSE_CLEAVAGE_BOXES.get(
        rec["pose_angle"], (0.45, 0.08, 0.60, 0.19)
    )

    if effective_mode == "fresh":
        raw_photo_path = run_dir / "raw_codex.png"
        ref_rel = rec.get("reference_image", "")
        ref_abs = (SKILL_ROOT / ref_rel).resolve() if ref_rel else None
        logger.info(
            "Step 3: Generating fresh 5D real-person photo via Codex CLI (garment=%s, model=%s, scene=%s, pose=%s, ref=%s)...",
            rec["garment_style"],
            rec["model_archetype"],
            rec["realshot_scene"],
            rec["pose_angle"],
            ref_rel,
        )
        codex_gen.generate_via_codex(
            prompt=suggest["ready_image_prompt"],
            out_path=raw_photo_path,
            ref_image=ref_abs,
            timeout_sec=image_timeout_sec,
        )
        need_blur = bool(rec.get("cleavage_motion_blur_required", True))
        if rec.get("recommended_cleavage_box"):
            cleavage_box = single_shot.parse_boxes(rec["recommended_cleavage_box"])
    else:
        library_item = pick_library_photo(prefer_neck_down=True, visual_mode=rec.get("visual_mode", ""))
        raw_photo_path = Path(library_item["abs_path"])
        logger.info(
            "Step 3: Picked base photo from image_library: %s (%s, blur_applied=%s)",
            library_item["id"],
            library_item["file"],
            library_item.get("cleavage_motion_blur_applied"),
        )
        need_blur = bool(library_item.get("requires_cleavage_motion_blur", False))
        if library_item.get("cleavage_blur_box"):
            cleavage_box = single_shot.parse_boxes(library_item["cleavage_blur_box"])
        # Keep record metadata aligned with actual picked library photo
        meta["garment_style"] = library_item.get("garment_style", meta["garment_style"])
        meta["model_archetype"] = library_item.get("model_archetype", meta["model_archetype"])
        meta["realshot_scene"] = library_item.get("realshot_scene", meta["realshot_scene"])
        meta["photo_style"] = library_item.get("photo_style", meta["photo_style"])
        meta["pose_angle"] = library_item.get("pose_angle", meta["pose_angle"])

    meta["overlay_style"] = "clean"
    is_multi_box = isinstance(cleavage_box, list) and len(cleavage_box) > 1
    logger.info(
        "Step 4: Rendering clean text-free 1080x1440 cover (style=clean, blur=%s)...",
        need_blur,
    )
    single_shot.render_single(
        src_image=raw_photo_path,
        out_path=out_jpg,
        style="clean",
        headline="",
        subline="",
        phone_grain=0.08,
        cleavage_motion_blur=need_blur,
        cleavage_box=cleavage_box,
        motion_length=31 if is_multi_box else 41,
        motion_feather=14 if is_multi_box else 20,
    )

    draft["images"] = [str(out_jpg.resolve())]
    (run_dir / "draft.json").write_text(json.dumps(draft, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "effective_mode": effective_mode,
        "raw_photo_path": raw_photo_path,
        "final_cover_path": out_jpg,
        "library_item": library_item,
        "cleavage_blur_applied": need_blur or bool((library_item or {}).get("cleavage_motion_blur_applied")),
        "cleavage_box_str": single_shot.format_boxes(cleavage_box),
    }


def publish_to_xhs_direct(
    xhs_root: Path,
    target_account: dict[str, Any],
    draft: dict[str, Any],
    cover_jpg: Path,
    run_id: str,
    logger: logging.Logger,
) -> dict[str, Any]:
    media_dir = xhs_root / "backend" / "app" / "storage" / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    media_name = f"pro_v15_{run_id}.jpg"
    media_dst = media_dir / media_name
    shutil.copy2(cover_jpg, media_dst)
    asset_url_path = f"/api/files/media/{media_name}"

    if str(xhs_root) not in sys.path:
        sys.path.insert(0, str(xhs_root))
    old_cwd = os.getcwd()
    os.chdir(str(xhs_root))
    try:
        from backend.app.adapters.xhs.creator_api_adapter import XhsCreatorApiAdapter  # type: ignore
        from backend.app.api.publish import (  # type: ignore
            DirectPublishJobCreateRequest,
            create_direct_publish_job,
        )
        from backend.app.core.database import SessionLocal  # type: ignore
        from backend.app.models import User  # type: ignore

        db = SessionLocal()
        try:
            user = db.get(User, int(target_account["user_id"]))
            if user is None:
                user = db.query(User).order_by(User.id.asc()).first()
            if user is None:
                raise RuntimeError("No user found in xhs-all-in-one database.")

            req = DirectPublishJobCreateRequest(
                title=draft["title"],
                body=draft["body"],
                topics=draft["topics"],
                location="",
                is_private=bool(draft.get("is_private", False)),
                asset_paths=[asset_url_path],
                platform_account_id=int(target_account["id"]),
                auto_publish=True,
                skip_compliance=False,
            )
            logger.info(
                "Step 5: Publishing directly to XHS account「%s」(id=%s, is_private=%s)...",
                target_account["nickname"],
                target_account["id"],
                req.is_private,
            )
            result = create_direct_publish_job(
                payload=req,
                current_user=user,
                db=db,
                adapter_factory=XhsCreatorApiAdapter,
            )
            return result
        finally:
            db.close()
    finally:
        os.chdir(old_cwd)


def record_publish_history(
    py_exe: str,
    xhs_root: Path,
    draft: dict[str, Any],
    note_id: str,
    image_info: dict[str, Any],
    suggest: dict[str, Any],
    archive_to_library: bool,
    logger: logging.Logger,
) -> None:
    meta = draft["meta"]
    cmd = [
        py_exe,
        str(SCRIPTS_DIR / "history_and_preflight.py"),
        "--xhs-root",
        str(xhs_root),
        "record",
        "--persona",
        str(meta.get("persona", "")),
        "--topic-id",
        str(meta.get("topic_id", "")),
        "--visual-mode",
        str(meta.get("visual_mode", "real_person_tryon")),
        "--pro-dimension",
        str(meta.get("pro_dimension", "")),
        "--writing-format",
        str(meta.get("writing_format", "")),
        "--anchor-focus",
        str(meta.get("anchor_focus", "")),
        "--soft-hook-type",
        str(meta.get("soft_hook_type", "")),
        "--soft-hook-id",
        str(meta.get("soft_hook_id", "")),
        "--garment-style",
        str(meta.get("garment_style", "")),
        "--model-archetype",
        str(meta.get("model_archetype", "")),
        "--realshot-scene",
        str(meta.get("realshot_scene", "")),
        "--photo-style",
        str(meta.get("photo_style", "")),
        "--pose-angle",
        str(meta.get("pose_angle", "")),
        "--overlay-style",
        "clean",
        "--title",
        draft["title"],
        "--body-len",
        str(len(draft["body"])),
        "--note-id",
        note_id,
        "--prompt-summary",
        f"{meta.get('garment_style')}|{meta.get('model_archetype')}|{meta.get('realshot_scene')}|{meta.get('pose_angle')}",
    ]
    if image_info.get("cleavage_blur_applied"):
        cmd.append("--cleavage-motion-blur")

    proc = subprocess.run(
        cmd,
        cwd=str(SKILL_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    if proc.returncode != 0:
        logger.warning("Failed to record published_log.jsonl: %s", proc.stderr or proc.stdout)
    else:
        logger.info("Step 6: Recorded to history/published_log.jsonl (note_id=%s)", note_id)

    if image_info["effective_mode"] == "fresh" and archive_to_library:
        try:
            rec = suggest["recommended"]
            entry = img_lib.add_item_to_library(
                src_image=image_info["raw_photo_path"],
                garment_style=rec["garment_style"],
                model_archetype=rec["model_archetype"],
                realshot_scene=rec["realshot_scene"],
                photo_style=rec["photo_style"],
                pose_angle=rec["pose_angle"],
                prompt=suggest.get("ready_image_prompt", ""),
                visual_mode=rec["visual_mode"],
                apply_cleavage_blur=bool(rec.get("cleavage_motion_blur_required", True)),
                cleavage_blur_box=image_info["cleavage_box_str"],
                source="codex_auto_publish",
                note=f"{rec['model_desc']} / {rec['scene_desc']}（自动发帖入库·仅乳沟运动模糊）",
            )
            mark_library_item_used(entry["id"])
            logger.info("Archived freshly generated base photo into image_library as %s", entry["id"])
        except Exception as exc:
            logger.warning("Could not archive generated image into library: %s", exc)
    elif image_info.get("library_item"):
        mark_library_item_used(image_info["library_item"]["id"])


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Xiaohongshu Pro v1.7 Automated Daily Publishing Pipeline (08:30 / 11:30 / 17:30 / 22:00)."
    )
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to schedule_config.json")
    parser.add_argument("--list-accounts", action="store_true", help="List XHS accounts in xhs-all-in-one DB and exit")
    parser.add_argument("--dry-run", action="store_true", help="Run full pipeline without calling Xiaohongshu publish API")
    parser.add_argument("--skip-image-gen", action="store_true", help="Use image_library photo instead of Codex image gen")
    parser.add_argument("--slot", type=str, default="manual", help="Optional schedule slot label (e.g. 0830/1130/1730/2200)")
    parser.add_argument("--persona", type=str, default="", help="Override persona: measurer | designer | body_coach")
    parser.add_argument(
        "--hook-type",
        type=str,
        default="",
        choices=["", "sizing_chart", "checkin_group", "none"],
        help="Override dual funnel soft-hook type (empty=auto, sizing_chart, checkin_group, none)",
    )
    parser.add_argument("--no-soft-hook", action="store_true", help="Disable homepage-group soft-hook for this run")
    parser.add_argument(
        "--visual-mode",
        type=str,
        default="",
        help="Override visual_mode (e.g. real_person_tryon, before_after_split, auto)",
    )
    parser.add_argument("--image-mode", type=str, default="", choices=["", "fresh", "library", "hybrid"])
    parser.add_argument("--account-id", type=int, default=None, help="Override target platform_account_id")
    parser.add_argument("--account-name", type=str, default="", help="Override target creator account nickname")
    parser.add_argument("--jitter-minutes", type=float, default=None, help="Override random jitter window in minutes")
    parser.add_argument("--no-jitter", action="store_true", help="Disable random jitter delay")
    parser.add_argument("--private", action="store_true", help="Force publishing as private note (仅自己可见)")
    args = parser.parse_args()

    cfg = load_config(args.config)
    xhs_root = Path(str(cfg.get("xhs_root") or DEFAULT_XHS_ROOT))

    # Ensure we run inside xhs-all-in-one venv Python so FastAPI/SQLAlchemy/PIL/NumPy are always available
    xhs_py = Path(str(cfg.get("xhs_python") or DEFAULT_XHS_PYTHON))
    if (
        xhs_py.exists()
        and os.environ.get("NOBEEMAS_VENV_REEXEC") != "1"
        and Path(sys.executable).resolve() != xhs_py.resolve()
    ):
        env = dict(os.environ)
        env["NOBEEMAS_VENV_REEXEC"] = "1"
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        proc = subprocess.run([str(xhs_py), str(Path(__file__).resolve()), *sys.argv[1:]], env=env)
        sys.exit(proc.returncode)

    if args.list_accounts:
        accounts = query_xhs_accounts(xhs_root)
        target, reason = select_target_account(
            accounts,
            account_id=args.account_id if args.account_id is not None else cfg.get("account_id"),
            account_name=args.account_name or str(cfg.get("account_name") or ""),
            exclude_names=list(cfg.get("exclude_account_names") or []),
        )
        print(
            json.dumps(
                {
                    "xhs_db": str(xhs_root / "data" / "spider_xhs.db"),
                    "accounts": accounts,
                    "exclude_account_names": cfg.get("exclude_account_names") or [],
                    "selected_target": target,
                    "status_message": "READY" if target else reason,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        sys.exit(0 if target else 2)

    run_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{args.slot}"
    logger = setup_logger(run_id)

    if not args.dry_run and not cfg.get("enabled", True):
        logger.info("Scheduled publishing is paused (config.enabled=false). Exiting cleanly.")
        return

    lock = RunLock(LOCK_FILE)
    lock.acquire(logger)
    try:
        py_exe = resolve_python_exe(cfg)
        persona = args.persona or str(cfg.get("persona") or "")
        soft_hook_type = "none" if args.no_soft_hook else (args.hook_type or str(cfg.get("soft_hook_type") or ""))
        visual_mode = args.visual_mode or str(cfg.get("visual_mode") or "real_person_tryon")
        image_mode = args.image_mode or str(cfg.get("image_mode") or "fresh")
        effective_mode = resolve_effective_image_mode(image_mode, args.skip_image_gen)
        is_private = bool(args.private or cfg.get("is_private", False))
        account_id = args.account_id if args.account_id is not None else cfg.get("account_id")
        account_name = args.account_name or str(cfg.get("account_name") or "")
        exclude_names = list(cfg.get("exclude_account_names") or [])

        logger.info(
            "Starting Pro v1.7 Auto-Publish | dry_run=%s | slot=%s | image_mode=%s(%s) | persona=%s",
            args.dry_run,
            args.slot,
            image_mode,
            effective_mode,
            persona or "auto-rotate",
        )

        # Step 0: Account safety validation BEFORE spending any Codex tokens
        accounts = query_xhs_accounts(xhs_root)
        target_account, acct_err = select_target_account(accounts, account_id, account_name, exclude_names)
        if target_account is None:
            if args.dry_run:
                logger.warning("DRY-RUN 账号提醒: %s", acct_err)
            else:
                logger.error("ABORT BEFORE GENERATION: %s", acct_err)
                raise SystemExit(2)
        else:
            logger.info(
                "Target Creator Account verified: 「%s」(id=%s, cookies=%s)",
                target_account["nickname"],
                target_account["id"],
                target_account["cookie_versions"],
            )

        # Step 0.5: Random human-like jitter in live mode
        jitter_min = (
            float(args.jitter_minutes)
            if args.jitter_minutes is not None
            else float(cfg.get("jitter_minutes", 8))
        )
        if not args.dry_run and not args.no_jitter and jitter_min > 0:
            delay_sec = random.randint(0, int(round(jitter_min * 60)))
            logger.info("Applying anti-bot random jitter: sleeping %d seconds (%.1f min)...", delay_sec, delay_sec / 60.0)
            time.sleep(delay_sec)

        run_dir = RUNS_DIR / run_id
        run_dir.mkdir(parents=True, exist_ok=True)

        # Step 1: Random draw via history_and_preflight.py suggest
        logger.info("Step 1: Drawing fresh Pro v1.7 topic/persona/soft-hook/5D-visual spec...")
        suggest = run_suggest(
            py_exe,
            xhs_root,
            persona=persona,
            visual_mode=visual_mode,
            soft_hook_type=soft_hook_type,
        )
        (run_dir / "suggest.json").write_text(json.dumps(suggest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        rec = suggest["recommended"]
        logger.info(
            "Selected: persona=%s(%s) | topic=%s | format=%s | hook=%s(%s) | garment=%s | scene=%s | overlay=%s",
            rec["persona"],
            rec["persona_cn"],
            rec["topic_id"],
            rec["writing_format"],
            rec.get("soft_hook_type"),
            rec.get("soft_hook_id"),
            rec["garment_style"],
            rec["realshot_scene"],
            rec["overlay_style"],
        )

        # Step 2: Generate copy via Codex CLI + Automated audit retry loop
        draft, audit_report = generate_and_audit_copy(
            py_exe=py_exe,
            xhs_root=xhs_root,
            suggest=suggest,
            run_dir=run_dir,
            is_private=is_private,
            check_topics=bool(cfg.get("check_topics", True)),
            max_retries=int(cfg.get("max_copy_retries", 3)),
            timeout_sec=int(cfg.get("copy_timeout_sec", 180)),
            logger=logger,
        )

        # Step 3 & 4: Generate/pick photo + cleavage-only blur (strictly text-free clean cover)
        image_info = prepare_cover_image(
            suggest=suggest,
            draft=draft,
            run_dir=run_dir,
            effective_mode=effective_mode,
            image_timeout_sec=int(cfg.get("image_timeout_sec", 240)),
            logger=logger,
        )

        if args.dry_run:
            summary = {
                "mode": "DRY_RUN",
                "run_dir": str(run_dir.resolve()),
                "target_account": target_account,
                "account_warning": acct_err,
                "persona": rec["persona_cn"],
                "topic_id": rec["topic_id"],
                "title": draft["title"],
                "body_len": len(draft["body"]),
                "topics": draft["topics"],
                "overlay_style": draft["meta"]["overlay_style"],
                "overlay_text": draft["overlay_text"],
                "soft_hook_type": draft["meta"].get("soft_hook_type", ""),
                "soft_hook_id": draft["meta"].get("soft_hook_id", ""),
                "soft_hook_detected": (audit_report.get("layout_check") or {}).get("soft_hook_detected"),
                "compliance_score": audit_report.get("compliance_score"),
                "topics_verified": audit_report.get("topics_verified"),
                "final_cover_jpg": str(image_info["final_cover_path"].resolve()),
            }
            (run_dir / "dry_run_summary.json").write_text(
                json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            logger.info("DRY-RUN COMPLETED SUCCESSFULLY! Output saved to: %s", run_dir.resolve())
            print("DRY_RUN_SUMMARY:", json.dumps(summary, ensure_ascii=False, indent=2))
            return

        # Step 5: Live publish via xhs-all-in-one
        assert target_account is not None
        publish_result = publish_to_xhs_direct(
            xhs_root=xhs_root,
            target_account=target_account,
            draft=draft,
            cover_jpg=image_info["final_cover_path"],
            run_id=run_id,
            logger=logger,
        )
        (run_dir / "publish_result.json").write_text(
            json.dumps(publish_result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        note_id = str(publish_result.get("external_note_id") or "")
        logger.info("PUBLISHED SUCCESSFULLY! job_id=%s external_note_id=%s", publish_result.get("id"), note_id)

        # Step 6: Record ledger & archive photo
        record_publish_history(
            py_exe=py_exe,
            xhs_root=xhs_root,
            draft=draft,
            note_id=note_id,
            image_info=image_info,
            suggest=suggest,
            archive_to_library=bool(cfg.get("archive_generated_to_library", True)),
            logger=logger,
        )
    finally:
        lock.release()


if __name__ == "__main__":
    main()
