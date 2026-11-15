"""
tools/build_flork_expression_atlas.py
严格依据 C:\\Users\\ASUS\\Desktop\\flork\\老板本体\\FLORK_MOUTH_EXPRESSION_LOGIC.png 规范
生成 Flork 15 种标准与专用表情高精度图集 FLORK_EXPRESSION_ATLAS.png，
并提供可复用的表情生成逻辑，供 Phase 3 动画重绘使用。
"""

import json
import math
import pathlib
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# 调色板定义（严格零抗锯齿与硬 Alpha）
COLOR_OUTLINE = (24, 24, 27, 255)      # #18181B 核心线条
COLOR_BODY = (255, 255, 255, 255)      # #FFFFFF 角色本体纯白
COLOR_SHADOW = (229, 234, 241, 255)    # #E5EAF1 底缘承重灰
COLOR_TONGUE = (251, 113, 133, 255)    # #FB7185 舌头主色
COLOR_TONGUE_SH = (225, 29, 72, 255)   # #E11D48 舌头暗部
COLOR_TEARS = (56, 189, 248, 255)      # #38BDF8 泪水/冷汗亮蓝
COLOR_TEARS_SH = (2, 132, 199, 255)    # #0284C7 泪水/冷汗深蓝
COLOR_ANGER = (239, 68, 68, 255)       # #EF4444 生气符号红
COLOR_GOLD = (245, 158, 11, 255)       # #F59E0B 得意闪光金
COLOR_JADE = (16, 185, 129, 255)       # #10B981 翡翠绿闪
COLOR_BG_CARD = (248, 250, 252, 255)   # 预览卡片背景
COLOR_BORDER = (226, 232, 240, 255)    # 预览卡片边框

ROOT = pathlib.Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")
IDLE_PNG = ROOT / "assets/characters/locked/flork_locked_idle.png"

def get_base_flork() -> Image.Image:
    """读取已冻结的 C-SVG 160x160 待机母版"""
    im = Image.open(IDLE_PNG).convert("RGBA")
    return im

def clear_head_mouth_area(im: Image.Image) -> Image.Image:
    """清理原图中的嘴部横缝与局部台阶，准备根据规范重绘 Head Opening"""
    out = im.copy()
    arr = np.array(out)
    # 原口缝位置在 y=46..48, x=65..115 区域，清除为白色（若是轮廓内的部分），右边外部为透明
    # 为精准操作，先备份身体 mask
    for y in range(43, 52):
        for x in range(65, 110):
            # 将旧的水平口缝线条恢复为纯白填充
            if (arr[y, x] == COLOR_OUTLINE).all():
                arr[y, x] = COLOR_BODY
    # 恢复左侧轮廓与右侧过渡
    return Image.fromarray(arr)

def draw_eye_dot(draw: ImageDraw.Draw, cx: int, cy: int, size: int = 5):
    """绘制标准的 5x5 去四角大豆眼"""
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            draw.point((cx + dx, cy + dy), fill=COLOR_OUTLINE)

def draw_eye_arc(draw: ImageDraw.Draw, cx: int, cy: int, inverted: bool = False):
    """绘制 2px 笑眯眼弧（inverted=False 为开心的笑眯眼 ^，True 为闭目微垂弧）"""
    # 笑眯眼：向上微凸 2px 粗弧线
    if not inverted:
        # 向上凸起弧线
        pts = [
            (cx - 3, cy + 1), (cx - 2, cy), (cx - 1, cy - 1), (cx, cy - 1),
            (cx + 1, cy), (cx + 2, cy + 1),
            # 2px 厚度
            (cx - 3, cy + 2), (cx - 2, cy + 1), (cx - 1, cy), (cx, cy),
            (cx + 1, cy + 1), (cx + 2, cy + 2)
        ]
    else:
        # 向下微弯闭眼弧
        pts = [
            (cx - 3, cy - 1), (cx - 2, cy), (cx - 1, cy + 1), (cx, cy + 1),
            (cx + 1, cy), (cx + 2, cy - 1),
            (cx - 3, cy), (cx - 2, cy + 1), (cx - 1, cy + 2), (cx, cy + 2),
            (cx + 1, cy + 1), (cx + 2, cy)
        ]
    for pt in pts:
        draw.point(pt, fill=COLOR_OUTLINE)

