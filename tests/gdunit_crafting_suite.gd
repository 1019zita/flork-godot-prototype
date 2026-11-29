extends SceneTree
## Godot 4.7.2 无头运行时测试套件：完整覆盖 Phase J1 规范 TC-01 ~ TC-17 及端到端加工闭环 TC-18。

var _failures: Array[String] = []


func _assert(cond: bool, msg: String) -> void:
	if not cond:
		_failures.append(msg)
		push_error("[FAIL] " + msg)


func _new_harness() -> Dictionary:
	var scene: PackedScene = ResourceLoader.load("res://scenes/pet_scene.tscn")
	var ctrl: FlorkAnimationController = scene.instantiate()
	root.add_child(ctrl)
	var loader := CraftingCatalogLoader.new()
	loader.load_from_files()
	var st := CraftingState.new("")
	var orch := CraftingOrchestrator.new()
	orch.setup(ctrl, loader, st)
	return {"ctrl": ctrl, "loader": loader, "state": st, "orch": orch}


func _free_harness(h: Dictionary) -> void:
	var ctrl: FlorkAnimationController = h["ctrl"]
	if is_instance_valid(ctrl):
		root.remove_child(ctrl)
		ctrl.free()


func _simulate_anim_complete(ctrl: FlorkAnimationController) -> void:
	ctrl._on_sprite_animation_finished()


func _initialize() -> void:
	call_deferred("_run_all")


func _run_all() -> void:
	await process_frame
	_tc01_sampling_normal_random()
	_tc02_sampling_debug_eligible()
	_tc03_sampling_debug_ineligible()
	_tc04_to_06_primary_material_admission()
	_tc07_to_09_byproduct_and_quantity_strict_types()
	_tc10_to_11_static_asset_three_layer_integrity()
	_tc12_to_13_followup_and_manifest_conflict()
	_tc14_eligible_pool_empty()
	_tc15_transaction_start_failed()
	_tc16_transaction_preempted_during_playback()
	_tc17_legacy_standalone_v3_regression()
	_tc18_end_to_end_crafting_and_overlay_gem()

	if _failures.is_empty():
		print("[CRAFTING_SUITE] ALL 18 TESTS PASSED")
		quit(0)
	else:
		print("[CRAFTING_SUITE] FAILED (%d): %s" % [_failures.size(), str(_failures)])
		quit(1)


func _tc01_sampling_normal_random() -> void:
	var h := _new_harness()
	var ctrl: FlorkAnimationController = h["ctrl"]
	var st: CraftingState = h["state"]
	var orch: CraftingOrchestrator = h["orch"]
	ctrl.seed_showcase_v3_rng(20261129)
	ctrl.rng_sample_count = 0

	var res := orch.start_cutting_for_craft(CraftingCatalogLoader.MODE_DECOUPLED)
	_assert(res.get("ok", false), "TC-01 start_cutting_for_craft should succeed: " + str(res))
	_assert(ctrl.rng_sample_count == 1, "TC-01 RNG must be sampled exactly once")
	_assert(str(res.get("pipeline_next_animation")) == "stone_cutting_v3_return", "TC-01 pipeline_next mismatch")
	_assert(st.raw_stone_stock == 98, "TC-01 raw stone should be deducted after commit")

	var sampled_id := str(res["sampled_anim_id"])
	var rid := str(res["result_id"])
	_simulate_anim_complete(ctrl)  # finish base -> showcase
	_assert(ctrl.current_animation_id == sampled_id, "TC-01 must transition to sampled showcase")
	_simulate_anim_complete(ctrl)  # finish showcase -> return (settles inventory!)
	var expected_mat := str(h["loader"].result_to_material_map[rid]["primary_material_id"])
	_assert(st.get_count(expected_mat) == 1, "TC-01 settled primary material must match sampled result_id")
	_assert(ctrl.current_animation_id == "stone_cutting_v3_return", "TC-01 must transition to return")
	_simulate_anim_complete(ctrl)  # finish return -> idle
	_assert(ctrl.current_animation_id == "idle", "TC-01 must settle back to idle")
	_free_harness(h)


func _tc02_sampling_debug_eligible() -> void:
	var h := _new_harness()
	var ctrl: FlorkAnimationController = h["ctrl"]
	var st: CraftingState = h["state"]
	var orch: CraftingOrchestrator = h["orch"]
	ctrl.set_debug_fixed_showcase_v3("deep_oldmine")

	var res := orch.start_cutting_for_craft(CraftingCatalogLoader.MODE_DECOUPLED)
	_assert(res.get("ok", false), "TC-02 debug eligible should succeed")
	_assert(str(res.get("sampled_anim_id")) == "stone_cutting_v3_showcase_deep_oldmine", "TC-02 exact branch match")
	_simulate_anim_complete(ctrl)
	_simulate_anim_complete(ctrl)
	_assert(st.get_count("mat_deep_oldmine_block") == 1, "TC-02 must grant mat_deep_oldmine_block")
	_free_harness(h)


