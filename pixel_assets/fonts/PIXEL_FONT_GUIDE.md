# Flork 统一像素位图字体规范（PIXEL_FONT_GUIDE）

> **核心原则**：从 Phase A1.5 起，**彻底禁止手工拼接像素点充当字母或临时改写字母结构**。仓库中所有摊位木牌、对话气泡、价签、等级标、横幅与 UI 文字像素资产，必须统一调用 [`pixel_font.py`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/tools/pixel_font.py) 渲染合成，保证相同单词在任意资产中造型 100% 一致。

---

## 一、双字号层级体系

配套图集见 [`PIXEL_FONT_ATLAS.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/fonts/PIXEL_FONT_ATLAS.png)，共定义两套严格零抗锯齿点阵字体：

| 字体代号 | 内部 ID | 基准格子 / 行高 | 笔画逻辑 | 字符集覆盖 | 典型应用场景 |
| --- | --- | --- | --- | --- | --- |
| **Font A** | `display_6x8` | 宽 `2–7 px` × 高 `8 px` | 双像素主竖笔粗体 | `A–Z`, `0–9`, `! ? . , : ; - + /` | 摊位大木牌标题、促销横幅、强调大字数字 |
| **Font B** | `ui_5x7` | 宽 `2–5 px` × 高 `7 px` | 单像素锐利硬笔划 | `A–Z`, `0–9`, `! ? . , : ; - + /` | 对话气泡正文、木牌副标题、价签、品级标签 |

---

## 二、字形尺度、字距、行距与基线规则

1. **零抗锯齿与硬透明度**：
   - 每个像素格非 `#` 即 `.`，只按纯整数像素坐标写入目标颜色与 `alpha = 255`，**严禁出现半透明毛边或模糊缩放**。
2. **标准字距（Tracking）**：
   - **Font A / Font B** 默认字间固定 **`1 px`**（`tracking = 1`）。
   - 为避免 `I`、`!`、`.` 等窄字符留出过宽空洞，采用**标准分档宽度 + 统一 `1 px` 字距**（如 Font A 中 `M/W=7px`、`I/1/-=4px`、`! . , : ;=2px`、其余主体字母数字 `6px`；Font B 中 `I/1=3px`、`L/-/+=4px`、`! . , : ;=2px`、主体字母数字 `5px`）。
3. **空格与行距**：
   - 空格占位基宽 `space_advance = 3 px`（叠加固定 `tracking=1px` 实际间隔 `4 px`）。
   - 多行文字推荐最小行距（Gap）：Font A 使用 **`3 px`**（总行步进 `11 px`）；Font B 使用 **`2 px`**（总行步进 `9 px`）。
4. **基线对齐**：
   - 所有标准大写字母、数字及 `? / !` 均贴齐单元格顶边 `y=0` 至底边 `y=height-1`；`.` / `,` 落于底两行对齐基线，确保同屏混排永不“漂浮高低不齐”。
5. **可读性与阴影/描边配合**：
   - 浅色底（如木牌米黄底 `#FEF3C7`、白对话气泡 `#FFFFFF`）推荐使用深黑灰主色 `#18181B`（或品级语义高对比色如翡翠绿 `#15803D`、警示红 `#DC2626`），一般无需冗余灰影以免粘连。
   - 若直接叠加于深木纹或带光斑背景上，可传入 `shadow_color=(24, 24, 27, 255)` 配合 `shadow_offset=(0, 1)` 增强底托分离感。

---

## 三、编程调用接口与新增文字规范

```python
from pixel_font import FONT_A, FONT_B, draw_text, render_text_bitmap

# 1. 预先测算容器所需宽度，禁止出现文字被牌面裁切（如旧版 "GOAL: GRE"）
w, h = FONT_A.measure_line("GOAL: IMPERIAL GREEN")

# 2. 在木牌/气泡容器内部整数坐标绘制
draw_text(canvas_img, x=8, y=10, text="WAITING...", font=FONT_B, color=(24, 24, 27, 255))
```

**排版防裁切硬检查**：任何木牌或气泡在最终保存前，必须校验 `text_width + 2 * horizontal_padding <= container_inner_width`；若超宽则切换多行折行（`measure_multiline`）或扩宽牌面容器，**绝不允许截断单词或压缩字距小于 `1 px`**。
