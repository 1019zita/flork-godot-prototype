class_name CraftingOrchestrator
extends RefCounted
## 玉石加工单次抽样编排器（Fail-Closed 门禁 + 两阶段提交回滚 + 队列联动）。

signal job_committed(job: Dictionary)
signal job_settled(job: Dictionary)
signal job_aborted(job: Dictionary)

var anim_controller: FlorkAnimationController
var catalog_loader: CraftingCatalogLoader
var state: CraftingState


func setup(
	controller: FlorkAnimationController,
	loader: CraftingCatalogLoader,
	st: CraftingState
) -> void:
	anim_controller = controller
	catalog_loader = loader
	state = st
	if not anim_controller.animation_finished.is_connected(_on_animation_finished):
		anim_controller.animation_finished.connect(_on_animation_finished)
	if not anim_controller.sequence_completed.is_connected(_on_sequence_completed):
		anim_controller.sequence_completed.connect(_on_sequence_completed)


func start_cutting_for_craft(
	mode: int = CraftingCatalogLoader.MODE_DECOUPLED,
	weights_override: Dictionary = {},
	manifest_override: Dictionary = {}
) -> Dictionary:
	if anim_controller == null or catalog_loader == null or state == null:
		return {"ok": false, "error": "ERR_ORCHESTRATOR_NOT_READY"}

	# Pre-gate 1: base animation
	if not anim_controller.registry.has_animation("stone_cutting_v3_base"):
		return {"ok": false, "error": "ERR_BASE_ANIM_NOT_FOUND"}

	# Pre-gate 2: controller busy
	if anim_controller.is_busy():
		return {"ok": false, "error": "ERR_CONTROLLER_BUSY"}

	# Pre-gate 3: raw stone stock
	if state.raw_stone_stock < 1:
		return {"ok": false, "error": "ERR_INSUFFICIENT_RAW_STONE"}

	# Pre-gate 4: build 14-point eligible pool
	var w_map := weights_override if not weights_override.is_empty() else anim_controller.get_showcase_v3_weights()
	var pool_res := catalog_loader.build_eligible_showcase_v3_pool(
		mode, anim_controller.registry, w_map, manifest_override
	)
	var pool: Array[Dictionary] = pool_res["pool"]
	var pool_errors: Dictionary = pool_res["errors"]

	if pool.is_empty():
		return {"ok": false, "error": "ERR_NO_ELIGIBLE_SHOWCASE", "pool_errors": pool_errors}

	# Pre-gate 5: debug fixed showcase MUST be inside eligible_pool
	var debug_fixed := anim_controller.get_debug_fixed_showcase_v3()
	if not debug_fixed.is_empty():
		var cand := debug_fixed
		if not cand.begins_with("stone_cutting_v3_showcase_"):
			cand = "stone_cutting_v3_showcase_" + cand
		var found := false
		for entry in pool:
			if str(entry.get("anim_id", "")) == cand:
				found = true
				break
		if not found:
			return {"ok": false, "error": "ERR_DEBUG_SHOWCASE_NOT_ELIGIBLE", "target": cand, "pool_errors": pool_errors}

	# Single-sampling invariant: sample ONCE from eligible pool
	var sampled := anim_controller.sample_eligible_showcase_v3(pool)
	if not sampled.get("ok", false):
		return {"ok": false, "error": str(sampled.get("error", "ERR_SAMPLING_FAILED"))}

	var sampled_anim_id := str(sampled["anim_id"])
	var pipeline_next := str(sampled["pipeline_next_animation"])

	var outputs: Array[Dictionary] = [
		{"material_id": str(sampled["primary_material_id"]), "quantity": int(sampled["primary_quantity"])}
	]
	for bp in sampled.get("auto_byproducts", []):
		outputs.append({"material_id": str(bp["material_id"]), "quantity": int(bp["quantity"])})

	# Stage draft job (no inventory mutation yet)
	state.stage_draft_job({
		"job_type": "CUTTING",
		"run_mode": "CRAFTING_CONTINUOUS" if mode == CraftingCatalogLoader.MODE_CONTINUOUS else "CRAFTING_DECOUPLED",
		"sampled_result_id": str(sampled["result_id"]),
		"sampled_showcase_anim_id": sampled_anim_id,
		"pipeline_next_animation": pipeline_next,
		"settle_on_anim_id": sampled_anim_id,
		"raw_stone_cost": 1,
		"consumed_inputs": [],
		"outputs": outputs,
		"settled": false,
	})

	# Start explicit sequence (never single-play base)
	var seq: Array[String] = ["stone_cutting_v3_base", sampled_anim_id, pipeline_next]
	if not anim_controller.play_sequence(seq, false):
		state.rollback_draft()
		return {"ok": false, "error": "ERR_CONTROLLER_BUSY"}

	if not state.commit_job("CUTTING"):
		anim_controller.stop_animation()
		return {"ok": false, "error": "ERR_COMMIT_FAILED"}

	job_committed.emit(state.active_job)
	return {
		"ok": true,
		"result_id": str(sampled["result_id"]),
		"sampled_anim_id": sampled_anim_id,
		"pipeline_next_animation": pipeline_next,
		"pool_errors": pool_errors,
	}


