# Last Echo art integration

The [audit](ASSET_AUDIT.md) is the baseline. There was no DECISIONS.md. I chose visual variants of existing enemies so the new art could appear without changing the combat roster, damage, speed, rewards or attack timers. Original packs are unchanged.

[Enemy comparison](after/monsters_before_after.png) · [Full pose board](after/states.png) · [Map comparison](after/map_before_after.png)

## Source files in play

Counts use the [manifest](asset_manifest.json) categories and original paths, including duplicates. “Used correctly” means a mapped source contributes the intended visual or a verified subset during play. It does not imply every cell plays, every enemy has six authored actions or a sprite exactly covers the damage arc. Packaging a file or having a legacy helper does not qualify.

| Category | Owned | Used correctly | Unused | Reason for remainder |
|---|---:|---:|---:|---|
| Player | 73 | 9 | 64 | Eight grounded Hunter strips and the Mage grid are active. Knight exports, alternate sources, seven aerial, vertical or special Hunter clips and other redundant files stay out of gameplay. |
| Monster | 49 | 24 | 25 | Twenty strips and four critter masters via exports. Other files are alternate layouts, copies, source projects, and Hallokin's upward attack, jump and fall. |
| Boss | 20 | 9 | 11 | One consistent Wetlands set, excluding the older set and editor sources. |
| Tile | 3 | 1 | 2 | Shared isometric atlas. The secondary tile map and master lack confirmed isometric cuts. |
| Prop | 6 | 1 | 5 | Tower loop only. Castle, gates and redundant editor art remain outside play. |
| **Total** | **151** | **44** | **107** | **40 direct files and four via derived PNGs.** |

The 126 unique hashes in the audit use a different denominator. The four PNGs in assets/derived are additional working copies. Walls, trees and floor inserts belong to the same tile file. There are no separate audited hazard, effect, UI, icon or audio files. Traps, motes and HUD remain procedural.

## Mapping decisions

[assets_config.py](../../last_echo/assets_config.py) contains paths, frame geometry, timing splits, directional rows, anchors, display heights, radii, phase assignments and region choices. Sizes below are at 1x. Radii are in world cells. Variants inherit role behavior and radius.

| Role | Main art | Height / radius | Decision |
|---|---|---|---|
| Stalker | Blood Monster A | 25 / .26 | Low rush silhouette and alternating strikes. Burrowing badger in the Vault. |
| Brute | Demon A | 34 / .29 | Broad stance and two blade arcs. Boar charge in Ash and Vault. |
| Ranger | Hallokin | 30 / .22 | Forward fire reads along the existing beam. Avoid overhead attack. |
| Phantom | Shadeflit | 31 / .23 | Turn, advance and settle substitute for a dedicated strike. Wolf flanker in Archive and Vault. |
| Ravager | Mage | 31 / .23 | Four directional spell poses separate support from Brute. Stag in Vault. |
| Architect | Wetlands boss | 52 / .34 | Pattern one uses Attack 1, two uses Attack 2, three uses the pre, mid and end strips of Attack 3. |

The seed-42 campaign produced all ten appearances. Visual variants rotate by wave and spawn index. EnemyAnimations tracks idle, movement, windup, attack, recovery, hit and terminal death. Hit interrupts a live action visually. Attack clocks follow the simulation, including on return from a hit. Death snapshots leave collision immediately. One-facing art mirrors horizontally. Mage and critters use SE, SW, NE and NW rows. The gold foot ring and overhead diamond mark elites. The anchor stays fixed even for pixels below the feet.

## Rooms and projection

| Capture | Floor and border treatment | Scenery and warnings |
|---|---|---|
| [Steel Archive](after/cold.png) | Cool blue, mostly smooth stone, 75% high straight selection | Firs and cyan |
| [Ash Citadel](after/ash.png) | Warm red, more rubble, 45% high, masonry slopes | Bare trees and amber |
| [Violet Vault](after/dusk.png) | Violet, broken paving, 26% high, rounded edges | Mixed conifers and lavender |