func _tc03_sampling_debug_ineligible() -> void:
	var h := _new_harness()
	var ctrl: FlorkAnimationController = h["ctrl"]
	var st: CraftingState = h["state"]
	var orch: CraftingOrchestrator = h["orch"]
	ctrl.set_debug_fixed_showcase_v3("invalid_unmapped_showcase")
	var before_stock := st.raw_stone_stock

	var res := orch.start_cutting_for_craft(CraftingCatalogLoader.MODE_DECOUPLED)
	_assert(not res.get("ok", true), "TC-03 debug ineligible must reject")
	_assert(str(res.get("error")) == "ERR_DEBUG_SHOWCASE_NOT_ELIGIBLE", "TC-03 error code mismatch: " + str(res))
	_assert(ctrl.current_animation_id == "idle", "TC-03 must never start base")
	_assert(st.raw_stone_stock == before_stock, "TC-03 must not deduct raw stone")
	_assert(st.pipeline_status == "IDLE", "TC-03 pipeline_status must stay IDLE")
	_free_harness(h)


func _tc04_to_06_primary_material_admission() -> void:
	var h := _new_harness()
	var loader: CraftingCatalogLoader = h["loader"]
	var reg: AnimationRegistry = h["ctrl"].registry

	# TC-04 missing primary material
	var m_missing: Dictionary = loader.material_catalog.duplicate(true)
	m_missing["result_to_material_map"]["imperial_round"]["primary_material_id"] = "mat_non_existent"
	loader.load_from_dicts(m_missing, {"recipes": []}, {"stage_bindings": []})
	var p4 := loader.build_eligible_showcase_v3_pool(CraftingCatalogLoader.MODE_DECOUPLED, reg)
	_assert(p4["errors"].get("stone_cutting_v3_showcase_imperial_round", PackedStringArray()).has("ERR_PRIMARY_MATERIAL_INVALID"), "TC-04 missing primary err")

	# TC-05 DISABLED primary material
	loader.load_from_files()
	var m_dis: Dictionary = loader.material_catalog.duplicate(true)
	for mat in m_dis["materials"]:
		if mat["material_id"] == "mat_imperial_cut_boulder":
			mat["status"] = "DISABLED"
	loader.load_from_dicts(m_dis, {"recipes": []}, {"stage_bindings": []})
	var p5 := loader.build_eligible_showcase_v3_pool(CraftingCatalogLoader.MODE_DECOUPLED, reg)
	_assert(p5["errors"].get("stone_cutting_v3_showcase_imperial_round", PackedStringArray()).has("ERR_PRIMARY_MATERIAL_INVALID"), "TC-05 DISABLED primary err")

	# TC-06 UNRESOLVED primary material
	loader.load_from_files()
	var m_unres: Dictionary = loader.material_catalog.duplicate(true)
	for mat in m_unres["materials"]:
		if mat["material_id"] == "mat_single_cut_slab":
			mat["status"] = "UNRESOLVED"
	loader.load_from_dicts(m_unres, {"recipes": []}, {"stage_bindings": []})
	var p6 := loader.build_eligible_showcase_v3_pool(CraftingCatalogLoader.MODE_DECOUPLED, reg)
	_assert(p6["errors"].get("stone_cutting_v3_showcase_icy_slice", PackedStringArray()).has("ERR_PRIMARY_MATERIAL_INVALID"), "TC-06 UNRESOLVED primary err")
	_free_harness(h)


