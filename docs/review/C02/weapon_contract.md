# C02 weapon contract, version 1 (DRAFT)

For both art teams. Recovered from Claude's earlier proposal, checked against `a68e524`, and now backed by an isolated prototype.

- **Fixed:** the capacitor row. It is read from the live code and tested against it.
- **Draft:** every number for the other three weapons. Salem has not approved them. Nothing below is in the game.
- **Safe to start now:** silhouettes, ready sheets, grips and icons.
- **Keep at key-pose level until Salem approves timing and reach:** body actions, energized sheets and effects.
- Do not draw a stunned enemy. Baton stun is not approved.

Machine-readable copy of all sheets: [manifest_proposal.json](manifest_proposal.json). Check your own fragment with `python -m tools.check_proposal <file>`.

## 1. IDs and keys

| Weapon ID | Ready sheet | Status |
|---|---|---|
| `capacitor` | `weapons/capacitor_blade` | Live. Existing key, do not rename |
| `stackbreaker` | `weapons/stackbreaker` | Proposed, prototype available |
| `rail_lance` | `weapons/rail_lance` | Proposed, prototype available |
| `arc_baton` | `weapons/arc_baton` | Proposed, data only |

IDs and keys are stable from here on. The live sword's other sheets keep their short names: `weapons/energized`, `weapons/cut_1`, `weapons/cut_2`, `weapons/dash`.

## 2. Units

- **Distance:** grid cells in the world, measured from the player's ground point. Reach is to the target's edge, so the target's radius is added (0.26 for a Fork scout).
- **Angle:** world degrees. 0° is +column, 90° is +row.
- **Time:** milliseconds at base speed.
- **Art:** native pixels at zoom 1, inside the 640×400 frame.
- **World to screen:** `x = 24·R·(cos θ − sin θ)`, `y = 12·R·(cos θ + sin θ)`.

## 3. Hit shape

| Weapon | Shape | Reach | Width | Dash attack reach |
|---|---|---:|---|---:|
| Capacitor (live) | Arc | 0.95 | 84° total | 1.33 (×1.4) |
| Stackbreaker | Arc | 1.15 | 130° total | 1.38 (×1.2) |
| Rail lance | Lane | 1.40 | 0.40 cells total | 1.75 (×1.25) |
| Arc baton | Arc | 0.85 | 90° total | 1.19 (×1.4) |

Reach on screen, normal attack:

| Weapon | Left or right | Up or down |
|---|---:|---:|
| Capacitor | 32.2 px | 16.1 px |
| Stackbreaker | 39.0 px | 19.5 px |
| Rail lance | 47.5 px | 23.8 px |
| Arc baton | 28.8 px | 14.4 px |

- Effects are centered 14 px above the foot pivot.
- The player steps 0.12 cells forward when contact starts. Do not draw that step into the body sheet.
- The drawn tip may pass the reach by up to 9 px during contact, as the sword's does.
- A wall between the player and a target blocks the hit. One swing hits each target once.

**Lance, seen in the prototype.** A thrust toward the top of the screen reaches about 38 px above the feet, so the body covers almost all of it. Show that direction beside the shoulder or above the head. See `shots/rail_lance_directions.png`.

## 4. Timing

| Weapon | Anticipation | Active | Recovery | Total | Next attack | Combo window | Repeat hit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Capacitor (live) | 102 | 84 | 114 | 300 | 350 | 520 | 280 |
| Stackbreaker | 220 | 110 | 190 | 520 | 620 | 790 | 424 |
| Rail lance | 150 | 80 | 150 | 380 | 440 | 610 | 324 |
| Arc baton | 70 | 80 | 90 | 240 | 280 | 450 | 244 |

