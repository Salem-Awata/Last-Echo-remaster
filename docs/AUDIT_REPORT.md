# Last Echo | T19 final Steel Archive audit

**Hold merge.** 79 rows done, 23 partial, 11 missing. 1,444 of 1,524 planned cells represented. The 80-cell shortfall is entirely in World. Missing P0 and P1 art blocks sign-off even if every disputed direction or metadata issue is waived.

## 1. Repository snapshot

Read-only review of the working tree including both pre-existing edits. Only this report was overwritten. No fixes, regeneration, stage creation, commit, fetch or branch switch. The output below precedes the report write. Commands used the project environment on Windows.

~~~text
git branch --show-current
art/opencode-testing
~~~

~~~text
git status
On branch art/opencode-testing
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   last_echo/sprite_colors.py
	modified:   last_echo/steel_art.py

no changes added to commit (use "git add" and/or "git commit -a")
~~~

~~~text
git log --oneline -20
8e75464 art: T18 Integration and delivery
d99154c art: T17 Environment FX
c2be871 art: T16 Combat FX
fc1f8de art: T15 Menus and cursor
edd96af art: T14 Shop and cards
7c04c35 art: T13 HUD set
b2488af art: T12 Shop icons and wiring
4de9f7b art: T11 Backdrops
e926e15 art: T10 Architect attacks
c0bfabd art: T09 Architect chassis and core shutters
d7d464b add AGENTS.md
c426d1f before opencode: movement, camera, boss changes
6d00cf7 art: T08 All five traps
a24b745 art: T07 Relay and Dispatch unit
7d4805e art: T06 Rail plow and Core drill
0874a28 art: T05 Indexer and Phase skid
337f2ba art: T04 Gate guard
e3c9cf6 art: T03 Optic sentry and mortar column
e1a9b54 art: T02 Stack press
3b4e442 art: T01 Fork scout, elite badge and enemy pipeline
~~~

~~~text
git log --oneline HEAD --not --remotes
8e75464 art: T18 Integration and delivery
d99154c art: T17 Environment FX
c2be871 art: T16 Combat FX
fc1f8de art: T15 Menus and cursor
edd96af art: T14 Shop and cards
7c04c35 art: T13 HUD set
b2488af art: T12 Shop icons and wiring
4de9f7b art: T11 Backdrops
e926e15 art: T10 Architect attacks
c0bfabd art: T09 Architect chassis and core shutters
d7d464b add AGENTS.md
c426d1f before opencode: movement, camera, boss changes
6d00cf7 art: T08 All five traps
a24b745 art: T07 Relay and Dispatch unit
7d4805e art: T06 Rail plow and Core drill
0874a28 art: T05 Indexer and Phase skid
337f2ba art: T04 Gate guard
e3c9cf6 art: T03 Optic sentry and mortar column
e1a9b54 art: T02 Stack press
3b4e442 art: T01 Fork scout, elite badge and enemy pipeline
587741b art: setup bible and gate
e8d50cc docs: preserve asset audit and interactive review
e424a35 art: batch 9 P2 assets
6dc6491 art: batch 1 player and sword
~~~

~~~text
git log --oneline -i --grep=batch
e424a35 art: batch 9 P2 assets
6dc6491 art: batch 1 player and sword
5a70708 art: phase 2 engine test and batch 1
~~~

No upstream on art/opencode-testing per git branch -vv. The 24 commits above were absent from local remote-tracking refs. Actual server state **NOT VERIFIED**, no fetch. Batch 1 has 5a70708 and 6dc6491, Batch 9 has e424a35. No explicit numbered Batch 2 through 8 commits in this history. Later T01 through T18 subjects cover much of that work. T18 is integration. git diff on the two local files shows a None-wave fallback and an existence check for the boss opening sheet. Results describe the working tree. A clean checkout of HEAD is **NOT VERIFIED**.

## 2. Scope and counting

