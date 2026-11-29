extends Node2D
class_name FlorkPetWindow

## 主桌宠窗口与总协调控制器：
## 1. 建立无边框、逐像素透明、始终置顶、默认不抢占键盘焦点的 Windows 桌宠窗口；
## 2. 基于 FlorkAnimationController / AnimationRegistry 动态构建 HUD 动作按钮与右键/托盘菜单；
## 3. 保留完整 G0 启动参数 (--clean-pet / --bake-frames / --auto-cut / --dump-frames=)。

const MENU_RELOAD := 1
const MENU_TOGGLE_PASSTHROUGH := 2
const MENU_TOGGLE_HUD := 3
const MENU_TOGGLE_NO_FOCUS := 4
const MENU_TOGGLE_VISIBLE := 5
const MENU_RESET_POS := 6
const MENU_QUIT := 7
const MENU_CRAFT_CUT := 20
const MENU_CRAFT_GRANT_DEMO := 21
const MENU_ANIM_BASE := 1000
const MENU_CRAFT_RECIPE_BASE := 2000

@onready var pet_scene: FlorkAnimationController = $PetScene
@onready var interaction: FlorkInteractionController = $InteractionController
@onready var hud_panel: PanelContainer = $HudLayer/HudPanel
@onready var anim_buttons_box: HBoxContainer = $HudLayer/HudPanel/Margin/HBox/AnimButtons
@onready var btn_reload: Button = $HudLayer/HudPanel/Margin/HBox/BtnReload
@onready var lbl_status: Label = $HudLayer/HudPanel/Margin/HBox/LblStatus
@onready var btn_pass: Button = $HudLayer/HudPanel/Margin/HBox/BtnPass
@onready var btn_hide: Button = $HudLayer/HudPanel/Margin/HBox/BtnHide
@onready var btn_collapse: Button = $HudLayer/HudPanel/Margin/HBox/BtnCollapse
@onready var context_menu: PopupMenu = $ContextMenu

var _no_focus_enabled: bool = true
var _hud_visible: bool = true
var _is_clean_pet: bool = false
var _pet_hidden: bool = false
var _saved_pos_before_hide: Vector2i = Vector2i.ZERO
var _has_saved_pos: bool = false
var _tray_icon: StatusIndicator
var _tray_menu: PopupMenu
var _craft_submenu_ctx: PopupMenu
var _craft_submenu_tray: PopupMenu
var _dump_dir: String = ""
var _anim_button_map: Dictionary = {}  # anim_id -> Button
var _menu_id_to_anim: Dictionary = {}  # int -> anim_id
var _craft_menu_id_to_recipe: Dictionary = {}  # int -> recipe_id

var crafting_catalog := CraftingCatalogLoader.new()
var crafting_state: CraftingState
var crafting_orchestrator := CraftingOrchestrator.new()


func _ready() -> void:
	_setup_window_flags()
	_setup_initial_position()
	_setup_hud()
	_setup_crafting()
	_setup_menus_and_tray()

	interaction.setup(pet_scene, self, _get_hud_rect)
	interaction.passthrough_mode_changed.connect(_on_passthrough_changed)
	interaction.context_menu_requested.connect(_on_context_menu_requested)
	interaction.hud_toggle_requested.connect(toggle_hud)

	pet_scene.state_changed.connect(_on_state_changed)
	pet_scene.timeline_frame_changed.connect(_on_frame_changed)
	pet_scene.registry_reloaded.connect(_on_registry_reloaded)

	_rebuild_anim_buttons()
	_populate_menu(context_menu)
	_populate_menu(_tray_menu)
	_refresh_ui()
	_apply_cli_overrides()

	print("[FLORK_G0] window_ready size=%s pos=%s transparent_bg=%s transparent=%s borderless=%s top=%s no_focus=%s" % [
		str(get_window().size),
		str(get_window().position),
		str(get_tree().get_root().transparent_bg),
		str(DisplayServer.window_get_flag(DisplayServer.WINDOW_FLAG_TRANSPARENT)),
		str(DisplayServer.window_get_flag(DisplayServer.WINDOW_FLAG_BORDERLESS)),
		str(DisplayServer.window_get_flag(DisplayServer.WINDOW_FLAG_ALWAYS_ON_TOP)),
		str(DisplayServer.window_get_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS)),
	])


