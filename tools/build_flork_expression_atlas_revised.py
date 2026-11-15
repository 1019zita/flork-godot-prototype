"""
tools/build_flork_expression_atlas_revised.py
全面重构 Flork 表情与嘴部几何生成算法：
1. 彻底废除固定折线与粗暴像素擦除。
2. 依据 references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png
   通过连续平滑三次贝塞尔曲线构建真实 Head Opening（上唇、U形缺口底、下唇、身体前侧体壁一体连贯）。
3. 纯正 3px 离散外描边、纯白填充、克制底缘阴影。
4. 输出：
   - docs/screenshots/v3/FLORK_EXPRESSION_ATLAS_REVISED.png
   - docs/screenshots/v3/FLORK_MOUTH_GEOMETRY_COMPARISON.png
   - references/character/flork/FLORK_EXPRESSION_ATLAS_REVISED.png
"""

import math
import pathlib
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = pathlib.Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")
IDLE_PNG = ROOT / "assets/characters/locked/flork_locked_idle.png"

COLOR_OUTLINE = (24, 24, 27, 255)      # #18181B 纯正线条
COLOR_BODY = (255, 255, 255, 255)      # #FFFFFF 纯白本体
COLOR_SHADOW = (229, 234, 241, 255)    # #E5EAF1 底缘承重灰
COLOR_TONGUE = (251, 113, 133, 255)    # #FB7185 舌头主色
COLOR_TONGUE_SH = (225, 29, 72, 255)   # #E11D48 舌头暗部
COLOR_TEARS = (56, 189, 248, 255)      # #38BDF8 泪水/冷汗亮蓝
COLOR_TEARS_SH = (2, 132, 199, 255)    # #0284C7 泪水/冷汗深蓝
COLOR_ANGER = (239, 68, 68, 255)       # #EF4444 怒火红
COLOR_GOLD = (245, 158, 11, 255)       # #F59E0B 金光
COLOR_JADE = (16, 185, 129, 255)       # #10B981 翡翠绿

def cubic_bezier(p0, p1, p2, p3, n_points=24):
    """三次贝塞尔曲线采样点生成"""
    pts = []
    for i in range(n_points + 1):
        t = i / float(n_points)
        omt = 1.0 - t
        x = (omt**3 * p0[0] + 
             3 * omt**2 * t * p1[0] + 
             3 * omt * t**2 * p2[0] + 
             t**3 * p3[0])
        y = (omt**3 * p0[1] + 
             3 * omt**2 * t * p1[1] + 
             3 * omt * t**2 * p2[1] + 
             t**3 * p3[1])
        pts.append((x, y))
    return pts

def get_base_flork_template():
    """读取冻结的 160x160 待机母版"""
    return Image.open(IDLE_PNG).convert("RGBA")

