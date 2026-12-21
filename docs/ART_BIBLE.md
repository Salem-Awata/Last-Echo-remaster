# Last Echo | Steel Archive art bible

**Start here for every art task.** This is the production contract and asset catalog. The task block selects the rows and scenes in scope. Follow explicit user decisions when they change this document and record the decision. [ASSET_PLAN.md](ASSET_PLAN.md) records the historical audit and proposals. [AUDIT_REPORT.md](AUDIT_REPORT.md) describes the earlier checkout. Neither is a completion checklist for a later task.

## Task protocol

1. Read this file and the task block. Establish the starting Git revision, requested row IDs, existing draw paths and real clocks. Keep unrelated work separate.
2. Author the assigned art. Export with `python tools/art/generate.py` from the repository root. Add the manifest entries and flag-gated draw calls. Leave explicitly optional designs unwired. Never expand scope to fill adjacent rows.
3. Extend `tools/art/lint_assets.py` with the independent expected grids, state counts, pivots, directions and special checks. Add the task's scenes and covered manifest keys in `tools/art/scenes.py`.
4. Run `python tools/art/gate.py <TASK_ID>` before committing. Use the project environment with Python, pygame-ce, Pillow and pytest 9 (subtests). Review the actual failures. Never change a baseline to get a pass.
5. Open the images in `docs/review/<TASK_ID>/REPORT.md` yourself. Inspect 1× and 4×, full color, gray, silhouettes and in-engine use. Compare at the player's feet, during attacks and behind cover. Redo weak work and repeat verification. A green gate cannot judge design.
6. Commit only the task and its evidence as `art: <TASK_ID> <name>`. Keep the old paths available.
7. **STOP.** Report with the format below. Wait for the next task.

### Report format

- **Rows** — list done, partial and missing counts and names for this task. Done requires the requested art and validation plus a reachable steel draw or an explicitly approved `wired=false` entry. Loading a sheet alone does not count. A missing state or required field makes a row partial. No corresponding replacement means missing.
- **Cells authored** — give per-state counts and authored views. Report stored slots separately. Exclude mirrored copies, baked bearings of the same pose, 2× exports and reused layers from authored totals.
- **Files changed** — source grids, exports, manifest, hooks, tests, docs and commit ID.
- **Gate output** — paste results, new and baseline test failures, palette exceptions, flag-off comparisons, performance change and exit status.
- **Weaknesses** — name the asset, direction, frame or scene and the visible problem. Say what was not verified.
- **Open questions** — list unresolved decisions. Do not invent mechanics to resolve an art question.
- **Review paths** — link the report, screenshots, gray copies, lineup, silhouettes and 4× sheets.

## Identity and sector language

A municipal records vault after decades of leaks. The player is a small repair android with service-white enamel, a cyan visor and a capacitor sword. Machines have recessed red optics. Repeat drawer pulls, accession stripes, punched index tabs, cable runs, fasteners and ribbed housings. Keep silhouettes mechanical and legible. No animals, fantasy creatures, cave arch, glowing portal or new exit.

|Sector|Kit|Landmarks and motion|
|---|---|---|
|Steel Archive|cold|Slate floors, steel-blue archive racks, cold strip lights and dust|
|Ember Wilds|ash|Furnace grates, oxide pipes, soot and cinders|
|Void Marsh|dusk|Flooded conduits, coolant cables, violet reflections and droplets|

Use restrained light on steel top faces, darker detailed sides and readable walls. Avoid beige washout and black cliff strips. Use props as purposeful cover. Art never determines spawns, walkability, rewards or exits. Shutter and service pad are decorative. The shutter, three proposed pickups, four proposed perks and three backend icons are gallery-only until their draw paths are approved. Do not create mechanics or purchase cards for them. The 18 perks and Repair/Overclock services keep their existing behavior.

### Palette v1

The indices below match the ordered manifest palette. Use RGB from this table only, including hidden RGB in transparent pixels. Alpha is 0 or 255. Ink at alpha 0 is the clear cell background. The active material ramp uses at most three values.

