extends Node
class_name FlorkInteractionController

## 交互与鼠标穿透控制器：
## 1. 基于像素 Alpha 极值点求凸包（带 4px 安全外扩），通过 DisplayServer.window_set_mouse_passthrough
##    实现“角色与工作台区接收点击/拖拽，外部透明区直接穿透到底层桌面/应用”。
## 2. 支持点击触发切石头、左键拖拽移动窗口（不影响动画连续播放）、右键原生菜单与热键测试切换。

enum PassthroughMode {
	SILHOUETTE_AUTO,  # 默认：仅角色/桌面（及开启中的测试条）接收鼠标，其余完全穿透
	FULL_WINDOW_DEBUG # 调试关闭穿透：整窗 480x280 均可点
}

const DRAG_THRESHOLD_PX := 5.0
const ALPHA_THRESHOLD := 0.08
const POLYGON_PADDING_PX := 4.0

signal passthrough_mode_changed(mode: int)
signal context_menu_requested(screen_pos: Vector2i)
signal hud_toggle_requested()

var passthrough_mode: int = PassthroughMode.SILHOUETTE_AUTO
var _anim_controller: FlorkAnimationController
var _pet_window: Node
var _hud_rect_provider: Callable

var _polygons_by_anim: Dictionary = {} # anim_id -> PackedVector2Array
var _action_union_polygon: PackedVector2Array = PackedVector2Array()
var _active_polygon: PackedVector2Array = PackedVector2Array()

var _press_active: bool = false
var _dragging: bool = false
var _drag_start_mouse_screen: Vector2i = Vector2i.ZERO
var _drag_start_window_pos: Vector2i = Vector2i.ZERO
var _last_applied_win_pos: Vector2i = Vector2i(-99999, -99999)

func setup(anim_controller: FlorkAnimationController, pet_window: Node, hud_rect_provider: Callable) -> void:
	_anim_controller = anim_controller
	_pet_window = pet_window
	_hud_rect_provider = hud_rect_provider

	_precompute_polygons()
	_anim_controller.state_changed.connect(_on_anim_state_changed)
	_anim_controller.registry_reloaded.connect(_on_registry_reloaded)
	apply_passthrough()

func _process(_delta: float) -> void:
	# 重要：Windows 上 SetWindowRgn 轮廓在窗口位移后需按当前状态刷新
	var win := get_window()
	if win == null:
		return
	if win.position != _last_applied_win_pos and passthrough_mode == PassthroughMode.SILHOUETTE_AUTO:
		_last_applied_win_pos = win.position
		refresh_passthrough()

func _precompute_polygons() -> void:
	_polygons_by_anim.clear()
	_action_union_polygon = PackedVector2Array()

	var sprite := _anim_controller.get_sprite()
	var sf := sprite.sprite_frames
	if sf == null:
		return
	var t0 := Time.get_ticks_usec()
	var all_action_pts: Array[Vector2] = []
	var ids := _anim_controller.get_available_animations()

	for aid in ids:
		var sname := StringName(aid)
		if not sf.has_animation(sname):
			continue
		var anim_def: Dictionary = _anim_controller.registry.get_animation(aid)
		var canvas: Vector2i = anim_def.get("canvas_size", Vector2i(240, 140))
		var logical: Vector2i = anim_def.get("logical_size", Vector2i(480, 280))
		var anim_scale := Vector2(
			float(logical.x) / maxf(1.0, float(canvas.x)),
			float(logical.y) / maxf(1.0, float(canvas.y))
		)

		var images: Array[Image] = []
		var fcount := sf.get_frame_count(sname)
		for i in range(fcount):
			var tex := sf.get_frame_texture(sname, i)
			if tex != null:
				images.append(tex.get_image())
		if not images.is_empty():
			var hull := _build_convex_hull_for_images(images, anim_scale)
			_polygons_by_anim[aid] = hull
			if aid != "idle":
				for p in hull:
					all_action_pts.append(p)

	if all_action_pts.size() >= 3:
		_action_union_polygon = _convex_hull(all_action_pts)

	var idle_pts := (_polygons_by_anim.get("idle", PackedVector2Array()) as PackedVector2Array).size()
	var cost_ms := float(Time.get_ticks_usec() - t0) / 1000.0
	print("[FLORK_G0] passthrough_hull_baked cost_ms=%.2f anims=%d idle_pts=%d union_pts=%d" % [
		cost_ms, _polygons_by_anim.size(), idle_pts, _action_union_polygon.size()
	])

