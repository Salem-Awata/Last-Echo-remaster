# LAST ECHO — Mood & Visual Schematic

Complete reference for the visual atmosphere, color palette, lighting, isometric geometry, UI layout, and sprite/tileset direction of **LAST ECHO**, compiled directly from the codebase and `assets/` directory.

---

## 1. Visual Theme & Atmosphere

**Core Identity:** *Orbital Archive / Moonlit Arena* — a dark cosmic void behind elevated isometric stone/metal platforms, lit by cool cyan telemetry, warm gold player beacons, and gothic-fantasy character/structure sprites (Moon Collection: Mage, Castle, Tower) alongside Knight and Critter packs.

**Emotional Contrast:**
- **Environment:** Cold, deep-space slate & steel blues (`#080F1D`–`#476074`) with quiet starfields and low-contrast architectural lines.
- **Signals & Threats:** High-saturation cyan (`#47DDF2`) for doorways, slash hitbox debugging, and UI focus; warm gold (`#FFCC5B`) for player beacons, dev notices, and wave-clear alerts; crimson (`#BE3C3C` / `#FF5A5A`) for enemies, boss rooms, and game-over states.

---

## 2. Color Palette Schematic

### 2.1 Backdrop & Ambient Space Lighting
Defined in `make_background()` (`last_echo_game.py` & `arena_design_preview.py`):

| Element | RGB | Hex | Notes |
|---|---|---|---|
| Space Gradient Top (`y = 0`) | `(8, 15, 29)` | `#080F1D` | Vertical gradient down the screen |
| Space Gradient Bottom (`y = 800`) | `(14, 27, 41)` | `#0E1B29` | `shade = y * 12 // 800` |
| Soft Nebula Light (Left, `(240, 280)`, `r=260`) | `(99, 73, 158)` | `#63499E` | Violet ambient glow (`SRCALPHA`) |
| Soft Nebula Light (Right, `(1040, 330)`, `r=290`) | `(33, 143, 166)` | `#218FA6` | Teal ambient glow (`SRCALPHA`) |
| Starfield (150 stars, `Random(7)`) | `(27..62, 55..124, 75..144)` | `#1B374B`–`#3E7C90` | 1 px stars across `y = 110..690` |
| Orbital Rings *(preview only)* | `(24, 44, 63)` / `(19, 36, 54)` | `#182C3F` / `#132436` | Subtle background ellipses |

### 2.2 Architecture, Walls & Floor Fallback Colors
Defined in `last_echo_game.py` and `arena_design_preview.py`:

| Element | RGB | Hex | Usage |
|---|---|---|---|
| Wall Top | `(71, 96, 116)` | `#476074` | Raised isometric block cap |
| Wall Top Outline | `(94, 125, 143)` | `#5E7D8F` | Crisp 1 px cap border |
| Wall Left Face | `(34, 52, 70)` | `#223446` | Shadowed left side |
| Wall Right Face | `(48, 72, 90)` | `#30485A` | Lit right side |
| Tile Grid Line | `(46, 79, 98)` | `#2E4F62` | Diamond edge outline |
| Machined Panel Inset | `(40, 72, 90)` | `#28485A` | Inner panel bevel line |
| Corridor Floor | `(52, 78, 100)` | `#344E64` | Connecting hallways |
| Doorway Base | `(19, 91, 117)` | `#135B75` | Inset doorway fill |
| Doorway Pulse Border | `(45, 154..182, 183..211)` | `#2D9AB7`–`#2DB6D3` | Animated sine pulse |

### 2.3 Room Type Mood Colors (`ROOM_TYPE_COLORS` in `last_echo_game.py`)

| Room Type | RGB | Hex | Role |
|---|---|---|---|
| `start` | `(56, 88, 44)` | `#38582C` | Safe spawn room (peripheral module) |
| `boss` | `(92, 36, 36)` | `#5C2424` | Farthest room / Architect's Gate |
| `treasure` | `(84, 68, 32)` | `#544420` | Reward / resource area |
| `arena` | `(26, 50, 68)` | `#1A3244` | Standard combat room |
| `hub` | `(30, 58, 74)` | `#1E3A4A` | Multi-branch connector |
| `lab` | `(44, 42, 66)` | `#2C2A42` | Special / archive room |

### 2.4 Gameplay, Accents & HUD Colors