def draw_head_opening(draw: ImageDraw.Draw, arr: np.ndarray, 
                      notch_depth: int = 14, 
                      notch_top_y: int = 43, 
                      notch_bottom_y: int = 53, 
                      chin_shift_x: int = 0,
                      chin_shift_y: int = 0):
    """
    严格按照 Mouth = Head Opening 规范，在头部右侧开出缺口（Notch / Cut-out）。
    上唇水平或略微上扬切入，下唇向后收并向下延伸形成清晰下颌。
    notch_depth: 缺口内切深度（从头部最右侧向内切的像素距离）
    notch_top_y: 缺口上缘 y
    notch_bottom_y: 缺口下缘 y
    """
    # 头部右侧原基准 x 约为 117
    # 缺口内切顶点：
    inner_x = 117 - notch_depth
    mid_y = (notch_top_y + notch_bottom_y) // 2

    # 将开口区域清空为透明（使得缺口真正成为头部轮廓开口，而不是脸上的线！）
    for y in range(notch_top_y, notch_bottom_y + 1 + chin_shift_y):
        # 针对每一行，计算开向右侧的缺口
        # 从内切线向右到头部边缘全部擦成透明
        t = (y - notch_top_y) / max(1, (notch_bottom_y - notch_top_y))
        # 形成向右张开的 V 字或 U 字开口
        if y <= mid_y:
            cut_x = inner_x + int((1.0 - (y - notch_top_y) / max(1, (mid_y - notch_top_y))) * (notch_depth * 0.4))
        else:
            cut_x = inner_x + int(((y - mid_y) / max(1, (notch_bottom_y - mid_y))) * (notch_depth * 0.3))

        for x in range(cut_x, 130):
            arr[y, x] = (0, 0, 0, 0)

    # 沿缺口边缘绘制 3px 连续描边
    # 上唇切入线：从 (117, notch_top_y) 到 (inner_x, mid_y)
    # 下唇切出线：从 (inner_x, mid_y) 到 (113 + chin_shift_x, notch_bottom_y + chin_shift_y)
    return inner_x, mid_y

