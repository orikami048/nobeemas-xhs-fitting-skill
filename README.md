# 小红书坦荡专业干货流 × 三大锚点 × Codex 图片库 Skill (v5.0)

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 main 与 pro-skill 双分支架构、本地路径、业务红线与快速命令。

面向 **量体定制修身内搭（单件文胸/腰夹/裤子 & 三件套）** 的小红书垂类账号自动内容与发布 Skill，专为解决 **「隐藏卖家身份 / 伪装买家限流」** 并精准植入产品/服务/价格三大转化锚点而设计。

## v5.0 核心升级

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 main 与 pro-skill 双分支架构、本地路径、业务红线与快速命令。
- **根治「不规范商业营销（隐藏卖家/伪装买家）」风控**：`audit` 脚本内置 `FAKE_BUYER_REGEX` 硬拦截，禁止装素人写第一人称消费故事、虚构美容院经历或伪装求助，全面改为**坦荡专业搭配顾问 / 选品干货视角**。
- **三大黄金锚点强制闭环**：每篇短平快干货（200–320 字）均自动校验必须涵盖：
  1. **舒适度锚点**：衣服要穿得久才有效果，亲肤不刺人、不卷边才穿得住；
  2. **1对1 老师服务锚点**：自己随便买没有详细的 1对1 老师指导，容易选错码且改变周期拉长；
  3. **精准价位锚点**：单件（文胸/腰夹/裤子）200–300 元、三件套 1000 左右性价比超高（自动拦截广告法极限词“最高”）。
- **内置 Codex 5 维图片库**：[scripts/image_library.py](./scripts/image_library.py) + [scripts/generate_via_codex.py](./scripts/generate_via_codex.py) 可随时调用本地 Codex 原生生图额度批量重绘不同模特、姿势、场景与光线的 `1080×1440` 单图并入库 `image_library/`。

## 快速命令速查

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 main 与 pro-skill 双分支架构、本地路径、业务红线与快速命令。

```bash
# 1. 抽取全新顾问视角 + 9 大赛道话题 + 5 维动态生图提示词

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 main 与 pro-skill 双分支架构、本地路径、业务红线与快速命令。
python scripts/history_and_preflight.py suggest
python scripts/history_and_preflight.py suggest --category mom_butt

# 2. 批量调用 Codex 原生生图额度扩充图片库，或零等待防重取图

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 main 与 pro-skill 双分支架构、本地路径、业务红线与快速命令。
python scripts/image_library.py generate --count 3
python scripts/image_library.py list
python scripts/image_library.py pick --mark-used

# 3. 自动化硬预检（防隐藏卖家 + 三大锚点 + 100分合规 + 实时话题）

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 main 与 pro-skill 双分支架构、本地路径、业务红线与快速命令。
python scripts/history_and_preflight.py audit --draft examples/demo-mom-butt-guide.json --check-topics

# 4. 单图轻后期（默认 clean 纯无字）

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 main 与 pro-skill 双分支架构、本地路径、业务红线与快速命令。
python scripts/render_single_shot.py --image ./image_library/photos/lib_003_black_teal_bodysuit_sunny_balcony_curtain.jpg --style clean --out ./output/note_single.jpg
```

## 全局挂载与本地发布联动

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 main 与 pro-skill 双分支架构、本地路径、业务红线与快速命令。
- **全局 Skill 路径**：`C:\Users\kami\.gemini\config\skills\nobeemas-xhs-fitting\`
- **本地小红书发布平台**：`D:\projects\xhs-all-in-one\start_xhs.bat`
