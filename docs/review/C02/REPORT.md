# C02: difficulty check and weapon preparation

Owner: Claude. Local branch `claude/steel-weapon-interface`, started from `a68e5242a9b0c5c99f404bc55d35af9ebdb50644` (verified). Nothing was pushed, merged or deployed.

**Result.** The four levels, Echo Core, Repair and endless waves behave as specified on this snapshot. The web build at the starting commit crashed on launch and is fixed here. The weapon contract is a draft, with a playable prototype outside the game. The art gate's Steel-off picture check fails, and it already failed before this work.

## 1. What changed

No game rule, balance value, live art or reference image changed.

| Commit subject | Content |
|---|---|
| fix: stage four missing modules in the web build | `tools/build_web.py` |
| test: check release rules and end endless QA at a target wave | `tests/test_release_checks.py`, `tools/qa_runner.py`, `tools/play_runs.py`, `tools/capture_progress.py` |
| feat: add an isolated data-driven weapon prototype | `last_echo/weapons.py` (not imported by the game), `tools/weapon_lab.py`, `tests/test_weapon_prototype.py` |
| docs: add the weapon contract, adapter proposal and fragment checker | `weapon_contract.md`, `adapter.md`, `manifest_proposal.json`, `tools/check_proposal.py` |
| test: add seeded level comparison and smoke tools with the C02 report | `tools/difficulty_sim.py`, `tools/smoke_waves.py`, `data/`, `shots/`, this report, `HANDOFF.md` |

- **Web build.** `difficulty.py` was missing from the staged files. So were `late_attacks.py`, `miniboss_attacks.py` and `steel_tactics.py`, already on `feat/late-game`. The browser stopped at `ModuleNotFoundError`. A test now follows the game's imports and fails if a module is not staged.
- **QA tools.** `qa_runner --progression` expected a victory at wave 15 and failed. It and `play_runs` now stop at `--target`. `capture_progress --scene win` still stages the old victory screen on purpose, as a historical capture.

## 2. Tests

Linux, Python 3.13, pygame-ce 2.5.8, dummy display.

| Check | Default mode | Steel |
|---|---|---|
| Full suite at `a68e524` | 250 passed, 261 subtests | 250 passed, 261 subtests |
| Full suite after the last edit | 296 passed, 306 subtests | 296 passed, 306 subtests |
| `qa_runner --progression`, 3 seeds, waves 1 to 21 | Pass | Pass |
| Clean web build | 380 files verified | 380 files verified |
| Web build in headless Chromium: load, play, Game Over, saved score | Pass | Pass, with level selection |
| Art lint: 196 native and 148 double sheets, 2805 cells | Not applicable | Pass |
| Art gate's Steel-off pictures against `docs/review/T00/reference` | **Fails for 5 of 6** | Not applicable |

`tests/baseline_failures.txt` is unchanged and still lists no known failures.

### The failing art gate

`idle`, `swing`, `dash`, `shop` and `warning` differ from the stored references. `boss` matches. The output is identical at `75470a5`, at `a68e524` and here, so neither PR 15, PR 16 nor this work caused it.

- `shop` has differed since `ff624c0`, when upgrades began to cost coins.
- The other four have differed since `8edcb61`, when enemies began to deploy in stages.

I ran the gate's Steel-off comparison on its own. The full gate needs an art task ID and commit, so it was not run. The references record older rules. Every art delivery will fail this check until Salem approves new references. I did not replace them.

## 3. Rules checked

- **Repair, Steel:** shown and charged 19, 26 and 38 at waves 4, 10 and 20. Default mode: 15. Exact funds work, one coin short is refused, and full health is refused. Hard allows 2 per visit and Hardcore 1.
- **Waves:** 15 continues to 16. Boss cadence was checked for waves 1 to 50. Boss coins and the boss upgrade are free, one reward per boss.
- **Level selection:** mouse, keyboard, command line, retry and return to title.
- **Same seed, same map** on every level. Damage is ×0.8, ×1, ×1.15 and ×1.2. Enemy health and base speed are identical.
- **Simultaneous attackers** (Easy, Normal, Hard, Hardcore): 1, 2, 3, 3 at wave 6. Then 2, 3, 4, 4 at wave 9 and 4, 5, 6, 6 from wave 15.
- **Echo Core:** starts at 1, 0, 0, 0 and holds at most 2, 1, 1, 0. Protection lasts 1.2 s at 20 to 144 frames per second. Two lethal hits in one frame use one Core. Phoenix never appears in the Steel shop.
- **Scores:** saved with the level, and old entries without one still load.

### Exceptions found, not tuned

| Finding | Detail |
|---|---|
| Two damage sources ignore the level | Floor traps always deal 8 and Mortar shells always 6 |
| Speed above the 3.0 cap | The Relay's support buff raises speed to 3.3 from wave 16. Attack bursts are faster by design: Ram 7.6, Phantom 10 and Borer 6 cells per second. All levels are equal here |
| Short early warning | The Fork scout warns for 0.32 s before wave 6. The 0.35 s floor starts at wave 6 |
| Damaged save file | A score list containing `null`, or an entry without `score`, crashes loading |
| Very low frame rate | At 20 fps or less with high Tempo, a sword swing can skip its contact window. The prototype handles this |
| Stale text | A reward card still says "Dash repeats shot" |
| Screen overlap | The leaderboard on Game Over touches the panel's right edge, on desktop and web |

## 4. Maps, smoke and frame time

- **500 maps:** seeds 0 to 499, wave `1 + seed % 20`. 0 failures.
- **Smoke:** 600 frames at each wave, player kept alive, bot with full attention. 0 problems. No crash, and no actor inside an obstacle.

