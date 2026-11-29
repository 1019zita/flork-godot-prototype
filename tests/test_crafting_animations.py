# -*- coding: utf-8 -*-
"""
tests/test_crafting_animations.py
针对 Stage 2 帝王绿蛋面垂直切片 4 个新动作组的自动化 QA 测试套件：
  - craft_decrust_trim (30f -> idle)
  - jade_polishing (34f -> idle)
  - craft_product_showcase (18f -> craft_workbench_return, 含 overlay_gem 事件)
  - craft_workbench_return (12f -> idle)
"""

import hashlib
import json
import pathlib
import sys
import tempfile
import unittest
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ANIM_DIR = ROOT / "assets" / "animations"

sys.path.insert(0, str(ROOT / "tools" / "animation"))
import generate_crafting_cabochon_slice as craft_gen  # noqa: E402


EXPECTED_SPECS = {
    "craft_decrust_trim": {"frames": 30, "on_complete": "idle", "ui_visible": True, "hotkey": "D"},
    "jade_polishing": {"frames": 34, "on_complete": "idle", "ui_visible": True, "hotkey": "J"},
    "craft_product_showcase": {"frames": 18, "on_complete": "craft_workbench_return", "ui_visible": True, "hotkey": "V"},
    "craft_workbench_return": {"frames": 12, "on_complete": "idle", "ui_visible": False, "hotkey": ""},
}


