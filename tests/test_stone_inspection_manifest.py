# -*- coding: utf-8 -*-
"""
tests/test_stone_inspection_manifest.py
针对 stone_inspection 正式动画 manifest.json 与 AnimationRegistry 真实接口契约的定向测试：
1. 生成清单包含且仅包含 73 个按序帧条目（frames/F001.png .. frames/F073.png），与实际生产帧一致
2. 每帧路径可解析、文件存在、尺寸与 canvas_size 一致，且 duration_ms 为有效正数
3. 总时长等于所有帧 duration_ms 求和，且与 j3a_production.json 一致
4. 保持 one_shot、on_complete="idle"、base_fps=6、手动快捷键 "i" 及动态 UI 入口声明
5. 负面用例：缺失 frames、空 frames、缺少 file、无效 duration_ms（0 / 负数 / 字符串 / 布尔 / None）、缺失文件或越界路径均能被校验识别并拒绝
"""

import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
ANIM_DIR = ROOT / "assets" / "animations" / "stone_inspection"
MANIFEST_PATH = ANIM_DIR / "manifest.json"
PROD_META_PATH = ANIM_DIR / "j3a_production.json"

sys.path.insert(0, str(ROOT / "tools" / "animation"))
import generate_stone_inspection_j3a_production as gen  # noqa: E402


class TestStoneInspectionManifest(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(MANIFEST_PATH.is_file(), f"Missing manifest: {MANIFEST_PATH}")
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_01_manifest_top_level_contract(self) -> None:
        """验证顶层元数据、playback_mode、on_complete、base_fps 与手动入口声明"""
        self.assertEqual(self.manifest.get("schema_version"), "1.0")
        self.assertEqual(self.manifest.get("id"), "stone_inspection")
        self.assertEqual(self.manifest.get("playback_mode"), "one_shot")
        self.assertEqual(self.manifest.get("on_complete"), "idle")
        self.assertEqual(self.manifest.get("base_fps"), 6)
        self.assertEqual(self.manifest.get("canvas_size"), [480, 280])
        self.assertEqual(self.manifest.get("logical_size"), [480, 280])
        self.assertEqual(self.manifest.get("anchor"), "bottom_center")
        trigger = self.manifest.get("trigger", {})
        self.assertEqual(trigger.get("type"), "manual")
        self.assertEqual(trigger.get("hotkey"), "i")
        self.assertIs(trigger.get("ui_visible"), True)

    def test_02_manifest_73_ordered_frames_and_duration_sum(self) -> None:
        """验证 manifest 有且仅有 73 个按序帧条目、文件均存在且总时长与实际条目求和一致"""
        frames = self.manifest.get("frames")
        self.assertIsInstance(frames, list)
        self.assertEqual(len(frames), 73)

        expected_files = [f"frames/F{i:03d}.png" for i in range(1, 74)]
        actual_files = [fr.get("file") for fr in frames]
        self.assertEqual(actual_files, expected_files)

        disk_frames = sorted(p.name for p in (ANIM_DIR / "frames").glob("*.png"))
        self.assertEqual(disk_frames, [f"F{i:03d}.png" for i in range(1, 74)])

        ok, errors, total_ms = gen.validate_manifest_for_registry(
            self.manifest, ANIM_DIR, expected_files=expected_files
        )
        self.assertTrue(ok, f"Registry manifest validation failed: {errors}")
        self.assertEqual(errors, [])

        manual_sum = sum(int(round(float(fr["duration_ms"]))) for fr in frames)
        self.assertEqual(total_ms, manual_sum)
        self.assertEqual(total_ms, 73 * gen.BASE_MS)

        prod_meta = json.loads(PROD_META_PATH.read_text(encoding="utf-8"))
        self.assertEqual(prod_meta.get("frame_count"), 73)
        self.assertEqual(prod_meta.get("total_duration_ms"), total_ms)

    def test_03_validator_rejects_missing_or_empty_frames(self) -> None:
        """验证校验器能够识别缺失或空的 frames 数组"""
        no_frames = {k: v for k, v in self.manifest.items() if k != "frames"}
        ok, errs, _ = gen.validate_manifest_for_registry(no_frames, ANIM_DIR)
        self.assertFalse(ok)
        self.assertTrue(errs)

        empty_frames = {**self.manifest, "frames": []}
        ok, errs, _ = gen.validate_manifest_for_registry(empty_frames, ANIM_DIR)
        self.assertFalse(ok)
        self.assertTrue(errs)

    def test_04_validator_rejects_missing_or_invalid_file(self) -> None:
        """验证校验器能够识别缺少 file、空 file、文件不存在及路径越界"""
        bad_entries = [
            {"duration_ms": 167},
            {"file": "", "duration_ms": 167},
            {"file": "frames/F999.png", "duration_ms": 167},
            {"file": "../../../outside.png", "duration_ms": 167},
            {"file": "/abs/F001.png", "duration_ms": 167},
        ]
        for entry in bad_entries:
            bad_m = {**self.manifest, "frames": [entry]}
            ok, errs, _ = gen.validate_manifest_for_registry(bad_m, ANIM_DIR)
            self.assertFalse(ok, f"Should have rejected bad frame entry: {entry}")
            self.assertTrue(errs)

    def test_05_validator_rejects_invalid_duration_ms(self) -> None:
        """验证校验器能够识别缺失、零、负数、非数值及布尔类型的 duration_ms"""
        bad_durations = [None, 0, -1, -167.5, "167", True, False]
        for bad_dur in bad_durations:
            entry = {"file": "frames/F001.png"}
            if bad_dur is not None:
                entry["duration_ms"] = bad_dur
            bad_m = {**self.manifest, "frames": [entry]}
            ok, errs, _ = gen.validate_manifest_for_registry(bad_m, ANIM_DIR)
            self.assertFalse(ok, f"Should have rejected invalid duration_ms={bad_dur!r}")
            self.assertTrue(errs)

    def test_06_decoupled_from_retired_prototypes(self) -> None:
        """验证鉴石 manifest 已清理废弃原型溯源字段，且气泡已迁入正式路径"""
        self.assertNotIn("j3a_prototype_ref", self.manifest)
        bubble_path = ROOT / "assets" / "dialogue_bubbles" / "bubble_preliminary_look.png"
        self.assertTrue(bubble_path.is_file(), f"Missing formal bubble asset: {bubble_path}")
        self.assertEqual(gen.kp.BUBBLE_PRELIMINARY, "assets/dialogue_bubbles/bubble_preliminary_look.png")


if __name__ == "__main__":
    unittest.main()
