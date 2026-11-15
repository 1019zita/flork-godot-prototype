extends Node2D
class_name FlorkAnimationController

## Flork 通用数据驱动动画控制器
## 基于 AnimationRegistry 自动扫描并注册 `assets/animations/*/manifest.json`，
## 支持非均匀帧时长、loop / one_shot / hold 三种播放模式、priority/interruptible 抢占控制、
## 队列串联 play_sequence、动作事件发送与运行时热重载，不再为单个动作硬编码状态机。

enum PetState {
	IDLE,
	STONE_CUTTING,
	STONE_SHOWCASE,
	RETURN_TRANSITION,
	CUSTOM_ACTION,
}

const DEFAULT_ANIM_ROOT := "res://assets/animations"
const SPRITE_FRAMES_PATH := "res://resources/animations/stone_cutting_frames.tres"
const CUTTING_END_INDEX := 35
const TOTAL_CUTTING_FRAMES := 40

signal state_changed(new_state: int, state_name: String)
signal timeline_frame_changed(global_frame_index: int, anim_name: String, frame_meta: Dictionary)
signal sequence_completed()
signal registry_reloaded(anim_ids: PackedStringArray, errors: PackedStringArray)
signal animation_started(anim_id: String, mode: String, priority: int, interruptible: bool)
signal animation_finished(anim_id: String, reason: String)
signal animation_event(anim_id: String, frame_index: int, event_data: Dictionary)

@onready var sprite: AnimatedSprite2D = $PetSprite

var registry: AnimationRegistry = AnimationRegistry.new()
var current_state: int = PetState.IDLE
var current_animation_id: String = "idle"
var current_playback_mode: String = "loop"
var current_priority: int = 0
var current_interruptible: bool = true

var _sequence_queue: Array[String] = []
var _is_holding: bool = false
var _sequence_start_msec: int = 0
var _active_chain_root_id: String = ""
var _last_emitted_key: String = ""
var _last_local_idx: int = -1
var _loop_cycle: int = 0
var _suppress_frame_signal: bool = false


func _ready() -> void:
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sprite.centered = false
	sprite.position = Vector2.ZERO
	sprite.scale = Vector2(2.0, 2.0)

	sprite.frame_changed.connect(_on_sprite_frame_changed)
	sprite.animation_finished.connect(_on_sprite_animation_finished)

	reload_animation_registry()


func reload_animation_registry(root_dir: String = DEFAULT_ANIM_ROOT) -> bool:
	var ok := registry.scan_directory(root_dir)
	var sf := registry.build_sprite_frames()
	sprite.sprite_frames = sf

	var ids := registry.get_all_ids()
	var errs := registry.get_errors()
	print("[FLORK_G2] registry_loaded ok=%s count=%d ids=%s errors=%d" % [
		str(ok), ids.size(), str(ids), errs.size()
	])
	for err in errs:
		print("[FLORK_G2] registry_error=", err)

	_sequence_queue.clear()
	_is_holding = false
	_active_chain_root_id = ""

	if registry.has_animation("idle"):
		enter_idle()
	elif not ids.is_empty():
		play_animation(ids[0], true)

	registry_reloaded.emit(ids, errs)
	return ok


func enter_idle() -> void:
	_sequence_queue.clear()
	_active_chain_root_id = ""
	if registry.has_animation("idle"):
		_start_animation_internal("idle", false)
	else:
		current_state = PetState.IDLE
		current_animation_id = "idle"
		current_playback_mode = "loop"
		current_priority = 0
		current_interruptible = true
		_is_holding = false
		state_changed.emit(current_state, get_state_name())