func _setup_window_flags() -> void:
	var win := get_window()
	get_tree().get_root().transparent_bg = true
	win.gui_embed_subwindows = false
	win.size = Vector2i(480, 280)
	win.borderless = true
	win.transparent = true
	win.always_on_top = true
	win.unfocusable = _no_focus_enabled

	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true, win.get_window_id())
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_TRANSPARENT, true, win.get_window_id())
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_ALWAYS_ON_TOP, true, win.get_window_id())
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, _no_focus_enabled, win.get_window_id())


func _setup_initial_position() -> void:
	reset_window_position()


func reset_window_position() -> void:
	var scr := DisplayServer.get_keyboard_focus_screen()
	var usable := DisplayServer.screen_get_usable_rect(scr)
	var win := get_window()
	var target := Vector2i(
		usable.position.x + usable.size.x - win.size.x - 40,
		usable.position.y + usable.size.y - win.size.y - 24
	)
	win.position = _clamp_to_screen(target)
	if interaction != null:
		interaction.refresh_passthrough()


func move_to_screen_pos(pos: Vector2i) -> void:
	get_window().position = _clamp_to_screen(pos)


func _clamp_to_screen(pos: Vector2i) -> Vector2i:
	var scr := DisplayServer.window_get_current_screen(get_window().get_window_id())
	var s_pos := DisplayServer.screen_get_position(scr)
	var s_size := DisplayServer.screen_get_size(scr)
	var w_size := get_window().size
	var min_x := s_pos.x - 40
	var max_x := s_pos.x + s_size.x - w_size.x + 40
	var min_y := s_pos.y - 30
	var max_y := s_pos.y + s_size.y - w_size.y + 30
	return Vector2i(clampi(pos.x, min_x, max_x), clampi(pos.y, min_y, max_y))


func _setup_hud() -> void:
	btn_reload.pressed.connect(func() -> void:
		pet_scene.reload_animation_registry()
	)
	btn_pass.pressed.connect(func() -> void:
		interaction.toggle_passthrough_mode()
	)
	btn_hide.pressed.connect(func() -> void:
		set_pet_hidden(true)
	)
	btn_collapse.pressed.connect(func() -> void:
		set_hud_visible(false)
	)
	hud_panel.resized.connect(func() -> void:
		if _hud_visible and interaction != null:
			interaction.apply_passthrough()
	)
	hud_panel.visible = _hud_visible


func _rebuild_anim_buttons() -> void:
	_anim_button_map.clear()
	for child in anim_buttons_box.get_children():
		anim_buttons_box.remove_child(child)
		child.queue_free()

	for item in pet_scene.get_ui_animations():
		var aid := str(item.get("id", ""))
		var dname := str(item.get("display_name", aid))
		var btn := Button.new()
		btn.name = "BtnAnim_%s" % aid
		btn.focus_mode = Control.FOCUS_NONE
		btn.add_theme_font_size_override("font_size", 10)
		btn.text = dname
		btn.tooltip_text = "%s (%s)" % [dname, aid]
		btn.pressed.connect(_on_anim_button_pressed.bind(aid))
		anim_buttons_box.add_child(btn)
		_anim_button_map[aid] = btn


func _on_anim_button_pressed(anim_id: String) -> void:
	set_pet_hidden(false)
	pet_scene.play_animation(anim_id, false)


func _setup_crafting() -> void:
	crafting_catalog.load_from_files()
	crafting_state = CraftingState.new(CraftingState.DEFAULT_SAVE_PATH)
	crafting_orchestrator.setup(pet_scene, crafting_catalog, crafting_state)


