# 重庆「无三对口专属 · 艺术比武与重点校路径」高点击多图 Skill（`xhs` 分支 v3.2）

> 🤖 **AI Agent / 新对话快速上手**：读取 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可掌握 v3.2 全流程（本分支仅存于 Git 仓库，**不挂载为本地全局 Skill**）。

v3.2 按真实获客铁律**彻底过滤三对口家庭**（三对口划片稳进、不会找比武资源），100% 锁定重庆**两对口 / 一对口 / 落户年限不够 / 随迁统筹**的小升初家长，新增**「没三对口还能进哪些重点初中 / 七龙珠」**高搜索选题组，搭配 **「极简手绘抓人封面 + 4 页硬核工具卡」**：

- **图 1 极简手绘抓人封面 (`doodle_hook_cover`)**：奶油鼠尾草 / 暖燕麦 / 淡薄荷大留白底 + 圆润手写粗体 `ZCOOL KuaiLe` 10–18 字无三对口直击发问 + 贴字手刷荧光笔 + 4 款定制蜡笔简笔画插画；
- **图 2–5 无三对口专属干货卡**：砍掉三对口无效科普行，依次承接「4 类无三对口家庭破局表」「重庆七龙珠及各区重点校艺术特长公开对接方向」「专业团队严控人数小班精细化陪跑拆解」「自查行动 + 精准筛人提问」；
- **硬核合规防禁言**：自动拦截 `包过 / 保过 / 包拿奖 / 100%获奖 / 直接加分 / 密考 / 点招 / 包进 / 进群 / 扣1 / 私信我` 与外链 URL；
- **防降权稀疏挂群 (`--group-policy sparse`)**：每 3 篇仅第 3 篇挂官方群卡片，前 2 篇纯自然流护权重，篇篇结尾精准筛选两对口/一对口高意向家长。

```bash
python scripts/cq_edu_planner.py suggest --year 27 --focus art_biwu
python scripts/cq_edu_planner.py audit --draft examples/demo-v32-no-sanduikou-schools-5slides.json
python scripts/render_cq_deck.py --draft examples/demo-v32-no-sanduikou-schools-5slides.json --out-dir output/v32_slides --prefix demo
```