func play_animation(anim_id: String, force: bool = false) -> bool:
	if not registry.has_animation(anim_id):
		push_warning("[FlorkAnim] 请求播放不存在的动画: " + anim_id)
		return false

	var next_anim: Dictionary = registry.get_animation(anim_id)
	var next_prio := int(next_anim.get("priority", 0))

	if not force:
		if anim_id == current_animation_id and current_animation_id != "idle" and not _is_holding:
			print("[FLORK_G0] trigger_ignored state=", get_state_name(), " reason=same_action")
			return false
		if current_animation_id != "idle" and not _is_holding and not current_interruptible and next_prio <= current_priority:
			print("[FLORK_G0] trigger_ignored state=", get_state_name(), " reason=non_interruptible")
			return false

	if current_animation_id != "idle" and current_animation_id != anim_id:
		animation_finished.emit(current_animation_id, "preempted")

	_sequence_queue.clear()
	if anim_id == "idle":
		enter_idle()
		return true

	_sequence_start_msec = Time.get_ticks_msec()
	_active_chain_root_id = anim_id
	_start_animation_internal(anim_id, false)
	return true


func play_sequence(anim_ids: Array[String], force: bool = false) -> bool:
	var valid_ids: Array[String] = []
	for aid in anim_ids:
		if registry.has_animation(aid):
			valid_ids.append(aid)
		else:
			push_warning("[FlorkAnim] play_sequence 包含未知动画: " + aid)
	if valid_ids.is_empty():
		return false

	var first_id := valid_ids[0]
	if not play_animation(first_id, force):
		return false
	for i in range(1, valid_ids.size()):
		_sequence_queue.append(valid_ids[i])
	return true


func stop_animation() -> void:
	if current_animation_id != "idle":
		animation_finished.emit(current_animation_id, "stopped")
	enter_idle()


func return_to_idle() -> void:
	stop_animation()


const SHOWCASE_V2_DEFAULT_WEIGHTS: Dictionary = {
	"stone_cutting_v2_showcase_imperial_round": 10.0,
	"stone_cutting_v2_showcase_icy_slice": 18.0,
	"stone_cutting_v2_showcase_split_pair": 22.0,
	"stone_cutting_v2_showcase_windowed_good": 28.0,
	"stone_cutting_v2_showcase_dud_plain": 22.0,
}

var _showcase_v2_weights: Dictionary = SHOWCASE_V2_DEFAULT_WEIGHTS.duplicate()
var _showcase_v2_rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _showcase_v2_rng_seeded: bool = false
var last_sampled_showcase_v2_id: String = ""

const SHOWCASE_V3_DEFAULT_WEIGHTS: Dictionary = {
	"stone_cutting_v3_showcase_imperial_round": 10.0,
	"stone_cutting_v3_showcase_icy_slice": 14.0,
	"stone_cutting_v3_showcase_split_pair": 14.0,
	"stone_cutting_v3_showcase_windowed_good": 16.0,
	"stone_cutting_v3_showcase_dud_plain": 12.0,
	"stone_cutting_v3_showcase_white_mist_jade": 12.0,
	"stone_cutting_v3_showcase_spring_floating_flower": 10.0,
	"stone_cutting_v3_showcase_deep_oldmine": 8.0,
	"stone_cutting_v3_showcase_multifacet_prism": 8.0,
	"stone_cutting_v3_showcase_cracked_mixed": 16.0,
}

var _showcase_v3_weights: Dictionary = SHOWCASE_V3_DEFAULT_WEIGHTS.duplicate()
var _showcase_v3_rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _showcase_v3_rng_seeded: bool = false
var last_sampled_showcase_v3_id: String = ""
var _debug_fixed_showcase_v3_id: String = ""


func trigger_stone_cutting() -> bool:
	return play_animation("stone_cutting", false)


func trigger_stone_cutting_v3() -> bool:
	if not registry.has_animation("stone_cutting_v3_base"):
		return false
	var sampled_id := sample_stone_cutting_v3_showcase()
	if sampled_id.is_empty():
		return play_animation("stone_cutting_v3_base", false)
	var followup := _get_showcase_v3_followup(sampled_id)
	var seq := PackedStringArray(["stone_cutting_v3_base", sampled_id])
	if not followup.is_empty() and registry.has_animation(followup):
		seq.append(followup)
	return play_sequence(seq, false)