func _setup_menus_and_tray() -> void:
	context_menu.id_pressed.connect(_on_menu_id_pressed)
	_craft_submenu_ctx = PopupMenu.new()
	_craft_submenu_ctx.name = "CraftSubmenuCtx"
	_craft_submenu_ctx.id_pressed.connect(_on_craft_submenu_pressed)
	context_menu.add_child(_craft_submenu_ctx)

	_tray_menu = PopupMenu.new()
	_tray_menu.name = "TrayMenu"
	_tray_menu.id_pressed.connect(_on_menu_id_pressed)
	add_child(_tray_menu)
	_craft_submenu_tray = PopupMenu.new()
	_craft_submenu_tray.name = "CraftSubmenuTray"
	_craft_submenu_tray.id_pressed.connect(_on_craft_submenu_pressed)
	_tray_menu.add_child(_craft_submenu_tray)

	_tray_icon = StatusIndicator.new()
	_tray_icon.name = "FlorkTrayIndicator"
	_tray_icon.tooltip = "Flork 像素桌宠 (左键显隐 / 右键菜单)"
	var tray_tex := ResourceLoader.load("res://assets/characters/locked/flork_locked_idle.png")
	if tray_tex is Texture2D:
		_tray_icon.icon = tray_tex
	_tray_icon.pressed.connect(_on_tray_pressed)
	add_child(_tray_icon)
	_tray_icon.menu = _tray_menu.get_path()


func _populate_menu(menu: PopupMenu) -> void:
	if menu == null:
		return
	menu.clear()
	_menu_id_to_anim.clear()

	menu.add_item("🪨 赌石开料 (入库模式)", MENU_CRAFT_CUT)
	var sub := _craft_submenu_ctx if menu == context_menu else _craft_submenu_tray
	if sub != null:
		menu.add_submenu_node_item("🎒 玉料仓库与加工", sub)
	menu.add_separator()

	var ui_anims := pet_scene.get_ui_animations()
	for idx in range(ui_anims.size()):
		var item: Dictionary = ui_anims[idx]
		var aid := str(item.get("id", ""))
		var dname := str(item.get("display_name", aid))
		var hk := str((item.get("trigger", {}) as Dictionary).get("hotkey", ""))
		var label := "▶ %s (%s)" % [dname, aid]
		if not hk.is_empty():
			label += " [%s]" % hk
		var mid := MENU_ANIM_BASE + idx
		menu.add_item(label, mid)
		_menu_id_to_anim[mid] = aid

	menu.add_separator()
	menu.add_item("🔄 重载动画注册表", MENU_RELOAD)
	menu.add_item("🖱️ 切换穿透模式 (P)", MENU_TOGGLE_PASSTHROUGH)
	menu.add_item("🎛️ 显示/收起测试栏 (T)", MENU_TOGGLE_HUD)
	menu.add_item("⌨️ 切换热键聚焦模式 (F)", MENU_TOGGLE_NO_FOCUS)
	menu.add_item("👁️ 隐藏 / 恢复桌宠 (H)", MENU_TOGGLE_VISIBLE)
	menu.add_item("📍 重置位置 (R)", MENU_RESET_POS)
	menu.add_separator()
	menu.add_item("❌ 退出", MENU_QUIT)