| Element | RGB | Hex | Usage |
|---|---|---|---|
| Primary Accent (`cyan`) | `(71, 221, 242)` | `#47DDF2` | HUD info, player fallback, wave prompt |
| Secondary Accent (`gold`) | `(255, 204, 91)` | `#FFCC5B` | Wave cleared banner, dev info, explorer suit |
| Slash Hitbox / Active Damage | `(80, 220, 255)` / `(255, 190, 60)` | `#50DCFF` / `#FFBE3C` | F1 melee cone and active hit frames |
| Enemy Body / Hit Flash | `(190, 60, 60)` / `(255, 90, 90)` | `#BE3C3C` / `#FF5A5A` | Fallback enemy & damage flash |
| HUD Panel Fill / Border | `(13, 30, 46)` / `(39, 75, 94)` | `#0D1E2E` / `#274B5E` | Rounded cards (`border_radius=6..8`) |
| Title Text (`LAST ECHO` / `WAVE N`) | `(213, 242, 248)` | `#D5F2F8` | Primary headings |
| Secondary HUD Text | `(150, 180, 195)` | `#96B4C3` | Seed & motto (`SURVIVE. REPLAY. PREVAIL.`) |
| Controls Bar Text | `(193, 218, 228)` | `#C1DAE4` | Bottom control strip |
| HP Bar (>50% / >25% / <=25%) | `(80, 200, 120)` / `(220, 170, 60)` / `(220, 70, 70)` | `#50C878` / `#DCAA3C` / `#DC4646` | Health bar fill (`(40, 20, 25)` track) |
| Game Over Overlay | `(10, 5, 10, 180)` + `(255, 90, 90)` | `#0A050A` + `#FF5A5A` | Translucent dim + title |

### 2.5 F1 Debug Overlay Palette (`DEBUG_BLOCK_COLORS`)

| Obstacle Flag | Height Factor | RGB | Hex |
|---|---|---|---|
| `wall` | `1.0` | `(120, 130, 150)` | `#788296` |
| `pillar` | `1.0` | `(160, 120, 200)` | `#A078C8` |
| `cover` | `0.35` | `(80, 150, 170)` | `#5096AA` |
| `destructible_crate` | `0.7` | `(180, 130, 70)` | `#B48246` |
| `destructible_barrel` | `0.7` | `(210, 80, 60)` | `#D2503C` |
| `hazard` (floor) | — | `(170, 100, 40)` | `#AA6428` |

---

## 3. Isometric Geometry, Camera & Render Pipeline

Defined in `iso_projection.py`, `camera.py`, `constants.py`, and `render_queue.py`:

- **Window:** `1280 × 800` px (`SCREEN_WIDTH`, `SCREEN_HEIGHT`)
- **2:1 Isometric Tile Ratio:** `TILE_WIDTH = 48`, `TILE_HEIGHT = 24` (`HALF_WIDTH = 24`, `HALF_HEIGHT = 12`)
- **Unit Scale:** `PX_PER_TILE = 48` (`CLEARANCE_MARGIN = 0.2`)
- **Wall Extrusion:** `WALL_HEIGHT_TILES = 18` px (unscaled)
- **Camera (`Camera`):**
  - `DEFAULT_ZOOM = 2.6` (`3.2` in `arena_design_preview.py`), range `0.15` – `5.0`
  - Smooth follow lerp: `CAMERA_FOLLOW_SPEED = 8.0`
  - Overview mode (`M` key): fits non-`EMPTY` content cells into `95%` width × `82%` height
- **Floor Caching (`RenderMap.draw_cached_floor`):** Pre-renders floors onto a `160` px padded `Surface` (`colorkey = (1, 2, 3)`), rebuilding only on zoom/debug change or >`112` px camera shift.
- **Unified Depth-Sorted Queue (`render_queue.py`):**
  - Sorts by `(depth, layer, sequence)` where `depth = world_x + world_y`
  - Layer tie-breaker: `ACTOR_LAYER = 0`, `PROP_LAYER = 1`, `WALL_LAYER = 2`
  - Foot anchor for actors: `(screen_x, screen_y + zoomed_half_height)`

---

## 4. HUD & Typography Layout

All fonts use `pygame.font.Font(None, size)` in `last_echo_game.py`:
- `big_font` (`64` px): `WAVE {n}`, `LOADING LAST ECHO`, `GAME OVER`
- `title_font` (`44` px): `LAST ECHO` (preview HUD)
- `font` (`28` px): Game-over stats & retry hint
- `small_font` (`20` px): HP label, wave/score/enemies, seed, motto, controls strip, wave-break countdown

