# LAST ECHO — Progress & Architecture Log

School project. Goal: readable code a student can understand and explain.
Workflow: one phase at a time. After each phase: summary + how to test +
this file updated. Wait for approval before the next phase.

## Authoritative constraints (from project owner)

- Python + pygame-ce + standard library ONLY.
  NO NumPy, Pillow, Cython, PyTMX, threads, or file-system tricks.
- Must stay compatible with Pygbag (web) and deployable on Vercel.
  Main loop must be async-compatible: `await asyncio.sleep(0)` each frame.
- Preserve existing gameplay: movement, mouse aim, projectile combat,
  wave progression, health/damage, seed-based generation, isometric
  projection (TILE_WIDTH=48, TILE_HEIGHT=24), debug and overview modes.
- Do NOT rewrite from scratch. Small steps. Game runs after every step.
- Prefer graphics generated in Python (pygame.draw onto cached Surfaces)
  over external image files.
- Three layers: logic / rendering / UI. Rendering reads state, never
  decides gameplay.
- Logical grid is the ONLY source of truth for collision/pathfinding.
  Visual choices never change collision or connectivity.
- Coordinates: grid -> world -> camera -> screen. Entities store world
  coordinates, never pixels.
- Determinism: same seed = same layout. Separate random.Random for
  layout (seed) and visuals (seed + 1001).
- Create modules only when a phase needs them.
- Work on a branch, one commit per step, keep main stable.

NOTE on constraints: the "no NumPy" rule above contradicts the owner's
later instruction to add NumPy and then to benchmark before deciding.
Latest instruction (benchmark first, decision pending) wins for now;
NumPy stays until the owner decides. See the NumPy section below.

## Phase 0 — Repository Audit (DONE, no code changes)

### Repository inventory

| File | Lines | Role | Status |
|------|-------|------|--------|
| `last_echo_game.py` | 746 | Main game: logic + rendering + main loop | Active — to refactor |
| `mapgen.py` | 880 | Procedural map generation + validation + self-test | Active — preserve interface |
| `procedural_arena.py` | 533 | Map preview (walk around generated maps) | Active preview, desktop only |
| `arena_design_preview.py` | 453 | Old fixed-grid arena preview | Legacy |
| `main.py` | 168 | Old isometric demo (tile hover) | Legacy |
| `worldgeneration.py` | 561 | Old random map gen + Unity C# reference in docstring | Legacy |
| `requirements.txt` | 2 | pygame-ce==2.5.8, numpy>=2.0 | Needs decision (NumPy pending) |
| `README.md` | 1 | Title only | To improve later |

### Public API — `mapgen.py` (pure logic, no Pygame)

Constants: `EMPTY`, `CORRIDOR`, `ROOM`, `SPECIAL`, `WALKABLE`,
`DIRECTIONS`, `OPPOSITE`, `MAX_ROOMS` (15), `ROOM_TYPE_WEIGHTS`,
`PERSONALITY_PRESETS`.

- `rooms_for_wave(wave)` -> room count: `min(15, ceil(1 + (wave-1)*3/7))`
- `bfs_path(grid, start, goal)` -> shortest path or None
- `astar_path(grid, start, goal)` -> A* path or None (used for enemies)
- `GenerationError` — one generation attempt failed
- `GeneratorConfig` — dataclass of all tuning parameters
- `Room` — id, x/y/w/h, room_type, required; center/contains/cells/
  edge_cells/outside_cell
- `MapGrid` — logical collision grid: get/set/in_bounds/is_walkable/
  walkable_mask (NumPy only)
- `MapGraph` — edges between rooms: add_edge/has_edge/degree
- `MapGenerator` — `generate(seed)` (deterministic, retries with derived
  seeds), plus generation internals
- `MapValidator` — `validate()` -> list of errors (bounds/overlap,
  connectivity via flood-fill, dangling corridors)
- `self_test()` — 370 maps: 6 personalities x 50 seeds + 7 wave sizes

### Public API — `last_echo_game.py`

Logic (no Pygame calls inside these — headless testable):
- `Player` — world x/y, health 100, speed, radius, fire rate, aim
- `Enemy` — world x/y, health scales with wave, speed, A* path state
- `Projectile` — world x/y, direction, damage, lifetime
- `Effect` — visual-only: position, color, radius, life
- `Game` — owns generator/grid/player/enemies/projectiles/effects/
  score/wave/state. Methods: `update(dt, move, shoot, aim)`,
  `spawn_wave(n)`, `find_spawn_point()`, `walkable_at(x, y)`,
  `update_player/enemies/projectiles/effects`, `check_wave(dt)`

Rendering + entry point (Pygame):
- `world_to_screen` / `screen_to_map` — isometric projection (KEEP;
  moved to `iso_projection.py` in Phase 1A)
- `set_zoom` — dynamic zoom (moved to `camera.py` in Phase 1A)
- `draw_floor/wall/player/enemy/projectile/effect`, `draw_hud`
- `RenderMap` — precomputed unscaled floor/wall lists
- `parse_args` — seed and `--wave` CLI args
- `main()` — synchronous event loop (camera inline until Phase 1A)

