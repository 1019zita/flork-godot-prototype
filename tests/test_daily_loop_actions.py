# -*- coding: utf-8 -*-
"""
tests/test_daily_loop_actions.py
针对 Phase J5A 日常循环主动作组的自动化 QA 测试套件：
  - idle_peek_around (36 帧 -> idle, hotkey K)
  - greet_customer   (38 帧 -> idle, hotkey G)
后续动作 3/4 完成后直接在 EXPECTED_SPECS 中追加即可复用全部契约、空间与可复现性校验。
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
import generate_daily_loop_actions as daily_gen  # noqa: E402


EXPECTED_SPECS = {
    "idle_peek_around": {
        "frames": 36,
        "min_total_ms": 4000,
        "hotkey": "K",
        "stool_static": True,
        # F001 仅微蹲 +2px 作为起身起步预备，差异像素占全画布比例极小（< 2.5%）
        "max_f01_diff_ratio": 0.025,
    },
    "greet_customer": {
        "frames": 38,
        "min_total_ms": 3800,
        "hotkey": "G",
        "stool_static": True,
        # F001 仅微蹲 +1px 作为伸手拿道具预备，差异像素占全画布比例极小（< 2.0%）
        "max_f01_diff_ratio": 0.020,
    },
    "idle_lean_whistle": {
        "frames": 77,
        "min_total_ms": 7500,
        "hotkey": "W",
        "stool_static": True,
        # F001 仅微抬右脚向左跨步 2px 起步，差异像素占全画布比例极小（< 2.5%）
        "max_f01_diff_ratio": 0.025,
    },
    "idle_stool_thinker": {
        "frames": 80,
        "min_total_ms": 8500,
        "hotkey": "S",
        "stool_static": False,
        # F001 仅向右微挪 2px + 微蹲 1px + 右看眼珠作为起步，差异像素极小（< 3.5%）
        "max_f01_diff_ratio": 0.035,
    },
}


class TestDailyLoopActions(unittest.TestCase):
    def test_01_manifests_frames_hard_alpha_and_godot_imports(self) -> None:
        """验证日常动作 manifest 契约、480x280 硬 Alpha、无损 .import 及 layers 零 .import"""
        for aid, exp in EXPECTED_SPECS.items():
            adir = ANIM_DIR / aid
            mpath = adir / "manifest.json"
            self.assertTrue(mpath.is_file(), f"Missing manifest: {mpath}")
            m = json.loads(mpath.read_text(encoding="utf-8"))

            self.assertEqual(m.get("schema_version"), "1.0")
            self.assertEqual(m.get("id"), aid)
            self.assertEqual(m.get("playback_mode"), "one_shot")
            self.assertEqual(m.get("on_complete"), "idle")
            self.assertEqual(m.get("canvas_size"), [480, 280])
            self.assertEqual(m.get("logical_size"), [480, 280])
            self.assertEqual(m.get("anchor"), "bottom_center")

            trig = m.get("trigger", {})
            self.assertEqual(trig.get("type"), "manual")
            self.assertIs(trig.get("ui_visible"), True)
            self.assertEqual(trig.get("hotkey"), exp["hotkey"])

            frames = m.get("frames", [])
            self.assertEqual(len(frames), exp["frames"], f"Frame count mismatch in {aid}")
            total_ms = sum(int(fr.get("duration_ms", 0)) for fr in frames)
            self.assertGreaterEqual(total_ms, exp["min_total_ms"])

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

    def test_02_scene_stability_bounds_and_idle_endpoints(self) -> None:
        """验证首尾与 idle F001 衔接、静态桌凳无漂移、躯干 y>=160 零泄漏、角色不越画布边界"""
        idle_f01_path = ANIM_DIR / "idle/frames/F001.png"
        idle_f01_bytes = idle_f01_path.read_bytes()
        idle_arr = np.array(Image.open(idle_f01_path).convert("RGBA"))
        idle_table = np.array(Image.open(ANIM_DIR / "idle/layers/F001/scene_table.png").convert("RGBA"))
        idle_stool = np.array(Image.open(ANIM_DIR / "idle/layers/F001/stool.png").convert("RGBA"))

        for aid, exp in EXPECTED_SPECS.items():
            adir = ANIM_DIR / aid
            meta = json.loads((adir / f"{aid}_metadata.json").read_text(encoding="utf-8"))
            frames_meta = meta.get("frames", [])
            self.assertEqual(len(frames_meta), exp["frames"])

            # 首帧 F001 与 idle/F001 差异极小（仅允许柔和起步预备）
            f01_arr = np.array(Image.open(adir / "frames/F001.png").convert("RGBA"))
            diff_ratio = float(np.any(f01_arr != idle_arr, axis=2).sum()) / float(480 * 280)
            self.assertLessEqual(
                diff_ratio,
                exp["max_f01_diff_ratio"],
                f"{aid}/F001 diverges too much from idle/F001 ({diff_ratio:.4f})",
            )

            # 末帧与 idle/F001 逐字节一致
            end_bytes = (adir / f"frames/F{exp['frames']:03d}.png").read_bytes()
            self.assertEqual(end_bytes, idle_f01_bytes, f"{aid} final frame must match idle F001 byte-for-byte")

            for idx, fm in enumerate(frames_meta, start=1):
                fid = f"F{idx:03d}"
                table_layer = np.array(Image.open(adir / f"layers/{fid}/scene_table.png").convert("RGBA"))
                self.assertTrue(np.array_equal(idle_table, table_layer), f"Table drifted in {aid}/{fid}")

                if exp["stool_static"]:
                    stool_layer = np.array(Image.open(adir / f"layers/{fid}/stool.png").convert("RGBA"))
                    self.assertTrue(np.array_equal(idle_stool, stool_layer), f"Stool drifted in {aid}/{fid}")

                if fm.get("plane", "behind") == "behind":
                    body_layer = np.array(Image.open(adir / f"layers/{fid}/body.png").convert("RGBA"))
                    self.assertEqual(int((body_layer[160:, 152:408, 3] > 0).sum()), 0, f"Torso leaked in {aid}/{fid}")
                    rear_layer = np.array(Image.open(adir / f"layers/{fid}/rear_props.png").convert("RGBA"))
                    self.assertEqual(int((rear_layer[160:, :, 3] > 0).sum()), 0, f"Rear props leaked in {aid}/{fid}")

                for lname in ("body", "legs", "arms_fg"):
                    la = np.array(Image.open(adir / f"layers/{fid}/{lname}.png").convert("RGBA"))[:, :, 3] > 0
                    self.assertFalse(
                        bool(la[0, :].any() or la[-1, :].any() or la[:, 0].any() or la[:, -1].any()),
                        f"Character layer {lname} touched canvas border in {aid}/{fid}",
                    )

    def test_03_action_specific_qa_gates(self) -> None:
        """运行各日常动作专属约束校验（探头不越桌腿、道具连续抽出与归位、无翡翠绿杂点）"""
        for aid, exp in EXPECTED_SPECS.items():
            cfg = daily_gen.ACTION_DEFS[aid]
            results = [cfg["composer"](s) for s in cfg["specs"]]
            manifest = json.loads((ANIM_DIR / aid / "manifest.json").read_text(encoding="utf-8"))
            checks = daily_gen.run_specific_checks(aid, results, ANIM_DIR / aid, manifest)
            for c in checks:
                self.assertEqual(c["status"], "PASS", f"{aid} check {c['check']} failed: {c['detail']}")

    def test_04_deterministic_isolated_regeneration(self) -> None:
        """在隔离临时目录重跑日常循环生成器，验证全部动作 100% 逐字节可复现"""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = pathlib.Path(tmp)
            daily_gen.generate_daily_actions(
                anim_root=tmp_root,
                preview_dir=None,
                only=list(EXPECTED_SPECS.keys()),
                write_previews=False,
            )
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