|Index|Hex|Role|Index|Hex|Role|
|---:|---|---|---:|---|---|
|0|#0C1421|Ink, deep occlusion|12|#87A7B8|Edge steel|
|1|#1C2B3D|Gunmetal, panel depth|13|#AACAD2|Pale metal|
|2|#354C63|Slate, chassis shadow|14|#A6F5F1|Service and blade glint|
|3|#6789A0|Steel midtone|15|#F4FFFF|Hot highlight|
|4|#CCE4E8|Frost, protection and danger border|16|#603B36|Oxide shadow|
|5|#48DEE4|Cyan player and service hardware only|17|#925038|Oxide, dark wood|
|6|#C76E42|Rust hardware|18|#E59A59|Warm edge, salvage midtone|
|7|#E7424A|Hostile optics and alarm|19|#FFD579|Amber loot highlight|
|8|#162335|Recess and floor depth|20|#902D42|Danger shadow|
|9|#25394E|Quiet floor shadow|21|#68D6A1|Repair green|
|10|#40596E|Floor top|22|#383650|Deep coolant|
|11|#506D83|Raised floor lip|23|#897EB6|Void Marsh violet|

Damage uses a growing red hatch with a frost border. Protection uses pale frost or a hollow bracket. Repair uses a green cross. Salvage uses amber notches. Breakables have brown oxide bands and a lighter upper lip, without orange outlines or loot-yellow highlights. Communicate by shape and brightness too. Keep inactive, warning and active trap silhouettes distinct in gray.

## Pixel construction

- **Grid.** Internal 640×400. Ground diamond 48×24. Vertices at (24,0), (48,12), (24,24), (0,12) in continuous coordinates. Use half-open edges. Project grid deltas to (24 × (Δcol − Δrow), 12 × (Δcol + Δrow)) before camera and zoom. Round the final origin. Use the existing camera inverse for cursor conversion.
- **Scale.** Steel zoom is 1.0 or 2.0. Export 2× cells offline with nearest neighbor. Present the whole framebuffer only at integer nearest-neighbor multiples. No runtime rotation, scaling, smoothing or alpha fades of new sprites. No fractional art zoom, including overview. Use authored orientations or offline pivot mirrors. Clip and tile UI slices without stretching them.
- **Light.** Upper left, flat contiguous clusters, one light, one base and one shadow per material. Selective one-pixel silhouette edge, lit on the upper left and ink on the shadow side. Break the line at bright corners. Heavy machinery may have a two-pixel underside. No gradients, banding, pillow shading, stray singles, antialiasing or floor-tile outlines. Bake small occlusion under rivets and lips. Use opaque stepped or patterned contact shadows anchored separately beneath bodies.
- **Authorship.** Hand-author characters, enemies, boss and large props as palette-indexed pixel grids in `tools/art/sprites/*.py`. Use indexed layers with deliberate frame-specific placement. Draw icon motifs and blade angles by hand. Code-driven art generation is limited to tiles, masks, UI nine-slices, fonts, FX patterns and recolors. Packing, projection, exposure assembly and export are deterministic. No downloaded art, image models or rotating a drawing into new bearings.
- **Readability.** Match every new character against the repair unit and fork scout at the same native scale, reusing their proportions, selective outline and light. Maintain a clear value step between feet and the middle-dark floor. Keep dense floor marks near edges. Check solid black shapes on slate, a full grayscale room, 1× overview, crowds and 4× contacts. Fork means pursuit, plow means charge, door means guard, stacked drawers mean mass, mast means support and rotor means swarm. Distinguish the drill from the plow and the skid from the drone.
- **Direction.** For 2M, author front-right and rear-right. Reflect the left views at x′ = 2 × pivot_x − x, including sockets. Preserve the foot column and relight exposed corners. A baked 2M atlas uses front-right, rear-right, front-left, rear-left. For 4, paint all four independently in front-right, front-left, rear-right, rear-left order. Never derive them by mirroring. Map runtime indices by row name. Two-axis objects use +column and +row.

## Timing, combat and 2.5D

Use frame-by-frame animation and per-frame milliseconds. Provide anticipation, a readable held key pose and follow-through. Hold by extending duration. No accidental duplicates. Recovery starts on the last attack exposure and eases to idle. Never reverse the attack strip. Step particles through palette colors. Use the real clock rather than starting an independent action timer.