I parsed all 113 data rows of [the plan](ASSET_PLAN.md#2-replacement-manifest), checked the independent family list and applied [the bible](ART_BIBLE.md) required fields. Sword Guard is deflect, distinct from Armor Guard. Y in the manifest column means entries exist. Missing priority and wired make a row partial even if every pose draws. Only approved unwired P2 counts as done without a draw. I counted the reserved third strike and chip as stored but incomplete for live coverage. No gameplay change is implied.

Python -B, pathlib, JSON and Pillow opened each PNG, checked exact dimensions against cell times grid and measured physical columns and rows by division. I mapped plan states to named sheets or atlas slots, compared per-state counts, pivots, priorities, row labels and mirror policy, and ran independent lint. E means idle, move, windup, attack, hurt, death. T means inactive, warning, active. Boss active clips represent arc, lane and ring. State coverage measures stored poses. The draw column separately reports reachable selectors in section 4. Full natural-play coverage of every pose is **NOT VERIFIED**.

2M counts two views from four stored rows, 4 counts all painted directions, 2 counts both axes. R counts a single design per frame. Baked bearings or a directed clipped lane meet the directional intent. Fixed stamps or a left/right pair alone fall short of strict R. No runtime rotation is recommended. C is integer center, TL top left. The blade master is source-only. The runtime ready and energized cells use a padded canvas. The two energized frames have no matching 32x12 source. Presence includes them, giving 1,442 slots with matching source dimensions. Stored counts do not measure unique hand paintings.

## 3. Totals and row evidence

Batch allocation follows the original production groups. Batch 3 covers the first six roles plus elite and mortar, Batch 4 the other four and bosses. Batch 7 covers sky, coin and FX. P2 always goes to 9. Batch 8 has no new rows.

|Group|Rows|Done|Partial|Missing|Raw native slots mapped|Present|Plan|
|---|---:|---:|---:|---:|---:|---:|---:|
|P0|71|46|19|6|2032|1000|1036|
|P1|31|22|4|5|725|409|453|
|P2|11|11|0|0|35|35|35|
|Player|6|0|6|0|284|144|144|
|Sword|6|0|6|0|524|36|36|
|Enemy|12|12|0|0|1161|655|655|
|Boss|5|5|0|0|428|214|214|
|Trap|5|5|0|0|60|60|60|
|World|15|1|3|11|39|39|119|
|Sky|4|4|0|0|6|6|6|
|Loot|4|3|1|0|18|18|18|
|Blade|8|8|0|0|8|8|8|
|Armor|4|4|0|0|4|4|4|
|Mobility|5|5|0|0|5|5|5|
|Systems|5|5|0|0|5|5|5|
|Shop|5|5|0|0|5|5|5|
|UI|15|10|5|0|165|165|165|
|FX|14|12|2|0|80|80|80|
|B1|12|0|12|0|808|180|180|
|B2|14|0|3|11|23|23|103|
|B3|8|8|0|0|705|427|427|
|B4|9|9|0|0|884|442|442|
|B5|5|5|0|0|60|60|60|
|B6|35|30|5|0|185|185|185|
|B7|19|16|3|0|92|92|92|
|B8|0|0|0|0|0|0|0|
|B9|11|11|0|0|35|35|35|
|All|113|79|23|11|2792|1444|1524|

**PARTIAL**  Player Service unit, Player Strike poses, Player Dash strike, Player Damage, Player Boot, Player Service halo, Sword Capacitor blade, Sword Forearm, Sword Cut 1 / return 2, Sword Finisher / dash, Sword Contact, Sword Guard, World Tread, World Bulkheads, World Contact shadows, Loot Salvage coin, UI Panel, UI Button, UI Reticle, UI Bitmap face, UI Status chips, FX Electrical arc, FX Dash wake.

**MISSING**  World Cliff skirts, World Corner inserts, World Low parapets, World Access tread, World Rack cover, World Salvage crate, World Coolant drum, World Service pad, World Wear, World Sector kits, World Light pools.

Native paths relative to assets/steel_archive/. Notes give batch, target dimensions, frame sequence, states, directions, anchor and equivalent count. N under states includes missing variants. A dash means no sheet to check. See the measured inventory below for exact sheet dimensions and metadata.

|Category|Row|Priority|File path|In manifest|Size OK|Frames OK|States OK|Directions OK|Pivot OK|Drawn with Steel|Status|Notes|
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|Player|1. Service unit|P0|player/service_unit_idle.png<br>player/service_unit_run.png<br>player/service_unit_dash.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B1 · 48×48 4/8/4 idle/run/dash 2M @24,40 · 32/32 · priority + wired absent|
|Player|2. Strike poses|P0|player/service_unit_cut_1.png<br>player/service_unit_cut_2.png<br>player/service_unit_finisher.png|Y|Y|Y|Y|Y|Y|Some|PARTIAL|B1 · 48×48 6/6/10 hit1/hit2/hit3 2M @24,40 · 44/44 · priority + wired absent · third hit preview only|
|Player|3. Dash strike|P0|player/service_unit_dash_strike.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B1 · 48×48 6 dash attack 2M @24,40 · 12/12 · priority + wired absent|
|Player|4. Damage|P0|player/service_unit_hurt.png<br>player/service_unit_death.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B1 · 48×48 3/9 hurt/death 2M @24,40 · 24/24 · priority + wired absent|
|Player|5. Boot|P1|player/service_unit_spawn.png<br>player/service_unit_revive.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B1 · 48×48 8/6 spawn/revive 2M @24,40 · 28/28 · priority + wired absent|
|Player|6. Service halo|P1|player/halo.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B1 · 32×16 4 pulse 1 @C · 4/4 · priority + wired absent|
|Sword|7. Capacitor blade|P0|weapons/capacitor_blade.png<br>weapons/energized.png|Y|N|Y|Y|Y|N|Yes|PARTIAL|B1 · 32×12 1/2 ready/energized R @5,6 · 3/3 · baked bearings · priority + wired absent · [([56, 56], [28, 28]), ([56, 56], [28, 28])] · ready master matches source spec|
|Sword|8. Forearm|P0|weapons/forearm.png|Y|Y|Y|Y|N|Y|Yes|PARTIAL|B1 · 16×12 2 reach R @3,6 · 2/2 · L/R only · priority + wired absent|
|Sword|9. Cut 1 / return 2|P0|weapons/cut_1.png<br>weapons/cut_2.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B1 · 96×96 5/5 cut/return R @C · 10/10 · baked bearings · priority + wired absent|
|Sword|10. Finisher / dash|P0|weapons/finish.png<br>weapons/dash.png|Y|Y|Y|Y|Y|Y|Some|PARTIAL|B1 · 128×128 5/4 finish/dash R @C · 9/9 · baked bearings · priority + wired absent · third hit preview only|
|Sword|11. Contact|P0|weapons/spark.png<br>weapons/flash.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B1 · 24×24 5/3 spark/flash R @C · 8/8 · baked bearings · priority + wired absent|
|Sword|12. Guard|P0|weapons/guard.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B1 · 24×24 4 deflect cue R @C · 4/4 · baked bearings · priority + wired absent|
|Enemy|13. Fork scout (stalker)|P0|enemies/fork_scout_idle.png<br>enemies/fork_scout_move.png<br>enemies/fork_scout_windup.png<br>enemies/fork_scout_attack.png<br>enemies/fork_scout_hurt.png<br>enemies/fork_scout_death.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B3 · 40×40 4/6/4/4/2/6 E 2M @20,36 · 52/52 · |
|Enemy|14. Stack press (brute)|P0|enemies/stack_press_idle.png<br>enemies/stack_press_move.png<br>enemies/stack_press_windup.png<br>enemies/stack_press_attack.png<br>enemies/stack_press_hurt.png<br>enemies/stack_press_death.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B3 · 56×56 4/6/6/5/2/8 E 2M @28,48 · 62/62 · |
|Enemy|15. Optic sentry (ranger)|P0|enemies/optic_sentry_idle.png<br>enemies/optic_sentry_move.png<br>enemies/optic_sentry_windup.png<br>enemies/optic_sentry_attack.png<br>enemies/optic_sentry_hurt.png<br>enemies/optic_sentry_death.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B3 · 48×48 4/6/5/3/2/6 E 2M @24,40 · 52/52 · |
|Enemy|16. Gate guard (sentinel)|P0|enemies/gate_guard_idle.png<br>enemies/gate_guard_move.png<br>enemies/gate_guard_windup.png<br>enemies/gate_guard_attack.png<br>enemies/gate_guard_hurt.png<br>enemies/gate_guard_death.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B3 · 56×56 4/6/5/5/3/7 E 4 @28,48 · 120/120 · extra 3-frame block per direction|
|Enemy|17. Relay (ravager)|P1|enemies/relay_idle.png<br>enemies/relay_move.png<br>enemies/relay_windup.png<br>enemies/relay_attack.png<br>enemies/relay_hurt.png<br>enemies/relay_death.png<br>enemies/relay_heal.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B3 · 48×48 4/4/5/4/2/6/5 E/heal 2M @24,40 · 60/60 · |
|Enemy|18. Indexer (drone)|P0|enemies/indexer_idle.png<br>enemies/indexer_move.png<br>enemies/indexer_windup.png<br>enemies/indexer_attack.png<br>enemies/indexer_hurt.png<br>enemies/indexer_death.png<br>enemies/indexer_split.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B3 · 40×40 4/4/4/3/2/5/4 E/split 2M @20,36 · 52/52 · |
|Enemy|19. Rail plow (ram)|P1|enemies/rail_plow_idle.png<br>enemies/rail_plow_move.png<br>enemies/rail_plow_windup.png<br>enemies/rail_plow_attack.png<br>enemies/rail_plow_hurt.png<br>enemies/rail_plow_death.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B4 · 56×48 4/6/5/4/2/7 E 2M @28,40 · 56/56 · |
|Enemy|20. Core drill (borer)|P1|enemies/core_drill_idle.png<br>enemies/core_drill_move.png<br>enemies/core_drill_windup.png<br>enemies/core_drill_attack.png<br>enemies/core_drill_hurt.png<br>enemies/core_drill_death.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B4 · 48×48 4/6/6/5/2/6 E 2M @24,40 · 58/58 · |
|Enemy|21. Dispatch unit (courier)|P1|enemies/dispatch_unit_idle.png<br>enemies/dispatch_unit_move.png<br>enemies/dispatch_unit_windup.png<br>enemies/dispatch_unit_attack.png<br>enemies/dispatch_unit_hurt.png<br>enemies/dispatch_unit_death.png<br>enemies/dispatch_unit_escape.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B4 · 48×48 4/8/3/4/2/6/5 E/escape 2M @24,40 · 64/64 · |
|Enemy|22. Phase skid (phantom)|P1|enemies/phase_skid_idle.png<br>enemies/phase_skid_move.png<br>enemies/phase_skid_windup.png<br>enemies/phase_skid_attack.png<br>enemies/phase_skid_hurt.png<br>enemies/phase_skid_death.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B4 · 48×48 4/4/4/5/2/6 E 2M @24,40 · 50/50 · |
|Enemy|23. Elite badge|P0|enemies/elite_badge.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B3 · 16×16 4 double chevron 1 @C · 4/4 · |
|Enemy|24. Mortar column|P0|enemies/mortar_column_idle.png<br>enemies/mortar_column_lock.png<br>enemies/mortar_column_fire.png<br>enemies/mortar_column_hurt.png<br>enemies/mortar_column_break.png<br>enemies/mortar_column_ruin.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B3 · 48×72 8/5/3/2/6/1 idle/lock/fire/hurt/break/ruin 1 @24,60 · 25/25 · |
|Boss|25. Architect chassis|P0|boss/architect_idle.png<br>boss/architect_move.png<br>boss/architect_hurt.png<br>boss/architect_death.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B4 · 96×96 6/8/3/16 idle/move/hurt/death 2M @48,80 · 66/66 · |
|Boss|26. Architect I|P0|boss/clamp_wind.png<br>boss/clamp_active.png<br>boss/clamp_recover.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B4 · 96×96 8/5/5 wind/arc/recover 2M @48,80 · 36/36 · |
|Boss|27. Architect II|P0|boss/piston_wind.png<br>boss/piston_active.png<br>boss/piston_recover.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B4 · 96×96 8/5/5 wind/lane/recover 2M @48,80 · 36/36 · |
|Boss|28. Architect III|P0|boss/overload_wind.png<br>boss/overload_active.png<br>boss/overload_recover.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B4 · 96×96 8/6/5 wind/ring/recover 2M @48,80 · 38/38 · |
|Boss|29. Core shutters|P0|boss/core_plates.png<br>boss/core_open_2.png<br>boss/core_open_3.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B4 · 96×96 3/8/8 plates/I→II/II→III 2M @48,80 · 38/38 · |
|Trap|30. Spike cassette|P0|traps/spike_cassette_inactive.png<br>traps/spike_cassette_warning.png<br>traps/spike_cassette_active.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B5 · 48×48 4/4/4 T 1 @24,36 · 12/12 · |
|Trap|31. Steam vent|P0|traps/steam_vent_inactive.png<br>traps/steam_vent_warning.png<br>traps/steam_vent_active.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B5 · 48×48 4/4/4 T 1 @24,36 · 12/12 · |
|Trap|32. Pressure plate|P0|traps/pressure_plate_inactive.png<br>traps/pressure_plate_warning.png<br>traps/pressure_plate_active.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B5 · 48×48 4/4/4 T 1 @24,36 · 12/12 · |
|Trap|33. Electric panel|P0|traps/electric_panel_inactive.png<br>traps/electric_panel_warning.png<br>traps/electric_panel_active.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B5 · 48×48 4/4/4 T 1 @24,36 · 12/12 · |
|Trap|34. Laser pair|P0|traps/laser_pair_inactive.png<br>traps/laser_pair_warning.png<br>traps/laser_pair_active.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B5 · 48×48 4/4/4 T 1 @24,36 · 12/12 · |
|World|35. Tread|P0|world/tread.png|Y|Y|N|N|Y|Y|Yes|PARTIAL|B2 · 48×48 8 static cubes 1 @24,12 · 5/8 · priority + wired absent · available [5] ['plain_a', 'plain_b', 'plain_c', 'riveted', 'cracked'] · second riveted, seam and hatch absent|
|World|36. Cliff skirts|P0|-|N|-|-|-|-|-|No|MISSING|B2 · 48×48 4 static 1 @24,12 · 0/4 · left/right/end/join|
|World|37. Bulkheads|P0|world/bulkhead.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B2 · 48×64 16 connections 1 @24,52 · 16/16 · priority + wired absent|
|World|38. Corner inserts|P0|-|N|-|-|-|-|-|No|MISSING|B2 · 48×64 8 diagonal joins 1 @24,52 · 0/8 · 4 concave + 4 convex|
|World|39. Low parapets|P1|-|N|-|-|-|-|-|No|MISSING|B2 · 48×48 16 connections 1 @24,36 · 0/16 · same masks, shorter height|
|World|40. Access tread|P0|-|N|-|-|-|-|-|No|MISSING|B2 · 48×24 5 static 1 @C · 0/5 · door steps ×3 and corridor inlay ×2|
|World|41. Shutter|P2|world/shutter.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 48×72 1/6/1 closed/opening/open 2 @24,60 · 16/16 · |
|World|42. Rack cover|P0|-|N|-|-|-|-|-|No|MISSING|B2 · 48×40 1 static 2 @24,28 · 0/2 · low cabinet along each axis|
|World|43. Salvage crate|P0|-|N|-|-|-|-|-|No|MISSING|B2 · 40×40 1/5 whole/break 1 @20,30 · 0/6 · ribbed steel case|
|World|44. Coolant drum|P0|-|N|-|-|-|-|-|No|MISSING|B2 · 40×40 1/5 whole/break 1 @20,30 · 0/6 · banded cylinder|
|World|45. Service pad|P1|-|N|-|-|-|-|-|No|MISSING|B2 · 48×24 6 boot 1 @C · 0/6 · decorative arrival cue|
|World|46. Wear|P1|-|N|-|-|-|-|-|No|MISSING|B2 · 48×24 8 static 1 @C · 0/8 · oil, chips, paper, stencils, bolts, cracks, grate, scuffs|
|World|47. Sector kits|P1|-|N|-|-|-|-|-|No|MISSING|B2 · 48×64 12 static 1 @24,52 · 0/12 · archive drawers, furnace pipes, coolant cables, 4 per zone|
|World|48. Light pools|P1|-|N|-|-|-|-|-|No|MISSING|B2 · 96×48 2 static 1 @C · 0/2 · service and furnace spill|
|World|49. Contact shadows|P0|world/contact_shadow.png|Y|Y|N|N|Y|Y|Yes|PARTIAL|B2 · 48×24 4 static masks 1 @C · 2/4 · priority + wired absent · available [2] ['small', 'medium'] · heavy and boss masks absent|
|Sky|50. Archive shaft|P0|sky/archive_shaft.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 640×400 1 static 1 @TL · 1/1 · |
|Sky|51. Distant gantry / cable layers|P1|sky/gantry.png<br>sky/cables.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 320×200 2 static 1 @TL · 2/2 · |
|Sky|52. Furnace and coolant wells|P1|sky/furnace_well.png<br>sky/coolant_well.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 640×400 2 static 1 @TL · 2/2 · |
|Sky|53. Vignette|P1|sky/vignette.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 160×100 1 static 1 @TL · 1/1 · |
|Loot|54. Salvage coin|P0|loot/salvage_coin.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B7 · 16×16 6 spin 1 @C · 6/6 · priority + wired absent|
|Loot|55. Repair kit|P2|loot/repair_kit.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 16×16 4 pulse 1 @C · 4/4 · |
|Loot|56. Charge cell|P2|loot/charge_cell.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 16×16 4 pulse 1 @C · 4/4 · |
|Loot|57. Access key|P2|loot/access_key.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 16×16 4 blink 1 @C · 4/4 · |
|Blade|58. Edge|P0|icons/edge.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Blade|59. Reach|P0|icons/reach.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Blade|60. Sweep|P0|icons/sweep.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Blade|61. Fang|P0|icons/fang.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Blade|62. Crush|P0|icons/crush.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Blade|63. Cull|P0|icons/cull.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Blade|64. Refrain|P0|icons/refrain.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Blade|65. Resonance|P2|icons/resonance.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 16×16 1 icon 1 @C · 1/1 · |
|Armor|66. Heart|P0|icons/heart.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Armor|67. Guard|P0|icons/guard.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Armor|68. Phoenix|P0|icons/phoenix.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Armor|69. Laminate|P2|icons/laminate.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 16×16 1 icon 1 @C · 1/1 · |
|Mobility|70. Stride|P0|icons/stride.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Mobility|71. Lunge|P0|icons/lunge.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Mobility|72. Reflex|P0|icons/reflex.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Mobility|73. Afterimage|P0|icons/afterimage.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Mobility|74. Slipstream|P2|icons/slipstream.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 16×16 1 icon 1 @C · 1/1 · |
|Systems|75. Rhythm|P0|icons/rhythm.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Systems|76. Tempo|P0|icons/tempo.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Systems|77. Mend|P0|icons/mend.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Systems|78. Toll|P0|icons/toll.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Systems|79. Magnet|P2|icons/magnet.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 16×16 1 icon 1 @C · 1/1 · |
|Shop|80. Repair|P0|icons/repair.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Shop|81. Overclock|P0|icons/overclock.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 1 icon 1 @C · 1/1 · |
|Shop|82. health|P2|icons/health.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 16×16 1 icon 1 @C · 1/1 · |
|Shop|83. speed|P2|icons/speed.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 16×16 1 icon 1 @C · 1/1 · |
|Shop|84. dash|P2|icons/dash.png|Y|Y|Y|Y|Y|Y|No, approved|DONE|B9 · 16×16 1 icon 1 @C · 1/1 · |
|UI|85. Panel|P0|ui/panel.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B6 · 12×12 1 base 1 @TL · 1/1 · priority + wired absent|
|UI|86. Instrument bezels|P0|ui/instrument_bezels.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 5 nine-slice 1 @TL · 5/5 · |
|UI|87. Meter strips|P0|ui/meter_strips.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×10 4 tile and clip 1 @TL · 4/4 · |
|UI|88. Button|P0|ui/button.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B6 · 16×16 4 normal/hover/down/disabled 1 @TL · 4/4 · priority + wired absent|
|UI|89. Card|P0|ui/card.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 24×24 5 idle/hover/locked/sold/denied 1 @TL · 5/5 · |
|UI|90. Rarity trim|P1|ui/rarity_trim.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 24×24 3 common/rare/legendary 1 @TL · 3/3 · |
|UI|91. HUD symbols|P0|ui/hud_symbols.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 12×12 9 static 1 @C · 9/9 · |
|UI|92. Commands|P1|ui/commands.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 13 static 1 @C · 13/13 · |
|UI|93. Input caps|P1|ui/input_caps.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 16×16 4 group/mouse L/mouse R/blank 1 @C · 4/4 · |
|UI|94. Reticle|P0|ui/reticle.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B6 · 17×17 1/1/1 pointer/ready/busy 1 @C · 3/3 · priority + wired absent|
|UI|95. Bitmap face|P0|ui/font.png|Y|Y|Y|Y|Y|Y|Yes|PARTIAL|B6 · 6×8 96 glyph cells 1 @TL · 96/96 · priority + wired absent|
|UI|96. Title logo|P1|ui/title_logo.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 216×40 1 static 1 @C · 1/1 · |
|UI|97. Menu plates|P1|ui/menu_plates.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 320×168 6 headers/backplates 1 @C · 6/6 · |
|UI|98. Map pins|P1|ui/map_pins.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B6 · 12×12 4 markers 1 @C · 4/4 · |
|UI|99. Status chips|P1|ui/status_chips.png|Y|Y|Y|Y|Y|Y|Some|PARTIAL|B6 · 12×12 7 static 1 @C · 7/7 · third hit preview only|
|FX|100. Warning patterns|P0|fx/warning_patterns.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 8×8 4 pulse 1 @TL · 4/4 · |
|FX|101. Sentry beam|P0|fx/sentry_beam.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 16×8 4 fire R @0,4 · 4/4 · directional lane clip|
|FX|102. Mortar impact|P0|fx/mortar_impact.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 48×48 6 burst 1 @C · 6/6 · |
|FX|103. Electrical arc|P1|fx/electrical_arc.png|Y|Y|Y|Y|N|Y|Yes|PARTIAL|B7 · 24×24 4 jump R @C · 4/4 · fixed tile discharge|
|FX|104. Oil dust|P1|fx/oil_dust.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 16×16 5 fade 1 @C · 5/5 · |
|FX|105. Hot sparks|P1|fx/hot_sparks.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 12×12 4 fade 1 @C · 4/4 · |
|FX|106. Steam|P1|fx/steam.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 32×48 6 rise 1 @16,44 · 6/6 · |
|FX|107. Shutdown burst|P0|fx/shutdown_small.png<br>fx/shutdown_core.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 64×64 6/10 break/core 1 @C · 16/16 · |
|FX|108. Dash wake|P0|fx/dash_wake.png|Y|Y|Y|Y|N|Y|Yes|PARTIAL|B7 · 48×24 4 fade R @C · 4/4 · fixed stamp along moving trail|
|FX|109. Pickup glint|P1|fx/pickup_glint.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 16×16 5 blink 1 @C · 5/5 · |
|FX|110. Repair cross|P1|fx/repair_cross.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 24×24 5 rise 1 @C · 5/5 · |
|FX|111. Ambient motes|P1|fx/ambient_motes.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 8×8 3 static 1 @C · 3/3 · |
|FX|112. Phase shock|P1|fx/phase_shock.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 128×64 8 burst 1 @C · 8/8 · |
|FX|113. Arrival|P1|fx/arrival.png|Y|Y|Y|Y|Y|Y|Yes|DONE|B7 · 48×48 6 open 1 @24,36 · 6/6 · |

All files on disk matched manifest paths plus manifest.json. No missing file or orphan. 196 native PNGs hold 2,805 slots. Of these, 2,792 are mapped above. Extra outputs are weapons/capacitor_blade_master.png (1) and enemies/gate_guard_block.png (12, additional T04 block request), plus their doubles where listed. The 148 double sheets are delivery derivatives. No other unplanned native PNG was found.

## 4. Integration

I inspected last_echo_game.py (G), last_echo/steel_art.py (S), the helpers below and direct blit records from docs/review/T*/pixels.txt. Those historical traces contain 150 of the 154 wired=true keys. The four others are ui/instrument_bezels, meter_strips, card and rarity_trim, drawn through composition helpers. The table uses source reachability plus checks and captures, never a successful load alone.

|Family|Evidence for Steel ON|
|---|---|
|Player and weapons|G.draw_player to machines.draw_unit to S.pose and S.player, plus S.impact. tests/test_service_art.py covers hurt, death, revive, dash, guard, halo and rear ordering. G.main reads the halo profile. Finisher and weapons/finish remain preview-only.|
|Enemies and boss|G.draw_enemy, draw_render_item, enemy_visuals.EnemyAnimations.update, S.enemy_frame/draw_enemy/elite_badge/core_frame/boss_impact/repair_pulse/mortar_frame. Named ENEMY_KITS plus separate Architect and tower. Split, block, escape and phase clips use state/event branches.|
|Traps|asset_visuals.draw_traps to traps.draw, S.trap_frame/trap_tile, existing tower warning ring.|
|World and sky|G.RenderMap.draw_cached_floor and draw_scene, S.wall_mask (module function), cut_wall, contact_shadow, track_shadows and ArchiveBackground.draw. Bulkhead masks do not supply separate diagonal inserts.|
|Loot, perks and services|G.draw_playfield spins salvage_coin. G.draw_shop selects icons by key and S.card. G.draw_instruments, draw_hud, draw_loading, draw_menu, draw_steel_options and main use S.marker/meter/bezel/overview/button/cursor and Bitmap.render. Third combo chip cannot be selected.|
|Combat and environment FX|G.draw_effect, draw_enemy, draw_playfield and draw_player, S.warning, patterned_shape, sentry_beam, ambient, transient, floor_fx, track_environment and impact. traps.draw stamps steam and electrical arc. S.skid_trail draws two lines, not the dash-wake sprite.|

Python imported ACTORS, ROSTERS, ENEMY_KITS, PERKS and SHOP_PRICES and checked set equality and icon paths. All ten roster roles are covered. ACTORS also has Architect. Mortar is separate. All 18 perks have icons. Repair and Overclock have service icons. Rewards.buy keys health, speed and dash have backend-only designs and heal shares Repair. No unmatched key.

**Approved wired=false**  world/shutter, loot/repair_kit, loot/charge_cell, loot/access_key, icons/resonance, icons/laminate, icons/slipstream, icons/magnet, icons/health, icons/speed, icons/dash.

**Missing both priority and wired**  player/service_unit_idle, player/service_unit_run, player/service_unit_dash, player/service_unit_cut_1, player/service_unit_cut_2, player/service_unit_dash_strike, player/service_unit_finisher, player/service_unit_hurt, player/service_unit_death, player/service_unit_spawn, player/service_unit_revive, player/halo, weapons/capacitor_blade_master, weapons/capacitor_blade, weapons/energized, weapons/forearm, weapons/cut_1, weapons/cut_2, weapons/finish, weapons/dash, weapons/spark, weapons/flash, weapons/guard, world/tread, world/bulkhead, world/contact_shadow, loot/salvage_coin, ui/panel, ui/button, ui/reticle, ui/font.

**Old/shared visuals still reachable.** G.draw_render_item keeps asset_visuals.draw_moon_prop for non-pillar cover and breakables, moon_visuals.draw_tower on legacy slots and draw_block fallback. Cached debug floor, F1 hitboxes, wall cut logic, changed-pixel silhouettes and map geometry remain procedural. G.draw_enemy retains the ram pulse, shared geometry. G.draw_scene retains game.beams if populated. G.draw_effect has generic stepped sparks. G.draw_playfield retains floating numbers and radial dots. HUD low-HP border, dynamic text layout, card denial shake, menu labels, cursor positioning and presentation remain in code. The screen-space skid lines and clipped outlines are Steel-specific procedural elements. Legacy unknown-enemy fallback remains, with no uncovered live role. See [path inventory](ART_PARITY.md) for individual helpers. The boss capture visibly mixes light legacy cover with dark Steel paving. T18 pixels.txt reports 6,635 out-of-palette composite pixels there. This is separate from direct sheet lint.

## 5. Automated checks

Ran .venv/Scripts/python.exe -B tools/art/lint_assets.py. Exit 0.

~~~text
PASS 196 native + 148 double sheets, 2805 cells | 24-color whitelist | alpha 0/255 | manifest, sizes, pivots, mirrored feet, sockets, timing, unique animation frames, wall seams OK
~~~

Ran .venv/Scripts/python.exe -m pytest -q -p no:cacheprovider with PYTHONDONTWRITEBYTECODE=1 and dummy SDL video/audio, first LAST_ECHO_ART=off then steel. Both exited 1. Captured summary tails below. Compared failure names including courier to tests/baseline_failures.txt. No new or disappearing identities. The historical seven failures and two errors now appear as nine pytest failures, including AttributeErrors for absent GATE and hunter_state. A baseline match is not a green test suite.

~~~text
off
E           AttributeError: module 'last_echo_game' has no attribute 'hunter_state'

tests\test_rework.py:14: AttributeError
=========================== short test summary info ===========================
FAILED tests/test_asset_usage.py::AssetUsage::test_sheets - AttributeError: m...
FAILED tests/test_cues.py::CueTests::test_hue_separation - AssertionError: 0....
SUBFAILED(role='courier') tests/test_echo_mind.py::RoomBot::test_roles - Asse...
FAILED tests/test_last_echo.py::TemplateTests::test_each_template_stamps_in_sample_seeds
FAILED tests/test_last_echo.py::TemplateTests::test_native_room_minimum_and_iterable_generation
FAILED tests/test_last_echo.py::TemplateTests::test_template_for_wave - Asser...
FAILED tests/test_last_echo_step0.py::StepZeroTests::test_boss_template_every_fifth_wave
FAILED tests/test_rework.py::Rework::test_light - AssertionError: Tuples diff...
FAILED tests/test_rework.py::Rework::test_replay - AttributeError: module 'la...
9 failed, 128 passed, 114 subtests passed in 62.97s (0:01:02)
1
steel
E           AttributeError: module 'last_echo_game' has no attribute 'hunter_state'

tests\test_rework.py:14: AttributeError
=========================== short test summary info ===========================
FAILED tests/test_asset_usage.py::AssetUsage::test_sheets - AttributeError: m...
FAILED tests/test_cues.py::CueTests::test_hue_separation - AssertionError: 0....
SUBFAILED(role='courier') tests/test_echo_mind.py::RoomBot::test_roles - Asse...
FAILED tests/test_last_echo.py::TemplateTests::test_each_template_stamps_in_sample_seeds
FAILED tests/test_last_echo.py::TemplateTests::test_native_room_minimum_and_iterable_generation
FAILED tests/test_last_echo.py::TemplateTests::test_template_for_wave - Asser...
FAILED tests/test_last_echo_step0.py::StepZeroTests::test_boss_template_every_fifth_wave
FAILED tests/test_rework.py::Rework::test_light - AssertionError: Tuples diff...
FAILED tests/test_rework.py::Rework::test_replay - AttributeError: module 'la...
9 failed, 128 passed, 114 subtests passed in 71.88s (0:01:11)
1
~~~

Ran tools/art/engine_shots.py main and tools/art/gate_render.py flag_off with Python -B and unittest.mock redirection of PNG saves/reopens to BytesIO and suppression of directory and text writes. No change to comparison math. Compared native RGB bytes against docs/review/T00/reference. All six matched. This verifies those frames only. Full pixel identity across all scenes and against pre-T00 gameplay is **NOT VERIFIED**.

~~~text
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.3)
default: 2x OK, unexpected 0, legacy 0, legacy overlays 27
grayscale: 2x OK, unexpected 0, legacy 0, legacy overlays 27
zoom_1: 2x OK, unexpected 0, legacy 0, legacy overlays 27
zoom_2: 2x OK, unexpected 0, legacy 0, legacy overlays 0
coin: 2x OK, unexpected 0, legacy 0, legacy overlays 27
swing_000: 2x OK, unexpected 0, legacy 0, legacy overlays 27
swing_045: 2x OK, unexpected 0, legacy 0, legacy overlays 27
swing_090: 2x OK, unexpected 0, legacy 0, legacy overlays 27
swing_135: 2x OK, unexpected 0, legacy 0, legacy overlays 27
swing_180: 2x OK, unexpected 0, legacy 0, legacy overlays 27
swing_225: 2x OK, unexpected 0, legacy 0, legacy overlays 27
swing_270: 2x OK, unexpected 0, legacy 0, legacy overlays 27
swing_315: 2x OK, unexpected 0, legacy 0, legacy overlays 27
shop: 2x OK, unexpected 0, legacy 0, legacy overlays 0
PASS 14 PNGs, 640x400 to 1280x800. Counts in native pixels. Grayscale checked against converted reference.

