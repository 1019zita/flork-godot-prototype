# -*- coding: utf-8 -*-
"""
tests/test_idle_refresh.py
针对新版权威画风 480x280 `idle` 共用动画的接入、完整性和衔接行为测试：
1. 唯一 `idle` manifest 契约（480x280 / logical 480x280 / loop / 有效帧路径与正时长）与无损 `.import` 校验
2. 全帧 480x280 硬 Alpha {0, 255}、静态场景与双脚 0 像素漂移、桌下无躯干黑线泄漏、循环首尾 F001 == F012
3. 与已验收动作的端点衔接：idle F001 与 stone_cutting_v3_return F012 逐字节一致；与 stone_inspection F001/F073 仅桌面单石区域不同（角色与场景 0 偏移）
4. 隔离临时目录重生成可重复性测试（不覆写正式目录资产）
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
IDLE_DIR = ANIM_DIR / "idle"

sys.path.insert(0, str(ROOT / "tools" / "animation"))
import export_transition_previews as preview_exp  # noqa: E402
import generate_idle as idle_gen  # noqa: E402


class TestCanonicalIdleRefresh(unittest.TestCase):
    def test_01_single_canonical_idle_manifest_and_imports(self) -> None:
        """验证仅存在一个注册为 id='idle' 的目录，清单为 480x280 loop 且每帧具备无损无 Mipmap .import"""
        idle_dirs = []
        for d in sorted(ANIM_DIR.iterdir()):
            mpath = d / "manifest.json"
            if d.is_dir() and mpath.is_file():
                data = json.loads(mpath.read_text(encoding="utf-8"))
                if data.get("id") == "idle":
                    idle_dirs.append(d.name)
        self.assertEqual(idle_dirs, ["idle"], f"Expected exactly one registered idle animation, got {idle_dirs}")

        manifest = json.loads((IDLE_DIR / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["id"], "idle")
        self.assertEqual(manifest["playback_mode"], "loop")
        self.assertEqual(manifest["canvas_size"], [480, 280])
        self.assertEqual(manifest["logical_size"], [480, 280])
        self.assertEqual(manifest["anchor"], "bottom_center")
        self.assertEqual(manifest["on_complete"], "")

        frames = manifest.get("frames", [])
        self.assertEqual(len(frames), 12)
        total_ms = 0
        for idx, fr in enumerate(frames, start=1):
            self.assertEqual(fr["file"], f"frames/F{idx:03d}.png")
            self.assertGreater(int(fr["duration_ms"]), 0)
            total_ms += int(fr["duration_ms"])
            fpath = IDLE_DIR / fr["file"]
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
        self.assertEqual(total_ms, 4400)

    def test_02_loop_seam_static_scene_and_endpoint_handoffs(self) -> None:
        """验证首尾无缝、静态场景与双脚 0 漂移，以及与切石 V3 Return / 鉴石端点的像素对齐"""
        f01_bytes = (IDLE_DIR / "frames/F001.png").read_bytes()
        f12_bytes = (IDLE_DIR / "frames/F012.png").read_bytes()
        self.assertEqual(f01_bytes, f12_bytes, "Idle loop seam F001 != F012")

        # 与切石 V3 收尾 F012 逐字节一致
        v3_ret_f12 = (ANIM_DIR / "stone_cutting_v3_return/frames/F012.png").read_bytes()
        self.assertEqual(f01_bytes, v3_ret_f12, "Idle F001 must match stone_cutting_v3_return F012 byte-for-byte")

        # 全部 12 帧在桌下区域（双脚与桌腿）、左侧立牌、右侧矮凳完全静止（0 像素漂移）
        ref = np.array(Image.open(IDLE_DIR / "frames/F001.png").convert("RGBA"))
        for i in range(2, 13):
            cur = np.array(Image.open(IDLE_DIR / f"frames/F{i:03d}.png").convert("RGBA"))
            # 左侧立牌 x < 140、右侧矮凳 x > 378、桌下双脚区域 y >= 162 必须 0 差异
            self.assertTrue(np.array_equal(ref[:, :140], cur[:, :140]), f"Sign drifted in F{i:03d}")
            self.assertTrue(np.array_equal(ref[:, 378:], cur[:, 378:]), f"Stool drifted in F{i:03d}")
            self.assertTrue(np.array_equal(ref[162:, :], cur[162:, :]), f"Table skirt / feet drifted in F{i:03d}")

        # 与鉴石 F001 / F073 仅桌面原石区域有差异，角色/桌椅/立牌 0 偏移
        for insp_name in ("F001.png", "F073.png"):
            insp = np.array(Image.open(ANIM_DIR / "stone_inspection/frames" / insp_name).convert("RGBA"))
            diff = np.any(ref != insp, axis=2)
            ys, xs = np.where(diff)
            self.assertGreater(len(xs), 0)
            self.assertGreaterEqual(int(xs.min()), 218)
            self.assertLessEqual(int(xs.max()), 268)
            self.assertGreaterEqual(int(ys.min()), 110)
            self.assertLessEqual(int(ys.max()), 154)

    def test_03_isolated_regeneration_matches_production_bytes(self) -> None:
        """在隔离临时目录重跑生成器，验证 12 帧与 manifest 可复现且与正式资产逐字节一致"""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_out = pathlib.Path(tmp) / "idle"
            meta = idle_gen.generate_idle(tmp_out, preview_dir=None, write_previews=False)
            self.assertTrue(all(c["status"] == "PASS" for c in meta["checks"]))
            for i in range(1, 13):
                rel = f"frames/F{i:03d}.png"
                h_prod = hashlib.sha256((IDLE_DIR / rel).read_bytes()).hexdigest()
                h_tmp = hashlib.sha256((tmp_out / rel).read_bytes()).hexdigest()
                self.assertEqual(h_prod, h_tmp, f"Non-deterministic regeneration for {rel}")
            self.assertEqual(
                (IDLE_DIR / "manifest.json").read_text(encoding="utf-8"),
                (tmp_out / "manifest.json").read_text(encoding="utf-8"),
            )

    def test_04_transition_preview_exporter_full_sequence_and_timing(self) -> None:
        """验证衔接预览导出脚本按 manifest 完整帧序输出（不跳段）且累计量化误差 <= 10ms"""
        with tempfile.TemporaryDirectory() as tmp:
            summary = preview_exp.export_all_transition_previews(out_dir=pathlib.Path(tmp))
            v3 = summary["idle_to_v3"]
            insp = summary["idle_to_inspection"]

            self.assertEqual(v3["source_frame_count"], 12 + 56 + 12 + 12)
            self.assertEqual(v3["manifest_total_ms"], 4400 + 8400 + 2510 + 2160)
            self.assertLessEqual(abs(v3["timing_drift_ms"]), 10)

            self.assertEqual(insp["source_frame_count"], 12 + 73)
            self.assertEqual(insp["manifest_total_ms"], 4400 + 12191)
            self.assertLessEqual(abs(insp["timing_drift_ms"]), 10)

            # 验证仓库内提交的两份衔接 GIF 可正常解码且总帧数、总时长与导出器一致
            for key, fname in (
                ("idle_to_v3", "idle_to_v3_transition_demo.gif"),
                ("idle_to_inspection", "idle_to_inspection_transition_demo.gif"),
            ):
                gif_path = ROOT / "docs" / "animations" / "previews" / fname
                self.assertTrue(gif_path.is_file(), f"Missing transition preview GIF: {gif_path}")
                with Image.open(gif_path) as im:
                    durations = []
                    for i in range(im.n_frames):
                        im.seek(i)
                        durations.append(int(im.info.get("duration", 0)))
                    self.assertEqual(im.n_frames, summary[key]["coalesced_frame_count"])
                    self.assertEqual(sum(durations), summary[key]["gif_total_ms"])


if __name__ == "__main__":
    unittest.main()
