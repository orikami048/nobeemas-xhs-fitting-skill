# 重庆「无三对口专属 · 幼升小 + 小升初双主线」高点击多图 Skill（`xhs` 分支 v3.4）

> 🤖 **AI Agent / 新对话快速上手**：读取 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可掌握 v3.4 全流程（本分支仅存于 Git 仓库，**不挂载为本地全局 Skill**）。

v3.4 升级为**「篇篇 AI 现画全新手绘插画 · 零复图引擎」**，严格收口为**「重庆幼升小 + 重庆小升初」两块无三对口核心内容**（0 初升高）：

- **图 1 篇篇全新手绘封面 (`doodle_hook_cover` + `generate_cq_doodle.py`)**：每篇按选题现画一张全新纯白底蜡笔手绘插画（自动去灰边裁切 + `multiply` 无缝溶底，彻底告别固定 4 张小人复图）+ `ZCOOL KuaiLe` 圆润手写大字 + 贴字手刷荧光笔；
- **硬核合规防禁言**：自动拦截 `包过 / 保过 / 包拿奖 / 100%获奖 / 直接加分 / 密考 / 点招 / 包进 / 买学位 / 进群 / 扣1 / 私信我` 与外链 URL；
- **防降权稀疏挂群 (`--group-policy sparse`)**：每 3 篇自动均衡覆盖幼升小 + 小升初，仅第 3 篇挂官方群卡片，前 2 篇纯自然流护权重。

```bash
python scripts/cq_edu_planner.py suggest --year 27 --focus art_biwu --stage youshengxiao
python scripts/cq_edu_planner.py audit --draft examples/demo-v33-ysx-no-sanduikou-5slides.json
python scripts/render_cq_deck.py --draft examples/demo-v33-ysx-no-sanduikou-5slides.json --out-dir output/v33_slides --prefix demo
```