class TestCraftingCabochonAnimations(unittest.TestCase):
    def test_01_manifests_frames_hard_alpha_and_godot_imports(self) -> None:
        """验证 4 个动作 manifest 契约、全帧 480x280 硬 Alpha、无损 .import 及 layers 零 .import"""
        for aid, exp in EXPECTED_SPECS.items():
            adir = ANIM_DIR / aid
            mpath = adir / "manifest.json"
            self.assertTrue(mpath.is_file(), f"Missing manifest: {mpath}")
            m = json.loads(mpath.read_text(encoding="utf-8"))

            self.assertEqual(m.get("id"), aid)
            self.assertEqual(m.get("playback_mode"), "one_shot")
            self.assertEqual(m.get("on_complete"), exp["on_complete"])
            self.assertEqual(m.get("canvas_size"), [480, 280])
            self.assertEqual(m.get("logical_size"), [480, 280])
            self.assertEqual(m.get("anchor"), "bottom_center")
            trig = m.get("trigger", {})
            self.assertIs(trig.get("ui_visible"), exp["ui_visible"])
            self.assertEqual(trig.get("hotkey"), exp["hotkey"])

            frames = m.get("frames", [])
            self.assertEqual(len(frames), exp["frames"], f"Frame count mismatch in {aid}")
            for idx, fr in enumerate(frames, start=1):
                self.assertEqual(fr.get("file"), f"frames/F{idx:03d}.png")
                self.assertGreater(int(fr.get("duration_ms", 0)), 0)
                fpath = adir / fr["file"]
                self.assertTrue(fpath.is_file(), f"Missing frame: {fpath}")
                with Image.open(fpath) as im:
                    self.assertEqual(im.size, (480, 280))
                    alphas = np.array(im.convert("RGBA"))[:, :, 3]
                    self.assertFalse(bool(np.any((alphas > 0) & (alphas < 255))), f"Semi-alpha in {fpath}")
                imp = pathlib.Path(str(fpath) + ".import")
                self.assertTrue(imp.is_file(), f"Missing Godot .import: {imp}")
                imp_txt = imp.read_text(encoding="utf-8", errors="replace")
                self.assertIn("compress/mode=0", imp_txt)
                self.assertIn("mipmaps/generate=false", imp_txt)

            layers_dir = adir / "layers"
            self.assertTrue((layers_dir / ".gdignore").is_file(), f"Missing .gdignore in {layers_dir}")
            self.assertEqual(list(layers_dir.rglob("*.import")), [], f"Unexpected .import in {layers_dir}")

    def test_02_scene_stability_and_idle_handoffs(self) -> None:
        """验证 4 动作静态场景/桌下双脚 0 漂移、躯干层 y>=160 零泄漏及回 idle 端点逐字节一致"""
        idle_f01_path = ANIM_DIR / "idle/frames/F001.png"
        idle_f01_bytes = idle_f01_path.read_bytes()
        ref = np.array(Image.open(idle_f01_path).convert("RGBA"))

        idle_legs = np.array(Image.open(ANIM_DIR / "idle/layers/F001/legs.png").convert("RGBA"))
        idle_stool = np.array(Image.open(ANIM_DIR / "idle/layers/F001/stool.png").convert("RGBA"))

        for aid, exp in EXPECTED_SPECS.items():
            adir = ANIM_DIR / aid
            for i in range(1, exp["frames"] + 1):
                fid = f"F{i:03d}"
                cur = np.array(Image.open(adir / f"frames/{fid}.png").convert("RGBA"))
                self.assertTrue(np.array_equal(ref[:, :140], cur[:, :140]), f"Sign drifted in {aid}/{fid}")

                stool_layer = np.array(Image.open(adir / f"layers/{fid}/stool.png").convert("RGBA"))
                self.assertTrue(np.array_equal(idle_stool, stool_layer), f"Stool layer drifted in {aid}/{fid}")
                legs_layer = np.array(Image.open(adir / f"layers/{fid}/legs.png").convert("RGBA"))
                self.assertTrue(np.array_equal(idle_legs, legs_layer), f"Feet/legs drifted in {aid}/{fid}")

                if not (aid == "jade_polishing" and fid == "F005"):
                    self.assertTrue(np.array_equal(ref[:, 378:], cur[:, 378:]), f"Stool drifted in {aid}/{fid}")
                    self.assertTrue(np.array_equal(ref[162:, :], cur[162:, :]), f"Table skirt / feet drifted in {aid}/{fid}")

                body_layer = np.array(Image.open(adir / f"layers/{fid}/body.png").convert("RGBA"))
                self.assertEqual(int((body_layer[160:, :, 3] > 0).sum()), 0, f"Torso leaked in {aid}/{fid}")
                rear_layer = np.array(Image.open(adir / f"layers/{fid}/rear_props.png").convert("RGBA"))
                self.assertEqual(int((rear_layer[160:, :, 3] > 0).sum()), 0, f"Rear props leaked in {aid}/{fid}")

            if exp["on_complete"] == "idle":
                end_bytes = (adir / f"frames/F{exp['frames']:03d}.png").read_bytes()
                self.assertEqual(end_bytes, idle_f01_bytes, f"{aid} final frame must match idle F001 byte-for-byte")

    def test_03_showcase_overlay_gem_events_valid(self) -> None:
        """验证 craft_product_showcase 的 overlay_gem 事件序列与坐标约束"""
        m = json.loads((ANIM_DIR / "craft_product_showcase/manifest.json").read_text(encoding="utf-8"))
        frames = m["frames"]
        visible_frames = 0
        for idx, fr in enumerate(frames, start=1):
            evs = [ev for ev in fr.get("events", []) if isinstance(ev, dict) and ev.get("type") == "overlay_gem"]
            self.assertEqual(len(evs), 1, f"Expected single overlay_gem event in F{idx:03d}")
            ev = evs[0]
            if idx <= 3:
                self.assertIs(ev.get("visible"), False)
            else:
                self.assertIs(ev.get("visible"), True)
                self.assertEqual(ev.get("x"), 250)
                self.assertTrue(100 <= int(ev.get("y", 0)) <= 140)
                visible_frames += 1
        self.assertEqual(visible_frames, 15)

        ret_m = json.loads((ANIM_DIR / "craft_workbench_return/manifest.json").read_text(encoding="utf-8"))
        ret_f1_evs = [ev for ev in ret_m["frames"][0].get("events", []) if ev.get("type") == "overlay_gem"]
        self.assertEqual(len(ret_f1_evs), 1)
        self.assertIs(ret_f1_evs[0].get("visible"), False)

    def test_04_deterministic_isolated_regeneration(self) -> None:
        """在隔离临时目录重跑 Stage 2 生成器，验证 4 个动作 100% 逐字节可复现"""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = pathlib.Path(tmp)
            craft_gen.generate_all(out_root=tmp_root, preview_dir=None, write_previews=False)
            for aid, exp in EXPECTED_SPECS.items():
                for i in range(1, exp["frames"] + 1):
                    rel = f"{aid}/frames/F{i:03d}.png"
                    self.assertEqual(
                        hashlib.sha256((ANIM_DIR / rel).read_bytes()).hexdigest(),
                        hashlib.sha256((tmp_root / rel).read_bytes()).hexdigest(),
                        f"Non-deterministic byte mismatch for {rel}",
                    )
                self.assertEqual(
                    (ANIM_DIR / aid / "manifest.json").read_text(encoding="utf-8"),
                    (tmp_root / aid / "manifest.json").read_text(encoding="utf-8"),
                )


if __name__ == "__main__":
    unittest.main()
