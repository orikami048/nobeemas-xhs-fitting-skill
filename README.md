# 女性体雕多账号随机顾问 Pro Skill v1.7（`pro-skill` 分支 · 左右掀衣对比图 × 脖子以下双实拍 · 双轨合规主页群引流 · 纯净无字封面）

> 🤖 **AI Agent / 新对话快速上手（Machine-Readable YAML）**：直接读取仓库根目录的 [AGENT_QUICKSTART.yaml](./AGENT_QUICKSTART.yaml) 即可秒懂 Pro v1.7 规则（双主力纯净无字实拍含 `before_after_split` 左右同框掀衣对比 + 双轨合规主页群软钩子引流 + 正文价格锚点多档对比 + 短段符号断句 + 单/双图仅乳沟区水平运动模糊 + v1.3 文案脱敏硬拦截）。

面向女性用户的 **多账号随机内容体雕专业顾问分支**（**v1.7** 融合左右掀衣对比实拍、合规主页群双轨承接与纯净无字封面）：

0. **双轨合规主页群引流（12 条防重软钩子 + 2 份群文件承接资料包，100 分过审）**：
   - **轨道 A（`sizing_chart`）**：主页群文件自取 [《居家软尺自测 & 精准配码对照表》](./resources/home-measuring-and-sizing-chart.md)（适配 `量体师`/`设计师`，高意向选码转化）；
   - **轨道 B（`checkin_group`）**：细分痛点轻打卡陪伴群 [《运营手册与打卡模板包》](./resources/painpoint-posture-checkin-playbook.md)（14 天久坐不含胸 / 21 天产后围度记录 / 30 天旗袍修身裙线条管理，适配 `身材老师`）；
   - 全程绕开 `进群`/`加群`/`免费领`/`私发`/`扣1`/`私信我`/`微信` 等限流词，支持 `--hook-type sizing_chart|checkin_group|none` 灵活切换。

1. **价格锚点 + 多档价位对比（3 大账号定位 × 30 脱敏随机主题）**：
   - `measurer`（量体师）/ `designer`（设计师）/ `body_coach`（身材老师）各自升级为 10 大脱敏主题，约 85% 抽签默认在**正文文案**中强化**多档价位锚点对比**（百元通码吃灰 vs 单件两三百/套装千元档稳穿 vs 线下 3980–6980 门店高溢价）。
2. **强段落感 + 符号断句防阅读疲劳（`audit` 自动把关）**：
   - 全文拆分为 4–6 个呼吸感短段（空行隔开、单段建议 ≤75 字），搭配克制清晰的视觉符号（`💰` / `▪️` / `👉` / `💡` / `📌` / `✔️` / `⚠️` / `①②③` / `｜` / `——`），`audit` 自动拦截无空行长段与超长文字墙。
3. **纯净无字实拍封面（严禁图片上出现任何文字或价格标签）**：
   - 所有生图与成品封面强制保持 **100% 纯净无字**（`--style clean`），严禁在图片上叠加任何文字、价格数字、卡片、贴纸或水印；`render_single_shot.py` 已禁用一切封面叠字，`audit` 硬拦截非空 `overlay_text`。
4. **双主力纯净无字真人实拍模式（脖子以下好身材 + 左右同框穿戴前后对镜掀衣对比）**：
   - **模式 A（`real_person_tryon`）**：脖子以下（锁骨至大腿中下段）高腰臀比好身材实拍 + 仅乳沟区水平运动模糊（`length=41, feather=20`）；
   - **模式 B（`before_after_split`）**：左右 50/50 同框穿戴前后对镜掀衣对比（日常 112–134 斤微胖/产后真实女性 + 手机遮脸 + 同扇门同件掀衣 + 左自然小腹 vs 右穿体雕腰夹收腰 + 双图精准仅乳沟区运动模糊，零文字零畸变）；支持 `--visual-mode auto` 双模式自动防重轮换；
   - 完整保留 v1.3 反不当联想敏感词硬拦截、反伪装买家、品牌归零与 100 分合规校验。

## 快速命令

```bash
# 1. 按账号定位随机抽签（自动按人设路由主页群文件自测表 / 轻打卡群软钩子，也可用 --hook-type 手动指定）
python scripts/history_and_preflight.py suggest --persona designer
python scripts/history_and_preflight.py suggest --persona measurer --hook-type sizing_chart
python scripts/history_and_preflight.py suggest --persona body_coach --hook-type checkin_group

# 2. 自动化合规预检（含双轨软钩子检测 + 价格锚点统计 + 段落感检测 + 无字封面校验 + 反敏感硬拦截）
python scripts/history_and_preflight.py audit --draft examples/demo-v16-soft-hook-sizing.json --check-topics

# 3. 批量生成新真人实拍底图（支持脖子以下模式或 before_after_split 左右对比模式，自动仅乳沟模糊、全程无字）
python scripts/image_library.py generate --count 2
python scripts/image_library.py generate --count 2 --visual-mode before_after_split
python scripts/render_single_shot.py --image image_library/photos/lib_010_black_corset_3pc_wood_bedroom_door.jpg --style clean --out output/note_single.jpg
```

## 每日定时自动发帖（08:30 / 11:30 / 17:30 / 22:00）

仓库内置无人值守自动发帖流水线（`scripts/auto_publish.py` + `config/schedule_config.json` + Windows 任务计划程序脚本）：

- **触发时间**：每天 `08:30`、`11:30`、`17:30`、`22:00`，默认开启 `0–8` 分钟随机抖动防机器规律发帖；
- **全流程自动化**：3 大账号定位轮换抽签 → Codex 写稿 + `audit --check-topics` 自动质检重试 → Codex 实时新生成脖子以下纯净无字真人实拍 + 仅乳沟运动模糊 → 无头直发 `xhs-all-in-one` → 登记台账并归档底图；
- **防误发错号保护**：默认将 `学徒` 加入 `exclude_account_names`，绑定体雕 Creator 账号前自动拦截不发帖。

```powershell
# 1. 查看当前 xhs-all-in-one 在线账号与防误发状态
python scripts/auto_publish.py --list-accounts

# 2. 完整干跑验证（真写稿、真质检、真生图无字出图，仅不调用小红书发帖接口）
powershell -ExecutionPolicy Bypass -File scripts/run_scheduled_post.ps1 -DryRun

# 3. 在 xhs-all-in-one 扫码登录体雕号后，一键注册每日 4 次 Windows 定时任务
powershell -ExecutionPolicy Bypass -File scripts/install_schedule.ps1

# 4. 卸载定时任务（或把 config/schedule_config.json 的 enabled 改为 false 临时暂停）
powershell -ExecutionPolicy Bypass -File scripts/uninstall_schedule.ps1
```
