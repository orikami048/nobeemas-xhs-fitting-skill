# 重庆小升初 / 初升高择校 · 纯文字利他干货 Skill（`xhs` 分支 v1.0）

> 🤖 **AI Agent / 新对话快速上手**：直接读取根目录 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可了解分支定位、重庆升学政策框架、24 主题利他题库与纯文字预检命令。

本分支专注于**重庆本地小升初、初升高择校与升学规划的纯文字小红书干货**，坚持**纯利他、真有用、不制造焦虑、零卖课/零导流/零拉踩**：

- **先纯文字（`text_only: true`）**：只输出标题 + 高信息密度纯文字正文 + 精准话题标签，不强行配图、不写评论区/私信导流话术；
- **双阶段全覆盖（24 细分选题池）**：
  - **重庆小升初（12 题）**：公民同招公办 vs 摇号统筹算账、三对口与落户/学位核查、集团本部 vs 直管分校 vs 挂牌校辨别、走读与住校取舍、普娃“鸡头 vs 凤尾”、随迁子女居住证材料、4–7月时间轴、识破“密考/内部指标”骗局等；
  - **重庆初升高（12 题）**：联招 750 分与平行志愿“冲稳保”梯度、直属校（七龙珠）与优质区重点适配分析、区重点指标到校要不要签、志愿密码安全与锁档避坑、重点班 vs 平行班、普高线边缘客观路径对比、复读/民办/艺体学费与风险算账等；
- **3 种利他角色口吻 × 5 种随机版式**：`policy_decoder`（政策拆解官）/ `school_analyst`（择校对比参谋）/ `senior_parent`（过来人理性陪伴），避免千篇一律模板味；
- **强合规红线**：严禁拉踩学校、严禁保进/密考谣言、严禁贩卖焦虑、严禁私信/微信/扣1导流、严禁编造未公开分数线。

## 快速命令

```bash
# 1. 随机抽取重庆升学主题 + 利他口吻 + 纯文字版式
python scripts/cq_edu_planner.py suggest
python scripts/cq_edu_planner.py suggest --stage xiaoshengchu
python scripts/cq_edu_planner.py suggest --stage chushenggao --role school_analyst

# 2. 纯文字合规与利他质量预检
python scripts/cq_edu_planner.py audit --draft examples/demo-xsc-public-vs-lottery.json
```