6 exact RGB matches at default camera zoom
~~~

## 6. Visual review

I viewed the current in-memory seed 42 engine_shots swing crops at 0 to 315 degrees in 45-degree increments and a grayscale coin crop. I rendered current idle alpha masks of all ten roles, Architect and mortar black over the central tread color. Also opened [roster](review/T18/roster/silhouettes.png), [lineup](review/T18/lineup.png), [play](review/T18/play_gray.png), [boss](review/T18/boss_gray.png), [shop](review/T18/hover.png), [icon contact sheet](review/T12/icons_4x_gray.png), [trap cycle](review/T08/cycle_gray.png) and [warning corridor](review/T08/corridor_warning_gray.png). These saved boards are historical comparisons. I ran preview.wall_strip in memory and inspected both long runs, corner, tee and cross. Top rails and side bands meet without visible holes, consistent with the lint seam check.

The visor, shoulder and salvage glint stay light in gray. Scout forks and narrow legs lose contrast first. Ram and brute share a broad base but differ in height. Borer has a clean cone. Drone has a distinct rotor opening. The Architect crown reads well. Warning borders stand out against the floor throughout the cycle, but an isolated glyph does not always identify the hazard. No claim of universal colorblind readability.

I compared grip sockets on all eight blade rows, including both energized frames, to the blit pivot. All match. Every non-death service pose has hand and shoulder sockets. S.player places the grip at the hand and draws rear weapons behind the torso. I saw no obvious floating blade in the eight mid-swing samples. Rear occlusion and the bright effect prevent full visual confirmation of every frame and direction combination. Exact grip contact in all poses is **NOT VERIFIED**.