func find_matching_input_for_recipe(recipe_id: String) -> Array[Dictionary]:
	var rcp := catalog_loader.get_recipe(recipe_id)
	if rcp.is_empty() or str(rcp.get("status", "")) != "ACTIVE":
		return []
	var selected: Array[Dictionary] = []
	for req_var in rcp.get("input_materials", []):
		var req: Dictionary = req_var
		var qty := int(req.get("quantity", 1))
		var matched_id := ""
		for cand in req.get("accepted_material_ids", []):
			var mid := str(cand)
			if state.get_count(mid) >= qty:
				matched_id = mid
				break
		if matched_id.is_empty():
			return []
		selected.append({"material_id": matched_id, "quantity": qty})
	return selected


func start_recipe(recipe_id: String, preferred_material_id: String = "") -> Dictionary:
	if anim_controller == null or catalog_loader == null or state == null:
		return {"ok": false, "error": "ERR_ORCHESTRATOR_NOT_READY"}
	if anim_controller.is_busy():
		return {"ok": false, "error": "ERR_CONTROLLER_BUSY"}

	var rcp_res := catalog_loader.resolve_recipe_animations(recipe_id, anim_controller.registry)
	if not rcp_res.get("ok", false):
		return rcp_res
	var rcp: Dictionary = rcp_res["recipe"]
	var seq: Array[String] = rcp_res["animations"]

	var consumed: Array[Dictionary] = []
	for req_var in rcp.get("input_materials", []):
		var req: Dictionary = req_var
		var qty := int(req.get("quantity", 1))
		var accepted: Array = req.get("accepted_material_ids", [])
		var chosen := ""
		if not preferred_material_id.is_empty() and accepted.has(preferred_material_id) and state.get_count(preferred_material_id) >= qty:
			chosen = preferred_material_id
		else:
			for cand in accepted:
				var mid := str(cand)
				if state.get_count(mid) >= qty:
					chosen = mid
					break
		if chosen.is_empty():
			return {"ok": false, "error": "ERR_INSUFFICIENT_MATERIAL", "recipe_id": recipe_id}
		consumed.append({"material_id": chosen, "quantity": qty})

	var outputs: Array[Dictionary] = []
	var out_prod: Variant = rcp.get("output_product", null)
	var overlay_path := ""
	if typeof(out_prod) == TYPE_DICTIONARY and not (out_prod as Dictionary).is_empty():
		var op: Dictionary = out_prod
		outputs.append({"material_id": str(op["material_id"]), "quantity": int(op.get("quantity", 1))})
		overlay_path = str(op.get("asset_path", "")).strip_edges()

	for bp in rcp.get("byproducts", []):
		if typeof(bp) == TYPE_DICTIONARY:
			outputs.append({"material_id": str(bp["material_id"]), "quantity": int(bp.get("quantity", 1))})

	if not overlay_path.is_empty():
		anim_controller.set_overlay_gem_asset(overlay_path)
	else:
		anim_controller.clear_overlay_gem()

	var settle_anim := "craft_product_showcase" if seq.has("craft_product_showcase") else seq[seq.size() - 1]
	state.stage_draft_job({
		"job_type": "RECIPE",
		"recipe_id": recipe_id,
		"settle_on_anim_id": settle_anim,
		"raw_stone_cost": 0,
		"consumed_inputs": consumed,
		"outputs": outputs,
		"overlay_asset": overlay_path,
		"settled": false,
	})

	if not anim_controller.play_sequence(seq, false):
		state.rollback_draft()
		anim_controller.clear_overlay_gem()
		return {"ok": false, "error": "ERR_CONTROLLER_BUSY"}

	if not state.commit_job("PROCESSING_STAGE"):
		anim_controller.stop_animation()
		anim_controller.clear_overlay_gem()
		return {"ok": false, "error": "ERR_COMMIT_FAILED"}

	job_committed.emit(state.active_job)
	return {"ok": true, "recipe_id": recipe_id, "animations": seq, "consumed": consumed}


func _on_animation_finished(anim_id: String, reason: String) -> void:
	if state == null or state.active_job.is_empty():
		return
	if reason == "preempted" or reason == "stopped":
		if not bool(state.active_job.get("settled", false)):
			var aborted := state.active_job.duplicate(true)
			state.abort_active_job()
			anim_controller.clear_overlay_gem()
			job_aborted.emit(aborted)
		return

	if (reason == "chained" or reason == "completed") and anim_id == str(state.active_job.get("settle_on_anim_id", "")):
		var settled := state.settle_active_job()
		if not settled.is_empty():
			job_settled.emit(settled)


func _on_sequence_completed() -> void:
	if state != null:
		state.finish_and_clear_active_job()
	if anim_controller != null:
		anim_controller.clear_overlay_gem()
