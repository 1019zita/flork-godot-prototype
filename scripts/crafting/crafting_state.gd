class_name CraftingState
extends RefCounted
## 第四层：玉石加工运行时库存、工单草稿与两阶段提交/回滚状态管理。

const DEFAULT_SAVE_PATH := "user://crafting_inventory.json"

var raw_stone_stock: int = 99
var inventory: Dictionary = {}  # material_id -> int
var draft_job: Dictionary = {}
var active_job: Dictionary = {}
var pipeline_status: String = "IDLE"
var save_path: String = ""
var _job_seq: int = 0


func _init(p_save_path: String = "") -> void:
	save_path = p_save_path
	if not save_path.is_empty():
		load_state()


func get_count(material_id: String) -> int:
	return int(inventory.get(material_id, 0))


func add_material(material_id: String, qty: int) -> void:
	if material_id.is_empty() or qty <= 0:
		return
	inventory[material_id] = get_count(material_id) + qty


func consume_material(material_id: String, qty: int) -> bool:
	if qty <= 0 or get_count(material_id) < qty:
		return false
	var next_val := get_count(material_id) - qty
	if next_val <= 0:
		inventory.erase(material_id)
	else:
		inventory[material_id] = next_val
	return true


func stage_draft_job(job_payload: Dictionary) -> Dictionary:
	_job_seq += 1
	var copy := job_payload.duplicate(true)
	copy["job_id"] = "craft_job_%05d" % _job_seq
	draft_job = copy
	return draft_job


func rollback_draft() -> void:
	draft_job = {}


func commit_job(initial_status: String = "CUTTING") -> bool:
	if draft_job.is_empty():
		return false
	var inputs: Array = draft_job.get("consumed_inputs", [])
	# Pre-verify all inputs before mutating inventory
	var raw_needed := int(draft_job.get("raw_stone_cost", 0))
	if raw_stone_stock < raw_needed:
		rollback_draft()
		return false
	for inp in inputs:
		var mid := str((inp as Dictionary).get("material_id", ""))
		var qty := int((inp as Dictionary).get("quantity", 0))
		if get_count(mid) < qty:
			rollback_draft()
			return false

	raw_stone_stock -= raw_needed
	for inp in inputs:
		var mid := str((inp as Dictionary).get("material_id", ""))
		var qty := int((inp as Dictionary).get("quantity", 0))
		consume_material(mid, qty)

	active_job = draft_job
	draft_job = {}
	pipeline_status = initial_status
	save_state()
	return true


func settle_active_job() -> Dictionary:
	if active_job.is_empty() or bool(active_job.get("settled", false)):
		return {}
	var outputs: Array = active_job.get("outputs", [])
	for out_entry in outputs:
		if typeof(out_entry) == TYPE_DICTIONARY:
			var mid := str((out_entry as Dictionary).get("material_id", ""))
			var qty := int((out_entry as Dictionary).get("quantity", 0))
			add_material(mid, qty)
	active_job["settled"] = true
	pipeline_status = "COMPLETED"
	var settled_copy := active_job.duplicate(true)
	save_state()
	return settled_copy


func finish_and_clear_active_job() -> void:
	if not active_job.is_empty() and bool(active_job.get("settled", false)):
		active_job = {}
		pipeline_status = "IDLE"


func abort_active_job() -> void:
	if active_job.is_empty():
		pipeline_status = "IDLE"
		return
	if not bool(active_job.get("settled", false)):
		var raw_cost := int(active_job.get("raw_stone_cost", 0))
		raw_stone_stock += raw_cost
		for inp in active_job.get("consumed_inputs", []):
			if typeof(inp) == TYPE_DICTIONARY:
				var mid := str((inp as Dictionary).get("material_id", ""))
				var qty := int((inp as Dictionary).get("quantity", 0))
				add_material(mid, qty)
	active_job = {}
	pipeline_status = "ABORTED"
	save_state()


func save_state() -> void:
	if save_path.is_empty():
		return
	var payload := {
		"raw_stone_stock": raw_stone_stock,
		"inventory": inventory,
	}
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(payload, "  "))
		f.close()


func load_state() -> void:
	if save_path.is_empty() or not FileAccess.file_exists(save_path):
		return
	var f := FileAccess.open(save_path, FileAccess.READ)
	if f == null:
		return
	var txt := f.get_as_text()
	f.close()
	var parsed: Variant = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		return
	var d: Dictionary = parsed
	if d.has("raw_stone_stock"):
		raw_stone_stock = int(d["raw_stone_stock"])
	var inv_raw: Variant = d.get("inventory", {})
	if typeof(inv_raw) == TYPE_DICTIONARY:
		inventory.clear()
		for k in (inv_raw as Dictionary).keys():
			var c := int(inv_raw[k])
			if c > 0:
				inventory[str(k)] = c
