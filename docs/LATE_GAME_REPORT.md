# Late-wave work report

No commits were made. Existing uncommitted edits in `last_echo/rewards.py`, `vercel.json`, and the pre-existing parts of `last_echo_game.py` were left untouched.

## Files changed or created

- `last_echo/constants.py` (lines 52-82): added `LATE_WAVE_START = 16`, `LATE_COUNT_CAP = 40`, `LATE_SPEED_CAP = 3.0`, `LATE_ELITE_CHANCE_BASE = 0.10`, `LATE_ELITE_CHANCE_PER_WAVE = 0.01`, `LATE_ELITE_CHANCE_CAP = 0.75`, attack tuning constants (`RANGER_SHOT_COUNT = 3`, `RANGER_SHOT_SPREAD_DEGREES = 6.0`, `RANGER_LEAD_SECONDS = 0.45`, `RANGER_LEAD_MAX = 2.0`, `RANGER_ELITE_VOLLEYS = 2`, `RANGER_VOLLEY_GAP = 0.45`, `RANGER_STAGGER_RADIUS = 5.0`, `RANGER_STAGGER_INTERVAL = 0.5`, `RAM_ELITE_CHARGES = 2`, `RAM_CHARGE_GAP = 0.35`), and helpers `late_wave_count(wave)` and `late_elite_chance(wave)`.
- `last_echo/late_attacks.py` (new): steel late-wave attack state logic: `is_special`, `lead_directions`, `start_windup`, `shot_hits`, `nearby_ranger_blocked`, `update`.
- `last_echo_game.py`: late-wave scaling in `Game.spawn_wave`, `LAST_ECHO_START_WAVE` handling, late ranger/ram wiring in `Game.update_enemies`, and late warning/beam rendering in `enemy_warning_points`/`draw_enemy` (my lines listed below).
- `tests/test_late_wave_scaling.py` (new): tests late constants/curves, steel count and speed cap for waves 16/20/30/40/50/75, rising elite counts under a fixed RNG value, unchanged flag-off behavior, and `env_start_wave` gating.
- `tests/test_late_attacks.py` (new): tests late constants/gates, ranger lead aim and 3-shot spread, per-lane shot hits, elite ranger two telegraphed volleys, nearby ranger stagger, elite ram double charge with re-aim and warning, and `Game.update_enemies` steel/wave/flag-off wiring.
- `docs/LATE_GAME_REPORT.md`: this report.

## Attack behavior (steel ON, wave >= 16)

- Late-wave rangers fire 3 narrow shots: center shot aimed at a lead point (`min(2.0, 0.45s * player velocity)`), side shots `+-6` degrees; each shot checks its own lane/reach.
- Each ranger volley still has a `0.85s` windup and `0.18s` active window. The windup shows the warning; `late_shot_dirs` provides the 3 aim lanes, and the attack draws 3 beams.
- Late elite rangers fire 2 volleys per cycle, re-aiming from the current player position/velocity at the start of each windup, separated by `0.45s` recovery gap.
- Late elite rams charge 2 times per cycle, resetting the charge origin and re-aiming at the player before each windup, separated by `0.35s` recovery gap.
- If another ranger fires within `0.5s` while a ranger is within `5.0` tiles, its windup is held at full progress (warning stays visible) until the interval passes.
- Non-elite late rams, non-special kinds, waves below 16, and flag OFF use the legacy behavior.

## last_echo_game.py: my lines vs pre-existing uncommitted lines

Mine (added this session):
- 53: imports `LATE_WAVE_START, LATE_SPEED_CAP, LATE_COUNT_CAP, late_wave_count, late_elite_chance`.
- 57: imports `late_attacks`.
- 359-361: `late = bool(steel) and number >= LATE_WAVE_START` and capped count via `late_wave_count(number)`.
- 375-376: extra late-wave elite roll with `self.rng.random() < late_elite_chance(number)`.
- 385-387: clamps final `enemy.speed` and `enemy.base_speed` to `LATE_SPEED_CAP`.
- 732: `late_steel = bool(steel) and self.wave >= LATE_WAVE_START` in `update_enemies`.
- 772-781: routes late rangers / elite rams to `late_attacks.update` and re-aims on windup start via `late_attacks.start_windup`.
- 789-790: windup-start handling for late ram second charges / origin reset.
- 829-835: ranger damage uses `late_attacks.shot_hits` for per-shot lane/reach; legacy `attack_contains` stays for other attacks.
- 967-976: `env_start_wave()` helper (steel-only, parses `LAST_ECHO_START_WAVE`, rejects non-int and `< 1`).
- 1221-1223: `enemy_warning_points` optional facing for per-shot warnings.
- 1242-1250: 3-lane ranger warning drawing during windup (legacy branch at 1249-1250).
- 1317-1322: 3-beam ranger attack drawing (legacy single-beam branch at 1323-1332).
- 2290-2291: `if wave is None: wave = env_start_wave()` in `main()`.