**Arc mismatch.** G.apply_player_slash and constants.py use 0.95 cells, base half-width 42 degrees, active fraction 0.34 to 0.62, plus reach and sweep changes. tools/art/generate.py cut uses fixed end angles, spans and radii, for example cut_1 ends at 55 degrees on its last frame. S.player snaps to a baked bearing and offsets the effect 14 native pixels above the foot. The crescent follows attack direction and time but cannot trace the exact changing hit area.

### Fifteen weakest observed visuals

Qualitative ranking from the images and checks above. Missing art is listed separately.

1. Tread. Large open rooms repeat the same small tile marks with no hatch or seam variant.
2. Contact shadows. Two medium ellipses stand in for the wide boss tracks. There is no single boss contact mask.
3. Bulkheads. The continuous straight rails work, but long borders lack a lower-height silhouette.
4. Fork scout. Its dark prongs and feet recede at floor seams in grayscale.
5. Stack press. The lower track mass merges into a solid wide bar in silhouette.
6. Rail plow. Its front-on blade loses its brake detail in silhouette and resembles a short brute base.
7. Relay. The narrow antenna becomes a small spike above a compact dark knot.
8. Dispatch unit. The case reads like a projecting arm without its color cue.
9. Mortar column. The rounded idle crown and narrow trunk hide the gun opening in silhouette.
10. Pressure plate. The small idle diamond resembles floor trim at native scale.
11. Laser pair. The two end posts and thin connecting line carry less value contrast than the warning border.
12. Electric panel. Its warning bolt competes with the diagonal hatching in the corridor.
13. Cut 1. In the upward sample the white crescent crosses the helmet and obscures the grip.
14. Reflex. The hooked arrow encloses a very small jagged mark in the grayscale contact sheet.
15. Afterimage. Two overlapping right-angle masses read like blocks before they read like motion.

