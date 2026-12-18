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
| `requirements.txt` | 2 | pygame-ce==2.5.8, numpy>=2.0 | Needs edit (remove numpy) |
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
- `world_to_screen` / `screen_to_map` — isometric projection (KEEP)
- `set_zoom` — dynamic zoom (module-level mutable zoom state)
- `draw_floor/wall/player/enemy/projectile/effect`, `draw_hud`
- `RenderMap` — precomputed unscaled floor/wall lists
- `parse_args` — seed and `--wave` CLI args
- `main()` — synchronous event loop (camera inline, see risks)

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
- **G. NumPy violates constraints** — `mapgen.py` has optional NumPy
  import, `walkable_mask`, `_component_labels_numpy`;
  `requirements.txt` lists numpy. Owner's latest hard constraints FORBID
  NumPy (this contradicts the earlier request to add it — latest
  instruction wins). REMOVE in Phase 1; pure-Python fallback is the only
  path and is fully tested.
- **H. Synchronous main loop** — `main()` is a blocking `while` loop.
  Pygbag needs an async-compatible loop (`await asyncio.sleep(0)` per
  frame). Plan async wrapper in Phase 1.
- **I. Import-time side effects** — `last_echo_game.py` calls
  `pygame.init()`/`set_mode()` at module level; `procedural_arena.py`
  parses `sys.argv` at module level. Move into `main()` in Phase 1 so
  logic stays cleanly importable and web-safe.
- **J. Duplicated rendering** — `procedural_arena.py` and
  `last_echo_game.py` share drawing code. Candidate shared module in
  Phase 2+ (only if it stays simple).
- **K. Enemies overlap each other** — no separation steering. Future AI
  polish, not a blocker.

### Baseline test results (Phase 0)

- `python mapgen.py` -> 370 maps generated+validated, deterministic. PASS
  (pure-Python path; NumPy path could not run in the audit sandbox —
  moot once NumPy is removed per constraint G).
- Combat logic tests: shooting damage, enemy attacks, wave progression,
  game over, A* == BFS shortest path length. PASS
- Random-input stability simulations: no projectile/enemy inside walls.
  PASS (does not cover bug A when A* fails — see known bug A).

### Decisions log

- 2D isometric, TILE_WIDTH=48 / TILE_HEIGHT=24 — preserved.
- Hybrid procedural maps (modular room growth + corridors) — preserved,
  interface unchanged.
- Python + pygame-ce only; no second language, no engine rewrite.
- Phase plan 0–9 adopted; one phase at a time with owner approval.
- Graphics generated in code (cached Surfaces), no external assets yet.

### Next phase

Phase 1 — Extract Camera and Projection into modules, remove NumPy (G),
move import-time Pygame setup into main() (I), add async-compatible loop
skeleton (H). Behavior unchanged. Awaiting owner approval.
