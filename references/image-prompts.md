# v2.0 动态 3:4 视觉生图提示词矩阵（每次不重样 · 0 露肤 100% 过审）

为了避免小红书判定**「图片指纹重复 / 搬运限流」**，本 Skill 禁止连续多篇复用同一张静态底图。**每次调用都必须按本指南现写 1–2 段全新英文 3:4 提示词**，调用 Antigravity 内置 **`image-generator`** 现场生成独一无二的高清静奢实拍风图片，再送入 `scripts/render_carousel.py` 合成套图。

---

## 一、 0 露肤安全底线 & 通用负向提示词

- **画幅**：严格 `3:4` 竖版（`1080×1440` 或 `1200×1600`）
- **绝对禁止**：任何真人只穿内衣出镜、胸部/乳沟/副乳特写、前后对比拼图、低俗摆拍、廉价电商牛皮癣文字、AI 塑料感反光皮肤
- **通用 Negative Prompt（每次生图必带语义约束）**：
  `nudity, bare chest, exposed bra on body, lingerie model, cleavage, underwear try-on, sexy pose, suggestive, plastic skin, overly saturated neon, cluttered background, blurry gibberish text, Chinese watermark, logo, low quality, harsh flash, cheap e-commerce banner`

---

## 二、 4 维动态提示词拼装公式（每次现写组合，绝不重样）

每次生图前，根据 `history_and_preflight.py suggest` 推荐的 `image_scene`，从下面 4 个维度各挑一个**与上次不同**的元素自由组合成一段完整英文摄影提示词：

### 维度 1：四大 0 露肤核心场景池 (`image_scene`)

#### 场景 A：`atelier_kit` — 高定量体工具箱 & 美容院同款面料静物（封面主力）
- **核心元素**：敞开的定制皮质工具箱/托盘 + 折叠整齐的法式蕾丝/高弹网孔透气面料色卡 + 软尺 + 空白定制档案本与金属钢笔 + 洁净独立密封样衣袋（不露具体内衣轮廓）
- **可轮换变体**：
  1. 暖白洞石台面 + 香槟米皮箱 + 白色洋桔梗花枝（晨光窗影）
  2. 浅胡桃木法式长桌 + 焦糖奶咖皮箱 + 奶油色真丝色卡（午后暖阳斜影）
  3. 亚麻米灰桌面 + 珍珠白收纳箱 + 透气六角网孔面料微距 + 金属量尺（清透柔光，极适合佛山/厦门/深圳强调透气）
  4. 大理石梳妆台一角 + 浅藕粉丝绒托盘 + 定制档案卡 + 消毒喷雾瓶细节（强调洁净卫生与仪式感）

#### 场景 B：`female_stylist` — 同城女性资深量体师上门形象（破除安全戒备最强）
- **核心元素**：30–35 岁亲和干练的中国女性量体顾问，穿得体职业装、低丸子头/优雅长发，佩戴简约无字工牌，手持皮质定制档案夹与软布量尺，站在阳光明媚的现代高档住宅客厅内
- **可轮换变体**：
  1. 米白色剪裁西装外套 + 真丝内搭，站在白纱帘落地窗旁自然微笑（手提米色样衣箱）
  2. 浅奶咖色真丝衬衫 + 高腰阔腿裤，坐在现代客厅浅色沙发边整理空白量体记录本与面料卡
  3. 珍珠灰针织开衫 + 素雅长裤，在明亮入户玄关/客厅展示独立密封洁净样衣包与专业量具（强调“上门专业洁净”）

#### 场景 C：`clothed_silhouette` — 全穿衣修身轮廓展示（安全展示“不显副乳、显薄挺拔”）
- **核心元素**：100% 全穿衣的 28–38 岁优雅中国女性，站在明亮现代家居/落地窗/法式客厅环境中，自然挺拔的肩背与干净利落的侧身/半身轮廓（完全不露肤，0 审核风险）
- **可轮换变体**：
  1. 香槟米色细针织修身长袖 + 高腰白裤，自然侧身站立于晨光落地窗前（主打针织衫不显副乳、肩背平整）
  2. 珍珠白修身真丝衬衫 + 浅卡其西装裤，手持咖啡杯在现代客厅（主打职场通勤白衬衫显薄不显壮）
  3. 淡雅素色改良新中式旗袍/缎面礼服，端庄自然站立于中式现代客厅（主打备婚/礼服/旗袍线条服帖）
  4. 温柔浅藕灰莫代尔家居修身长袖，居家抱书/窗边小憩的松弛背影与侧影（主打产后居家柔软承托）

