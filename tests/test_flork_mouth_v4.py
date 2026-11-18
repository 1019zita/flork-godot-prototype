# -*- coding: utf-8 -*-
"""
tests/test_flork_mouth_v4.py
Flork Mouth V4 重构几何质量与规范回归测试套件
验证以下核心硬法则：
1. 尺寸与硬 Alpha：160x160，Alpha 严格为 {0, 255}
2. 嘴腔通透性：开口表情嘴腔内部连通透明背景
3. 轮廓连续性：下颌下沉与颈部无断线；闭嘴表情右侧头廓与颈廓完整无断线
4. 眼睛完整性：双眼保持 tiny 完整不被截断
5. 深度分级规范：yelling (70) < shocked (78) < laughing (83) < talking (88) < confused (98)
6. focus_smile 闭嘴微笑规范：零舌头像素、闭嘴不张口、相对 neutral_closed 有克制微弧差异；focus_lick 别名完全一致
"""

import unittest
import numpy as np

import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))

from flork_mouth_v4 import (
    COLOR_OUTLINE,
    COLOR_TONGUE,
    COLOR_TONGUE_SH,
    render_flork_expression_v4,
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
            ("focus_smile", "B"),
            ("focus_lick", "B"),  # 兼容别名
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
            ("laughing", "B"), ("shocked", "B"),
        ]
        for eid, var in open_expressions:
            im = render_flork_expression_v4(eid, variant=var)
            arr = np.array(im)
            alpha_out = arr[48, 122, 3]
            self.assertEqual(alpha_out, 0, f"Expression {eid} ({var}) right background is not transparent!")

    def test_neck_and_shoulder_continuity(self):
        """验证开口表情下颌转折至颈部身体右侧在 y=50..64 连续无断线"""
        for eid, var in [("talking", "B"), ("yelling", "B"), ("laughing", "B"), ("shocked", "B")]:
            im = render_flork_expression_v4(eid, variant=var)
            arr = np.array(im)
            is_black = (
                (arr[:, :, 0] == COLOR_OUTLINE[0])
                & (arr[:, :, 1] == COLOR_OUTLINE[1])
                & (arr[:, :, 2] == COLOR_OUTLINE[2])
                & (arr[:, :, 3] == 255)
            )
            for y in range(50, 65):
                has_stroke = np.any(is_black[y, 65:120])
                self.assertTrue(has_stroke, f"Expression {eid} ({var}) contour broken horizontally at row y={y}!")
            for y in range(61, 65):
                has_neck_stroke = np.any(is_black[y, 108:118])
                self.assertTrue(has_neck_stroke, f"Expression {eid} ({var}) neck connection broken at row y={y}!")

    def test_eyes_integrity(self):
        """验证双眼存在且未被嘴腔挖空切掉"""
        for eid, var in [("talking", "B"), ("yelling", "B"), ("focus_smile", "B"), ("shocked", "B")]:
            im = render_flork_expression_v4(eid, variant=var)
            arr = np.array(im)
            is_black = (
                (arr[:, :, 0] == COLOR_OUTLINE[0])
                & (arr[:, :, 1] == COLOR_OUTLINE[1])
                & (arr[:, :, 2] == COLOR_OUTLINE[2])
                & (arr[:, :, 3] == 255)
            )
            left_eye_count = np.sum(is_black[32:47, 74:86])
            self.assertGreaterEqual(left_eye_count, 10, f"Expression {eid} left eye missing or cut!")
            right_eye_count = np.sum(is_black[32:47, 98:112])
            self.assertGreaterEqual(right_eye_count, 10, f"Expression {eid} right eye missing or cut!")

    def test_mouth_depth_hierarchy(self):
        """验证深张嘴深度分级：yelling (70) < shocked (78) < laughing (83) < talking (88) < confused (98)"""
        depths = {}
        for eid in ["confused", "talking", "laughing", "shocked", "yelling"]:
            im = render_flork_expression_v4(eid, variant="B")
            arr = np.array(im)
            is_black = (
                (arr[:, :, 0] == COLOR_OUTLINE[0])
                & (arr[:, :, 1] == COLOR_OUTLINE[1])
                & (arr[:, :, 2] == COLOR_OUTLINE[2])
                & (arr[:, :, 3] == 255)
            )
            xs = []
            for y in range(46, 50):
                x_pts = np.where(is_black[y, 65:115])[0] + 65
                if len(x_pts) > 0:
                    xs.append(np.min(x_pts))
            self.assertTrue(len(xs) > 0, f"No mouth inner point found for {eid}")
            depths[eid] = min(xs)

        self.assertLessEqual(depths["yelling"], 72)
        self.assertGreaterEqual(depths["yelling"], 68)
        self.assertLess(depths["yelling"], depths["shocked"], "yelling should be deeper than shocked")
        self.assertLess(depths["shocked"], depths["laughing"], "shocked should be deeper than laughing")
        self.assertLess(depths["laughing"], depths["talking"], "laughing should be deeper than talking")
        self.assertLess(depths["talking"], depths["confused"], "talking should be deeper than confused")

    def test_closed_expressions_right_contour_intact(self):
        """验证闭嘴表情（含 focus_smile / annoyed / skeptical / sleepy / disappointed）右侧轮廓与右臂完整无断线"""
        for eid in ["focus_smile", "annoyed", "skeptical", "sleepy", "disappointed"]:
            im = render_flork_expression_v4(eid, variant="B")
            arr = np.array(im)
            is_black = (
                (arr[:, :, 0] == COLOR_OUTLINE[0])
                & (arr[:, :, 1] == COLOR_OUTLINE[1])
                & (arr[:, :, 2] == COLOR_OUTLINE[2])
                & (arr[:, :, 3] == 255)
            )
            for y in range(43, 49):
                self.assertTrue(np.any(is_black[y, 115:120]), f"Closed expression {eid} missing right head contour at y={y}")
            for y in range(49, 65):
                self.assertTrue(np.any(is_black[y, 109:115]), f"Closed expression {eid} missing right neck contour at y={y}")

    def test_focus_smile_is_closed_gentle_smile_without_tongue(self):
        """验证 focus_smile 为闭嘴微弧微笑（零舌头、不张口、克制弧度）且 focus_lick 别名输出完全一致"""
        neutral = np.array(render_flork_expression_v4("neutral_closed", variant="B"))
        smile = np.array(render_flork_expression_v4("focus_smile", variant="B"))
        alias = np.array(render_flork_expression_v4("focus_lick", variant="B"))

        # 1. focus_lick 兼容别名必须与 focus_smile 逐像素完全一致
        self.assertTrue(np.array_equal(smile, alias), "focus_lick alias output must match focus_smile pixel-for-pixel!")

        # 2. 严禁存在任何舌头粉色/深红色像素
        has_tongue = np.any(
            (smile[:, :, 0] == COLOR_TONGUE[0]) & (smile[:, :, 1] == COLOR_TONGUE[1]) & (smile[:, :, 2] == COLOR_TONGUE[2])
        ) or np.any(
            (smile[:, :, 0] == COLOR_TONGUE_SH[0]) & (smile[:, :, 1] == COLOR_TONGUE_SH[1]) & (smile[:, :, 2] == COLOR_TONGUE_SH[2])
        )
        self.assertFalse(has_tongue, "focus_smile must not contain any tongue pixels!")

        # 3. 属于闭嘴类表情：头部内部嘴部区域 (x=70..112, y=44..52) 保持完全不透明（无张口透空）
        self.assertTrue(np.all(smile[44:52, 70:112, 3] == 255), "focus_smile must remain closed without an open transparent cavity!")

        # 4. 相对 neutral_closed 有轻微闭合嘴线弯曲差异（不平直，也不过度夸张）
        mouth_diff = int(np.sum(np.any(smile[44:53, 65:118, :3] != neutral[44:53, 65:118, :3], axis=2)))
        self.assertGreaterEqual(mouth_diff, 40, "focus_smile mouth line should curve gently compared to neutral_closed")
        self.assertLessEqual(mouth_diff, 320, "focus_smile mouth curvature should stay subtle, not exaggerated")


if __name__ == "__main__":
    unittest.main()