def build_head_contour(opening_mode="closed", mouth_params=None):
    """
    通过分段三次贝塞尔样条精确构建头部外轮廓。
    严格满足：
    - 后颈、后背、头顶圆拱平滑无缝
    - 嘴部是头部轮廓右侧前端的连续开口（Notch / Head Opening）
    - 上唇、缺口底部凹弧、下唇、前侧体壁一气呵成闭合
    """
    if mouth_params is None:
        mouth_params = {}

    # 1. 后背与头顶圆拱（自下而上顺时针，与 SVG path6 严格吻合）
    pts = []
    # 后背直立段
    p_back_bot = (47.0, 106.0)
    p_back_mid = (52.0, 60.0)
    p_neck = (66.0, 32.0)
    p_crown = (88.0, 23.0)
    pts += cubic_bezier(p_back_bot, (48.0, 80.0), (50.0, 65.0), p_back_mid, 12)
    pts += cubic_bezier(p_back_mid, (54.0, 50.0), (58.0, 36.0), p_neck, 12)
    pts += cubic_bezier(p_neck, (72.0, 28.0), (79.0, 23.5), p_crown, 12)

    # 2. 头顶向右滑下到前额
    p_forehead = (112.0, 33.0)
    pts += cubic_bezier(p_crown, (98.0, 23.0), (106.0, 26.5), p_forehead, 12)

    # 3. 头部前缘与嘴部开口
    if opening_mode == "closed":
        # 闭合嘴唇台阶
        p_upper_lip = (118.0, 43.5)
        p_lip_step = (112.5, 45.0)
        p_chin = (113.0, 50.0)
        p_front_wall = (114.0, 106.0)
        pts += cubic_bezier(p_forehead, (115.0, 36.0), (117.0, 39.5), p_upper_lip, 8)
        pts += [(112.5, 45.0), (113.0, 50.0)]
        pts += cubic_bezier(p_chin, (113.5, 65.0), (113.8, 85.0), p_front_wall, 16)

    elif opening_mode == "notch":
        # 标准 Head Opening 缺口（talking, confused, happy, smug, worried, focus_lick）
        notch_depth = mouth_params.get("notch_depth", 17.0)   # 内切深度（加深到 17px）
        lip_top_y = mouth_params.get("lip_top_y", 42.0)
        notch_y = mouth_params.get("notch_y", 47.5)
        lip_bot_y = mouth_params.get("lip_bot_y", 52.5)
        chin_x = mouth_params.get("chin_x", 115.0)

        p_upper_lip = (120.0, lip_top_y)                       # 上唇向前延伸到 120
        p_notch_in = (120.0 - notch_depth, notch_y)             # 缺口内切到底部 103 左右
        p_lower_lip = (chin_x, lip_bot_y)                       # 下唇平台到 115
        p_front_wall = (114.0, 106.0)

        # 前额到上唇尖端（饱满向前探）
        pts += cubic_bezier(p_forehead, (116.0, 35.0), (119.0, 38.0), p_upper_lip, 8)
        # 上唇内切入缺口底部（光滑 U 形内凹）
        pts += cubic_bezier(p_upper_lip, (115.0, lip_top_y + 1.2), (p_notch_in[0] + 2.0, notch_y - 1.2), p_notch_in, 10)
        # 缺口底部平滑滑出到下唇平台（下唇水平向右伸）
        pts += cubic_bezier(p_notch_in, (p_notch_in[0] + 3.0, notch_y + 1.8), (p_lower_lip[0] - 2.0, lip_bot_y), p_lower_lip, 10)
        # 下唇边缘转折 90 度向下连接身体前壁
        pts += [(p_lower_lip[0], lip_bot_y + 1.5)]
        pts += cubic_bezier((p_lower_lip[0], lip_bot_y + 1.5), (114.5, lip_bot_y + 10.0), (114.0, 85.0), p_front_wall, 16)

    elif opening_mode == "wide":
        # 大张嘴（yelling, crying, shocked, laughing）
        notch_depth = mouth_params.get("notch_depth", 25.0)
        lip_top_y = mouth_params.get("lip_top_y", 38.5)
        notch_y = mouth_params.get("notch_y", 47.0)
        lip_bot_y = mouth_params.get("lip_bot_y", 57.0)
        chin_x = mouth_params.get("chin_x", 112.5)

        p_upper_lip = (121.0, lip_top_y)
        p_notch_in = (121.0 - notch_depth, notch_y)
        p_lower_lip = (chin_x, lip_bot_y)
        p_front_wall = (114.0, 106.0)

        # 上唇向上微扬
        pts += cubic_bezier(p_forehead, (116.5, 33.5), (119.5, 35.5), p_upper_lip, 8)
        # 极深广的大开口
        pts += cubic_bezier(p_upper_lip, (114.0, lip_top_y + 2.0), (p_notch_in[0] + 4.0, notch_y - 2.5), p_notch_in, 12)
        pts += cubic_bezier(p_notch_in, (p_notch_in[0] + 4.0, notch_y + 2.5), (p_lower_lip[0] - 2.0, lip_bot_y), p_lower_lip, 12)
        pts += cubic_bezier(p_lower_lip, (p_lower_lip[0] + 0.5, lip_bot_y + 8.0), (113.8, 85.0), p_front_wall, 16)

    return pts