## 7. Gameplay safety

Used git rev-parse 35fd6e2^ to select 5ad5159, parent of the initial style-test commit. git diff --stat 5ad5159 includes tracked local edits. Full pre-report total was 1,886 files changed, 50,487 insertions, 119 deletions. The filtered stat below includes every changed path outside docs and assets. git diff --name-status 5ad5159 -- assets ':!assets/steel_archive' returned zero paths. git diff --diff-filter=D --name-only 5ad5159 -- assets was empty. No old asset deletion in this net comparison.

~~~text
AGENTS.md                              |   7 +
 last_echo/asset_visuals.py             |  10 +-
 last_echo/enemy_visuals.py             |   9 +-
 last_echo/machines.py                  |   4 +-
 last_echo/sprite_colors.py             |   2 +-
 last_echo/steel_art.py                 | 710 +++++++++++++++++++++++++++++++++
 last_echo/traps.py                     |  15 +-
 last_echo_game.py                      | 566 +++++++++++++++++++++-----
 tests/baseline_failures.txt            |  10 +
 tests/test_service_art.py              |  84 ++++
 tests/test_steel_architect.py          |  83 ++++
 tests/test_steel_art.py                |  78 ++++
 tests/test_steel_cards.py              |  58 +++
 tests/test_steel_enemies.py            | 169 ++++++++
 tests/test_steel_hud.py                |  44 ++
 tests/test_steel_mortar.py             |  62 +++
 tests/test_steel_sky.py                |  59 +++
 tests/test_steel_traps.py              |  59 +++
 tools/art/batch1_shots.py              | 192 +++++++++
 tools/art/engine_shots.py              | 137 +++++++
 tools/art/gate.py                      | 240 +++++++++++
 tools/art/gate_render.py               | 446 +++++++++++++++++++++
 tools/art/gate_worker.py               |  79 ++++
 tools/art/generate.py                  | 542 +++++++++++++++++++++++++
 tools/art/lint_assets.py               | 435 ++++++++++++++++++++
 tools/art/p2_gallery.py                | 115 ++++++
 tools/art/preview.py                   | 144 +++++++
 tools/art/scenes.py                    | 558 ++++++++++++++++++++++++++
 tools/art/sprites/architect.py         | 317 +++++++++++++++
 tools/art/sprites/architect_attacks.py | 196 +++++++++
 tools/art/sprites/blade.py             |  78 ++++
 tools/art/sprites/cards.py             | 122 ++++++
 tools/art/sprites/combat_fx.py         |  61 +++
 tools/art/sprites/environment_fx.py    | 130 ++++++
 tools/art/sprites/excavators.py        | 433 ++++++++++++++++++++
 tools/art/sprites/guard.py             | 396 ++++++++++++++++++
 tools/art/sprites/hazards.py           | 223 +++++++++++
 tools/art/sprites/instruments.py       | 103 +++++
 tools/art/sprites/interceptors.py      | 327 +++++++++++++++
 tools/art/sprites/menus.py             |  49 +++
 tools/art/sprites/p2.py                | 261 ++++++++++++
 tools/art/sprites/press.py             | 208 ++++++++++
 tools/art/sprites/ranged.py            | 367 +++++++++++++++++
 tools/art/sprites/scout.py             | 229 +++++++++++
 tools/art/sprites/service.py           | 240 +++++++++++
 tools/art/sprites/shaft.py             | 170 ++++++++
 tools/art/sprites/shop_icons.py        | 291 ++++++++++++++
 tools/art/sprites/support.py           | 257 ++++++++++++
 tools/build_web.py                     |  84 +++-
 49 files changed, 9340 insertions(+), 119 deletions(-)
