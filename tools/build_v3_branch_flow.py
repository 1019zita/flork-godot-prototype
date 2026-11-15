"""
tools/build_v3_branch_flow.py
生成 Stone Cutting V3 分支流程图 stone_cutting_v3_branch_flow.png
"""

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")
out_png = ROOT / "docs/screenshots/v3/stone_cutting_v3_branch_flow.png"
out_png.parent.mkdir(parents=True, exist_ok=True)

font_path = r"C:\Windows\Fonts\msyh.ttc"
font_title = ImageFont.truetype(font_path, 18)
font_sub = ImageFont.truetype(font_path, 12)
font_box = ImageFont.truetype(font_path, 13)
font_desc = ImageFont.truetype(font_path, 11)

w, h = 1380, 720
img = Image.new("RGBA", (w, h), (248, 250, 252, 255))
draw = ImageDraw.Draw(img)

# 顶部标题栏
draw.rectangle([0, 0, w, 56], fill=(24, 24, 27, 255))
draw.text((28, 14), "FLORK STONE CUTTING V3 — 架构与 10 分支状态流转图 (Branch Flow Architecture)", fill=(255, 255, 255, 255), font=font_title)
draw.text((760, 18), "单次播放: 56 + 12 + 12 = 80 帧 (约 14.0s) | 抽样管理: Godot Controller 动态加权池", fill=(203, 213, 225, 255), font=font_sub)

# 左侧大框：stone_cutting_v3_base (56 帧)
base_box = [32, 80, 260, 680]
draw.rectangle(base_box, fill=(255, 255, 255, 255), outline=(59, 130, 246, 255), width=2)
draw.rectangle([32, 80, 260, 118], fill=(239, 246, 255, 255))
draw.text((44, 90), "stone_cutting_v3_base", fill=(29, 78, 216, 255), font=font_box)
draw.text((44, 128), "共享主线：56 帧 (约 8.6 秒)", fill=(15, 23, 42, 255), font=font_box)
base_steps = [
    "F01-F08: 身后抱出切石机 (双手环抱)",
    "F09-F16: 稳固落桌 (受力下沉震动)",
    "F17-F24: 取原石推入夹具锁紧",
    "F25-F32: focus_lick 启动下压微震",
    "F33-F44: 持续切割 碎屑火花飞溅",
    "F45-F50: 停机抬杆 粉尘沉降期待",
    "F51-F56: 松开夹具 胸前托举玉石",
]
for idx, st in enumerate(base_steps):
    draw.text((44, 160 + idx * 36), st, fill=(71, 85, 105, 255), font=font_desc)

# 贴一张 Base 缩略图
base_thumb_p = ROOT / "assets/animations/stone_cutting_v3_base/frames/F036.png"
if base_thumb_p.exists():
    b_th = Image.open(base_thumb_p).resize((200, 116), Image.Resampling.NEAREST)
    img.alpha_composite(b_th, (46, 480))
    draw.text((46, 604), "切割帧 F036: focus_lick + 飞屑火花", fill=(100, 116, 139, 255), font=font_desc)

# 中间：Godot 抽样核心
sampler_box = [290, 310, 470, 450]
draw.rectangle(sampler_box, fill=(245, 243, 255, 255), outline=(124, 58, 237, 255), width=2)
draw.text((306, 324), "Godot G2 Controller", fill=(109, 40, 217, 255), font=font_box)
draw.text((306, 348), "sample_v3_showcase()", fill=(15, 23, 42, 255), font=font_desc)
draw.text((306, 372), "- 10 分支动态加权抽样", fill=(71, 85, 105, 255), font=font_desc)
draw.text((306, 394), "- 支持运行时权重覆写", fill=(71, 85, 105, 255), font=font_desc)
draw.text((306, 416), "- 支持固定分支调试", fill=(71, 85, 105, 255), font=font_desc)

# 连线：Base -> Sampler
draw.line([(260, 380), (290, 380)], fill=(124, 58, 237, 255), width=3)