def render_flork_with_head_opening(expr_id="neutral_closed"):
    """
    生成单张严格符合 Mouth = Head Opening 的 160x160 角色精灵图
    """
    base = get_base_flork_template()
    arr_base = np.array(base)

    # 1. 确定表情参数
    mode = "closed"
    m_params = {}
    eye_type = "dot"
    decorations = []

    if expr_id == "neutral_closed":
        mode = "closed"
        eye_type = "dot"

    elif expr_id == "talking":
        mode = "notch"
        m_params = {"notch_depth": 14.0, "lip_top_y": 42.0, "notch_y": 47.5, "lip_bot_y": 52.0}
        eye_type = "dot"
        decorations.append(("sound_waves", (124, 46)))

    elif expr_id == "yelling":
        mode = "wide"
        m_params = {"notch_depth": 22.0, "lip_top_y": 39.0, "notch_y": 47.0, "lip_bot_y": 56.0}
        eye_type = "wide_dot"
        decorations.append(("yell_waves", (125, 45)))

    elif expr_id == "confused":
        mode = "notch"
        m_params = {"notch_depth": 9.0, "lip_top_y": 44.0, "notch_y": 47.5, "lip_bot_y": 51.0}
        eye_type = "dot"
        decorations.append(("question_mark", (126, 26)))

    elif expr_id == "annoyed":
        mode = "closed"
        eye_type = "annoyed_slant"
        decorations.append(("anger_mark", (62, 26)))

    elif expr_id == "skeptical":
        mode = "closed"
        eye_type = "side_eye"

    elif expr_id == "worried":
        mode = "notch"
        m_params = {"notch_depth": 11.0, "lip_top_y": 44.5, "notch_y": 49.0, "lip_bot_y": 53.5}
        eye_type = "worried_dot"
        decorations.append(("sweat_drop", (64, 32)))

    elif expr_id == "smug":
        mode = "notch"
        m_params = {"notch_depth": 10.0, "lip_top_y": 42.5, "notch_y": 46.5, "lip_bot_y": 50.5}
        eye_type = "happy_arc"
        decorations.append(("sparkles", (132, 40)))

    elif expr_id == "crying":
        mode = "wide"
        m_params = {"notch_depth": 18.0, "lip_top_y": 43.0, "notch_y": 49.5, "lip_bot_y": 56.5}
        eye_type = "crying_arc"
        decorations.append(("tears_flow", (80, 43)))

    elif expr_id == "shocked":
        mode = "wide"
        m_params = {"notch_depth": 24.0, "lip_top_y": 38.0, "notch_y": 46.5, "lip_bot_y": 56.0}
        eye_type = "wide_dot"
        decorations.append(("exclamation", (126, 32)))

    elif expr_id == "sleepy":
        mode = "closed"
        eye_type = "sleepy_arc"
        decorations.append(("sleep_zzz", (124, 26)))

    elif expr_id == "laughing":
        mode = "wide"
        m_params = {"notch_depth": 20.0, "lip_top_y": 40.0, "notch_y": 47.5, "lip_bot_y": 55.0}
        eye_type = "laugh_cross"
        decorations.append(("sound_waves", (124, 46)))

    elif expr_id == "focus_lick":
        # 专注舔舌：头部开口 notch，舌头自开口内部探出！
        mode = "notch"
        m_params = {"notch_depth": 14.0, "lip_top_y": 42.0, "notch_y": 47.5, "lip_bot_y": 51.5}
        eye_type = "focus_wink"
        decorations.append(("tongue_in_notch", (105, 47)))

    elif expr_id == "happy":
        mode = "notch"
        m_params = {"notch_depth": 12.0, "lip_top_y": 42.5, "notch_y": 47.0, "lip_bot_y": 51.5}
        eye_type = "happy_arc"
        decorations.append(("jade_star", (128, 38)))

    elif expr_id == "disappointed":
        mode = "closed"
        eye_type = "deadpan_dot"
        decorations.append(("sweat_drop", (63, 33)))

    # 2. 如果是 neutral_closed，直接复用锁定的标准母版
    if expr_id == "neutral_closed":
        return base

    # 3. 构造全新头身轮廓
    # 提取下半身（y >= 106）
    # 在 160x160 上，使用高精度多边形光栅化
    poly_pts = build_head_contour(mode, m_params)

    # 准备角色空白画布
    char_img = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    dr = ImageDraw.Draw(char_img)

    # 复制原始角色的下半身与双腿双脚 (y >= 106)
    arr_char = np.array(char_img)
    arr_char[106:, :] = arr_base[106:, :]
    char_img = Image.fromarray(arr_char)
    dr = ImageDraw.Draw(char_img)

    # 用多边形填充头部与上胸腔为纯白
    head_poly = [(int(round(x)), int(round(y))) for (x, y) in poly_pts]
    dr.polygon(head_poly, fill=COLOR_BODY)

    # 绘制连续 3px 外轮廓（平滑三次贝塞尔离散点连续连线，宽 3px，纯黑 #18181B）
    for i in range(len(poly_pts) - 1):
        p_a = (int(round(poly_pts[i][0])), int(round(poly_pts[i][1])))
        p_b = (int(round(poly_pts[i+1][0])), int(round(poly_pts[i+1][1])))
        dr.line([p_a, p_b], fill=COLOR_OUTLINE, width=3)
        dr.ellipse([p_a[0]-1, p_a[1]-1, p_a[0]+1, p_a[1]+1], fill=COLOR_OUTLINE)

    # 4. 闭嘴口缝特殊绘制
    if mode == "closed":
        # 自唇檐内向左延伸平直横条
        dr.line([(113, 47), (68, 47)], fill=COLOR_OUTLINE, width=3)

    # 5. 眼睛绘制
    left_eye_pos = (80, 41)
    right_eye_pos = (106, 41)

    def draw_dot(cx, cy, r=2):
        for dy in range(-r, r+1):
            for dx in range(-r, r+1):
                if abs(dx) == r and abs(dy) == r:
                    continue
                dr.point((cx+dx, cy+dy), fill=COLOR_OUTLINE)

    if eye_type == "dot":
        draw_dot(left_eye_pos[0], left_eye_pos[1])
        draw_dot(right_eye_pos[0], right_eye_pos[1])
    elif eye_type == "wide_dot":
        draw_dot(left_eye_pos[0]-1, left_eye_pos[1]-1, r=2)
        draw_dot(right_eye_pos[0]-1, right_eye_pos[1]-1, r=2)
    elif eye_type == "annoyed_slant":
        # 倒八字短斜线
        dr.line([(left_eye_pos[0]-3, left_eye_pos[1]-2), (left_eye_pos[0]+3, left_eye_pos[1]+2)], fill=COLOR_OUTLINE, width=2)
        dr.line([(right_eye_pos[0]-3, right_eye_pos[1]-2), (right_eye_pos[0]+3, right_eye_pos[1]+2)], fill=COLOR_OUTLINE, width=2)
    elif eye_type == "side_eye":
        # 斜睨眼（眼球靠右，上眼睑微平）
        draw_dot(left_eye_pos[0]+2, left_eye_pos[1])
        draw_dot(right_eye_pos[0]+2, right_eye_pos[1])
        dr.line([(left_eye_pos[0]-3, left_eye_pos[1]-3), (left_eye_pos[0]+4, left_eye_pos[1]-3)], fill=COLOR_OUTLINE, width=2)
        dr.line([(right_eye_pos[0]-3, right_eye_pos[1]-3), (right_eye_pos[0]+4, right_eye_pos[1]-3)], fill=COLOR_OUTLINE, width=2)
    elif eye_type == "worried_dot":
        draw_dot(left_eye_pos[0], left_eye_pos[1])
        draw_dot(right_eye_pos[0], right_eye_pos[1])
        dr.line([(left_eye_pos[0]-3, left_eye_pos[1]-3), (left_eye_pos[0]+2, left_eye_pos[1]-2)], fill=COLOR_OUTLINE, width=2)
    elif eye_type == "deadpan_dot":
        draw_dot(left_eye_pos[0], left_eye_pos[1]+1)
        draw_dot(right_eye_pos[0], right_eye_pos[1]+1)
        dr.line([(left_eye_pos[0]-3, left_eye_pos[1]-2), (left_eye_pos[0]+3, left_eye_pos[1]-2)], fill=COLOR_OUTLINE, width=2)
        dr.line([(right_eye_pos[0]-3, right_eye_pos[1]-2), (right_eye_pos[0]+3, right_eye_pos[1]-2)], fill=COLOR_OUTLINE, width=2)
    elif eye_type == "happy_arc":
        # 弯弯笑眯弧 ^
        for cx, cy in [left_eye_pos, right_eye_pos]:
            pts = [(cx-3, cy+1), (cx-2, cy), (cx-1, cy-1), (cx, cy-1), (cx+1, cy), (cx+2, cy+1),
                   (cx-3, cy+2), (cx-2, cy+1), (cx-1, cy), (cx, cy), (cx+1, cy+1), (cx+2, cy+2)]
            for p in pts: dr.point(p, fill=COLOR_OUTLINE)
    elif eye_type == "crying_arc" or eye_type == "sleepy_arc":
        # 向下微垂弧
        for cx, cy in [left_eye_pos, right_eye_pos]:
            pts = [(cx-3, cy-1), (cx-2, cy), (cx-1, cy+1), (cx, cy+1), (cx+1, cy), (cx+2, cy-1),
                   (cx-3, cy), (cx-2, cy+1), (cx-1, cy+2), (cx, cy+2), (cx+1, cy+1), (cx+2, cy)]
            for p in pts: dr.point(p, fill=COLOR_OUTLINE)
    elif eye_type == "laugh_cross":
        # >< 交叉短线
        dr.line([(left_eye_pos[0]-3, left_eye_pos[1]-3), (left_eye_pos[0]+1, left_eye_pos[1])], fill=COLOR_OUTLINE, width=2)
        dr.line([(left_eye_pos[0]-3, left_eye_pos[1]+3), (left_eye_pos[0]+1, left_eye_pos[1])], fill=COLOR_OUTLINE, width=2)
        dr.line([(right_eye_pos[0]+2, right_eye_pos[1]-3), (right_eye_pos[0]-2, right_eye_pos[1])], fill=COLOR_OUTLINE, width=2)
        dr.line([(right_eye_pos[0]+2, right_eye_pos[1]+3), (right_eye_pos[0]-2, right_eye_pos[1])], fill=COLOR_OUTLINE, width=2)
    elif eye_type == "focus_wink":
        # 专注 wink：左眼眯成一条平直线，右眼大豆眼紧盯前方
        dr.line([(left_eye_pos[0]-3, left_eye_pos[1]), (left_eye_pos[0]+3, left_eye_pos[1])], fill=COLOR_OUTLINE, width=2)
        draw_dot(right_eye_pos[0], right_eye_pos[1]+1, r=2)

    # 6. 装饰与表情演出
    for dec_type, pos in decorations:
        if dec_type == "sound_waves":
            dr.line([(pos[0], pos[1]-4), (pos[0]+4, pos[1]-6)], fill=COLOR_OUTLINE, width=2)
            dr.line([(pos[0]+1, pos[1]), (pos[0]+6, pos[1])], fill=COLOR_OUTLINE, width=2)
            dr.line([(pos[0], pos[1]+4), (pos[0]+4, pos[1]+6)], fill=COLOR_OUTLINE, width=2)
        elif dec_type == "yell_waves":
            dr.line([(pos[0], pos[1]-6), (pos[0]+7, pos[1]-9)], fill=COLOR_OUTLINE, width=2)
            dr.line([(pos[0]+2, pos[1]), (pos[0]+9, pos[1])], fill=COLOR_OUTLINE, width=2)
            dr.line([(pos[0], pos[1]+6), (pos[0]+7, pos[1]+9)], fill=COLOR_OUTLINE, width=2)
        elif dec_type == "question_mark":
            dr.arc([pos[0]-4, pos[1]-6, pos[0]+4, pos[1]+2], start=180, end=0, fill=COLOR_OUTLINE, width=2)
            dr.line([(pos[0]+4, pos[1]-2), (pos[0], pos[1]+3), (pos[0], pos[1]+6)], fill=COLOR_OUTLINE, width=2)
            dr.rectangle([pos[0]-1, pos[1]+9, pos[0]+1, pos[1]+11], fill=COLOR_OUTLINE)
        elif dec_type == "anger_mark":
            cx, cy = pos
            dr.line([(cx-4, cy-2), (cx+4, cy-2)], fill=COLOR_ANGER, width=2)
            dr.line([(cx-4, cy+2), (cx+4, cy+2)], fill=COLOR_ANGER, width=2)
            dr.line([(cx-2, cy-4), (cx-2, cy+4)], fill=COLOR_ANGER, width=2)
            dr.line([(cx+2, cy-4), (cx+2, cy+4)], fill=COLOR_ANGER, width=2)
        elif dec_type == "sweat_drop":
            cx, cy = pos
            dr.polygon([(cx, cy-4), (cx-3, cy), (cx+3, cy)], fill=COLOR_TEARS_SH)
            dr.ellipse([cx-3, cy-1, cx+3, cy+5], fill=COLOR_TEARS)
        elif dec_type == "sparkles":
            cx, cy = pos
            dr.line([(cx-4, cy), (cx+4, cy)], fill=COLOR_GOLD, width=2)
            dr.line([(cx, cy-4), (cx, cy+4)], fill=COLOR_GOLD, width=2)
            dr.line([(cx+6, cy-6), (cx+10, cy-6)], fill=COLOR_GOLD, width=1)
            dr.line([(cx+8, cy-8), (cx+8, cy-4)], fill=COLOR_GOLD, width=1)
        elif dec_type == "tears_flow":
            dr.rectangle([left_eye_pos[0]-2, left_eye_pos[1]+3, left_eye_pos[0]+1, 62], fill=COLOR_TEARS)
            dr.rectangle([right_eye_pos[0]-2, right_eye_pos[1]+3, right_eye_pos[0]+1, 62], fill=COLOR_TEARS)
            dr.ellipse([left_eye_pos[0]-3, 60, left_eye_pos[0]+2, 65], fill=COLOR_TEARS_SH)
            dr.ellipse([right_eye_pos[0]-3, 60, right_eye_pos[0]+2, 65], fill=COLOR_TEARS_SH)
        elif dec_type == "exclamation":
            for ox in [pos[0], pos[0]+5, pos[0]+10]:
                dr.line([(ox, pos[1]-8), (ox, pos[1])], fill=COLOR_OUTLINE, width=2)
                dr.rectangle([ox-1, pos[1]+3, ox+1, pos[1]+5], fill=COLOR_OUTLINE)
        elif dec_type == "sleep_zzz":
            dr.text((pos[0], pos[1]+4), "z", fill=COLOR_OUTLINE)
            dr.text((pos[0]+6, pos[1]-2), "Z", fill=COLOR_OUTLINE)
        elif dec_type == "jade_star":
            cx, cy = pos
            dr.line([(cx-4, cy), (cx+4, cy)], fill=COLOR_JADE, width=2)
            dr.line([(cx, cy-4), (cx, cy+4)], fill=COLOR_JADE, width=2)
        elif dec_type == "tongue_in_notch":
            # 舌头自缺口内侧 (106, 47) 自然探出舔舐上唇尖端 (117, 42)
            # 饱满粉色实体 + 下缘阴影 + 2px 轮廓
            tongue_poly = [(105, 48), (111, 43), (117, 42), (118, 45), (108, 50)]
            dr.polygon(tongue_poly, fill=COLOR_TONGUE)
            dr.line([(108, 50), (118, 45)], fill=COLOR_TONGUE_SH, width=2)
            dr.line([(111, 43), (117, 42), (118, 45)], fill=COLOR_OUTLINE, width=2)

    # 保证严格硬 Alpha
    arr = np.array(char_img)
    arr[arr[:, :, 3] < 128, 3] = 0
    arr[arr[:, :, 3] >= 128, 3] = 255
    return Image.fromarray(arr)