| Mode | Seeds | Waves | p95 per wave | Worst frame |
|---|---|---|---|---|
| Steel, Normal | 42 and 7 | 3, 8, 15, 16, 20, 30, 50 | 3.96 to 6.56 ms | 16.58 ms |
| Default | 42 | Same | 5.71 to 8.38 ms | 16.59 ms |

These times cover update, drawing and present on a dummy display. They are not window FPS. Raw data: `data/smoke_steel.json` and `data/smoke_off.json`.

## 5. Level comparison

Scripted runs, not human playtests. Seeds 1 to 30, 30 runs per level, waves 1 to 15, fixed 60 Hz. The bot's full policy is at the top of `tools/difficulty_sim.py`. It reacts after 0.15 s, repairs below 70 health and takes a Core when it can.

**Bot that notices half of the enemy warnings** (`data/levels_30_seeds_attention_50.json`)

| Level | Cleared wave 5 | Wave 10 | Wave 15 | Median cleared | Died | Timeout | Cores used | Damage taken per minute |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Easy | 30 | 30 | 27 | 15 | 3 | 0 | 25 | 37.4 |
| Normal | 28 | 25 | 14 | 14 | 15 | 1 | 23 | 49.6 |
| Hard | 27 | 26 | 8 | 14 | 22 | 0 | 31 | 56.5 |
| Hardcore | 27 | 18 | 9 | 13 | 21 | 0 | 0 | 51.3 |

**Bot that notices every warning** (`data/levels_30_seeds.json`)

| Level | Cleared wave 5 | Wave 10 | Wave 15 | Median cleared | Died | Timeout | Cores used | Damage taken per minute |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Easy | 30 | 29 | 24 | 15 | 0 | 6 | 0 | 10.7 |
| Normal | 30 | 30 | 23 | 15 | 0 | 7 | 1 | 13.9 |
| Hard | 30 | 30 | 27 | 15 | 2 | 1 | 4 | 15.0 |
| Hardcore | 30 | 30 | 25 | 15 | 2 | 3 | 0 | 14.3 |

- **With the half-attentive bot the levels separate as intended:** wave 15 was cleared in 27, 14, 8 and 9 of 30 runs from Easy to Hardcore.
- **Hard and Hardcore end up close at wave 15.** Hardcore is harder by wave 10 (18 against 26 of 30). One run of difference at wave 15 is noise at this sample size. This is worth watching in Salem's playtest.
- **Most common causes of death for that bot:** the Architect (15 of 61) and drones (11 of 61).
- **The fully attentive bot is too strong to compare levels.** It took similar damage everywhere and almost never died.

- **Timeouts are the bot, not the game.** A wave over 180 s ends the run. I replayed four of the 17 cases. In each, the bot kept backing away from ranged or drilling enemies in a corridor. The enemies were reachable and attacking.
- Do not compare these figures with PR 16 or with either PDF experiment. Each used a different bot.

## 6. Weapon prototype

Try it on the desktop. It never saves a profile:

```
python -m tools.weapon_lab --weapon stackbreaker
python -m tools.weapon_lab --weapon rail_lance
```

- With the capacitor, the prototype matches the live sword frame by frame over 10 combos.
- Tests cover 8 directions, walls, one hit per target, long frames, cooldown, knockback, upgrades and fallback.
- Draft damage per second: 58.6 capacitor, 58.9 Stackbreaker, 58.0 lance, 58.9 baton.

**Weaknesses seen at native size**

- A lance thrust toward the top of the screen is mostly hidden behind the body.
- The boards use stand-in shapes and the sword's body animation. The heavy swing does not read as heavy yet.
- Weapon effects do not grow with Reach or Sweep. The live sword has the same limit.
- Echo Core protection is shown only as text.

## 7. Not verified

- Window FPS, on Salem's PC or anywhere else, and browser FPS.
- Windows, macOS, phones, Firefox and Safari.
- Human playtests of the levels or the weapons.
- The web build was tested in Chromium with software rendering. It uses pygame-ce 2.5.7 there and 2.5.8 on the desktop.

One environment change was needed for the browser test: `pygame-web.github.io` was added to the allowed hosts of the cloud environment, with Salem's approval.

## 8. Approvals needed from Salem

1. Reach, timing, damage and knockback of the three weapons. At ×1.75 the Stackbreaker destroys a wave 1 Fork scout in one hit.
2. How a weapon is chosen, and how Sweep changes the lance.
3. Baton stun, yes or no.
4. New Steel-off reference images for the art gate.
5. Whether trap and Mortar damage should follow the level.
6. Playtest and merge of PR 15, then PR 16.
7. Publishing this branch. The repository is public.

## 9. Reproduce

Set `SDL_VIDEODRIVER=dummy` and `SDL_AUDIODRIVER=dummy` for headless runs. Set `LAST_ECHO_ART=steel` for Steel.

```
python -m pytest -q -p no:cacheprovider
python -m tools.qa_runner --progression
python -m tools.difficulty_sim --maps 500
python -m tools.difficulty_sim --seeds 30 --attention 0.5
python -m tools.difficulty_sim --seeds 30 --attention 1
python -m tools.smoke_waves
python -m tools.check_proposal docs/review/C02/manifest_proposal.json
python -m tools.weapon_lab --shots docs/review/C02/shots
python -m tools.build_web
python tools/art/lint_assets.py
```

Screens in `shots/`: four title levels, three boss reward layouts, Core protection, Hardcore loss, three weapon boards, and title and score in both web builds.