func _sync_menu_labels(menu: PopupMenu) -> void:
	if menu == null:
		return
	var busy := pet_scene.is_busy()
	for mid in _menu_id_to_anim.keys():
		var aid: String = _menu_id_to_anim[mid]
		var m_idx := menu.get_item_index(mid)
		if m_idx < 0:
			continue
		var anim_def: Dictionary = pet_scene.registry.get_animation(aid)
		var dname := str(anim_def.get("display_name", aid))
		var prio := int(anim_def.get("priority", 0))
		var blocked := busy and prio <= pet_scene.current_priority
		menu.set_item_disabled(m_idx, blocked)
		if pet_scene.current_animation_id == aid and aid != "idle":
			menu.set_item_text(m_idx, "⏳ %s (播放中...)" % dname)
		else:
			menu.set_item_text(m_idx, "▶ %s (%s)" % [dname, aid])

	var pass_idx := menu.get_item_index(MENU_TOGGLE_PASSTHROUGH)
	if pass_idx >= 0:
		menu.set_item_text(pass_idx, "🖱️ 穿透: " + interaction.get_passthrough_mode_label() + " (切换)")
	var hud_idx := menu.get_item_index(MENU_TOGGLE_HUD)
	if hud_idx >= 0:
		menu.set_item_text(hud_idx, "🎛️ 收起测试栏 (T)" if _hud_visible else "🎛️ 显示测试栏 (T)")
	var nf_idx := menu.get_item_index(MENU_TOGGLE_NO_FOCUS)
	if nf_idx >= 0:
		menu.set_item_text(nf_idx, "⌨️ 焦点: 不抢占(默认)" if _no_focus_enabled else "⌨️ 焦点: 允许热键")
	var vis_idx := menu.get_item_index(MENU_TOGGLE_VISIBLE)
	if vis_idx >= 0:
		menu.set_item_text(vis_idx, "👁️ 恢复显示桌宠" if _pet_hidden else "👁️ 隐藏桌宠 (H)")

	var cut_idx := menu.get_item_index(MENU_CRAFT_CUT)
	if cut_idx >= 0:
		menu.set_item_disabled(cut_idx, busy)
	var sub := _craft_submenu_ctx if menu == context_menu else _craft_submenu_tray
	if sub != null:
		_sync_craft_submenu(sub)


func _sync_craft_submenu(sub: PopupMenu) -> void:
	sub.clear()
	_craft_menu_id_to_recipe.clear()
	if crafting_state == null:
		return

	var busy := pet_scene.is_busy()
	var header_idx := sub.item_count
	sub.add_item("毛石库存: %d  |  当前持有玉料:" % crafting_state.raw_stone_stock)
	sub.set_item_disabled(header_idx, true)

	var any_item := false
	for mid_var in crafting_state.inventory.keys():
		var mid := str(mid_var)
		var cnt := crafting_state.get_count(mid)
		if cnt <= 0:
			continue
		any_item = true
		var mat := crafting_catalog.get_material(mid)
		var mname := str(mat.get("display_name", mid))
		var idx := sub.item_count
		sub.add_item("  • %s ×%d" % [mname, cnt])
		sub.set_item_disabled(idx, true)
	if not any_item:
		var empty_idx := sub.item_count
		sub.add_item("  (暂无玉料，请先点「赌石开料」)")
		sub.set_item_disabled(empty_idx, true)

	sub.add_separator()
	var r_offset := 0
	for rcp in crafting_catalog.get_all_recipes():
		if str(rcp.get("status", "")) != "ACTIVE":
			continue
		var rid := str(rcp["recipe_id"])
		var rname := str(rcp.get("display_name", rid))
		var matched := crafting_orchestrator.find_matching_input_for_recipe(rid)
		var can_craft := (not matched.is_empty()) and (not busy)
		var item_id := MENU_CRAFT_RECIPE_BASE + r_offset
		r_offset += 1
		var idx := sub.item_count
		sub.add_item(("⚒️ %s [可制作]" if can_craft else "⚒️ %s [缺材料]") % rname, item_id)
		sub.set_item_disabled(idx, not can_craft)
		_craft_menu_id_to_recipe[item_id] = rid

	if not _is_clean_pet:
		sub.add_separator()
		sub.add_item("🎁 [测试] 补充示例玉料包", MENU_CRAFT_GRANT_DEMO)


func _on_craft_submenu_pressed(id: int) -> void:
	if id == MENU_CRAFT_GRANT_DEMO:
		crafting_state.add_material("mat_imperial_cut_boulder", 1)
		crafting_state.add_material("mat_multifacet_jade_block", 1)
		crafting_state.add_material("mat_waste_dud_rock", 1)
		crafting_state.save_state()
		return
	if _craft_menu_id_to_recipe.has(id):
		set_pet_hidden(false)
		crafting_orchestrator.start_recipe(_craft_menu_id_to_recipe[id])


func _on_context_menu_requested(screen_pos: Vector2i) -> void:
	_sync_menu_labels(context_menu)
	context_menu.position = screen_pos
	context_menu.popup()


func _on_tray_pressed(mouse_button: int, _mouse_pos: Vector2i) -> void:
	_sync_menu_labels(_tray_menu)
	if mouse_button == MOUSE_BUTTON_LEFT:
		toggle_visibility()