The 32×16 top face projects to 48×24 before zoom. Only the tread is sampled for floors, avoiding repeated vertical faces. A filled diamond seals rounding gaps. Early previews showed gaps under half-width walls, so they now sit on a stone base. Corners are selected by neighboring walkable sides, with the same pair reused at outer and inner turns.

All 29 regions have a role across the campaign. Weighted floors use 0–6, passage inserts 20 and 25, straight walls 21–24, corners 26–27, exposed edges 10–12 and 30–32, props and bases 33–35 and rear-wall trees 40–44. Floor wear and cracks use a separate seeded visual stream. Trees occupy empty border cells. Existing obstacle flags govern gameplay props. Brass bands and crosses distinguish breakables. Trap placement excludes enemy spawns in addition to the player clearance. Trap timing and damage stay unchanged.

## Validation and performance

Run from the repository root with the project environment active.

- `python -B -m unittest discover` passed 86 tests including 500 generated seeds. New checks cover configured paths and sheet dimensions, directional bounds, state transitions and removal, cached frames, seeded styles and spawn safety.
- `python -B -m tools.asset_preview` renders the pose board and three rooms offscreen and pairs them with the used columns of the original comparisons. I inspected the captures, spaced out the boss sweeps, corrected below-foot offsets and checked the wall bases. The board uses a smaller zoom for the Architect to fit its effects.
- `python -B -m tools.profile_assets` measured a visible Windows SDL window at 1280×800, default 2.5× zoom, seed 42, wave 15. Both runs observed attacks from all three patterns.

| Scene | Mean FPS | 95th percentile frame | Slowest frame |
|---|---:|---:|---:|
| Architect and two guards | 60.78 | 17.38 ms | 17.97 ms |
| All 17 enemies including boss in the largest room | 60.92 | 17.33 ms | 18.60 ms |

Each run sampled 480 frames after 20 warm-up frames. The 60 target uses SDL clock pacing, which rounds to milliseconds. The script runs AI, player strikes, combat effects, terrain, atmosphere, HUD and display flips. It packs enemies near the player, restores health and steps boss HP for repeatability. These are controlled windowed combat samples with silent audio, excluding menus, startup and zoom changes. They do not measure uncapped throughput. After preparation, a camera pass through all rooms of wave 15 recorded zero pygame.image.load or pygame.transform.scale calls. New waves and zoom levels can incur cache setup costs.

## Known limits and needs manual review

- All three biomes share stone geometry. The Archive and Vault especially need different architectural materials. Dedicated concave turns, biome-specific doorways, hazard strips, barrels and crates are missing.
- Side-view attacks can diverge from diagonal hit areas. The attack outline remains authoritative. Long clips can skip frames during brief attack windows. The badger can be mostly hidden during burrow. The boar reuses running frames to charge.
- Missing hit strips use a flash. Missing death strips fade. Hallokin lacks death, Shadeflit lacks a dedicated strike, and the directional support and animal sets have incomplete reactions. Wolf has an authored collapse. The Hunter retains the existing grounded combo.
- Confirm the secondary map (100), gate (146) and castle timing before slicing or animating them. Verify critter layer poses against the artist's intended direction order. No pack license file was found in the audit. Confirm attribution and redistribution terms before release, including the derived exports.

## Questions for art direction

1. Should the stag stay a support variant, or should the Mage be the sole healer silhouette?
2. Should badgers remain visible above ground through the entire warning?
3. Which biome should receive a distinct material first, ice for the Archive or overgrown masonry for the Vault?
4. Are the gates intended for room transitions or the final arena?
5. Do you have a slicing guide for the second tile map and gate?
6. Should the next art pass prioritize directional attacks or missing death animations?
7. Where are the pack licenses and attribution instructions kept?

## Paste into Claude

Last Echo on rework/big-update uses 44 of 151 audited source files across ten enemy appearances, three Architect patterns and three seeded biome treatments. Art bindings live in last_echo/assets_config.py. All 86 tests passed including 500 map seeds. Visible Windows combat ran near 60 FPS with three and 17 enemies. Review docs/asset_audit/after for comparisons. Main gaps are shared stone architecture, side-facing combat, missing reaction clips, breakable props and unverified gate and secondary map cuts.