### How the game works (data flow)

```
seed (+ optional wave)
  -> MapGenerator.generate(seed)        # deterministic layout
       rooms grow from a corner module via connection points
       graph edges -> Manhattan corridors -> logical grid
       spawn = most peripheral room; boss = farthest room
       MapValidator validates; invalid -> retry derived seed
  -> Game(seed, wave)                    # entities + wave 1
       update(dt, move, shoot, aim)      # logic only
  -> RenderMap + draw_* + draw_hud      # reads state, draws
```

### Known bugs to fix (owner list A–F + audit findings)

- **A. Enemy wall clipping** — `Game.update_enemies`: when A* returns no
  path, the `elif dist > 0.01` branch moves the enemy straight at the
  player with no collision check. Fix in Phase 3: move only to walkable
  positions, else wait/repath with cooldown.
- **B. Split draw order** — walls drawn in two passes around the player,
  actors sorted by x+y separately. Fix in Phase 2: one unified render
  queue sorted by feet depth (world_x + world_y), stable tie-break.
- **C. Player collision snag** — 4 corner points can catch corners.
  Fix in Phase 3: circle/AABB check, X and Y resolved separately
  (axis separation already exists — keep it).
- **D. Projectile tunneling** — collision checked only at final position
  after moving. At 60 FPS step is ~0.23 cells (safe), but at low FPS
  (dt cap 0.05 -> 0.7 cells) and fast enemies it can skip. Fix in
  Phase 3: substep along the path.
- **E. Full tile iteration per frame** — `on_screen()` culls drawing but
  the loop still visits every tile. Fix in Phase 5: chunk culling +
  cached static surfaces.
- **F. Surface creation in loop** — `draw_hud` creates a new overlay
  `Surface` every frame on game over. Fix: cache it.
- **G. NumPy vs constraints** — `mapgen.py` has optional NumPy import,
  `walkable_mask`, `_component_labels_numpy`; `requirements.txt` lists
  numpy. Owner's hard constraints FORBID NumPy, but the owner then asked
  to keep it and benchmark before deciding. DECISION PENDING — see the
  NumPy section below. If the decision is "pure Python only", remove in
  Phase 1.
- **H. Synchronous main loop** — `main()` is a blocking `while` loop.
  Pygbag needs an async-compatible loop (`await asyncio.sleep(0)` per
  frame). Plan async conversion in Phase 1C.
- **I. Import-time side effects** — `last_echo_game.py` calls
  `pygame.init()`/`set_mode()` at module level; `procedural_arena.py`
  parses `sys.argv` at module level. Move into `main()` in Phase 1B.
- **J. Duplicated rendering** — `procedural_arena.py` and
  `last_echo_game.py` share drawing code. Candidate shared module in
  Phase 2+ (only if it stays simple).
- **K. Enemies overlap each other** — no separation steering. Future AI
  polish, not a blocker.

## Baseline test suite (recorded before Phase 1, owner rule 2)

Commands:
- `python -m unittest test_last_echo -v` -> 10 tests, 10 passed, 0 failed
  (~0.09 s). Test file: `test_last_echo.py` (standard library unittest,
  no extra dependencies).
- `python mapgen.py` -> 370 maps, all valid + deterministic. PASS
- `python benchmark.py` -> performance numbers (below).

Test names (10):
- MapGenerationTests (unit): test_same_seed_same_layout,
  test_maps_are_connected_and_valid, test_wave_room_formula,
  test_wave_generates_expected_rooms
- CombatTests (integration): test_shooting_damages_enemy,
  test_enemy_attacks_player, test_wave_progression,
  test_player_death_game_over, test_astar_matches_bfs_shortest_path
- StabilityTest (simulation): test_no_entity_inside_walls
  (plus longer ad-hoc random-input simulations run during development)

Coverage honesty:
- `mapgen.py` self-test (370 maps) covers MAP GENERATION only
  (validity, connectivity, determinism, wave room counts).
- `test_last_echo.py` covers GAMEPLAY LOGIC: combat (shooting, damage),
  enemy AI (attacks, A* paths), waves, game over. It does NOT test
  rendering or real FPS.
- Baseline FPS: NOT measurable in the offline audit sandbox (no
  display/pygame). Logic throughput measured instead (benchmark below).
  Render FPS must be measured on the owner's machine (Phase 9 target 60).

## NumPy usage and benchmark (owner rule 1 — decision pending)

Where NumPy is used:
- `mapgen.py`: optional `import numpy as np`; `MapGrid.walkable_mask()`;
  `MapValidator._component_labels_numpy()` (vectorized flood-fill used by
  `_component_labels` when NumPy is installed).
- `requirements.txt`: `numpy>=2.0`.

Benchmark (`python benchmark.py`, pure Python, this sandbox):
- Map generation + validation, 20 seeds: avg 5.8 ms/map, slowest 8.5 ms.
- Wave with 40 enemies: avg 0.36 ms per update frame (~2780 logic
  updates/s).
