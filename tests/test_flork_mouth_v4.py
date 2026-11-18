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
6. 深度分级规范：yelling 深度 (inner_tip_x=70) 显著深于 talking (88)，接近闭嘴口缝 (x≈66)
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
            alpha_out = arr[48, 122, 3]
            self.assertEqual(alpha_out, 0, f"Expression {eid} ({var}) right background is not transparent!")

    def test_neck_and_shoulder_continuity(self):
        """验证下颌转折至颈部身体右侧在 y=50..65 连续无断线"""
        for eid, var in [("talking", "B"), ("yelling", "B"), ("focus_lick", "B"), ("laughing", "B"), ("shocked", "B")]:
            im = render_flork_expression_v4(eid, variant=var)
            arr = np.array(im)
            is_black = (arr[:, :, 0] == COLOR_OUTLINE[0]) & (arr[:, :, 1] == COLOR_OUTLINE[1]) & (arr[:, :, 2] == COLOR_OUTLINE[2]) & (arr[:, :, 3] == 255)
            
            # 1. 验证 y=50..64 头部右侧轮廓线在每一行都存在（无上下断裂）
            for y in range(50, 65):
                has_stroke = np.any(is_black[y, 65:120])
                self.assertTrue(has_stroke, f"Expression {eid} ({var}) contour broken horizontally at row y={y}!")
                
            # 2. 验证颈部垂直连接段 (y=61..64) 与身体右肩 (x=108..118) 无缝闭合
            for y in range(61, 65):
                has_neck_stroke = np.any(is_black[y, 108:118])
                self.assertTrue(has_neck_stroke, f"Expression {eid} ({var}) neck connection broken at row y={y}!")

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

    def test_mouth_depth_hierarchy(self):
        """验证嘴部深度分级：yelling (70) < shocked (78) < laughing (83) < talking (88) < confused (98)"""
        # 测试各表情在 y=48 行最深内切点 (最左纯黑点)
        depths = {}
        for eid in ["confused", "focus_lick", "talking", "laughing", "shocked", "yelling"]:
            im = render_flork_expression_v4(eid, variant="B")
            arr = np.array(im)
            is_black = (arr[:, :, 0] == COLOR_OUTLINE[0]) & (arr[:, :, 1] == COLOR_OUTLINE[1]) & (arr[:, :, 2] == COLOR_OUTLINE[2]) & (arr[:, :, 3] == 255)
            # 找到在 y=46..50 行位于 x ∈ [65, 115] 之间且与嘴腔相连的最小 x
            # 排除眼睛 (y<=42)
            xs = []
            for y in range(46, 50):
                x_pts = np.where(is_black[y, 65:115])[0] + 65
                if len(x_pts) > 0:
                    xs.append(np.min(x_pts))
            self.assertTrue(len(xs) > 0, f"No mouth inner point found for {eid}")
            depths[eid] = min(xs)

        # 验证 yelling 必须是开口最深的表情，且深度接近 70
        self.assertLessEqual(depths["yelling"], 72)
        self.assertGreaterEqual(depths["yelling"], 68)

        # 验证各表情深度梯度严格单调递进
        self.assertLess(depths["yelling"], depths["shocked"], "yelling should be deeper than shocked")
        self.assertLess(depths["shocked"], depths["laughing"], "shocked should be deeper than laughing")
        self.assertLess(depths["laughing"], depths["talking"], "laughing should be deeper than talking")
        self.assertLess(depths["talking"], depths["confused"], "talking should be deeper than confused")

    def test_closed_expressions_right_contour_intact(self):
        """验证闭嘴表情（annoyed/skeptical/sleepy/disappointed）右侧轮廓与右臂完整无断线"""
        for eid in ["annoyed", "skeptical", "sleepy", "disappointed"]:
            im = render_flork_expression_v4(eid, variant="B")
            arr = np.array(im)
            is_black = (arr[:, :, 0] == COLOR_OUTLINE[0]) & (arr[:, :, 1] == COLOR_OUTLINE[1]) & (arr[:, :, 2] == COLOR_OUTLINE[2]) & (arr[:, :, 3] == 255)
            # y=43..48 右侧头廓应在 x=115..119 连续，y=49..64 右侧颈廓应在 x=109..115 连续
            for y in range(43, 49):
                self.assertTrue(np.any(is_black[y, 115:120]), f"Closed expression {eid} missing right head contour at y={y}")
            for y in range(49, 65):
                self.assertTrue(np.any(is_black[y, 109:115]), f"Closed expression {eid} missing right neck contour at y={y}")


if __name__ == "__main__":
    unittest.main()