func _on_menu_id_pressed(id: int) -> void:
	if _menu_id_to_anim.has(id):
		set_pet_hidden(false)
		pet_scene.play_animation(_menu_id_to_anim[id], false)
		return
	match id:
		MENU_CRAFT_CUT:
			set_pet_hidden(false)
			crafting_orchestrator.start_cutting_for_craft()
		MENU_RELOAD:
			pet_scene.reload_animation_registry()
		MENU_TOGGLE_PASSTHROUGH:
			interaction.toggle_passthrough_mode()
		MENU_TOGGLE_HUD:
			toggle_hud()
		MENU_TOGGLE_NO_FOCUS:
			toggle_no_focus()
		MENU_TOGGLE_VISIBLE:
			toggle_visibility()
		MENU_RESET_POS:
			set_pet_hidden(false)
			reset_window_position()
		MENU_QUIT:
			get_tree().quit()


func set_hud_visible(visible_flag: bool) -> void:
	_hud_visible = visible_flag
	hud_panel.visible = _hud_visible
	interaction.apply_passthrough()
	_refresh_ui()


func toggle_hud() -> void:
	set_hud_visible(not _hud_visible)


func set_pet_hidden(hidden: bool) -> void:
	var win := get_window()
	_pet_hidden = hidden
	if hidden:
		_saved_pos_before_hide = win.position
		_has_saved_pos = true
		win.mode = Window.MODE_MINIMIZED
	else:
		win.mode = Window.MODE_WINDOWED
		_setup_window_flags()
		if _has_saved_pos:
			win.position = _clamp_to_screen(_saved_pos_before_hide)
			_has_saved_pos = false
		if interaction != null:
			interaction.refresh_passthrough()
	if _tray_menu != null:
		_sync_menu_labels(_tray_menu)
	print("[FLORK_G0] window_hidden=", _pet_hidden, " mode=", win.mode)


func toggle_visibility() -> void:
	var currently_min := get_window().mode == Window.MODE_MINIMIZED
	set_pet_hidden(not (_pet_hidden or currently_min))


func toggle_no_focus() -> void:
	_no_focus_enabled = not _no_focus_enabled
	var win := get_window()
	win.unfocusable = _no_focus_enabled
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, _no_focus_enabled, win.get_window_id())
	if not _no_focus_enabled:
		win.grab_focus()
	print("[FLORK_G0] no_focus_enabled=", _no_focus_enabled)
	_refresh_ui()


func _get_hud_rect() -> Rect2:
	if not _hud_visible or hud_panel == null or not hud_panel.visible:
		return Rect2()
	return Rect2(hud_panel.position, hud_panel.size)


func _on_registry_reloaded(_anim_ids: PackedStringArray, _errors: PackedStringArray) -> void:
	_rebuild_anim_buttons()
	_populate_menu(context_menu)
	_populate_menu(_tray_menu)
	_refresh_ui()


func _on_state_changed(_new_state: int, _state_name: String) -> void:
	_refresh_ui()


func _on_frame_changed(_global_idx: int, anim_name: String, _meta: Dictionary) -> void:
	if lbl_status != null:
		lbl_status.text = _format_status_text()
	if not _dump_dir.is_empty():
		var local_idx := pet_scene.get_local_frame_index()
		if anim_name == "stone_cutting_v3_base" and local_idx in [1, 14, 28, 42, 56]:
			call_deferred("_dump_viewport_png", "v3_base_F%03d" % local_idx)
		elif anim_name.begins_with("stone_cutting_v3_showcase_") and local_idx in [1, 6, 12]:
			call_deferred("_dump_viewport_png", "v3_showcase_F%03d" % local_idx)
		elif anim_name == "stone_cutting_v3_return" and local_idx in [1, 6, 12]:
			call_deferred("_dump_viewport_png", "v3_return_F%03d" % local_idx)
		elif anim_name == "stone_inspection" and local_idx in [1, 14, 33, 57, 64, 73]:
			call_deferred("_dump_viewport_png", "inspection_F%03d" % local_idx)
		elif anim_name == "idle" and local_idx in [1, 5, 10]:
			call_deferred("_dump_viewport_png", "idle_F%03d" % local_idx)


