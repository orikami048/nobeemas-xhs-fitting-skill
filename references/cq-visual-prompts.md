# 重庆升学实拍图视觉提示词规范（`xhs` 分支 v1.1 · 3 大纯净场景）

> **视觉总原则**：所有配图均为 **1080×1440（3:4）真实生活随手拍质感**，由 `scripts/generate_cq_photo.py` 调用本地 Codex 原生 `image_generation` 生成，**严禁出现可读乱码汉字/英文、严禁出现真实校牌或横幅侵权、严禁出现可辨识人脸、严禁商业水印或棚拍塑料感**。

---

## 一、 3 大标准实拍场景（`--scene`）

| 场景 ID | 中文场景 | 核心画面元素 | 最佳适配主题 |
| :--- | :--- | :--- | :--- |
| **`cq_campus_trees`** | **重庆校园绿荫道** | 重庆山地坡道式校园林荫小路、茂密黄葛树/香樟树斑驳树影、石阶与木长椅、暖白/红砖教学楼虚化背景（无人脸、无校牌字） | 集团分校考察、直属校 vs 区重点校风、走读/住校、开放日探校、艺体/民办实地看校 |
| **`cq_library_study`** | **图书馆 / 自习室** | 安静原木阅读长桌 45° 俯侧视角、空白网格本 + 莫兰迪标签贴 + 荧光笔 + 暖光台灯 + 水杯、柔和虚化木书架与高窗自然光 | 初三模考位次定位、小初暑假平稳衔接、重点班 vs 普通班、时间规划、三对口与材料整理 |
| **`cq_window_desk`** | **山城窗景书桌** | 居家原木餐桌/书桌靠白纱帘阳台窗边、窗外虚化重庆山地住宅楼与绿树天际线、空白方格本 + 牛皮纸文件夹 + 眼镜 + 清茶杯 | 公民同招摇号统筹算账、联招平行志愿梯度、同集团分校招生代码核对、指标到校、家长心态托举 |

---

## 二、 4 种自然光线风格（`--lighting` 防重轮换）

- `late_afternoon_golden`：午后斜阳暖金自然光（温柔光影与斑驳树影）
- `morning_window_crisp`：上午清透自然日光（中性干净白平衡）
- `soft_overcast_calm`：重庆常见阴天柔和散射光（低对比沉静治愈氛围）
- `warm_desk_lamp_dusk`：傍晚窗光配暖白台灯氛围光（静心规划质感）

---

## 三、 一键复用命令

```bash
# 1. 按场景调用 Codex 生成 1080x1440 重庆实拍图
python scripts/generate_cq_photo.py --scene cq_campus_trees --out output/campus.jpg
python scripts/generate_cq_photo.py --scene cq_library_study --out output/library.jpg
python scripts/generate_cq_photo.py --scene cq_window_desk --out output/desk.jpg

# 2. 封面轻后期（默认 clean 纯实拍无字；可选 title_bar 极简标题条）
python scripts/render_cq_cover.py --image output/desk.jpg --style clean --out output/cover.jpg
```