def render_flork_expression(expr_id: str) -> Image.Image:
    """根据表情 ID 渲染完整 160x160 规范角色图"""
    base = get_base_flork()
    arr = np.array(base)
    
    # 双眼标准坐标
    left_eye = (80, 41)
    right_eye = (106, 41)

    # 1. neutral_closed（标准闭嘴待机）
    if expr_id == "neutral_closed":
        return base

    # 清理原闭合嘴部线
    cleaned = clear_head_mouth_area(base)
    arr = np.array(cleaned)
    draw = ImageDraw.Draw(cleaned)

    # 2. talking (open)
    if expr_id == "talking":
        # 适度向内开口（深度 14px）
        # 擦出缺口
        for y in range(43, 54):
            # V型开口
            if y <= 48:
                cur_in = 104 + int((48 - y) * 1.5)
            else:
                cur_in = 104 + int((y - 48) * 1.2)
            for x in range(cur_in, 125):
                arr[y, x] = (0, 0, 0, 0)
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        # 3px 描边沿开口边缘
        dr.line([(117, 43), (104, 48), (113, 53)], fill=COLOR_OUTLINE, width=3)
        # 双黑眼
        draw_eye_dot(dr, *left_eye)
        draw_eye_dot(dr, *right_eye)
        # 讲话声波特效小撇
        dr.line([(123, 44), (127, 42)], fill=COLOR_OUTLINE, width=2)
        dr.line([(124, 48), (129, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(123, 52), (127, 54)], fill=COLOR_OUTLINE, width=2)
        return im

    # 3. yelling (wide open)
    elif expr_id == "yelling":
        # 大张嘴缺口（深达 94，高 39..56）
        for y in range(40, 57):
            if y <= 47:
                cur_in = 94 + int((47 - y) * 1.6)
            else:
                cur_in = 94 + int((y - 47) * 1.4)
            for x in range(cur_in, 125):
                arr[y, x] = (0, 0, 0, 0)
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        dr.line([(117, 40), (94, 47), (111, 56)], fill=COLOR_OUTLINE, width=3)
        # 双眼微圆
        draw_eye_dot(dr, left_eye[0] - 2, left_eye[1] - 1, size=5)
        draw_eye_dot(dr, right_eye[0] - 2, right_eye[1] - 1, size=5)
        # 呐喊大声波
        dr.line([(124, 42), (130, 39)], fill=COLOR_OUTLINE, width=2)
        dr.line([(126, 48), (132, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(124, 54), (130, 57)], fill=COLOR_OUTLINE, width=2)
        return im

    # 4. confused (?)
    elif expr_id == "confused":
        # 微张小开口
        for y in range(44, 52):
            cur_in = 108 + abs(y - 48)
            for x in range(cur_in, 125):
                arr[y, x] = (0, 0, 0, 0)
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        dr.line([(117, 44), (108, 48), (113, 51)], fill=COLOR_OUTLINE, width=3)
        # 困惑小眼睛
        draw_eye_dot(dr, *left_eye)
        draw_eye_dot(dr, right_eye[0] + 1, right_eye[1] - 1)
        # 头顶小问号
        # 问号弧
        dr.arc([122, 22, 132, 32], start=180, end=0, fill=COLOR_OUTLINE, width=2)
        dr.line([(132, 27), (127, 34), (127, 37)], fill=COLOR_OUTLINE, width=2)
        dr.rectangle([126, 40, 128, 42], fill=COLOR_OUTLINE)
        return im

    # 5. annoyed (生气质问)
    elif expr_id == "annoyed":
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        # 紧抿微凸口缝
        dr.line([(117, 45), (105, 47), (70, 47)], fill=COLOR_OUTLINE, width=3)
        # 愤怒斜眉眼（向内下倾斜的 2px 粗短线）
        dr.line([(left_eye[0] - 3, left_eye[1] - 2), (left_eye[0] + 3, left_eye[1] + 2)], fill=COLOR_OUTLINE, width=2)
        dr.line([(left_eye[0] - 3, left_eye[1] - 3), (left_eye[0] + 3, left_eye[1] + 1)], fill=COLOR_OUTLINE, width=2)
        dr.line([(right_eye[0] - 3, right_eye[1] - 2), (right_eye[0] + 3, right_eye[1] + 2)], fill=COLOR_OUTLINE, width=2)
        dr.line([(right_eye[0] - 3, right_eye[1] - 3), (right_eye[0] + 3, right_eye[1] + 1)], fill=COLOR_OUTLINE, width=2)
        # 头部后侧生气十字符 💢
        cx, cy = 60, 26
        dr.line([(cx - 5, cy - 2), (cx + 5, cy - 2)], fill=COLOR_ANGER, width=2)
        dr.line([(cx - 5, cy + 2), (cx + 5, cy + 2)], fill=COLOR_ANGER, width=2)
        dr.line([(cx - 2, cy - 5), (cx - 2, cy + 5)], fill=COLOR_ANGER, width=2)
        dr.line([(cx + 2, cy - 5), (cx + 2, cy + 5)], fill=COLOR_ANGER, width=2)
        return im

    # 6. skeptical (side-eye 斜眼审视)
    elif expr_id == "skeptical":
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        # 平直口缝
        dr.line([(115, 47), (65, 47)], fill=COLOR_OUTLINE, width=3)
        # 斜睨眼：眼珠全部靠向最右侧
        draw_eye_dot(dr, left_eye[0] + 2, left_eye[1])
        draw_eye_dot(dr, right_eye[0] + 2, right_eye[1])
        # 上眼睑平直压低
        dr.line([(left_eye[0] - 3, left_eye[1] - 3), (left_eye[0] + 4, left_eye[1] - 3)], fill=COLOR_OUTLINE, width=2)
        dr.line([(right_eye[0] - 3, right_eye[1] - 3), (right_eye[0] + 4, right_eye[1] - 3)], fill=COLOR_OUTLINE, width=2)
        return im

    # 7. worried (担忧下垂)
    elif expr_id == "worried":
        # 下弯凹口
        for y in range(45, 54):
            cur_in = 106 + abs(y - 49)
            for x in range(cur_in, 125):
                arr[y, x] = (0, 0, 0, 0)
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        dr.line([(116, 45), (106, 50), (113, 53)], fill=COLOR_OUTLINE, width=3)
        draw_eye_dot(dr, *left_eye)
        draw_eye_dot(dr, *right_eye)
        # 额角冷汗滴
        dr.polygon([(64, 30), (62, 34), (66, 34)], fill=COLOR_TEARS_SH)
        dr.ellipse([61, 33, 67, 38], fill=COLOR_TEARS)
        return im

    # 8. smug (自信得意)
    elif expr_id == "smug":
        # 嘴唇上扬开口
        for y in range(43, 52):
            cur_in = 105 + abs(y - 47)
            for x in range(cur_in, 125):
                arr[y, x] = (0, 0, 0, 0)
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        dr.line([(118, 43), (105, 47), (114, 51)], fill=COLOR_OUTLINE, width=3)
        # 笑眯眯眼弧 ^
        draw_eye_arc(dr, *left_eye, inverted=False)
        draw_eye_arc(dr, *right_eye, inverted=False)
        # 闪烁金星 ✨
        def draw_sparkle(cx, cy, r=5):
            dr.line([(cx - r, cy), (cx + r, cy)], fill=COLOR_GOLD, width=2)
            dr.line([(cx, cy - r), (cx, cy + r)], fill=COLOR_GOLD, width=2)
        draw_sparkle(128, 34, 4)
        draw_sparkle(134, 44, 3)
        return im

    # 9. crying (大哭喷泪)
    elif expr_id == "crying":
        # 大张下挂缺口
        for y in range(42, 57):
            cur_in = 98 + abs(y - 49)
            for x in range(cur_in, 125):
                arr[y, x] = (0, 0, 0, 0)
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        dr.line([(117, 42), (98, 49), (112, 56)], fill=COLOR_OUTLINE, width=3)
        # 双眼向下闭合
        draw_eye_arc(dr, *left_eye, inverted=True)
        draw_eye_arc(dr, *right_eye, inverted=True)
        # 喷涌泪流
        dr.rectangle([left_eye[0] - 2, left_eye[1] + 3, left_eye[0] + 1, 62], fill=COLOR_TEARS)
        dr.rectangle([right_eye[0] - 2, right_eye[1] + 3, right_eye[0] + 1, 62], fill=COLOR_TEARS)
        dr.ellipse([left_eye[0] - 3, 60, left_eye[0] + 2, 65], fill=COLOR_TEARS_SH)
        dr.ellipse([right_eye[0] - 3, 60, right_eye[0] + 2, 65], fill=COLOR_TEARS_SH)
        return im

    # 10. shocked (震惊大口)
    elif expr_id == "shocked":
        # 剧烈张大口
        for y in range(38, 57):
            cur_in = 92 + abs(y - 47)
            for x in range(cur_in, 125):
                arr[y, x] = (0, 0, 0, 0)
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        dr.line([(117, 38), (92, 47), (111, 56)], fill=COLOR_OUTLINE, width=3)
        # 大黑圆豆眼
        draw_eye_dot(dr, left_eye[0] - 1, left_eye[1] - 2, size=5)
        draw_eye_dot(dr, right_eye[0] - 1, right_eye[1] - 2, size=5)
        # 锯齿惊叹号 !!!
        for offset_x in [124, 129, 134]:
            dr.line([(offset_x, 32), (offset_x, 40)], fill=COLOR_OUTLINE, width=2)
            dr.rectangle([offset_x - 1, 43, offset_x + 1, 45], fill=COLOR_OUTLINE)
        return im

    # 11. sleepy (困倦闭眼)
    elif expr_id == "sleepy":
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        # 平缓微垂口缝
        dr.line([(115, 48), (68, 48)], fill=COLOR_OUTLINE, width=3)
        # 闭眼微垂弧
        draw_eye_arc(dr, *left_eye, inverted=True)
        draw_eye_arc(dr, *right_eye, inverted=True)
        # z z Z 符号
        dr.text((122, 28), "z", fill=COLOR_OUTLINE)
        dr.text((128, 22), "Z", fill=COLOR_OUTLINE)
        return im

    # 12. laughing (开怀大笑)
    elif expr_id == "laughing":
        # 大张笑口缺口
        for y in range(40, 56):
            cur_in = 95 + abs(y - 48)
            for x in range(cur_in, 125):
                arr[y, x] = (0, 0, 0, 0)
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        dr.line([(118, 40), (95, 48), (112, 55)], fill=COLOR_OUTLINE, width=3)
        # >< 笑眼
        # 左眼 >
        dr.line([(left_eye[0] - 3, left_eye[1] - 3), (left_eye[0] + 1, left_eye[1])], fill=COLOR_OUTLINE, width=2)
        dr.line([(left_eye[0] - 3, left_eye[1] + 3), (left_eye[0] + 1, left_eye[1])], fill=COLOR_OUTLINE, width=2)
        # 右眼 <
        dr.line([(right_eye[0] + 2, right_eye[1] - 3), (right_eye[0] - 2, right_eye[1])], fill=COLOR_OUTLINE, width=2)
        dr.line([(right_eye[0] + 2, right_eye[1] + 3), (right_eye[0] - 2, right_eye[1])], fill=COLOR_OUTLINE, width=2)
        # 笑声波
        dr.line([(122, 43), (127, 40)], fill=COLOR_OUTLINE, width=2)
        dr.line([(123, 50), (128, 53)], fill=COLOR_OUTLINE, width=2)
        return im

    # 13. focus_lick (切石专注舔唇，严格结合 Head Opening！)
    elif expr_id == "focus_lick":
        # 头部开口 notch
        for y in range(43, 53):
            cur_in = 102 + abs(y - 48)
            for x in range(cur_in, 125):
                arr[y, x] = (0, 0, 0, 0)
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        # 头部开口 3px 轮廓
        dr.line([(117, 43), (102, 48), (113, 52)], fill=COLOR_OUTLINE, width=3)
        # 舌头自然从缺口向外/斜上方舔舐：
        # 舌根在缺口内 (104, 48)，舌尖伸出到 (116, 42)
        # 舌体饱满粉红色 #FB7185 + 下缘 #E11D48 + 3px 连续描边
        dr.polygon([(104, 49), (110, 44), (116, 42), (117, 45), (108, 50)], fill=COLOR_TONGUE)
        dr.line([(108, 50), (117, 45)], fill=COLOR_TONGUE_SH, width=2)
        dr.line([(110, 44), (116, 42), (117, 45)], fill=COLOR_OUTLINE, width=2)
        # 左眼半眯 wink
        dr.line([(left_eye[0] - 3, left_eye[1]), (left_eye[0] + 3, left_eye[1])], fill=COLOR_OUTLINE, width=2)
        # 右眼专注圆黑点盯下方
        draw_eye_dot(dr, right_eye[0], right_eye[1] + 1)
        return im

    # 14. happy (展示喜悦)
    elif expr_id == "happy":
        # 欢喜开口
        for y in range(43, 53):
            cur_in = 104 + abs(y - 48)
            for x in range(cur_in, 125):
                arr[y, x] = (0, 0, 0, 0)
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        dr.line([(117, 43), (104, 48), (113, 52)], fill=COLOR_OUTLINE, width=3)
        draw_eye_arc(dr, *left_eye, inverted=False)
        draw_eye_arc(dr, *right_eye, inverted=False)
        # 翡翠绿光
        dr.line([(126, 38), (131, 38)], fill=COLOR_JADE, width=2)
        dr.line([(128, 36), (128, 41)], fill=COLOR_JADE, width=2)
        return im

    # 15. disappointed (废石失望)
    elif expr_id == "disappointed":
        # 下耷口缝
        im = Image.fromarray(arr)
        dr = ImageDraw.Draw(im)
        dr.line([(115, 50), (105, 48), (68, 48)], fill=COLOR_OUTLINE, width=3)
        # 死鱼眼 / 下垂眼
        draw_eye_dot(dr, left_eye[0], left_eye[1] + 1)
        draw_eye_dot(dr, right_eye[0], right_eye[1] + 1)
        dr.line([(left_eye[0] - 3, left_eye[1] - 2), (left_eye[0] + 3, left_eye[1] - 2)], fill=COLOR_OUTLINE, width=2)
        dr.line([(right_eye[0] - 3, right_eye[1] - 2), (right_eye[0] + 3, right_eye[1] - 2)], fill=COLOR_OUTLINE, width=2)
        # 灰暗汗滴
        dr.polygon([(62, 32), (60, 36), (64, 36)], fill=COLOR_TEARS_SH)
        dr.ellipse([59, 35, 65, 40], fill=COLOR_TEARS)
        return im

    return base

def render_comparison_cards() -> tuple[Image.Image, Image.Image]:
    """生成正确示范（Head Opening）与错误示范（Floating Cartoon Smile）的对比卡"""
    # 正确示范：talking / head opening
    correct = render_flork_expression("talking")
    
    # 错误示范：闭合圆圆脑门，脸上强行贴悬浮笑嘴（硬违规典型！）
    base = get_base_flork()
    cleaned = clear_head_mouth_area(base)
    wrong_arr = np.array(cleaned)
    # 将右侧头部彻底封闭成圆弧无缺口
    for y in range(40, 56):
        # 填充为纯白
        for x in range(100, 116):
            wrong_arr[y, x] = COLOR_BODY
        # 3px 连续封闭外框
        for dx in range(3):
            wrong_arr[y, 115 + dx] = COLOR_OUTLINE
    wrong = Image.fromarray(wrong_arr)
    dr_w = ImageDraw.Draw(wrong)
    # 脸上画独立的悬浮笑弯弧（违规！）
    dr_w.arc([88, 48, 108, 62], start=20, end=160, fill=COLOR_OUTLINE, width=3)
    draw_eye_dot(dr_w, 80, 41)
    draw_eye_dot(dr_w, 104, 41)
    return correct, wrong

def generate_expression_atlas():
    """排版并输出标准完整的 FLORK_EXPRESSION_ATLAS.png"""
    expr_list = [
        ("neutral_closed", "Neutral (Closed)", "标准闭合口缝 / 经典双黑眼"),
        ("talking", "Talking (Open)", "Head Opening 缺口切出 / 讲话声波"),
        ("yelling", "Yelling (Wide Open)", "深开阔 Head Opening / 咆哮"),
        ("confused", "Confused (?)", "微开口缺口 / 头顶小问号"),
        ("annoyed", "Annoyed", "紧缩口缝 / 生气短斜眼 / 愤怒十字"),
        ("skeptical", "Skeptical (Side-eye)", "平直口缝 / 斜睨眼球 / 审视"),
        ("worried", "Worried", "下凹开口 / 下垂眼神 / 额角冷汗"),
        ("smug", "Smug (Confident)", "上翘开口 / 笑眯弧眼 / 闪光"),
        ("crying", "Crying", "大张下挂开口 / 喷涌浅蓝泪流"),
        ("shocked", "Shocked (!!!)", "开阔张大嘴 / 圆黑圆眼 / 惊叹号"),
        ("sleepy", "Sleepy", "平缓微垂闭眼 / 瞌睡 z z Z 符号"),
        ("laughing", "Laughing (LOL)", "大张大笑口 / 双眼 >< 紧闭 / 震动笑波"),
        ("focus_lick", "Focus Lick [专用]", "切石专注：自然结合开口向外探舌 / wink"),
        ("happy", "Happy [专用]", "展示欣喜：弯弯笑眼弧 / 绿色玉石闪光"),
        ("disappointed", "Disappointed [专用]", "切废失望：死鱼眼耷拉 / 扁平口缝 / 冷汗"),
    ]

    # 网格排版：4 列 x 4 行（前 15 格为表情，最后一格放说明；底部有宽卡对比）
    cols = 4
    rows = 4
    card_w = 200
    card_h = 230
    pad_x = 16
    pad_y = 16
    margin = 32

    atlas_w = margin * 2 + cols * card_w + (cols - 1) * pad_x
    header_h = 100
    footer_h = 240
    atlas_h = header_h + margin + rows * card_h + (rows - 1) * pad_y + footer_h + margin

    atlas = Image.new("RGBA", (atlas_w, atlas_h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(atlas)

    # 加载系统字体
    font_path = r"C:\Windows\Fonts\msyh.ttc"
    font_title = ImageFont.truetype(font_path, 20)
    font_sub = ImageFont.truetype(font_path, 13)
    font_body = ImageFont.truetype(font_path, 12)
    font_name = ImageFont.truetype(font_path, 13)
    font_desc = ImageFont.truetype(font_path, 11)

    # 绘制标题栏
    draw.rectangle([0, 0, atlas_w, header_h], fill=(24, 24, 27, 255))
    draw.text((margin, 18), "FLORK 表情与嘴部物理逻辑全集 — PHASE A1.5 / V3 正式基线", fill=(255, 255, 255, 255), font=font_title)
    draw.text((margin, 48), "依据权威规范 FLORK_MOUTH_EXPRESSION_LOGIC.png —— 核心公理：Mouth = Head Opening（头部轮廓缺口）", fill=(203, 213, 225, 255), font=font_sub)
    draw.text((margin, 70), "画布: 160×160 C-SVG 严格冻结体态 | 3px #18181B 离散描边 | 纯白填充 #FFFFFF | 硬 Alpha (0, 255)", fill=(148, 163, 184, 255), font=font_body)

    # 逐个生成并贴入网格
    for idx, (eid, ename, edesc) in enumerate(expr_list):
        r = idx // cols
        c = idx % cols
        x0 = margin + c * (card_w + pad_x)
        y0 = header_h + margin + r * (card_h + pad_y)

        # 绘制背景卡片
        draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=COLOR_BG_CARD, outline=COLOR_BORDER, width=1)

        # 生成该表情并居中缩放贴入（160x160 居中）
        expr_img = render_flork_expression(eid)
        atlas.alpha_composite(expr_img, (x0 + (card_w - 160) // 2, y0 + 10))

        # 绘制说明文字
        draw.rectangle([x0, y0 + 175, x0 + card_w, y0 + card_h], fill=(241, 245, 249, 255))
        draw.text((x0 + 8, y0 + 180), ename, fill=COLOR_OUTLINE, font=font_name)
        draw.text((x0 + 8, y0 + 202), edesc, fill=(100, 116, 139, 255), font=font_desc)

    # 第 16 格放规则摘要卡
    x0 = margin + 3 * (card_w + pad_x)
    y0 = header_h + margin + 3 * (card_h + pad_y)
    draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=(238, 242, 255, 255), outline=(199, 210, 254, 255), width=2)
    draw.text((x0 + 12, y0 + 14), "CORE AXIOM 核心硬约束", fill=(67, 56, 202, 255), font=font_name)
    draw.text((x0 + 12, y0 + 38), "[√] 嘴 = 头部开口 (Head Opening)", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 60), "[√] 开口固定向右侧前方打开 (Notch)", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 82), "[√] 眼睛始终微小黑点/小弧短线", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 104), "[√] 保持袜子状圆润体态，禁止长鸟喙", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 126), "[√] 舔舌必须从开口自然向外探出", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 148), "[X] 严禁闭合脸上画悬浮卡通笑嘴", fill=(220, 38, 38, 255), font=font_desc)
    draw.text((x0 + 12, y0 + 170), "[X] 严禁突然变异大眼睛/卡通瞳孔", fill=(220, 38, 38, 255), font=font_desc)
    draw.text((x0 + 12, y0 + 196), "基线状态: FROZEN 永久冻结", fill=(79, 70, 229, 255), font=font_desc)

    # 底部对比大栏（Correct vs Incorrect）
    comp_y = header_h + margin + rows * card_h + (rows - 1) * pad_y + 20
    draw.rectangle([margin, comp_y, atlas_w - margin, comp_y + footer_h - 20], fill=(248, 250, 252, 255), outline=COLOR_BORDER, width=2)
    draw.rectangle([margin, comp_y, atlas_w - margin, comp_y + 40], fill=(241, 245, 249, 255))
    draw.text((margin + 16, comp_y + 10), "AUTHORITATIVE COMPARISON — HARD CONSTRAINTS (权威对比：硬约束法则)", fill=COLOR_OUTLINE, font=font_name)

    correct_img, wrong_img = render_comparison_cards()

    # 正确侧
    cw = (atlas_w - margin * 2) // 2
    draw.text((margin + 20, comp_y + 50), "[√] LIKE THIS (CORRECT 正确示范)", fill=(22, 101, 52, 255), font=font_name)
    draw.text((margin + 20, comp_y + 70), "嘴是头部右侧轮廓切入的缺口开口（Notch），五官与轮廓融为一体。", fill=(71, 85, 105, 255), font=font_desc)
    atlas.alpha_composite(correct_img, (margin + 60, comp_y + 70))

    # 错误侧
    draw.text((margin + cw + 20, comp_y + 50), "[X] NOT THIS (INCORRECT 错误示范 — 严禁出现！)", fill=(185, 28, 28, 255), font=font_name)
    draw.text((margin + cw + 20, comp_y + 70), "圆脑门完全闭合，在脸上悬浮画一条卡通笑嘴，破坏了 Flork 的灵魂！", fill=(71, 85, 105, 255), font=font_desc)
    atlas.alpha_composite(wrong_img, (margin + cw + 60, comp_y + 70))

    # 保存文件
    out_paths = [
        ROOT / "docs/screenshots/v3/FLORK_EXPRESSION_ATLAS.png",
        ROOT / "references/character/flork/FLORK_EXPRESSION_ATLAS.png",
        ROOT / "docs/FLORK_EXPRESSION_ATLAS.png"
    ]
    for op in out_paths:
        op.parent.mkdir(parents=True, exist_ok=True)
        atlas.save(op)
        print(f"Saved Expression Atlas to {op} ({atlas.size})")

if __name__ == "__main__":
    generate_expression_atlas()
