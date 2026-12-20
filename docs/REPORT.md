# Last Echo rework report

The playable branch is rework/big-update. Each phase has a separate commit and tag. Run python main.py with the virtual environment active. Start a daily with D or seed 42 with F.

## Delivered and reduced scope

0. The aim thresholds and every-third-dash animation caused inconsistent strikes. One state selector now prioritizes death, hit, attack, dash, movement and idle. The ground dash uses one clip. Aerial poses, vertical attacks and the special sheet stay dormant. The special is a damage bonus on a chained dash. F2 shows state, frame, facing and combo. The 100 replay check covers a fixed simulation sequence.
1. See DESIGN.md for the research and sector loop. Some primary pages were available only as indexed excerpts.
2. Buffered clicks, 35 ms hit freeze, shake, sparks, numbers, knockback, colored arcs and existing hit flashes. Base damage 18, reach 0.95 tiles, arc 84 degrees, duration 300 ms, active 34–62%, cooldown 350 ms, input buffer 220 ms, combo 520 ms. Dash protection follows the existing 150 ms dash. Tuning lives in constants.py and the perk table. Attack profiles remain in npc_states.py.
3. Stalkers chase, brutes hit hard, rangers fire a line instantly after warning, phantoms flank and rush, ravagers heal nearby allies. Gold dots identify fast elites. Architect cycles by health thirds from cone to line to circle every fifth sector. Reused sprites, including the shared demon and fallback phantom effects. No summoned units.
4. Three free-choice cards, one pick. Per-card weights 10/4/1 across nine common, six rare and three legendary perks. H heals for 15 coins, B buys a 20 coin boost, R rerolls for five. Echoes repeat from the original location. Winning unlocks a cosmetic ring.
5. Kills earn 100 plus streak, elite and threat points. Clear earns 250, flawless 200, speed up to 300. Local top ten combines seeds. Daily uses local date. Runs end at 15. No endless mode or competitive anti-cheat.
6. Reused biome grading and floor marks. Added edge darkening, contact shadows, slash light, drifting haze, motes, vignette and card outlines. F3 toggles atmosphere. Shadows are simple ellipses. No new height geometry, bespoke icons or torch art.
7. Extended existing connected maps with visited room markers on M, timed floor hazards, treasure drops and breakable crates/barrels. Three biomes vary trap tempo and packs. The shop is between sectors and elites share combat rooms. No separate shop map, pits or lasers. Gold floor warnings turn red before resetting.
8. Synthesized cues and three ambient drones, pause settings and hints. No additional dependencies. Volume, atmosphere and shake reset on launch. Audio fallback is silent.

## Evidence and limits

83 tests passed including validation and spawn checks on 500 seeds distributed across waves 1–15. This checks generator invariants and occupancy, not a proof of every path during combat. The game loop launched offscreen. Wave 15 seed 42 without input averaged 3.25 ms over 341 measured frames, worst 4.50 ms, excluding frame limiting. Live 60 FPS, browser deployment and listening quality remain unverified.

python -m tools.play_runs uses nearest-target pathfinding, repeated clicks, first-card picks and healing, with no dodge strategy. It runs at a fixed 60 simulation steps per second without drawing.

| Seed | Outcome | Sector | Score | Seconds |
|---|---|---|---|---|
| 12345 | Died | 5 | 5661 | 77.8 |
| 7 | Died | 5 | 5853 | 73.2 |
| 42 | Time cap, 99 HP | 11 | 19383 | 300 |

These endpoints suggest large build or route variance. They cannot establish average human difficulty. Known limitations include a shared leaderboard for dev starts and regular runs, occasional route stalls possible around cover, unbounded perk stacking and coarse damage timing at high haste. The static map overlay reveals unexplored geometry. The play bot and render profiler are separate measurements.

## Decisions for playtesting

1. Should the first boss punish missed dodges more gently?
2. Should daily scores have their own board and exclude developer hotkeys?
3. Is the next goal endless sectors or a stronger ending at 15?
4. Should dash echoes follow the player or repeat at the original position?
5. Should there be a guaranteed healing option after each boss?
6. Should unexplored rooms be concealed?
7. Do the elites need unique silhouettes?
8. Should the dash combo get its own clip despite the single-clip rule?

## Claude discussion

Last Echo now has deterministic Hunter melee, buffered combos, telegraphed enemies, a three-phase boss, 18 perks, daily seeds and local scores. It runs for 15 sectors. All 83 tests passed, including 500 map seeds. A simple bot died twice in sector 5 and reached sector 11 once. What should we prioritize for human playtests, boss balance, clearer build choices or room pacing? Please discuss only.