func _tc07_to_09_byproduct_and_quantity_strict_types() -> void:
	var h := _new_harness()
	var loader: CraftingCatalogLoader = h["loader"]
	var reg: AnimationRegistry = h["ctrl"].registry

	# TC-07 missing byproduct
	loader.load_from_files()
	var m7: Dictionary = loader.material_catalog.duplicate(true)
	m7["result_to_material_map"]["imperial_round"]["auto_byproducts"] = [{"material_id": "mat_missing_bp", "quantity": 1}]
	loader.load_from_dicts(m7, {"recipes": []}, {"stage_bindings": []})
	var p7 := loader.build_eligible_showcase_v3_pool(CraftingCatalogLoader.MODE_DECOUPLED, reg)
	_assert(p7["errors"].get("stone_cutting_v3_showcase_imperial_round", PackedStringArray()).has("ERR_BYPRODUCT_MATERIAL_INVALID"), "TC-07 missing byproduct err")

	# TC-08 disabled byproduct
	loader.load_from_files()
	var m8: Dictionary = loader.material_catalog.duplicate(true)
	for mat in m8["materials"]:
		if mat["material_id"] == "mat_waste_crust_chips":
			mat["status"] = "DISABLED"
	loader.load_from_dicts(m8, {"recipes": []}, {"stage_bindings": []})
	var p8 := loader.build_eligible_showcase_v3_pool(CraftingCatalogLoader.MODE_DECOUPLED, reg)
	_assert(p8["errors"].get("stone_cutting_v3_showcase_imperial_round", PackedStringArray()).has("ERR_BYPRODUCT_MATERIAL_INVALID"), "TC-08 disabled byproduct err")

	# TC-09: 7 strict integer quantity boundary checks (1 PASS; 0, -1, 1.5, "1", null, missing FAIL)
	_assert(CraftingCatalogLoader.is_strict_positive_int(1), "TC-09 quantity=1 must pass")
	for bad_q in [0, -1, 1.5, "1", null, true]:
		loader.load_from_files()
		var m9: Dictionary = loader.material_catalog.duplicate(true)
		m9["result_to_material_map"]["imperial_round"]["quantity"] = bad_q
		loader.load_from_dicts(m9, {"recipes": []}, {"stage_bindings": []})
		var p9 := loader.build_eligible_showcase_v3_pool(CraftingCatalogLoader.MODE_DECOUPLED, reg)
		_assert(p9["errors"].get("stone_cutting_v3_showcase_imperial_round", PackedStringArray()).has("ERR_INVALID_OUTPUT_QUANTITY"), "TC-09 bad quantity rejected: " + str(bad_q))
	# Missing key case
	loader.load_from_files()
	var m9_miss: Dictionary = loader.material_catalog.duplicate(true)
	m9_miss["result_to_material_map"]["imperial_round"].erase("quantity")
	loader.load_from_dicts(m9_miss, {"recipes": []}, {"stage_bindings": []})
	var p9m := loader.build_eligible_showcase_v3_pool(CraftingCatalogLoader.MODE_DECOUPLED, reg)
	_assert(p9m["errors"].get("stone_cutting_v3_showcase_imperial_round", PackedStringArray()).has("ERR_INVALID_OUTPUT_QUANTITY"), "TC-09 missing quantity rejected")
	_free_harness(h)


func _tc10_to_11_static_asset_three_layer_integrity() -> void:
	var h := _new_harness()
	var loader: CraftingCatalogLoader = h["loader"]
	var reg: AnimationRegistry = h["ctrl"].registry

	# TC-10 missing primary asset path
	loader.load_from_files()
	var m10: Dictionary = loader.material_catalog.duplicate(true)
	for mat in m10["materials"]:
		if mat["material_id"] == "mat_imperial_cut_boulder":
			mat["asset_path"] = "res://assets/gems/rough_stones/nonexistent.png"
	loader.load_from_dicts(m10, {"recipes": []}, {"stage_bindings": []})
	var p10 := loader.build_eligible_showcase_v3_pool(CraftingCatalogLoader.MODE_DECOUPLED, reg)
	_assert(p10["errors"].get("stone_cutting_v3_showcase_imperial_round", PackedStringArray()).has("ERR_MATERIAL_ASSET_MISSING"), "TC-10 missing primary png err")

	# TC-11 missing byproduct asset path
	loader.load_from_files()
	var m11: Dictionary = loader.material_catalog.duplicate(true)
	for mat in m11["materials"]:
		if mat["material_id"] == "mat_waste_crust_chips":
			mat["asset_path"] = "res://assets/gems/rough_stones/missing_bp.png"
	loader.load_from_dicts(m11, {"recipes": []}, {"stage_bindings": []})
	var p11 := loader.build_eligible_showcase_v3_pool(CraftingCatalogLoader.MODE_DECOUPLED, reg)
	_assert(p11["errors"].get("stone_cutting_v3_showcase_imperial_round", PackedStringArray()).has("ERR_MATERIAL_ASSET_MISSING"), "TC-11 missing byproduct png err")
	_free_harness(h)


