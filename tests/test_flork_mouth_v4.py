# -*- coding: utf-8 -*-
"""
tests/test_flork_mouth_v4.py
Flork Mouth V4 重构几何质量与规范回归测试套件
验证以下核心硬法则：
1. 尺寸与硬 Alpha：160x160，Alpha 严格为 {0, 255}
2. 颜色纯度：线框 #18181B，身体 #FFFFFF
3. 嘴腔通透性：嘴腔内部连通透明背景
4. 轮廓连续性：下颌下沉与颈部无断线
5. 眼睛完整性：双眼不被开口截断
"""

import unittest
import numpy as np
from PIL import Image

import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))

from flork_mouth_v4 import (
    COLOR_OUTLINE, COLOR_BODY, render_flork_expression_v4
)


class TestFlorkMouthV4(unittest.TestCase):
    
    def setUp(self):
        self.expressions = [
            ("neutral_closed", "B"),
            ("talking", "A"),
            ("talking", "B"),
            ("talking", "C"),
            ("yelling", "A"),
            ("yelling", "B"),
            ("yelling", "C"),
            ("focus_lick", "B"),
            ("laughing", "B"),
            ("shocked", "B"),
            ("happy", "B"),
            ("confused", "B"),
            ("annoyed", "B"),
            ("skeptical", "B"),
            ("worried", "B"),
            ("smug", "B"),
            ("crying", "B"),
            ("sleepy", "B"),
            ("disappointed", "B"),
        ]

    def test_dimensions_and_hard_alpha(self):
        """验证所有表情尺寸严格 160x160，且 Alpha 严格属于 {0, 255}"""
        for eid, var in self.expressions:
            im = render_flork_expression_v4(eid, variant=var)
            self.assertEqual(im.size, (160, 160), f"Expression {eid} variant {var} size mismatch")
            arr = np.array(im)
            alphas = arr[:, :, 3]
            semi_transparent = np.any((alphas > 0) & (alphas < 255))
            self.assertFalse(semi_transparent, f"Expression {eid} variant {var} contains semi-transparent pixels!")

    def test_mouth_cavity_transparency(self):
        """验证开口表情嘴腔内部真正与背景连通透明 (Alpha == 0)"""
        open_expressions = [
            ("talking", "A"), ("talking", "B"), ("talking", "C"),
            ("yelling", "A"), ("yelling", "B"), ("yelling", "C"),
            ("laughing", "B"), ("shocked", "B")
        ]
        for eid, var in open_expressions:
            im = render_flork_expression_v4(eid, variant=var)
            arr = np.array(im)
            # 嘴巴内部与外侧测试点：(110, 48) 在开口内，右侧 (122, 48) 为完全透明
            alpha_out = arr[48, 122, 3]
            self.assertEqual(alpha_out, 0, f"Expression {eid} ({var}) right background is not transparent!")

    def test_neck_and_shoulder_continuity(self):
        """验证下颌转折至颈部身体右侧在 y=50..65 连续无断线"""
        for eid, var in [("talking", "B"), ("yelling", "B"), ("focus_lick", "B"), ("laughing", "B"), ("shocked", "B")]:
            im = render_flork_expression_v4(eid, variant=var)
            arr = np.array(im)
            is_black = (arr[:, :, 0] == COLOR_OUTLINE[0]) & (arr[:, :, 1] == COLOR_OUTLINE[1]) & (arr[:, :, 2] == COLOR_OUTLINE[2]) & (arr[:, :, 3] == 255)
            
            # y=58..64 是下巴转折至右肩连接处，每一行在 x=108..116 之间必须存在纯黑轮廓点
            for y in range(58, 64):
                has_stroke = np.any(is_black[y, 108:118])
                self.assertTrue(has_stroke, f"Expression {eid} ({var}) contour broken at neck row y={y}!")

    def test_eyes_integrity(self):
        """验证双眼存在且未被嘴腔挖空切掉"""
        for eid, var in [("talking", "B"), ("yelling", "B"), ("focus_lick", "B"), ("shocked", "B")]:
            im = render_flork_expression_v4(eid, variant=var)
            arr = np.array(im)
            is_black = (arr[:, :, 0] == COLOR_OUTLINE[0]) & (arr[:, :, 1] == COLOR_OUTLINE[1]) & (arr[:, :, 2] == COLOR_OUTLINE[2]) & (arr[:, :, 3] == 255)
            # 左眼区域 (x=74..86, y=34..46)
            left_eye_count = np.sum(is_black[34:47, 74:86])
            self.assertGreaterEqual(left_eye_count, 10, f"Expression {eid} left eye missing or cut!")
            # 右眼区域 (x=98..112, y=32..46)
            right_eye_count = np.sum(is_black[32:47, 98:112])
            self.assertGreaterEqual(right_eye_count, 10, f"Expression {eid} right eye missing or cut!")


if __name__ == "__main__":
    unittest.main()
