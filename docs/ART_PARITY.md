# Steel Archive delivery and parity · T18

Private preview on `art/opencode-testing`, based on `d99154c`. **Keep every path below.** OFF still needs its renderer and the runtime still shares several helpers. No gameplay, asset, or test changes. Local edits already present in `last_echo/sprite_colors.py` and `last_echo/steel_art.py` were included in the working-tree checks and package but excluded from this commit. Reproduce from the same working tree for exact comparisons.

## Build and verification

```powershell
$env:LAST_ECHO_ART = "steel"
.venv/Scripts/python.exe tools/build_web.py
.venv/Scripts/python.exe tools/art/gate.py T18
```

Use the printed fresh staging directory's `build/web` over HTTP. Previous previews stay intact. Without the variable the staged entry uses the normal default. The script stages 28 Python files including the loader, three legacy images, the manifest and all 196 native and 148 double sheets. It checks case and compares every file against both Pygbag archives. Even unused sheets must ship while SteelArt eagerly reads the manifest. No individual PNG request is expected.

## Draw-path inventory

G means [last_echo_game.py](../last_echo_game.py). Other module names refer to [last_echo](../last_echo/). Steel methods belong to [SteelArt](../last_echo/steel_art.py) unless noted. Rows group helpers with their callers. Deletion decisions apply to the current dual-renderer build.

| Legacy caller or path | Steel equivalent or remaining use | Delete now? |
|---|---|---|
| G.init_display, make_background, set_background → visual_background.SpaceBackground.draw/draw_layer, nebula_glow, distant_objects | ArchiveBackground.draw, sky_plane, shaft/furnace/coolant, scrolling gantry/cables and vignette | No, OFF |
| G.atmosphere, glow and vignette helpers | ambient sector motes and welds under quality setting, track_environment and floor_fx | No, OFF |
| RenderMap.draw_cached_floor → asset_visuals.islands, scenery, floor_mark, terrain_source/stone_face/terrain_tile/draw_terrain, G.draw_floor | Islands omitted in Steel, world/tread in cached chunks. Diagnostic floor and cache management stay | No, OFF/debug |
| G.draw_scene → draw_render_item → draw_wall, asset_visuals.border_style/wall_source/wall_tile/draw_wall_tile, polygon fallback | wall_mask, world/bulkhead, cut_wall for trap visibility | No, OFF |
| draw_render_item → asset_visuals.prop_source/prop_sprite/draw_moon_prop, wood, G.draw_block | Shared non-pillar props and fallback blocks. Legacy stone and breakables remain visible in boss review | No, shared |
| moon_visuals.tower_source/tower_frame/draw_tower | mortar_frame and mortar column sheets, legacy fallback for non-tuple frames | No, fallback |
| asset_visuals.draw_traps → traps.draw/tile | trap_frame/trap_tile for spike cassette, steam vent, pressure plate, electric panel and laser pair, active steam and arc FX | No, shared dispatcher |
| asset_visuals.warning_ring/warning, G.enemy_warning_points | warning/patterned_shape clips hatch and ticks to existing attack and tower geometry. Ram circle stays procedural | No, shared geometry |
| G.draw_player → machines.draw_unit/sprite/arm, dash lines, swept stroke and guard ellipse | player/pose, service unit, halo, forearm, capacitor blade, energized and cut/dash sheets, dash wake | No, OFF |
| G.draw_enemy → enemy_visuals.draw_enemy_sprite/draw_enemy_pose/rim → character_sprites.enemy_render/enemy_cell/select_clip | enemy_frame/draw_enemy, hit_variant. Shared controller still supplies state and direction | No, OFF and fallback |
| stalker, brute, ranger, sentinel, drone | Fork scout, Stack press, Optic sentry, Gate guard with block, Indexer with split | No, OFF |
| phantom, ram, borer, ravager, courier | Phase skid, Rail plow, Core drill, Relay, Dispatch unit including escape | No, OFF |
| architect and boss attack traces | Chassis, core_frame plates and transitions, clamp, piston, overload, boss_impact and rear edge lines | No, shared warning logic |
| G.draw_enemy trails, ground ellipses, aura, shot lines, badge diamond, health rectangles | skid_trail, contact_shadow, track_shadows, repair_pulse, sentry_beam, elite_badge and meter. Guard indication still uses code | No, OFF/shared |
| G.draw_render_item death pose and G.draw_scene occlusion overlay | Held death cells and shutdown core. Same depth queue and changed-pixel mask, opaque Steel silhouette | No, shared |
| G.draw_effect fading circles and draw_playfield effect loop | impact spark/flash/guard, mortar impact, shutdown, phase shock, arrival, repair cross, oil dust and stepped generic sparks | No, OFF/shared |
| G.draw_scene game.beams, G.draw_playfield floating numbers and radial dots | Shared lines and procedural feedback, bitmap text in Steel | No, live |
| G.draw_playfield coin circles | loot/salvage_coin, pickup_glint and repair_cross | No, OFF |
| G.draw_hitboxes, debug blocks, verification and present | Shared F1 geometry, camera and integer presentation | No, live |
| G.text_image, ui_panels.PixelFont.render/text_image | Bitmap.render and ui/font for Steel text. Existing layout and string decisions remain | No, shared |
| G.draw_hud, ui_panels.frame/panel, bars, hints | draw_instruments, bezel, meter, marker, HUD symbols, chips, input caps and commands. Low HP outline stays procedural | No, OFF/shared |
| G.draw_playfield overview room dots | overview with map pins | No, OFF |
| G.draw_shop → ui_panels.icon/button/panel and hover rectangle | Steel panel, card, rarity trim, keycap, icons, buttons including disabled reroll, shop plate header. Denial shake remains code | No, OFF/shared |
| G.draw_menu, main option labels, load_game_with_intro | menu plates, title logo, button commands, draw_steel_options and draw_loading | No, OFF/shared |
| OS pointer in G.init_display and main | Software cursor in draw_playfield, draw_loading and main | No, OFF |
| Historical character_sprites.draw_hunter/draw_hunter_ghost, knight_sprites.draw_knight/draw_knight_ghost, asset_visuals.draw_player_glow/draw_hood, moon_visuals.draw_mage/castle_crest/castle_landmark | Outside the current android path. No dedicated Steel equivalent for those historic decorations | No, separate caller and tool audit required |

