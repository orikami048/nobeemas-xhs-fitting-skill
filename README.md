# 重庆「无三对口 / 摇号 → 艺术比武与官方赛事备赛」高收藏多图 Skill（`xhs` 分支 v3.0）

> 🤖 **AI Agent / 新对话快速上手**：读取 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可掌握 v3.0 全流程（本分支仅存于 Git 仓库，**不挂载为本地全局 Skill**）。

v3.0 聚焦重庆家长最核心的择校破局链条：**没有三对口（只有两对口/一对口/随迁）不想纯赌摇号概率 → 提前走全门类艺术特长系统备赛与教委官方艺术赛事（才艺大赛 / 艺术展演 / 艺术活动月）冲奖**：

- **100% 5 图高收藏硬核工具卡**：轮换 `school_matrix_sheet`（白底硬核红黑对照表）、`memo_highlight`（备忘录红顶栏/薄荷荧光笔清单）、`red_frame_table`（红框白底路径卡）；
- **全门类通吃 + 专业团队小班限额陪跑转化**：覆盖美术书法、器乐、声乐、舞蹈、朗诵主持 5 大门类，从“专业教研团队 + 严控带练人数小班精细化陪跑 + 赛考全真模拟”合规切入获客；
- **硬核合规防禁言**：自动拦截 `包过 / 保过 / 包拿奖 / 100%获奖 / 直接加分 / 密考 / 点招 / 包进 / 进群 / 扣1 / 私信我` 与外链 URL；
- **防降权稀疏挂群 (`--group-policy sparse`)**：每 3 篇仅 1 篇最全汇总表挂官方群卡片，其余 2 篇纯干货护权重，篇篇结尾配精准评论提问。

```bash
python scripts/cq_edu_planner.py suggest --year 27 --focus art_biwu
python scripts/cq_edu_planner.py audit --draft examples/demo-v30-art-biwu-5slides.json
python scripts/render_cq_deck.py --draft examples/demo-v30-art-biwu-5slides.json --out-dir output/v30_slides --prefix demo
```