**Screen Zones (`1280 × 800`):**
1. **Top-Left Status Card `(22, 20, 300, 156)`:** HP bar, wave/score/enemy count, seed, motto (`SURVIVE. REPLAY. PREVAIL.`), optional dev template line.
2. **Top-Center Banner `(SCREEN_WIDTH // 2, 24)`:** `WAVE {n}` + countdown banner at `y = 100`.
3. **Top-Right Crest `(SCREEN_WIDTH - 100, 18)`:** Moon Collection castle crest (`castle_crest()`).
4. **Bottom-Left Controls Strip:** `WASD MOVE   LMB SLASH   SPACE / RMB DASH   M MAP   F1 HITBOXES   ESC PAUSE`.

---

## 5. Sprite & Tileset Asset Inventory (`assets/`)

| Asset Pack | Path | Key Files / Size | Wired Module | Visual Role |
|---|---|---|---|---|
| **Blind Hunter** | `assets/shadow_series/SHADOW Series - The Blind Huntress/Sprite Sheet/` | 15 animation sheets, `240×128` cells | `character_sprites.py` (`draw_hunter`) | Only playable character, mirrored for isometric-facing directions |
| **Mage** | `assets/mage/` | `Mage-Sheet.png` (`192×1152`), `Mage.aseprite` | `moon_visuals.py` (`draw_mage`) | Archived visual asset, not used as the player |
| **Tower** | `assets/tower/` | `Tower-Sheet.png` (`512×384`), `Tower.aseprite` | `moon_visuals.py` (`draw_tower`) | Room `pillar` obstacle (`64×96` cell) |
| **Castle** | `assets/castle/` | `castle-Sheet.png` (`2560×416`), `castle.aseprite` | `moon_visuals.py` (`castle_crest`) | Top-right HUD emblem (`256×416` frame scaled to `64` px wide) |
| **Knight** | `assets/knight/Spritesheets/With shadows/` | 29 sheets (`1920×1024`, `15×8` @ `128×128`) | `knight_sprites.py` | Preserved art module, not used in the player render path |
| **Critters** | `assets/critters/` | `badger/`, `boar/`, `stag/`, `wolf/` + `.aseprite` | `asset_visuals.py` (`draw_critter`) | Directional (`NE`/`NW`/`SE`/`SW`) enemy sprites |
| **New Tiles** | `assets/new_tiles/` & `assets/tileset.png` | `tileset.png` (`320×320`, `32×32` cells) | `asset_visuals.py` (`draw_terrain`, `draw_wall_tile`) | Diamond-masked stone/grass floors & isometric wall blocks |
| **Isometric Tileset** | `assets/tileset/` | `spritesheet.png` (`352×352`) + 115 PNGs (`32×32`) | Available in `assets/` | Additional tile variants |

---

## 6. Architectural & Room Templates (`templates.py` & `legacy/md`)

Combat rooms stamp deterministic, clearance-validated layouts (using an independent visual/template RNG so layout seeds stay stable):

1. **Foundry Approach** *(waves 1–5)* — Central lane between two walls, side pillars, bottom chokes, hazard + crates + barrels.
2. **Reactor Ring** *(waves 6–10)* — Side walls, mid divider, central pillar, twin hazards.
3. **Depot Rows** *(waves 11–15)* — Long horizontal walls with center gap, side hazards.
4. **Kill Box** *(waves 16–20)* — Four funnel walls, twin hazards, flank cover.
5. **Architect's Gate** *(boss waves 10 & 20)* — Open center, symmetric low cover, wide boss lanes, no static hazards.

---

## 7. Design & Engineering Rules (`PROGRESS.md` & `legacy/md`)

1. **Three-Layer Separation:** Logic (`Game`, `Player`, `Enemy`, `MapGenerator`) never touches Pygame; rendering reads state and never alters gameplay.
2. **Logical Grid = Source of Truth:** Collision, raycasts, and A* pathfinding use `MapGrid` only; sprite offsets and Z-height are strictly visual.
3. **Coordinate Flow:** `grid/world -> Camera -> screen` (`entities store world coordinates, never pixels`).
4. **Determinism:** Layout uses `seed`; visual variations use an independent `random.Random(seed + 1001)`.
5. **Web / Pygbag Target:** `async def main()` with `await asyncio.sleep(0)` each frame; no threads or runtime filesystem tricks.