- "Next attack", "Combo window" and "Repeat hit" count from the start of the swing. "Repeat hit" is the first extra hit from Refrain or Afterimage.
- **Why the combo window is per weapon:** the sword's 520 ms is shorter than the Stackbreaker's cooldown, so its second hit would never chain.
- **Why the repeat hit is per weapon:** the sword's fixed 280 ms would land during the Stackbreaker's own contact. The draft keeps the sword's gap of 94 ms after contact ends.
- **Aim lock:** the aim is fixed at the press, for the whole swing. The body faces that aim.
- **Haste (Tempo):** divides the swing and the cooldown by `1 + haste`. Combo window and repeat hit do not change. Art follows normalized progress and never its own clock.
- **Chain:** two strikes for every weapon, plus a separate dash attack. There is no third strike.
- **Dash:** a dash cancels a swing in any phase and the cooldown keeps running. A press during a dash starts the dash attack. The dash lasts 150 ms, so Stackbreaker contact begins at least 70 ms after it has ended.

## 5. Frames and hit markers

| Weapon | Body frames | Body `durations_ms` | Body `hit_markers` | Energized | Effect `durations_ms` |
|---|---:|---|---|---|---|
| Capacitor `cut_1` (live) | 6 | 42, 60, 35, 49, 60, 54 | 2, 3 | 42, 42 | 16, 16, 20, 16, 16 |
| Stackbreaker | 8 | 70, 70, 80, 50, 60, 60, 65, 65 | 3, 4 | 55, 55 | 20, 22, 26, 22, 20 |
| Rail lance | 6 | 65, 85, 35, 45, 80, 70 | 2, 3 | 40, 40 | 20, 20, 20, 20 |
| Arc baton | 6 | 30, 40, 35, 45, 50, 40 | 2, 3 | 40, 40 | 20, 20, 20, 20 |

- `hit_markers` are zero-based and describe the simulation. They never drive it.
- Energized and effect sheets play only during contact. Every effect frame is a hit marker.
- You may move a duration inside a phase if the three phase totals stay exact. The checker enforces this for body sheets.
- Every frame in a row must be different, or the asset lint fails.

## 6. Cells, pivots, bearings and sockets

| Sheet | Cell | Pivot | Rows | Sockets |
|---|---|---|---|---|
| `weapons/<id>_master` | 48×18 | 5,8 | `fixed` | `grip`, `tip` |
| `weapons/stackbreaker`, `_energized`, `_raised` | 72×72 | 36,36 | 8 bearings | `grip`, `tip` |
| `weapons/rail_lance`, `_energized` | 88×88 | 44,44 | 16 bearings | `grip`, `tip` |
| `weapons/arc_baton`, `_energized` | 56×56 | 28,28 | 8 bearings | `grip`, `tip` |
| `weapons/stackbreaker_cut_1`, `_cut_2` | 96×96 | 48,48 | 16 bearings | none |
| `weapons/arc_baton_snap` | 96×96 | 48,48 | 16 bearings | none |
| `weapons/rail_lance_thrust`, `_dash` | 128×128 | 64,64 | 32 bearings | none |
| `weapons/stackbreaker_dash`, `weapons/arc_baton_dash` | 128×128 | 64,64 | 16 bearings | none |
| `player/service_unit_<id>_<action>` | 48×48 | 24,40 | 4 views | `hand`, `shoulder` |
| `icons/<id>` | 16×16 | 8,8 | `fixed` | none |

- **Actions:** Stackbreaker `cut_1`, `cut_2`, `dash_strike`. Lance `thrust`, `dash_strike`. Baton `snap`, `dash_strike`.
- **Bearings:** ascending world degrees from 0. A right-facing master is world 315°, row 7 of 8.
- **Lance bearings:** 32 for effects, because with 16 the flash can point 0.27 cells to the side of a lane that is only 0.20 wide on each side.
- **Body views:** `front_right`, `rear_right`, `front_left`, `rear_left`.
- **`blade_layer`:** `over`, `behind`, `over`, `behind` in that order. The weapon goes behind the torso in rear views.
- **`mirror_allowed`:** true for body sheets, where left views mirror right ones around the pivot. False for weapon and effect sheets.
- **Hand socket on contact frames, right view, in front of the pivot:** Stackbreaker +15 px, lance +18 px, baton +14 px. The sword's is +12 to +15.
- `weapons/stackbreaker_raised` is needed for an overhead windup, because the weapon is drawn along the aim at all times. It also needs a new draw hook from Claude.