~~~

Diff review by responsibility

- AGENTS.md records project rules. tests/baseline_failures.txt pins the existing exceptions. test_service_art covers the android and sword. test_steel_art covers loader and projection behavior. Other test_steel_* files cover the named Architect, cards, enemies, HUD, mortar, sky and trap paths. tools/art contains generation, scene, validation and review tooling. tools/build_web.py handles staging and web presentation.
- last_echo/asset_visuals.py passes Steel to warnings and traps. enemy_visuals.py separates courier escape from death. machines.py dispatches player drawing. sprite_colors.py has the local None fallback. steel_art.py loads, selects and renders the replacement cells. traps.py branches in drawing.
- last_echo_game.py routes display, background, floor, queue, menus, pointer, zoom and FX. Game-event additions record visual timestamps and references. Mortar and shutdown effects receive art_kind even with the flag off, with original effect arguments retained. These metadata assignments are outside the flag. The camera and user-visible rendering can differ in Steel.
- No changes found to rule constants, collision module, NPC profiles, navigation, rewards, templates or map generation. Reviewed game diff for rule edits and found no intentional damage, AI, balance or simulation timing change. Equivalence of every random run is **NOT VERIFIED**. The revision name c426d1f alone does not establish a gameplay change.

**Sword.** G.main uses aim_view.screen_to_map with the vertical weapon offset. G.update_player uses atan2 and snapshots the direction. Attack1 then Attack3 are steps 1 and 2. DashAttack is separate. There is no third step. G.apply_player_slash sets freeze to .035 s and shake to .09 s on hit. LEGACY_PULSE_ENABLED is false. Searching G and rewards.py found G.draw_hud still has HOLD LMB FIRE in OFF, draw_instruments has a conditional HOLD TO FIRE fallback, and Tempo still says +10% fire rate. The Steel pointer uses hotspot (1,1) and ready/busy use (8,8). init_display hides the OS cursor but does not explicitly restore it on in-process OFF reinitialization. Native pointer restoration **NOT VERIFIED**.

## 8. Web and performance

I read tools/build_web.py steel_files and main. The manifest supplies path and double, and the loader and JSON are staged. No fresh build under the one-file restriction. Instead I reopened build/archive_stage_cc_a_x1c/build/web via zipfile and tarfile. All 376 members expected from today's staging list matched current bytes in both archives, including the pygame import and Steel flag prepended to staged main.py. APK 2,115,297 bytes, tar.gz 2,040,582 bytes, total web directory 4,187,686 bytes. [T18](ART_PARITY.md) records successful title and play plus an Edge-blocked BrowserFS CDN request. Current network availability and clean build reproducibility are **NOT VERIFIED**.

Read [T18 samples](review/T18/off_on_ms.json). Median trial p95 was 9.623 ms OFF and 5.892 ms Steel. These are historical uncapped headless results. No fresh benchmark or live FPS check in T19. Review LICENSES_TODO.md before public distribution.

## Appendix. Physical grid evidence

Native file dimensions from Pillow. One line per manifest entry. The 2x column reports actual paired files checked. State names are printed where explicitly present. Otherwise the key or atlas convention identifies the content.