Pre-existing uncommitted (yours, not touched by me):
- 1054-1055: `pygame.SCALED`/emscripten `set_mode` change in `init_display`.
- 2066-2074: `toggle_fullscreen()`.
- 2077-2080: title buttons `PLAY`, `FULLSCREEN`, `QUIT`.
- 2087: `draw_menu(kind, game, player_name="")`.
- 2101: `F1`/`F2` title hint.
- 2112-2114: leaderboard row format.
- 2115-2125: title name input box and steel `FULLSCREEN` command suppression.
- 2307: `player_name = profile().get("name", "")`.
- 2337-2338: click handling for `FULLSCREEN`.
- 2359: title keys changed to `F1`/`F2`.
- 2371-2375: title name typing/backspace.
- 2490-2494: board result dict + save with name.
- 2544: `draw_menu(menu, game, player_name)`.

Untouched pre-existing uncommitted files: `last_echo/rewards.py`, `vercel.json`.

## Enemy count, elite chance, speed cap (LAST_ECHO_ART=steel)

Count = `min(40, 2 + wave)`; elite chance = `min(0.75, 0.10 + (wave - 16) * 0.01)`; desired speed is clamped to `3.0`. Enemies are also marked elite by the existing `index == 1` rule for waves >= 4.

| Wave | Enemy count | Elite chance per enemy | Speed cap |
|---:|---:|---:|---:|
| 16 | 18 | 10% | 3.0 |
| 20 | 22 | 14% | 3.0 |
| 30 | 32 | 24% | 3.0 |
| 40 | 40 | 34% | 3.0 |
| 50 | 40 | 44% | 3.0 |
| 75 | 40 | 69% | 3.0 |

The elite chance reaches its 75% cap at wave 81. Waves below 16 keep the original count/speed/elite behavior, and everything is gated on `steel` being truthy (flag OFF behavior unchanged).

## Commands run and real output

Latest focused late-wave/attack tests:
```
$env:PYTHONDONTWRITEBYTECODE="1"; $env:SDL_VIDEODRIVER="dummy"; $env:SDL_AUDIODRIVER="dummy"; & ".\.venv\Scripts\python.exe" -m pytest -q -p no:cacheprovider tests/test_late_attacks.py tests/test_late_wave_scaling.py
............                                      [100%]
12 passed, 23 subtests passed in 3.93s
```

Latest full suite, flag off:
```
$env:PYTHONDONTWRITEBYTECODE="1"; $env:SDL_VIDEODRIVER="dummy"; $env:LAST_ECHO_ART="off"; & ".\.venv\Scripts\python.exe" -m pytest -q -p no:cacheprovider
14 failed, 140 passed, 3 warnings, 137 subtests passed in 73.82s (0:01:13)
```

Latest full suite, steel on:
```
$env:PYTHONDONTWRITEBYTECODE="1"; $env:SDL_VIDEODRIVER="dummy"; $env:LAST_ECHO_ART="steel"; & ".\.venv\Scripts\python.exe" -m pytest -q -p no:cacheprovider
14 failed, 140 passed, 3 warnings, 137 subtests passed in 69.10s (0:01:09)
```

Both full runs have the same 14 pre-existing failures: the 9 in `tests/baseline_failures.txt` plus `test_rework.py::test_perks`, `test_steel_cards.py::test_live_shop`, and 3 `test_victory.py` tests tied to `FINAL_WAVE = None` / your `rewards.py` profile-format edit. Before the attack tests were added, the full steel run was `14 failed, 133 passed, 3 warnings, 132 subtests passed in 64.15s`, and the earlier env-var focused run was `5 passed, 18 subtests passed in 5.15s`.

Headless start check with `LAST_ECHO_ART=steel` and `LAST_ECHO_START_WAVE=40` (dummy SDL, patched `pygame.event.get` to quit) printed caption:
```
['Last Echo - Wave 40 (seed: 1732919532)']
```

## Unfinished, untested, or risky

- Not playtested in a real window; only headless/dummy-driver runs, state-machine tests, and wiring tests. Warning/beam drawing is covered through state/direction logic, not a visual screenshot.
- With steel ON and wave >= 16, the extra `self.rng.random()` call per enemy advances the spawn RNG, so spawn positions differ from flag OFF / pre-change steel runs (deterministic per seed). Flag OFF is unaffected.
- Speed cap and new attack behavior apply only to late steel waves; fast kinds (`courier`, `phantom`, elites) all flatten to 3.0 at high waves.
- `LATE_COUNT_CAP` is 40; `find_spawn_point` can still silently return fewer enemies than requested if it fails 200 attempts. Tests passed at seed 42, but this is not guaranteed for every seed/map.
- `LAST_ECHO_START_WAVE` only applies when no `--wave` is given, and setting it skips the title menu (including the name entry screen).
- Not verified in the web/Pygbag build.

## What to playtest and how to start

PowerShell from the repo root:
```
$env:LAST_ECHO_ART = "steel"
$env:LAST_ECHO_START_WAVE = "20"
.\.venv\Scripts\python.exe last_echo_game.py --seed 42
```
Change `LAST_ECHO_START_WAVE` to 16, 20, 30, 40, 50, and 75 to check enemy counts (up to 40), speed cap feel (especially courier/phantom/elite), rising elite frequency, boss waves every fifth wave, and that spawning still succeeds. In wave >= 16, check ranger 3-shot spread/lead warnings, elite ranger double volleys, elite ram double charges, nearby ranger stagger timing, and warning visibility before every attack. To compare with the flag off, remove `LAST_ECHO_START_WAVE` and set `$env:LAST_ECHO_ART = "off"`; verify start-wave is ignored and late waves keep the old behavior.
