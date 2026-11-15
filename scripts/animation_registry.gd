class_name AnimationRegistry
extends RefCounted
## 通用数据驱动动画注册表。
## 自动扫描 `assets/animations/*/manifest.json`，校验格式与资源完整性，
## 统一构建 SpriteFrames 与动作元数据索引，无需为新动作修改状态机代码。

const DEFAULT_ROOT_DIR := "res://assets/animations"
const VALID_MODES := ["loop", "one_shot", "hold"]

var _root_dir: String = DEFAULT_ROOT_DIR
var _animations: Dictionary = {}  # id -> Dictionary (已规范化动画定义)
var _errors: PackedStringArray = PackedStringArray()
var _warnings: PackedStringArray = PackedStringArray()


func scan_directory(root_dir: String = DEFAULT_ROOT_DIR) -> bool:
	_root_dir = root_dir.rstrip("/")
	_animations.clear()
	_errors.clear()
	_warnings.clear()

	var abs_root := ProjectSettings.globalize_path(_root_dir)
	var dir := DirAccess.open(abs_root)
	if dir == null:
		dir = DirAccess.open(_root_dir)
	if dir == null:
		_record_error("[AnimationRegistry] 无法打开动画根目录: %s" % _root_dir)
		return false

	var subdirs: PackedStringArray = PackedStringArray()
	dir.list_dir_begin()
	var entry := dir.get_next()
	while entry != "":
		if dir.current_is_dir() and not entry.begins_with("."):
			subdirs.append(entry)
		entry = dir.get_next()
	dir.list_dir_end()
	subdirs.sort()

	var pending_entries: Array[Dictionary] = []
	var seen_ids: Dictionary = {}
	for subdir in subdirs:
		var manifest_path := "%s/%s/manifest.json" % [_root_dir, subdir]
		var abs_manifest := ProjectSettings.globalize_path(manifest_path)
		if not FileAccess.file_exists(abs_manifest) and not FileAccess.file_exists(manifest_path):
			continue
		var parsed := _load_and_validate_manifest(manifest_path, abs_manifest, seen_ids)
		if not parsed.is_empty():
			pending_entries.append(parsed)

	for item in pending_entries:
		var aid: String = item["id"]
		_animations[aid] = item

	_validate_cross_references()
	if not _animations.has("idle"):
		_record_warning("[AnimationRegistry] 未发现 id='idle' 的默认待机动画")

	return _errors.is_empty()


func reload() -> bool:
	return scan_directory(_root_dir)


func has_animation(anim_id: String) -> bool:
	return _animations.has(anim_id)


func get_animation(anim_id: String) -> Dictionary:
	return _animations.get(anim_id, {})


func get_all_ids() -> PackedStringArray:
	var list: Array[Dictionary] = []
	for aid in _animations.keys():
		list.append(_animations[aid])
	list.sort_custom(_sort_anim_entries)
	var ids := PackedStringArray()
	for item in list:
		ids.append(str(item["id"]))
	return ids


func get_ui_animations() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for aid in _animations.keys():
		var item: Dictionary = _animations[aid]
		var trigger: Dictionary = item.get("trigger", {})
		if bool(trigger.get("ui_visible", false)):
			out.append(item)
	out.sort_custom(_sort_anim_entries)
	return out


func get_errors() -> PackedStringArray:
	return _errors


func get_warnings() -> PackedStringArray:
	return _warnings


func get_frame_metadata(anim_id: String, frame_idx: int) -> Dictionary:
	var anim: Dictionary = _animations.get(anim_id, {})
	if anim.is_empty():
		return {}
	var frames: Array = anim.get("frames", [])
	if frame_idx < 0 or frame_idx >= frames.size():
		return {}
	return frames[frame_idx]


func build_sprite_frames() -> SpriteFrames:
	var sf := SpriteFrames.new()
	if sf.has_animation(&"default"):
		sf.remove_animation(&"default")

	for aid in get_all_ids():
		var anim: Dictionary = _animations[aid]
		var anim_name := StringName(aid)
		sf.add_animation(anim_name)
		var base_fps := maxf(float(anim.get("base_fps", 8.0)), 1.0)
		sf.set_animation_speed(anim_name, base_fps)
		sf.set_animation_loop(anim_name, str(anim.get("playback_mode", "one_shot")) == "loop")

		var default_frame_ms := 1000.0 / base_fps
		var frames: Array = anim.get("frames", [])
		for fr in frames:
			var tex: Texture2D = fr.get("texture")
			var dur_ms := float(fr.get("duration_ms", default_frame_ms))
			var rel_dur := maxf(dur_ms / default_frame_ms, 0.05)
			sf.add_frame(anim_name, tex, rel_dur)
	return sf


