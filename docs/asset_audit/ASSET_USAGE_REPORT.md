# Last Echo | Sprite, terrain and AI pass

Branch `rework/big-update` · [Decisions and evidence](DECISIONS.md) · [Baseline inventory](ASSET_AUDIT.md) · [Rights follow-up](../LICENSES_TODO.md)

[Monster comparison](after/monsters_before_after.png) · [All states and boss phases](after/states.png) · [Map comparison](after/map_before_after.png) · [Same room depth check](after/depth.png)

## Changes by phase

0. Saved the owner defaults verbatim. Verification notes follow the original block. The existing remote assets-done tag marked the previous pass at 81df36c. To preserve history, the Phase 6 checkpoint is assets-done-v2 at 982c67a.
1. Extended [the config](../../last_echo/assets_config.py) for Hunter clip selection, directional sheets, phase art, scenery, tower slots, biomes and rosters. Original art is untouched. No new dependencies. Eight full-size Hunter sheets were active at baseline.
2. **12 of 15** full-size Hunter clips now play. The renderer projects locked strike aim to the screen. Vertical dominance selects up or down. Up uses 125 then 121, down uses 123, side uses 105 then 106. Simulation still chooses the combo and damage window. Chained dash strike uses 108, ordinary dash strike 107. Walking, idle, dash, hit and death complete the twelve. [Older compact cuts](after/hunter_cuts.png) translate the body and reverse travel. COMPACT_HUNTER is off. Jump, mid-air and fall remain dormant. Recovery holds the end pose except for the forward-playing authored boss ending.
3. Full 32×32 cubes project onto 48×24 treads at 1x. The floor cache includes both faces and sorts foundations by depth. This fixed a dark stripe at the rear wall in the first captures. Stone retains 68% native color. Reused the neighbor-selected straight pieces, corner pair and edge caps, added steps and paving at transitions, retained raised cover and edge trees, and drew warm plank crates and banded casks. The nearest accessible doorway gets the Void Gate on clear. Entering it skips the remaining three-second countdown. Automatic transition remains. Pack 3 supplies distant ledges only.
4. Two separate slashes destroy a tower. It marks a fixed point for one second, fires once and rests for 3.5 seconds. The 64×96 loop uses 8–15, charge 16–22, ruin 24. Alpha validation found slot 23 empty too. Ruin clears collision.
5. The Mage and Knight have independent [eight-way row maps](after/directions.png). A green ring and cross precede healing. Ranger uses 074. [Row nine](hallokin_row9.png) includes the figure dissolving, so it is unsuitable as a projectile. Shadeflit turns, glows, lunges with afterimages and uses flash and fade reactions. The Wetlands master stores 100 ms frames. Its 33-frame death now lasts 3.3 seconds even on final clear. [Third attack](after/third_attack.png) retains 144/143/141. Body reference heights and per-canvas feet keep weapons outside the collider.
6. Sentinel guards its front, spins and exposes itself during recovery. A pack hunter may call one nearby wolf once if a safe cell is available. Summons cannot summon. Boar warns along a straight lane and charges. Badger tunnels toward a marked point. Stag flees for nine seconds of nearby pursuit. Catching it grants 350 bonus points and ten coins. The four directional sheets in assets/derived already contained the exported layers. I reused those copies.
7. [Echo Mind](../../last_echo/echo_mind.py) shares a flood field across connected rooms and rebuilds on player cell or obstruction count changes. Enemies think on staggered 105–190 ms intervals and steer on simulation ticks. Basic pursuit starts immediately, personalities vary from sector 6 and role utility starts at 11. Shared destination costs and flanking start at 13 because the campaign ends at 15. The most visited room's elapsed time, stillness, enemy distance, dash count and damage can change one roster slot from sector 6 onward. Boss patterns stay health-based for readability. No learning system or raw input access.
8. Regenerated the pose board and rooms, inspected both comparison sets, checked all configured layouts and tower playback, ran the room bot, campaign bot and windowed benchmark. The summary below was sent to the existing Claude discussion.

## Biome choices

| Capture | Mix and placement |
|---|---|
| [Steel Archive](after/cold.png) | Stalkers introduce melee, followed by Brute, Ranger, Sentinel and healer. High runs, firs, cyan warnings. |
| [Ember Wilds](after/ash.png) | Wolves, boars, badgers, stag and Brute. Bare trees, warm traps, broken stone. |
| [Void Marsh](after/dusk.png) | Blood Monster and Shadeflit with returning roles for the finale. Violet hazards, conifers and distant platforms. |

Boss encounters remain at 5, 10 and 15. The roster changes alongside biome materials, floor weights and particle colors. Props use generator flags or empty borders. No new pit topology was added.

## Source counts

Counts refer to original paths in [the manifest](asset_manifest.json), grouped by the audit's categories. A source contributes when a default live behavior uses its intended art. This is coverage across reachable paths, not a claim that one run displayed every frame. Fifty-one direct files plus four masters through existing exports contribute. Duplicates remain in place. The 151 paths include 126 distinct file hashes.