|Action|Clock and rule|
|---|---|
|Player movement|Idle 5–7 fps, run 10–13 fps. Dash four frames over the actual 0.15 s. Damage follows visual_hurt. Death uses the display clock during game over.|
|Sword|Use Game.update_player, SLASH_DURATION and SLASH_DAMAGE_START/END. At base speed a 300 ms swing deals damage at 34–62% (102–186 ms). Normalize with haste. The live chain is Attack1 → Attack3. DashAttack is a separate choice. Keep the third pose and finish effect preview-only. No third hit or gun.|
|Enemy attacks|Follow npc_states.ATTACK_PROFILES and actual phase_time for windup, attack and recovery. Use the live boss pattern and phase. Telegraph geometry stays in gameplay code. Art supplies pattern and edge detail only.|
|Hurt and death|Follow hit_flash and existing hurt clocks. Script the hit flash as a palette swap to #A6F5F1 and #F4FFFF. Use assets_config.DEATH_TIME as consumed by EnemyAnimations, including its fallback duration. Steel death uses authored frames, no shrinking or fading. Hold the final exposure until removal.|
|Traps|Use Game.trap_time and traps.draw. Inactive before 0.56, warning through the 0.30 window, active from 0.86 to the cycle end. Blink and change shape across all warning frames. Keep actual damage timing unchanged.|

- Face the aim during each locked swing. Keep the blade on the hand socket and forearm on the shoulder. Use separate rear sockets and put the weapon behind the rear torso. Use eight offline blade bearings at 45° and sixteen projected sweep bearings at 22.5° in world order. Compare actual cut edges against the hit cone, including dash and upgrades. A point above the foot for the arm is a cosmetic offset only.
- Ground pivot identifies the tile/foot position. Sort actors, props and walls with the existing render queue. Keep arm and blade in the actor slot. Split large structures into foot-sorted slices. Floor, shadows and trap plates precede upright bodies. Preserve foreground depth. If a visibility cue is requested, mask only actually covered pixels with a palette silhouette. No whole-character redraw above walls.
- Wall masks describe adjoining walls. E = 1 (+col), S = 2 (+row), W = 4 (−col), N = 8 (−row). Walkable flags are separate. Check straight runs on both axes, ends, inside and outside corners, T, cross, doorways, diagonal inserts and the outer rim. Side faces continue through joins without per-cell end caps. Full cubes keep 24 rows of cliff depth below the diamond.

## Integration and manifest

All replacements live behind `LAST_ECHO_ART=steel`. Default OFF must remain pixel-identical. Use flag-gated draw hooks through `last_echo/steel_art.py`. Never alter gameplay, collision, AI, damage, balance, wave flow, input rules, cooldowns or simulation timing. Never delete or overwrite old art. Keep original packs and legacy fallbacks. Do not patch over an old draw with an unconditional second draw.

Store untrimmed lossless RGBA PNGs below `assets/steel_archive/{player,weapons,enemies,boss,traps,world,sky,loot,icons,ui,fx}/`. Use lowercase ASCII snake_case. One animation per sheet unless the task specifies a state atlas. Columns advance time or variants, rows select directions. Fonts and icon libraries use row-major indexing. The manifest key is the stable extensionless relative path. A static state has zero duration and is selected explicitly. Keep the case of paths exact for web builds.

|Required per entry|Meaning|
|---|---|
|`path`, `cell`, `pivot`|Relative PNG path, [width,height] and [x,y] in native pixels. Pivot must lie inside the cell.|
|`rows`, `frames`, `durations_ms`|Ordered row names or bearings, columns per row and one integer duration per column. Specify state or states and loop behavior for clips.|
|`sockets`|Array indexed by row then frame. Each frame has a mapping of socket names to native pixel coordinates, empty if none. Validate bounds. Include hand, shoulder, blade grip/tip and joint where relevant.|
|`priority`, `wired`|P0 essential, P1 should-have or P2 optional. Boolean true only for the existing live steel draw. False only for explicitly unwired work. Loading alone is insufficient.|
|`palette_version`, mirror policy|Use version 1. The existing JSON spelling for mirror permission is `mirror_allowed`. Set it false for independent painted orientations. Never introduce a second conflicting switch.|
|`hit_markers`|Zero-based active frame indices, empty if inapplicable. These describe the simulation, never drive it.|
|Additional metadata|Use `double` for pre-exported 2×, `blade_layer` for front/rear ordering, `preview_only` on reserved designs, inset, hotspots, masks and indices as appropriate. Record authorship, source and license before distribution.|