func set_showcase_v3_weights(weights: Dictionary) -> void:
	for k in weights.keys():
		_showcase_v3_weights[str(k)] = max(0.0, float(weights[k]))


func set_debug_fixed_showcase_v3(target_id: String) -> void:
	_debug_fixed_showcase_v3_id = str(target_id).strip_edges()


func get_showcase_v3_pool() -> Array[Dictionary]:
	var pool: Array[Dictionary] = []
	var ids: PackedStringArray = PackedStringArray()
	for raw_id in registry.get_all_ids():
		var aid := str(raw_id)
		if aid.begins_with("stone_cutting_v3_showcase_"):
			ids.append(aid)
	ids.sort()
	for aid in ids:
		var anim_meta: Dictionary = registry.get_animation(aid)
		var rmeta: Dictionary = anim_meta.get("result_meta", {}) if typeof(anim_meta.get("result_meta", {})) == TYPE_DICTIONARY else {}
		var w: float = float(_showcase_v3_weights.get(aid, float(rmeta.get("suggested_weight", 10.0))))
		pool.append({
			"anim_id": aid,
			"result_id": str(rmeta.get("result_id", aid.replace("stone_cutting_v3_showcase_", ""))),
			"display_name": str(rmeta.get("display_name", anim_meta.get("display_name", aid))),
			"result_tier": str(rmeta.get("result_tier", "common")),
			"material_type": str(rmeta.get("material_type", "")),
			"cut_type": str(rmeta.get("cut_type", "")),
			"weight": max(0.0, w),
			"followup_animation": _get_showcase_v3_followup(aid),
		})
	return pool


func sample_stone_cutting_v3_showcase() -> String:
	if not _debug_fixed_showcase_v3_id.is_empty():
		var candidate := _debug_fixed_showcase_v3_id
		if not candidate.begins_with("stone_cutting_v3_showcase_"):
			candidate = "stone_cutting_v3_showcase_" + candidate
		if registry.has_animation(candidate):
			last_sampled_showcase_v3_id = candidate
			print("[FLORK_V3] fixed_debug_showcase=%s" % last_sampled_showcase_v3_id)
			return last_sampled_showcase_v3_id

	if not _showcase_v3_rng_seeded:
		_showcase_v3_rng.randomize()
		_showcase_v3_rng_seeded = true
	var pool := get_showcase_v3_pool()
	if pool.is_empty():
		return ""
	var total_weight: float = 0.0
	var active_entries: Array[Dictionary] = []
	for entry in pool:
		var ew: float = float(entry.get("weight", 0.0))
		if ew > 0.0:
			total_weight += ew
			active_entries.append(entry)
	var chosen: Dictionary = pool[pool.size() - 1]
	if total_weight <= 0.0 or active_entries.is_empty():
		chosen = pool[_showcase_v3_rng.randi_range(0, pool.size() - 1)]
	else:
		chosen = active_entries[active_entries.size() - 1]
		var roll: float = _showcase_v3_rng.randf() * total_weight
		var acc: float = 0.0
		for entry in active_entries:
			acc += float(entry.get("weight", 0.0))
			if roll <= acc:
				chosen = entry
				break
	last_sampled_showcase_v3_id = str(chosen.get("anim_id", ""))
	print("[FLORK_V3] sampled_showcase=%s tier=%s weight=%.2f total_pool=%d" % [
		last_sampled_showcase_v3_id,
		str(chosen.get("result_tier", "")),
		float(chosen.get("weight", 0.0)),
		pool.size(),
	])
	return last_sampled_showcase_v3_id