| Category | Owned | Used correctly | Inactive by default | Why inactive |
|---|---:|---:|---:|---|
| Player | 73 | 19 | 54 | Twelve Hunter, six Knight and Mage active. Remaining Knight actions, old cuts, aerial movement, masters and duplicate paths stay out. |
| Monster | 49 | 23 | 26 | 009–014, 024–029, 072–074, 076, 079–081 and 002–005 through exports. Combined sheets, shaded duplicates, unused aerial and alternative casts, and redundant masters stay out. |
| Boss | 20 | 9 | 11 | 137–145 active. Other export and editor files overlap. |
| Tile | 3 | 2 | 1 | 148 stone and 100 background. The editable pack 3 master duplicates the export. |
| Prop | 6 | 2 | 4 | 146 gate and 149 tower. Castle and source projects stay dormant. |
| **Total** | **151** | **55** | **96** | Includes two optional compact clips counted as inactive. |

No separate audited hazard, UI, FX or audio source files. Warnings, wood, motes, HUD and synthesized sound are generated.

## Verification

Run the following from the project root using the project environment.

- `python -B -m unittest discover` passed **90 tests**, including 500 generated seeds. Paired role tests ran 360 simulation ticks per role in a 14×14 open arena. They checked travel, sustained overlaps below 0.2 tiles for 12 ticks, large position jumps, pre-impact warning time, recovery and harmless flight. These bounded scenarios do not prove navigation on every layout.
- `python -B -m tools.asset_preview` renders representative poses offscreen and one room per region. The Architect uses a smaller board zoom to fit the sweeps.
- `python -B -m tools.profile_assets` used a visible Windows SDL window, 1280×800 at default zoom, seed 42, sector 15. Both samples observed attack patterns 1, 2 and 3. Each measured 720 frames after 20 warm-up frames, with 60-target clock pacing and display flips. Health was restored and boss health stepped for repeatability. Silent audio, loading, menus and zoom changes are outside the timing. F3 still toggles atmosphere.

| Windowed scene | FPS | p95 frame | Worst |
|---|---:|---:|---:|
| Architect plus two guards | 60.70 | 17.33 ms | 17.94 ms |
| Wave packed into largest room, 17 enemies | 60.74 | 17.34 ms | 18.35 ms |

`python -B -m tools.play_runs` used nearest-target pursuit and repeated attacks, first upgrade and occasional healing. It neither dodges nor deliberately flanks.

| Seed | Sector | Cause of death | Score | Seconds |
|---|---:|---|---:|---:|
| 42 | 4 | Sentinel | 3531 | 53.8 |
| 12345 | 5 | Sentinel | 4619 | 79.4 |
| 7 | 4 | Brute | 3441 | 59.7 |

These runs ended before later AI stages. Late roles were exercised in the isolated arena and the sector 15 benchmark. Two shield deaths suggest testing the flank cue with players before changing stats.

## Needs manual review

- Graded stone still serves all regions. The artist supplied no dedicated concave corner set, pit kit, wood breakables or biome-specific ground packs. Stairs are visual. The exit may be off-camera during the short countdown.
- Side-on blades and the isometric warning footprint can differ. The Phantom lacks dedicated strike and reaction art. Mage and several animals use procedural reactions. Boar uses run frames and a pulsing dust cue in place of authored pawing. Painted Knight shadows may double the ground shadow. Check the shield facing in motion.
- Movement and separation reduce overlap but narrow passages and simultaneous locked windups can still crowd. The profile uses only the longest-occupied area. Group tactics are local. The director does not change boss order. Test player difficulty and the stag reward economy.
- Local web staging references were checked. Browser playback and public distribution were not tested. No public release was made. Verify original pack terms and raw-file sharing before release.

## Questions for playtesting

1. Should the first Sentinel demonstrate a shield break after a missed spin?
2. Does the frontal block need a visible floor wedge?
3. Should clearing the room wait for portal entry instead of auto-advancing?
4. Is one summoned wolf per pack leader enough pressure in Ember Wilds?
5. Does the boar need a longer warning or stronger dust cue?
6. Should turrets reward coins on destruction?
7. Is the stag's nine-second pursuit and ten-coin bonus worthwhile?
8. Should the next art pass prioritize unique floors or directional melee silhouettes?

## Paste into Claude

Last Echo now has 11 enemy roles, 12 active full-size Hunter clips, three biomes, destructible turrets and shared navigation with staggered decisions. Default play uses 55 of 151 audited source files, including four through derived exports. All 90 tests passed, including 500 generated maps. Windowed combat averaged 60.70 FPS with three enemies and 60.74 with 17. The simple no-dodge bot died to Sentinel in sectors 4 and 5 and Brute in sector 4. Please discuss how to teach flanking and improve warning readability before changing difficulty. No code changes or external actions.
