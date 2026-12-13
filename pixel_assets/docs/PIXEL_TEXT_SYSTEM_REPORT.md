# 统一像素字体与文字类资产重制报告（PIXEL_TEXT_SYSTEM_REPORT）

> **阶段定位**：Flork 资产修订 Phase A1.5 —— 任务 C（统一像素位图字体系统，并全面重做摊位牌子、对话气泡与标签资产）。  
> **生产引擎**：[`pixel_font.py`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/tools/pixel_font.py) + [`build_text_assets_a15.py`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/tools/build_text_assets_a15.py)。全套资产均严格通过硬透明度检验（`alpha ∈ {0, 255}`，零抗锯齿灰边）与宽度/高度防截断断言检查。

---

## 一、旧版文字资产的核心缺陷定位与整改结果

核查旧版 [`pixel_assets/signs/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/signs) 历史遗留 8 张 PNG（现已完整留档于 [`legacy_before/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/text_previews/legacy_before) 作为对比凭据）后，确认原文字错乱来自两点：
1. **手工逐像素瞎拼字形**：例如旧 [`draw_signs_bubbles_fx.py`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/tools/draw_signs_bubbles_fx.py) 将 `R/O/S/T/U/N` 临时用 `3×4` 与 `3×5` 混拼，导致气泡 `GREEN!!` 写成 `GREEn!!`（末尾误用小写 `n`）、`WAITING..` 缺一点且字符歪斜。
2. **牌面先定死窄宽后硬塞字**：旧版未做字符宽度测算，直接把长句往 `42px–56px` 木牌里画，造成 `GOAL: IMPERIAL GREEN` 惨被截成 **`"GOAL: GRE"`**，`1 CUT: RICH OR BROKE` 被砍成 **`"1 [] CU RICH!"`**，`LOOKS GOOD` 丢掉前词只剩 **`"GOOD!"`**。

**Phase A1.5 整改成效**（完整对照见 [`05_old_vs_new_text_comparison.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/text_previews/05_old_vs_new_text_comparison.png)）：
- 彻底废弃手工拼字，全部文字统一改由 `FONT_A` / `FONT_B` 程序化绘制；
- 容器尺寸改为根据 `measure_line()` 动态或校验留边放宽，并内置防越界断言，**100% 杜绝截断与字距失衡**；
- 气泡与牌子分类解耦：主牌与价签归入 [`pixel_assets/signs/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/signs)，全部对话气泡迁入专用目录 [`pixel_assets/dialogue_bubbles/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/dialogue_bubbles)。

---

## 二、统一像素字体系统摘要

详细字符规范与调用 API 见 [`PIXEL_FONT_GUIDE.md`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/fonts/PIXEL_FONT_GUIDE.md) 及图集 [`PIXEL_FONT_ATLAS.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/fonts/PIXEL_FONT_ATLAS.png)：

- **字符覆盖**：全大写 `A–Z`、数字 `0–9`（含 `0` 斜线区分 `O`）、常用标点 `! ? . , : ; - + /` 与空格，共 45 个标准字形，零漏缺。
- **Font A (`display_6x8`)**：`8px` 高、主竖笔双像素粗体（宽度按字形分档 `2–7px`，固定 `1px` 字距），专用于木牌大标题与醒目招牌。
- **Font B (`ui_5x7`)**：`7px` 高、单像素锐利正文字体（宽度分档 `2–5px`，固定 `1px` 字距），专用于对话气泡正文、副标题与小型标签。

---

## 三、重制与新增文字资产明细（共 28 件 + 5 张预览展板）

### 1. 摊位主木牌与品类牌（[`pixel_assets/signs/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/signs) · 8 件）

Preview 总览：[`02_signs_preview_board.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/text_previews/02_signs_preview_board.png)

| 状态 | 文件名 | 尺寸 | 牌面完整文案与重制说明 |
| --- | --- | --- | --- |
| 重做 | `sign_browse_freely.png` | `84×56` | `BROWSE` (`FONT_A`) + `FREELY!` (`FONT_B`)，修复旧牌窄宽挤字 |
| 重做 | `sign_goal_imperial_green.png` | `114×54` | 金皇冠图标 + `GOAL:` + `IMPERIAL GREEN` 完整展现 |
| 重做 | `sign_one_cut_rich_or_broke.png` | `112×54` | 裂石/翡翠双图标 + `1 CUT:` + 双色 `RICH OR BROKE!` 完整展现 |
| 新增 | `sign_raw_stones.png` | `84×48` | 原石分区引导木牌 `RAW STONES` |
| 新增 | `sign_fine_jade.png` | `84×48` | 精品成品区分区牌 `FINE JADE` |
| 新增 | `sign_open.png` | `68×36` | 金边翠绿营业挂牌 `OPEN!` |
| 新增 | `sign_grade_imperial.png` | `88×42` | 奢华黑绿金框鉴定铭牌 `GRADE A+ / IMPERIAL` |
| 新增 | `sign_sold_out.png` | `80×40` | 红框告示木牌 `SOLD OUT` |

### 2. 对话气泡（[`pixel_assets/dialogue_bubbles/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/dialogue_bubbles) · 10 件）

Preview 总览：[`03_bubbles_preview_board.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/text_previews/03_bubbles_preview_board.png)

| 状态 | 文件名 | 尺寸 | 气泡文案与修复亮点 |
| --- | --- | --- | --- |
| 重做 | `bubble_waiting.png` | `75×31` | 沙漏图标 + 标准三点 `WAITING...` |
| 重做 | `bubble_cutting.png` | `73×31` | 锯片图标 + 紧凑标准字体 `CUTTING!` |
| 重做 | `bubble_opened_green.png` | `66×29` | 翡翠图标 + 统一大写 `GREEN!!`（修复旧 `GREEn!!`） |
| 重做 | `bubble_looks_good.png` | `87×31` | 闪耀绿星 + 完整句 `LOOKS GOOD`（修复旧 `GOOD!` 漏词） |
| 重做 | `bubble_oops.png` | `63×29` | 对开碎石 + 紧凑清晰红字 `OOPS...` |
| 新增 | `bubble_checking.png` | `85×29` | 审石观察中 `CHECKING...` |
| 新增 | `bubble_nice_cut.png` | `77×31` | 切面极佳评价 `NICE CUT!` |
| 新增 | `bubble_no_luck.png` | `78×29` | 切垮失落反应 `NO LUCK...` |
| 新增 | `bubble_sold.png` | `54×29` | 成交喜报 `SOLD!` |
| 新增 | `bubble_wow.png` | `52×29` | 爆货惊喜 `WOW!!` |

### 3. 小型价格 / 品级 / 状态标签（[`pixel_assets/signs/labels/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/signs/labels) · 10 件）

Preview 总览：[`04_labels_and_ui_tags_board.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/text_previews/04_labels_and_ui_tags_board.png)

- 价格挂签：`tag_price_100.png` (`66×13`) · `tag_price_500.png` (`68×13`) · `tag_price_999.png` (`71×13`) · `tag_plus_100.png` (`33×13`)
- 品级标签：`tag_grade_a_plus.png` (`57×13`) · `tag_grade_s.png` (`57×13`) · `tag_grade_icy.png` (`55×13`)
- 分类与角标：`tag_cat_raw.png` (`29×13`) · `tag_status_new.png` (`32×13`) · `tag_status_sold.png` (`34×13`)