func _get_showcase_v3_followup(showcase_id: String) -> String:
	var meta: Dictionary = registry.get_animation(showcase_id)
	var rmeta: Dictionary = meta.get("result_meta", {}) if typeof(meta.get("result_meta", {})) == TYPE_DICTIONARY else {}
	var followup := str(rmeta.get("followup_animation", "")).strip_edges()
	if not followup.is_empty() and registry.has_animation(followup):
		return followup
	var on_comp := str(meta.get("on_complete", "")).strip_edges()
	if not on_comp.is_empty() and registry.has_animation(on_comp):
		return on_comp
	return "stone_cutting_v3_return" if registry.has_animation("stone_cutting_v3_return") else "idle"


func trigger_stone_cutting_v2() -> bool:
	if not registry.has_animation("stone_cutting_v2_base"):
		return false
	var sampled_id := sample_stone_cutting_v2_showcase()
	if sampled_id.is_empty():
		return play_animation("stone_cutting_v2_base", false)
	var followup := _get_showcase_v2_followup(sampled_id)
	var seq := PackedStringArray(["stone_cutting_v2_base", sampled_id])
	if not followup.is_empty() and registry.has_animation(followup):
		seq.append(followup)
	return play_sequence(seq, false)


func set_showcase_v2_weights(weights: Dictionary) -> void:
	for k in weights.keys():
		_showcase_v2_weights[str(k)] = max(0.0, float(weights[k]))


func get_showcase_v2_pool() -> Array[Dictionary]:
	var pool: Array[Dictionary] = []
	var ids: PackedStringArray = PackedStringArray()
	for raw_id in registry.get_all_ids():
		var aid := str(raw_id)
		if aid.begins_with("stone_cutting_v2_showcase_"):
			ids.append(aid)
	ids.sort()
	for aid in ids:
		var anim_meta: Dictionary = registry.get_animation(aid)
		var rmeta: Dictionary = anim_meta.get("result_meta", {}) if typeof(anim_meta.get("result_meta", {})) == TYPE_DICTIONARY else {}
		var w: float = float(_showcase_v2_weights.get(aid, float(rmeta.get("suggested_weight", 10.0))))
		pool.append({
			"anim_id": aid,
			"result_id": str(rmeta.get("result_id", aid.replace("stone_cutting_v2_showcase_", ""))),
			"display_name": str(rmeta.get("display_name", anim_meta.get("display_name", aid))),
			"result_tier": str(rmeta.get("result_tier", "common")),
			"material_type": str(rmeta.get("material_type", "")),
			"cut_type": str(rmeta.get("cut_type", "")),
			"weight": max(0.0, w),
			"followup_animation": _get_showcase_v2_followup(aid),
		})
	return pool


func sample_stone_cutting_v2_showcase() -> String:
	if not _showcase_v2_rng_seeded:
		_showcase_v2_rng.randomize()
		_showcase_v2_rng_seeded = true
	var pool := get_showcase_v2_pool()
	if pool.is_empty():
		return ""
	var total_weight: float = 0.0
	var active_entries: Array[Dictionary] = []
	for entry in pool:
		var ew: float = float(entry.get("weight", 0.0))
		if ew > 0.0:
			total_weight += ew
			active_entries.append(entry)
	var chosen: Dictionary = pool[pool.size() - 1]
	if total_weight <= 0.0 or active_entries.is_empty():
		chosen = pool[_showcase_v2_rng.randi_range(0, pool.size() - 1)]
	else:
		chosen = active_entries[active_entries.size() - 1]
		var roll: float = _showcase_v2_rng.randf() * total_weight
		var acc: float = 0.0
		for entry in active_entries:
			acc += float(entry.get("weight", 0.0))
			if roll <= acc:
				chosen = entry
				break
	last_sampled_showcase_v2_id = str(chosen.get("anim_id", ""))
	print("[FLORK_V2] sampled_showcase=%s tier=%s weight=%.2f total_pool=%d" % [
		last_sampled_showcase_v2_id,
		str(chosen.get("result_tier", "")),
		float(chosen.get("weight", 0.0)),
		pool.size(),
	])
	return last_sampled_showcase_v2_id


