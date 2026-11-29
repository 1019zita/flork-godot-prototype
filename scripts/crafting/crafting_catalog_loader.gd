class_name CraftingCatalogLoader
extends RefCounted
## 四层玉石加工静态目录加载器与 14 项硬准入校验引擎。

const DEFAULT_MATERIAL_PATH := "res://data/jade_crafting/material_catalog.json"
const DEFAULT_RECIPE_PATH := "res://data/jade_crafting/recipe_catalog.json"
const DEFAULT_BINDING_PATH := "res://data/jade_crafting/animation_bindings.json"

const MODE_DECOUPLED := 0
const MODE_CONTINUOUS := 1

var material_catalog: Dictionary = {}
var materials_by_id: Dictionary = {}
var result_to_material_map: Dictionary = {}
var recipes_by_id: Dictionary = {}
var recipes_ordered: Array[Dictionary] = []
var bindings_by_stage: Dictionary = {}
var last_load_errors: PackedStringArray = PackedStringArray()
var _asset_integrity_cache: Dictionary = {}


static func is_strict_positive_int(val: Variant) -> bool:
	return typeof(val) == TYPE_INT and int(val) >= 1


func load_from_files(
	mat_path: String = DEFAULT_MATERIAL_PATH,
	rcp_path: String = DEFAULT_RECIPE_PATH,
	bind_path: String = DEFAULT_BINDING_PATH
) -> bool:
	last_load_errors.clear()
	var mat_var := _read_json_dict(mat_path)
	var rcp_var := _read_json_dict(rcp_path)
	var bind_var := _read_json_dict(bind_path)
	if mat_var.is_empty() or rcp_var.is_empty() or bind_var.is_empty():
		return false
	_normalize_json_quantities(mat_var)
	_normalize_json_quantities(rcp_var)
	return load_from_dicts(mat_var, rcp_var, bind_var)


func load_from_dicts(mat_dict: Dictionary, rcp_dict: Dictionary, bind_dict: Dictionary) -> bool:
	_asset_integrity_cache.clear()
	material_catalog = mat_dict.duplicate(true)
	result_to_material_map = material_catalog.get("result_to_material_map", {}) \
		if typeof(material_catalog.get("result_to_material_map")) == TYPE_DICTIONARY else {}

	materials_by_id.clear()
	var raw_mats: Variant = material_catalog.get("materials", [])
	if typeof(raw_mats) == TYPE_ARRAY:
		for m in raw_mats:
			if typeof(m) == TYPE_DICTIONARY and not str(m.get("material_id", "")).is_empty():
				materials_by_id[str(m["material_id"])] = m

	recipes_by_id.clear()
	recipes_ordered.clear()
	var raw_rcps: Variant = rcp_dict.get("recipes", [])
	if typeof(raw_rcps) == TYPE_ARRAY:
		for r in raw_rcps:
			if typeof(r) == TYPE_DICTIONARY and not str(r.get("recipe_id", "")).is_empty():
				var rd: Dictionary = r
				recipes_by_id[str(rd["recipe_id"])] = rd
				recipes_ordered.append(rd)

	bindings_by_stage.clear()
	var raw_binds: Variant = bind_dict.get("stage_bindings", [])
	if typeof(raw_binds) == TYPE_ARRAY:
		for b in raw_binds:
			if typeof(b) == TYPE_DICTIONARY and not str(b.get("stage_id", "")).is_empty():
				bindings_by_stage[str(b["stage_id"])] = b

	return true


func get_material(material_id: String) -> Dictionary:
	return materials_by_id.get(material_id, {})


func get_recipe(recipe_id: String) -> Dictionary:
	return recipes_by_id.get(recipe_id, {})


func get_all_recipes() -> Array[Dictionary]:
	return recipes_ordered


func get_stage_animation_id(stage_id: String) -> String:
	var b: Dictionary = bindings_by_stage.get(stage_id, {})
	return str(b.get("animation_id", "")).strip_edges()


