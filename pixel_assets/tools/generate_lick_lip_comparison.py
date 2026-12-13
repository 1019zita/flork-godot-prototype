import os
from PIL import Image, ImageDraw, ImageFont

def main():
    old_crop_21 = Image.open('pixel_assets/animations/stone_cutting/test/old_f21_face_4x.png').resize((272, 192), Image.Resampling.NEAREST)
    old_crop_26 = Image.open('pixel_assets/animations/stone_cutting/test/old_f26_face_4x.png').resize((272, 192), Image.Resampling.NEAREST)

    new_f21 = Image.open('pixel_assets/animations/stone_cutting/keyframes/F21_concentrate_tongue.png')
    new_f26 = Image.open('pixel_assets/animations/stone_cutting/keyframes/F26_cutting_debris.png')

    hx, hy = 134, 23
    new_crop_21 = new_f21.crop((hx - 10, hy - 2, hx + 24, hy + 22)).resize((272, 192), Image.Resampling.NEAREST)
    new_crop_26 = new_f26.crop((hx - 10, hy - 1, hx + 24, hy + 23)).resize((272, 192), Image.Resampling.NEAREST)

    W, H = 1000, 930
    comp = Image.new('RGBA', (W, H), (15, 23, 42, 255))
    draw = ImageDraw.Draw(comp)

    font_large = None
    font_mid = None
    font_small = None
    try:
        font_large = ImageFont.truetype('msyh.ttc', 24)
        font_mid = ImageFont.truetype('msyh.ttc', 16)
        font_small = ImageFont.truetype('msyh.ttc', 13)
    except Exception:
        pass

    def text(pos, txt, fill, font=font_mid):
        if font:
            draw.text(pos, txt, fill=fill, font=font)
        else:
            draw.text(pos, txt, fill=fill)

    # Title Header
    text((30, 20), 'Flork 关键帧神态修正：认真专注“舔左上唇”对比验收 (F21 & F26)', (248, 250, 252, 255), font_large)
    text((30, 56), '依据用户反馈：舌头调整至左边嘴角，向斜左上方舔舐左上唇，体现认真工作时下意识舔嘴唇的神态', (148, 163, 184, 255), font_small)

    # Box 1: F21 Comparison (Y = 90)
    draw.rectangle([30, 90, 970, 360], fill=(30, 41, 59, 255), outline=(51, 65, 85, 255), width=2)
    text((50, 102), '【关键帧 F21 认真舔唇 / 面部特写对比 (800% 像素级放大)】', (56, 189, 248, 255), font_mid)

    comp.paste(old_crop_21, (60, 135))
    draw.rectangle([58, 133, 334, 329], outline=(239, 68, 68, 255), width=2)
    text((60, 333), '修改前 (旧版)：舌头在右侧嘴唇下伸出', (248, 113, 113, 255), font_small)

    text((365, 215), '──────►\n修正神态', (148, 163, 184, 255), font_mid)

    comp.paste(new_crop_21, (460, 135))
    draw.rectangle([458, 133, 734, 329], outline=(34, 197, 94, 255), width=2)
    text((460, 333), '修改后 (新版)：左嘴角斜向上舔左上唇', (74, 222, 128, 255), font_small)

    text((755, 145), '• 出现位置：左边嘴角\n• 舌头朝向：斜左上方 (约10:30)\n• 视觉效果：自然舔舐左上唇\n• 风格特征：纯正黑线包边\n  内含粉色舌身与暗部中折\n• 契合神态：认真专注下意识', (226, 232, 240, 255), font_small)

    # Box 2: F26 Comparison (Y = 380)
    draw.rectangle([30, 380, 970, 650], fill=(30, 41, 59, 255), outline=(51, 65, 85, 255), width=2)
    text((50, 392), '【关键帧 F26 飞屑切割 / 面部特写对比 (800% 像素级放大)】', (56, 189, 248, 255), font_mid)

    comp.paste(old_crop_26, (60, 425))
    draw.rectangle([58, 423, 334, 619], outline=(239, 68, 68, 255), width=2)
    text((60, 623), '修改前 (旧版)：舌头朝右下微吐', (248, 113, 113, 255), font_small)

    text((365, 505), '──────►\n修正神态', (148, 163, 184, 255), font_mid)

    comp.paste(new_crop_26, (460, 425))
    draw.rectangle([458, 423, 734, 619], outline=(34, 197, 94, 255), width=2)
    text((460, 623), '修改后 (新版)：保持左嘴角斜舔上唇', (74, 222, 128, 255), font_small)

    text((755, 435), '• 身体下压 1px 持续专注\n• 锯片飞旋 + 弧线飞屑迸发\n• 舌头跟随头部沉降 1px\n• 始终维持专注舔唇神态\n• 动作连贯一致无跳变', (226, 232, 240, 255), font_small)

    # Box 3: Full scene previews 2x (Y = 670)
    draw.rectangle([30, 670, 970, 910], fill=(30, 41, 59, 255), outline=(51, 65, 85, 255), width=2)
    text((50, 682), '【新版全景预览 (240×140 原生场景 200% 显示)】', (56, 189, 248, 255), font_mid)

    f21_2x = new_f21.resize((450, 180), Image.Resampling.NEAREST)
    f26_2x = new_f26.resize((450, 180), Image.Resampling.NEAREST)

    comp.paste(f21_2x, (45, 712))
    draw.rectangle([44, 711, 496, 893], outline=(71, 85, 105, 255), width=1)
    text((170, 876), 'F21 认真舔唇准备切入', (226, 232, 240, 255), font_small)

    comp.paste(f26_2x, (505, 712))
    draw.rectangle([504, 711, 956, 893], outline=(71, 85, 105, 255), width=1)
    text((630, 876), 'F26 飞屑切割舔唇专注', (226, 232, 240, 255), font_small)

    out_comp = 'pixel_assets/animations/stone_cutting/previews/LICK_LIP_COMPARISON.png'
    comp.save(out_comp)
    print('Comparison saved to:', out_comp)

if __name__ == '__main__':
    main()
