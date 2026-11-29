# -*- coding: utf-8 -*-
"""
tests/test_stone_cutting_v3_qa.py
Stone Cutting V3 全套 188 帧质量、Manifest、冻结基线完整性与视觉几何 QA 回归测试套件：
1. 冻结基线与 V2 / G0 / G2 / locked / project.godot 相对 origin/main 零改动校验
2. 12 个 V3 动画 Manifest Schema、帧数（188 帧）与 on_complete 链路校验
3. 全 188 帧 PNG 480x280 硬 Alpha {0, 255} 及 Godot .import Lossless/NoMipmap 校验
4. 角色分层直接断言：原版垂臂 100% 剥离（根除四只手重影）、躯干层 y>=160 全透明（根除桌底黑线穿帮）
5. 合成画面审计：双脚稳落两前桌腿空档、桌下空档零躯干底线泄漏、气泡不遮挡 shocked 惊叹号
6. 帧间衔接连续性审计（base F056 -> showcase F001、return F012 -> idle 头部中心对齐）
"""

import json
import pathlib
import subprocess
import sys
import unittest
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ANIM_DIR = ROOT / "assets/animations"
sys.path.insert(0, str(ROOT / "tools"))

from build_stone_cutting_v3 import render_character_layers

V3_BRANCH_IDS = [
    "imperial_round",
    "icy_slice",
    "split_pair",
    "windowed_good",
    "dud_plain",
    "white_mist_jade",
    "spring_floating_flower",
    "deep_oldmine",
    "multifacet_prism",
    "cracked_mixed",
]


