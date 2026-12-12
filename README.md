# 重庆「无三对口 / 摇号 → 艺术比武与官方赛事备赛」高点击多图 Skill（`xhs` 分支 v3.1）

> 🤖 **AI Agent / 新对话快速上手**：读取 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可掌握 v3.1 全流程（本分支仅存于 Git 仓库，**不挂载为本地全局 Skill**）。

v3.1 升级为 **「外层极简抓人 + 内页硬核高收藏」双层 5 图设计**，精准服务重庆没有三对口（只有两对口/一对口/随迁）、不想纯赌摇号概率、提前走全门类艺术特长系统备赛与教委官方赛事（才艺大赛 / 艺术展演 / 艺术活动月）冲奖的家长：

- **图 1 极简手绘抓人封面 (`doodle_hook_cover`)**：淡奶油鼠尾草 / 暖燕麦 / 淡薄荷大留白底 + 圆润手写风粗体 `ZCOOL KuaiLe` 10–18 字痛点发问 + 手刷荧光笔划重点 + 4 款定制蜡笔简笔画插画（零压迫感、高点击、高评论）；
- **图 2–5 硬核干货对照与小班陪跑卡**：内页依次承接「三对口→摇号→艺术比武路径表」「全门类 5 大赛项看点」「专业团队严控人数小班精细化陪跑拆解」「自查行动清单 + 互动提问」，保住收藏率与精准获客转化；
- **硬核合规防禁言**：自动拦截 `包过 / 保过 / 包拿奖 / 100%获奖 / 直接加分 / 密考 / 点招 / 包进 / 进群 / 扣1 / 私信我` 与外链 URL；
- **防降权稀疏挂群 (`--group-policy sparse`)**：每 3 篇仅 1 篇最全汇总表挂官方群卡片，其余 2 篇纯干货护权重，篇篇结尾配精准评论提问。

```bash
python scripts/cq_edu_planner.py suggest --year 27 --focus art_biwu
python scripts/cq_edu_planner.py audit --draft examples/demo-v31-doodle-art-biwu-5slides.json
python scripts/render_cq_deck.py --draft examples/demo-v31-doodle-art-biwu-5slides.json --out-dir output/v31_slides --prefix demo
```
