# 小红书隐形种草软广全链路 Skill (v4.0 · `xhs-stealth-seeding`)

可复用的 **「主帖纯软广吃自然流 + 评论区埋钩子收割转化 + 9 大板块 140+ 话题库 + 五维动态单图」** 小红书自动内容生产与发布 Skill。

## v4.0 核心升级
- **彻底告别硬广限流（主帖 vs 评论区分流）**：
  - **主帖 & 单图封面**：0 品牌词、0 医疗/功效词（绝不写`医疗塑形衣`）、0 B 端商业词（绝不在主帖写`不到1000`/`终生免费换新`/`免费上门`/`源头厂`）、160–280 字真人吐槽/紧迫场景急救 + 泛流量穿搭标签；
  - **评论区转化脚本（`comment_script`）**：每篇必配「小号提问 + 主号回复」，在主号回复里自然释放 **「不到 1000 拿下 + 全国女老师免费上门量体试穿 + 终生免费换新」**。
- **内置 9 大板块 140+ 可扩展话题库**：[references/topic-bank.md](./references/topic-bank.md) 由 `suggest` 实时读取抽签（支持 `--category` 指定任意赛道），直接编辑 Markdown 即可扩充题库。
- **内置可扩充图片库 + Codex 批量重绘引擎**：[scripts/image_library.py](./scripts/image_library.py) + [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) 可随时调用本地 Codex 原生生图额度批量生产不同模特、姿势、房间与光线的 `1080×1440` 新图并自动登记至 `image_library/manifest.json`，发帖时可 `pick --mark-used` 零等待防重取图。

## 快速命令速查

```bash
# 1. 全 9 大板块自动避重抽签 + 生成 5 维生图提示词（可用 --category 指定赛道）
python scripts/history_and_preflight.py suggest
python scripts/history_and_preflight.py suggest --category bridal_urgent

# 2. 批量调用本地 Codex CLI 原生生图额度扩充图片库（自动避重 5 维组合并入库）
python scripts/image_library.py generate --count 5
python scripts/image_library.py list
python scripts/image_library.py pick --mark-used

# 3. 双层硬预检（主帖零广/零医疗/零品牌 + 评论区含三大转化钩子 + 100分合规 + 实时话题）
python scripts/history_and_preflight.py audit --draft examples/demo-salon-expose.json --check-topics

# 4. 输出 1 张 1080x1440 无硬广单图（推荐 clean 纯图，或 sticker_tag 仅放情绪句）
python scripts/render_single_shot.py --image ./image_library/photos/lib_001_black_corset_3pc_walkin_closet_wood.jpg --style clean --out ./output/note_single.jpg
```

## 全局挂载与本地发布联动
- **全局 Skill 路径**：`C:\Users\kami\.gemini\config\skills\nobeemas-xhs-fitting\`
- **本地小红书发布平台**：`D:\projects\xhs-all-in-one\start_xhs.bat`