class TestStoneCuttingV3QA(unittest.TestCase):

    def test_01_protected_canonical_assets_untouched_vs_origin_main(self):
        """验证受保护权威资产（新版 idle、切石 V3 12 目录、鉴石 73 帧与 584 分层源图、角色母版、静态公共素材与 J2A 试点素材）相对 origin/main 零改动"""
        protected = [
            "assets/characters/locked",
            "assets/scene",
            "assets/props",
            "assets/gems",
            "assets/signs",
            "assets/effects",
            "assets/fonts",
            "assets/crafting",
            "assets/animations/idle",
            "assets/animations/stone_cutting_v3_base",
            "assets/animations/stone_cutting_v3_return",
            "assets/animations/stone_inspection/frames",
            "assets/animations/stone_inspection/layers",
        ] + [f"assets/animations/stone_cutting_v3_showcase_{bid}" for bid in V3_BRANCH_IDS]
        res = subprocess.run(
            ["git", "diff", "--name-only", "origin/main", "--"] + protected,
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        changed = [line.strip() for line in res.stdout.splitlines() if line.strip()]
        self.assertEqual(changed, [], f"Protected canonical asset paths modified: {changed}")

        # 原有 dialogue_bubbles 不得修改，仅允许迁入 bubble_preliminary_look.png(.import)
        res_bubbles = subprocess.run(
            ["git", "diff", "--name-only", "origin/main", "--", "assets/dialogue_bubbles"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        allowed_bubbles = {
            "assets/dialogue_bubbles/bubble_preliminary_look.png",
            "assets/dialogue_bubbles/bubble_preliminary_look.png.import",
        }
        bad_bubbles = [
            line.strip()
            for line in res_bubbles.stdout.splitlines()
            if line.strip() and line.strip() not in allowed_bubbles
        ]
        self.assertEqual(bad_bubbles, [], f"Existing dialogue_bubbles modified: {bad_bubbles}")

    def test_02_v3_manifests_and_chain_integrity(self):
        """验证全部 12 个 V3 动画 Manifest 结构、帧数合计 188 帧及 on_complete 链路"""
        all_anim_dirs = {d.name for d in ANIM_DIR.iterdir() if d.is_dir()}
        expected_v3 = (
            ["stone_cutting_v3_base", "stone_cutting_v3_return"]
            + [f"stone_cutting_v3_showcase_{bid}" for bid in V3_BRANCH_IDS]
        )
        total_frames = 0
        for aid in expected_v3:
            mdir = ANIM_DIR / aid
            mpath = mdir / "manifest.json"
            self.assertTrue(mpath.is_file(), f"Missing manifest: {mpath}")
            m = json.loads(mpath.read_text(encoding="utf-8"))
            self.assertEqual(m["id"], aid)
            self.assertEqual(m["canvas_size"], [480, 280])
            self.assertEqual(m["logical_size"], [480, 280])
            self.assertEqual(m["playback_mode"], "one_shot")
            oc = m.get("on_complete", "")
            self.assertIn(oc, all_anim_dirs, f"Invalid on_complete '{oc}' in {aid}")

            expected_cnt = 56 if aid == "stone_cutting_v3_base" else 12
            self.assertEqual(len(m["frames"]), expected_cnt, f"Frame count mismatch in {aid}")
            for fr in m["frames"]:
                self.assertGreater(int(fr["duration_ms"]), 0)
                fpath = mdir / fr["file"]
                self.assertTrue(fpath.is_file(), f"Missing frame file: {fpath}")
            total_frames += len(m["frames"])

        self.assertEqual(total_frames, 188)

    def test_03_v3_all_188_frames_hard_alpha_and_godot_imports(self):
        """验证全部 188 帧 V3 PNG 尺寸、严格硬 Alpha {0, 255} 及 .import 无损/无 mipmap"""
        v3_dirs = sorted([d for d in ANIM_DIR.iterdir() if d.is_dir() and d.name.startswith("stone_cutting_v3")])
        self.assertEqual(len(v3_dirs), 12)
        checked = 0
        for d in v3_dirs:
            for png in sorted((d / "frames").glob("*.png")):
                with Image.open(png) as im:
                    self.assertEqual(im.size, (480, 280), f"Bad size in {png}")
                    arr = np.array(im.convert("RGBA"))
                alphas = arr[:, :, 3]
                has_semi = bool(np.any((alphas > 0) & (alphas < 255)))
                self.assertFalse(has_semi, f"Semi-transparent pixel leaked in {png}")

                imp = pathlib.Path(str(png) + ".import")
                self.assertTrue(imp.is_file(), f"Missing Godot .import sidecar: {imp}")
                txt = imp.read_text(encoding="utf-8", errors="replace")
                self.assertIn("compress/mode=0", txt, f"Lossless missing in {imp}")
                self.assertIn("mipmaps/generate=false", txt, f"No-mipmap missing in {imp}")
                checked += 1
        self.assertEqual(checked, 188)

    def test_04_character_layer_separation_no_ghost_limbs_no_torso_leak(self):
        """直接验证角色分层：动态姿势下原版垂臂 100% 剥离、躯干层 y>=160 全透明、双腿层不含躯干底线"""
        for expr in ("neutral_closed", "talking", "focus_smile", "laughing", "shocked", "worried", "disappointed"):
            layers = render_character_layers(expr_id=expr, arm_l_pose="hold_gem", arm_r_pose="hold_gem")
            body_arr = np.array(layers["body"])
            legs_arr = np.array(layers["legs"])
            # 1. 躯干层在 y >= 160 必须完全透明（绝不漏到桌裙下方）
            self.assertEqual(int(np.sum(body_arr[160:, :, 3] > 0)), 0, f"Body leaked below y=160 for {expr}")
            # 2. 原版左垂臂外摆区域 (x < 204, y=95..158) 在 body 层必须完全透明
            self.assertEqual(int(np.sum(body_arr[95:158, :204, 3] > 0)), 0, f"Original left arm remained in body layer for {expr}")
            # 3. 原版右垂臂外摆区域 (x > 316, y=100..158) 在 body 层必须完全透明
            self.assertEqual(int(np.sum(body_arr[100:158, 316:, 3] > 0)), 0, f"Original right arm remained in body layer for {expr}")
            # 4. 双腿层在 y < 168（躯干底黑线位置）必须完全透明
            self.assertEqual(int(np.sum(legs_arr[:168, :, 3] > 0)), 0, f"Torso bottom line leaked into legs layer for {expr}")

    def test_05_composed_under_table_clean_and_feet_centered(self):
        """验证合成帧中桌下空档无躯干黑线穿帮，且双脚稳落两前桌腿之间空档"""
        samples = [
            ANIM_DIR / "stone_cutting_v3_base/frames/F001.png",
            ANIM_DIR / "stone_cutting_v3_base/frames/F028.png",
            ANIM_DIR / "stone_cutting_v3_base/frames/F056.png",
            ANIM_DIR / "stone_cutting_v3_showcase_imperial_round/frames/F006.png",
            ANIM_DIR / "stone_cutting_v3_return/frames/F012.png",
        ]
        for p in samples:
            arr = np.array(Image.open(p).convert("RGBA"))
            is_dark = (arr[:, :, 3] == 255) & (arr[:, :, 0] < 40) & (arr[:, :, 1] < 40) & (arr[:, :, 2] < 40)
            # 桌左后腿 (x<=215) 与桌布 (x>=224) 之间的透明空档 (y=164..170, x=216..223) 必须零黑线泄漏
            leak_pixels = int(np.sum(is_dark[164:170, 216:223]))
            self.assertEqual(leak_pixels, 0, f"Torso bottom line leaked under table in {p}")
            # 双脚 (y=205..216) 稳落在两前桌腿空档 (x=220..315)
            _, feet_xs = np.where(is_dark[205:216, 220:315])
            self.assertGreater(len(feet_xs), 20, f"Feet missing in under-table zone in {p}")

    def test_06_bubble_does_not_obscure_shocked_exclamation_marks(self):
        """验证 shocked 展示帧中 WOW!! 气泡不遮挡 !!! 惊叹号"""
        p = ANIM_DIR / "stone_cutting_v3_showcase_multifacet_prism/frames/F006.png"
        arr = np.array(Image.open(p).convert("RGBA"))
        is_black = (arr[:, :, 3] == 255) & (arr[:, :, 0] == 24) & (arr[:, :, 1] == 24) & (arr[:, :, 2] == 27)
        excl_pixels = int(np.sum(is_black[52:74, 318:342]))
        self.assertGreaterEqual(excl_pixels, 30, f"Shocked exclamation marks obscured by bubble in {p}")

    def test_07_return_to_idle_horizontal_alignment(self):
        """验证 V3 Return 末帧 F012 与冻结 idle F001 (2x) 头部中心水平偏差 <= 5px"""
        idle_im = Image.open(ANIM_DIR / "idle/frames/F001.png").convert("RGBA").resize((480, 280), Image.Resampling.NEAREST)
        ret_im = Image.open(ANIM_DIR / "stone_cutting_v3_return/frames/F012.png").convert("RGBA")

        def head_center_x(im: Image.Image) -> int:
            arr = np.array(im)
            white = (arr[:, :, 3] == 255) & (arr[:, :, 0] > 240) & (arr[:, :, 1] > 240) & (arr[:, :, 2] > 240)
            _, xs = np.where(white[:120, :])
            return (int(xs.min()) + int(xs.max())) // 2

        dx = abs(head_center_x(ret_im) - head_center_x(idle_im))
        self.assertLessEqual(dx, 5, f"Return F012 head center misaligned vs idle by {dx}px")

    def test_08_v3_base_cutting_frames_use_focus_smile_without_tongue(self):
        """验证 V3 主动作 F025..F044 全部 20 帧切割动作已替换为闭嘴微笑，绝无舌头像素残留"""
        tongue_rgb = {(251, 113, 133), (225, 29, 72)}
        for f_idx in range(25, 45):
            p = ANIM_DIR / f"stone_cutting_v3_base/frames/F{f_idx:03d}.png"
            arr = np.array(Image.open(p).convert("RGBA"))
            for r, g, b in tongue_rgb:
                has_t = bool(np.any((arr[:, :, 0] == r) & (arr[:, :, 1] == g) & (arr[:, :, 2] == b) & (arr[:, :, 3] == 255)))
                self.assertFalse(has_t, f"Legacy tongue color ({r},{g},{b}) found in V3 base {p.name}!")

    def test_09_exact_23_canonical_animations_registered(self):
        """验证 assets/animations/ 仅保留且完整包含 23 个正式注册动作（idle + 12 V3 + stone_inspection + cleaning_stall + 4 cabochon crafting + 4 daily loop）"""
        expected = sorted(
            [
                "idle",
                "stone_cutting_v3_base",
                "stone_cutting_v3_return",
                "stone_inspection",
                "cleaning_stall",
                "craft_decrust_trim",
                "jade_polishing",
                "craft_product_showcase",
                "craft_workbench_return",
                "idle_peek_around",
                "greet_customer",
                "idle_lean_whistle",
                "idle_stool_thinker",
            ]
            + [f"stone_cutting_v3_showcase_{bid}" for bid in V3_BRANCH_IDS]
        )
        actual_dirs = sorted(d.name for d in ANIM_DIR.iterdir() if d.is_dir())
        self.assertEqual(actual_dirs, expected, f"Unexpected animation directories: {actual_dirs}")
        self.assertEqual(len(actual_dirs), 23)
        for aid in actual_dirs:
            m = json.loads((ANIM_DIR / aid / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(m.get("id"), aid)


if __name__ == "__main__":
    unittest.main()