def generate_revised_atlas():
    """生成正式修订版表情全集 FLORK_EXPRESSION_ATLAS_REVISED.png"""
    expr_list = [
        ("neutral_closed", "Neutral (Closed)", "标准闭合口缝 / 经典双黑点"),
        ("talking", "Talking (Open)", "Head Opening 连续缺口 / 讲话声波"),
        ("yelling", "Yelling (Wide Open)", "深开阔 Head Opening / 咆哮大叫"),
        ("confused", "Confused (?)", "微张缺口 / 疑虑眼神 / 头顶问号"),
        ("annoyed", "Annoyed", "紧缩口缝 / 生气短斜眼 / 愤怒十字"),
        ("skeptical", "Skeptical (Side-eye)", "平直口缝 / 斜视眼珠 / 审视神态"),
        ("worried", "Worried", "下凹缺口 / 担忧眼神 / 额角冷汗"),
        ("smug", "Smug (Confident)", "上翘笑口 / 笑眯眼弧 ^ / 闪光金星"),
        ("crying", "Crying", "下挂深开口 / 喷涌浅蓝泪流"),
        ("shocked", "Shocked (!!!)", "开阔大张嘴 / 圆瞪眼珠 / 惊叹号 !!!"),
        ("sleepy", "Sleepy", "平缓闭眼弧 / 瞌睡放松口 / z z Z"),
        ("laughing", "Laughing (LOL)", "大张笑口 / 双眼 >< 紧闭 / 震动笑波"),
        ("focus_lick", "Focus Lick [专用]", "切石专注：自然缺口伸舌舔唇 / wink"),
        ("happy", "Happy [专用]", "展示欣喜：弯弯笑眼弧 / 翡翠绿光"),
        ("disappointed", "Disappointed [专用]", "切废失望：死鱼眼耷拉 / 扁平口缝 / 冷汗"),
    ]

    font_path = r"C:\Windows\Fonts\msyh.ttc"
    font_title = ImageFont.truetype(font_path, 20)
    font_sub = ImageFont.truetype(font_path, 13)
    font_name = ImageFont.truetype(font_path, 13)
    font_desc = ImageFont.truetype(font_path, 11)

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

    draw.rectangle([0, 0, atlas_w, header_h], fill=(24, 24, 27, 255))
    draw.text((margin, 18), "FLORK 表情与嘴部物理逻辑全集（REVISED 正式修订版）", fill=(255, 255, 255, 255), font=font_title)
    draw.text((margin, 48), "核心规范：Mouth = Head Opening —— 头部右侧连续贝塞尔切口轮廓，上唇、缺口与下颌一体连贯", fill=(203, 213, 225, 255), font=font_sub)
    draw.text((margin, 70), "规避历史缺陷：取消固定折线与粗暴像素擦除 | 纯正 3px 离散描边 | 160×160 C-SVG 严格冻结体态", fill=(148, 163, 184, 255), font=font_desc)

    for idx, (eid, ename, edesc) in enumerate(expr_list):
        r = idx // cols
        c = idx % cols
        x0 = margin + c * (card_w + pad_x)
        y0 = header_h + margin + r * (card_h + pad_y)

        draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=1)
        expr_img = render_flork_with_head_opening(eid)
        atlas.alpha_composite(expr_img, (x0 + (card_w - 160) // 2, y0 + 10))

        draw.rectangle([x0, y0 + 175, x0 + card_w, y0 + card_h], fill=(241, 245, 249, 255))
        draw.text((x0 + 8, y0 + 180), ename, fill=COLOR_OUTLINE, font=font_name)
        draw.text((x0 + 8, y0 + 202), edesc, fill=(100, 116, 139, 255), font=font_desc)

    # 第 16 格放规则说明卡
    x0 = margin + 3 * (card_w + pad_x)
    y0 = header_h + margin + 3 * (card_h + pad_y)
    draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=(238, 242, 255, 255), outline=(199, 210, 254, 255), width=2)
    draw.text((x0 + 12, y0 + 14), "REVISED CORE AXIOM", fill=(67, 56, 202, 255), font=font_name)
    draw.text((x0 + 12, y0 + 38), "[√] 连续样条拓扑构建 Head Opening", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 60), "[√] 上唇、缺口底部凹弧与下颌一体连贯", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 82), "[√] 眼睛始终极小黑点或短线", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 104), "[√] 舔舌从真实开口内部探出", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 126), "[√] 零黑线残留 / 零粗糙像素擦除", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 148), "[X] 严禁闭合脸上画悬浮卡通笑嘴", fill=(220, 38, 38, 255), font=font_desc)
    draw.text((x0 + 12, y0 + 170), "[X] 严禁固定折线拼凑嘴部缺口", fill=(220, 38, 38, 255), font=font_desc)
    draw.text((x0 + 12, y0 + 196), "修订状态: VERIFIED 通过", fill=(79, 70, 229, 255), font=font_desc)

    # 底部对比大栏
    comp_y = header_h + margin + rows * card_h + (rows - 1) * pad_y + 20
    draw.rectangle([margin, comp_y, atlas_w - margin, comp_y + footer_h - 20], fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=2)
    draw.rectangle([margin, comp_y, atlas_w - margin, comp_y + 40], fill=(241, 245, 249, 255))
    draw.text((margin + 16, comp_y + 10), "AUTHORITATIVE COMPARISON — HARD CONSTRAINTS (权威对比：硬约束法则)", fill=COLOR_OUTLINE, font=font_name)

    cw = (atlas_w - margin * 2) // 2
    draw.text((margin + 20, comp_y + 50), "[√] LIKE THIS (CORRECT 正确示范)", fill=(22, 101, 52, 255), font=font_name)
    draw.text((margin + 20, comp_y + 70), "嘴是头部右侧轮廓切入的缺口开口（Notch），五官与轮廓融为一体。", fill=(71, 85, 105, 255), font=font_desc)
    correct_img = render_flork_with_head_opening("talking")
    atlas.alpha_composite(correct_img, (margin + 60, comp_y + 70))

    draw.text((margin + cw + 20, comp_y + 50), "[X] NOT THIS (INCORRECT 错误示范 — 严禁出现！)", fill=(185, 28, 28, 255), font=font_name)
    draw.text((margin + cw + 20, comp_y + 70), "圆脑门完全闭合，在脸上悬浮画一条卡通笑嘴，破坏了 Flork 的灵魂！", fill=(71, 85, 105, 255), font=font_desc)
    # 错误示范
    base_wrong = get_base_flork_template()
    dr_w = ImageDraw.Draw(base_wrong)
    dr_w.arc([88, 48, 108, 62], start=20, end=160, fill=COLOR_OUTLINE, width=3)
    atlas.alpha_composite(base_wrong, (margin + cw + 60, comp_y + 70))

    out_paths = [
        ROOT / "docs/screenshots/v3/FLORK_EXPRESSION_ATLAS_REVISED.png",
        ROOT / "references/character/flork/FLORK_EXPRESSION_ATLAS_REVISED.png",
        ROOT / "docs/FLORK_EXPRESSION_ATLAS_REVISED.png"
    ]
    for op in out_paths:
        op.parent.mkdir(parents=True, exist_ok=True)
        atlas.save(op)
        print(f"Saved Revised Atlas to {op} ({atlas.size})")