Some pre-setup exports lack priority or wiring fields. Preserve them in setup. Supply complete metadata for new entries and normalize older entries when their task authorizes a change. After display initialization load once, validate against manifest, call convert_alpha, cache sliced cells and use the exact exported size. Keep text, fills and collision geometry dynamic. Before web delivery, stage the manifest, referenced files and loader through tools/build_web.py, verify case-sensitive paths, build from a clean stage, record size and load errors and review docs/LICENSES_TODO.md. The current gate does not certify web delivery or in-window FPS.

## Registering and running a task

Use a fresh task ID in `tools/art/scenes.py`. For example, a future tread review can register the following inside TASKS. The example creates no assets.

```python
"T01": Task(
    scenes=(Scene("floor", wave=1), Scene("cover", wave=2), Scene("boss", wave=5)),
    sheets=("world/tread",),
),
```

- A scene defaults to seed 42. Set ticks, angle in world degrees, attack, dash or a deterministic setup callback taking (game module, game, camera). A callback stages fixtures only. Center its camera on the reviewed subject. Include every live state and orientation the task needs. Register optional art in sheets for the gallery. The gate also detects changed native PNGs and manifest entries against the pre-task tree.
- The normal baseline is HEAD before committing the task. Rechecking an existing task resolves the parent of its matching commit. For multi-commit or exceptional history, set Task.base to the verified pre-task SHA. The gate extracts the game and assets to a temporary directory, never checks out another branch and never updates the baseline during a run.
- Run `python tools/art/gate.py T01` for that example after registration. The gate generates twice into temporary directories with two hash seeds, compares SHA-256 to all current kit files (manifest CRLF normalized), runs full lint, and compares both pytest modes to `tests/baseline_failures.txt`. A known failure may disappear. A new failure, including another failing role in the same subtest, blocks the task.
- Read `docs/review/<TASK_ID>/REPORT.md` and the linked images and logs. Steel captures are zoom 1, with exact 2× framebuffer presentation. The palette comparison isolates steel changes from legacy draws, disabling atmosphere, translucent wear and the legacy enemy rim only for diagnostic passes. Raw composite counts remain visible. Review direct blits in pixels.txt and confirm actual use in the image. Direct blits do not cover every font and panel call. The extra roster sheet uses legacy proxies for comparison. The task lineup shows current exports beside the player and scout.
- Fixed OFF references are in `docs/review/T00/reference/` from e8d50cc. Preserve them and the REFERENCE recipes. The gate never regenerates them. Compare decoded RGB at the default OFF camera, fixed simulation, pointer and SDL time. Missing or changed references must be investigated, never silently accepted.
- The seeded headless benchmark measures update, draw and present with steel ON. Interleave baseline and candidate in 10-frame blocks, alternating order. Use four samples per revision, seed 42 waves 2 and 5, 30 warmup and 240 timed frames per wave. Fail when the median p95 frame time exceeds 1.10 times the pre-task median p95. Record machine noise and regressions honestly. For release also test a real window near 60 FPS and verify all templates and boss phases.

## Production catalog

113 rows across 1,524 planned cells. P0 has 71 rows and 1,036 cells, P1 has 31 rows and 453 cells, P2 has 11 rows and 35 cells. Count each listed frame once per authored view. The catalog sets design targets. It does not claim that rows exist.

Production order is player and sword, world, cold roster, remaining machines and Architect, traps, UI, sky/loot/FX, integration and web parity, then approved optional designs. No fallback retirement without separate approval. Respect the current task's scope even if earlier batches remain unfinished.

E expands to idle/move/telegraph/attack/hurt/death. Courier attack represents an evasive burst. T expands to inactive/warning/active. C in the anchor column means integer center, TL means top left. Pointer hotspot is (1,1). A lone count against multiple static variants is the total. Icon tags C/R/L mean common/rare/legendary, S service, B backend purchase, N proposal. The heal key shares Repair. Use original ASCII glyph coverage until localization is separately specified.

