Project: C:\Dev\Last_echo_game. Read AGENTS.md, docs/ART_BIBLE.md,
docs/ASSET_PLAN.md and docs/LATE_GAME_REPORT.md.

Save this whole brief to docs/LATE_GAME_PLAN.md. Then do ONLY the
first unfinished step, report, and stop until I approve.

RULES
- New behavior and art only when LAST_ECHO_ART=steel. Flag off stays
  unchanged. No image-generation art, keep old assets.
- Numbers go in constants.py. Keep code simple (school project).
- Add tests, show real output. 14 tests already failed before this
  work; add no new failures. Never claim a playtest you didn't do.
- Don't push.

MY PLAYTEST FEEDBACK
Still feels normal and easy, shots are easy to dodge, coins pile up
(1700 unspent), upgrades are too cheap, monsters look the same.

STEP 0: Create branch feat/late-game and commit all current work as
a checkpoint, including my earlier edits, with a message saying so.

STEP 1: Make difficulty real
- Add an F3 overlay (steel only): steel on/off, wave, enemy count,
  active tactics, hits taken. Verify the new tactics really run.
- Measure why I'm rarely hit, then fix it: faster hits, shorter
  cooldowns, predictive aim, surrounding, coordinated attacks.
- Make dashing less of a free escape (cooldown or shorter
  invulnerability).
- Every attack keeps at least 0.35s warning and a way to dodge.

STEP 2: Economy. Coins should allow about one purchase every 1-2
waves at any stage, with no large pile. Rising prices, paid reroll,
and check that late income isn't too low. Show a waves 1-50 table
with all income sources.

STEP 3: Distinct monsters. Each type differs in shape, size, movement
and attack pose, not only color. Red hostile, purple elite, green
healer, gold rare. Include charger, ranged drone, shield guard,
support, swarm, brute, elites. Check grayscale screenshots.

STEP 4: Minibosses, a boss every 5 waves, a modifier every 10 and an
elite boss every 20.

STEP 5: Weapons: sword, heavy blade, spear, shock baton, energy
blade, then dual blades and hammer. Each has its own feel, HUD icon
and upgrades.

STEP 6: Chests, locked chests with keys, vending machines, gamble
terminals, challenge and elite rooms. Show cost and reward first.

STEP 7: A new biome every 5 waves (Steel Archive, Rust Processing,
Coolant Tunnels, Void Storage, Reactor Core, Collapsed Archive, then
mixes).

STEP 8: More room layouts with rotation and mirroring. Validate
reachability over 500 seeds.

STEP 9: Choices after bosses and visible modifiers after wave 30.

STEP 10: Balance waves 1-50, test performance, write the final report.

After each step: commit only that step, list what changed, and tell me
exactly what to playtest.