func _load_and_validate_manifest(manifest_path: String, abs_manifest: String, seen_ids: Dictionary) -> Dictionary:
	var f := FileAccess.open(abs_manifest, FileAccess.READ)
	if f == null:
		f = FileAccess.open(manifest_path, FileAccess.READ)
	if f == null:
		_record_error("[AnimationRegistry] 无法读取 manifest: %s" % manifest_path)
		return {}

	var json_text := f.get_as_text()
	f.close()

	var parsed_var: Variant = JSON.parse_string(json_text)
	if typeof(parsed_var) != TYPE_DICTIONARY:
		_record_error("[AnimationRegistry] JSON 格式无效: %s" % manifest_path)
		return {}

	var data: Dictionary = parsed_var
	var anim_id := str(data.get("id", "")).strip_edges()
	if anim_id.is_empty():
		_record_error("[AnimationRegistry] 缺少有效字段 'id': %s" % manifest_path)
		return {}
	if seen_ids.has(anim_id):
		_record_error("[AnimationRegistry] 重复的动画 id='%s' (来自 %s，与 %s 冲突)" % [anim_id, manifest_path, seen_ids[anim_id]])
		return {}

	var playback_mode := str(data.get("playback_mode", "")).strip_edges()
	if not VALID_MODES.has(playback_mode):
		_record_error("[AnimationRegistry] 动画 '%s' 的 playback_mode 无效 ('%s')，允许值: %s" % [anim_id, playback_mode, str(VALID_MODES)])
		return {}

	var raw_frames: Variant = data.get("frames", [])
	if typeof(raw_frames) != TYPE_ARRAY or (raw_frames as Array).is_empty():
		_record_error("[AnimationRegistry] 动画 '%s' 的 frames 必须为非空数组" % anim_id)
		return {}

	var base_fps := float(data.get("base_fps", 8.0))
	if base_fps <= 0.0:
		_record_error("[AnimationRegistry] 动画 '%s' 的 base_fps (%s) 必须大于 0" % [anim_id, str(base_fps)])
		return {}

	var expected_size := _parse_vec2i(data.get("canvas_size", []), Vector2i(240, 140))
	var logical_size := _parse_vec2i(data.get("logical_size", []), Vector2i(480, 280))
	var anim_dir := manifest_path.get_base_dir()
	var validated_frames: Array[Dictionary] = []
	var total_duration_ms := 0

	var frame_arr: Array = raw_frames
	for i in range(frame_arr.size()):
		if typeof(frame_arr[i]) != TYPE_DICTIONARY:
			_record_error("[AnimationRegistry] 动画 '%s' 第 %d 帧定义必须为对象" % [anim_id, i + 1])
			return {}
		var fr: Dictionary = frame_arr[i]
		var rel_file := str(fr.get("file", "")).strip_edges()
		if rel_file.is_empty():
			_record_error("[AnimationRegistry] 动画 '%s' 第 %d 帧缺少 file 字段" % [anim_id, i + 1])
			return {}

		var dur_val: Variant = fr.get("duration_ms", 0)
		if (typeof(dur_val) != TYPE_INT and typeof(dur_val) != TYPE_FLOAT) or float(dur_val) <= 0.0:
			_record_error("[AnimationRegistry] 动画 '%s' 第 %d 帧 duration_ms=%s 无效（必须 > 0）" % [anim_id, i + 1, str(dur_val)])
			return {}
		var duration_ms := int(round(float(dur_val)))

		var resolved_res := _resolve_frame_path(anim_dir, rel_file)
		if resolved_res.is_empty():
			_record_error("[AnimationRegistry] 动画 '%s' 第 %d 帧路径越界或非法: %s" % [anim_id, i + 1, rel_file])
			return {}

		var tex := _load_texture_safe(resolved_res)
		if tex == null:
			_record_error("[AnimationRegistry] 动画 '%s' 第 %d 帧缺少图片资源: %s" % [anim_id, i + 1, resolved_res])
			return {}

		if expected_size.x > 0 and expected_size.y > 0:
			if tex.get_width() != expected_size.x or tex.get_height() != expected_size.y:
				_record_error(
					"[AnimationRegistry] 动画 '%s' 第 %d 帧尺寸不匹配 (%dx%d != %dx%d): %s"
					% [anim_id, i + 1, tex.get_width(), tex.get_height(), expected_size.x, expected_size.y, resolved_res]
				)
				return {}

		var norm_events := _normalize_events(fr.get("events", []))
		total_duration_ms += duration_ms
		validated_frames.append({
			"index": i + 1,
			"file": rel_file,
			"res_path": resolved_res,
			"duration_ms": duration_ms,
			"phase": str(fr.get("phase", "")),
			"events": norm_events,
			"texture": tex,
		})

	seen_ids[anim_id] = manifest_path
	var raw_trigger: Dictionary = data.get("trigger", {}) if typeof(data.get("trigger", {})) == TYPE_DICTIONARY else {}
	var trigger := {
		"type": str(raw_trigger.get("type", "manual")),
		"hotkey": str(raw_trigger.get("hotkey", "")),
		"ui_visible": bool(raw_trigger.get("ui_visible", playback_mode != "one_shot" or anim_id == "stone_cutting")),
		"order": int(raw_trigger.get("order", 100)),
	}

	return {
		"schema_version": str(data.get("schema_version", "1.0")),
		"id": anim_id,
		"display_name": str(data.get("display_name", anim_id)),
		"description": str(data.get("description", "")),
		"manifest_path": manifest_path,
		"folder": anim_dir.get_file(),
		"playback_mode": playback_mode,
		"base_fps": base_fps,
		"priority": int(data.get("priority", 0)),
		"interruptible": bool(data.get("interruptible", playback_mode == "loop")),
		"on_complete": str(data.get("on_complete", "")).strip_edges(),
		"canvas_size": expected_size,
		"logical_size": logical_size,
		"anchor": str(data.get("anchor", "bottom_center")),
		"trigger": trigger,
		"total_duration_ms": total_duration_ms,
		"frames": validated_frames,
		"result_meta": data.get("result_meta", {}) if typeof(data.get("result_meta", {})) == TYPE_DICTIONARY else {},
	}