func resolve_recipe_animations(recipe_id: String, registry: AnimationRegistry) -> Dictionary:
	var rcp := get_recipe(recipe_id)
	if rcp.is_empty():
		return {"ok": false, "error": "ERR_RECIPE_NOT_FOUND"}
	if str(rcp.get("status", "")) != "ACTIVE":
		return {"ok": false, "error": "ERR_RECIPE_NOT_ACTIVE"}
	var stages: Variant = rcp.get("processing_stages", [])
	if typeof(stages) != TYPE_ARRAY or (stages as Array).is_empty():
		return {"ok": false, "error": "ERR_RECIPE_NO_STAGES"}

	var anim_ids: Array[String] = []
	for st_id in stages:
		var aid := get_stage_animation_id(str(st_id))
		if aid.is_empty() or not registry.has_animation(aid):
			return {"ok": false, "error": "ERR_STAGE_ANIM_NOT_FOUND", "stage_id": str(st_id), "anim_id": aid}
		anim_ids.append(aid)

	return {"ok": true, "animations": anim_ids, "recipe": rcp}


func validate_asset_integrity(res_path: String) -> Dictionary:
	var clean := res_path.strip_edges()
	if clean.is_empty():
		return {"ok": false, "error": "ERR_MATERIAL_ASSET_MISSING", "reason": "empty_path"}
	if _asset_integrity_cache.has(clean):
		return _asset_integrity_cache[clean]

	var abs_path := ProjectSettings.globalize_path(clean)
	# Layer 1: Physical file existence
	if not FileAccess.file_exists(abs_path) and not FileAccess.file_exists(clean):
		var fail1 := {"ok": false, "error": "ERR_MATERIAL_ASSET_MISSING", "reason": "file_missing", "path": clean}
		_asset_integrity_cache[clean] = fail1
		return fail1

	# Layer 2: Image decode check (catches 0-byte or corrupted PNGs)
	var img := Image.load_from_file(abs_path)
	if img == null or img.is_empty() or img.get_width() <= 0 or img.get_height() <= 0:
		var fail2 := {"ok": false, "error": "ERR_MATERIAL_ASSET_MISSING", "reason": "decode_failed", "path": clean}
		_asset_integrity_cache[clean] = fail2
		return fail2

	# Layer 3: Hard binary alpha {0, 255} check
	for y in range(img.get_height()):
		for x in range(img.get_width()):
			var a8 := img.get_pixel(x, y).a8
			if a8 > 0 and a8 < 255:
				var fail3 := {"ok": false, "error": "ERR_MATERIAL_ASSET_MISSING", "reason": "semi_transparent_alpha", "path": clean}
				_asset_integrity_cache[clean] = fail3
				return fail3

	var ok_res := {"ok": true, "path": clean, "size": Vector2i(img.get_width(), img.get_height())}
	_asset_integrity_cache[clean] = ok_res
	return ok_res


func resolve_pipeline_next_animation(mode: int) -> String:
	return "craft_handoff_from_cut" if mode == MODE_CONTINUOUS else "stone_cutting_v3_return"