func _get_showcase_v2_followup(showcase_id: String) -> String:
	var meta: Dictionary = registry.get_animation(showcase_id)
	var rmeta: Dictionary = meta.get("result_meta", {}) if typeof(meta.get("result_meta", {})) == TYPE_DICTIONARY else {}
	var followup := str(rmeta.get("followup_animation", "")).strip_edges()
	if not followup.is_empty() and registry.has_animation(followup):
		return followup
	var on_comp := str(meta.get("on_complete", "")).strip_edges()
	if not on_comp.is_empty() and registry.has_animation(on_comp):
		return on_comp
	return "stone_cutting_v2_return" if registry.has_animation("stone_cutting_v2_return") else "idle"


func trigger_primary_action() -> bool:
	if registry.has_animation("stone_cutting_v3_base"):
		return trigger_stone_cutting_v3()
	if registry.has_animation("stone_cutting_v2_base"):
		return trigger_stone_cutting_v2()
	if registry.has_animation("stone_cutting"):
		return play_animation("stone_cutting", false)
	for item in get_ui_animations():
		var aid := str(item.get("id", ""))
		if aid != "idle" and not aid.is_empty():
			return play_animation(aid, false)
	return false


func is_busy() -> bool:
	return current_animation_id != "idle" and not current_interruptible and not _is_holding


func is_animation_playing() -> bool:
	return sprite != null and sprite.is_playing()


func get_available_animations() -> PackedStringArray:
	return registry.get_all_ids()


func get_ui_animations() -> Array[Dictionary]:
	return registry.get_ui_animations()


func get_state_name() -> String:
	match current_state:
		PetState.IDLE:
			return "IDLE"
		PetState.STONE_CUTTING:
			return "STONE_CUTTING"
		PetState.STONE_SHOWCASE:
			return "STONE_SHOWCASE"
		PetState.RETURN_TRANSITION:
			return "RETURN_TRANSITION"
		_:
			return current_animation_id.to_upper()


func get_short_state_name() -> String:
	match current_animation_id:
		"idle":
			return "IDLE"
		"stone_cutting":
			return "CUT"
		"stone_showcase":
			return "SHOW"
		"stone_cutting_return":
			return "RET"
		"stone_cutting_v2_base":
			return "CUT2"
		"stone_cutting_v2_return":
			return "RET2"
		"stone_cutting_v3_base":
			return "CUT3"
		"stone_cutting_v3_return":
			return "RET3"
		_:
			if current_animation_id.begins_with("stone_cutting_v3_showcase_"):
				return "SHOW3"
			if current_animation_id.begins_with("stone_cutting_v2_showcase_"):
				return "SHOW2"
			return current_animation_id.substr(0, 6).to_upper()


func get_current_global_frame() -> int:
	if current_animation_id == "stone_cutting":
		return sprite.frame + 1
	if current_animation_id == "stone_showcase":
		return CUTTING_END_INDEX + sprite.frame + 1
	return sprite.frame + 1


func get_local_frame_index() -> int:
	return sprite.frame + 1


func get_local_frame_count() -> int:
	if sprite == null or sprite.sprite_frames == null:
		return 0
	var sname := StringName(current_animation_id)
	if not sprite.sprite_frames.has_animation(sname):
		return 0
	return sprite.sprite_frames.get_frame_count(sname)


func get_frame_meta(global_index: int) -> Dictionary:
	if current_animation_id == "stone_showcase":
		return registry.get_frame_metadata("stone_showcase", global_index - CUTTING_END_INDEX - 1)
	return registry.get_frame_metadata(current_animation_id, global_index - 1)


func get_sprite() -> AnimatedSprite2D:
	return sprite