func _validate_cross_references() -> void:
	var invalid_ids: PackedStringArray = PackedStringArray()
	for aid in _animations.keys():
		var item: Dictionary = _animations[aid]
		var target := str(item.get("on_complete", ""))
		if not target.is_empty() and not _animations.has(target):
			_record_error("[AnimationRegistry] 动画 '%s' 的 on_complete='%s' 目标不存在" % [aid, target])
			invalid_ids.append(str(aid))
	for bad_id in invalid_ids:
		_animations.erase(bad_id)


func _resolve_frame_path(anim_dir: String, rel_file: String) -> String:
	var clean_rel := rel_file.replace("\\", "/")
	if clean_rel.is_empty() or clean_rel.begins_with("/") or clean_rel.contains(":"):
		return ""
	var joined := "%s/%s" % [anim_dir, clean_rel]
	var simplified := joined.simplify_path()
	# 限定引用路径落在当前扫描根的同级资产目录下（支持 ../stone_cutting/... 但拒绝逃逸至项目外）
	var root_prefix := _root_dir.simplify_path()
	if not simplified.begins_with(root_prefix + "/") and not simplified.begins_with("res://assets/"):
		return ""
	return simplified


func _load_texture_safe(res_path: String) -> Texture2D:
	var abs_path := ProjectSettings.globalize_path(res_path)
	if FileAccess.file_exists(abs_path):
		var img := Image.load_from_file(abs_path)
		if img != null and not img.is_empty():
			return ImageTexture.create_from_image(img)
	if ResourceLoader.exists(res_path):
		var loaded := ResourceLoader.load(res_path)
		if loaded is Texture2D:
			return loaded
	return null


func _normalize_events(raw_events: Variant) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if typeof(raw_events) != TYPE_ARRAY:
		return out
	for ev in raw_events:
		if typeof(ev) == TYPE_STRING:
			var t := str(ev).strip_edges()
			if not t.is_empty():
				out.append({"type": t})
		elif typeof(ev) == TYPE_DICTIONARY:
			var d: Dictionary = (ev as Dictionary).duplicate(true)
			if not str(d.get("type", "")).is_empty():
				out.append(d)
	return out


func _parse_vec2i(raw_arr: Variant, fallback: Vector2i) -> Vector2i:
	if typeof(raw_arr) == TYPE_ARRAY and (raw_arr as Array).size() >= 2:
		return Vector2i(int(raw_arr[0]), int(raw_arr[1]))
	return fallback


func _sort_anim_entries(a: Dictionary, b: Dictionary) -> bool:
	var oa := int((a.get("trigger", {}) as Dictionary).get("order", 100))
	var ob := int((b.get("trigger", {}) as Dictionary).get("order", 100))
	if oa != ob:
		return oa < ob
	return str(a.get("id", "")) < str(b.get("id", ""))


func _record_error(msg: String) -> void:
	_errors.append(msg)
	push_error(msg)


func _record_warning(msg: String) -> void:
	_warnings.append(msg)
	push_warning(msg)