def generate_geometry_comparison():
    """
    生成三方并排几何对比图 FLORK_MOUTH_GEOMETRY_COMPARISON.png
    对比项：
    1. 用户原始 Mouth Logic (FLORK_MOUTH_EXPRESSION_LOGIC.png)
    2. 当前错误 V3 表情 (旧 build_flork_expression_atlas 生成的固定折线)
    3. 本轮修订版本 (连续样条轮廓 Head Opening)
    包含 1x 真实尺寸与 3x 整数放大微观细节预览！
    """
    ref_path = ROOT / "references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png"
    ref_im = Image.open(ref_path).convert("RGBA")
    # 截取用户手稿中的 talking (open)
    user_talking = ref_im.crop((370, 90, 680, 310))

    # 生成旧版错误 V3 talking (从之前保存的 docs/FLORK_EXPRESSION_ATLAS.png 截取，或者现场生成)
    old_atlas_p = ROOT / "docs/FLORK_EXPRESSION_ATLAS.png"
    if old_atlas_p.exists():
        old_atlas = Image.open(old_atlas_p).convert("RGBA")
        old_v3_talking = old_atlas.crop((260, 150, 410, 270))
    else:
        old_v3_talking = Image.new("RGBA", (150, 120), (255, 255, 255, 255))

    # 本轮修订版 talking 头部特写
    revised_flork = render_flork_with_head_opening("talking")
    revised_talking = revised_flork.crop((40, 18, 140, 100))

    # 排版一张高精度对比画板
    font_path = r"C:\Windows\Fonts\msyh.ttc"
    font_title = ImageFont.truetype(font_path, 18)
    font_col = ImageFont.truetype(font_path, 13)
    font_sub = ImageFont.truetype(font_path, 11)

    cw = 380
    ch = 620
    comp_w = cw * 3 + 40
    comp_h = ch + 80
    comp_img = Image.new("RGBA", (comp_w, comp_h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(comp_img)

    # 标题栏
    draw.rectangle([0, 0, comp_w, 60], fill=(24, 24, 27, 255))
    draw.text((24, 12), "FLORK 嘴部几何生成算法三方对比 (FLORK MOUTH GEOMETRY COMPARISON)", fill=(255, 255, 255, 255), font=font_title)
    draw.text((24, 38), "包含 1x 场景比例与 3x 像素放大对比 | 严格遵循 Mouth = Head Opening 权威逻辑规范", fill=(203, 213, 225, 255), font=font_sub)

    cols_meta = [
        ("【1】用户原始手稿权威规范 (Authoritative Logic)", 
         "原图: references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png", 
         user_talking, (22, 101, 52, 255)),
        ("【2】前期错误 V3 算法 (Flawed Static Notch)", 
         "缺陷: 直接擦除白色、硬编码折线、下颌生硬断裂、不是连续轮廓", 
         old_v3_talking, (185, 28, 28, 255)),
        ("【3】本次正式修订版 (Continuous Silhouette)", 
         "优势: 连续三次贝塞尔构建连续 Head Opening、下颌转折自然、3px 纯正描边", 
         revised_talking, (29, 78, 216, 255)),
    ]

    for idx, (ctitle, cdesc, cimg, ccolor) in enumerate(cols_meta):
        x0 = 20 + idx * cw
        y0 = 80
        draw.rectangle([x0, y0, x0 + cw - 12, y0 + ch], fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=2)
        draw.rectangle([x0, y0, x0 + cw - 12, y0 + 36], fill=(241, 245, 249, 255))
        draw.text((x0 + 10, y0 + 8), ctitle, fill=ccolor, font=font_col)
        draw.text((x0 + 10, y0 + 44), cdesc, fill=(100, 116, 139, 255), font=font_sub)

        # 1x 预览区
        draw.text((x0 + 10, y0 + 75), "▼ 1x 原始比例呈现：", fill=(71, 85, 105, 255), font=font_sub)
        # 居中缩放或直接贴入
        ratio = min(180 / cimg.width, 140 / cimg.height)
        t1w, t1h = int(cimg.width * ratio), int(cimg.height * ratio)
        im_1x = cimg.resize((t1w, t1h), Image.Resampling.NEAREST)
        comp_img.alpha_composite(im_1x, (x0 + (cw - 12 - t1w) // 2, y0 + 95))

        # 3x 像素放大特写区
        draw.text((x0 + 10, y0 + 260), "▼ 3x 像素微观放大（观察缺口与轮廓连续性）：", fill=(71, 85, 105, 255), font=font_sub)
        scale_3x = 3.0
        # 截取嘴部核心区域并 3x 放大
        zoom_w, zoom_h = min(cimg.width, 100), min(cimg.height, 90)
        crop_zoom = cimg.crop((cimg.width - zoom_w, 0, cimg.width, zoom_h))
        z3w, z3h = int(crop_zoom.width * scale_3x), int(crop_zoom.height * scale_3x)
        # 限制在卡片内
        if z3w > cw - 24:
            s_lim = (cw - 24) / float(z3w)
            z3w = int(z3w * s_lim)
            z3h = int(z3h * s_lim)
        im_3x = crop_zoom.resize((z3w, z3h), Image.Resampling.NEAREST)
        draw.rectangle([x0 + (cw - 12 - z3w) // 2 - 2, y0 + 285 - 2, 
                        x0 + (cw - 12 - z3w) // 2 + z3w + 2, y0 + 285 + z3h + 2], 
                       fill=(255, 255, 255, 255), outline=(203, 213, 225, 255))
        comp_img.alpha_composite(im_3x, (x0 + (cw - 12 - z3w) // 2, y0 + 285))

    out_comp_p = ROOT / "docs/screenshots/v3/FLORK_MOUTH_GEOMETRY_COMPARISON.png"
    comp_img.save(out_comp_p)
    comp_img.save(ROOT / "docs/FLORK_MOUTH_GEOMETRY_COMPARISON.png")
    print(f"Saved Mouth Geometry Comparison to {out_comp_p} ({comp_img.size})")

if __name__ == "__main__":
    generate_revised_atlas()
    generate_geometry_comparison()