In the direction column, R means **pre-exported bearings** under the current no-runtime-transform rule. The 32×12 blade is the right-facing source master. Baked 56×56 live cells pivot at (28,28). The existing arm has right/left indexed cells and attaches by joint. The third strike and finisher remain preview-only. The shutter is P2 and visual only.

|Category|Asset name|Purpose in game|Size px|Frames per animation|States|Directions|Anchor|Priority|
|---|---|---|---|---|---|---|---|---|
|Player|Service unit|breathing visor / locomotion / boost|48×48|4/8/4|idle/run/dash|2M|24,40|P0|
|Player|Strike poses|cut / reverse / heavy follow-through|48×48|6/6/10|hit1/hit2/hit3|2M|24,40|P0|
|Player|Dash strike|extended thrust|48×48|6|dash attack|2M|24,40|P0|
|Player|Damage|recoil / shutdown|48×48|3/9|hurt/death|2M|24,40|P0|
|Player|Boot|assemble / restart|48×48|8/6|spawn/revive|2M|24,40|P1|
|Player|Service halo|win cosmetic|32×16|4|pulse|1|C|P1|
|Sword|Capacitor blade|grip to tip, positive X|32×12|1/2|ready/energized|R|5,6|P0|
|Sword|Forearm|connect shoulder to grip|16×12|2|reach|R|3,6|P0|
|Sword|Cut 1 / return 2|cyan tapered opposite sweeps|96×96|5/5|cut/return|R|C|P0|
|Sword|Finisher / dash|white broad arc / narrow wake|128×128|5/4|finish/dash|R|C|P0|
|Sword|Contact|metal fragments and flash|24×24|5/3|spark/flash|R|C|P0|
|Sword|Guard|blocked blade ricochet|24×24|4|deflect cue|R|C|P0|
|Enemy|Fork scout (stalker)|patrol claw|40×40|4/6/4/4/2/6|E|2M|20,36|P0|
|Enemy|Stack press (brute)|tracked heavy crusher|56×56|4/6/6/5/2/8|E|2M|28,48|P0|
|Enemy|Optic sentry (ranger)|line shot, telescoping lens|48×48|4/6/5/3/2/6|E|2M|24,40|P0|
|Enemy|Gate guard (sentinel)|readable shield face|56×56|4/6/5/5/3/7|E|4|28,48|P0|
|Enemy|Relay (ravager)|support mast, repair allies|48×48|4/4/5/4/2/6/5|E/heal|2M|24,40|P1|
|Enemy|Indexer (drone)|rotor swarm and split|40×40|4/4/4/3/2/5/4|E/split|2M|20,36|P0|
|Enemy|Rail plow (ram)|charger with locking brake|56×48|4/6/5/4/2/7|E|2M|28,40|P1|
|Enemy|Core drill (borer)|sink and resurface|48×48|4/6/6/5/2/6|E|2M|24,40|P1|
|Enemy|Dispatch unit (courier)|flee, separate extraction|48×48|4/8/3/4/2/6/5|E/escape|2M|24,40|P1|
|Enemy|Phase skid (phantom)|high-speed interceptor|48×48|4/4/4/5/2/6|E|2M|24,40|P1|
|Enemy|Elite badge|overlay on any role|16×16|4|double chevron|1|C|P0|
|Enemy|Mortar column|fixed pillar gun, no movement|48×72|8/5/3/2/6/1|idle/lock/fire/hurt/break/ruin|1|24,60|P0|
|Boss|Architect chassis|three banks of index lights|96×96|6/8/3/16|idle/move/hurt/death|2M|48,80|P0|
|Boss|Architect I|sweeping clamp|96×96|8/5/5|wind/arc/recover|2M|48,80|P0|
|Boss|Architect II|linear piston|96×96|8/5/5|wind/lane/recover|2M|48,80|P0|
|Boss|Architect III|radial overload|96×96|8/6/5|wind/ring/recover|2M|48,80|P0|
|Boss|Core shutters|three persistent phase plates and two transitions with drone release|96×96|3/8/8|plates/I→II/II→III|2M|48,80|P0|
|Trap|Spike cassette|teeth rise|48×48|4/4/4|T|1|24,36|P0|
|Trap|Steam vent|grille opens|48×48|4/4/4|T|1|24,36|P0|
|Trap|Pressure plate|timed compression|48×48|4/4/4|T|1|24,36|P0|
|Trap|Electric panel|contact arcs|48×48|4/4/4|T|1|24,36|P0|
|Trap|Laser pair|two posts on one tile|48×48|4/4/4|T|1|24,36|P0|
|World|Tread|plain ×3, riveted ×2, seam, cracked, hatch|48×48|8|static cubes|1|24,12|P0|
|World|Cliff skirts|left/right/end/join|48×48|4|static|1|24,12|P0|
|World|Bulkheads|full cardinal mask library incl interior blocks|48×64|16|connections|1|24,52|P0|
|World|Corner inserts|4 concave + 4 convex|48×64|8|diagonal joins|1|24,52|P0|
|World|Low parapets|same masks, shorter height|48×48|16|connections|1|24,36|P1|
|World|Access tread|door steps ×3 and corridor inlay ×2|48×24|5|static|1|C|P0|
|World|Shutter|visual gate only if approved|48×72|1/6/1|closed/opening/open|2|24,60|P2|
|World|Rack cover|low cabinet along each axis|48×40|1|static|2|24,28|P0|
|World|Salvage crate|ribbed steel case|40×40|1/5|whole/break|1|20,30|P0|
|World|Coolant drum|banded cylinder|40×40|1/5|whole/break|1|20,30|P0|
|World|Service pad|decorative arrival cue|48×24|6|boot|1|C|P1|
|World|Wear|oil, chips, paper, stencils, bolts, cracks, grate, scuffs|48×24|8|static|1|C|P1|
|World|Sector kits|archive drawers, furnace pipes, coolant cables, 4 per zone|48×64|12|static|1|24,52|P1|
|World|Light pools|service and furnace spill|96×48|2|static|1|C|P1|
|World|Contact shadows|small, medium, heavy, boss|48×24|4|static masks|1|C|P0|
|Sky|Archive shaft|far steel ribs behind floor|640×400|1|static|1|TL|P0|
|Sky|Distant gantry / cable layers|parallax loops|320×200|2|static|1|TL|P1|
|Sky|Furnace and coolant wells|other sector backdrops|640×400|2|static|1|TL|P1|
|Sky|Vignette|edge grading mask|160×100|1|static|1|TL|P1|
|Loot|Salvage coin|notched disc|16×16|6|spin|1|C|P0|
|Loot|Repair kit|health proposal|16×16|4|pulse|1|C|P2|
|Loot|Charge cell|energy proposal|16×16|4|pulse|1|C|P2|
|Loot|Access key|lock proposal|16×16|4|blink|1|C|P2|
|Blade|Edge|beveled blade damage (C)|16×16|1|icon|1|C|P0|
|Blade|Reach|extended tip range (C)|16×16|1|icon|1|C|P0|
|Blade|Sweep|wide fan arc (C)|16×16|1|icon|1|C|P0|
|Blade|Fang|drain hook leech (R)|16×16|1|icon|1|C|P0|
|Blade|Crush|broken plate finisher (R)|16×16|1|icon|1|C|P0|
|Blade|Cull|threshold notch execute (R)|16×16|1|icon|1|C|P0|
|Blade|Refrain|double slash echo (L)|16×16|1|icon|1|C|P0|
|Blade|Resonance|ripple on third hit (N)|16×16|1|icon|1|C|P2|
|Armor|Heart|reinforced HP core (C)|16×16|1|icon|1|C|P0|
|Armor|Guard|layered shield reduction (R)|16×16|1|icon|1|C|P0|
|Armor|Phoenix|restart loop revive (L)|16×16|1|icon|1|C|P0|
|Armor|Laminate|first hit plating (N)|16×16|1|icon|1|C|P2|
|Mobility|Stride|boot speed (C)|16×16|1|icon|1|C|P0|
|Mobility|Lunge|dash blade damage (R)|16×16|1|icon|1|C|P0|
|Mobility|Reflex|reset arrow cooldown (R)|16×16|1|icon|1|C|P0|
|Mobility|Afterimage|offset boots repeat (L)|16×16|1|icon|1|C|P0|
|Mobility|Slipstream|post-dash speed (N)|16×16|1|icon|1|C|P2|
|Systems|Rhythm|linked ticks combo window (C)|16×16|1|icon|1|C|P0|
|Systems|Tempo|fast clock attack rate (C)|16×16|1|icon|1|C|P0|
|Systems|Mend|clear repair wrench (C)|16×16|1|icon|1|C|P0|
|Systems|Toll|kill salvage counter (C)|16×16|1|icon|1|C|P0|
|Systems|Magnet|pickup attraction (N)|16×16|1|icon|1|C|P2|
|Shop|Repair|heal 30 cross (S)|16×16|1|icon|1|C|P0|
|Shop|Overclock|boost next sector chip (S)|16×16|1|icon|1|C|P0|
|Shop|health|max HP pack (B)|16×16|1|icon|1|C|P2|
|Shop|speed|motor boost (B)|16×16|1|icon|1|C|P2|
|Shop|dash|cooldown coil (B)|16×16|1|icon|1|C|P2|
|UI|Panel|nine-slice, 4px corners|12×12|1|base|1|TL|P0|
|UI|Instrument bezels|vitals, wave, score, boss, hint|16×16|5|nine-slice|1|TL|P0|
|UI|Meter strips|HP, dash, boss, enemy fills|16×10|4|tile and clip|1|TL|P0|
|UI|Button|menu and service actions|16×16|4|normal/hover/down/disabled|1|TL|P0|
|UI|Card|choice and wide service panels|24×24|5|idle/hover/locked/sold/denied|1|TL|P0|
|UI|Rarity trim|one/two/three tabs|24×24|3|common/rare/legendary|1|TL|P1|
|UI|HUD symbols|HP, dash, coin, threat, wave, score, streak, boss, remaining|12×12|9|static|1|C|P0|
|UI|Commands|reroll, continue, play, retry, restart, resume, menu, quit, pause, map, sound, shake, effects|16×16|13|static|1|C|P1|
|UI|Input caps|WASD, LMB, RMB, Space, numbered keys via font|16×16|4|group/mouse L/mouse R/blank|1|C|P1|
|UI|Reticle|cursor and ready/cooldown|17×17|1/1/1|pointer/ready/busy|1|C|P0|
|UI|Bitmap face|ASCII 32–126 + fallback|6×8|96|glyph cells|1|TL|P0|
|UI|Title logo|stamped catalog lettering|216×40|1|static|1|C|P1|
|UI|Menu plates|title, pause, defeat, victory, loading, shop|320×168|6|headers/backplates|1|C|P1|
|UI|Map pins|unknown, explored, player, boss|12×12|4|markers|1|C|P1|
|UI|Status chips|boost, revival, shield, combo 1–3, flawless|12×12|7|static|1|C|P1|
|FX|Warning patterns|hatch fill and edge ticks clipped to analytic shapes|8×8|4|pulse|1|TL|P0|
|FX|Sentry beam|repeat along lane|16×8|4|fire|R|0,4|P0|
|FX|Mortar impact|target strike|48×48|6|burst|1|C|P0|
|FX|Electrical arc|vent cable discharge|24×24|4|jump|R|C|P1|
|FX|Oil dust|footfall and rubble|16×16|5|fade|1|C|P1|
|FX|Hot sparks|ambient weld|12×12|4|fade|1|C|P1|
|FX|Steam|vent plume|32×48|6|rise|1|16,44|P1|
|FX|Shutdown burst|small machine and boss explosions|64×64|6/10|break/core|1|C|P0|
|FX|Dash wake|android and skid trail|48×24|4|fade|R|C|P0|
|FX|Pickup glint|collection highlight|16×16|5|blink|1|C|P1|
|FX|Repair cross|heal pulse|24×24|5|rise|1|C|P1|
|FX|Ambient motes|dust, cinder, droplet|8×8|3|static|1|C|P1|
|FX|Phase shock|expanding ellipse|128×64|8|burst|1|C|P1|
|FX|Arrival|drone deployment|48×48|6|open|1|24,36|P1|