|Path|PNG px|Columns x rows|Pivot|Priority|Wired|State or slots|2x|
|---|---|---|---|---|---|---|---|
|boss/architect_death.png|1536x384|16x4|[48, 80]|P0|True|death|Y|
|boss/architect_hurt.png|288x384|3x4|[48, 80]|P0|True|hurt|Y|
|boss/architect_idle.png|576x384|6x4|[48, 80]|P0|True|idle|Y|
|boss/architect_move.png|768x384|8x4|[48, 80]|P0|True|move|Y|
|boss/clamp_active.png|480x384|5x4|[48, 80]|P0|True|active|Y|
|boss/clamp_recover.png|480x384|5x4|[48, 80]|P0|True|recover|Y|
|boss/clamp_wind.png|768x384|8x4|[48, 80]|P0|True|wind|Y|
|boss/core_open_2.png|768x384|8x4|[48, 80]|P0|True|open_2|Y|
|boss/core_open_3.png|768x384|8x4|[48, 80]|P0|True|open_3|Y|
|boss/core_plates.png|288x384|3x4|[48, 80]|P0|True|plates|Y|
|boss/overload_active.png|576x384|6x4|[48, 80]|P0|True|active|Y|
|boss/overload_recover.png|480x384|5x4|[48, 80]|P0|True|recover|Y|
|boss/overload_wind.png|768x384|8x4|[48, 80]|P0|True|wind|Y|
|boss/piston_active.png|480x384|5x4|[48, 80]|P0|True|active|Y|
|boss/piston_recover.png|480x384|5x4|[48, 80]|P0|True|recover|Y|
|boss/piston_wind.png|768x384|8x4|[48, 80]|P0|True|wind|Y|
|enemies/core_drill_attack.png|240x192|5x4|[24, 40]|P1|True|attack|Y|
|enemies/core_drill_death.png|288x192|6x4|[24, 40]|P1|True|death|Y|
|enemies/core_drill_hurt.png|96x192|2x4|[24, 40]|P1|True|hurt|Y|
|enemies/core_drill_idle.png|192x192|4x4|[24, 40]|P1|True|idle|Y|
|enemies/core_drill_move.png|288x192|6x4|[24, 40]|P1|True|move|Y|
|enemies/core_drill_windup.png|288x192|6x4|[24, 40]|P1|True|windup|Y|
|enemies/dispatch_unit_attack.png|192x192|4x4|[24, 40]|P1|True|attack|Y|
|enemies/dispatch_unit_death.png|288x192|6x4|[24, 40]|P1|True|death|Y|
|enemies/dispatch_unit_escape.png|240x192|5x4|[24, 40]|P1|True|escape|Y|
|enemies/dispatch_unit_hurt.png|96x192|2x4|[24, 40]|P1|True|hurt|Y|
|enemies/dispatch_unit_idle.png|192x192|4x4|[24, 40]|P1|True|idle|Y|
|enemies/dispatch_unit_move.png|384x192|8x4|[24, 40]|P1|True|move|Y|
|enemies/dispatch_unit_windup.png|144x192|3x4|[24, 40]|P1|True|windup|Y|
|enemies/elite_badge.png|64x16|4x1|[8, 8]|P0|True|pulse|Y|
|enemies/fork_scout_attack.png|160x160|4x4|[20, 36]|P0|True|attack|Y|
|enemies/fork_scout_death.png|240x160|6x4|[20, 36]|P0|True|death|Y|
|enemies/fork_scout_hurt.png|80x160|2x4|[20, 36]|P0|True|hurt|Y|
|enemies/fork_scout_idle.png|160x160|4x4|[20, 36]|P0|True|idle|Y|
|enemies/fork_scout_move.png|240x160|6x4|[20, 36]|P0|True|move|Y|
|enemies/fork_scout_windup.png|160x160|4x4|[20, 36]|P0|True|windup|Y|
|enemies/gate_guard_attack.png|280x224|5x4|[28, 48]|P0|True|attack|Y|
|enemies/gate_guard_block.png|168x224|3x4|[28, 48]|P0|True|block|Y|
|enemies/gate_guard_death.png|392x224|7x4|[28, 48]|P0|True|death|Y|
|enemies/gate_guard_hurt.png|168x224|3x4|[28, 48]|P0|True|hurt|Y|
|enemies/gate_guard_idle.png|224x224|4x4|[28, 48]|P0|True|idle|Y|
|enemies/gate_guard_move.png|336x224|6x4|[28, 48]|P0|True|move|Y|
|enemies/gate_guard_windup.png|280x224|5x4|[28, 48]|P0|True|windup|Y|
|enemies/indexer_attack.png|120x160|3x4|[20, 36]|P0|True|attack|Y|
|enemies/indexer_death.png|200x160|5x4|[20, 36]|P0|True|death|Y|
|enemies/indexer_hurt.png|80x160|2x4|[20, 36]|P0|True|hurt|Y|
|enemies/indexer_idle.png|160x160|4x4|[20, 36]|P0|True|idle|Y|
|enemies/indexer_move.png|160x160|4x4|[20, 36]|P0|True|move|Y|
|enemies/indexer_split.png|160x160|4x4|[20, 36]|P0|True|split|Y|
|enemies/indexer_windup.png|160x160|4x4|[20, 36]|P0|True|windup|Y|
|enemies/mortar_column_break.png|288x72|6x1|[24, 60]|P0|True|break|Y|
|enemies/mortar_column_fire.png|144x72|3x1|[24, 60]|P0|True|fire|Y|
|enemies/mortar_column_hurt.png|96x72|2x1|[24, 60]|P0|True|hurt|Y|
|enemies/mortar_column_idle.png|384x72|8x1|[24, 60]|P0|True|idle|Y|
|enemies/mortar_column_lock.png|240x72|5x1|[24, 60]|P0|True|lock|Y|
|enemies/mortar_column_ruin.png|48x72|1x1|[24, 60]|P0|True|ruin|Y|
|enemies/optic_sentry_attack.png|144x192|3x4|[24, 40]|P0|True|attack|Y|
|enemies/optic_sentry_death.png|288x192|6x4|[24, 40]|P0|True|death|Y|
|enemies/optic_sentry_hurt.png|96x192|2x4|[24, 40]|P0|True|hurt|Y|
|enemies/optic_sentry_idle.png|192x192|4x4|[24, 40]|P0|True|idle|Y|
|enemies/optic_sentry_move.png|288x192|6x4|[24, 40]|P0|True|move|Y|
|enemies/optic_sentry_windup.png|240x192|5x4|[24, 40]|P0|True|windup|Y|
|enemies/phase_skid_attack.png|240x192|5x4|[24, 40]|P1|True|attack|Y|
|enemies/phase_skid_death.png|288x192|6x4|[24, 40]|P1|True|death|Y|
|enemies/phase_skid_hurt.png|96x192|2x4|[24, 40]|P1|True|hurt|Y|
|enemies/phase_skid_idle.png|192x192|4x4|[24, 40]|P1|True|idle|Y|
|enemies/phase_skid_move.png|192x192|4x4|[24, 40]|P1|True|move|Y|
|enemies/phase_skid_windup.png|192x192|4x4|[24, 40]|P1|True|windup|Y|
|enemies/rail_plow_attack.png|224x192|4x4|[28, 40]|P1|True|attack|Y|
|enemies/rail_plow_death.png|392x192|7x4|[28, 40]|P1|True|death|Y|
|enemies/rail_plow_hurt.png|112x192|2x4|[28, 40]|P1|True|hurt|Y|
|enemies/rail_plow_idle.png|224x192|4x4|[28, 40]|P1|True|idle|Y|
|enemies/rail_plow_move.png|336x192|6x4|[28, 40]|P1|True|move|Y|
|enemies/rail_plow_windup.png|280x192|5x4|[28, 40]|P1|True|windup|Y|
|enemies/relay_attack.png|192x192|4x4|[24, 40]|P1|True|attack|Y|
|enemies/relay_death.png|288x192|6x4|[24, 40]|P1|True|death|Y|
|enemies/relay_heal.png|240x192|5x4|[24, 40]|P1|True|heal|Y|
|enemies/relay_hurt.png|96x192|2x4|[24, 40]|P1|True|hurt|Y|
|enemies/relay_idle.png|192x192|4x4|[24, 40]|P1|True|idle|Y|
|enemies/relay_move.png|192x192|4x4|[24, 40]|P1|True|move|Y|
|enemies/relay_windup.png|240x192|5x4|[24, 40]|P1|True|windup|Y|
|enemies/stack_press_attack.png|280x224|5x4|[28, 48]|P0|True|attack|Y|
|enemies/stack_press_death.png|448x224|8x4|[28, 48]|P0|True|death|Y|
|enemies/stack_press_hurt.png|112x224|2x4|[28, 48]|P0|True|hurt|Y|
|enemies/stack_press_idle.png|224x224|4x4|[28, 48]|P0|True|idle|Y|
|enemies/stack_press_move.png|336x224|6x4|[28, 48]|P0|True|move|Y|
|enemies/stack_press_windup.png|336x224|6x4|[28, 48]|P0|True|windup|Y|
|fx/ambient_motes.png|24x8|3x1|[4, 4]|P1|True|dust, cinder, droplet|Y|
|fx/arrival.png|288x48|6x1|[24, 36]|P1|True|effect|Y|
|fx/dash_wake.png|192x24|4x1|[24, 12]|P0|True|effect|Y|
|fx/electrical_arc.png|96x24|4x1|[12, 12]|P1|True|effect|Y|
|fx/hot_sparks.png|48x12|4x1|[6, 6]|P1|True|effect|Y|
|fx/mortar_impact.png|288x48|6x1|[24, 24]|P0|True|effect|Y|
|fx/oil_dust.png|80x16|5x1|[8, 8]|P1|True|effect|Y|
|fx/phase_shock.png|1024x64|8x1|[64, 32]|P1|True|effect|Y|
|fx/pickup_glint.png|80x16|5x1|[8, 8]|P1|True|effect|Y|
|fx/repair_cross.png|120x24|5x1|[12, 12]|P1|True|effect|Y|
|fx/sentry_beam.png|64x8|4x1|[0, 4]|P0|True|effect|Y|
|fx/shutdown_core.png|640x64|10x1|[32, 32]|P0|True|effect|Y|
|fx/shutdown_small.png|384x64|6x1|[32, 32]|P0|True|effect|Y|
|fx/steam.png|192x48|6x1|[16, 44]|P1|True|effect|Y|
|fx/warning_patterns.png|32x8|4x1|[0, 0]|P0|True|effect|Y|
|icons/afterimage.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/crush.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/cull.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/dash.png|16x16|1x1|[8, 8]|P2|False|icon|-|
|icons/edge.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/fang.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/guard.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/health.png|16x16|1x1|[8, 8]|P2|False|icon|-|
|icons/heart.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/laminate.png|16x16|1x1|[8, 8]|P2|False|icon|-|
|icons/lunge.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/magnet.png|16x16|1x1|[8, 8]|P2|False|icon|-|
|icons/mend.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/overclock.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/phoenix.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/reach.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/reflex.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/refrain.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/repair.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/resonance.png|16x16|1x1|[8, 8]|P2|False|icon|-|
|icons/rhythm.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/slipstream.png|16x16|1x1|[8, 8]|P2|False|icon|-|
|icons/speed.png|16x16|1x1|[8, 8]|P2|False|icon|-|
|icons/stride.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/sweep.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/tempo.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|icons/toll.png|16x16|1x1|[8, 8]|P0|True|icon|-|
|loot/access_key.png|64x16|4x1|[8, 8]|P2|False|blink|Y|
|loot/charge_cell.png|64x16|4x1|[8, 8]|P2|False|pulse|Y|
|loot/repair_kit.png|64x16|4x1|[8, 8]|P2|False|pulse|Y|
|loot/salvage_coin.png|96x16|6x1|[8, 8]|-|-|-|Y|
|player/halo.png|128x16|4x1|[16, 8]|-|-|-|Y|
|player/service_unit_cut_1.png|288x192|6x4|[24, 40]|-|-|-|Y|
|player/service_unit_cut_2.png|288x192|6x4|[24, 40]|-|-|-|Y|
|player/service_unit_dash.png|192x192|4x4|[24, 40]|-|-|-|Y|
|player/service_unit_dash_strike.png|288x192|6x4|[24, 40]|-|-|-|Y|
|player/service_unit_death.png|432x192|9x4|[24, 40]|-|-|-|Y|
|player/service_unit_finisher.png|480x192|10x4|[24, 40]|-|-|-|Y|
|player/service_unit_hurt.png|144x192|3x4|[24, 40]|-|-|-|Y|
|player/service_unit_idle.png|192x192|4x4|[24, 40]|-|-|-|Y|
|player/service_unit_revive.png|288x192|6x4|[24, 40]|-|-|-|Y|
|player/service_unit_run.png|384x192|8x4|[24, 40]|-|-|-|Y|
|player/service_unit_spawn.png|384x192|8x4|[24, 40]|-|-|-|Y|
|sky/archive_shaft.png|640x400|1x1|[0, 0]|P0|True|static|-|
|sky/cables.png|320x200|1x1|[0, 0]|P1|True|static|-|
|sky/coolant_well.png|640x400|1x1|[0, 0]|P1|True|static|-|
|sky/furnace_well.png|640x400|1x1|[0, 0]|P1|True|static|-|
|sky/gantry.png|320x200|1x1|[0, 0]|P1|True|static|-|
|sky/vignette.png|160x100|1x1|[0, 0]|P1|True|static|-|
|traps/electric_panel_active.png|192x48|4x1|[24, 36]|P0|True|active|Y|
|traps/electric_panel_inactive.png|192x48|4x1|[24, 36]|P0|True|inactive|Y|
|traps/electric_panel_warning.png|192x48|4x1|[24, 36]|P0|True|warning|Y|
|traps/laser_pair_active.png|192x48|4x1|[24, 36]|P0|True|active|Y|
|traps/laser_pair_inactive.png|192x48|4x1|[24, 36]|P0|True|inactive|Y|
|traps/laser_pair_warning.png|192x48|4x1|[24, 36]|P0|True|warning|Y|
|traps/pressure_plate_active.png|192x48|4x1|[24, 36]|P0|True|active|Y|
|traps/pressure_plate_inactive.png|192x48|4x1|[24, 36]|P0|True|inactive|Y|
|traps/pressure_plate_warning.png|192x48|4x1|[24, 36]|P0|True|warning|Y|
|traps/spike_cassette_active.png|192x48|4x1|[24, 36]|P0|True|active|Y|
|traps/spike_cassette_inactive.png|192x48|4x1|[24, 36]|P0|True|inactive|Y|
|traps/spike_cassette_warning.png|192x48|4x1|[24, 36]|P0|True|warning|Y|
|traps/steam_vent_active.png|192x48|4x1|[24, 36]|P0|True|active|Y|
|traps/steam_vent_inactive.png|192x48|4x1|[24, 36]|P0|True|inactive|Y|
|traps/steam_vent_warning.png|192x48|4x1|[24, 36]|P0|True|warning|Y|
|ui/button.png|64x16|4x1|[0, 0]|-|-|normal, hover, down, disabled|-|
|ui/card.png|120x24|5x1|[0, 0]|P0|True|idle, hover, locked, sold, denied|-|
|ui/commands.png|208x16|13x1|[8, 8]|P1|True|reroll, continue, play, retry, restart, resume, menu, quit, pause, map, sound, shake, effects|-|
|ui/font.png|96x48|16x6|[0, 0]|-|-|-|Y|
|ui/hud_symbols.png|108x12|9x1|[6, 6]|P0|True|hp, dash, coin, threat, wave, score, streak, boss, remaining|-|
|ui/input_caps.png|64x16|4x1|[8, 8]|P1|True|group, mouse_l, mouse_r, blank|-|
|ui/instrument_bezels.png|80x16|5x1|[0, 0]|P0|True|vitals, wave, score, boss, hint|-|
|ui/map_pins.png|48x12|4x1|[6, 6]|P1|True|unknown, explored, player, boss|-|
|ui/menu_plates.png|1920x168|6x1|[160, 84]|P1|True|title, pause, defeat, victory, loading, shop|-|
|ui/meter_strips.png|64x10|4x1|[0, 0]|P0|True|hp, dash, boss, enemy|-|
|ui/panel.png|12x12|1x1|[0, 0]|-|-|-|-|
|ui/rarity_trim.png|72x24|3x1|[0, 0]|P1|True|common, rare, legendary|-|
|ui/reticle.png|51x17|3x1|[8, 8]|-|-|pointer, ready, busy|-|
|ui/status_chips.png|84x12|7x1|[6, 6]|P1|True|boost, revival, shield, combo_1, combo_2, combo_3, flawless|-|
|ui/title_logo.png|216x40|1x1|[108, 20]|P1|True|static|-|
|weapons/capacitor_blade.png|56x448|1x8|[28, 28]|-|-|-|Y|
|weapons/capacitor_blade_master.png|32x12|1x1|[5, 6]|-|-|-|-|
|weapons/cut_1.png|480x1536|5x16|[48, 48]|-|-|-|Y|
|weapons/cut_2.png|480x1536|5x16|[48, 48]|-|-|-|Y|
|weapons/dash.png|512x2048|4x16|[64, 64]|-|-|-|Y|
|weapons/energized.png|112x448|2x8|[28, 28]|-|-|-|Y|
|weapons/finish.png|640x2048|5x16|[64, 64]|-|-|-|Y|
|weapons/flash.png|72x384|3x16|[12, 12]|-|-|-|Y|
|weapons/forearm.png|32x24|2x2|[3, 6]|-|-|-|Y|
|weapons/guard.png|96x384|4x16|[12, 12]|-|-|-|Y|
|weapons/spark.png|120x384|5x16|[12, 12]|-|-|-|Y|
|world/bulkhead.png|768x64|16x1|[24, 52]|-|-|-|Y|
|world/contact_shadow.png|96x24|2x1|[24, 12]|-|-|small, medium|Y|
|world/shutter.png|384x144|8x2|[24, 60]|P2|False|closed, opening, opening, opening, opening, opening, opening, open|Y|
|world/tread.png|240x48|5x1|[24, 12]|-|-|plain_a, plain_b, plain_c, riveted, cracked|Y|

## 9. Decision

Open questions

- Should the third strike and status chip be formally removed from the live requirement or scheduled as separate gameplay work?
- Should fixed electrical stamps and motion-path wakes replace the directional R briefs? Should the skid use the same wake?
- Should the two local renderer edits be included in the eventual merge candidate?
- Who owns the nine baseline failures and the outstanding distribution checks?

**Exact next step.** Schedule a World-only pass starting with the six missing P0 rows and five absent tread/shadow variants. Verify their draws in a seeded room. Then address the five P1 World gaps, older manifest fields, reserved states and directional exceptions before rerunning this audit.

ALL 113 ROWS COMPLETE: NO

READY TO MERGE: NO

11 missing World rows and 23 partial rows block certification. No new test failure or sampled OFF mismatch was found.