func _tc12_to_13_followup_and_manifest_conflict() -> void:
	var h := _new_harness()
	var loader: CraftingCatalogLoader = h["loader"]
	var reg: AnimationRegistry = h["ctrl"].registry

	# TC-12 MODE_CONTINUOUS requires craft_handoff_from_cut (not registered yet -> must reject, never silent fallback)
	var p12 := loader.build_eligible_showcase_v3_pool(CraftingCatalogLoader.MODE_CONTINUOUS, reg)
	_assert(p12["pool"].is_empty(), "TC-12 continuous mode pool must be empty without handoff anim")
	_assert(p12["errors"].get("stone_cutting_v3_showcase_imperial_round", PackedStringArray()).has("ERR_FOLLOWUP_ANIM_NOT_FOUND"), "TC-12 ERR_FOLLOWUP_ANIM_NOT_FOUND")

	# TC-13 manifest followup vs on_complete conflict
	var conflict_manifest: Dictionary = reg.get_animation("stone_cutting_v3_showcase_imperial_round").duplicate(true)
	conflict_manifest["on_complete"] = "idle"  # conflicts with result_meta.followup_animation="stone_cutting_v3_return"
	var p13 := loader.build_eligible_showcase_v3_pool(
		CraftingCatalogLoader.MODE_DECOUPLED, reg, {}, {"stone_cutting_v3_showcase_imperial_round": conflict_manifest}
	)
	_assert(p13["errors"].get("stone_cutting_v3_showcase_imperial_round", PackedStringArray()).has("ERR_FOLLOWUP_CONFIG_CONFLICT"), "TC-13 ERR_FOLLOWUP_CONFIG_CONFLICT")
	_free_harness(h)


func _tc14_eligible_pool_empty() -> void:
	var h := _new_harness()
	var ctrl: FlorkAnimationController = h["ctrl"]
	var loader: CraftingCatalogLoader = h["loader"]
	var st: CraftingState = h["state"]
	var orch: CraftingOrchestrator = h["orch"]

	var empty_mat: Dictionary = {"schema_version": "1.0", "result_to_material_map": {}, "materials": []}
	loader.load_from_dicts(empty_mat, {"recipes": []}, {"stage_bindings": []})
	var before_stock := st.raw_stone_stock
	var res := orch.start_cutting_for_craft(CraftingCatalogLoader.MODE_DECOUPLED)
	_assert(not res.get("ok", true), "TC-14 empty pool must fail")
	_assert(str(res.get("error")) == "ERR_NO_ELIGIBLE_SHOWCASE", "TC-14 error code")
	_assert(ctrl.current_animation_id == "idle", "TC-14 must never play base")
	_assert(st.raw_stone_stock == before_stock, "TC-14 zero stock deduction")
	_free_harness(h)


func _tc15_transaction_start_failed() -> void:
	var h := _new_harness()
	var ctrl: FlorkAnimationController = h["ctrl"]
	var st: CraftingState = h["state"]
	var orch: CraftingOrchestrator = h["orch"]

	# Occupy controller with non-interruptible cleaning_stall so start_cutting_for_craft is rejected
	_assert(ctrl.play_animation("cleaning_stall", false), "TC-15 setup busy")
	var before_stock := st.raw_stone_stock
	var res := orch.start_cutting_for_craft(CraftingCatalogLoader.MODE_DECOUPLED)
	_assert(not res.get("ok", true), "TC-15 busy controller must fail")
	_assert(str(res.get("error")) == "ERR_CONTROLLER_BUSY", "TC-15 error code")
	_assert(st.draft_job.is_empty(), "TC-15 draft_job cleared")
	_assert(st.raw_stone_stock == before_stock, "TC-15 zero stock deduction")
	_free_harness(h)


func _tc16_transaction_preempted_during_playback() -> void:
	var h := _new_harness()
	var ctrl: FlorkAnimationController = h["ctrl"]
	var st: CraftingState = h["state"]
	var orch: CraftingOrchestrator = h["orch"]
	ctrl.set_debug_fixed_showcase_v3("imperial_round")
	var before_stock := st.raw_stone_stock

	var res := orch.start_cutting_for_craft(CraftingCatalogLoader.MODE_DECOUPLED)
	_assert(res.get("ok", false), "TC-16 setup start")
	_assert(st.raw_stone_stock == before_stock - 1, "TC-16 raw stone deducted on commit")

	ctrl.stop_animation()  # Force stop mid-cut
	_assert(st.pipeline_status == "ABORTED", "TC-16 aborted status")
	_assert(st.raw_stone_stock == before_stock, "TC-16 raw stone refunded on abort")
	_assert(st.get_count("mat_imperial_cut_boulder") == 0, "TC-16 no material granted on abort")
	_free_harness(h)