## Delivery observations

- Clean Pygbag 0.9.3 build exited 0 in `build/archive_stage_cc_a_x1c/build/web`. Output 4,187,686 bytes total, including APK 2,115,297 and tar.gz 2,040,582. The browser downloaded only the tarball plus page, icon and external runtime dependencies. Both archives matched all 376 input files byte for byte.
- Initial preview stopped before loading pygame. The staged entry now explicitly imports pygame for dependency discovery. Edge fetched pygame-ce 2.5.7 for CPython 3.12 and entered [title](review/T18/web_title.png) and [wave 1](review/T18/web_wave1.png) after a media gesture and Enter. Corrected the template's square presentation to 640×400 at 1280×720 and 1280×800 at 1280×800. Smaller than 640×400 may clip. Mobile, offline, itch hosting, browser saves and a full web run remain unverified.
- No local failed requests. Edge blocked `https://pygame-web.github.io/cdn/0.9.3//browserfs.min.js` with ERR_BLOCKED_BY_ORB. The single-slash URL also returned 404 when probed. Pygbag logged “BrowserFS not found” and a deprecated ScriptProcessorNode warning. Startup succeeded using tar extraction. CDN connectivity and the media click remain required for this preview. Resolve [licensing](LICENSES_TODO.md) before distribution.
- Staged desktop smoke test on the first clean stage rendered seed 42 waves 1, 5 and 11 in both modes. Final browser run used Steel. [Gate](review/T18/REPORT.md) passed, exit 0. Six exact OFF matches, 0 unexpected Steel pixels, exact 2×. Full composites still contain 19 out-of-palette pixels on title, 27 in play, 6,635 in boss and 0 in shop. The boss room's light legacy cover stands out against the dark floor.
- [Same-tree p95](review/T18/off_on_ms.json) measured OFF 9.623 ms and Steel 5.892 ms, down 38.77%. [Separate revision check](review/T18/p95_ms.json) measured Steel 6.396 → 6.469 ms (+1.14%, within 10%). Each compares medians across four interleaved dummy SDL trials, seed 42, waves 2 and 5, 30 warmup and 240 measured frames per wave. These results do not establish window or web FPS.

## Loose ends

- **Combo.** G.update_player sets Attack1 then Attack3 (combo step 2), or DashAttack. SteelArt.pose maps these to cut_1, cut_2 and dash_strike. No distinct step 3. `player/service_unit_finisher`, `weapons/finish` and the combo_3 slot of `ui/status_chips` are preview-only.
- **Cursor.** G.init_display hides the OS cursor for Steel. SteelArt.cursor uses pointer hotspot (1,1) and ready/busy (8,8). No explicit OS restore on same-process reinitialization with OFF. Native OS cursor visibility cannot be established by a headless capture.
- **11 wired=false entries.** Visual gate `world/shutter`. No corresponding drop path for `loot/repair_kit`, `loot/charge_cell`, `loot/access_key`. Proposed upgrades `icons/resonance`, `icons/laminate`, `icons/slipstream`, `icons/magnet`. Backend Rewards.buy options `icons/health`, `icons/speed`, `icons/dash` have no matching current cards.
- **Metadata.** Of 196 entries, 154 declare true. The remaining 31 without a wired field are all player and weapons entries plus world/tread, world/bulkhead, world/contact_shadow, loot/salvage_coin, ui/panel, ui/button, ui/reticle and ui/font. Those include live draws, preview clips and the blade master. Do not infer use from packaging.

### Nine existing test failures

Both modes recorded 128 passes, 114 passing subtests and the same nine failure identities from [the baseline](../tests/baseline_failures.txt). The observations below do not settle whether the tests or implementation need revision.

| Test under tests/ | Observed mismatch |
|---|---|
| test_asset_usage.py · AssetUsage.test_sheets | assets_config.GATE absent |
| test_cues.py · CueTests.test_hue_separation | damage and protected share frost (204,228,232) |
| test_echo_mind.py · RoomBot.test_roles, courier only | zero hits where a positive count was expected |
| test_last_echo.py · TemplateTests.test_each_template_stamps_in_sample_seeds | depot, foundry, killbox and reactor absent from sample |
| test_last_echo.py · TemplateTests.test_native_room_minimum_and_iterable_generation | 12 below required 18 |
| test_last_echo.py · TemplateTests.test_template_for_wave | stacks where None expected |
| test_last_echo_step0.py · StepZeroTests.test_boss_template_every_fifth_wave | stacks where None expected |
| test_rework.py · Rework.test_light | 640×400 versus 1280×800 |
| test_rework.py · Rework.test_replay | last_echo_game.hunter_state absent |

Open decisions include whether to authorize a third hit, replace the remaining legacy props, normalize missing wiring metadata, and self-host the web runtime. No old draw path was removed.