## 7. Fallback

A weapon falls back to the sword sheet by sheet, so partial deliveries are fine.

1. A key is used only when it is in the live manifest, `wired` is not false and `preview_only` is not set.
2. Otherwise the matching sword sheet is drawn, retimed so that its contact frames show exactly while the weapon can hit.
3. An unknown saved weapon ID selects `capacitor`.
4. With Steel off, only the sword exists.

## 8. Upgrades

| Upgrade | Arc weapons | Lance |
|---|---|---|
| Reach | +0.18 cells | Same |
| Sweep | +8° on each side | Draft: +0.048 cells on each side |
| Rhythm | +0.2 s on the weapon's own window | Same |
| Tempo, Edge, Crush, Lunge, Cull, Fang | Same rules as the sword | Same |
| Refrain, Afterimage | Repeat hit from section 4 | Same |

Effect sheets are drawn at base reach and do not grow with Reach or Sweep. That is already true for the sword.

## 9. Echo Core placeholder

| Use | Live now | Proposed key | Cell and pivot |
|---|---|---|---|
| Boss reward card | `icons/phoenix` | `icons/echo_core` | 16×16, 8,8 |
| Held Core in the HUD | `ui/status_chips`, state `revival` | `ui/echo_core_chip` | 12×12, 6,6 |
| Protection, 1200 ms | Text only | `fx/echo_core_shield` (optional) | 48×24, 24,12, 4 × 300 ms |
| Body on revival | `player/service_unit_revive`, 380 ms | Keep | 48×48, 24,40 |

`icons/phoenix` must stay. The legacy mode and its Phoenix card still use the concept.

## 10. Screen coordinates

Native pixels as `x, y, width, height`.

| Element | Bounds |
|---|---|
| Vitals panel | 8, 8, 194, 58 |
| Wave panel | 211, 8, 218, 43 |
| Score panel | 438, 8, 194, 43 |
| Status chips | 12×12, first center at 452, 38, then +18 px each |
| `CORES X2` text | Center 596, 38 |
| Protection text | Center 320, 76 |
| Miniboss or modifier hint | 8, 352, 180, 40 |
| Boss bar | 197, 352, 246, 40 |
| Boss reward panel | 48, 84, 544, 204 |
| Three reward cards | 170×104 at x 61, 235, 409 and y 150 |
| Two reward cards (Hardcore) | 170×104 at x 148, 322 and y 150 |
| Reward icon | Card center, 22 px below the card's top |
| Title: Play | 255, 186, 130, 18 |
| Title: Level | 255, 205, 130, 18 |
| Title: Fullscreen | 255, 224, 130, 18 |
| Title: Quit | 255, 243, 130, 18 |

On the Level button, a click left of x 290 goes to the previous level and any other click goes to the next. Left and right arrow keys do the same.

A free 12×12 weapon slot fits in the score panel at the end of the chip row, before x 560.

## 11. Decisions needed from Salem

1. Reach and timing for the three new weapons (sections 3 and 4).
2. Damage. The prototype uses ×1.75, ×1.25 and ×0.8 of the sword so that all four land near 58 to 59 damage per second. At ×1.75 the Stackbreaker destroys a wave 1 Fork scout in one hit.
3. Knockback. The prototype uses 0.30, 0.20 and 0.08 cells against the sword's 0.16.
4. How Sweep changes the lance (section 8).
5. How a weapon is chosen: at the title, after a boss, or in the shop. The prototype only has a command-line option.
6. Baton stun, yes or no.