func bake_sprite_frames_resource() -> Error:
	registry.scan_directory(DEFAULT_ANIM_ROOT)
	var sf := registry.build_sprite_frames()
	return ResourceSaver.save(sf, SPRITE_FRAMES_PATH)


func _start_animation_internal(anim_id: String, is_chain_step: bool) -> void:
	var anim: Dictionary = registry.get_animation(anim_id)
	if anim.is_empty():
		return

	_is_holding = false
	_last_emitted_key = ""
	_last_local_idx = -1
	_loop_cycle = 0

	current_animation_id = anim_id
	current_playback_mode = str(anim.get("playback_mode", "one_shot"))
	current_priority = int(anim.get("priority", 0))
	current_interruptible = bool(anim.get("interruptible", current_playback_mode == "loop"))
	current_state = _map_state_from_anim(anim_id)

	_apply_animation_scale(anim)
	state_changed.emit(current_state, get_state_name())
	_switch_animation(StringName(anim_id), 0, true)
	animation_started.emit(anim_id, current_playback_mode, current_priority, current_interruptible)

	if anim_id == "stone_cutting":
		print("[FLORK_G0] state=STONE_CUTTING started_msec=", _sequence_start_msec)
	elif anim_id == "stone_showcase":
		print("[FLORK_G0] state=STONE_SHOWCASE elapsed_ms=", Time.get_ticks_msec() - _sequence_start_msec)
	elif anim_id == "stone_cutting_return":
		print("[FLORK_G0] state=RETURN_TRANSITION elapsed_ms=", Time.get_ticks_msec() - _sequence_start_msec)
	elif anim_id != "idle" or not is_chain_step:
		print("[FLORK_G2] anim_started id=%s mode=%s prio=%d interruptible=%s frames=%d" % [
			anim_id, current_playback_mode, current_priority, str(current_interruptible), get_local_frame_count()
		])

	_emit_local_frame(0)


func _apply_animation_scale(anim: Dictionary) -> void:
	var canvas: Vector2i = anim.get("canvas_size", Vector2i(240, 140))
	var logical: Vector2i = anim.get("logical_size", Vector2i(480, 280))
	if canvas.x > 0 and canvas.y > 0 and logical.x > 0 and logical.y > 0:
		sprite.scale = Vector2(float(logical.x) / float(canvas.x), float(logical.y) / float(canvas.y))


func _map_state_from_anim(anim_id: String) -> int:
	match anim_id:
		"idle":
			return PetState.IDLE
		"stone_cutting", "stone_cutting_v2_base", "stone_cutting_v3_base":
			return PetState.STONE_CUTTING
		"stone_showcase":
			return PetState.STONE_SHOWCASE
		"stone_cutting_return", "stone_cutting_v2_return", "stone_cutting_v3_return":
			return PetState.RETURN_TRANSITION
		_:
			if anim_id.begins_with("stone_cutting_v2_showcase_") or anim_id.begins_with("stone_cutting_v3_showcase_"):
				return PetState.STONE_SHOWCASE
			return PetState.CUSTOM_ACTION


func _switch_animation(anim_name: StringName, start_frame: int, autoplay: bool) -> void:
	_suppress_frame_signal = true
	sprite.stop()
	sprite.animation = anim_name
	sprite.frame = start_frame
	if autoplay:
		sprite.play(anim_name)
	_suppress_frame_signal = false


func _on_sprite_frame_changed() -> void:
	if _suppress_frame_signal:
		return
	_emit_local_frame(sprite.frame)


