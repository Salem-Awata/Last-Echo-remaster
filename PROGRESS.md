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
