# -*- coding: utf-8 -*-
"""
tests/test_crafting_orchestrator.py
Phase J3 玉石加工数据目录与 Godot 无头运行时自动化测试包装器（TC-01 ~ TC-18）：
1. 校验 `data/jade_crafting/*.json` Schema、10 分支映射完备性、静态 PNG 硬 Alpha 完整性与工序目录存在性
2. 调用 Godot 4.7.2 无头运行 `tests/gdunit_crafting_suite.gd`，验证 TC-01 ~ TC-18 全绿通过
"""

import json
import pathlib
import subprocess
import unittest
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "jade_crafting"
ANIM_DIR = ROOT / "assets" / "animations"
GODOT_CONSOLE = pathlib.Path(r"C:\Tools\Godot\Godot_v4.7.2-stable_win64_console.exe")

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


class TestCraftingOrchestrator(unittest.TestCase):
    def test_01_jade_crafting_json_catalogs_schema_and_assets(self) -> None:
        """校验三份静态目录 JSON 结构、10 个 V3 分支映射及引用资产硬 Alpha"""
        mat_cat = json.loads((DATA_DIR / "material_catalog.json").read_text(encoding="utf-8"))
        rcp_cat = json.loads((DATA_DIR / "recipe_catalog.json").read_text(encoding="utf-8"))
        bind_cat = json.loads((DATA_DIR / "animation_bindings.json").read_text(encoding="utf-8"))

        rmap = mat_cat["result_to_material_map"]
        self.assertEqual(sorted(rmap.keys()), sorted(V3_BRANCH_IDS))

        mats = {m["material_id"]: m for m in mat_cat["materials"]}
        for rid, entry in rmap.items():
            self.assertIs(type(entry["quantity"]), int, f"Non-int quantity for {rid}")
            self.assertGreaterEqual(entry["quantity"], 1)
            pmid = entry["primary_material_id"]
            self.assertIn(pmid, mats)
            self.assertEqual(mats[pmid]["status"], "ACTIVE")
            for bp in entry["auto_byproducts"]:
                self.assertIs(type(bp["quantity"]), int)
                self.assertGreaterEqual(bp["quantity"], 1)
                self.assertIn(bp["material_id"], mats)
                self.assertEqual(mats[bp["material_id"]]["status"], "ACTIVE")

        for mid, m in mats.items():
            apath = m["asset_path"]
            self.assertTrue(apath.startswith("res://"))
            disk_path = ROOT / apath.replace("res://", "")
            self.assertTrue(disk_path.is_file(), f"Missing asset for {mid}: {disk_path}")
            with Image.open(disk_path) as im:
                alphas = np.array(im.convert("RGBA"))[:, :, 3]
                self.assertFalse(bool(np.any((alphas > 0) & (alphas < 255))), f"Semi-alpha in {disk_path}")

        bindings = {b["stage_id"]: b["animation_id"] for b in bind_cat["stage_bindings"]}
        active_rcps = [r for r in rcp_cat["recipes"] if r.get("status") == "ACTIVE"]
        self.assertGreaterEqual(len(active_rcps), 5)
        for r in active_rcps:
            stages = r["processing_stages"]
            self.assertTrue(stages)
            for st_id in stages:
                self.assertIn(st_id, bindings)
                aid = bindings[st_id]
                self.assertTrue((ANIM_DIR / aid / "manifest.json").is_file(), f"Missing animation {aid}")

    def test_02_godot_headless_tc01_to_tc18_suite(self) -> None:
        """在 Godot 4.7.2 无头运行时执行 TC-01 ~ TC-18 全套测试"""
        self.assertTrue(GODOT_CONSOLE.is_file(), f"Missing Godot console binary: {GODOT_CONSOLE}")
        proc = subprocess.run(
            [str(GODOT_CONSOLE), "--headless", "--path", str(ROOT), "--script", "res://tests/gdunit_crafting_suite.gd"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        combined = proc.stdout + "\n" + proc.stderr
        self.assertEqual(proc.returncode, 0, f"Godot suite failed (rc={proc.returncode}):\n{combined}")
        self.assertIn("[CRAFTING_SUITE] ALL 18 TESTS PASSED", combined, combined)


if __name__ == "__main__":
    unittest.main()