func _emit_local_frame(local_idx: int) -> void:
	if current_playback_mode == "loop" and _last_local_idx >= 0 and local_idx < _last_local_idx:
		_loop_cycle += 1
	_last_local_idx = local_idx

	var key := "%s#%d#%d" % [current_animation_id, _loop_cycle, local_idx]
	if key == _last_emitted_key:
		return
	_last_emitted_key = key

	var meta: Dictionary = registry.get_frame_metadata(current_animation_id, local_idx)
	var global_idx := get_current_global_frame()
	timeline_frame_changed.emit(global_idx, current_animation_id, meta)

	var evs: Array = meta.get("events", [])
	for ev in evs:
		if typeof(ev) == TYPE_DICTIONARY:
			var ev_dict: Dictionary = ev
			animation_event.emit(current_animation_id, local_idx + 1, ev_dict)
			print("[FLORK_EVT] anim=%s frame=F%02d event=%s" % [
				current_animation_id, local_idx + 1, str(ev_dict.get("type", ""))
			])

	if current_animation_id in ["stone_cutting", "stone_showcase", "stone_cutting_return"]:
		var elapsed := Time.get_ticks_msec() - _sequence_start_msec
		var dur := int(meta.get("duration_ms", 125))
		var ev_label := ""
		if not evs.is_empty() and typeof(evs[0]) == TYPE_DICTIONARY:
			ev_label = str((evs[0] as Dictionary).get("type", ""))
		print("[FLORK_G0] anim=%s frame=F%02d dur_ms=%d elapsed_ms=%d label=%s" % [
			current_animation_id, global_idx, dur, elapsed, ev_label
		])


func _on_sprite_animation_finished() -> void:
	if current_playback_mode == "loop":
		return

	if current_playback_mode == "hold":
		var last_idx := maxi(0, get_local_frame_count() - 1)
		_suppress_frame_signal = true
		sprite.stop()
		sprite.frame = last_idx
		_suppress_frame_signal = false
		_is_holding = true
		print("[FLORK_G2] anim_hold_paused id=%s frame=F%02d" % [current_animation_id, last_idx + 1])
		animation_finished.emit(current_animation_id, "hold_paused")
		return

	var finished_id := current_animation_id
	if not _sequence_queue.is_empty():
		var next_q: String = _sequence_queue.pop_front()
		animation_finished.emit(finished_id, "chained")
		_start_animation_internal(next_q, true)
		return

	if finished_id == "stone_cutting_v3_base":
		var sampled_id := sample_stone_cutting_v3_showcase()
		if not sampled_id.is_empty() and registry.has_animation(sampled_id):
			var followup := _get_showcase_v3_followup(sampled_id)
			if not followup.is_empty() and followup != "idle" and registry.has_animation(followup):
				_sequence_queue.append(followup)
			animation_finished.emit(finished_id, "chained")
			_start_animation_internal(sampled_id, true)
			return

	if finished_id == "stone_cutting_v2_base":
		var sampled_id := sample_stone_cutting_v2_showcase()
		if not sampled_id.is_empty() and registry.has_animation(sampled_id):
			var followup := _get_showcase_v2_followup(sampled_id)
			if not followup.is_empty() and followup != "idle" and registry.has_animation(followup):
				_sequence_queue.append(followup)
			animation_finished.emit(finished_id, "chained")
			_start_animation_internal(sampled_id, true)
			return

	var anim_meta: Dictionary = registry.get_animation(finished_id)
	var next_id := str(anim_meta.get("on_complete", "")).strip_edges()
	if not next_id.is_empty() and registry.has_animation(next_id):
		if next_id == "idle":
			var total_elapsed := Time.get_ticks_msec() - _sequence_start_msec
			print("[FLORK_G0] sequence_completed root=%s total_elapsed_ms=%d" % [_active_chain_root_id, total_elapsed])
			animation_finished.emit(finished_id, "completed")
			enter_idle()
			sequence_completed.emit()
		else:
			animation_finished.emit(finished_id, "chained")
			_start_animation_internal(next_id, true)
	else:
		var total_elapsed := Time.get_ticks_msec() - _sequence_start_msec
		print("[FLORK_G0] sequence_completed root=%s total_elapsed_ms=%d" % [_active_chain_root_id, total_elapsed])
		animation_finished.emit(finished_id, "completed")
		enter_idle()
		sequence_completed.emit()