# 10 个 Showcase 分支卡片 (中央右侧)
branches = [
    ("imperial_round", "帝王绿精品明料", "rare", "10.0%", "happy"),
    ("icy_slice", "高冰飘花薄切片", "great", "14.0%", "smug"),
    ("split_pair", "对半满绿双切块", "great", "14.0%", "laughing"),
    ("windowed_good", "开窗见绿俏色石", "good", "16.0%", "talking"),
    ("dud_plain", "白灰普通废石料", "common", "12.0%", "disappointed"),
    ("white_mist_jade", "白雾半透温润玉", "good", "12.0%", "neutral_closed"),
    ("spring_floating_flower", "春彩飘花方料", "great", "10.0%", "happy"),
    ("deep_oldmine", "深色老坑浓绿料", "rare", "8.0%", "smug"),
    ("multifacet_prism", "多面几何棱晶料", "rare", "8.0%", "shocked"),
    ("cracked_mixed", "裂纹杂色瑕疵料", "common", "16.0%", "worried"),
]

branch_x = 510
card_w = 420
card_h = 54
start_y = 80
pad_y = 6

for b_idx, (bid, bname, btier, bw, bexpr) in enumerate(branches):
    by = start_y + b_idx * (card_h + pad_y)
    draw.rectangle([branch_x, by, branch_x + card_w, by + card_h], fill=(255, 255, 255, 255), outline=(226, 232, 240, 255))
    
    tier_col = (180, 83, 9, 255) if btier == "rare" else ((21, 128, 61, 255) if btier == "great" else (30, 64, 175, 255))
    draw.text((branch_x + 12, by + 8), f"{b_idx+1:02d}. {bname} ({bid})", fill=(24, 24, 27, 255), font=font_box)
    draw.text((branch_x + 12, by + 30), f"品级: {btier} | 权重: {bw} | 表情: {bexpr} | 12 帧", fill=tier_col, font=font_desc)

    # 从 Sampler 指向每个分支的折线
    draw.line([(470, 380), (490, by + card_h // 2), (branch_x, by + card_h // 2)], fill=(148, 163, 184, 255), width=2)
    # 分支指向 Return 的折线
    draw.line([(branch_x + card_w, by + card_h // 2), (960, by + card_h // 2), (980, 380)], fill=(148, 163, 184, 255), width=2)

# 右侧：stone_cutting_v3_return
ret_box = [980, 260, 1180, 500]
draw.rectangle(ret_box, fill=(255, 255, 255, 255), outline=(16, 185, 129, 255), width=2)
draw.rectangle([980, 260, 1180, 298], fill=(236, 253, 245, 255))
draw.text((992, 270), "stone_cutting_v3_return", fill=(4, 120, 87, 255), font=font_box)
draw.text((992, 310), "共享归位：12 帧", fill=(15, 23, 42, 255), font=font_box)
draw.text((992, 336), "- F01-F04: 拾起切石机屈膝", fill=(71, 85, 105, 255), font=font_desc)
draw.text((992, 360), "- F05-F08: 搬移放回身后储位", fill=(71, 85, 105, 255), font=font_desc)
draw.text((992, 384), "- F09-F12: 双手下垂 站直归位", fill=(71, 85, 105, 255), font=font_desc)
draw.text((992, 412), "on_complete -> idle", fill=(16, 185, 129, 255), font=font_box)

# 贴 Return 缩略图
ret_thumb_p = ROOT / "assets/animations/stone_cutting_v3_return/frames/F012.png"
if ret_thumb_p.exists():
    r_th = Image.open(ret_thumb_p).resize((180, 105), Image.Resampling.NEAREST)
    img.alpha_composite(r_th, (990, 520))
    draw.text((990, 632), "归位末帧 F012 (与 idle 无缝重合)", fill=(100, 116, 139, 255), font=font_desc)

# 最右侧：idle (待机)
idle_box = [1210, 320, 1350, 440]
draw.rectangle(idle_box, fill=(255, 255, 255, 255), outline=(71, 85, 105, 255), width=2)
draw.rectangle([1210, 320, 1350, 356], fill=(241, 245, 249, 255))
draw.text((1224, 330), "idle", fill=(30, 41, 59, 255), font=font_box)
draw.text((1224, 370), "待机循环", fill=(71, 85, 105, 255), font=font_desc)
draw.text((1224, 394), "10 帧循环呼吸", fill=(100, 116, 139, 255), font=font_desc)

# 连线：Return -> Idle
draw.line([(1180, 380), (1210, 380)], fill=(16, 185, 129, 255), width=3)

img.save(out_png)
img.save(ROOT / "docs/STONE_CUTTING_V3_BRANCH_OVERVIEW.png")
print(f"Saved V3 Branch Flow diagram to {out_png}")
