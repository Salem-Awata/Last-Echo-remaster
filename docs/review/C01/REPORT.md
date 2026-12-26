# C01 — Nine baseline failures

Owner: Claude. Branch: `claude/project-thread-d2zb2x`, from `feat/late-game` at 75470a5.
Files: `last_echo_game.py`, `last_echo/rewards.py`, five test modules, `tests/baseline_failures.txt`, `docs/BUGS.md` and this report. The nine fixes changed no game code, art or balance. The B003 follow-up below did.

Before: both modes gave 9 failed, 219 passed and 251 subtests passed, with the same nine names.
After: both modes gave 231 passed, 0 failed and 255 subtests passed (Linux, Python 3.13, pygame-ce 2.5.8), including the 500-seed map check.
All nine tests checked behavior that had been changed on purpose. Salem approved updating such tests on 26 December 2026.

| Test | Cause | Change |
|---|---|---|
| AssetUsage.test_sheets | f727524 removed the unused `GATE` constant | Dropped the GATE size check. All other sheets are still checked |
| CueTests.test_hue_separation | The Steel palette and ART_BIBLE.md share frost between protection and the danger border | Compares each cue's identifying color by hue or saturation. New tests check danger against protection brightness and that the warning fill grows inside a frost border |
| Rework.test_light | The internal view is 640×400, not 1280×800 | Uses the real screen size and checks that the vignette darkens the corner |
| Rework.test_perks | 446718e made upgrades cost coins | Checks refusal one coin short, the exact charge, and one main upgrade per shop |
| Rework.test_replay | The hunter helpers are no longer imported by the game module | Replays the live player state (swing, timing, position, facing) 100 times |
| SteelCards.test_live_shop | Cards lock when unaffordable | Checks locked and denied at zero coins, then idle, hover, sold and the charge with coins |
| VictoryTests (three tests) | 446718e made the game endless (`FINAL_WAVE = None`) | Checks 15 to 16 through the shop, uncapped starts at 99 and 100, and shops after waves 1, 14, 20 and 99 |

## Follow-up fix

- B003 in `docs/BUGS.md`: in Steel mode, Repair showed a price that grows by wave but always charged 15. Salem chose the shown price, so it is now charged. This is the only game code change (`last_echo_game.py`, `last_echo/rewards.py`). A new test covers both modes; the full suite then gave 232 passed in each.

## Found, not changed

- `tools/qa_runner.py` still asserts a win at wave 15, so its progression check cannot pass in endless mode. `tools/capture_progress.py --scene win` also relies on wave 15.
- With Steel off, coins and crate planks use the same rust color. This is a readability point for the art side.

## Not verified here

Real-window FPS, manual playtests at waves 3, 8 and 20, the art gate, and the web build.