- With-NumPy numbers CANNOT be produced in the offline sandbox (no
  network to install NumPy). Owner to run on their machine:
  `pip install numpy && python benchmark.py` and compare with the pure
  Python run above. Default stays pure Python unless NumPy shows a clear
  measured benefit. NumPy is NOT removed yet (owner instruction).

## Planned enemy roster (NOT implemented yet — do not lose track)

Owner listed enemy types Stalker, Brute, Ravager, Ranger, Phantom and a
Wave 10 boss. AUDIT FINDING: none of these exist in the code today.
Current code has ONE generic `Enemy` class (`last_echo_game.py`) with
chase + melee attack AI; the boss exists only as room_type "boss" in
`mapgen.py` (no boss enemy AI). So there is no existing AI to preserve.
These are tracked here as PLANNED features. When implemented, each
type's AI should live in `ai/` per the TDD. If the owner has code for
these types elsewhere, it must be provided so it can be kept.

## Decisions log

- 2D isometric, TILE_WIDTH=48 / TILE_HEIGHT=24 — preserved.
- Hybrid procedural maps (modular room growth + corridors) — preserved,
  interface unchanged.
- Python + pygame-ce only; no second language, no engine rewrite.
- Phase plan 0–9 adopted; one phase at a time with owner approval.
- Graphics generated in code (cached Surfaces), no external assets yet.
- Work happens on branch `vibe/phase1-camera-a17804` to keep the stable
  branch unchanged.

## Next phase

Phase 1 steps (one commit each, tests after every step):
- 1A. Extract Camera and Isometric Projection into `camera.py` and
  `iso_projection.py` + regression tests. (DONE — see below.)
- 1B. Move import-time side effects (window creation, sys.argv) into
  main().
- 1C. Convert main loop to async (`async def main`,
  `await asyncio.sleep(0)` per frame, `asyncio.run(main())`).
- 1D. Pygbag report only: what would still fail in a web build.

### Phase 1A — DONE

- New `iso_projection.py`: pure math projection functions
  (`world_to_screen`, `screen_to_map`) + tile/screen constants. No
  Pygame, easy to test.
- New `camera.py`: `Camera` class — position, zoom (clamped), smooth
  follow (lerp), overview enter/exit, zoom-dependent tile sizes as
  properties (single source for the renderer).
- `last_echo_game.py`: module-level zoom globals and `set_zoom` removed;
  draw functions now take a `cam` parameter; `main()` uses `Camera`.
  Gameplay behavior identical.
- New `ProjectionTests` (5 tests): known projection values, world->screen
  ->world roundtrip at 4 zoom levels, zoom clamping, follow snapping,
  overview zoom restore.
- Verification: 15/15 unittest tests pass; render smoke test (all draw
  functions + overview with Camera) passes; `python mapgen.py` 370 maps
  PASS; same seed = same map confirmed.

## Pre-1B test additions and removal audit (owner request)

- RenderSmokeTest added: gameplay + render smoke test saved as a real
  test. Runs 30 logic frames and executes every draw function with a
  Camera, plus overview enter/exit. Uses SDL_VIDEODRIVER=dummy when
  init_display() exists (Phase 1B+) so no window appears; with pygame
  mocked it only checks for crashes, not pixels.
- Camera tests completed: zoom clamping, follow (snap with large dt AND
  gradual lerp with small dt), overview enter/exit restore, and
  screen_to_map(world_to_screen(p)) == p at zoom levels 0.5/1.0/2.6/4.0
  both via iso_projection functions and via Camera methods.
- Removal audit (AST comparison of arena-design-preview vs current
  last_echo_game.py): 19 top-level names were removed from
  last_echo_game.py. ALL were moved, NONE deleted by accident:
  - -> iso_projection.py: TILE_WIDTH, TILE_HEIGHT, HALF_WIDTH,
    HALF_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT (now imported, still
    available as module names), world_to_screen, screen_to_map.
  - -> camera.py / Camera: DEFAULT_ZOOM, MIN_ZOOM, MAX_ZOOM,
    CAMERA_FOLLOW_SPEED, WALL_HEIGHT_TILES, zoom, wall_height,
    ZOOMED_HALF_WIDTH, ZOOMED_HALF_HEIGHT, ZOOMED_TILE_HEIGHT, set_zoom.
- Test count is now 18/18 passing (was 15 after 1A).

## Phase 1B — DONE (import-time side effects moved into main)

- `last_echo_game.py` no longer calls `pygame.init()`, `set_mode()`,
  `Clock()`, font loading or `make_background()` at module level.
  Those globals (`screen`, `clock`, fonts, `background`) start as None
  and are created once by `init_display()`, called from `main()`.
- Importing `last_echo_game.py` now has NO side effects: no window, no
  fonts, no surfaces, no argument parsing (sys.argv parsing was already
  inside main(); `procedural_arena.py` still parses at module level and
  remains a desktop-only preview tool).