func build_eligible_showcase_v3_pool(
	mode: int,
	registry: AnimationRegistry,
	weights_override: Dictionary = {},
	manifest_override: Dictionary = {}
) -> Dictionary:
	var pool: Array[Dictionary] = []
	var errors: Dictionary = {}  # anim_id -> Array[String]

	var candidate_ids: PackedStringArray = PackedStringArray()
	for raw_id in registry.get_all_ids():
		var aid := str(raw_id)
		if aid.begins_with("stone_cutting_v3_showcase_"):
			candidate_ids.append(aid)
	for extra_id in manifest_override.keys():
		var sid := str(extra_id)
		if not candidate_ids.has(sid):
			candidate_ids.append(sid)
	candidate_ids.sort()

	for aid in candidate_ids:
		var entry_errs := PackedStringArray()

		# 1. Registry check
		if not registry.has_animation(aid) and not manifest_override.has(aid):
			entry_errs.append("ERR_ANIMATION_NOT_REGISTERED")
			errors[aid] = entry_errs
			continue

		# 2. Manifest integrity
		var anim_meta: Dictionary = manifest_override[aid] if manifest_override.has(aid) else registry.get_animation(aid)
		if typeof(anim_meta) != TYPE_DICTIONARY or anim_meta.is_empty():
			entry_errs.append("ERR_MANIFEST_INVALID")
			errors[aid] = entry_errs
			continue

		# 3. result_meta dictionary
		var rmeta_var: Variant = anim_meta.get("result_meta", null)
		if typeof(rmeta_var) != TYPE_DICTIONARY or (rmeta_var as Dictionary).is_empty():
			entry_errs.append("ERR_RESULT_META_INVALID")
			errors[aid] = entry_errs
			continue
		var rmeta: Dictionary = rmeta_var

		# 4. Explicit non-empty result_id (strictly no string truncation fallback)
		var rid_var: Variant = rmeta.get("result_id", "")
		var result_id := str(rid_var).strip_edges() if typeof(rid_var) == TYPE_STRING else ""
		if result_id.is_empty():
			entry_errs.append("ERR_MISSING_RESULT_ID")
			errors[aid] = entry_errs
			continue

		# 5. Material mapping existence
		if not result_to_material_map.has(result_id) or typeof(result_to_material_map[result_id]) != TYPE_DICTIONARY:
			entry_errs.append("ERR_UNMAPPED_RESULT_ID")
			errors[aid] = entry_errs
			continue
		var map_entry: Dictionary = result_to_material_map[result_id]

		# 6. Primary material registered & ACTIVE
		var p_mat_id := str(map_entry.get("primary_material_id", "")).strip_edges()
		if p_mat_id.is_empty() or not materials_by_id.has(p_mat_id):
			entry_errs.append("ERR_PRIMARY_MATERIAL_INVALID")
			errors[aid] = entry_errs
			continue
		var p_mat: Dictionary = materials_by_id[p_mat_id]
		if str(p_mat.get("status", "")) != "ACTIVE":
			entry_errs.append("ERR_PRIMARY_MATERIAL_INVALID")
			errors[aid] = entry_errs
			continue

		# 7. Primary quantity strict positive integer
		if not is_strict_positive_int(map_entry.get("quantity", null)):
			entry_errs.append("ERR_INVALID_OUTPUT_QUANTITY")
			errors[aid] = entry_errs
			continue
		var p_qty: int = int(map_entry["quantity"])

		# 8 & 9. Byproducts array validity, status ACTIVE, strict positive integer quantity
		var raw_byprods: Variant = map_entry.get("auto_byproducts", null)
		if typeof(raw_byprods) != TYPE_ARRAY:
			entry_errs.append("ERR_BYPRODUCT_MATERIAL_INVALID")
			errors[aid] = entry_errs
			continue

		var byprod_valid := true
		var resolved_byprods: Array[Dictionary] = []
		var asset_paths_to_check: Array[String] = []

		# 10. Asset binding on primary material
		var p_aid := str(p_mat.get("asset_id", "")).strip_edges()
		var p_apath := str(p_mat.get("asset_path", "")).strip_edges()
		if p_aid.is_empty() or p_apath.is_empty():
			entry_errs.append("ERR_MATERIAL_ASSET_MISSING")
			errors[aid] = entry_errs
			continue
		asset_paths_to_check.append(p_apath)

		for bp_var in (raw_byprods as Array):
			if typeof(bp_var) != TYPE_DICTIONARY:
				entry_errs.append("ERR_BYPRODUCT_MATERIAL_INVALID")
				byprod_valid = false
				break
			var bp: Dictionary = bp_var
			var b_id := str(bp.get("material_id", "")).strip_edges()
			if b_id.is_empty() or not materials_by_id.has(b_id):
				entry_errs.append("ERR_BYPRODUCT_MATERIAL_INVALID")
				byprod_valid = false
				break
			var b_mat: Dictionary = materials_by_id[b_id]
			if str(b_mat.get("status", "")) != "ACTIVE":
				entry_errs.append("ERR_BYPRODUCT_MATERIAL_INVALID")
				byprod_valid = false
				break
			if not is_strict_positive_int(bp.get("quantity", null)):
				entry_errs.append("ERR_INVALID_OUTPUT_QUANTITY")
				byprod_valid = false
				break
			var b_aid := str(b_mat.get("asset_id", "")).strip_edges()
			var b_apath := str(b_mat.get("asset_path", "")).strip_edges()
			if b_aid.is_empty() or b_apath.is_empty():
				entry_errs.append("ERR_MATERIAL_ASSET_MISSING")
				byprod_valid = false
				break
			asset_paths_to_check.append(b_apath)
			resolved_byprods.append({"material_id": b_id, "quantity": int(bp["quantity"]), "asset_path": b_apath})

		if not byprod_valid:
			errors[aid] = entry_errs
			continue

		# 11. Three-layer static asset integrity check
		var asset_ok := true
		for ap in asset_paths_to_check:
			var chk := validate_asset_integrity(ap)
			if not chk.get("ok", false):
				entry_errs.append("ERR_MATERIAL_ASSET_MISSING")
				asset_ok = false
				break
		if not asset_ok:
			errors[aid] = entry_errs
			continue

		# 12. Weight check
		var weight := float(weights_override.get(aid, float(rmeta.get("suggested_weight", 10.0))))
		if weight <= 0.0:
			entry_errs.append("ERR_INVALID_WEIGHT")
			errors[aid] = entry_errs
			continue

		# 13. Followup conflict & mode pipeline_next_animation registered check
		var m_followup := str(rmeta.get("followup_animation", "")).strip_edges()
		var m_on_comp := str(anim_meta.get("on_complete", "")).strip_edges()
		if not m_followup.is_empty() and not m_on_comp.is_empty() and m_followup != m_on_comp:
			entry_errs.append("ERR_FOLLOWUP_CONFIG_CONFLICT")
			errors[aid] = entry_errs
			continue

		var pipeline_next := resolve_pipeline_next_animation(mode)
		if not registry.has_animation(pipeline_next):
			entry_errs.append("ERR_FOLLOWUP_ANIM_NOT_FOUND")
			errors[aid] = entry_errs
			continue

		pool.append({
			"anim_id": aid,
			"result_id": result_id,
			"display_name": str(rmeta.get("display_name", anim_meta.get("display_name", aid))),
			"result_tier": str(rmeta.get("result_tier", "common")),
			"material_type": str(rmeta.get("material_type", "")),
			"cut_type": str(rmeta.get("cut_type", "")),
			"weight": weight,
			"primary_material_id": p_mat_id,
			"primary_quantity": p_qty,
			"auto_byproducts": resolved_byprods,
			"manifest_followup": m_followup,
			"pipeline_next_animation": pipeline_next,
		})

	return {"pool": pool, "errors": errors}


func _read_json_dict(res_path: String) -> Dictionary:
	var abs_path := ProjectSettings.globalize_path(res_path)
	var f := FileAccess.open(abs_path, FileAccess.READ)
	if f == null:
		f = FileAccess.open(res_path, FileAccess.READ)
	if f == null:
		last_load_errors.append("Cannot open JSON: " + res_path)
		return {}
	var txt := f.get_as_text()
	f.close()
	var parsed: Variant = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		last_load_errors.append("Invalid JSON dictionary: " + res_path)
		return {}
	return parsed


func _normalize_json_quantities(node: Variant) -> void:
	if typeof(node) == TYPE_DICTIONARY:
		var d: Dictionary = node
		for k in d.keys():
			if str(k) == "quantity" and typeof(d[k]) == TYPE_FLOAT:
				var fv: float = float(d[k])
				if fmod(fv, 1.0) == 0.0:
					d[k] = int(round(fv))
			else:
				_normalize_json_quantities(d[k])
	elif typeof(node) == TYPE_ARRAY:
		for item in (node as Array):
			_normalize_json_quantities(item)
