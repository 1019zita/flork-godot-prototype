# -*- coding: utf-8 -*-
"""
tests/test_cleaning_stall.py
针对 Phase J2-B 正式动作 `cleaning_stall`（戴手套清扫废石与碎渣）的自动化 QA 测试套件：
1. manifest.json 契约、38 帧 480x280 硬 Alpha {0, 255} PNG 与 Godot .import 无损校验，以及 layers/ 零 .import 污染
2. 静态场景与双脚 0 像素漂移、躯干层 y>=160 零泄漏、全帧无翡翠绿星芒像素泄漏
3. 手套与废石生命周期连续性（无桌面静置手套、无 cleared 后残渣残留、F038 == idle/F001 逐字节一致）
4. 隔离临时目录重生成确定性校验（与正式资产 100% 逐字节一致）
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
CLEAN_DIR = ANIM_DIR / "cleaning_stall"

sys.path.insert(0, str(ROOT / "tools" / "animation"))
import generate_cleaning_stall as clean_gen  # noqa: E402


class TestCleaningStallAnimation(unittest.TestCase):
    def test_01_manifest_and_godot_imports(self) -> None:
        """验证 manifest 契约、38 帧 480x280 硬 Alpha 与 Godot .import 无损配置及 layers 零 .import"""
        mpath = CLEAN_DIR / "manifest.json"
        self.assertTrue(mpath.is_file(), f"Missing manifest: {mpath}")
        manifest = json.loads(mpath.read_text(encoding="utf-8"))

        self.assertEqual(manifest.get("schema_version"), "1.0")
        self.assertEqual(manifest.get("id"), "cleaning_stall")
        self.assertEqual(manifest.get("playback_mode"), "one_shot")
        self.assertEqual(manifest.get("on_complete"), "idle")
        self.assertEqual(manifest.get("canvas_size"), [480, 280])
        self.assertEqual(manifest.get("logical_size"), [480, 280])
        self.assertEqual(manifest.get("anchor"), "bottom_center")

        trigger = manifest.get("trigger", {})
        self.assertEqual(trigger.get("type"), "manual")
        self.assertEqual(trigger.get("hotkey"), "X")
        self.assertIs(trigger.get("ui_visible"), True)

        frames = manifest.get("frames", [])
        self.assertEqual(len(frames), 38)
        for idx, fr in enumerate(frames, start=1):
            self.assertEqual(fr.get("file"), f"frames/F{idx:03d}.png")
            self.assertGreater(int(fr.get("duration_ms", 0)), 0)
            fpath = CLEAN_DIR / fr["file"]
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

        layers_dir = CLEAN_DIR / "layers"
        self.assertTrue((layers_dir / ".gdignore").is_file(), "Missing .gdignore in cleaning_stall/layers")
        self.assertEqual(list(layers_dir.rglob("*.import")), [], "Unexpected .import files inside layers/")

    def test_02_scene_stability_and_no_jade_sparkle(self) -> None:
        """验证全 38 帧立牌/矮凳/桌下双脚 0 漂移、躯干层 y>=160 零泄漏、全帧无翡翠绿星芒"""
        ref = np.array(Image.open(ANIM_DIR / "idle/frames/F001.png").convert("RGBA"))
        for i in range(1, 39):
            fid = f"F{i:03d}"
            cur = np.array(Image.open(CLEAN_DIR / f"frames/{fid}.png").convert("RGBA"))
            self.assertTrue(np.array_equal(ref[:, :140], cur[:, :140]), f"Sign drifted in {fid}")
            self.assertTrue(np.array_equal(ref[:, 378:], cur[:, 378:]), f"Stool drifted in {fid}")
            self.assertTrue(np.array_equal(ref[162:, :], cur[162:, :]), f"Table skirt / feet drifted in {fid}")

            # 严禁翡翠绿星芒 (16, 185, 129) 出现
            is_jade = (cur[:, :, 3] == 255) & (cur[:, :, 0] == 16) & (cur[:, :, 1] == 185) & (cur[:, :, 2] == 129)
            self.assertEqual(int(is_jade.sum()), 0, f"Jade sparkle leaked in {fid}")

            # 分层校验：躯干层 y>=160 全透明
            body_layer = np.array(Image.open(CLEAN_DIR / f"layers/{fid}/body.png").convert("RGBA"))
            self.assertEqual(int((body_layer[160:, :, 3] > 0).sum()), 0, f"Torso leaked below y=160 in {fid}")

    def test_03_glove_and_waste_lifecycle_continuity(self) -> None:
        """验证手套与废石生命周期连续性、cleared 后桌面零残渣及 F038 == idle/F001"""
        meta = json.loads((CLEAN_DIR / "cleaning_stall_metadata.json").read_text(encoding="utf-8"))
        frames_meta = meta.get("frames", [])
        self.assertEqual(len(frames_meta), 38)

        valid_glove = {
            ("stowed", "stowed"),
            ("stowed", "drawing"),
            ("drawing", "drawing"),
            ("drawing", "held"),
            ("drawing", "stowed"),
            ("held", "held"),
            ("held", "drawing"),
        }
        valid_waste = {
            ("on_table", "on_table"),
            ("on_table", "sweeping"),
            ("sweeping", "sweeping"),
            ("sweeping", "lifting"),
            ("lifting", "lifting"),
            ("lifting", "dumping_rear"),
            ("dumping_rear", "dumping_rear"),
            ("dumping_rear", "cleared"),
            ("cleared", "cleared"),
        }

        self.assertEqual(frames_meta[0]["glove_state"], "stowed")
        self.assertEqual(frames_meta[-1]["glove_state"], "stowed")
        self.assertEqual(frames_meta[0]["waste_state"], "on_table")
        self.assertEqual(frames_meta[-1]["waste_state"], "cleared")

        for i, fm in enumerate(frames_meta):
            self.assertNotEqual(fm.get("glove_layer"), "table", f"Glove on tabletop in {fm['fid']}")
            if i > 0:
                prev = frames_meta[i - 1]
                self.assertIn((prev["glove_state"], fm["glove_state"]), valid_glove)
                self.assertIn((prev["waste_state"], fm["waste_state"]), valid_waste)
            if fm["waste_state"] == "cleared":
                tp = np.array(Image.open(CLEAN_DIR / f"layers/{fm['fid']}/table_props.png").convert("RGBA"))
                self.assertEqual(int((tp[:, :, 3] > 0).sum()), 0, f"Leftover table_props after clear in {fm['fid']}")

        idle_f01_sha = hashlib.sha256((ANIM_DIR / "idle/frames/F001.png").read_bytes()).hexdigest()
        end_sha = hashlib.sha256((CLEAN_DIR / "frames/F038.png").read_bytes()).hexdigest()
        self.assertEqual(end_sha, idle_f01_sha, "cleaning_stall F038 must match idle F001 byte-for-byte")

    def test_04_deterministic_isolated_regeneration(self) -> None:
        """在隔离临时目录重跑生成器，验证与正式资产 100% 逐字节一致"""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_out = pathlib.Path(tmp) / "cleaning_stall"
            meta = clean_gen.generate_cleaning_stall(tmp_out, preview_dir=None, write_previews=False)
            self.assertTrue(all(c["status"] == "PASS" for c in meta["checks"]), f"Checks failed: {meta['checks']}")
            for i in range(1, 39):
                rel = f"frames/F{i:03d}.png"
                self.assertEqual(
                    hashlib.sha256((CLEAN_DIR / rel).read_bytes()).hexdigest(),
                    hashlib.sha256((tmp_out / rel).read_bytes()).hexdigest(),
                    f"Non-deterministic regeneration for {rel}",
                )
            self.assertEqual(
                (CLEAN_DIR / "manifest.json").read_text(encoding="utf-8"),
                (tmp_out / "manifest.json").read_text(encoding="utf-8"),
            )


if __name__ == "__main__":
    unittest.main()