- New tests:
  - NoSideEffectsTest.test_import_has_no_side_effects: reloads the module
    with a fresh pygame mock and verifies init()/set_mode() were NOT
    called and screen/background are None at import.
  - MainLoopTest.test_main_runs_with_cli_args: desktop smoke test with
    mocked pygame - main() creates the display, parses
    "--wave 5 12345" (caption verified) and exits cleanly on QUIT.
- RenderSmokeTest now calls init_display() with SDL_VIDEODRIVER=dummy
  when available, so tests do not open a visible window.
- Verification: 20/20 unittest tests pass; render smoke test passes;
  mapgen self-test 370 maps PASS; same seed = same map confirmed.
  Desktop `python last_echo_game.py` and CLI options unchanged.

## Phase 1C — DONE (async main loop)

- `main()` is now `async def main()`; each frame ends with
  `await asyncio.sleep(0)` to yield to the event loop (web-friendly).
- Entry point is `asyncio.run(main())` under `if __name__ == "__main__"`.
- Desktop behavior unchanged: init_display(), CLI parsing, 60 FPS
  clock.tick throttling, camera, rendering all identical.
- MainLoopTest updated: asserts main is a coroutine function and runs it
  with asyncio.run() using mocked pygame (3 frames then QUIT).
- Note: 1B (import-time side effects into main) was already completed in
  the previous step; this step was the remaining async-loop item.
- Verification: 20/20 tests pass; render smoke PASS; 370 map checks PASS;
  same seed = same map.

## Phase 1D — Pygbag web-build report (report only, no big changes)

What is already web-friendly:
- Game logic uses only Python stdlib; NumPy import is guarded with a
  pure-Python fallback, so a web build without NumPy still works.
- No threads, no file-system access in game logic, no external assets.
- Main loop is async with `await asyncio.sleep(0)` each frame (1C).
- Importing the module has no side effects (1B).

What would still fail or need verification in a web build:
1. Entry point: `asyncio.run(main())` is the desktop pattern. Pygbag may
   require exporting the coroutine or using its own runner - MUST be
   verified against the Pygbag version; may need a small entry change.
2. NumPy: web builds usually do not bundle NumPy. The guarded import
   falls back to pure Python (works), but web requirements must exclude
   numpy. Keep/remove decision still pending (benchmark on desktop).
3. CLI args: `sys.argv` is not meaningful in a browser, so `--wave`/seed
   options will not work there. Desktop unchanged; an in-game menu for
   seed/wave is needed later for web play.
4. Canvas and mouse: fixed 1280x800 window. Browser canvas scaling and
   mouse-coordinate mapping must be verified because aiming uses
   screen_to_map with screen pixels.
5. Input differences: mouse-wheel zoom (MOUSEWHEEL) and keyboard focus
   can behave differently in a browser; must be tested in the browser.
6. Frame pacing: `clock.tick(60)` is a desktop throttle. In a browser,
   requestAnimationFrame drives frames, so tick may not cap FPS as
   expected; sleep(0) yields but does not limit FPS. Verify.
7. Save data: current game logic does no file I/O (good). Legacy save /
   leaderboard features are NOT ported; browser saves would need a
   JS-bridge/localStorage approach later - out of scope now.
8. Vercel deployment: static hosting of the Pygbag build output; the
   build/export step is not set up yet.
9. Desktop-only test helpers (SDL_VIDEODRIVER=dummy) are irrelevant to
   the web build.

## G0 legacy-port decisions (approved, to execute after Phase 1)

Full addendum also added to docs/LEGACY_SPEC.md. Summary:
1. PX_PER_TILE=48 in ONE constants file (created during the port).
   Enemy speeds as ratios of player speed; distances/ranges in tiles.
   Feel check after Stalker port (screen-vertical slower in 2:1 iso;
   player speed may be raised after playtest).
2. Clearance is RADIUS-based: lane >= 2*radius + small margin per enemy
   class. Boss r=30 px = 0.63 tile needs about 2 cells. Validate AFTER
   rasterizing obstacles (replaces the flat "3 tiles" rule).
3. Corridor width configurable, default 2 cells for all main routes
   (templates+validation phase). Map tests updated deliberately with an
   explanation for every changed test.
4. Combat 'arena' rooms may grow to about 18x10 tiles for native
   templates. Seed determinism and the 370 map checks must still pass.
5. HP source of truth: current ENEMY_DEFS in legacy/old_main.py. The
   100/70/90/300 changelog was the earlier balance reverted by Entry 48
   (wave 1 unwinnable). Port hp_mult(wave), speed_mult(wave), then the
   0.75 speed cap.
6. Echo (THE ECHO, hp 420) included, ported LAST after the Architect;
   added to docs/LEGACY_SPEC.md.
7. Waves 10/20: boss arena (template 5) with the Architect plus adds from
   the remaining budget (wave 10: budget 20 - boss cost 14). Reactor
   covers waves 6-9. Echo boss on waves 5/15/25 per build_wave.
