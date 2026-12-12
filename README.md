# 重庆「无三对口专属 · 幼升小 + 小升初双主线」高点击多图 Skill（`xhs` 分支 v3.3）

> 🤖 **AI Agent / 新对话快速上手**：读取 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可掌握 v3.3 全流程（本分支仅存于 Git 仓库，**不挂载为本地全局 Skill**）。

v3.3 严格收口为**「重庆幼升小（幼儿园中大班）+ 重庆小升初（小学 3–6 年级）」两块核心内容**（移出初升高主线），彻底过滤三对口稳进人群，100% 锁定**两对口 / 一对口 / 落户年限不够 / 随迁统筹**家庭，采用 **「极简手绘抓人封面 + 4 页无三对口专属工具卡」**：

- **两块核心选题池（14 题：5 题幼升小 + 9 题小升初）**：覆盖「没三对口还能进哪些好小学/重点初中」「4 类无三对口破局对照表」「摇号 vs 统筹账」「大班专业小班艺术启蒙 vs 涂鸦托班」「小升初艺术比武 5 大门类与教委官方赛事冲奖」；
- **图 1 极简手绘抓人封面 (`doodle_hook_cover`)**：奶油米绿 / 暖燕麦 / 淡薄荷大留白底 + `ZCOOL KuaiLe` 圆润手写大字 10–18 字直击痛点 + 贴字手刷荧光笔 + 4 款定制蜡笔插画；
- **硬核合规防禁言**：自动拦截 `包过 / 保过 / 包拿奖 / 100%获奖 / 直接加分 / 密考 / 点招 / 包进 / 买学位 / 进群 / 扣1 / 私信我` 与外链 URL；
- **防降权稀疏挂群 (`--group-policy sparse`)**：每 3 篇自动均衡覆盖幼升小 + 小升初，仅第 3 篇挂官方群卡片，前 2 篇纯自然流护权重。

```bash
python scripts/cq_edu_planner.py suggest --year 27 --focus art_biwu --stage youshengxiao
python scripts/cq_edu_planner.py audit --draft examples/demo-v33-ysx-no-sanduikou-5slides.json
python scripts/render_cq_deck.py --draft examples/demo-v33-ysx-no-sanduikou-5slides.json --out-dir output/v33_slides --prefix demo
```