func _tc17_legacy_standalone_v3_regression() -> void:
	var h := _new_harness()
	var ctrl: FlorkAnimationController = h["ctrl"]
	var st: CraftingState = h["state"]
	ctrl.seed_showcase_v3_rng(99)
	var before_stock := st.raw_stone_stock

	_assert(ctrl.trigger_stone_cutting_v3(), "TC-17 standalone trigger_stone_cutting_v3 works")
	_assert(ctrl.current_animation_id == "stone_cutting_v3_base", "TC-17 enters base")
	_simulate_anim_complete(ctrl)
	_assert(ctrl.current_animation_id.begins_with("stone_cutting_v3_showcase_"), "TC-17 enters showcase")
	_simulate_anim_complete(ctrl)
	_assert(ctrl.current_animation_id == "stone_cutting_v3_return", "TC-17 enters return")
	_simulate_anim_complete(ctrl)
	_assert(ctrl.current_animation_id == "idle", "TC-17 returns to idle")
	_assert(st.raw_stone_stock == before_stock, "TC-17 standalone does not mutate crafting stock")
	_free_harness(h)


func _tc18_end_to_end_crafting_and_overlay_gem() -> void:
	var h := _new_harness()
	var ctrl: FlorkAnimationController = h["ctrl"]
	var st: CraftingState = h["state"]
	var orch: CraftingOrchestrator = h["orch"]

	# 1. Dispose dud rock via cleaning_stall
	st.add_material("mat_waste_dud_rock", 1)
	var r1 := orch.start_recipe("rcp_dispose_dud_scrap")
	_assert(r1.get("ok", false), "TC-18 dispose dud start")
	_assert(ctrl.current_animation_id == "cleaning_stall", "TC-18 plays cleaning_stall")
	_simulate_anim_complete(ctrl)
	_assert(st.get_count("mat_waste_dud_rock") == 0, "TC-18 dud consumed")
	_assert(ctrl.current_animation_id == "idle", "TC-18 returns idle")

	# 2. Full boulder -> cabochon recipe + OverlayGemSprite dynamic verification
	st.add_material("mat_imperial_cut_boulder", 1)
	var r2 := orch.start_recipe("rcp_cabochon_full_from_boulder")
	_assert(r2.get("ok", false), "TC-18 cabochon full start")
	_assert(ctrl.current_animation_id == "craft_decrust_trim", "TC-18 step 1 decrust")
	_simulate_anim_complete(ctrl)
	_assert(ctrl.current_animation_id == "jade_polishing", "TC-18 step 2 polishing")
	_simulate_anim_complete(ctrl)
	_assert(ctrl.current_animation_id == "craft_product_showcase", "TC-18 step 3 showcase")
	ctrl._emit_local_frame(6)  # F007 golden hold frame
	_assert(ctrl.overlay_gem_sprite != null and ctrl.overlay_gem_sprite.visible, "TC-18 OverlayGemSprite visible on F007")
	var cab_tex := ctrl.overlay_gem_sprite.texture
	_assert(cab_tex != null and cab_tex.get_width() == 26, "TC-18 cabochon texture loaded (width=26)")
	_simulate_anim_complete(ctrl)
	_assert(ctrl.current_animation_id == "craft_workbench_return", "TC-18 step 4 return")
	_assert(not ctrl.overlay_gem_sprite.visible, "TC-18 OverlayGemSprite hidden on return F001")
	_simulate_anim_complete(ctrl)
	_assert(ctrl.current_animation_id == "idle", "TC-18 back to idle")
	_assert(st.get_count("mat_prod_cabochon_imperial") == 1, "TC-18 produced cabochon")
	_assert(st.get_count("mat_jade_splinters") == 1, "TC-18 produced splinters byproduct")

	# 3. Multifacet prism showpiece -> verify dynamic texture swap on OverlayGemSprite
	st.add_material("mat_multifacet_jade_block", 1)
	var r3 := orch.start_recipe("rcp_showpiece_imperial_prism")
	_assert(r3.get("ok", false), "TC-18 prism start")
	_simulate_anim_complete(ctrl)  # finish jade_polishing -> showcase
	ctrl._emit_local_frame(6)
	_assert(ctrl.overlay_gem_sprite.visible, "TC-18 prism OverlayGemSprite visible")
	_assert(ctrl.overlay_gem_sprite.texture != null and ctrl.overlay_gem_sprite.texture != cab_tex and ctrl.overlay_gem_sprite.texture.get_width() == 32, "TC-18 prism texture dynamically swapped (width=32)")
	_simulate_anim_complete(ctrl)
	_simulate_anim_complete(ctrl)
	_assert(st.get_count("mat_prod_showpiece_prism") == 1, "TC-18 produced showpiece prism")
	_free_harness(h)