8. Port order: templates+validation (logical grid only, debug colored
   blocks fine) -> unified render queue + props -> collision/raycast ->
   flow-field navigation -> Stalker AI -> other enemies one by one ->
   waves -> boss -> Echo. One commit per step with a 5-line summary.
   Dependency: unified render queue (Phase 2) must come before/with props.
9. legacy/md kept as docs/LEGACY_SPEC.md on this branch; original remains
   on legacy-archive. legacy/old_main.py stays the reference there.

## Legacy port step: map templates + validation (logical grid only)

Branch: vibe/legacy-templates-a17804 (based on the Phase 1 tip ff22138;
rebase onto arena-design-preview after PR #1 is merged).

### New files
- constants.py: PX_PER_TILE=48 (one place for legacy px->tile conversion)
  and CLEARANCE_MARGIN=0.2 for the lane rule.
- templates.py: all 5 legacy templates as room FRACTIONS
  fx=(x-50)/860, fy=(y-112)/492, fw=w/860, fh=h/492. Legacy pillars are
  center+radius, converted to bounding-square fractions. Destructibles
  labelled barrel (authored width <=24) vs crate. template_for_wave():
  1-5 foundry, 6-9 reactor, 11-15 depot, 16+ killbox; waves 10/20 stamp
  ONLY the boss room with the boss template; non-combat rooms never stamped.
- grid_flags.py: CellFlags + OBSTACLE_FLAGS (wall/pillar block
  move+shots+sight; cover blocks move+shots NOT sight; destructibles block
  until destroyed hp30 crate / hp12 explosive barrel; hazard walkable),
  lane_for_radius() = ceil(2*radius+PX margin), can_move() lane-band flood
  fill, standable_cells(), validate_clearance(), orientation mirroring,
  stamp_template() with keepouts + MAX_OBSTACLES=18, flags_signature().

### mapgen.py changes
- GeneratorConfig: corridor_width=2 (default), wave=1, stamp_templates,
  grow_combat_rooms, combat_room_width_max=18, combat_room_height_max=10.
  Each template also declares min_room_width=18 and min_room_height=10.
- MapGrid keeps a separate flags layer + blocked set + is_traversable().
  is_walkable() (cell types) is UNCHANGED, so gameplay collision/pathfinding
  is untouched in this step; flags are used by validation now and by the
  later collision/raycast step.
- Corridors rasterize `corridor_width` cells (perpendicular side, both
  directions at turns). Width 1 reproduces the old behaviour.
- Arena/boss rooms use the template's native 18x10 minimum while network
  modules are created, BEFORE rasterizing rooms and routing corridors.
  Room types are assigned after network growth, so every module uses the
  native footprint when templates are active; this guarantees the minimum
  even if a large module later becomes the spawn room. Corridors remain at
  least 2 cells wide. Impossible growth rejects the attempt; validation is
  not weakened.
- Two RNG streams per attempt: layout rng (attempt seed) and visual rng
  (attempt seed + 1001) for template orientation order. Same seed = same
  cells AND same flags.
- Per combat room: try 4 orientations, keep first that passes clearance
  validation; otherwise fall back to an EMPTY room and log the reason.
  Final strict clearance failure discards the whole attempt (retry with
  derived seed), then RuntimeError after max attempts.

### Validation interpretation (deliberate)
Strict "every traversable cell reachable at lane 2" is impossible with the
legacy templates: they contain 1-cell gaps between a pillar and cover that
a large enemy cannot occupy at any room size. So "walkable" is evaluated
PER RADIUS CLASS: small class must reach EVERY traversable cell; the large
class must reach every cell it can actually stand in (cells in too-narrow
gaps are not walkable for that class). Room centres, spawn and corridors
are always standable and must be reachable at both classes.

### Renderer (last_echo_game.py)
- F1 debug mode paints logical flags as colored isometric blocks
  (draw_block): wall/pillar full height, cover low (0.35), crate/barrel
  (0.7); hazards are a flat orange floor tint. Blocks are depth-sorted
  with walls around the player. Non-debug rendering is unchanged.
- RenderMap floors now carry the flag kind; a blocks list feeds debug draw.
- Game passes wave into GeneratorConfig so templates match the starting
  wave (map is generated once; per-wave regeneration is future work).

### Tests (deliberate updates to the old checks)
- `python3 -m unittest test_last_echo -v`: 27 tests PASS (was 20).
  New TemplateTests: fraction conversion vs legacy coords, kind flags,
  wave->template mapping, clearance+keepouts over 5 waves x 3 seeds,
  every template stamps in sample seeds, corridor width supports the
  large lane at turns, same seed = same flags.
- RenderSmokeTest updated for the new floors tuple (kind) and draw_block.
- MapGenerationTests determinism now also compares flags_signature.
- `python3 mapgen.py` self-test: 395 maps PASS (370 original + 25 new
  template-coverage maps). _check_generated now ALSO runs clearance
  validation; determinism ALSO compares flags. No old expectation was
  deleted or relaxed; corridor width 2 and room growth changed layouts,
  but all original validity/determinism/wave-count checks still pass.
- ASCII dumps: `python3 mapgen.py --dump-templates` (one seed per template,
  cropped stamped room). Legend: # wall O pillar = cover C crate B barrel
  ~ hazard . corridor P spawn D door.

### Performance / known notes
- benchmark.py: map generation+validation avg 55 ms/map (was 5.8 ms before
  templates) due to clearance flood fills; still under the 1 s target but
  an optimization target for Phase 9 (cache standable cells / NumPy
  flood fill). Wave update with 40 enemies: 0.28 ms/frame.
- Gameplay is NOT yet flag-aware (collision/raycast is the next port
  step): enemy spawn point selection can still pick a flagged cell, and
  enemies may overlap debug blocks until then.
- Legacy small-room fallback remains available when `grow_combat_rooms=False`
  for drop-log testing. Normal template maps use native sizing and do not
  silently stamp undersized rooms.

### 5-line summary for the teacher
1. We added the old game's five hand-made arena layouts as data, stored as
   fractions so one layout scales to any room size.
2. Each obstacle writes logical flags (what it blocks) into a separate
   layer; floor/corridor cell types and gameplay are untouched.
3. Corridors are now 2 cells wide and combat rooms can grow to 18x10.
4. After stamping, a flood fill proves every cell each enemy size can use
   is still reachable; bad stamps are retried mirrored/rotated, then the
   room is left empty with a logged reason.
5. Same seed always gives the same layout and the same obstacles; F1 in
   the game draws the obstacles as colored isometric blocks.

## Templates follow-up fix: region proof, drop auditing and dev inspection

### Large-class region and spawn gates
- `grid_flags.large_region_components()` and `validate_large_region()` now
  prove that ALL large-class standable cells form ONE connected component.
  Required cells are the player spawn, required room centers, room doors,
  corridor endpoints/mouths, and validated enemy spawn gates.
- Gate candidates are room-rim cells, matching legacy `compute_gates()`.
  Candidates are filtered AFTER stamping against the large-class reachable
  region; `spawn_gates` contains only valid gates. Every room with candidates
  must retain at least one valid gate. This avoids requiring one rigid edge
  midpoint to survive every template. No enemy spawning behaviour changed.
- Per-room retries validate the large class and gate coverage. Final map
  generation validates BOTH radius classes and the single-region proof.
- Determinism checks now include cells, flags, validated gates and accepted
  stamp modes.

### Defining obstacles and drop auditing
- `templates.py` marks defining obstacles with `"defining": True`:
  Foundry central walls 0/1; Reactor side walls + divider 0/1/2; Depot long
  walls 0/1/2; Kill Box funnel walls 0/1/2/3; Architect Gate covers 0-3 and
  pillars 4/5.
- `stamp_template()` records every rejection with template, room, orientation,
  keepout mode, obstacle index/kind, defining flag, cells and reason:
  `keepout`, `overlap`, `empty_raster`, `obstacle_cap`, `validation_pruned`,
  or `validation_failed`. Validation failures log every removed obstacle,
  not just a summary.
- A defining obstacle dropped during stamping rejects that orientation.
  Non-defining obstacles may be pruned only when they reduce the bounded
  clearance/gate error score; defining obstacles are never pruned. Exact
  keepouts are tried before expanded 3x3 door landings. Accepted stamp modes
  are recorded in `accepted_stamps` for audit tests.

### Thin obstacle rasterization (requested explanation)
- Fractional edges are rounded independently to logical cell boundaries.
  If the resulting width or height is less than one cell, the end edge is
  advanced so the obstacle occupies at least one whole cell, then clamped to
  the room. Therefore a 16 px cover (`fh=16/492`) and 20-26 px walls can
  become a full cell even when their fractional size is below one cell.
- This is conservative: a thin obstacle can narrow a lane by a whole cell
  and create a one-cell gap. Large-class validation treats such a gap as not
  standable for brute/boss; it is not silently treated as a wide lane.
- `obstacle_cells()` documents this rule and a regression test verifies the
  minimum one-cell rasterization and cache invalidation.

### Performance and frame path
- Flood-fill caches are invalidated by `MapGrid.flags_version`; traversable,
  reachable and standable sets use cached set membership. Per-room retries
  use the large class only; final generation checks both classes.
- `load_game_with_intro()` paints a loading/intro frame and cooperatively
  yields between generation steps. Initial load, F9 reload, T template
  cycling and retry all use this path. No threads are introduced.
- `MapGenerator.iter_generation()` is the shared synchronous/asynchronous
  path. Network placement yields every 16 attempts and pruning yields after
  each trial. The main loop prepares the next wave during `wave_break`, one
  job step per frame, and holds the intro if more time is needed.
- Latest `python3 benchmark.py`: NumPy inactive; synchronous map generation
  + validation avg 34.5 ms/map, slowest 75.7 ms (20 default seeds); a wave
  with 40 enemies averages 0.51 ms per update frame. The synchronous number
  is not a frame-time claim: async loading uses the bounded steps below.
- Render data is rebuilt when an adopted next-wave generator becomes active;
  `RenderMap` retains its generator identity so the renderer cannot keep the
  old map. Construction measured at most 36.69 ms over 50 seeds at waves
  13/17/25/40 (separate from browser rendering).
- Cooperative generation-step study (100 seeds at waves 13/17/25/40):
  worst observed step 18.87 ms, with 0 steps over 50 ms and 0 generation
  failures. A separate headless gameplay-plus-generation transition study
  (20 seeds per wave) had a worst logic frame of 14.75 ms. Rendering and
  Pygbag/browser execution were NOT run here; the user will measure those.

### Dev controls and inspection
- CLI: `--seed N`, `--wave N`, and `--template foundry|reactor|depot|killbox|boss`.
  The existing positional seed form remains supported.
- In game: F9 reloads the CURRENT seed, CURRENT wave and CURRENT template
  override through the cooperative loading path; identical inputs reproduce
  the same map. T cycles Foundry (wave 3) -> Reactor (wave 7) -> Depot
  (wave 13) -> Kill Box (wave 17) -> Architect Gate (wave 10) -> Foundry,
  keeping the current seed and changing the representative wave/override.
  With no active override, T starts at Foundry. F1 toggles the logical
  obstacle-block overlay. The HUD shows the active dev template.
- `python3 mapgen.py --dump-templates --drop-log` prints FULL uncropped ASCII
  maps for all five templates and JSON obstacle-drop records. The full report
  is also delivered as `docs/template-inspection.txt`.
- Verification: 37 unit tests pass, including the scripted F9/T main-loop
  smoke test; the full mapgen self-test passes 395 maps.

### Overview investigation and fix
- `main` does not contain `last_echo_game.py`; the appropriate comparison is
  pre-Phase-1 `b8b035b`. Its overview math is identical to the extracted
  `Camera.enter_overview()`, so this is NOT a Phase 1A regression.
- The pre-existing issue was fitting the entire 96x72 grid instead of the
  generated content, leaving empty space and off-center visible rooms.
  `Camera.enter_overview()` now accepts optional content cells; `RenderMap`
  supplies non-EMPTY cells. A regression test centers content in a corner of
  a much larger grid and checks screen bounds.

### Spawn note (no behaviour change)
- Wave-1 `find_spawn_point()` still chooses random non-start room cells with
  Manhattan distance >=8; it can spawn almost touching the player. For the
  spawn step, use validated edge gates with Euclidean distance >=260 px
  (260/48 = 5.42 tiles), no hazard, outside the player's fire lane, and
  nav-reachable, matching the legacy rule. This was intentionally NOT changed
  in this fix.

### Depth note for the unified render queue
- Current wall passes are split only at `player_depth`, while actors are
  sorted separately. Draw-order violations reproduce at the ordering level:
  e.g. seed 42 has a front-pass wall behind an actor (actor depth 96, wall
  depth 92), and seed 202 has a back-pass wall in front of an actor (actor
  depth 94, wall depth 69). Counts include non-overlapping candidates, so
  pixel occlusion was not visually verified. The unified render queue must
  sort walls, debug blocks and actors together by foot depth; tall-wall
  occlusion/splitting remains for that step.

### 500-seed fallback report
Metric: eligible combat-room stamping attempts, not percent of seeds.
`maps_with_fallback` and `maps_without_any_stamp` are reported separately.
All 500-seed cases had zero generation failures.

| Template | Attempts | Fallbacks | Rate | Maps with fallback | Maps without any stamp |
| --- | ---: | ---: | ---: | ---: | ---: |
| Foundry (wave 3) | 500 | 44 | 8.80% | 44/500 | 44 |
| Reactor (wave 7) | 983 | 20 | 2.03% | 19/500 | 2 |
| Depot (wave 13) | 1765 | 6 | 0.34% | 6/500 | 0 |
| Kill Box (wave 17) | 1982 | 337 | 17.00% | 249/500 | 2 |
| Architect Gate (wave 10) | 500 | 6 | 1.20% | 6/500 | 6 |

- Foundry fallbacks are mostly short rooms (18x7, 18x6, 8x10, 17x7).
- Reactor fallbacks are mostly 6-8 cell-high/small rooms.
- All six Depot fallbacks in this run were 11x6 rooms.
- Kill Box is the remaining high-rate outlier: 8x10, 9x10, 18x9, 17x9 and
  other sub-native rooms. High-wave room counts leave too little space to
  grow every combat room to the native ~18x10 size while preserving all four
  defining funnel walls and large-class connectivity. This needs a room-size
  or high-wave layout decision, not a weaker validation rule.
- Architect Gate fallbacks are small 9x7/8x6/9x6 rooms.

The full uncropped maps and JSON drop logs are in
`docs/template-inspection.txt` (generated with
`python3 mapgen.py --dump-templates --drop-log`).

## Native-size and cooperative-generation follow-up

### Room minimums and Foundry cause
- Every template now declares `min_room_width=18` and `min_room_height=10`.
  Native sizing is applied while network modules are created because room
  types are assigned afterward. `_grow_combat_rooms()` verifies the minimum
  before corridor routing and rejects an impossible attempt; it never drops
  validation or corridor width rules to make a map fit.
- The old Foundry 8.8% came from undersized combat rooms and unsuccessful
  stamping, not from a reason to weaken clearance checks. With native
  sizing, the representative 500-seed study has zero fallbacks and zero
  Foundry maps without a stamp.
- Early-wave audit over 500 seeds per wave: waves 2, 3, 4 and 5 have zero
  fallback and zero maps without a stamp. Wave 1 is a structural exception:
  `rooms_for_wave(1)=1`, the only room is the start room, and the approved
  rule stamps only arena/boss rooms. Thus wave 1 has no eligible stamp target
  (500/500 without a stamp); no start-room stamping exception was added.

### New 500-seed fallback study (supersedes the table above)
Metric is eligible combat-room attempts. All five cases had zero generation
failures.

| Template | Attempts | Fallbacks | Rate | Maps with fallback | Maps without any stamp |
| --- | ---: | ---: | ---: | ---: | ---: |
| Foundry (wave 3) | 500 | 0 | 0.00% | 0/500 | 0 |
| Reactor (wave 7) | 993 | 0 | 0.00% | 0/500 | 0 |
| Depot (wave 13) | 1745 | 0 | 0.00% | 0/500 | 0 |
| Kill Box (wave 17) | 2027 | 0 | 0.00% | 0/500 | 0 |
| Architect Gate (wave 10) | 500 | 0 | 0.00% | 0/500 | 0 |

### Cooperative next-wave preparation
- `iter_generation()` preserves the synchronous `generate()` API and yields
  at explicit phase, network-attempt, stamp-attempt and pruning-trial
  boundaries. The same seed produces the same cells and flags in both modes.
- During the wave-clear intro, `MapGenerationJob` advances one step per
  frame. The next layout seed is `seed + next_wave * 7919`; the intro holds
  at 0.05 s if preparation is not finished. A prepared map is adopted at the
  transition while player health and score are preserved. If preparation
  fails, the game keeps the existing playable map instead of crashing.
- Initial loading, F9, T and retry use the same cooperative iterator. The
  next-wave job uses no threads and no new dependencies.
- Measured worst cooperative generation step: 18.87 ms over 100 seeds at
  waves 13/17/25/40; no step exceeded 50 ms. The separate headless
  gameplay-plus-generation transition study measured a worst logic frame of
  14.75 ms over 20 seeds per wave. Browser rendering/Pygbag remains to be
  measured by the user.
- The old drop-log test now deliberately uses `grow_combat_rooms=False` to
  exercise legacy small-room failures; normal native-size maps no longer
  produce that fallback. New tests cover native minimums, iterator equality
  and next-wave adoption.

## V0 unified render queue

- `render_queue.py` defines `RenderItem` and the layer priorities actor < prop
  < wall. Items sort by foot depth, layer, then a stable sequence number.
- `build_render_queue()` combines existing walls, F1 obstacle props, enemies
  and the player. Actor and static-object foot anchors use the same projected
  tile-center position; no gameplay coordinates or collision rules changed.
- The main loop now draws that single queue instead of separate behind-player
  and front-player wall/prop passes. Projectiles and effects remain a separate
  effects pass after world objects.
- Props remain F1/debug-only in this commit. Normal prop visibility must wait
  for the collision/raycast work so visible obstacles and gameplay flags do
  not disagree; final sprite art is also a later step.
- `RenderSmokeTest` now exercises the queue and its draw dispatcher. A focused
  regression proves an enemy/wall/player sequence follows depth rather than
  being split around the player. The suite has 40 passing tests, and
  `python3 mapgen.py` still passes all 395 maps.

## Sword melee combat

- Left click no longer fires an energy projectile. `Game.melee_attack()`
  swings the sword: every enemy inside MELEE_REACH, inside the MELEE_ARC
  cone around the aim direction, and with a clear line of sight takes the
  player's damage once per swing. Killed enemies keep the existing score,
  reward drop and explosion handling.
- Swing rhythm lives in `last_echo/constants.py` (SWING_COOLDOWN 0.45 s,
  SWING_DURATION 0.25 s, MELEE_REACH 0.95, MELEE_ARC 1.05 rad) so balance
  can be retuned without editing any system.
- The Huntress now plays her native attack sheets. `character_sprites.py`
  registers "10 - attack 1.png" and "11 - attack 3.png"; a swing
  alternates between the two, faces the aim direction and reuses the same
  action-frame alignment as the other action poses.
- Projectile code (Projectile, update_projectiles, draw_projectile) is
  removed. `game.projectiles` no longer exists and the tests were updated.
- New `tests/test_sword.py` covers front-arc damage, enemies behind the
  swing being ignored, the swing cooldown, the animation state and the
  registered sheets. `CombatTests.test_shooting_damages_enemy` became
  `test_sword_damages_enemy`.
- How to test: run the game and click near an enemy. The swing animation
  plays, enemies in front of the player take damage, enemies behind stay
  untouched. `python -m unittest discover` must stay green.