func _build_convex_hull_for_images(images: Array[Image], sprite_scale: Vector2) -> PackedVector2Array:
	if images.is_empty():
		return PackedVector2Array()
	var first := images[0]
	var w := first.get_width()
	var h := first.get_height()

	# 行扫描极值优化：每一行只取最左与最右不透明像素，求得完全等价的外凸包，仅需 < 2ms
	var row_min_x := PackedInt32Array()
	var row_max_x := PackedInt32Array()
	row_min_x.resize(h)
	row_max_x.resize(h)
	for y in range(h):
		row_min_x[y] = w
		row_max_x[y] = -1

	for img in images:
		if img == null:
			continue
		if img.is_compressed():
			img.decompress()
		for y in range(h):
			for x in range(w):
				if img.get_pixel(x, y).a >= ALPHA_THRESHOLD:
					if x < row_min_x[y]:
						row_min_x[y] = x
					if x > row_max_x[y]:
						row_max_x[y] = x

	var pts: Array[Vector2] = []
	for y in range(h):
		if row_max_x[y] >= row_min_x[y]:
			pts.append(Vector2(float(row_min_x[y]) * sprite_scale.x, float(y) * sprite_scale.y))
			if row_max_x[y] != row_min_x[y]:
				pts.append(Vector2(float(row_max_x[y] + 1) * sprite_scale.x, float(y) * sprite_scale.y))
			pts.append(Vector2(float(row_min_x[y]) * sprite_scale.x, float(y + 1) * sprite_scale.y))
			pts.append(Vector2(float(row_max_x[y] + 1) * sprite_scale.x, float(y + 1) * sprite_scale.y))

	if pts.is_empty():
		return PackedVector2Array()
	return _pad_polygon(_convex_hull(pts), POLYGON_PADDING_PX)

func _add_hud_corners_if_visible(base_poly: PackedVector2Array) -> PackedVector2Array:
	if not _hud_rect_provider.is_valid():
		return base_poly
	var hud_rect: Rect2 = _hud_rect_provider.call()
	if hud_rect.size.x <= 0.0 or hud_rect.size.y <= 0.0:
		return base_poly
	var pts: Array[Vector2] = []
	for p in base_poly:
		pts.append(p)
	pts.append(hud_rect.position + Vector2(-2, -2))
	pts.append(hud_rect.position + Vector2(hud_rect.size.x + 2, -2))
	pts.append(hud_rect.position + Vector2(hud_rect.size.x + 2, hud_rect.size.y + 2))
	pts.append(hud_rect.position + Vector2(-2, hud_rect.size.y + 2))
	return _convex_hull(pts)

func _convex_hull(pts: Array[Vector2]) -> PackedVector2Array:
	if pts.size() <= 2:
		return PackedVector2Array(pts)
	var arr := pts.duplicate()
	arr.sort_custom(func(a: Vector2, b: Vector2) -> bool:
		if a.x != b.x:
			return a.x < b.x
		return a.y < b.y
	)
	var lower: Array[Vector2] = []
	for p in arr:
		while lower.size() >= 2 and _cross(lower[lower.size() - 2], lower[lower.size() - 1], p) <= 0.0:
			lower.pop_back()
		lower.append(p)
	var upper: Array[Vector2] = []
	for i in range(arr.size() - 1, -1, -1):
		var p: Vector2 = arr[i]
		while upper.size() >= 2 and _cross(upper[upper.size() - 2], upper[upper.size() - 1], p) <= 0.0:
			upper.pop_back()
		upper.append(p)
	lower.pop_back()
	upper.pop_back()
	var hull := PackedVector2Array()
	for p in lower:
		hull.append(p)
	for p in upper:
		hull.append(p)
	return hull

func _cross(o: Vector2, a: Vector2, b: Vector2) -> float:
	return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x)

func _pad_polygon(poly: PackedVector2Array, margin: float) -> PackedVector2Array:
	if poly.is_empty():
		return poly
	var center := Vector2.ZERO
	for p in poly:
		center += p
	center /= float(poly.size())
	var win_size := Vector2(get_window().size)
	var out := PackedVector2Array()
	for p in poly:
		var dir := (p - center)
		var dist := dir.length()
		var shifted := p + (dir / dist * margin if dist > 0.001 else Vector2.ZERO)
		shifted.x = clampf(shifted.x, 0.0, win_size.x)
		shifted.y = clampf(shifted.y, 0.0, win_size.y)
		out.append(shifted)
	return out

func _on_anim_state_changed(_new_state: int, _state_name: String) -> void:
	apply_passthrough()

func _on_registry_reloaded(_anim_ids: PackedStringArray, _errors: PackedStringArray) -> void:
	_precompute_polygons()
	apply_passthrough()

func apply_passthrough() -> void:
	var win := get_window()
	if win == null:
		return
	var wid := win.get_window_id()
	if passthrough_mode == PassthroughMode.FULL_WINDOW_DEBUG:
		_active_polygon = PackedVector2Array()
		DisplayServer.window_set_mouse_passthrough(_active_polygon, wid)
		win.mouse_passthrough_polygon = _active_polygon
		print("[FLORK_G0] passthrough=DISABLED_DEBUG_FULL_WINDOW")
		return

	var base_poly: PackedVector2Array
	var aid := _anim_controller.current_animation_id
	if aid in ["stone_cutting", "stone_showcase", "stone_cutting_return"] and _action_union_polygon.size() >= 3:
		base_poly = _action_union_polygon
	elif _polygons_by_anim.has(aid):
		base_poly = _polygons_by_anim[aid]
	elif not _action_union_polygon.is_empty():
		base_poly = _action_union_polygon
	else:
		base_poly = _polygons_by_anim.get("idle", PackedVector2Array())

	_active_polygon = _add_hud_corners_if_visible(base_poly)
	if _active_polygon.size() >= 3:
		DisplayServer.window_set_mouse_passthrough(_active_polygon, wid)
		win.mouse_passthrough_polygon = _active_polygon
		_last_applied_win_pos = win.position
		print("[FLORK_G0] passthrough=SILHOUETTE_AUTO pts=%d state=%s" % [
			_active_polygon.size(), _anim_controller.get_state_name()
		])