func _on_passthrough_changed(_mode: int) -> void:
	_refresh_ui()


func _format_status_text() -> String:
	var mode_tag := "LOOP" if pet_scene.current_playback_mode == "loop" else ("HOLD" if pet_scene.current_playback_mode == "hold" else "1SHOT")
	var aid := pet_scene.current_animation_id
	var cur := pet_scene.get_local_frame_index()
	var total := maxi(1, pet_scene.get_local_frame_count())
	return "[%s] %s %02d/%02d" % [mode_tag, aid, cur, total]


func _refresh_ui() -> void:
	var busy := pet_scene.is_busy()
	for aid in _anim_button_map.keys():
		var btn: Button = _anim_button_map[aid]
		var anim_def: Dictionary = pet_scene.registry.get_animation(aid)
		var dname := str(anim_def.get("display_name", aid))
		var prio := int(anim_def.get("priority", 0))
		var blocked := busy and prio <= pet_scene.current_priority
		btn.disabled = blocked
		if pet_scene.current_animation_id == aid and aid != "idle":
			btn.text = "⏳" + dname
		else:
			btn.text = dname

	if btn_reload != null:
		btn_reload.disabled = busy
	if btn_pass != null and interaction != null:
		var is_auto := interaction.passthrough_mode == FlorkInteractionController.PassthroughMode.SILHOUETTE_AUTO
		btn_pass.text = "穿透:开" if is_auto else "穿透:关"
	if lbl_status != null:
		lbl_status.text = _format_status_text()
	if _tray_menu != null:
		_sync_menu_labels(_tray_menu)


func _apply_cli_overrides() -> void:
	var args := OS.get_cmdline_user_args()
	for arg in args:
		if arg == "--clean-pet":
			_is_clean_pet = true
			set_hud_visible(false)
		elif arg == "--bake-frames":
			var err := pet_scene.bake_sprite_frames_resource()
			print("[FLORK_G0] bake_sprite_frames_resource err=", err)
			get_tree().quit()
		elif arg == "--auto-cut":
			call_deferred("_deferred_auto_cut")
		elif arg.begins_with("--dump-frames="):
			_dump_dir = arg.substr("--dump-frames=".length()).strip_edges()
			if not _dump_dir.is_empty():
				DirAccess.make_dir_recursive_absolute(_dump_dir)
				call_deferred("_dump_initial_artifacts")


func _deferred_auto_cut() -> void:
	await get_tree().create_timer(0.4).timeout
	pet_scene.trigger_stone_cutting_v3()


func _dump_initial_artifacts() -> void:
	await get_tree().process_frame
	await _dump_viewport_png("idle")
	var hud_rect := _get_hud_rect()
	var poly_map: Dictionary = {}
	for aid in pet_scene.get_available_animations():
		poly_map[aid] = _poly_to_array(interaction.get_polygon_for_animation(aid))
	var payload := {
		"hud_rect": [hud_rect.position.x, hud_rect.position.y, hud_rect.size.x, hud_rect.size.y],
		"idle_polygon": _poly_to_array(interaction.get_polygon_for_animation("idle")),
		"action_union_polygon": _poly_to_array(interaction._action_union_polygon),
		"active_polygon": _poly_to_array(interaction.get_active_polygon()),
		"polygons_by_anim": poly_map,
	}
	var f := FileAccess.open(_dump_dir.path_join("polygons.json"), FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(payload, "  "))
		f.close()


func _poly_to_array(poly: PackedVector2Array) -> Array:
	var out: Array = []
	for p in poly:
		out.append([p.x, p.y])
	return out


func _dump_viewport_png(tag: String) -> void:
	await RenderingServer.frame_post_draw
	var tex := get_viewport().get_texture()
	if tex == null:
		return
	var img := tex.get_image()
	if img != null:
		img.save_png(_dump_dir.path_join("viewport_%s.png" % tag))