#### 场景 D：`couture_mannequin` — 法式高定人台 & 多维测量科普（干货高收藏封面）
- **核心元素**：亚麻布包裹的纯素色裁缝人台（非裸露、高级定制工坊风）+ 围绕其旁的软尺、空白多维测量记录卡、面料样本与黄铜钢笔，上下留足干净留白方便叠加标题
- **可轮换变体**：
  1. 俯拍 3/4 视角，明亮巴黎高定工坊白墙 + 亚麻人台 + 暖白与沙色配色
  2. 侧逆光窗影，胡桃木裁缝桌 + 软尺与蕾丝剪裁工具微距特写 + 柔和景深

---

### 维度 2：光影与色温池（与 `render_carousel.py` 的 4 套皮肤呼应）
| 对应图卡皮肤 | 英文光影与色温描述词 |
| :--- | :--- |
| `ivory_gold`（香槟暖白） | `soft morning window sunlight, warm ivory and champagne gold palette, crisp airy daylight shadows` |
| `french_mocha`（法式奶咖） | `golden late-afternoon sunbeams, warm latte beige and walnut wood tones, cozy upscale Parisian apartment mood` |
| `rose_taupe`（莫兰迪藕灰） | `diffused overcast boutique daylight, muted dusty rose-taupe, warm grey-beige and pearl ivory tones, serene minimal luxury` |
| `pearl_noir`（珍珠黑金） | `refined editorial studio daylight with subtle dramatic contrast, warm alabaster, espresso charcoal, and brushed champagne gold accents` |

---

### 维度 3：构图与留白指令（便于叠字且绝不乱码）
- **用作叠字封面（Slide 1）**：末尾必加 `clean uncluttered negative space in upper 20% and lower 25% for editorial typography, centered hero subject, shot on 50mm f/2.0 lens, photorealistic, NO text, NO letters, NO numbers, NO watermarks --ar 3:4`
- **用作纯实景内页（Slide 2，`hybrid_photo` 模式）**：末尾必加 `authentic candid Xiaohongshu lifestyle photography, natural skin and fabric texture, shot on 35mm/50mm natural light, tasteful fully clothed, NO text, NO watermarks --ar 3:4`

---

## 三、 3 种多图组排布模式（配合 `render_carousel.py --layout`）

1. **`hybrid_photo`（最推荐，真实感最高）**：
   - 图 1：全新 AI 封面图（叠顶部城市胶囊 + 底部吸睛标题条，如「美容院同款 · 璐比玛斯」）
   - 图 2：**全新 AI 实景图**（例如女量体师上门或全穿衣针织轮廓，底部叠极简半透明高级感图注条，一眼打破“纯排版图卡像广告”的印象）
   - 图 3：动态主题干货卡（通码 vs 美容院同款对比 / 透明流程 / 4 类适用人群）
2. **`editorial_qa`（高收藏干货流）**：
   - 图 1：全新 AI 封面图（叠字）
   - 图 2：「关于美容院同款免费上门，姐妹最常问的 4 个实话」Q&A 避坑卡（直接打消办大卡、价格、隐私、透气顾虑）
   - 图 3：4 步免费上门透明流程卡
3. **`3card`（经典高转标准 3 连卡）**：
   - 图 1：全新 AI 封面图（叠字）
   - 图 2：4 步免费上门透明全流程卡
   - 图 3：通码网购 vs 美容院同款 1对1 定制对比卡

---

## 四、 现写提示词示范（仅供参考结构，每次需重新改写变体）

**示范 1（佛山湿热透气 + 美容院同款静物 + `french_mocha`）**：
> `Editorial 45-degree overhead lifestyle photograph on a warm walnut wood atelier table in a sunlit modern living room, showing an open camel-beige leather bespoke stylist trunk neatly holding folded breathable ivory hexagonal-mesh couture fabric swatches, fine Chantilly lace trims, sealed clean linen garment pouches, a soft cream cloth tailoring tape measure with brass tips, and a minimalist blank measurement portfolio. Golden late-afternoon window shadows, warm mocha, cream and champagne palette, clean negative space at top and bottom for typography, 50mm lens, authentic tactile fabric texture, no exposed bra shapes, NO text, NO watermarks.`

**示范 2（杭州职场/产后女性 + 全穿衣轮廓内页 + `rose_taupe`）**：
> `Candid quiet-luxury Xiaohongshu lifestyle portrait of a graceful 32-year-old Chinese woman standing near sheer white curtains in a serene minimalist upscale apartment, wearing a smoothly tailored pearl-ivory fine-gauge long-sleeve knit top and taupe high-waisted trousers. Fully clothed, relaxed upright posture, clean smooth shoulder and waist silhouette, soft diffused boutique daylight, muted dusty taupe and warm ivory palette, authentic film-like skin and knit texture, shot on 50mm lens, NO text, NO watermarks.`