func refresh_passthrough() -> void:
	if passthrough_mode != PassthroughMode.SILHOUETTE_AUTO or _active_polygon.size() < 3:
		return
	var win := get_window()
	if win == null:
		return
	DisplayServer.window_set_mouse_passthrough(_active_polygon, win.get_window_id())
	win.mouse_passthrough_polygon = _active_polygon

func toggle_passthrough_mode() -> int:
	if passthrough_mode == PassthroughMode.SILHOUETTE_AUTO:
		passthrough_mode = PassthroughMode.FULL_WINDOW_DEBUG
	else:
		passthrough_mode = PassthroughMode.SILHOUETTE_AUTO
	apply_passthrough()
	passthrough_mode_changed.emit(passthrough_mode)
	return passthrough_mode

func get_passthrough_mode_label() -> String:
	return "轮廓穿透" if passthrough_mode == PassthroughMode.SILHOUETTE_AUTO else "整窗调试"

func is_point_inside_active_polygon(local_pt: Vector2) -> bool:
	if passthrough_mode == PassthroughMode.FULL_WINDOW_DEBUG:
		return Rect2(Vector2.ZERO, Vector2(get_window().size)).has_point(local_pt)
	if _active_polygon.size() < 3:
		return false
	return Geometry2D.is_point_in_polygon(local_pt, _active_polygon)

func get_active_polygon() -> PackedVector2Array:
	return _active_polygon

func get_polygon_for_animation(anim_id: String) -> PackedVector2Array:
	return _polygons_by_anim.get(anim_id, PackedVector2Array())

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
				if _is_point_in_hud(mb.position):
					return
				_press_active = true
				_dragging = false
				_drag_start_mouse_screen = DisplayServer.mouse_get_position()
				_drag_start_window_pos = get_window().position
			elif _press_active:
				var was_dragging := _dragging
				_press_active = false
				_dragging = false
				if not was_dragging:
					_anim_controller.trigger_primary_action()
				else:
					refresh_passthrough()
		elif mb.button_index == MOUSE_BUTTON_RIGHT and mb.pressed:
			context_menu_requested.emit(DisplayServer.mouse_get_position())
	elif event is InputEventMouseMotion and _press_active:
		var cur_mouse := DisplayServer.mouse_get_position()
		var delta := cur_mouse - _drag_start_mouse_screen
		if not _dragging and Vector2(delta).length() > DRAG_THRESHOLD_PX:
			_dragging = true
			print("[FLORK_G0] drag_started state=", _anim_controller.get_state_name())
		if _dragging and _pet_window != null:
			_pet_window.move_to_screen_pos(_drag_start_window_pos + delta)
			refresh_passthrough()

func _input(event: InputEvent) -> void:
	if event is InputEventKey:
		var ke := event as InputEventKey
		if ke.pressed and not ke.echo:
			match ke.keycode:
				KEY_SPACE, KEY_C:
					_anim_controller.trigger_primary_action()
					get_viewport().set_input_as_handled()
				KEY_P:
					toggle_passthrough_mode()
					get_viewport().set_input_as_handled()
				KEY_T:
					hud_toggle_requested.emit()
					get_viewport().set_input_as_handled()
				KEY_H:
					if _pet_window != null:
						_pet_window.toggle_visibility()
					get_viewport().set_input_as_handled()
				KEY_F:
					if _pet_window != null:
						_pet_window.toggle_no_focus()
					get_viewport().set_input_as_handled()
				KEY_R:
					if _pet_window != null:
						_pet_window.reset_window_position()
					get_viewport().set_input_as_handled()
				KEY_ESCAPE:
					get_tree().quit()
				_:
					if _try_trigger_manifest_hotkey(ke):
						get_viewport().set_input_as_handled()

func _try_trigger_manifest_hotkey(ke: InputEventKey) -> bool:
	var key_str := OS.get_keycode_string(ke.keycode).to_upper()
	if key_str.is_empty():
		return false
	for aid in _anim_controller.get_available_animations():
		var anim: Dictionary = _anim_controller.registry.get_animation(aid)
		var trigger: Dictionary = anim.get("trigger", {})
		var hk := str(trigger.get("hotkey", "")).strip_edges().to_upper()
		if not hk.is_empty() and hk == key_str:
			return _anim_controller.play_animation(aid, false)
	return false

func _is_point_in_hud(pt: Vector2) -> bool:
	if not _hud_rect_provider.is_valid():
		return false
	var rect: Rect2 = _hud_rect_provider.call()
	return rect.size.x > 0.0 and rect.size.y > 0.0 and rect.has_point(pt)
