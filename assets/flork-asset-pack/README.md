# Flork 赌石摊老板素材包 · Anchor 01

第一批风格锚点素材，围绕“等客 / 看料 / 切石 / 出绿”四个桌宠情境制作。当前只交付锚点批次，不代表完整 28 项资产已完成。

本轮已处理6个素材：3个结构清稿锚点加上围裙与两个气泡的语义线清理。`flashlight`、`imperial_green_cut_stone`、`sign_browse` 保持原文件，暂不继续修改。

## 输出

- `png/`：19 个可直接使用的独立透明底 PNG；本轮新增10个扩展样稿
- `svg/`：对应的可编辑矢量源稿
- 画布：512 × 512 px
- PNG：RGBA，透明背景；主体居中并保留透明边距
- 线条：黑色圆角粗线，统一 `8 px` SVG 主线宽；细节线按层级降至 `6–7 px`
- 主体：白色为主；翡翠点缀使用浅绿 `#b8e9a7`、中绿 `#62c370`、深绿 `#087548`
- 不含背景矩形、阴影、拼贴或整页宣传图

## 清稿规则

- 三个结构锚点使用完整闭合轮廓；石头移除 low-poly 内部折线，绿色开窗只保留单一闭合区域。
- 围裙删除顶部无明确语义的绿色弧线，并移除口袋内无必要的分割线与符号；气泡删除无明确语义的弧线和孤立点，只保留文字与明确的绿色 sparkle。
- 切割机只保留机身、底座、圆盘和一个控制细节，避免结构线堆叠。

## 文件映射

| 状态 / 角色用途 | PNG | SVG |
|---|---|---|
| 老板身份 / 身体配件 | `apron.png` | `apron.svg` |
| 看料 | `flashlight.png` | `flashlight.svg` |
| 切石 | `stone_cutter.png` | `stone_cutter.svg` |
| 普通翻车前原石 | `raw_stone_gray.png` | `raw_stone_gray.svg` |
| 看出一点绿 | `raw_stone_half_open_green.png` | `raw_stone_half_open_green.svg` |
| 出绿暴富 / 帝王绿 | `imperial_green_cut_stone.png` | `imperial_green_cut_stone.svg` |
| 等客模式 | `bubble_waiting.png` | `bubble_waiting.svg` |
| 出绿暴富模式 | `bubble_green_hit.png` | `bubble_green_hit.svg` |
| 摊位识别 / 招客 | `sign_browse.png` | `sign_browse.svg` |

## 第二批扩展样稿

| 用途 | PNG | SVG |
|---|---|---|
| 看料 | `magnifier.png` | `magnifier.svg` |
| 画切线 | `marker_pen.png` | `marker_pen.svg` |
| 喷水观察 | `spray_bottle.png` | `spray_bottle.svg` |
| 称料 | `digital_scale.png` | `digital_scale.svg` |
| 装原石 | `stone_basket.png` | `stone_basket.svg` |
| 白色糯白料 | `stone_white.png` | `stone_white.svg` |
| 浅绿色料 | `stone_light_green.png` | `stone_light_green.svg` |
| 紫罗兰料 | `stone_purple.png` | `stone_purple.svg` |
| 看料状态 | `bubble_checking.png` | `bubble_checking.svg` |
| 失败状态 | `bubble_fail.png` | `bubble_fail.svg` |

这一批扩展只使用当前 STYLE ANCHOR 的闭合轮廓、8 px圆润黑线、白色主体与克制颜色；不改动第一批已通过素材。

## 适配说明

- 围裙适合作为角色身体前层配件；肩带和侧边保留了与 Flork 身体轮廓叠加的留白。
- 手电筒适合作为手部道具，默认横向朝右；需要反手使用时可水平翻转。
- 小切割机、原石和招牌适合作为桌面或角色周围道具。
- 气泡为独立状态 UI，可放在角色头部上方或侧上方，不与角色本体合并。
- 石头类用灰皮 + 少量绿色区分“普通 / 半开窗 / 帝王绿”，不使用写实材质。

这批素材的风格基准参考 `老板本体/flork.svg`：白色主体、黑色粗线、简化面部/表情线、圆角端点与少量翡翠绿色点缀。
