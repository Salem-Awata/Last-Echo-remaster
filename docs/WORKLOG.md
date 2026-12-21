# LAST ECHO worklog

## Current status — victory and restart

Wave 15 now ends the run with a victory screen showing score and coins.
Restart or R starts wave 1 again with the same seed. Main Menu is also available.
Wave requests above 15 are capped. This pass only covered the victory flow.

55 targeted tests passed. The headless progression check reached victory for
25 seeds using forced clears. The offscreen victory screen was captured in
docs/progress/victory.png. A full live playthrough remains unverified.



## Previous status — enemy combat pass

Added enemy spacing and flank goals, cached visual poses, Architect health
scaling and a three-band phase display. Wave health and movement tuning live
in constants.py. At this point, shooting and weapon changes had not been performed. Specialized
attack behavior, low-cover traversal and distinct boss attack patterns remain
unfinished. The phase display currently reflects health only.

52 targeted tests passed. The headless movement/shop QA ran 1,125 cases across
25 seeds and waves 1–15 with zero failures. Each case used 120 fixed steps and
a forced shop check. A sequential progression run also passed waves 1–15
for 25 seeds, using forced clears and real map adoption. This is not a full
combat playthrough. The staged Pygbag
build succeeded; browser play and difficulty balance remain unverified.



## Starting point

Branch vibe/big-overhaul was created from vibe/visual-overhaul. The previous
uncommitted visual and map changes were preserved in commit 05268a6. Main was
left untouched.

## Phase 1 — collision investigation

On seed 12345, wave 5, floor cells were walkable and void cells were not.
Cover at (6,47), a pillar at (4,48), a barrel at (5,53) and a crate at
(13,53) all reported is_walkable=True and is_traversable=False.
The movement check only called is_walkable, so it ignored obstacle flags.
The renderer projects the same grid coordinates for props and floors.
The prop sprite is anchored at the projected cell foot, with a visual height
offset; it is not a different logical cell. Wall cells outside the floor
are not walkable. Navigation also used is_walkable and ignored flags.

Movement now checks a circle against nearby boxes. Props use the half sizes
in constants.py; walls fill their cells. Player and enemies slide one axis
at a time. A* now considers blocked cells. F1 draws the collision outlines.
Tests: 21 passed, including obstacle checks across 20 seeds. Offscreen
startup captured in docs/progress/phase1.png. Projectile collision and
destructible behavior remain unverified and unchanged.

## Phase 2 — rendering

The fixed 240-pixel culling margin did not scale with zoom. The tallest
sprites can exceed it at maximum zoom. Culling now uses a zoom-dependent
margin. The map landmark draw was removed. Door tiles now use a cached arch
sprite in the depth queue. The arch shows a closed appearance during play
and an open appearance during the clear banner. Door traversal is not locked,
since enemies currently spawn across rooms during active waves.
21 tests passed. Offscreen startup and phase2.png were checked. Full visual
checks around doors and at maximum zoom remain for manual playtesting.

## Phase 3 — movement portion

Added a timed dash, cooldown, short movement trail, contact-damage protection
while dashing, and a HUD cooldown bar. Space and right mouse request a dash.
Movement uses short collision steps to avoid jumping through obstacles.
22 tests passed and the startup frame was captured. The requested weapon
changes were not implemented. Dash appearance still needs a hands-on check.

## Phase 4 — enemy appearance

Added cached pixel figures for five enemy identities and the Architect.
Their directions and walking frames follow movement. Enemy kinds unlock
gradually, with an Architect appearance on every fifth wave. The existing
movement and contact behavior remain shared. Specialized attacks, phase
behavior and full animation states are still outstanding.
23 tests passed. Offscreen startup captured in phase4.png.

## Phase 5 — biomes

One palette now applies to the whole map, including floor, walls and props.
Waves 1–5 use Steel Archive, 6–10 Ash Citadel, and 11 onward Violet Vault.
The biome name appears near the wave label. The existing room-count and boss
template rules remain in place. 24 tests passed and phase5.png shows wave 10.
The transition banner is not yet a separate timed scene.

## Phase 6 — rewards and shop

Defeated enemies leave collectible coins. The clear period allows pickup
before the paused shop opens. Three seeded choices offer health, healing,
speed or dash recovery. One purchase is allowed per visit; reroll costs 5.
Uncollected coins are cleared when the next map is adopted.
26 targeted tests passed. The shop was captured and inspected in phase6.png.
Weapon purchases and the wider balance pass remain outstanding.

## Phase 7 — interface

Rebuilt the HUD with health, dash, coins, wave, enemy count and biome panels.
Added title, pause and game-over menu panels with keyboard and mouse controls.
The shop uses shared panel and button helpers. The seed appears in pause and
game-over details. Weapon slots and damage feedback are still outstanding.
26 targeted tests passed. The offscreen HUD frame is in phase7.png.

## Web build check

Fixed the old main.py entry point and preserved the old prototype in legacy/.
A direct pack included .venv, so the build was stopped. The staging script
builds from a selected runtime file list. The staged Pygbag build completed.
Desktop entry point ran for 150 offscreen frames. Browser execution remains
unverified.

## QA and performance

25 seeds, waves 1–15, three movement modes, 120 frames each completed
with 1,125 cases and no errors. These are short headless movement sessions
with a forced shop check, not complete playthroughs. Collision stress performed
360,000 checks across 25 seeds. An offscreen render profile identified wall
blits, A* and background blits as major costs. Cached color-key wall surfaces,
indexed static objects and smaller background patches reduced the 200-frame
mean from 14.61 ms to 4.40 ms on this machine. A later 500-frame run measured
4.16 ms mean and 15.38 ms worst after warmup. These numbers exclude display
waiting and do not establish laptop or browser FPS.

## Final verification

Three 25-seed movement QA runs completed 1,125 cases each with zero failures.
Each case covers 120 fixed steps at a selected wave, with a forced shop check.
The collision stress tool completed 360,000 checks across 25 seeds.
49 targeted tests passed, including map, transition, rendering and startup
checks. Existing rendering tests were updated to use the real offscreen SDL
loop and the new static-object index. The latest staged Pygbag build succeeded
and its archive excludes the virtual environment and build folders.
Title and pause screenshots were inspected in docs/progress/.
The background redesign was skipped because earlier requested phases remain
incomplete. No full combat playthrough, browser playtest or balance validation
was completed.

# Current continuation — navigation

Shooting and weapon work were skipped in this pass. Existing map generation,
collision, dash, shop and visual identity were already present.
Added movement goal selection for direct pursuit, spacing and flanking.
Speed values are in constants.py. Existing contact behavior is unchanged.
The specialized attack patterns and low-cover traversal remain incomplete.
32 targeted tests passed; the short movement QA passed 90 cases.

# Current continuation — enemy animation

Added cached idle, walk, contact-event, hurt and departure poses in four
directions. Departed enemies briefly fade and flatten in the render queue.
Animation clocks are visual-only and reset with each map. Tests cover pose
selection, cache reuse and expiry. The contact pose follows the existing event;
a warning before an attack is still missing.

# Current continuation — Architect presentation

Architects now have a larger health pool and a three-band health display.
The phase number follows remaining health. Different attack patterns are
not implemented. Boss appearance and wave placement were already present.
