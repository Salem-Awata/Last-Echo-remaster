"""
=============================== AI HANDOFF LOG ================================
PROJECT: LAST ECHO  -  neon arena wave-survival, pygame-ce, runs in browser (pygbag)

PROJECT RULES (every AI must follow)
  1. Everything stays in ONE file: main.py.
  2. NEVER remove a working feature. Extend, don't rewrite.
  3. Every AI that touches this file ADDS an entry to the log below (never edits old ones).
  4. Keep: async main loop with `await asyncio.sleep(0)`, `asyncio.run(main())` as the
     LAST line, no numpy, no threads, no input(), no image files (shapes only).
  5. Keep enemies / particles / bullets capped (MAX_* constants) for web performance.

HOW TO EXTEND
  * New monster : add a dict to ENEMY_DEFS + a draw function registered in ENEMY_DRAWERS
                  (+ optional AI branch in Enemy.update, + add it to Game.build_wave).
  * New weapon  : add a dict to WEAPONS (cooldown, damage, speed, pellets, spread, pierce...).
                  Player.weapon selects it. Fire logic lives in Game.fire().
  * New card    : add a dict to CARDS + a function in CARD_EFFECTS.
  * Leaderboard : class NetLeaderboard bridges browser fetch promises through window.eval;
                  Python polls a JSON result each frame. ONLINE_URL is the Data API hook.

--- ENTRY 1 : first build -------------------------------------------------------
BUILT
  - Title / play / death states, endless waves, wave scaling (count, HP, speed).
  - Hero "Warden": WASD move, mouse aim, hold-click shoot, Space dash (invincible, echo trail).
  - Monsters: Crawler (fast, weaving swarm), Brute (slow, tough, telegraphed charge from wave 3).
  - 2.5D look: trapezoid arena, back wall, front edge, shadows, painter's-algorithm depth sort,
    additive glows, screen shake, vignette, animated legs/cloak/stomps.
  - Coins (vanish after 5 s, magnet), rare hearts, shop between waves (3 cards, keys 1/2/3,
    5 s timer, no choice = skip, prices rise), shield, streak multiplier, wave bonus.
  - Spawn telegraphs, local session leaderboard stub, pause (P).
KNOWN BUGS / LIMITS
  - No sound. Leaderboard is session-only (not saved, not online).
  - Not profiled on low-end phones in the browser; lower MAX_ENEMIES / MAX_PARTICLES if slow.
  - Enemy-vs-enemy separation is O(n^2) (fine at cap 40).
NEXT
  - Online leaderboard, sound (generated with pygame.mixer.Sound buffers), more monsters
    (spitter, exploder, boss), more weapons (shotgun, pierce beam), mobile touch controls.
--- ENTRY 2 : expanded arsenal, threats, and leaderboard -----------------------
BUILT (2026-12-13)
  - Scatter and Beam, weapon levels, numbered/Q switching, and weapon shop cards.
  - Spitter projectiles, fuse-and-blast Bombers, and The Echo on every fifth wave;
    The Echo replays the capped player history including movement, aim, shots, and dashes.
  - Director shifts monster composition against camping, dashing, or keeping distance
    within a fixed wave threat budget.
  - Async browser Neon anonymous-token/Data API leaderboard with name entry and top 10;
    desktop fallback saves locally. Network or schema errors leave the run playable.
  - Scripted smoke play reached wave 7; boss setup, shop transitions, drawing, and all
    three new monster/weapon paths passed. Online Neon table/CORS not live-verified.
LIMITS
  - Neon Trusted Domains should include https://html-classic.itch.zone for embedded itch.io play.
  - Neon table availability and browser CORS depend on project settings; failures fall back locally.
--- ENTRY 3 : frame-polled Neon networking ------------------------------------
BUILT (2026-12-13)
  - Replaced Python-side JS Promise awaits and asyncio task handling with window.eval
    fetch chains that publish JSON to window.__le_result; Python polls it per frame.
  - Neon anonymous token request: GET https://ep-orange-tree-bg4ydijm.neonauth.c-9.eu-central-1.aws.neon.tech/neondb/auth/token/anonymous
    Response schema: {"token":"<JWT>","expires_at":<number>}.
  - The token is sent as Authorization: Bearer <JWT> for the leaderboard POST and top-10 GET.
  - Added an eight-second timeout and local-score fallback; retained desktop file persistence.
  - Browser bridge checked with scripted success, error, and timeout responses; no live Neon request.
--- ENTRY 5 : effects, sound, and bug fixes -----------------------------------
BUILT (2026-12-13)
  - Hide the wave HUD on death; spread Crawler group offsets to ±40 px and clamp each spawn.
  - Stronger enemy/player flashes, type-specific kill bursts, and an Echo death shockwave.
  - Per-weapon muzzle colors; added a visible Bomber blast-radius warning ring and fuse.
  - Synthesized 12 short 16-bit PCM sounds at startup, with guarded mixer setup and M mute;
    audio unlocks on the first key or click. Particle bursts still obey MAX_PARTICLES.
  - Scripted headless play reached wave 7; sound/mute, effects, spawn bounds, HUD, and particle caps passed.
  - Real Pygame window ran to wave 3 and closed with Alt+F4 (exit code 0; no runtime traceback).
--- ENTRY 6 : content check and bug fixes (Task B) -----------------------------
BUILT / FIXED (2026-12-13)
  - Added Pistol upgrade card to CARDS so all three weapons scale MK1->MK3 in shop;
    incremented self.bought on weapon card purchases so repeat weapon prices rise.
  - Wired Director "close the gap" plan_note to boost crawler weight in build_wave
    within the same wave_budget, and reset Director on new_run().
  - Fixed update_spawning crawler group overflow past MAX_ENEMIES, Spitter/Echo
    EnemyShot ground-plane y alignment, Brute HP bar clamp, and M key during name entry.
  - Added headless test_b.py verifying all monsters, Echo on waves 5/10, weapons MK1-MK3,
    Director modes, Shop rules, sounds/mute/mixer-fallback/death FX, MAX_* caps, and wave 14.
--- STAGE 0 AUDIT (2026-12-13) -----------------------------------------------
  - Read HANDOFF.md, existing log entries 1/2/3/5/6, and test_b.py; baseline passed through wave 14.
  - Added clear CONFIG/HELPERS/DATA/AUDIO/ENTITIES/WORLD/LEVEL/UI/GAME/MAIN section markers and F3 debug stats.
  - NetLeaderboard remains untouched; no Entry 4 exists in the source log.
--- ENTRY 7 : title, pause, HUD and death recap -------------------------------
BUILT (2026-12-13)
  - Replaced the title screen with animated neon shapes, keyboard/mouse menu actions, field guide, sound toggle and best-score tile.
  - Added selectable pause actions, eased HP damage trail, low-health pulse, cooldown rings, wave progress, tutorial hints and threat arrows.
  - Expanded death recap with time/coins/rank, floating damage and event-edge flashes; test_b.py covers both menu paths and HUD drawing.
--- ENTRY 8 : themed arenas and cover ----------------------------------------
BUILT (2026-12-13)
  - Added four five-wave arena layouts with distinct colors, pulsing ground grid, pillars and low walls.
  - Added telegraphed electric tiles, player/enemy movement blocking and player/enemy projectile and Beam collisions with cover.
  - Spawn markers/groups avoid solids; test_b.py checks all four sectors, cover occlusion, hazard damage and safe spawn bounds.
--- ENTRY 9 : new mobs, elites and Architect ---------------------------------
BUILT (2026-12-13)
  - Added Splitter, Guardian, Phantom and Sniper with splitting, front-shield, blink/slash and aimed-line attacks; wave-8 elite modifiers add distinct auras and effects.
  - Rotated Echo bosses to waves 5/15/25 and Architect to 10/20; Architect builds timed cover, summons adds and changes phase at half health.
  - Director weights and fixed wave-budget costs include new threats; test_b.py passed all behavior checks and wave 14 with all new mob kinds.
--- ENTRY 10 : Stage 4 deferred after regression ------------------------------
SKIPPED (2026-12-13)
  - Arc/Railgun, dash upgrades, powerups and the Warden redraw were prototyped but not retained.
  - The required automated wave run stalled at wave 6 after two test-driver adjustments.
  - Restored the fully passing Stage 3 snapshot; no Stage 4 behavior remains in main.py.
--- ENTRY 11 : generated music and expanded audio -----------------------------
BUILT (2026-12-13)
  - Added three lazy-generated eight-second 22050 Hz mono loops (calm/fight/boss) and switched layers by game state after the first input unlock.
  - Added randomized shot-pitch variants, UI/sniper/phantom/boss cues, separate music/effect levels, +/- volume keys, and M mute for all channels.
  - test_b.py passed wave 14 plus loop length, layer transitions, pitch variants, mixer fallback, volume and mute checks; live launch had no traceback.
--- ENTRY 12 : performance profile and web packaging -------------------------
BUILT (2026-12-13)
  - Optimized enemy separation by using direct arena clamp/solid checks and the safe-spawn fallback only when a pushed enemy overlaps cover; 40-enemy heavy-effects profile improved from 4.68 ms mean / 7.00 ms p95 to 4.14 ms / 5.64 ms.
  - Extended test_b.py through wave 22; retained monsters, bosses, arenas, weapons, menus, audio, and caps pass; pygbag --build packed a clean main.py-only folder without starting a server.
  - Visible Pygame window ran for five seconds without stdout/stderr exceptions; Stage 4 ARC/Railgun, pickups, dash upgrades, and Warden redraw remain skipped after its documented regression.
--- ENTRY 13 : arena transition and collision safety --------------------------
BUILT (2026-12-13)
  - Arena layouts filter keep-outs around the Warden, arena center, edge spawn lanes, pickups and markers; transitions eject before installing the new map, then grant 1.5 s invulnerability and a flash.
  - Added one-frame player and enemy penetration recovery, swept axis-sliding movement for dash/knockback, safe Architect barrier placement, and a 1.5 s movement-stuck rescue with a debug note.
  - Fixed stale test expectations for wave-10 Architect and expanded test_b.py: 24-seed solid intrusion checks, transition/dash/border and stuck tests, plus wave blocks 5–12/15–22 capped at 90 simulated seconds; pre-Stage-B profile at 40 enemies/heavy FX: 3.94 ms mean / 5.00 ms p95.
--- ENTRY 14 : cached fake-3D arenas ------------------------------------------
BUILT (2026-12-13)
  - Rebuilt all four floors as static per-theme materials with tapering tile perspective, circuitry, reflections, detailed panel back walls, side-wall beams and a thick extruded front rim.
  - Replaced flat solids with cached beveled, lit-top extruded blocks; cached surfaces are y-sorted with entities, while hazard stripes, projectiles, warnings and light pools remain readable.
  - Stage B 40-enemy/heavy-FX profile: 4.39 ms mean / 5.72 ms p95 (Stage A pre-visual 3.94 / 5.00); test_b.py confirms all themes and cache reuse.
--- ENTRY 15 : cached character silhouettes -----------------------------------
BUILT (2026-12-13)
  - Reused the hand-drawn multi-part bodies as cached 8-direction sprites with three animation frames for every monster and weapon-specific Warden sprites; armor plates, seams, belt, boots and firearm profiles add readable detail.
  - Runtime chooses cached facing/animation frames, adds inexpensive white hit flashes, HP bars, elite auras, live visor tint, shield/muzzle/dash glow, and preserves existing hitboxes and attack readability.
  - test_b.py validates 10 mob sprite sets, all 8 facings/3 frames and 72 Warden variants; 40-enemy/heavy-FX profile is 4.34 ms mean / 6.89 ms p95, under the 12 ms target.
--- ENTRY 16 : settings and accessible controls --------------------------------
BUILT (2026-12-13)
  - Added mouse/keyboard Settings from title and pause: sensitivity with relative cursor and absolute-mode fallback notice, smoothing/assist, crosshair style/size/color, shake/flash, damage-number, sway/FPS, volume and reduced-flash controls.
  - Added desktop JSON and browser localStorage settings persistence, live audio levels, key rebinding for movement/dash/pause/weapon cycle, focus-loss pause and color-blind projectile shapes; leaderboard networking unchanged.
  - test_b.py covers storage success/failure, both relative-mouse paths, settings/menu entry, rebinding and toggles; 40-enemy/heavy-FX profile: 3.89 ms mean / 4.96 ms p95.
--- ENTRY 17 : Stage 4 retry — weapons, dash and pickups ----------------------
BUILT (2026-12-13)
  - Added recoil/shell/spark feedback and heavy-kill hit-stop; ARC chains through nearby enemies, while charged RAILGUN pierces a cover-stopped line and both upgrade MK1–MK3.
  - Added DASH BLAST, independently recharging two-charge DASH CHARGE, and timed SHIELD ORB, MAGNET, BOMB and OVERCHARGE drops with unique shape icons and MAX_PICKUPS enforcement.
  - test_b.py passes all weapon tiers, dash upgrades, pickup effects/expiry/caps and the wave-22 run; 40-enemy/heavy-FX profile: 2.88 ms mean / 3.51 ms p95.
--- ENTRY 18 : full regression and web package check --------------------------
BUILT (2026-12-13)
  - Extended test_b.py across every monster, weapon tier, arena, pickup, settings storage/mouse path, boss transition and title/pause menu; scripted run passed wave 22 in 35,060 frames.
  - Fixed pause menu action wiring so SETTINGS opens its screen and QUIT TO TITLE returns to title; the expanded menu regression now verifies both paths.
  - Clean main.py-only pygbag --build packaged successfully without starting a server; 40-enemy/heavy-FX profile: 2.88 ms mean / 3.51 ms p95.
--- ENTRY 19 : upright actors, stable aim and fixed camera --------------------
BUILT (2026-12-13)
  - Unified cursor aiming with shortest-angle interpolation and frame-rate independent easing; fixed title aim's raw ±pi seam jump, and kept aim assist/cursor handling seam-safe and clamped.
  - Replaced rotated actor sprites with upright right/left mirror caches; Warden body is weapon-independent with a live shoulder gun, and camera lead is zero with sway off by default.
  - test_b.py covers 108 cursor-turn combinations, seam directions, upright/mirror art, no draw-time rotations and still-camera offset; full suite passed through wave 22.
--- ENTRY 20 : Stage A anchors, shoulder gun, muzzle alignment ---------------
BUILT (2026-12-13)
  - One SPRITE_SIZE/SPRITE_FOOT contract: Warden and monsters draw feet at (72,103) and blit at (x-72,y-103); the Warden's 32 px float is gone.
  - Gun is live from the shoulder (SHOULDER_DY=32, matches the body art; owner guessed 44), behind the body when sin(aim)<-0.35; Player.muzzle_tip() feeds draw_gun, bullets, beams, arc, sparks and shells; aim pivots on the shoulder so shots pass through the cursor.
  - NOT RUN: authoring sandbox had no pygame; only py_compile plus test_stage_a.py (new, unexecuted). Frame times not measured.
--- ENTRY 21 : Stage B movement feel -----------------------------------------
BUILT (2026-12-13)
  - Velocity-based movement: 0.07 s to full speed, 0.05 s to stop, faster reversal, diagonals normalized; dash keeps its invincibility, adds a ring + backward spark burst and cached cyan afterimages of the real pose; slow-motion skipped.
  - Walk cycle (1,0,2,0) is driven by measured speed; idle breathing and a 2 px torso lean use a split blit (legs planted); aim is recomputed AFTER movement so smoothing 0 has zero lag; settings row 16 toggles a fading laser sight (default on); key bindings/reset/back moved to rows 17/18/19.
  - Verified only by py_compile plus a fake-pygame logic run (no pixels, no timing); owner must hand-test feel.
--- ENTRY 22 : Stage C fake-3D world -------------------------------------------
BUILT (2026-12-13)
  - Walls/barriers/pillars are cached extruded blocks (walls 76 px, barriers 56 px, pillars ~3.4x radius): lit top, panelled front with rivets, trim, slits and hazard band, skewed side face, contact shadow; per-theme material texture (steel/glass/lava rock/ice); sort depth is now the front edge.
  - build_floor rebuilt: WALL_H 100 back wall (cornice+pipes, material panels, conduit base), 5 lamps with floor light cones/pools/reflection streaks, tapered side walls with segment lights, widening checker tiles with lamp-lit seams, edge hazard stripes, spawn ring, thick front rim, corner pillars.
  - Actors use 4 lazily cached depth buckets (scale .92-1.06, darker higher up), shadows stretch away from the nearest lamp, Warden gets a baked floor reflection, cached light pools sit under player, bullets and hazards. Verified only by compile + fake-pygame logic run; no pixels or timings seen.
--- ENTRY 23 : remembered player name and personal best -----------------------
BUILT (2026-12-13)
  - Save the cleaned name in desktop .last_echo_profile.json or browser localStorage; returning players skip the death-screen name prompt and submit automatically.
  - Local, session, and displayed browser score rows keep only the highest score per cleaned name (case/spacing insensitive); tie-break by wave. Existing duplicate rows collapse on load/display.
  - Neon auth/Data API request code unchanged. Neon remains append-only, so same-name online records are deduplicated in the visible top rows; stable account identity/upsert needs a server-side schema/API change.
  - py_compile passed; B+C and Stage A project checks are maintained in C:/Dev/last_echo/test_stage_bc.py and test_stage_a.py.
--- ENTRY 24 : accept stereo pygame mixer output ------------------------------
FIXED (2026-12-13)
  - Root cause of the crossed-out speaker on Windows: SDL initialized `(22050, -16, 2)` stereo after a mono request, while SoundBank required exactly one channel and marked audio unavailable.
  - Accept any positive mixer output channel count at the expected sample rate and 16-bit format; interleave mono samples across the active output channels so effect duration/pitch stay correct.
  - Regression checks cover mono/stereo acceptance, wrong-rate rejection, and generated effect duration; verified the desktop mixer now initializes successfully.
--- ENTRY 25 : leaderboard identity, fullscreen and release audit --------------
IN PROGRESS (2026-12-13)
  - Added persistent random browser player UUIDs, identity-keyed Data API upsert, confirmed-response status, input validation, duplicate-request guard, browser-local score fallback and F5 refresh. Added an additive SQL migration; it is NOT applied to Neon, so online score writes remain blocked until the schema is migrated.
  - Added desktop F11/Alt+Enter fullscreen, a settings toggle, resizable aspect-preserving letterboxing and mouse coordinate mapping. Added browser canvas fitting and a gesture-driven fullscreen button.
  - Fixed real visible-foot anchor offsets in generated enemy sprite caches. Stage A and B/C tests plus targeted bridge tests pass. The full wave-22 suite currently stalls at wave 1 and needs root-cause investigation before release.
  - Live Neon GET/auth and itch-origin CORS preflight were checked; live POST, Neon migration, real browser/itch iframe, and fullscreen desktop interaction are NOT verified. Keep this entry open until release acceptance passes.
--- ENTRY 26 : release engineering and verification ---------------------------
IN PROGRESS (2026-12-13)
  - Selected the newest desktop Stage B/C source and synchronized it to the workspace after making checkpoint backups; current test_b.py passes beyond wave 12 through wave 14 with Echo wave 5 and Architect wave 10. The prior wave-1 timeout note was stale for this supplied test.
  - Fixed title-panel button containment and removed the false selected highlight from the first supply card. A real desktop title inspection exposed a first-click audio bug: the unlock gesture also muted sound. The click handler now preserves the first unlock; test_b.py verifies first-click enable and second/third-click mute/unmute.
  - Added tools/patch_pygbag_loader.py and its idempotence test. A clean pygbag 0.9.3 build completed; the loader patch retains the real download progress element and adds LAST ECHO branding and readable startup-error/reload UI.
  - py_compile, test_release.py, test_stage_a.py, test_stage_bc.py, test_b.py, and test_pygbag_loader.py passed. A visible desktop launch stayed open for five seconds without a captured exception.
  - Browser execution/audio/fullscreen and itch embedding remain unverified because browser UI access is unavailable in this session. No live leaderboard POST or Vercel deployment was performed in this entry; keep release acceptance IN PROGRESS.
--- ENTRY 27 : browser audio gesture lifecycle -------------------------------
IN PROGRESS (2026-12-14)
  - Browser SoundBank now defers SDL mixer initialization until the first input gesture; desktop startup remains eager. Status stays at CLICK TO ENABLE AUDIO until that attempt, and initialization failures remain visible/retryable.
  - Added regression coverage for deferred setup, a gesture-time initialization failure, and a successful retry. test_b.py passed through wave 14; py_compile, test_release.py, test_stage_a.py, test_stage_bc.py, and test_pygbag_loader.py passed.
  - Browser audio audibility is not verified. A real Pygbag preview still reports a WebAssembly RuntimeError: divide by zero after starting a run; instrumented files are available, but the desktop browser inspection bridge stopped responding before a Python source line could be captured. Do not mark the browser/release accepted.
--- ENTRY 28 : clean browser smoke checkpoint -------------------------------
IN PROGRESS (2026-12-14)
  - Opened the clean preview in Edge, clicked through the Pygbag start prompt, and observed the title screen followed by active Wave 1 gameplay for at least five seconds. The earlier divide-by-zero failure did not reproduce in this check; this is a short smoke test, not a long-run acceptance test.
  - The live HUD displayed AUDIO UNAVAILABLE after the click gesture. Browser mixer initialization is still failing in the real preview despite the deferred setup and retry test; capture the actual audio_error before changing mixer behavior. Browser sound and mute acceptance remain open.
  - No runtime exception was visible in the short run. Preview only; no production promotion and no source behavior change. Python/headless suite results are from the preceding checkpoint.
--- ENTRY 29 : browser audio error diagnostics --------------------------------
IN PROGRESS (2026-12-14)
  - Kept mixer initialization unchanged and exposed its caught exception through the temporary HUD diagnostic and window.__le_audio_error.
  - py_compile, test_b.py (wave 14), test_release.py, test_stage_a.py, test_stage_bc.py, and test_pygbag_loader.py all passed.
  - Diagnostic preview dpl_7pKY4MxV4goA8QxLcqDkHBU6kVo1 is READY; root/APK/archive return HTTP 200 and packaged main.py matches source. Local CUA was unavailable and policy blocked launching a second Edge debug session, so no browser exception value was captured yet.
  - Diagnostic instrumentation is temporary and not release acceptance; no production deployment occurred.
--- ENTRY 30 : remove internal Director debug text ----------------------------
IN PROGRESS (2026-12-14)
  - Removed raw Director plan and threat-budget labels from wave introductions; adaptive wave composition and threat budgets are unchanged.
  - py_compile, test_b.py (wave 14), test_release.py, test_stage_a.py, test_stage_bc.py, and test_pygbag_loader.py all passed after the change.
  - Browser layout/fullscreen checks remain unverified; no browser DOM interaction was available in this session.
--- ENTRY 31 : early browser audio diagnostics -------------------------------
IN PROGRESS (2026-12-14)
  - Initialize window audio globals before pygame/Game/SoundBank; publish mixer lifecycle, format, channel, unlock, mute, retry and exception state.
  - Avoid querying the browser mixer before the first genuine input. test_b.py verifies deferred failure/retry and diagnostic values; all release suites pass.
  - Browser audio output remains unverified pending the new preview.
--- ENTRY 32 : adaptive effects and presentation hardening --------------------
BUILT (2026-12-16)
  - Added smoothed frame-time-based particle density scaling; gameplay logic, hitboxes, enemy counts and MAX_* caps are unchanged.
  - Reused the desktop smoothscale destination surface while the viewport size is stable, avoiding a fresh presentation surface each frame.
  - Cleared stale queued leaderboard submissions after request/response failure; scores remain in local persistence.
  - Wrapped the main loop in try/finally so pygame.quit() runs on normal exit and uncaught exceptions; added adaptive FX percentage to the optional FPS/debug overlay.
  - Browser audio remains unverified; weapon balance, enemy behavior and the Neon request protocol were not changed.
--- ENTRY 33 : baseline restoration and Stage M start -------------------------
BUILT (2026-12-16)
  - Rebuilt the single-file source from the Stage-B/C snapshot: full AI HANDOFF LOG, CONFIG/HELPERS/DATA/AUDIO/ENTITIES/WORLD/LEVEL/GAME/MAIN sections, async contract intact (asyncio.run(main()) is the last line); backup main_backup_M.py.
  - Fixed three reconstruction slips caught by the test suite: HUD killed->kills wave progress, ULT meter -> RAIL rail-charge meter, and a missing shop_selected attribute; no gameplay/balance changes.
  - test_b.py (21), test_release.py (6), test_stage_a.py (6+1 skip), test_stage_bc.py (11+2 skips) all pass with real pygame-ce 2.5.8 headless; 5 s real-loop smoke clean; 40-enemy heavy-FX profile 5.03 ms mean / 5.60 ms p95. Real visible window and browser are NOT RUN in this sandbox.
--- ENTRY 34 : S1 collision and line-of-sight core ----------------------------
BUILT (2026-12-16)
  - One ground-plane convention documented (z visual only); segment-vs-circle and slab segment-vs-AABB primitives; Game.raycast(x0,y0,x1,y1,radius,mask) with shot/los/move masks returns earliest hit point + normal, optional entity circles.
  - Obstacle taxonomy: SOLID (wall/barrier/pillar), COVER low walls (block shots+movement, not LOS), DESTRUCTIBLE crates hp30 and explosive barrels hp12 with sparks, crack overlay, debris, LOS-gated blast on death, fading scorch decals (MAX_DECALS 48); bullets and enemy shots now sub-step at PROJ_SUBSTEP 9 px with swept segment tests (no tunnelling at dt 0.05/820 px/s), enemy hits use ground footprints (BULLET_Z mismatch fixed), fire origin raycasts shoulder->muzzle so hugging a wall impacts it instead of spawning through, beam/railgun/arc hops and sniper shots are LOS-gated, and bomber/bomb/explosive-elite explosions use Game.blast (LOS from blast center).
  - New numbers: crate hp 30, barrel hp 12, barrel blast r115 dmg34 (player 16), PROJ_SUBSTEP 9, MAX_DECALS 48; sounds wall_hit and smash added. test_s1.py added (16 checks: tunnelling sweep, point-blank, hitscan LOS, arc LOS, explosion LOS, sniper wall stop, swept dash move, destructibles).
  - py_compile + test_b(21)+test_release(6)+test_stage_a(7)+test_stage_bc(13)+test_s1(16) all pass headless (real pygame-ce 2.5.8); 5 s loop smoke clean; 40-enemy heavy-FX profile 5.73 ms mean / 6.52 ms p95 (was 5.03 / 5.60); real visible window NOT RUN in this sandbox.
--- ENTRY 35 : S2 navigation, steering and spawn gates ------------------------
BUILT (2026-12-16)
  - NavGrid (20 px cells, clearance classes S=14 / L=30, hazard cost 40): dirty-flag rebuild (0.67 ms) on arena/destructible/barrier changes, bucket-Dijkstra flow fields to the player recomputed at most every 0.25 s staggered per class and only when the player changes cell (1.1-1.4 ms after merging the flow-direction pass into relaxation via parent links), A* (cap 400 nodes, <=2 requests/frame, queue cap 12) for targeted paths, plus 64 px spatial-hash separation replacing the O(n^2) loop.
  - Steering: flow-field blend (0.75) with direct-chase raycast shortcut (<620 px clear), 3-whisker wall avoidance, turn-rate limit 9 rad/s, melee-token orbiting; attack tokens cap melee attackers at 3+min(3,wave//6) within 260 px and ranged shooters (spitter/sniper) at 3; stuck rescue (<25% progress over 0.6 s) sidesteps and calls nearest_free (counts in nav_stats/F3 debug); spawn gates on the arena rim require dist >= 260, no hazard, outside the player's fire lane (0.12 rad) and nav-reachable at S.
  - Root-cause fixes: raycast AABB test inflated the box while SHIFTING the segment by -radius (phantom hits up to a radius away diagonally) -> now inflates the box only; Dijkstra corner-cut check used wrong-sign indices (IndexError at grid edges, wrong neighbors) -> cur+dc / cur+dr*cols.
  - test_s2.py added (12 checks: connectivity flood-fill at both clearances for all 4 arenas, flow reaches every walkable cell, flow_dir aims at player, gate distance/solid/reachability, A* around a wall, queue budget, token caps, spitter gating, stuck rescue in an enclosed pocket, enemy behind a wall reaches the player). py_compile + all six suites (21+16+12+7+13+6) pass headless with real pygame-ce 2.5.8; 5 s loop smoke clean; 40-enemy heavy-FX profile 6.12 ms mean / 6.76 ms p95; visible window and browser NOT RUN.
--- ENTRY 36 : S3 enemy state machine, RAVAGER, mini-boss ---------------------
BUILT (2026-12-16)
  - Shared state layer (EST_IDLE/DETECT/PURSUE/ATTACK/REPOS/STUN/DEAD): per-kind detection ranges with LOS throttled to every 3rd frame per enemy, 0.18-0.42 s reaction delay (0.15x speed), 2 s memory of the last known position, DETECTING hesitates, IDLE drifts at 0.45x; the if-chain in Enemy.update is now a per-kind behaviour table BEHAVIOURS (methods _bh_* returning wx,wy,sp) with the movement/stuck/charge-wall code shared in _finish_move.
  - Behaviours: STALKER intercepts with lead=min(dist/speed,0.6)*player velocity and packs flank laterally beyond 200 px; BRUTE charges only through a raycast-clear lane (drawn dashes), charges are committed (no avoidance) and a blocked charge STUNs 1.2 s with wall impact FX; RANGER (spitter) needs LOS to fire, holds a reserved ring spot at 280 px (hysteresis 0.5 s), strafes in-ring, retreats below 210; MARKSMAN (sniper) tracks the player for 0.7 s then locks the angle 0.35 s before firing; PHANTOM validates blink landings (solid + LOS, 5 candidate angles) and is vulnerable (1.5x damage) for 0.6 s after landing; RAVAGER is NEW (hp 44, speed 96, dmg 13, cost 3, wave 5+, points 40): serpentine + burst dashes (2.1x, 0.35 s) and a telegraphed 3-hit combo (0.3 s wind, 13 dmg each, 0.7 s retreat, flips flank side); heavy hits (>=26 dmg) stun 0.35 s.
  - Mini-boss: waves 7 and 13 spawn one elite BRUTE with an armor plate (70+wave*4 hp, absorbs all damage until broken, break = 0.8 s stun + FX + smash sound, 1.35x HP, +4 coins, guaranteed heart, 2x points); ENEMY_NAMES display names added; nav stuck/repath/rebuild counts shown in the F3 debug line.
  - test_s3.py added (13 checks: idle->detect->pursue, 2 s memory, stun halt, brute lane refusal, charge + wall stun, ranger LOS gating, spot reservation, marksman track/lock, phantom landing validity, ravager combo/retreat, plate absorption, heavy stun, vuln window). py_compile + all seven suites (21+16+12+13+7+13+6) pass headless with real pygame-ce 2.5.8; 5 s loop smoke clean; 40-enemy heavy-FX profile 6.28 ms mean / 6.59 ms p95; visible window and browser NOT RUN.
--- ENTRY 37 : S4 arena redesign, destructibles and ambience -------------------
BUILT (2026-12-16)
  - Rebuilt all four sector layouts as readable battlefields with a central lane structure, flank routes, chokepoints, 3-4 cover pieces, 1-2 hazard zones and 1-2 destructible clusters (crates 34x30 hp30 + explosive barrels 22x22 hp12) per sector: Foundry approach (1-5), Reactor ring (6-10), Depot rows (11-15), Kill box (16-20); layouts are keepout-aware (player spawn, arena center x2, spawn lanes) and verified fully connected at BOTH nav clearances by flood fill (test_s2 extended pass).
  - Nav fixes found by the new layouts: A* diagonal corner rule used wrong indices (cur-dc*cols -> cur+dc / cur+dr*cols, also fixed an IndexError at grid edges) and its node cap 400->900 (long detours around lane walls exceeded 400 pops); flow_dir now falls back to the best walkable cell within 4 cells when the enemy stands inside conservatively padded blocked cells, so enemies near/in cover keep a valid route instead of grinding walls.
  - Cached-floor industrial wear (oil stains, cracks, scorch, seeded per theme), back-wall machinery silhouettes, and STEAM_VENTS decor grilles emitting capped cheap steam particles (1 per 0.3 s, gated by fx_quality and MAX_PARTICLES-6); Fixed a real pre-existing bug: reset_world cleared destructibles while build_arena early-returned on an unchanged arena, making crates/barrels indestructible after every new_run.
  - test_s4.py added (6 checks: per-arena composition rules, destructible hp/explosive flags, spawn/center clearance, 4-theme floor determinism, vent particle cap and fx gating). py_compile + all eight suites (21+16+12+13+6+7+13+6) pass headless with real pygame-ce 2.5.8; 5 s loop smoke clean; 40-enemy heavy-FX profile 6.32 ms mean / 6.72 ms p95; visible window and browser NOT RUN.
--- ENTRY 38 : S5 THE ARCHITECT boss rebuild -----------------------------------
BUILT (2026-12-16)
  - Architect is now a data-driven state machine (INTRO/SEARCH/ATTACK with TELEGRAPH->WINDUP->ACTIVE->RECOVERY/DEFENSIVE/ENRAGED/STAGGERED/DEFEATED) over the BOSS_ATTACKS table: HEAVY STRIKE 22 dmg r150 slam, SHOCKWAVE 18 expanding ring, BARRAGE 12 (fan, spiral in P2+), CHARGE 24 with lane telegraph (wall OR arena-border hit = STAGGERED 2.0 s at 1.5x damage taken), DENIAL 14 (5 dynamic hazard zones r70 for 4 s with a guaranteed safe band), SUMMON (2 adds, cap 6/run); selection never repeats the last attack, weights by range, P3 telegraphs scale to a 0.45 s floor and P3 chains 45% combos.
  - Phases: P2 at 66% = DEFENSIVE segment (shield blocks all damage, 2 destructible power conduits hp 60 placed clear of solids/player; destroy both within 10 s = STAGGERED 2 s at 2.0x damage, fail = ENRAGED 6 s with faster attack cadence), P3 at 33% = red overload look with arcing electricity; entrance 2.5 s letterbox + banner + frozen enemies + protected player + descending boss; top-center boss HP bar with 33/66% phase ticks and shield/stagger captions.
  - Defeat: kill_enemy intercepts the architect into a 3 s DEFEATED sequence (staged explosions, 1 s 0.35x slow-motion, white flash) ending in a coin shower + guaranteed heart + power pickup + 1500xmultiplier bonus before the normal wave-clear flow; dynamic denial zones plug into hazard_at (nav cost) and draw telegraph/active states; kill_enemy conduit pops now burst with FX.
  - test_s5.py added (11 checks: table integrity, intro freeze/descent, defensive success+failure, P3 transition + telegraph floor, telegraph-before-damage order, wall/border charge stagger, dynamic hazard damage + cap, defeat rewards/cleanup, wave-20 run, echo boss regression). py_compile + all nine suites (21,16+1skip,12,13,6,11,7+1skip,13,6) pass headless with real pygame-ce 2.5.8; 5 s smoke clean; 40-enemy heavy-FX profile 6.37 ms mean / 6.73 ms p95 (S4: 6.32/6.72); visible window and browser NOT RUN.
================================================================================
--- ENTRY 39 : S6 wave schedule and combat feedback ---------------------------
BUILT (2026-12-16)
  - Wave 1-12 introduction schedule documented in build_wave: 1 crawlers only, 2 +BRUTE, 3 +RANGER, 4 +BOMBER, 5 +RAVAGER, 6 +SPLITTER, 7 +SHIELDER, 8 elite modifiers, 9 +PHANTOM, 11 +MARKSMAN, 12 full recombination with all Director weights; early budget softened to 6+wave*4 (wave 1 = 10 crawlers, was 8+wave*4/12) - balance number change logged.
  - New generated cues: telegraph (boss attack windups + BRUTE charge wind), boss_death (defeat sequence), barrel (explosive barrels now distinct from bomber via a blast cue parameter); damage numbers already respect the settings toggle; impact sparks, hit-stop, per-weapon muzzle flash and setting-scaled shake were verified present from S1/S3/S5.
  - Root fix: enemy LOS throttle now uses per-enemy est_t instead of global game.t - detection previously only sampled when the shared random stream made los_ph line up with a frozen game.t (exposed by test_s3 after the budget change shifted the stream).
  - py_compile + all nine suites (21,16+1skip,12,13,6,11,7+1skip,13,6) pass headless with real pygame-ce 2.5.8; 5 s smoke clean; 40-enemy heavy-FX profile 6.49 ms mean / 8.02 ms p95 (single run, re-measured in S7); visible window and browser NOT RUN.
================================================================================
--- ENTRY 40 : S7 performance, tests and docs ---------------------------------
BUILT (2026-12-16)
  - test_s7.py added (4 checks: wave-20 boss 66%/33% thresholds with defensive segment + stagger reset, boss defeat progressing into the shop with kill accounting, NavGrid rebuild < 2 ms measured, melee attackers within 90 px stay at the 3+min(3,wave//6) token cap).
  - pygbag 0.9.3 --build packed a clean main.py-only folder (exit 0, build/web produced, server never started). 40-enemy heavy-FX profile across 3 runs: 6.36-6.58 ms mean / 6.85-8.32 ms p95 (S4 pre-S5: 6.32/6.72); nav rebuild and per-frame AI are inside the 3 ms/2 ms budgets, frame time is dominated by cached-surface blitting.
  - ROADMAP.md rewritten to the Stage M result (architecture, files, known issues); HANDOFF.md progress list closed out for S1-S7; MAP comment refreshed with exact section lines. All ten suites (21,16+1skip,12,13,6,11,4,7+1skip,13,6) pass headless with real pygame-ce 2.5.8; 5 s smoke clean; visible window, browser and itch embedding NOT RUN in this sandbox.
--- ENTRY 41 : Stage R1/R2 - 16:9 layout at central resolution ----------------
BUILT (2026-12-16)
  - Central resolution block: LOGICAL_W/H = 1280x720 (S=W/960, SY=H/640, sx()/sy()), arena derived by proportion (AX 66..1213, AY 126..679) with sector layouts auto re-mapped via arena_map_x/y; SPRITE_* / SHOULDER_DY / GUN_LEN scale from new BASE_* constants.
  - Scaled with S/SY: HUD panels/bars/weapon tiles/boss bar/banners, shop cards, title art/menu/badge, pause rects, death+name+leaderboard rows, settings panel rows/sliders/bindings, crosshair, vignette, lamp cones/streaks/bands, front rim, corner pillars, steam vents, glow/pool/shadow/font helpers; window min-size clamps scale too.
  - Root fix: boss CHARGE border trigger now uses clamp_arena displacement (trapezoid-aware) instead of the flat AX0+r test that 16:9 broke. Tests updated deliberately: test_stage_a sprite contract (BASE_* scaled), test_s4 lane probe/barrel width in mapped coords. All 10 suites pass; 40-enemy heavy-FX profile at 1280x720: 7.65 ms mean / 8.87 ms p95 (960x640 pre-R: 6.36-6.58/6.85-8.32). Real 1920x1080 window, browser: NOT RUN in sandbox.
--- ENTRY 42 : Stage R3 - window, mapping and web canvas ----------------------
BUILT (2026-12-16)
  - Desktop window now opens at 1920x1080 clamped to get_desktop_sizes (aspect kept, letterbox/RESIZABLE and F11 fullscreen unchanged); emscripten keeps the logical 1280x720 canvas.
  - pygbag loader CSS moved from 3:2 (150vh/66.6667vw) to 16:9 (177.7778vh/56.25vw, aspect-ratio:16/9) including the fullscreen variant; fullscreen button untouched.
  - viewport()/logical_point and relative-mouse rel scaling were already size-generic (verified by smoke frames); tools/patch_pygbag_loader.py is not part of this repo (NOT RUN here). Suites re-run OK.
--- ENTRY 43 : Stage R4 - tests, native profile and docs ----------------------
BUILT (2026-12-16)
  - test_r.py (11 checks, real pygame-ce headless): UI screens + text-rect bounds at 1280x720 AND native 1920x1080, mouse mapping round trip at 5 window sizes, muzzle/foot anchor contract, all four arena layouts flood-fill connected at both clearance classes in both resolutions, native scripted run past wave 4.
  - Native 1920x1080 (LOGICAL switched, then reverted): 11.07 ms mean / 12.48 ms p95 (40 enemies, heavy FX) vs 7.65 / 8.87 at 1280x720 -> default stays 1280x720 per the <8 ms rule. pygbag 0.9.3 --build packed a clean main.py-only folder (server never started). All 11 suites pass; real visible window and browser NOT RUN in this sandbox.
  - viewport_for/logical_point_for moved to module level for testing; ROADMAP.md and HANDOFF.md updated to the Stage R state. Snapshots main_stage_R_1..R_4.
--- ENTRY 44 : Overhaul Step 1-2 - probes, AI debug tooling, Ravager flanks ---
BUILT (2026-12-16)
  - Step 1: full 11-suite regression green; new test_step1.py (5 checks): 120-dash barrage stays inside arena/solids at dt cap, 40-enemy crowd never squeezed out of bounds over 900 frames, no bullet tunneling through any wall type from random angles, Q cycles only owned weapons, remapped dash key fires. No bugs found.
  - Step 2: F3 AI overlay (walkable grid dots, flow-field arrows, A* path polylines, per-enemy state labels, green/red player sight lines); F9 jumps to the wave-10 Architect fight; Ravagers now claim shared flank cells (~90 deg, 190-250 px, hysteresis 0.6 s, released under 200 px or on stun) so packs spread instead of queueing; test_step2.py (4 checks) all pass.
  - Perf sweep (update+draw, headless, wave-8 arena): 10 enemies 4.21/4.84 ms, 30 enemies 5.17/5.57 ms, 60 enemies 6.88/8.70 ms mean/p95 - inside the 60 FPS budget. All 13 suites pass. Browser measurement NOT RUN here.
--- ENTRY 45 : Overhaul Step 3 - button states and HUD layout ------------------
BUILT (2026-12-16)
  - ui_button now takes hover/pressed: hover lifts fill+border and brightens the label, pressed darkens and nudges the label 2 px; keyboard focus stays the selected state. Wired into title and pause menus (hover suppressed while the field guide is open).
  - HUD rearranged per spec: HP+shield top-left, wave/left/progress/score/streak cluster right of it, coins top-right, weapon tiles (owned only, no gaps) and DASH/RAIL cooldown tiles bottom-right; the arena center stays clear. Boss bar and banners unchanged.
  - test_r UI text-bounds pass at both resolutions; screenshots audit/15_step3_hud.png and 16_step3_title_hover.png. Small windows stay readable because the whole 1280x720 canvas letterbox-scales.
================================================================================

--- ENTRY 46 : dedicated boss foundry arena (Step 4) -------------------------
BUILT (2026-12-16)
  - Added a fifth red "Architect's gate" arena (index 4) selected on waves 10/20: open center for the boss, symmetric low cover on all four diagonals, twin side pillars, destructible clusters, no static hazards (the boss brings its own denial zones); banner name THE FOUNDRY - ARCHITECT added.
  - Sector-4 chain restructured to elif index == 3 with the boss arena as the final else; flood fill confirms full connectivity at both nav clearance classes (1074/1074 S, 851/851 L); screenshot audit/17_step4_boss_arena.png committed.
  - All 13 suites pass; test_stage_bc and test_s4 theme-count expectations updated 4 -> 5 for the new arena. Visible desktop window and browser NOT RUN this entry.
================================================================================

--- ENTRY 47 : Step 5 balance and tuning telemetry ---------------------------
BUILT (2026-12-16)
  - Rebalanced to the approved percent-of-player table (player 100 HP, PLAYER_SPEED 235): STALKER 100hp/90%/10dmg, RANGER 70/75%/12, RAVAGER 90/105%/12, BRUTE 300/55%/30, PHANTOM 80/95%/15; derived: SPLITTER 60/85%/10, BOMBER 50/92% (blast unchanged 26), SHIELDER 180/65%/18, MARKSMAN 40/60%/20 per shot; bosses unchanged.
  - Wave budgets fixed 6/8/12/15/12/20/24/28/20 for waves 1-9 (5 and 9 breathers), boss on 10, waves 11+ cycle +5; costs STALKER1 RANGER2 RAVAGER2 BRUTE4 PHANTOM3 (BOMBER2 SPLITTER2 SHIELDER4 MARKSMAN3); first waves per spec (brute 6, phantom 7, shielder 8); melee tokens already start at 3; brute charge telegraph 0.6 s >= 0.5 s rule.
  - Added [LE-TUNE] stdout telemetry (wave time, damage taken, death cause) on clear and death; clamp_arena top margin now radius-aware (fast crowds stay in bounds); test_s3 wall extended to span the arena (faster STALKER legitimately outflanked the old partial wall). All 13 suites pass; 40-enemy profile 7.52 ms mean / 8.62 p95; visible window and browser NOT RUN.
================================================================================

--- ENTRY 48 : gameplay recovery — measured TTK, HP baseline, real-input tests -
BUILT / FIXED (2026-12-16)
  - Diagnosed wave-1 unwinnable with a faithful polled-input probe (the game reads get_pressed/get_mouse state, which headless tests never exercised): pistol vs one Stalker measured 16 shots fired, 10 hits (62%), 10.0 dmg/hit, 4.14 shots/s, 3.9 s TTK — no registration bug; the 7-13 s in-wave TTK was pure HP-vs-damage mismatch.
  - Restored ordinary enemy HP to the main-branch baseline (crawler 14, brute 80, spitter 24, bomber 34, splitter 46, shielder 72, phantom 34, sniper 30, ravager 44); speeds/damages/costs keep the Step-5 table; weapons untouched; bosses unchanged (echo 420, architect 620).
  - Added test_input.py (10 checks): drives polled keyboard/mouse through the real loop with no auto-kill and no healing — ENTER starts a run, best-play bot clears wave 1 < 45 s and survives, held fire produces bullets, WASD/diagonal/30-vs-60-FPS distance, real SPACE keydown dashes, invulnerable player never enters solids or leaves bounds in all 5 arenas, enemies path around a wall to the player, a still player in a swarm dies into DEAD. All 14 suites pass; 40-enemy profile 7.65 ms mean / 8.82 p95; post-fix bot clears waves 1-4 (12-26 s each) and dies to the wave-5 Echo boss. Visible window and browser NOT RUN.
================================================================================

--- ENTRY 58 : S8 balance data and S9 release pass -----------------------------
BUILT (2026-12-17)
  - bot_s8.py drives the REAL polled input path (patched pygame key/mouse, no auto-kill, no keep-alive): pistol vs Stalker TTK = 2 hits, moving kill 1.65 s; hit registration proven with a static target under clear LOS (an earlier 0-hit reading was a bot bug - it fed pygame.mouse.get_pos while the game polls game.mouse_pos). Invulnerable bot clears waves 1-4 (12.6/25.1/30.1/36.2 s, 0/20/6.6/75 dmg); a mortal bot dies on waves 2-4 because it cannot dodge. Balance change: NONE (HP already at baseline; weapons untouched; bosses unchanged).
  - perf_s8.py: 10 enemies 4.99/6.41, 30: 5.65/6.39, 60: 7.30/8.53, Architect 3.33/3.63, Echo 3.13/3.35 ms mean/p95 (240 frames, headless); 40-enemy heavy-FX profile 7.85/8.82 - all under the 16.67 ms budget headless.
  - Release pass: MONSTER_VIEWER_ENABLED=False (F10 cheat off; test_input re-enables the flag locally to keep testing the mechanism), debug text off by default; README.md / CONTRIBUTING.md / docs/ARCHITECTURE.md / docs/BALANCE.md written to describe only what exists; ROADMAP.md + HANDOFF.md addenda. pygbag 0.9.3 --build from a clean main.py-only folder packs build/web (server never started). Vercel preview NOT deployed (no CLI/login in sandbox) - steps in PROGRESS.md. S7 seeded arenas SKIPPED (could-stage). All 20 test suites green; main branch untouched.

--- ENTRY 57 : S6 passives and Mine Layer --------------------------------------
BUILT (2026-12-17)
  - Four stacking passive shop cards (PASSIVES_ENABLED, PASSIVE_MAX=2 each, pool-filtered at cap via card_available): RESONANCE (ghost shots +50%/stack), PHASE DASH (dash damages enemies passed through, once per enemy per dash via p.dash_hit), MOMENTUM (+6%/stack fire rate while moving), SECOND WIND (survives one fatal hit per stack at 35% HP with 1.2 s invulnerability); HUD badge row (RS/PD/MM/SW) above the dash panel.
  - New monster MINE LAYER (minelayer, cost 3, wave 6+, anti-camp Director weight): ENEMY_DEFS/drawers/names/detect/F10 registered, draw_variant dome silhouette, _bh_minelayer keeps 210-320 px and deploys a Mine every 2.6 s; Mine (MAX_MINES=24) arms 0.7 s, blinks, explodes at 6 s fuse or on player proximity via the LOS-gated blast (92 px, 22 player / 26 enemy); mines cleared on wave clear, shop open and F9.
  - test_auto_s6.py: 12 checks (cards+caps+pool filter, second-wind survive-then-die, momentum only while moving with exact cooldowns, phase-dash once-per-enemy per dash x2 dashes, resonance ghost dmg 0.5->1.0x, HUD badges, minelayer registration incl. build_wave, deploy+cap+draw, proximity blast, fuse blast vs stunned brute, clears). All 20 suites OK; profile 7.85 ms mean / 8.82 p95 (headless, 40 enemies).

--- ENTRY 56 : S5 Ricochet Rifle ----------------------------------------------
BUILT (2026-12-17)
  - Audited existing weapons (pistol/scatter/beam/arc/railgun all data-driven and tested); added ONE new weapon: ricochet dict in WEAPONS (cooldown .55, dmg 9, speed 760, bounces=2, magenta), appended to WEAPON_ORDER, shop card (base 16) and a shoot_ricochet SoundBank spec.
  - Bullet gains bounces (default 0); on raycast wall hit with bounces>0 and kind in OB_SOLID the velocity reflects about the hit normal, the bullet is placed 3 px inside along the normal, substep vector is recomputed, and a wall_impact fires; cover/destructibles still end the shot and the arena-boundary check still kills bullets that leave the trapezoid. fire() assigns bounces from the weapon dict; ghost/echo shots keep 0 bounces.
  - HUD weapon card slots now use slot_w = min(sx(74), (cw_ - sx(24)) / len(owned)) so six owned weapons fit; test_auto_s5.py: 8 checks (data shape, no-bounce default, reflect off solid wall without crossing, dies on third contact inside a two-wall corridor, cover does not reflect, shop_pick grants + selects it, HUD fits 6 slots, arena boundary still kills). test_b weapon-order count updated 5->6 deliberately; all 18 suites OK; profile 7.88 ms mean / 8.61 p95 at 40 enemies (headless).

--- ENTRY 55 : S4 Echo ghost player ability ----------------------------------
BUILT (2026-12-17)
  - New ECHO player ability (flag ECHO_ABILITY_ENABLED, separate from Echo enemies): records (t,x,y,aim,weapon) every frame plus a shot record in fire(), keeps a rolling 4.5 s buffer; E (rebindable keybinds['echo'], settings row 18) replays the last 4 s via the time-based Playback class (spec API: step returns all due frames so no shot is skipped) at 50% damage with a pale bullet tint; hitscan weapons are not replayed as ghost shots.
  - Ghost: pulsing ring + aim draw under effects, HUD ECHO panel with key + 12 s cooldown fill + ACTIVE, taunt pulls up to 4 enemies that have lost sight of the player (their last-known position becomes the ghost; bosses/Echo enemies excluded), ghost shots respect MAX_BULLETS and walls, nothing picked up, shots never re-recorded; cleared on death/restart/arena change and frozen by pause (tick lives in update).
  - test_auto_s4.py: 8 checks (identical shot count + path at 30/60/144 FPS, 50% damage, wall/cap respect, cooldown + bound key, taunt pulls lost crawlers, boss ignores taunt, restart/arena clears, HUD + 8-binding settings row draws). All 17 suites pass.

--- ENTRY 54 : S3 directional damage indicator -------------------------------
BUILT (2026-12-17)
  - Damage edge flash is now directional: hit_player records the attacker angle and the draw pass renders four screen-edge bands whose width and brightness scale with the attacker direction (the side the hit came from glows hardest); respects the reduce-flashes and flash settings; non-directional fallback kept for legacy paths.
  - Heavy-attack telegraph floors re-verified in test_auto_s3.py (brute wind 0.6 s, bomber fuse 0.65 s, all BOSS_ATTACKS telegraphs >= 0.45 s P3 floor); combat feel inventory (hit flash, sparks, hit-stop, damage numbers, low-health pulse, wave banner, boss phase marks, pickup/cooldown feedback, per-kind silhouettes, shake/flash settings) audited as already present from earlier entries.
  - test_auto_s3.py: 4 checks (right-hit glows right >2x left, top-hit glows top >2x bottom, reduce-flashes disables the indicator, telegraph floors). input/b/s5 regressions OK.

--- ENTRY 53 : S2 UI design system ------------------------------------------
BUILT (2026-12-17)
  - Palette unified to the session spec (bg 10,16,28 / panel 18,28,46 / line 52,78,110 / player cyan 40,215,240 / reward 255,205,70 / danger 255,92,58 / ok 90,220,140) with shared PAD/GAP/RADIUS=16/10/8 now used by ui_panel and ui_button; GOLD is the single reward color.
  - Shop rebuilt to mockup A3: ARMORY header, diamond coins, one shop_card_rect(i) source shared by drawing AND clicking, mouse click buys (affordable) or refuses with a message, hover moves the selection with lift + CLICK OR [n] TO BUY / TOO EXPENSIVE hints, rarity strip, key badge, weapon/passive icon, up to 3 effect lines, pill price with affordability border.
  - test_auto_s2.py: 13 checks (3 card rects no-overlap/on-screen, click buy advances the wave and costs coins, unaffordable click refuses, hover selection, [2] buys, pause 5 buttons no-overlap and all clickable paths RESUME/SETTINGS+ESC/QUIT verified, title rects no-overlap, all screens draw). Regression: input/b/stage_bc/release/r/s5/s7 all OK. Screenshots audit/27_shop_s2.png + 28_pause_s2.png committed (not viewed; analysis 403).

--- ENTRY 52 : Stage 1 HUD rebuild, aim-line origin, separation --------------
BUILT / FIXED (2026-12-17)
  - HUD rebuilt to mockups/A1_hud.png: INTEGRITY panel top-left (green bar, red damage trail, segment ticks, shield meter), WAVE + live ENEMIES count + labeled 14-segment progress bar top-center, SCORE/STREAK/coins-in-one-panel top-right (yellow diamond), weapon card bottom-right (name+MK, AMMO INF, cooldown ring, numbered slots showing owned weapons, name auto-shrinks so PISTOL MK3 / RAILGUN MK3 always fit), DASH (with its bound key) and RAIL HOLD LMB bottom-left; pulsing cyan ground ring under the Warden.
  - Laser/bullet origin root cause fixed: aim_ray now lives in the SHOULDER frame — (sx,sy) is the DRAWN gun tip (shoulder + aim*gun length, identical math to draw_gun), bullets spawn at its ground projection (tip y + BULLET_Z), and wall reach is probed along the VISUAL path (solid_at at BULLET_Z below the ray, 8 px march + 5-step bisection) capped at the cursor distance, so the line starts at the gun and ends exactly at the crosshair even on steep-down aims.
  - ENEMIES label now shows alive + pending (old LEFT x could contradict the debug count); separation widened: hard solve at 0.95x radii plus a 1.45x soft repel (0.16 factor) so stacked packs spread instead of clumping.
  - test_input.py grown to 25 checks (HUD labels/no LEFT/no FPS by default, ENEMIES=alive+pending, laser origin above the feet and nothing past the crosshair on a steep-down aim, stacked-enemy separation spread). All 14 suites pass; profile 7.88 ms mean / 8.57 p95; pygbag --build packs clean. Visible window, fullscreen and browser NOT RUN; screenshots audit/25_hud_wave1.png + 26_hud_boss.png committed for owner review.

--- ENTRY 51 : elite speed cap and viewer release gate -----------------------
BUILT (2026-12-16)
  - Fast elites no longer reach 1.32x player speed: ELITE_FAST_CAP=0.88x BAL_PLAYER_SPEED clamps them after the elite multiplier (owner request: below 90%); telegraphed Brute/Ravager charges keep their exemptions.
  - F10 monster viewer is gated behind MONSTER_VIEWER_ENABLED (CONFIG); it MUST be flipped to False for any public/release build because it is a dev cheat (free spawns + invulnerability).
  - test_input.py 21 checks still pass with both changes.

--- ENTRY 50 : Part A playtest fixes (aim line, pause draw, monster viewer) --
BUILT / FIXED (2026-12-16)
  - Laser sight rebuilt on Game.aim_ray(): origin is the VISIBLE muzzle (ground muzzle gy-BULLET_Z), direction muzzle->cursor (shoulder->cursor fallback when the cursor is nearer than the muzzle), end at min(wall raycast reach, cursor distance) with a wall-impact glow; fire() consumes the same aim_ray so line and bullets share origin and direction. Pixel-diff verified in 5 directions (up/down/left/right/diag): 77-93 px change on the line, 0 px beyond the cursor.
  - Pause menu invisible root cause: Game.draw() never called draw_pause(); it now draws when paused and not in settings, and its labels match the 5 pause_action entries (RESUME/RESTART/SOUND/SETTINGS/QUIT TO TITLE) so every clickable button is visible. Settings and shop verified bright (998/1199 button px).
  - F10 debug monster viewer (PLAY only, not in shop): opens a panel listing all 11 kinds with HP/SPD/DMG, UP/DOWN or W/S select, ENTER/SPACE spawns at a safe offset with clamp+nearest_free under MAX_ENEMIES, F10/ESC closes; the player stays invulnerable (inv>=0.12 s each frame) while it is open. Screenshots committed in audit/ (18-24) for the owner; this session cannot render images (analysis tool 403) so visual claims are pixel-metric only.
  - test_input.py grown to 21 checks: laser/bullet shared geometry, laser ends exactly at the crosshair (pixel diff), pause buttons visible, viewer open/select/spawn/invuln/close. All 14 suites pass; 40-enemy profile 7.25 ms mean / 8.92 p95; pygbag --build packs clean (no server started). Visible window, fullscreen and browser NOT RUN.
================================================================================

--- ENTRY 49 : aim convergence, speed cap, mouse wheel -----------------------
BUILT / FIXED (2026-12-16)
  - Fixed projectile aim: bullets spawned at the muzzle but travelled along the shoulder->cursor angle, so shots visibly landed low (at the legs); they now spawn at the visible muzzle (ground projection, drawn BULLET_Z up) and travel muzzle->cursor, converging within 1 px at 300 px (was ~120 px low). Cursor closer than the muzzle falls back to the shoulder->cursor direction (never backwards through the player); wall-hug raycast still kills the shot at the surface.
  - Speed cause: speed_mult(wave)=1+0.035/wave up to x1.9 stacked on Step-5 base speeds (0.85-1.05x player) pushed crawlers past 100% player speed by wave 3; added ENEMY_SPEED_CAP=0.75x player applied after wave+random multipliers for all non-boss kinds at spawn; telegraphed Brute charge (x3.4), Ravager burst (x2.1) and the yellow fast elite (x1.32) may still exceed it.
  - Mouse wheel switches weapons in PLAY (not paused/settings/shop): up = previous, down = next, wrapping, one step per event; Q and number keys unchanged; single-weapon runs unaffected.
  - test_input.py grown to 17 checks (wheel order/wrap/single-weapon, Q regression, aim convergence, close-cursor, wall-hug, 75% cap at wave 30). All 14 suites pass; profile 7.38 ms mean / 8.04 p95; bot clears waves 1-4 in 21/24/31/29 s; pygbag --build packs clean (no server). Visible window and browser NOT RUN.
================================================================================
================================================================================
"""
# MAP OF THIS FILE (current source line ranges)
# CONFIG: 297-440
# HELPERS: 441-626
# DATA: 627-1094
# AUDIO: 1095-1335
# ENTITIES: 1336-2903
# WORLD/LEVEL: 2904-3688
# GAME and UI: 3689-5921
# MAIN: 5922-6048
# /// script
# dependencies = ["pygame-ce"]
# ///

import asyncio
import array
import math
import sys
import random
import json
import os
import platform

import pygame

# SECTION: CONFIG
# ------------------------------------------------------------------ constants
# ---- Stage R resolution: ONE place to change the logical size.
# Default 1280x720 (16:9), displayed at 1920x1080 (1.5x upscale). Native 1:1 mode:
# change ONLY these constants to LOGICAL_W, LOGICAL_H = 1920, 1080.
LOGICAL_W, LOGICAL_H = 1280, 720
W, H = LOGICAL_W, LOGICAL_H
S = W / 960.0    # layout scale: x positions, UI and sprite sizes (authored for 960 wide)
SY = H / 640.0   # y layout scale (authored for 640 tall)


def sx(v):
    """Scale a size/offset authored for the 960-wide canvas to the logical width."""
    return v * S


def sy(v):
    """Scale a size/offset authored for the 640-tall canvas to the logical height."""
    return v * SY

FPS = 60
TAU = math.tau

# Arena (ground plane). Trapezoid: narrower at the back (top) for a tilted look.
# Arena trapezoid (ground plane), derived from the authored 960x640 proportions:
# the playfield grows with the window while gameplay units keep their world sizes.
AX0, AX1, AY0, AY1 = int(50 * S), int(910 * S), int(112 * SY), int(604 * SY)
INSET = int(40 * S)
WALL_H = int(100 * SY)
ARENA_SX = (AX1 - AX0) / 860.0   # authored arena x span: 50..910
ARENA_SY = (AY1 - AY0) / 492.0   # authored arena y span: 112..604
BARREL_MAX_W = 24 * ARENA_SX     # authored barrel width threshold (crates are wider)


def arena_map_x(x):
    """Map an authored 960x640 arena x onto the current arena trapezoid."""
    return AX0 + (x - 50) * ARENA_SX


def arena_map_y(y):
    """Map an authored 960x640 arena y onto the current arena trapezoid."""
    return AY0 + (y - 112) * ARENA_SY


def map_obstacle(ob):
    """Re-center/re-space an authored sector-layout obstacle for the current arena."""
    kind, x, y, w, h = ob
    return (kind, arena_map_x(x), arena_map_y(y), w * ARENA_SX, h * ARENA_SY)

# Actor sprite contract: every actor body is drawn with its feet at SPRITE_FOOT inside a
# SPRITE_SIZE surface and blitted at (x - SPRITE_FOOT[0], y - SPRITE_FOOT[1]).
# Actor sprite contract (Stage R): sprites are authored at 144x144 with feet at (72,103),
# then cached once at S scale so actors stay proportional to the larger arena.
BASE_SPRITE_SIZE = (144, 144)
BASE_SPRITE_FOOT = (72, 103)
SPRITE_SIZE = (int(144 * S), int(144 * S))
SPRITE_FOOT = (int(72 * S), int(103 * S))
SHOULDER_DY = int(32 * S)   # shoulder height above the feet (matches the Warden body art)
BULLET_Z = int(18 * S)      # visual height of bullets above their ground-plane y
GUN_LEN = {"pistol": int(22 * S), "scatter": int(24 * S), "beam": int(26 * S),
           "arc": int(25 * S), "railgun": int(32 * S)}  # shoulder -> muzzle tip

MAX_ENEMIES = 40
MAX_PARTICLES = 320
MAX_BULLETS = 90
MAX_PICKUPS = 90
MAX_TEXTS = 30
MAX_OBSTACLES = 18
MAX_DECALS = 48
MAX_MINES = 24
HAZARD_DPS = 12.0

# --- S1 collision model -------------------------------------------------------
# ONE coordinate convention: entities live on the GROUND PLANE (x, y). Height (z)
# is visual only (BULLET_Z draws bullets above their ground y; SPRITE_FOOT anchors
# bodies). Every collision test in this file uses ground footprints.
PROJ_SUBSTEP = 9.0          # max projectile travel per collision test (half the
                            # thinnest obstacle, so no bullet can hop a wall)
OB_SOLID = ("wall", "barrier", "pillar")   # blocks movement + projectiles + LOS
OB_COVER = ("cover",)                      # low wall: blocks movement + projectiles, not LOS
OB_BLOCKERS = OB_SOLID + OB_COVER + ("destructible",)  # everything that blocks movement

PLAYER_SPEED = 235.0
DASH_SPEED = 720.0
DASH_TIME = 0.16
DASH_INV = 0.38
DASH_CD = 0.9
HIT_INV = 0.7
MAX_SHIELD = 75
COIN_LIFE = 5.0
HEART_LIFE = 8.0
SHOP_TIME = 5.0
ECHO_ABILITY_ENABLED = True   # S4: player Echo ghost ability (dev flag)
ECHO_ABILITY_WINDOW = 4.0     # seconds of recorded movement replayed
ECHO_ABILITY_CD = 12.0        # cooldown between casts
ECHO_GHOST_DMG = 0.5          # ghost shots deal 50% of the weapon's damage
ECHO_GHOST_TAUNT = 3.0        # seconds the ghost pulls nearby lost enemies
PASSIVES_ENABLED = True       # S6: shop passive cards (stacking passives)
PASSIVE_MAX = {"resonance": 2, "phase_dash": 2, "momentum": 2, "second_wind": 2}
NAME_MAX = 12
PLAYER_NAME_STORAGE_KEY = "last_echo_player_name_v1"
PLAYER_ID_STORAGE_KEY = "last_echo_player_id_v1"
LOCAL_SCORE_STORAGE_KEY = "last_echo_scores_v1"
PLAYER_PROFILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".last_echo_profile.json")
ONLINE_URL = "https://ep-orange-tree-bg4ydijm.apirest.c-9.eu-central-1.aws.neon.tech/neondb/rest/v1/scores"
AUTH_URL = "https://ep-orange-tree-bg4ydijm.neonauth.c-9.eu-central-1.aws.neon.tech/neondb/auth"
SETTINGS_KEY = "last_echo_settings_v1"
SETTINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "last_echo_settings.json")
DEFAULT_SETTINGS = {
    "sensitivity": 1.0, "aim_smoothing": 0, "aim_assist": 0,
    "crosshair": 0, "crosshair_size": 1.0, "crosshair_color": 0,
    "shake": 1.0, "flash": 1.0, "damage_numbers": True,
    "camera_sway": False, "show_fps": False, "colorblind": False, "laser_sight": True,
    "reduce_flashes": False, "master_volume": 0.72,
    "fullscreen": False,
    "effects_volume": 1.0, "music_volume": 0.333,
    "keybinds": {"move_up": pygame.K_w, "move_down": pygame.K_s,
                  "move_left": pygame.K_a, "move_right": pygame.K_d,
                  "dash": pygame.K_SPACE, "pause": pygame.K_p,
                  "weapon_cycle": pygame.K_q, "echo": pygame.K_e},
}
AIM_ASSIST_LABELS = ("OFF", "LOW", "MED", "HIGH")


class Playback:
    """Time-based frame replay (S4 Echo ghost). Frames: [(t, x, y, aim, weapon_or_None)]."""

    def __init__(self, frames):
        self.frames, self.t, self.i = frames, 0.0, 0

    def step(self, dt):
        """Return every frame that became due, so no shot is skipped."""
        self.t += dt
        start = self.i
        while self.i < len(self.frames) and self.frames[self.i][0] <= self.t:
            self.i += 1
        return self.frames[start:self.i]

    @property
    def done(self):
        return self.i >= len(self.frames)
CROSSHAIR_STYLES = ("CROSS", "DOT", "RING", "DYNAMIC")
KEY_LABELS = {pygame.K_w:"W",pygame.K_a:"A",pygame.K_s:"S",pygame.K_d:"D",
              pygame.K_UP:"UP",pygame.K_DOWN:"DOWN",pygame.K_LEFT:"LEFT",pygame.K_RIGHT:"RIGHT",
              pygame.K_SPACE:"SPACE",pygame.K_LSHIFT:"L-SHIFT",pygame.K_RSHIFT:"R-SHIFT",
              pygame.K_p:"P",pygame.K_q:"Q",pygame.K_TAB:"TAB",pygame.K_e:"E"}


def load_user_settings():
    data = {}
    try:
        if sys.platform == "emscripten":
            storage = platform.window.localStorage
            raw = storage.getItem(SETTINGS_KEY)
            if raw: data = json.loads(str(raw))
        elif os.path.exists(SETTINGS_PATH):
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
    except Exception:
        data = {}
    out = dict(DEFAULT_SETTINGS)
    out["keybinds"] = dict(DEFAULT_SETTINGS["keybinds"])
    if isinstance(data, dict):
        for k in out:
            if k != "keybinds" and k in data:
                out[k] = data[k]
        if isinstance(data.get("keybinds"), dict):
            for k, v in data["keybinds"].items():
                if k in out["keybinds"] and isinstance(v, int): out["keybinds"][k] = v
    try:
        out["sensitivity"] = clamp(float(out["sensitivity"]), .3, 3.0)
        out["aim_smoothing"] = int(clamp(int(out["aim_smoothing"]),0,100))
        out["aim_assist"] = int(clamp(int(out["aim_assist"]),0,3))
        out["crosshair"] = int(clamp(int(out["crosshair"]),0,3))
        out["crosshair_size"] = clamp(float(out["crosshair_size"]),.6,1.8)
        out["crosshair_color"] = int(clamp(int(out["crosshair_color"]),0,len(CROSSHAIR_COLORS)-1))
        for key in ("shake","flash","master_volume","effects_volume","music_volume"):
            out[key] = clamp(float(out[key]),0,1)
    except (ValueError,TypeError,OverflowError):
        out = dict(DEFAULT_SETTINGS);out["keybinds"]=dict(DEFAULT_SETTINGS["keybinds"])
    for key in ("damage_numbers","camera_sway","show_fps","colorblind","reduce_flashes","laser_sight"):
        out[key] = bool(out[key])
    return out


def save_user_settings(settings):
    payload = json.dumps(settings, separators=(",",":"))
    try:
        if sys.platform == "emscripten":
            platform.window.localStorage.setItem(SETTINGS_KEY, payload)
        else:
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                f.write(payload)
        return True
    except Exception:
        return False

CYAN = (0, 235, 255)
MAGENTA = (255, 40, 160)
GOLD = (255, 205, 70)
WHITE = (255, 255, 255)
# Interface tokens are separate from arena, weapon, hazard and enemy colors.
UI = {
    "background": (10, 16, 28), "surface": (18, 28, 46),
    "raised": (26, 40, 62), "border": (52, 78, 110),
    "text": (235, 242, 250), "secondary": (130, 150, 175),
    "cyan": (40, 215, 240), "amber": (255, 140, 60), "danger": (255, 92, 58),
    "ok": (90, 220, 140),
}
UI_SPACE = (4, 8, 12, 16, 24, 32)
PAD, GAP, RADIUS = 16, 10, 8  # shared UI layout constants (S2 design system)
CROSSHAIR_COLORS = (CYAN, (255, 220, 80), (255, 100, 170), WHITE)

TITLE, PLAY, DEAD = "title", "play", "dead"


# SECTION: HELPERS
# -------------------------------------------------------------------- helpers
def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def angle_diff(a, b):
    """Signed shortest turn from angle a to angle b, in [-pi, pi)."""
    return ((b - a + math.pi) % TAU) - math.pi


def smooth_angle(current, target, dt, smoothing):
    """Advance along the shortest angular path with frame-rate independent easing."""
    if smoothing <= 0:
        return current + angle_diff(current, target)
    rate = 5.0 + clamp(float(smoothing), 0.0, 100.0) * 0.2
    k = 1.0 - math.exp(-rate * max(0.0, dt))
    return current + angle_diff(current, target) * k


def lerp(a, b, t):
    return a + (b - a) * t


def mix(a, b, t):
    t = clamp(t, 0.0, 1.0)
    return (int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t), int(a[2] + (b[2] - a[2]) * t))


def shade(c, k):
    return (min(255, int(c[0] * k)), min(255, int(c[1] * k)), min(255, int(c[2] * k)))


def arena_x(y):
    """Left/right walkable x at ground y (arena is a trapezoid)."""
    t = clamp((y - AY0) / (AY1 - AY0), 0.0, 1.0)
    ins = INSET * (1.0 - t)
    return AX0 + ins, AX1 - ins


def segment_circle(x0, y0, x1, y1, cx, cy, r):
    """Earliest t in [0,1] where the segment comes within r of (cx,cy); None if clear."""
    dx, dy = x1 - x0, y1 - y0
    fx, fy = x0 - cx, y0 - cy
    a = dx * dx + dy * dy
    if a <= 1e-9:
        return 0.0 if fx * fx + fy * fy <= r * r else None
    b = 2.0 * (fx * dx + fy * dy)
    c = fx * fx + fy * fy - r * r
    if c <= 0.0:
        return 0.0
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        return None
    t = (-b - math.sqrt(disc)) / (2.0 * a)
    return t if 0.0 <= t <= 1.0 else None


def segment_aabb(x0, y0, x1, y1, rx, ry, rw, rh):
    """Slab method: (t, nx, ny) for the earliest hit on rect (rx,ry,rw,rh), else None.

    The normal points against the travel direction on the entering axis.
    """
    dx, dy = x1 - x0, y1 - y0
    tmin, tmax = 0.0, 1.0
    nx = ny = 0.0
    for o, d, lo, hi, ax, ay in ((x0, dx, rx, rx + rw, 1.0, 0.0),
                                 (y0, dy, ry, ry + rh, 0.0, 1.0)):
        if abs(d) < 1e-9:
            if o < lo or o > hi:
                return None
            continue
        inv = 1.0 / d
        t1 = (lo - o) * inv
        t2 = (hi - o) * inv
        s = -1.0
        if t1 > t2:
            t1, t2 = t2, t1
            s = 1.0
        if t1 > tmin:
            tmin = t1
            nx, ny = ax * s, ay * s
        if t2 < tmax:
            tmax = t2
        if tmin > tmax:
            return None
    if tmax < 0.0 or tmin > 1.0:
        return None
    return max(tmin, 0.0), nx, ny


def clamp_arena(x, y, r):
    # callers pass a radius proxy (often r*0.5); keep the top margin at the full
    # body radius minus 4 so fast crowds cannot sit on the arena's top edge
    y = clamp(y, AY0 + max(4.0, 2.0 * r - 4.0), AY1 - 2)
    xl, xr = arena_x(y)
    return clamp(x, xl + r, xr - r), y


_glow_cache = {}
_shadow_cache = {}
_font_cache = {}
_text_cache = {}


def glow_surf(color, radius):
    key = (color, radius)
    s = _glow_cache.get(key)
    if s is None:
        s = pygame.Surface((radius * 2, radius * 2))
        s.fill((0, 0, 0))
        steps = 8
        for i in range(steps):
            r = max(1, int(radius * (1 - i / steps)))
            k = ((i + 1) / steps) ** 2 * 0.65
            pygame.draw.circle(s, shade(color, k), (radius, radius), r)
        _glow_cache[key] = s
    return s


def draw_glow(surf, x, y, color, radius):
    radius = int(radius * S)  # Stage R: glows scale with the layout
    surf.blit(glow_surf(color, radius), (int(x) - radius, int(y) - radius), special_flags=pygame.BLEND_ADD)


def draw_shadow(surf, x, y, w, h, alpha=95):
    w, h = max(2, int(w * S)), max(2, int(h * S))  # Stage R: shadows scale with the layout
    key = (w, h, alpha)
    s = _shadow_cache.get(key)
    if s is None:
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (0, 0, 0, alpha), (0, 0, w, h))
        _shadow_cache[key] = s
    surf.blit(s, (int(x) - w // 2, int(y) - h // 2))


def get_font(size):
    size = int(size * S)  # Stage R: all UI type scales with the layout
    f = _font_cache.get(size)
    if f is None:
        f = pygame.font.Font(None, size)
        _font_cache[size] = f
    return f


def draw_text(surf, s, size, color, pos, anchor="topleft", shadow=True):
    key = (s, size, color, shadow)
    img = _text_cache.get(key)
    if img is None:
        if len(_text_cache) > 400:
            _text_cache.clear()
        f = get_font(size)
        main = f.render(s, True, color)
        if shadow:
            dark = f.render(s, True, (0, 0, 8))
            img = pygame.Surface((main.get_width() + 2, main.get_height() + 2), pygame.SRCALPHA)
            img.blit(dark, (2, 2))
            img.blit(main, (0, 0))
        else:
            img = main
        _text_cache[key] = img
    r = img.get_rect()
    setattr(r, anchor, (int(pos[0]), int(pos[1])))
    surf.blit(img, r)
    return r


def ui_panel(surf, rect, raised=False, selected=False):
    pygame.draw.rect(surf, UI["surface"], rect, border_radius=RADIUS)
    pygame.draw.rect(surf, UI["cyan"] if selected else UI["border"], rect,
                     2 if selected else 1, border_radius=RADIUS)


def ui_button(surf, rect, label, selected=False, primary=False, size=27, hover=False, pressed=False):
    active = selected or primary
    fill = UI["raised"] if active else UI["surface"]
    border = UI["cyan"] if active else UI["border"]
    if hover and not active:
        fill = UI["raised"]
        border = (90, 150, 190)
    if pressed and hover:
        fill = mix(UI["raised"], (0, 0, 0), 0.35)
    pygame.draw.rect(surf, fill, rect, border_radius=RADIUS)
    pygame.draw.rect(surf, border, rect, 2 if active else 1, border_radius=RADIUS)
    if selected:
        pygame.draw.rect(surf, UI["amber"], (rect.x + 7, rect.y + 7, 3, rect.h - 14), border_radius=2)
    ty = rect.centery + (2 if pressed and hover else 0)
    draw_text(surf, label, size, UI["text"] if active or hover else UI["secondary"], (rect.centerx, ty), "center")


def ui_meter(surf, rect, value, fill=UI["cyan"], back=UI["raised"]):
    pygame.draw.rect(surf, back, rect, border_radius=max(2, rect.h // 2))
    amount = max(0, min(rect.w, int(rect.w * clamp(value, 0.0, 1.0))))
    if amount:
        pygame.draw.rect(surf, fill, (rect.x, rect.y, amount, rect.h), border_radius=max(2, rect.h // 2))


# SECTION: DATA
# ------------------------------------------------------------- data: weapons
WEAPONS = {
    "pistol": dict(name="Pistol", cooldown=0.22, damage=10.0, speed=820.0, life=0.85, pellets=1,
                   spread=0.02, pierce=0, color=(0, 235, 255), recoil=40.0),
    "scatter": dict(name="Scatter", cooldown=0.62, damage=7.0, speed=700.0, life=0.55, pellets=6,
                    spread=0.23, pierce=0, color=(255, 170, 70), recoil=105.0),
    "beam": dict(name="Beam", cooldown=0.48, damage=24.0, speed=0.0, life=0.0, pellets=1,
                 spread=0.0, pierce=99, color=(150, 100, 255), recoil=15.0),
    "arc": dict(name="Arc", cooldown=0.38, damage=19.0, speed=0.0, life=0.0, pellets=1,
                spread=0.0, pierce=0, color=(80, 225, 255), recoil=24.0),
    "railgun": dict(name="Railgun", cooldown=0.78, damage=34.0, speed=0.0, life=0.0, pellets=1,
                    spread=0.0, pierce=99, color=(255, 205, 85), recoil=175.0),
    # Ricochet: bank shots off walls (2 bounces); rewards corner play, weak in the open.
    "ricochet": dict(name="Ricochet", cooldown=0.55, damage=9.0, speed=760.0, life=1.6, pellets=1,
                     spread=0.03, pierce=0, color=(255, 120, 210), recoil=55.0, bounces=2),
}
WEAPON_ORDER = ("pistol", "scatter", "beam", "arc", "railgun", "ricochet")
WEAPON_MAX_LEVEL = 3

# ------------------------------------------------------------- data: monsters
# Recovery baseline: ordinary enemy HP restored to the pre-Step-5 (main) values after
# measured TTK showed wave 1 unwinnable (probe: 16 shots, 10 hits x10 dmg = 3.9 s per
# Stalker; 7-13 s per kill inside real waves). Speeds/damages/costs keep the Step-5
# table; bosses unchanged (echo 420 / architect 620). Weapon damage untouched.
BAL_PLAYER_HP = 100.0
BAL_PLAYER_SPEED = 235.0
BAL_WAVE_BUDGETS = (6, 8, 12, 15, 12, 20, 24, 28, 20)  # waves 1-9; 5 and 9 are breathers; 10 is the boss
# Ordinary pursuit speed is capped at ENEMY_SPEED_CAP (~75% of the player) AFTER the
# wave multiplier (was 1+0.035/wave up to x1.9, pushing crawlers past 100% player speed
# by wave 3). Telegraphed charges may exceed the cap; the yellow "fast" elite is
# separately clamped to ELITE_FAST_CAP (below 90% of player speed).
ENEMY_SPEED_CAP = 0.75 * BAL_PLAYER_SPEED
# Fast elites may exceed the ordinary cap but must stay below 90% of player speed.
ELITE_FAST_CAP = 0.88 * BAL_PLAYER_SPEED
ENEMY_DEFS = {
    "crawler": dict(hp=14.0, speed=0.90 * BAL_PLAYER_SPEED, radius=11, hh=10, damage=10, points=10,
                    coins=1, extra_coin=0.25, heart=0.03, kb=1.0),
    "brute": dict(hp=80.0, speed=0.55 * BAL_PLAYER_SPEED, radius=22, hh=30, damage=30, points=60,
                  coins=4, extra_coin=0.0, heart=0.22, kb=0.22),
    "spitter": dict(hp=24.0, speed=0.75 * BAL_PLAYER_SPEED, radius=13, hh=15, damage=0, points=25,
                    coins=2, extra_coin=0.12, heart=0.05, kb=0.8),
    "bomber": dict(hp=34.0, speed=0.92 * BAL_PLAYER_SPEED, radius=16, hh=18, damage=0, points=35,
                   coins=2, extra_coin=0.15, heart=0.08, kb=0.65),
    "echo": dict(hp=420.0, speed=98.0, radius=27, hh=36, damage=18, points=500,
                 coins=8, extra_coin=0.0, heart=1.0, kb=0.15),
    "splitter": dict(hp=46.0, speed=0.85 * BAL_PLAYER_SPEED, radius=16, hh=20, damage=10, points=32, coins=2, extra_coin=0.1, heart=0.05, kb=0.7),
    "shielder": dict(hp=72.0, speed=0.65 * BAL_PLAYER_SPEED, radius=20, hh=28, damage=18, points=52, coins=3, extra_coin=0.1, heart=0.1, kb=0.4),
    "phantom": dict(hp=34.0, speed=0.95 * BAL_PLAYER_SPEED, radius=14, hh=26, damage=15, points=48, coins=3, extra_coin=0.1, heart=0.07, kb=0.8),
    "sniper": dict(hp=30.0, speed=0.60 * BAL_PLAYER_SPEED, radius=14, hh=23, damage=0, points=55, coins=3, extra_coin=0.1, heart=0.06, kb=0.7),
    "architect": dict(hp=620.0, speed=68.0, radius=30, hh=40, damage=18, points=900, coins=12, extra_coin=0.0, heart=1.0, kb=0.12),
    "ravager": dict(hp=44.0, speed=1.05 * BAL_PLAYER_SPEED, radius=15, hh=18, damage=12, points=40, coins=2, extra_coin=0.12, heart=0.06, kb=0.6),
    "minelayer": dict(hp=38.0, speed=0.62 * BAL_PLAYER_SPEED, radius=14, hh=16, damage=0, points=50, coins=3, extra_coin=0.1, heart=0.06, kb=0.6),
}

# S3 shared enemy state enum (est), with per-kind detection ranges and display names.
EST_IDLE, EST_DETECT, EST_PURSUE, EST_ATTACK, EST_REPOS, EST_STUN, EST_DEAD = range(7)
EST_NAMES = ("IDLE_SEARCH", "DETECTING", "PURSUING", "ATTACKING", "REPOSITIONING", "STUNNED", "DEAD")
ENEMY_DETECT = {"crawler": 520.0, "brute": 560.0, "spitter": 620.0, "bomber": 700.0,
                "splitter": 520.0, "shielder": 520.0, "phantom": 620.0, "sniper": 780.0,
                "ravager": 560.0, "minelayer": 600.0}
ENEMY_NAMES = {"crawler": "STALKER", "brute": "BRUTE", "spitter": "RANGER", "bomber": "BOMBER",
               "splitter": "SPLITTER", "shielder": "SHIELDER", "phantom": "PHANTOM",
               "sniper": "MARKSMAN", "echo": "THE ECHO", "architect": "THE ARCHITECT",
               "ravager": "RAVAGER", "minelayer": "MINE LAYER"}

# Debug monster viewer (F10): spawn order shown in the panel.
# MUST be False for any public/release build: dev-only cheat (spawns + invulnerability).
MONSTER_VIEWER_ENABLED = False  # S9 release: dev cheat off (F10); tests re-enable locally
VIEWER_KINDS = ("crawler", "brute", "spitter", "bomber", "splitter", "shielder",
                "phantom", "sniper", "ravager", "minelayer", "echo", "architect")

# Display names for the HUD and field guide; ids stay stable for tests and balance.
ENEMY_NAMES = {"crawler": "STALKER", "brute": "BRUTE", "spitter": "RANGER",
               "sniper": "MARKSMAN", "phantom": "PHANTOM", "bomber": "BOMBER",
               "splitter": "SPLITTER", "shielder": "SHIELDER", "echo": "THE ECHO",
               "architect": "THE ARCHITECT", "ravager": "RAVAGER", "minelayer": "MINE LAYER"}


# Architect attack table (S5). Damage 12-24 per hit; telegraphs >= 0.6 s (>= 0.45 s in P3).
BOSS_ATTACKS = (
    dict(name="HEAVY STRIKE", telegraph=0.70, windup=0.0, active=0.20, recovery=0.95, cd=1.1,
         min_phase=1, weight=1.0, damage=22, range=210),
    dict(name="SHOCKWAVE", telegraph=0.75, windup=0.0, active=0.85, recovery=0.70, cd=1.9,
         min_phase=1, weight=0.9, damage=18),
    dict(name="BARRAGE", telegraph=0.70, windup=0.30, active=1.10, recovery=0.60, cd=1.6,
         min_phase=1, weight=1.0, damage=12),
    dict(name="CHARGE", telegraph=0.80, windup=0.0, active=0.60, recovery=1.10, cd=2.3,
         min_phase=1, weight=0.8, damage=24, range=430),
    dict(name="DENIAL", telegraph=0.80, windup=0.0, active=4.00, recovery=0.70, cd=3.0,
         min_phase=2, weight=0.8, damage=14),
    dict(name="SUMMON", telegraph=0.70, windup=0.0, active=0.30, recovery=0.80, cd=4.5,
         min_phase=2, weight=0.6, damage=0),
)
BOSS_P3_TELEGRAPH_MIN = 0.45
BOSS_CONDUIT_HP = 60.0
BOSS_DEFEAT_TIME = 3.0
BOSS_DEFEAT_BONUS = 1500
BOSS_SUMMON_CAP = 6


def hp_mult(wave):
    return 1.0 + 0.14 * (wave - 1) + 0.012 * (wave - 1) ** 2


def speed_mult(wave):
    return min(1.9, 1.0 + 0.035 * (wave - 1))


# --------------------------------------------------------------- data: cards
CARDS = [
    dict(id="heal", name="REPAIR", desc="Restore 40 HP", base=6, color=(80, 255, 140)),
    dict(id="maxhp", name="VITALITY", desc="+20 max HP, heal 20", base=10, color=(255, 90, 110)),
    dict(id="shield", name="AEGIS", desc="+25 shield (max 75)", base=8, color=(90, 170, 255)),
    dict(id="damage", name="OVERCHARGE", desc="+25% weapon damage", base=12, color=(255, 200, 60)),
    dict(id="rate", name="HAIR TRIGGER", desc="+18% fire rate", base=12, color=(220, 110, 255)),
    dict(id="pistol", weapon="pistol", name="PISTOL", desc="Precision plasma bolt", base=12, color=(0, 235, 255)),
    dict(id="scatter", weapon="scatter", name="SCATTER", desc="Six close-range bolts", base=14, color=(255, 170, 70)),
    dict(id="beam", weapon="beam", name="BEAM", desc="Piercing energy line", base=18, color=(150, 100, 255)),
    dict(id="arc", weapon="arc", name="ARC", desc="Chains between nearby targets", base=19, color=(80, 225, 255)),
    dict(id="railgun", weapon="railgun", name="RAILGUN", desc="Charge and pierce the line", base=22, color=(255, 205, 85)),
    dict(id="ricochet", weapon="ricochet", name="RICOCHET", desc="Bolts bounce off walls twice", base=16, color=(255, 120, 210)),
    dict(id="dash_blast", name="DASH BLAST", desc="Dashes damage nearby hostiles", base=16, color=(255, 105, 90)),
    dict(id="dash_charge", name="DASH CHARGE", desc="Store a second dash charge", base=18, color=(90, 205, 255)),
    dict(id="resonance", name="RESONANCE", desc="Echo ghost shots +50% damage", base=14, color=(150, 100, 255), passive=True),
    dict(id="phase_dash", name="PHASE DASH", desc="Dash damages enemies you pass through", base=15, color=(90, 205, 255), passive=True),
    dict(id="momentum", name="MOMENTUM", desc="+6% fire rate while moving (per stack)", base=12, color=(255, 200, 60), passive=True),
    dict(id="second_wind", name="SECOND WIND", desc="Survive one fatal hit per stack", base=20, color=(90, 220, 140), passive=True),
]


def _fx_heal(p):
    p.hp = min(p.max_hp, p.hp + 40)


def _fx_maxhp(p):
    p.max_hp += 20
    p.hp = min(p.max_hp, p.hp + 20)


def _fx_shield(p):
    p.shield = min(MAX_SHIELD, p.shield + 25)


def _fx_damage(p):
    p.dmg_mult *= 1.25


def _fx_rate(p):
    p.rate_mult *= 1.18

def _fx_dash_blast(p):
    p.dash_blast=True

def _fx_dash_charge(p):
    p.dash_max_charges=2
    p.dash_charges=min(2,p.dash_charges+1)

def _fx_resonance(p):
    p.echo_resonance = min(PASSIVE_MAX["resonance"], p.echo_resonance + 1)

def _fx_phase_dash(p):
    p.phase_dash = min(PASSIVE_MAX["phase_dash"], p.phase_dash + 1)

def _fx_momentum(p):
    p.momentum = min(PASSIVE_MAX["momentum"], p.momentum + 1)

def _fx_second_wind(p):
    p.second_wind = min(PASSIVE_MAX["second_wind"], p.second_wind + 1)


CARD_EFFECTS = {"heal": _fx_heal, "maxhp": _fx_maxhp, "shield": _fx_shield,
                "damage": _fx_damage, "rate": _fx_rate,
                "dash_blast":_fx_dash_blast,"dash_charge":_fx_dash_charge,
                "resonance":_fx_resonance,"phase_dash":_fx_phase_dash,
                "momentum":_fx_momentum,"second_wind":_fx_second_wind}


# --------------------------------------------------------------- leaderboard

def clean_name(value):
    value = str(value or "")
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 _-"
    out = "".join(ch for ch in value if ch in allowed).strip()
    return out[:NAME_MAX]


def best_score_rows(rows, limit=10):
    """Keep the best score per cleaned player name, then return sorted rows."""
    best = {}
    for row in rows:
        try:
            name, score, wave = clean_name(row[0]), int(row[1]), int(row[2])
        except (TypeError, ValueError, IndexError):
            continue
        name = name or "Warden"
        key = " ".join(name.split()).casefold()
        old = best.get(key)
        if old is None or (score, wave) > (old[1], old[2]):
            best[key] = (name, score, wave)
    return sorted(best.values(), key=lambda row: (row[1], row[2]), reverse=True)[:max(0, int(limit))]


def load_saved_player_name(path=None):
    try:
        if sys.platform == "emscripten":
            raw = platform.window.localStorage.getItem(PLAYER_NAME_STORAGE_KEY)
            return clean_name(str(raw or ""))
        with open(path or PLAYER_PROFILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return clean_name(data.get("name", "")) if isinstance(data, dict) else ""
    except Exception:
        return ""


def save_player_name(name, path=None):
    name = clean_name(name)
    if not name:
        return False
    try:
        if sys.platform == "emscripten":
            platform.window.localStorage.setItem(PLAYER_NAME_STORAGE_KEY, name)
        else:
            with open(path or PLAYER_PROFILE_PATH, "w", encoding="utf-8") as f:
                json.dump({"name": name}, f)
        return True
    except Exception:
        return False


class NetLeaderboard:
    """Neon Data API via JS fetch, polled from Python without awaiting browser promises."""
    def __init__(self):
        self.online = False
        self.state = "local"
        self.rows = []
        self.note = ""
        self._window = None
        self._pending = False
        self._request_age = 0.0
        self._queued_submit = None
        self._request_id = 0
        self._active_row = None
        self.player_id = None
        self.online_rank = None
        self.online_ids = []
        self._local_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".last_echo_scores.json")
        try:
            import platform as _platform
            self._window = getattr(_platform, "window", None)
        except Exception:
            self._window = None
        self._load_local()
        self.online = self._window is not None
        if self.online:
            self.state = "busy"

    def _load_local(self):
        try:
            if self._window is not None:
                raw = self._window.localStorage.getItem(LOCAL_SCORE_STORAGE_KEY)
                self.rows = best_score_rows(json.loads(str(raw))) if raw else []
                return
            with open(self._local_path, "r", encoding="utf-8") as f:
                rows = json.load(f)
            self.rows = best_score_rows(rows)
        except Exception:
            self.rows = []

    def _save_local(self):
        try:
            if self._window is not None:
                self._window.localStorage.setItem(LOCAL_SCORE_STORAGE_KEY, json.dumps(self.rows[:10]))
                return
            with open(self._local_path, "w", encoding="utf-8") as f:
                json.dump(self.rows[:10], f)
        except Exception:
            pass

    def _start_browser_request(self, submit_row=None):
        if not self.online or self._window is None or self._pending:
            return
        self._request_id += 1
        request_id = self._request_id
        submit = submit_row is not None
        body = json.dumps({"name": submit_row[0], "score": submit_row[1], "wave": submit_row[2]}) if submit else "null"
        auth_url = json.dumps(AUTH_URL + "/token/anonymous")
        data_url = json.dumps(ONLINE_URL)
        select_url = json.dumps(ONLINE_URL + "?select=player_id,name,score,wave&order=score.desc,wave.desc&limit=100")
        legacy_url = json.dumps(ONLINE_URL + "?select=name,score,wave&order=score.desc,wave.desc&limit=100")
        js = """
(function () {
  const requestId = REQUEST_ID;
  window.__le_result = null;
  const authUrl = AUTH_URL, dataUrl = DATA_URL, selectUrl = SELECT_URL, legacyUrl = LEGACY_URL;
  const submission = SUBMISSION, score = SCORE;
  const fail = e => { window.__le_result = JSON.stringify({request_id:requestId,error:String(e && e.message || e)}); };
  const check = r => { if (!r.ok) { const e = new Error("HTTP " + r.status); e.status = r.status; throw e; } return r; };
  const finish = result => { result.request_id = requestId; window.__le_result = JSON.stringify(result); };
  const identity = () => {
    let id = window.localStorage.getItem("last_echo_player_id_v1");
    if (!id) {
      if (window.crypto && typeof window.crypto.randomUUID === "function") id = window.crypto.randomUUID();
      else id = "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, c => { const r = Math.random()*16|0; return (c === "x" ? r : (r&3|8)).toString(16); });
      window.localStorage.setItem("last_echo_player_id_v1", id);
    }
    return id;
  };
  fetch(authUrl).then(check).then(r => r.json()).then(auth => {
    if (!auth || typeof auth.token !== "string" || !auth.token || typeof auth.expires_at !== "number") throw new Error("invalid anonymous-token response");
    const headers = {"Authorization":"Bearer " + auth.token};
    return fetch(selectUrl, {headers}).then(check).then(r => r.json()).then(rows => ({auth,headers,rows}));
  }).then(ctx => {
    let currentId = null;
    try { currentId = identity(); } catch (_) {}
    if (submission) {
      const id = currentId;
      if (!id) throw new Error("browser storage unavailable; score kept locally");
      const payload = Object.assign({player_id:id}, score);
      const url = dataUrl + "?on_conflict=player_id";
      return fetch(url, {method:"POST", headers:Object.assign({},ctx.headers,{"Content-Type":"application/json","Prefer":"resolution=merge-duplicates,return=representation"}), body:JSON.stringify(payload)})
        .then(check).then(r => r.json()).then(saved => {
          if (!Array.isArray(saved) || !saved.some(row => row.player_id === id)) throw new Error("server did not confirm score submission");
          return fetch(selectUrl, {headers:ctx.headers}).then(check).then(r => r.json()).then(rows => finish({rows,submitted:true,player_id:id}));
        });
    }
    finish({rows:ctx.rows,submitted:false,player_id:currentId});
  }).catch(e => {
    // Older schema: show legacy rows read-only and never append an unkeyed score.
    if (!submission && (e.status === 400 || e.status === 404)) {
      fetch(authUrl).then(check).then(r => r.json()).then(auth => fetch(legacyUrl,{headers:{"Authorization":"Bearer "+auth.token}})).then(check).then(r => r.json()).then(rows => finish({rows,migration_required:true})).catch(fail);
    } else if (submission && (e.status === 400 || e.status === 404)) {
      finish({error:"leaderboard migration required; score kept locally",migration_required:true});
    } else fail(e);
  });
})();
""".replace("REQUEST_ID", str(request_id)).replace("AUTH_URL", auth_url).replace("DATA_URL", data_url)
        js = js.replace("SELECT_URL", select_url).replace("LEGACY_URL", legacy_url)
        js = js.replace("SUBMISSION", "true" if submit else "false").replace("SCORE", body)
        try:
            self._window.eval(js)
            self._pending = True
            self._request_age = 0.0
            self.state = "submitting" if submit else "busy"
            self._active_row = submit_row
            self.note = ""
        except Exception as exc:
            self._pending = False
            self.state = "error"
            self.note = "Score kept locally; leaderboard unavailable: " + str(exc)[:48] if submit else "Leaderboard unavailable: " + str(exc)[:60]

    def update(self, dt):
        if not self.online or self._window is None:
            return
        if self._pending:
            self._request_age += dt
            try:
                raw = self._window.eval("window.__le_result")
                raw = str(raw) if raw is not None else "null"
                if raw not in ("", "null", "undefined"):
                    result = json.loads(raw)
                    if int(result.get("request_id", -1)) != self._request_id:
                        result = None
                    if result is None:
                        raw = "null"
                    else:
                        self._pending = False
                    if result is None:
                        pass
                    elif result.get("error"):
                        self.state = "error"
                        self.note = ("Score kept locally; " if self._active_row else "") + str(result["error"])[:70]
                        self._active_row = None
                        # A queued submission belongs to the failed request cycle; it is
                        # already saved locally, so do not send it unexpectedly later.
                        self._queued_submit = None
                        if result.get("migration_required"):
                            self.state = "migration"
                            self.note = "Database migration required; score kept locally"
                    else:
                        rows = []
                        seen_ids = set()
                        for r in result.get("rows", [])[:100]:
                            try:
                                rid = r.get("player_id")
                                if rid and rid in seen_ids: continue
                                if rid: seen_ids.add(rid)
                                nm, sc, wv = clean_name(r.get("name")), int(r.get("score", -1)), int(r.get("wave", 0))
                                if nm and 0 <= sc <= 2147483647 and 1 <= wv <= 1000000:
                                    rows.append(((nm, sc, wv), rid))
                            except (TypeError, ValueError, AttributeError):
                                continue
                        rows.sort(key=lambda entry: (entry[0][1],entry[0][2]), reverse=True)
                        self.rows = [entry[0] for entry in rows[:10]]
                        self.online_ids = [entry[1] for entry in rows[:10]]
                        self.player_id = result.get("player_id")
                        self.online_rank = next((i + 1 for i, entry in enumerate(rows)
                                                 if self.player_id and entry[1] == self.player_id), None)
                        if result.get("migration_required"):
                            self.state, self.note = "migration", "Database migration required; scores shown read-only"
                        elif result.get("submitted"):
                            self.state, self.note = "ok", "Score confirmed online"
                            self._active_row = None
                        else:
                            self.state, self.note = "ok", ""
                        if self._queued_submit:
                            row = self._queued_submit
                            self._queued_submit = None
                            if self.state == "ok": self._start_browser_request(row)
                    if result is not None:
                        return
            except Exception as exc:
                self._pending = False
                self.state = "error"
                self.note = "Leaderboard response error; scores kept locally: " + str(exc)[:48]
                self._active_row = None
                self._queued_submit = None
                return
            if self._request_age >= 8.0:
                self._pending = False
                self.state = "error"
                self._request_id += 1
                self.note = "Leaderboard timed out; showing local scores"
                self._active_row = None
                self._queued_submit = None
                return
        elif self.state in ("busy", "local"):
            self._start_browser_request()

    def submit(self, name, score, wave):
        name = clean_name(name)
        try:
            score, wave = int(score), int(wave)
        except (TypeError, ValueError, OverflowError):
            self.note, self.state = "Invalid score; not submitted", "error"
            return False
        if not name or not (0 <= score <= 2147483647) or not (1 <= wave <= 1000000):
            self.note, self.state = "Invalid score or name; not submitted", "error"
            return False
        row = (name, score, wave)
        if self._active_row == row or self._queued_submit == row:
            return False
        self.rows = best_score_rows(self.rows + [row])
        self._save_local()
        if self.online:
            if self._pending:
                self._queued_submit = row
            else:
                self._start_browser_request(row)
        else:
            self.state, self.note = "local", "Score saved locally; leaderboard unavailable"
        return True

    def refresh(self):
        if self._window is not None:
            self.online = True
            self._pending = False
            self.state = "busy"
            self._start_browser_request()

    def best(self):
        return max((row[1] for row in self.rows), default=0)

class Director:
    """Shifts a fixed wave budget toward counters for the player's recent habits."""
    def __init__(self):
        self.stationary = self.dashing = self.distance = 0.0
        self.samples = 0.0
        self.plan_note = "balanced pressure"

    def sample(self, dt, player, enemies):
        self.samples += dt
        self.stationary += dt * (0.0 if player.moving else 1.0)
        self.dashing += dt * (1.0 if player.dash_t > 0 else 0.0)
        if enemies:
            gap = min(math.hypot(e.x - player.x, e.y - player.y) for e in enemies)
            self.distance += dt * (1.0 if gap > 250 else 0.0)

    def end_wave(self):
        n = max(self.samples, 0.01)
        ratios = (self.stationary / n, self.dashing / n, self.distance / n)
        if ratios[0] > 0.52:
            self.plan_note = "anti-camp: spitters and snipers"
        elif ratios[1] > 0.15:
            self.plan_note = "anti-dash: guardians and phantoms"
        elif ratios[2] > 0.48:
            self.plan_note = "close the gap: splitters and crawlers"
        else:
            self.plan_note = "balanced pressure"
        self.stationary = self.dashing = self.distance = self.samples = 0.0

class Leaderboard:
    """Session-only leaderboard. Replace submit()/top() with online calls later."""

    def __init__(self):
        self.entries = []

    def submit(self, name, score, wave):
        rows = [(entry_name, entry_score, entry_wave)
                for entry_score, entry_wave, entry_name in self.entries]
        rows = best_score_rows(rows + [(clean_name(name), int(score), int(wave))])
        self.entries = [(entry_score, entry_wave, entry_name)
                        for entry_name, entry_score, entry_wave in rows]

    def top(self, n=5):
        return self.entries[:n]

    def best(self):
        return self.entries[0][0] if self.entries else 0


# SECTION: AUDIO
class SoundBank:
    """Generated 16-bit effects and three click-unlocked procedural music loops."""
    RATE = 22050
    MUSIC_SECONDS = 8
    SHARED_MUSIC = {}
    SPECS = {
        "shoot_pistol":(760,420,.075,.24), "shoot_scatter":(260,100,.12,.32), "shoot_beam":(1050,330,.15,.22),
        "shoot_arc":(900,280,.19,.24), "shoot_railgun":(1350,90,.32,.34),
        "shoot_ricochet":(640,520,.1,.24),
        "hit":(190,75,.085,.22), "kill":(430,880,.12,.23), "coin":(980,1540,.09,.20),
        "dash":(250,720,.15,.22), "hurt":(145,52,.22,.28), "bomber":(120,45,.42,.38),
        "boss_spawn":(92,48,.62,.34), "boss_phase":(180,980,.8,.36), "wave_clear":(420,920,.48,.25),
        "death":(185,38,.72,.36), "ui_click":(620,880,.045,.12), "phantom":(720,100,.24,.25),
        "sniper_fire":(1250,95,.24,.32), "pickup_shield":(430,860,.2,.22), "pickup_magnet":(550,1100,.18,.2),
        "pickup_bomb":(180,40,.35,.3), "pickup_overcharge":(720,1280,.25,.24),
        "wall_hit":(150,70,.06,.16), "smash":(220,90,.2,.3),
        "telegraph":(300,240,.16,.2), "boss_death":(65,900,.55,.36), "barrel":(95,55,.4,.34),
    }

    def __init__(self):
        self.sounds={}; self.variants={}; self.muted=False; self.unlocked=False
        self.available=False; self.initialized=False; self.init_failed=False; self.audio_error=""
        self.music_tracks={}; self.music_layer=None; self.music_channel=None; self.music_enabled=True
        self.master_volume=0.72; self.effects_volume=0.72; self.music_volume=0.24; self._next_channel=1
        self.diag={"initialized":False,"attempted":False,"available":False,"unlocked":False,
                   "muted":False,"musicInitialized":False,"effectsInitialized":False,
                   "stage":"page_loaded","mixer":None,"error":None,"platform":sys.platform,
                   "pygameVersion":getattr(pygame,"version",None) and pygame.version.ver,
                   "timestamp":None,"driver":None,"gestureReceived":False,
                   "lastSuccess":None,"channelCount":0}
        self._publish_diag()
        # SDL's browser audio context may be blocked before a user gesture. Defer
        # browser mixer creation until the first input event; desktop remains eager.
        if sys.platform != "emscripten":
            self._initialize_audio()

    def _publish_diag(self):
        info=None
        # Do not touch the browser mixer before the first genuine input gesture.
        if self.diag.get("attempted") or sys.platform != "emscripten":
            try: info=pygame.mixer.get_init()
            except Exception: pass
        mixer=None
        if info:
            try: mixer={"frequency":int(info[0]),"format":int(info[1]),"channels":int(info[2])}
            except Exception: mixer={"raw":str(info)}
        self.diag.update(initialized=self.initialized,available=self.available,unlocked=self.unlocked,
                         muted=self.muted,musicInitialized=bool(self.music_tracks),
                         effectsInitialized=bool(self.sounds),mixer=mixer,
                         channelCount=pygame.mixer.get_num_channels() if info else 0,
                         error=self.diag.get("error"),timestamp=__import__('time').time())
        if sys.platform == "emscripten":
            try:
                payload=json.dumps(self.diag,default=str)
                platform.window.eval("window.__le_audio_debug = Object.assign(window.__le_audio_debug || {},"+payload+"); window.__le_audio_error = window.__le_audio_debug.error ? (window.__le_audio_debug.error.type+': '+window.__le_audio_debug.error.message) : null;")
            except Exception: pass

    def _diag_error(self, stage, exc):
        self.diag.update(stage=stage,error={"type":type(exc).__name__,"message":str(exc),"fullMessage":str(exc)})
        self.audio_error=str(exc)
        self._publish_diag()

    def _initialize_audio(self):
        """Initialize exactly once on success; permit a later retry after gesture-gated failure."""
        if self.initialized:
            return True
        self.diag.update(attempted=True,stage="mixer_get_init",timestamp=__import__('time').time())
        self._publish_diag()
        try:
            info=pygame.mixer.get_init()
            self.diag.update(stage="mixer_inspection",mixer=list(info) if info else None); self._publish_diag()
            if not self._mixer_format_supported(info):
                self.diag.update(stage="mixer_open_attempt"); self._publish_diag()
                try: pygame.mixer.quit()
                except Exception: pass
                pygame.mixer.init(frequency=self.RATE,size=-16,channels=1,buffer=512)
            info=pygame.mixer.get_init()
            self.diag.update(stage="mixer_opened",mixer=list(info) if info else None); self._publish_diag()
            pygame.mixer.set_num_channels(16)
            info=pygame.mixer.get_init()
            # SDL may provide stereo even when mono was requested.
            if not self._mixer_format_supported(info):
                raise RuntimeError("mixer format unavailable")
            self.diag.update(stage="sound_generation",mixer=list(info)); self._publish_diag()
            for name,spec in self.SPECS.items():
                pitches=(0.92,1.0,1.08) if name.startswith("shoot_") else (1.0,)
                self.variants[name]=[self._tone(spec,pitch) for pitch in pitches]
                self.sounds[name]=self.variants[name][len(self.variants[name])//2]
            self.available=bool(self.sounds)
            self.initialized=self.available
            self.init_failed=not self.available
            self.audio_error="" if self.available else "sound generation unavailable"
            self.set_volume(self.master_volume)
            self.diag.update(stage="initialized",error=None,lastSuccess="sound_generation"); self._publish_diag()
            return self.initialized
        except Exception as exc:
            self.sounds={}; self.variants={}; self.available=False; self.initialized=False
            self.init_failed=True
            self.audio_error=str(exc).replace("\r", " ").replace("\n", " ")[:96]
            self._diag_error(self.diag.get("stage","initialize"),exc)
            return False

    @classmethod
    def _mixer_format_supported(cls, info):
        try:
            return (info is not None and int(info[0]) == cls.RATE
                    and int(info[1]) == -16 and int(info[2]) > 0)
        except (TypeError, ValueError, IndexError):
            return False

    def _tone(self,spec,pitch=1.0):
        start_hz,end_hz,duration,volume=spec
        count=max(1,int(self.RATE*duration)); samples=array.array("h")
        for i in range(count):
            t=i/self.RATE; progress=i/count
            attack=min(1.0,i/max(1.0,self.RATE*.006)); env=attack*(1-progress)**2
            phase=2*math.pi*(start_hz*pitch*t+(end_hz-start_hz)*pitch*t*t/(2*duration))
            wave=math.sin(phase)
            if start_hz<200: wave=.72*wave+.28*math.sin(phase*2.17)
            samples.append(int(clamp(wave*env*volume*32767,-32767,32767)))
        return self._sound_from_mono(samples)

    def _sound_from_mono(self, samples):
        """Interleave mono PCM for the output channel count expected by mixer.Sound."""
        info = pygame.mixer.get_init()
        channels = max(1, int(info[2])) if self._mixer_format_supported(info) else 1
        if channels > 1:
            interleaved = array.array("h")
            for value in samples:
                for _ in range(channels):
                    interleaved.append(value)
            samples = interleaved
        if sys.byteorder != "little":
            samples.byteswap()
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _music_sound(self,layer):
        if layer in SoundBank.SHARED_MUSIC: return SoundBank.SHARED_MUSIC[layer]
        bass=(55.0,55.0,73.42,61.74,65.41,49.0,82.41,61.74)
        arp=(220.0,261.63,329.63,392.0,329.63,261.63,196.0,293.66)
        intensity={"calm":0,"fight":1,"boss":2}[layer]
        samples=array.array("h"); count=self.RATE*self.MUSIC_SECONDS
        for i in range(count):
            t=i/self.RATE; beat=int(t*2.0)%16; bp=(t*2.0)%1.0
            b=bass[(beat//2)%len(bass)]
            a=arp[(int(t*4.0)+intensity*2)%len(arp)]
            basswave=math.sin(2*math.pi*b*t)*(.12+.025*intensity)
            arpwave=math.sin(2*math.pi*a*t)*(.045+.035*intensity)*(0.55+0.45*math.sin(math.pi*((t*4)%1)))
            kick=math.exp(-bp*12)*math.sin(2*math.pi*(48+22*bp)*t)*(.16+.04*intensity)
            snarephase=(t*2)%1
            snare=(math.exp(-snarephase*32)*math.sin(2*math.pi*(180+70*snarephase)*t)*.055) if beat%2 else 0.0
            pad=math.sin(2*math.pi*(110.0+intensity*27)*t)*(.018+.018*intensity)
            value=(basswave+arpwave+kick+snare+pad)*.78
            samples.append(int(clamp(value*32767,-32767,32767)))
        sound=self._sound_from_mono(samples)
        SoundBank.SHARED_MUSIC[layer]=sound
        return sound

    def _ensure_music(self):
        if not self.initialized or self.music_tracks: return
        try:
            self.music_tracks={name:self._music_sound(name) for name in ("calm","fight","boss")}
            self.music_channel=pygame.mixer.Channel(0)
        except Exception as exc:
            self.music_tracks={}; self.music_channel=None
            self._diag_error("music_generation_or_channel",exc)
        self._publish_diag()

    def unlock(self):
        self.unlocked=True
        self.diag.update(unlocked=True,gestureReceived=True,stage="gesture_unlock"); self._publish_diag()
        if not self.initialized:
            self._initialize_audio()
        self._ensure_music()
        self._publish_diag()

    def status(self):
        if not self.initialized:
            return "AUDIO UNAVAILABLE" if self.init_failed else "CLICK TO ENABLE AUDIO"
        if self.muted:
            return "AUDIO MUTED"
        if not self.unlocked:
            return "CLICK TO ENABLE AUDIO"
        return "AUDIO READY"

    def set_volume(self,value):
        self.master_volume=clamp(float(value),0.0,1.0)
        self.effects_volume=self.master_volume
        self.music_volume=self.master_volume*.38
        for sounds in self.variants.values():
            for snd in sounds: snd.set_volume(self.effects_volume)
        if self.available:
            for idx in range(1,16): pygame.mixer.Channel(idx).set_volume(0.0 if self.muted else self.effects_volume)
        if self.music_channel:
            self.music_channel.set_volume(0.0 if self.muted else self.music_volume)

    def adjust_volume(self,delta):
        self.set_volume(self.master_volume+delta)

    def set_levels(self, master, effects, music):
        self.master_volume=clamp(float(master),0,1)
        self.effects_volume=clamp(float(effects),0,1)*self.master_volume
        self.music_volume=clamp(float(music),0,1)*self.master_volume
        for sounds in self.variants.values():
            for snd in sounds: snd.set_volume(self.effects_volume)
        if self.available:
            for idx in range(1,16): pygame.mixer.Channel(idx).set_volume(0.0 if self.muted else self.effects_volume)
        if self.music_channel: self.music_channel.set_volume(0.0 if self.muted else self.music_volume)

    def toggle(self):
        self.muted=not self.muted
        if self.available:
            for idx in range(1,16): pygame.mixer.Channel(idx).set_volume(0.0 if self.muted else self.effects_volume)
        if self.music_channel:
            self.music_channel.set_volume(0.0 if self.muted else self.music_volume)
        self.diag.update(muted=self.muted,stage="mute_toggle"); self._publish_diag()

    def update_music(self,layer):
        if not self.initialized or not self.unlocked or not self.music_enabled or self.muted: return
        self._ensure_music()
        if not self.music_channel or layer not in self.music_tracks: return
        if self.music_layer!=layer:
            try:
                self.music_channel.play(self.music_tracks[layer],loops=-1,fade_ms=500)
                self.music_channel.set_volume(self.music_volume)
                self.music_layer=layer
            except Exception as exc:
                self.music_layer=None; self._diag_error("music_playback",exc)

    def play(self,name):
        if self.available and self.unlocked and not self.muted:
            sounds=self.variants.get(name)
            if sounds:
                try:
                    channel=pygame.mixer.Channel(self._next_channel)
                    channel.set_volume(self.effects_volume)
                    channel.play(random.choice(sounds))
                    self._next_channel=1+(self._next_channel%15)
                except Exception as exc: self._diag_error("effect_playback",exc)


# SECTION: ENTITIES
# ------------------------------------------------------------------ particles
class Particle:
    __slots__ = ("x", "y", "z", "vx", "vy", "vz", "life", "max", "color", "size", "grav", "glow")

    def __init__(self, x, y, z, vx, vy, vz, life, color, size, grav, glow):
        self.x, self.y, self.z = x, y, z
        self.vx, self.vy, self.vz = vx, vy, vz
        self.life = self.max = life
        self.color, self.size, self.grav, self.glow = color, size, grav, glow

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.z += self.vz * dt
        self.vz -= self.grav * dt
        if self.z < 0:
            self.z = 0
            self.vz *= -0.35
            self.vx *= 0.7
            self.vy *= 0.7
        self.life -= dt

    def draw(self, surf):
        k = clamp(self.life / self.max, 0, 1)
        x, y = int(self.x), int(self.y - self.z)
        if self.glow:
            draw_glow(surf, x, y, shade(self.color, k), 8)
        sz = max(1, int(self.size * (0.4 + 0.6 * k)))
        pygame.draw.rect(surf, mix((0, 0, 0), self.color, 0.3 + 0.7 * k), (x - sz // 2, y - sz // 2, sz, sz))


# -------------------------------------------------------------------- pickups
class Coin:
    kind = "coin"

    def __init__(self, x, y):
        self.x, self.y = x, y
        a = random.random() * TAU
        s = random.uniform(40, 150)
        self.vx, self.vy = math.cos(a) * s, math.sin(a) * s * 0.6
        self.life = COIN_LIFE
        self.ph = random.random() * 6
        self.t = 0.0
        self.dead = False

    def update(self, dt, game):
        self.t += dt
        self.life -= dt
        p = game.player
        dx, dy = p.x - self.x, p.y - self.y
        d = math.hypot(dx, dy) or 1
        radius = 600 if p.magnet_t > 0 else 90
        if d < radius and p.alive:
            sp = 500 if p.magnet_t > 0 else 380 + (90 - d) * 4
            self.vx, self.vy = dx / d * sp, dy / d * sp
        else:
            self.vx *= max(0, 1 - 4 * dt)
            self.vy *= max(0, 1 - 4 * dt)
        self.x, self.y = clamp_arena(self.x + self.vx * dt, self.y + self.vy * dt, 4)
        if d < 20 and p.alive:
            p.coins += 1
            game.sounds.play("coin")
            game.add_text(self.x, self.y - 14, "+1", GOLD, 20)
            game.burst(self.x, self.y, 8, GOLD, 4, 90, 2, 300, True, 0.3)
            self.dead = True
        if self.life <= 0:
            game.burst(self.x, self.y, 8, (160, 120, 30), 3, 50, 2, 200, False, 0.3)
            self.dead = True

    def draw(self, surf, t):
        if self.life < 1.5 and int(self.life * 12) % 2 == 0:
            return
        x, y = int(self.x), int(self.y)
        z = 7 + math.sin(self.t * 5 + self.ph) * 2
        draw_shadow(surf, x, y + 1, 12, 5, 80)
        w = abs(math.cos(self.t * 6 + self.ph)) * 5 + 1.5
        draw_glow(surf, x, y - z, (190, 140, 20), 14)
        pygame.draw.ellipse(surf, (255, 200, 40), (x - w, y - z - 6, w * 2, 12))
        pygame.draw.ellipse(surf, (255, 245, 170), (x - w * 0.5, y - z - 4, max(1, w), 8))


class Heart:
    kind = "heart"

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.life = HEART_LIFE
        self.t = random.random() * 6
        self.dead = False

    def update(self, dt, game):
        self.t += dt
        self.life -= dt
        p = game.player
        d = math.hypot(p.x - self.x, p.y - self.y)
        if d < 24 and p.alive:
            p.hp = min(p.max_hp, p.hp + 25)
            game.add_text(self.x, self.y - 24, "+25 HP", (255, 110, 140), 24)
            game.burst(self.x, self.y, 16, (255, 70, 120), 12, 140, 3, 300, True, 0.5)
            self.dead = True
        if self.life <= 0:
            self.dead = True

    def draw(self, surf, t):
        if self.life < 2 and int(self.life * 10) % 2 == 0:
            return
        x, y = int(self.x), int(self.y)
        z = 12 + math.sin(self.t * 4) * 3
        draw_shadow(surf, x, y + 1, 16, 6, 80)
        draw_glow(surf, x, y - z, (255, 40, 90), 20)
        c = (255, 70, 110)
        pygame.draw.circle(surf, c, (x - 4, int(y - z - 2)), 5)
        pygame.draw.circle(surf, c, (x + 4, int(y - z - 2)), 5)
        pygame.draw.polygon(surf, c, [(x - 8, y - z), (x + 8, y - z), (x, y - z + 9)])
        pygame.draw.circle(surf, (255, 190, 210), (x - 4, int(y - z - 4)), 2)


class PowerPickup:
    """Short-lived, shape-coded field pickup; uses no per-frame surfaces."""
    kind = "power"
    COLORS = {
        "shield": (80, 175, 255), "magnet": (180, 110, 255),
        "bomb": (255, 105, 65), "overcharge": (255, 210, 70),
    }
    LABELS = {"shield": "SHIELD", "magnet": "MAGNET", "bomb": "BOMB", "overcharge": "OVERCHARGE"}
    SOUND = {"shield": "pickup_shield", "magnet": "pickup_magnet",
             "bomb": "pickup_bomb", "overcharge": "pickup_overcharge"}

    def __init__(self, x, y, power):
        self.x, self.y, self.power = float(x), float(y), power
        self.life = 9.0
        self.t = random.random() * TAU
        self.dead = False

    def update(self, dt, game):
        self.t += dt
        self.life -= dt
        p = game.player
        if p.alive and math.hypot(p.x - self.x, p.y - self.y) < 27:
            if self.power == "shield":
                p.shield = min(MAX_SHIELD, p.shield + 35)
            elif self.power == "magnet":
                p.magnet_t = max(p.magnet_t, 8.0)
            elif self.power == "bomb":
                game.blast(self.x, self.y, 250, 65, self.COLORS[self.power],
                           hits_player=False, hits_enemies=True)
                for e in game.enemies:
                    if not e.dead and e.kind in ("echo", "architect"):
                        d = math.hypot(e.x - self.x, e.y - self.y)
                        if d <= 250 and (d <= 12 or game.raycast(self.x, self.y, e.x, e.y, 4.0, "shot") is None):
                            inv = 1.0 / (d or 1.0)
                            game.hit_enemy(e, 38, (e.x - self.x) * inv, (e.y - self.y) * inv)
            elif self.power == "overcharge":
                p.overcharge_t = max(p.overcharge_t, 8.0)
            game.sounds.play(self.SOUND[self.power])
            game.add_text(self.x, self.y - 28, self.LABELS[self.power], self.COLORS[self.power], 22)
            if self.power != "bomb":
                game.burst(self.x, self.y, 14, self.COLORS[self.power], 14, 190, 3, 300, True, 0.48)
            self.dead = True
        if self.life <= 0:
            self.dead = True

    def draw(self, surf, t):
        if self.life < 1.5 and int(self.life * 12) % 2 == 0:
            return
        x, y = int(self.x), int(self.y)
        bob = int(math.sin(self.t * 5) * 3)
        yy = y - 15 + bob
        c = self.COLORS[self.power]
        draw_shadow(surf, x, y + 1, 23, 8, 100)
        draw_glow(surf, x, yy, c, 27)
        if self.power == "shield":
            pygame.draw.polygon(surf, shade(c, .35), ((x, yy-11), (x+10, yy-6), (x+8, yy+5), (x, yy+12), (x-8, yy+5), (x-10, yy-6)))
            pygame.draw.polygon(surf, (220, 245, 255), ((x, yy-7), (x+6, yy-4), (x+5, yy+4), (x, yy+8), (x-5, yy+4), (x-6, yy-4)), 2)
        elif self.power == "magnet":
            pygame.draw.arc(surf, c, (x-10, yy-10, 20, 20), math.pi, math.tau, 5)
            pygame.draw.line(surf, c, (x-10, yy), (x-10, yy+8), 5)
            pygame.draw.line(surf, c, (x+10, yy), (x+10, yy+8), 5)
            pygame.draw.line(surf, WHITE, (x-12, yy+8), (x-7, yy+8), 2)
            pygame.draw.line(surf, WHITE, (x+7, yy+8), (x+12, yy+8), 2)
        elif self.power == "bomb":
            pygame.draw.circle(surf, shade(c, .5), (x, yy), 10)
            pygame.draw.circle(surf, (255, 220, 180), (x-3, yy-3), 3)
            pygame.draw.line(surf, (255, 225, 100), (x+5, yy-8), (x+10, yy-14), 3)
            pygame.draw.circle(surf, WHITE, (x+11, yy-15), 2)
        else:
            pygame.draw.polygon(surf, c, ((x+1, yy-12), (x-8, yy+1), (x-1, yy+1), (x-4, yy+12), (x+9, yy-3), (x+2, yy-3)))
            pygame.draw.line(surf, WHITE, (x+1, yy-8), (x-2, yy), 2)


# -------------------------------------------------------------------- bullets
class Bullet:
    def __init__(self, x, y, vx, vy, life, dmg, color, pierce):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy  # ground-plane position
        self.life, self.dmg, self.color, self.pierce = life, dmg, color, pierce
        self.bounces = 0  # remaining wall bounces (ricochet only)
        self.dead = False
        self.hit = set()

    def impact(self, game, hx, hy, hnx, hny, ob):
        """Wall/destructible hit: sparks, a fading scorch decal, sound, damage."""
        game.wall_impact(hx, hy, hnx, hny, ob, self.dmg, self.color)
        self.dead = True

    def update(self, dt, game):
        self.life -= dt
        if self.life <= 0:
            self.dead = True
            return
        dx, dy = self.vx * dt, self.vy * dt
        dist = math.hypot(dx, dy)
        steps = max(1, int(math.ceil(dist / PROJ_SUBSTEP)))
        sx, sy = dx / steps, dy / steps
        half = math.hypot(sx, sy) * 0.5
        for _ in range(steps):
            nx_, ny_ = self.x + sx, self.y + sy
            hit = game.raycast(self.x, self.y, nx_, ny_, 2.0, "shot")
            if hit:
                if self.bounces > 0 and hit[5][0] in OB_SOLID:
                    nxm, nym = hit[3], hit[4]
                    dot = self.vx * nxm + self.vy * nym
                    self.vx -= 2.0 * dot * nxm
                    self.vy -= 2.0 * dot * nym
                    self.bounces -= 1
                    self.x = hit[1] + nxm * 3.0
                    self.y = hit[2] + nym * 3.0
                    sx, sy = self.vx * dt / steps, self.vy * dt / steps
                    game.wall_impact(hit[1], hit[2], nxm, nym, hit[5], 0.0, self.color)
                    continue
                self.impact(game, hit[1], hit[2], hit[3], hit[4], hit[5])
                return
            mx_ = (self.x + nx_) * 0.5
            my_ = (self.y + ny_) * 0.5
            for e in game.enemies:
                if e.dead or id(e) in self.hit:
                    continue
                rr = e.r + 4 + half
                if (e.x - mx_) ** 2 + (e.y - my_) ** 2 > rr * rr:
                    continue
                tt = segment_circle(self.x, self.y, nx_, ny_, e.x, e.y, e.r + 4)
                if tt is not None:
                    hx, hy = self.x + (nx_ - self.x) * tt, self.y + (ny_ - self.y) * tt
                    sp = math.hypot(self.vx, self.vy) or 1
                    game.hit_enemy(e, self.dmg, self.vx / sp, self.vy / sp)
                    self.hit.add(id(e))
                    game.burst(hx, hy, 10, self.color, 5, 140, 2, 380, True, 0.25)
                    if self.pierce <= 0:
                        self.dead = True
                        return
                    self.pierce -= 1
                    break
            self.x, self.y = nx_, ny_
        xl, xr = arena_x(self.y)
        if self.y < AY0 - 6 or self.y > AY1 + 2 or self.x < xl - 6 or self.x > xr + 6:
            game.burst(self.x, self.y, 18, self.color, 18, 110, 2, 300, True, 0.25)
            self.dead = True

    def draw(self, surf, t):
        x, y = self.x, self.y - 18
        sp = math.hypot(self.vx, self.vy) or 1
        tx, ty = x - self.vx / sp * 16, y - self.vy / sp * 16
        draw_shadow(surf, self.x, self.y + 1, 8, 4, 70)
        draw_glow(surf, x, y, self.color, 12)
        pygame.draw.line(surf, self.color, (tx, ty), (x, y), 3)
        pygame.draw.line(surf, WHITE, (lerp(tx, x, 0.5), lerp(ty, y, 0.5)), (x, y), 1)



class EnemyShot:
    def __init__(self, x, y, vx, vy, damage=9):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.damage, self.r, self.life = damage, 7, 4.0
        self.color, self.dead = (255, 115, 70), False

    def update(self, dt, game):
        dx, dy = self.vx * dt, self.vy * dt
        dist = math.hypot(dx, dy)
        steps = max(1, int(math.ceil(dist / PROJ_SUBSTEP)))
        sx, sy = dx / steps, dy / steps
        p = game.player
        for _ in range(steps):
            nx_, ny_ = self.x + sx, self.y + sy
            hit = game.raycast(self.x, self.y, nx_, ny_, self.r * 0.5, "shot")
            if hit:
                game.wall_impact(hit[1], hit[2], hit[3], hit[4], hit[5], 0.0, self.color)
                self.dead = True
                return
            if p.alive and not p.invincible:
                tt = segment_circle(self.x, self.y, nx_, ny_, p.x, p.y, p.R)
                if tt is not None:
                    game.hit_player(self.damage, self.x, self.y)
                    self.dead = True
                    return
            self.x, self.y = nx_, ny_
        self.life -= dt
        if self.life <= 0 or not (AX0 - 20 < self.x < AX1 + 20 and AY0 - 30 < self.y < AY1 + 30):
            self.dead = True

    def draw(self, surf, t):
        draw_shadow(surf, self.x, self.y, 10, 4, 55)
        draw_glow(surf, self.x, self.y - 10, self.color, 13)
        if _COLORBLIND_CUES:
            x,y=int(self.x),int(self.y-10)
            pygame.draw.polygon(surf,(255,235,180),((x,y-6),(x+6,y),(x,y+6),(x-6,y)))
            pygame.draw.line(surf,(30,25,30),(x-3,y),(x+3,y),1)
        else:
            pygame.draw.circle(surf, (255, 210, 150), (int(self.x), int(self.y - 10)), 4)


def draw_special(surf, e, x, y, t):
    colors = {"spitter": (100, 255, 130), "bomber": (255, 120, 45), "echo": (130, 70, 180)}
    c = colors[e.kind]
    flash = clamp(e.flash / 0.22, 0, 1)
    c = mix(c, WHITE, flash * 0.9)
    draw_shadow(surf, x, y, e.r * 2.4, e.r * 0.8)
    draw_glow(surf, x, y - e.hh, c, e.r + (12 if e.kind == "echo" else 4))
    if e.kind == "echo":
        pygame.draw.polygon(surf, (30, 12, 55), [(x, y-58), (x+27, y-43), (x+21, y-8), (x, y+1), (x-21, y-8), (x-27, y-43)])
        pygame.draw.line(surf, c, (x-12, y-39), (x+12, y-39), 3)
        pygame.draw.circle(surf, (220, 180, 255), (x, y-41), 4)
        if e.replay_fired:
            ca, sa = math.cos(e.replay_aim), math.sin(e.replay_aim)
            pygame.draw.line(surf, (210, 140, 255), (x, y-22), (x+ca*25, y-22+sa*25), 3)
        if e.replay_dashing:
            draw_glow(surf, x, y-28, (90, 50, 180), 38)
    else:
        pygame.draw.circle(surf, shade(c, 0.7), (x, y-e.hh), e.r)
        pygame.draw.circle(surf, c, (x, y-e.hh-2), max(5, e.r-4))
        pygame.draw.circle(surf, (255, 245, 180), (x+e.face*4, y-e.hh-2), 3)
        if e.kind == "bomber" and e.state == "wind":
            pygame.draw.circle(surf, (255, 235, 100), (x, y-e.hh), e.r+7, 2)
    if e.kind != "echo" and e.hp < e.maxhp:
        w = e.r * 2
        pygame.draw.rect(surf, (20, 6, 12), (x-w//2, y-e.hh-e.r-8, w, 4))
        pygame.draw.rect(surf, c, (x-w//2, y-e.hh-e.r-8, int(w*clamp(e.hp/e.maxhp, 0, 1)), 3))
# ------------------------------------------------------------------- enemies
def draw_crawler(surf, e, x, y, t):
    fl = clamp(e.flash / 0.22, 0, 1)
    body = mix((205, 28, 120), WHITE, fl)
    dark = mix((105, 12, 76), WHITE, fl)
    spike = mix((255, 95, 175), WHITE, fl)
    draw_shadow(surf, x, y + 2, 28, 11)
    a = e.anim
    for side in (-1, 1):
        for i in range(3):
            ph = a * 13 + i * 2.1 + (0 if side < 0 else 1.6)
            bx, by = x + side * 5, y - 11 + i * 3
            tx = x + side * (13 + i * 2) + math.sin(ph) * 3
            ty = y - 3 + i * 3 + math.cos(ph) * 2
            pygame.draw.line(surf, dark, (bx, by), (tx, ty), 2)
    bob = abs(math.sin(a * 13)) * 1.5
    by0 = y - 19 - bob
    pygame.draw.ellipse(surf, dark, (x - 12, by0 + 4, 24, 16))
    pygame.draw.ellipse(surf, body, (x - 12, by0, 24, 15))
    for k in (-7, 0, 7):
        pygame.draw.polygon(surf, spike, [(x + k - 3, by0 + 4), (x + k, by0 - 5), (x + k + 3, by0 + 4)])
    hx, hy = x + e.face * 9, by0 + 9
    pygame.draw.circle(surf, body, (int(hx), int(hy)), 6)
    ex = hx + e.face * 2
    pygame.draw.circle(surf, (255, 240, 120), (int(ex), int(hy - 3)), 2)
    pygame.draw.circle(surf, (255, 240, 120), (int(ex), int(hy + 2)), 2)
    draw_glow(surf, ex, hy, (255, 190, 40), 11)


def draw_brute(surf, e, x, y, t):
    fl = clamp(e.flash / 0.22, 0, 1)
    base = mix((150, 40, 34), WHITE, fl)
    dark = mix((88, 22, 28), WHITE, fl)
    plate = mix((200, 70, 40), WHITE, fl)
    a = e.anim
    stomp = math.sin(a * 5)
    bob = abs(stomp) * 2
    draw_shadow(surf, x, y + 3, 62, 22)
    if e.state == "wind":
        draw_glow(surf, x, y - 28, (255, 50, 30), 56)
    elif e.state == "charge":
        draw_glow(surf, x, y - 28, (255, 90, 30), 48)
    for s in (-1, 1):
        lift = max(0.0, math.sin(a * 5 + (0 if s < 0 else math.pi))) * 5
        pygame.draw.rect(surf, dark, (x + s * 11 - 6, y - 18, 12, 14 - lift))
        pygame.draw.rect(surf, mix(dark, (0, 0, 0), 0.4), (x + s * 11 - 8, y - 6 - lift, 16, 6), border_radius=2)
    ty = y - 54 + bob
    for k in (-14, -5, 5, 14):  # back spikes
        pygame.draw.polygon(surf, plate, [(x + k - 4, ty + 4), (x + k, ty - 9), (x + k + 4, ty + 4)])
    pygame.draw.rect(surf, base, (x - 22, ty, 44, 38), border_radius=10)
    pygame.draw.rect(surf, dark, (x - 22, ty + 28, 44, 10), border_radius=6)
    for s in (-1, 1):
        sw = math.sin(a * 5 + (0 if s < 0 else math.pi)) * 3
        pygame.draw.rect(surf, dark, (x + s * 24 - 5, ty + 10, 10, 20))
        pygame.draw.circle(surf, plate, (x + s * 25, int(ty + 32 + sw)), 8)
        pygame.draw.circle(surf, dark, (x + s * 25, int(ty + 32 + sw)), 8, 2)
        pygame.draw.circle(surf, dark, (x + s * 24, int(ty + 6)), 12)
        pygame.draw.polygon(surf, plate, [(x + s * 24 - 5, ty - 2), (x + s * 24, ty - 14), (x + s * 24 + 5, ty - 2)])
    pygame.draw.circle(surf, dark, (x, int(ty - 6)), 10)
    pygame.draw.rect(surf, (255, 60, 40), (x - 6, ty - 8, 12, 4), border_radius=2)
    draw_glow(surf, x, ty - 6, (255, 40, 30), 18)
    pulse = 0.6 + 0.4 * math.sin(t * 6 + e.phase)
    pygame.draw.circle(surf, mix((200, 90, 20), (255, 220, 120), pulse), (x, int(ty + 18)), 7)
    draw_glow(surf, x, ty + 18, (255, 140, 30), int(20 + pulse * 6))
    if e.hp < e.maxhp:
        w = 46
        pygame.draw.rect(surf, (20, 6, 10), (x - w // 2 - 1, ty - 28, w + 2, 6))
        pygame.draw.rect(surf, (255, 70, 70), (x - w // 2, ty - 27, int(w * clamp(e.hp / e.maxhp, 0, 1)), 4))


def draw_variant(surf, e, x, y, t):
    colors = {"splitter": (255, 75, 190), "shielder": (75, 180, 255), "phantom": (175, 95, 255), "sniper": (255, 95, 95), "minelayer": (255, 150, 70)}
    c = mix(colors[e.kind], WHITE, clamp(e.flash / 0.22, 0, 1))
    draw_shadow(surf, x, y, e.r * 2.5, e.r * 0.8)
    draw_glow(surf, x, y - e.hh, c, e.r + 10)
    if e.kind == "splitter":
        pygame.draw.polygon(surf, shade(c, 0.55), ((x, y-38), (x+20, y-20), (x+15, y-2), (x, y+1), (x-15, y-2), (x-20, y-20)))
        pygame.draw.polygon(surf, c, ((x, y-34), (x+12, y-20), (x+8, y-8), (x-8, y-8), (x-12, y-20)))
        pygame.draw.circle(surf, WHITE, (x, y-21), 4)
    elif e.kind == "shielder":
        pygame.draw.circle(surf, (20, 32, 66), (x, y-e.hh), e.r)
        pygame.draw.circle(surf, c, (x, y-e.hh), e.r-4)
        pygame.draw.polygon(surf, (195, 230, 255), ((x+e.face*9,y-e.hh-18),(x+e.face*27,y-e.hh-10),(x+e.face*27,y-e.hh+12),(x+e.face*9,y-e.hh+18)))
        pygame.draw.line(surf, WHITE, (x+e.face*18,y-e.hh-10),(x+e.face*18,y-e.hh+10),2)
    elif e.kind == "phantom":
        flicker = 0.5 + 0.5*math.sin(t*18+e.phase)
        pygame.draw.polygon(surf, shade(c,0.5+flicker*0.4), ((x,y-48),(x+17,y-30),(x+13,y-8),(x,y+2),(x-13,y-8),(x-17,y-30)))
        pygame.draw.line(surf, WHITE, (x-9,y-30),(x+9,y-30),3)
        if e.state == "blink_wind": pygame.draw.circle(surf, c, (x,y-e.hh), e.r+12,2)
        if e.state == "slash": pygame.draw.arc(surf, WHITE, (x-36,y-58,72,72),-0.8,1.8,4)
    else:
        pygame.draw.polygon(surf, (30,20,45), ((x-15,y-42),(x+15,y-42),(x+12,y-8),(x-12,y-8)))
        pygame.draw.line(surf, c, (x-12,y-39),(x+12,y-39),4)
        pygame.draw.line(surf, (165,175,195),(x,y-28),(x+e.face*24,y-31),5)
        if e.state == "aim": pygame.draw.circle(surf, WHITE, (x,y-e.hh), 4)
    if e.hp < e.maxhp:
        ww=e.r*2; yy=y-e.hh-e.r-8
        pygame.draw.rect(surf,(18,8,24),(x-ww//2,yy,ww,4))
        pygame.draw.rect(surf,c,(x-ww//2,yy,int(ww*clamp(e.hp/e.maxhp,0,1)),3))


def draw_architect(surf, e, x, y, t):
    c=(255,190,75) if e.boss_phase==1 else (255,75,170)
    draw_shadow(surf,x,y+3,84,24)
    draw_glow(surf,x,y-e.hh,c,76)
    pygame.draw.polygon(surf,(24,18,44),((x,y-82),(x+42,y-52),(x+34,y-5),(x,y+4),(x-34,y-5),(x-42,y-52)))
    pygame.draw.polygon(surf,shade(c,0.55),((x,y-72),(x+29,y-48),(x+24,y-15),(x,y-8),(x-24,y-15),(x-29,y-48)))
    pygame.draw.circle(surf,WHITE,(x,y-48),8)
    for side in (-1,1):
        pygame.draw.line(surf,c,(x+side*25,y-38),(x+side*47,y-22),5)
        pygame.draw.circle(surf,c,(x+side*47,y-22),6)
    if e.hp<e.maxhp:
        pygame.draw.rect(surf,(20,6,16),(x-42,y-92,84,7))
        pygame.draw.rect(surf,c,(x-41,y-91,int(82*clamp(e.hp/e.maxhp,0,1)),5))


def draw_ravager(surf, e, x, y, t):
    c = mix((255, 120, 40), WHITE, clamp(e.flash / 0.22, 0, 1))
    dark = mix((110, 45, 20), WHITE, clamp(e.flash / 0.22, 0, 1))
    draw_shadow(surf, x, y, e.r * 2.6, e.r * 0.9)
    draw_glow(surf, x, y - e.hh, c, e.r + 10)
    a = e.anim
    for side in (-1, 1):
        lift = max(0.0, math.sin(a * 9 + (0 if side < 0 else math.pi))) * 4
        pygame.draw.line(surf, dark, (x + side * 6, y - 16), (x + side * 12, y - 2 - lift), 3)
    body_col = c if e.combo_hits % 2 == 0 else mix(c, (255, 230, 120), 0.5)
    pygame.draw.polygon(surf, dark, ((x, y - 40), (x + 16, y - 26), (x + 12, y - 4), (x, y + 1), (x - 12, y - 4), (x - 16, y - 26)))
    pygame.draw.polygon(surf, body_col, ((x, y - 36), (x + 11, y - 25), (x + 8, y - 8), (x, y - 3), (x - 8, y - 8), (x - 11, y - 25)))
    for k in (-6, 0, 6):
        pygame.draw.polygon(surf, (255, 235, 170), [(x + k - 2, y - 34), (x + k, y - 42), (x + k + 2, y - 34)])
    pygame.draw.circle(surf, (255, 245, 150), (int(x + e.face * 5), y - 28), 3)
    if e.state == "windup":
        pygame.draw.circle(surf, (255, 235, 100), (x, y - e.hh), e.r + 8, 2)
    if e.state == "retreat":
        draw_glow(surf, x, y - 20, (255, 160, 60), 20)
    if e.hp < e.maxhp:
        ww = e.r * 2; yy = y - e.hh - e.r - 8
        pygame.draw.rect(surf, (18, 8, 24), (x - ww // 2, yy, ww, 4))
        pygame.draw.rect(surf, c, (x - ww // 2, yy, int(ww * clamp(e.hp / e.maxhp, 0, 1)), 3))


ENEMY_DRAWERS = {"crawler": draw_crawler, "brute": draw_brute, "spitter": draw_special, "bomber": draw_special, "echo": draw_special, "splitter": draw_variant, "shielder": draw_variant, "phantom": draw_variant, "sniper": draw_variant, "architect": draw_architect, "ravager": draw_ravager, "minelayer": draw_variant}


class Mine:
    """Visible timed area-denial mine deployed by the MINE LAYER (S6)."""
    R = 9

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.fuse, self.arm_t = 6.0, 0.7
        self.dead = False

    def update(self, dt, game):
        self.arm_t -= dt
        self.fuse -= dt
        p = game.player
        if self.arm_t <= 0 and p.alive and not p.invincible:
            if math.hypot(p.x - self.x, p.y - self.y) < 26.0:
                self.explode(game)
                return
        if self.fuse <= 0:
            self.explode(game)

    def explode(self, game):
        self.dead = True
        game.blast(self.x, self.y, 92, 26, (255, 120, 45), hits_player_damage=22, cue="barrel")

    def draw(self, surf, t):
        blink = 0.5 + 0.5 * math.sin(t * (10.0 if self.arm_t > 0 else 5.0))
        draw_shadow(surf, self.x, self.y + 1, 16, 5, 60)
        pygame.draw.circle(surf, (40, 24, 30), (int(self.x), int(self.y)), self.R)
        col = mix((255, 92, 58), (255, 200, 120), blink)
        pygame.draw.circle(surf, col, (int(self.x), int(self.y)), self.R, 2)
        pygame.draw.circle(surf, col, (int(self.x), int(self.y)), 3)


class Enemy:
    def __init__(self, kind, x, y, wave):
        d = ENEMY_DEFS[kind]
        self.kind, self.d = kind, d
        self.x, self.y = x, y
        self.elite = None
        self.elite_color = (255,255,255)
        self.boss_phase = 1
        self.barrier_cd = 1.0
        self.summon_count = 0
        self.maxhp = d["hp"] * hp_mult(wave)
        self.hp = self.maxhp
        spd = d["speed"] * speed_mult(wave) * random.uniform(0.92, 1.08)
        if kind not in ("echo", "architect"):
            spd = min(spd, ENEMY_SPEED_CAP)
        self.speed = spd
        self.r, self.hh = d["radius"], d["hh"]
        self.kx = self.ky = 0.0
        self.flash = 0.0
        self.anim = random.random() * 6
        self.phase = random.random() * 6
        self.face = 1
        self.draw_angle = 0.0
        self.state = "walk"
        self.st = random.uniform(2.0, 4.0)
        self.cx = self.cy = 0.0
        self.dead = False
        self.shot_cd = random.uniform(0.8, 1.8)
        self.replay_t = random.random() * 2.0
        self.replay_fired = False
        self.last_replay_fired = False
        self.replay_aim = 0.0
        self.replay_dashing = False
        self.svx = self.svy = 0.0
        self.orbit_dir = 1 if random.random() < 0.5 else -1
        self.path = None
        self.path_i = 0
        self.path_target = None
        self.replan_cd = 0.0
        self.prog_x = self.prog_y = 0.0
        self.prog_t = 0.0
        self.prog_moved = 0.0
        self.prog_expected = 0.0
        self.est = EST_IDLE
        self.est_t = 0.0
        self.react_t = 0.0
        self.mem_x, self.mem_y, self.mem_t = x, y, 0.0
        self.stun_t = 0.0
        self.vuln_t = 0.0
        self.spot = None
        self.spot_t = 0.0
        self.flank = None
        self.flank_t = 0.0
        self.burst_t = random.uniform(0.8, 2.0)
        self.combo_hits = 0
        self.plate_hp = 0
        self.miniboss = False
        self.los_ph = random.randrange(3)
        self.seen = False
        # Architect boss state machine (S5)
        self.bsm = "search"
        self.bst = 0.0
        self.atk = None
        self.atk_step = ""
        self.atk_x = self.atk_y = 0.0
        self.atk_zones = ()
        self.atk_data = None
        self.shield_on = False
        self.dmg_taken_mult = 1.0
        self.last_atk = None
        self.drop_k = 0.0
        self.death_fx_t = 0.0
        self.defeat_started = False
        self.defeat_done = False
        self.summon_total = 0
        self.conduits = ()
        self.enrage_t = 0.0
        if kind == "architect":
            self.bsm, self.st, self.drop_k = "intro", 2.5, 1.0

    def set_est(self, game, s):
        if s != self.est:
            self.est = s
            self.est_t = 0.0

    def update(self, dt, game):
        p = game.player
        dx, dy = p.x - self.x, p.y - self.y
        dist = math.hypot(dx, dy) or 1.0
        nx, ny = dx / dist, dy / dist
        self.draw_angle = math.atan2(dy, dx)
        sp = self.speed
        wx, wy = nx, ny
        # ---- shared detection / state layer (echo and architect run their own logic)
        if self.kind not in ("echo", "architect"):
            if self.stun_t > 0:
                self.stun_t -= dt
                self.set_est(game, EST_STUN)
            else:
                if (int(self.est_t * FPS) + self.los_ph) % 3 == 0:
                    self.seen = (dist < ENEMY_DETECT.get(self.kind, 480.0)
                                 and game.line_clear(self.x, self.y, p.x, p.y, max(4.0, self.r * 0.4)))
                seen = self.seen
                if seen:
                    self.mem_x, self.mem_y, self.mem_t = p.x, p.y, 2.0
                    if self.est in (EST_IDLE, EST_DETECT):
                        self.set_est(game, EST_DETECT)
                        if self.react_t <= 0:
                            self.react_t = random.uniform(0.18, 0.42)
                elif self.est in (EST_PURSUE, EST_ATTACK, EST_REPOS):
                    self.mem_t -= dt
                    if self.mem_t <= 0:
                        self.set_est(game, EST_IDLE)
                if self.est == EST_DETECT:
                    self.react_t -= dt
                    if self.react_t <= 0:
                        self.set_est(game, EST_PURSUE)
            if self.est == EST_STUN:
                wx = wy = sp = 0.0
            elif self.est == EST_DETECT:
                sp *= 0.15
            elif self.est == EST_IDLE:
                sp *= 0.45
        if self.vuln_t > 0:
            self.vuln_t -= dt
        self.est_t += dt
        wx, wy, sp = BEHAVIOURS[self.kind](self, dt, game, p, dist, nx, ny, wx, wy, sp)
        self._finish_move(dt, game, p, wx, wy, sp, nx, ny, dist)

    def _finish_move(self, dt, game, p, wx, wy, sp, nx, ny, dist):
        dx, dy = p.x - self.x, p.y - self.y
        if self.state == "charge":
            pass  # committed charge lane: no avoidance, a wall hit stuns
        else:
            wx, wy, sp = game.nav_steer(self, wx, wy, sp, dt, nx, ny, dist)
        nx2 = self.x + (wx * sp + self.kx) * dt
        ny2 = self.y + (wy * sp + self.ky) * dt
        old_x, old_y = self.x, self.y
        self.x, self.y = game.move_solid(self.x, self.y, nx2, ny2, self.r * 0.5)
        k = max(0.0, 1 - 9 * dt)
        self.kx *= k
        self.ky *= k
        self.x, self.y = clamp_arena(self.x, self.y, self.r * 0.5)
        if (self.state == "charge" and self.stun_t <= 0
                and math.hypot(self.x - old_x, self.y - old_y) < sp * dt * 0.3):
            self.stun_t = 1.2
            self.set_est(game, EST_STUN)
            self.state = "walk"
            game.wall_impact(self.x + self.cx * (self.r + 6), self.y + self.cy * (self.r + 6),
                             -self.cx, -self.cy, None, 0, (255, 170, 60))
        # stuck rescue: < 25% progress over 0.6 s while trying to move
        self.prog_t += dt
        self.prog_moved += math.hypot(self.x - old_x, self.y - old_y)
        self.prog_expected += sp * dt
        if self.prog_t >= 0.6:
            if sp > 10.0 and self.prog_expected > 20.0 and self.prog_moved < self.prog_expected * 0.25:
                game.nav_stats["stuck"] += 1
                self.kx += -wy * 200.0 * self.orbit_dir
                self.ky += wx * 200.0 * self.orbit_dir
                self.path = None
                self.x, self.y = game.nearest_free(self.x, self.y, self.r * 0.5)
            self.prog_t = 0.0
            self.prog_moved = 0.0
            self.prog_expected = 0.0
        self.face = 1 if dx >= 0 else -1
        self.anim += dt * (1.0 + sp / 120.0 * 0.3)
        if self.flash > 0:
            self.flash -= dt

    # ---- per-kind behaviours (S3): each returns (wx, wy, sp)
    def _bh_crawler(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        if self.est == EST_STUN:
            return wx, wy, 0.0
        lead = min(dist / max(self.speed, 1.0), 0.6)
        ddx, ddy = p.x + p.mvx * lead - self.x, p.y + p.mvy * lead - self.y
        dl = math.hypot(ddx, ddy) or 1.0
        inx, iny = ddx / dl, ddy / dl
        if dist > 200:
            fx, fy = -ny * self.orbit_dir, nx * self.orbit_dir
            fw = 0.85
        else:
            fx = fy = fw = 0.0
        weave = math.sin(game.t * 5 + self.phase) * 0.35
        wx = inx + fx * fw - iny * weave
        wy = iny + fy * fw + inx * weave
        L = math.hypot(wx, wy) or 1.0
        return wx / L, wy / L, sp

    def _bh_brute(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        if self.est == EST_STUN:
            self.state, self.st = "walk", random.uniform(2.0, 3.5)
            return wx, wy, 0.0
        self.st -= dt
        if self.state == "walk":
            if self.st <= 0 and game.wave >= 3 and dist < 420:
                if game.line_clear(self.x, self.y, self.x + nx * (dist + 140),
                                   self.y + ny * (dist + 140), self.r * 0.5):
                    self.set_est(game, EST_ATTACK)
                    self.state, self.st = "wind", 0.6
                    game.sounds.play("telegraph")
                else:
                    self.st = 0.8
        elif self.state == "wind":
            sp = 0.0
            if self.st <= 0:
                self.set_est(game, EST_ATTACK)
                self.state, self.st = "charge", 0.65
                self.cx, self.cy = nx, ny
        elif self.state == "charge":
            wx, wy = self.cx, self.cy
            sp = self.speed * 3.4
            if self.st <= 0:
                self.state, self.st = "walk", random.uniform(3.0, 5.0)
        return wx, wy, sp

    def _bh_spitter(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        if self.est == EST_STUN:
            return wx, wy, 0.0
        los = game.line_clear(self.x, self.y, p.x, p.y, 6.0)
        self.spot_t -= dt
        spot_ok = (self.spot is not None and los and 200.0 <= dist <= 380.0)
        if spot_ok and self.spot_t > 0:
            pass
        else:
            self.spot = self._pick_ranger_spot(game, p)
            self.spot_t = 0.5
        self.shot_cd -= dt
        if (self.shot_cd <= 0 and dist < 560 and len(game.eshots) < MAX_BULLETS
                and id(self) in game.ranged_tokens and los):
            game.eshots.append(EnemyShot(self.x, self.y, nx * 245, ny * 245, 12.0))
            self.shot_cd = max(0.8, 1.8 - game.wave * 0.025)
        if not los:
            return nx, ny, sp
        if dist < 210:
            self.set_est(game, EST_REPOS)
            return -nx, -ny, sp
        if self.spot is not None:
            sx, sy = self.spot
            sd = math.hypot(sx - self.x, sy - self.y)
            if sd > 42:
                self.set_est(game, EST_REPOS)
                return (sx - self.x) / sd, (sy - self.y) / sd, sp
        if 210 <= dist <= 360:
            return -ny * self.orbit_dir, nx * self.orbit_dir, sp * 0.55
        return nx, ny, sp

    def _pick_ranger_spot(self, game, p):
        for _ in range(10):
            a = random.uniform(0, math.tau)
            sx, sy = p.x + math.cos(a) * 280.0, p.y + math.sin(a) * 280.0
            key = (int(sx // 20), int(sy // 20))
            if game.solid_at(sx, sy, 10.0):
                continue
            if not game.line_clear(sx, sy, p.x, p.y, 6.0):
                continue
            if key in game.ranger_spots:
                continue
            return (sx, sy)
        return None

    def _bh_bomber(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        if self.est == EST_STUN:
            return wx, wy, 0.0
        self.set_est(game, EST_PURSUE if dist >= 62 else EST_ATTACK)
        if self.state == "wind":
            self.st -= dt
            sp = self.speed * 0.15
            if self.st <= 0:
                game.blast(self.x, self.y, 92, 0.0, (255, 100, 35),
                           hits_player=True, hits_player_damage=26, hits_enemies=False)
                game.kill_enemy(self)
                return wx, wy, 0.0
        elif dist < 62:
            self.state, self.st = "wind", 0.65
            sp = self.speed * 0.2
        return wx, wy, sp

    def _bh_splitter(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        if self.est == EST_STUN:
            return wx, wy, 0.0
        w = math.sin(game.t * 4 + self.phase) * 0.45
        wx, wy = nx - ny * w, ny + nx * w
        return wx, wy, sp

    def _bh_shielder(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        if self.est == EST_STUN:
            return wx, wy, 0.0
        if dist < 75:
            wx, wy = -nx, -ny
        return wx, wy, sp

    def _bh_phantom(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        if self.est == EST_STUN:
            return wx, wy, 0.0
        self.st -= dt
        if self.state == "walk":
            if dist < 260 and self.st <= 0:
                self.set_est(game, EST_ATTACK)
                self.state, self.st = "blink_wind", 0.62
                self.cx, self.cy = nx, ny
                game.rings.append([self.x, self.y, 0.0, 0.62, 44, (170, 95, 255)])
                game.sounds.play("phantom")
        elif self.state == "blink_wind":
            sp = 0
            if self.st <= 0:
                side = -1 if random.random() < 0.5 else 1
                base = math.atan2(self.cy, self.cx)
                landed = False
                for da in (0.0, 0.6, -0.6, 1.2, -1.2):
                    aa = base + math.pi * 0.5 * side + da
                    tx = p.x + math.cos(aa) * 88
                    ty = p.y + math.sin(aa) * 88
                    if game.solid_at(tx, ty, self.r * 0.5) or not game.line_clear(tx, ty, p.x, p.y, 6.0):
                        continue
                    self.x, self.y = game.safe_spawn(tx, ty, self.r * 0.5)
                    self.vuln_t = 0.6
                    landed = True
                    break
                if not landed:
                    self.state, self.st = "walk", 0.9
                    return wx, wy, sp
                self.state, self.st = "slash", 0.34
                game.rings.append([self.x, self.y, 0.0, 0.34, 72, (210, 110, 255)])
        elif self.state == "slash":
            sp = 0
            if self.st <= 0:
                if dist < 82 and not p.invincible:
                    game.hit_player(22, self.x, self.y)
                self.state, self.st = "walk", 1.6
        return wx, wy, sp

    def _bh_sniper(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        if self.est == EST_STUN:
            self.state = "walk"
            return wx, wy, 0.0
        if self.state == "aim":
            self.set_est(game, EST_ATTACK)
            sp = 0
            self.st -= dt
            if self.st > 0.35:
                self.cx = math.atan2(p.y - self.y, p.x - self.x)
                self.cy = math.sin(self.cx)
            if self.st <= 0 and len(game.eshots) < MAX_BULLETS:
                game.eshots.append(EnemyShot(self.x, self.y, math.cos(self.cx) * 650, math.sin(self.cx) * 650, 20))
                game.sounds.play("sniper_fire")
                self.state, self.shot_cd = "walk", 2.4
            return wx, wy, sp
        self.shot_cd -= dt
        if (self.shot_cd <= 0 and dist < 700 and id(self) in game.ranged_tokens
                and game.line_clear(self.x, self.y, p.x, p.y, 6.0)):
            self.state, self.st = "aim", 1.05
            self.cx = math.atan2(p.y - self.y, p.x - self.x)
            self.cy = math.sin(self.cx)
            sp = 0
        return wx, wy, sp

    def _pick_flank_spot(self, game, p):
        """Claim an unclaimed flanking cell ~90 deg off the player so several
        Ravagers spread around the target instead of queueing on one lane."""
        for _ in range(8):
            base = math.atan2(self.y - p.y, self.x - p.x)
            a = base + self.orbit_dir * (math.pi / 2) + random.uniform(-0.4, 0.4)
            r = random.uniform(190.0, 250.0)
            sx, sy = p.x + math.cos(a) * r, p.y + math.sin(a) * r
            key = (int(sx // 20), int(sy // 20))
            if game.solid_at(sx, sy, 10.0):
                continue
            if key in game.flank_spots:
                continue
            return (sx, sy)
        return None

    def _bh_ravager(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        if self.est == EST_STUN:
            self.state = "walk"
            self.flank = None
            return wx, wy, 0.0
        self.st -= dt
        if self.state == "walk":
            self.shot_cd -= dt
            if dist < 95 and self.shot_cd <= 0:
                self.set_est(game, EST_ATTACK)
                self.state, self.st = "combo_wind", 0.3
                self.combo_hits = 0
                return wx, wy, 0.0
            self.burst_t -= dt
            if self.burst_t <= 0 and 120 < dist < 520:
                self.state, self.st = "dash", 0.35
                self.burst_t = random.uniform(1.4, 2.6)
                return nx, ny, sp * 2.1
            if dist > 200:
                # Shared flank claim: steer to a spread-out approach point.
                self.flank_t -= dt
                if self.flank is None or self.flank_t <= 0:
                    self.flank = self._pick_flank_spot(game, p)
                    self.flank_t = 0.6
                if self.flank is not None:
                    sx, sy = self.flank
                    sd = math.hypot(sx - self.x, sy - self.y)
                    if sd > 30:
                        fx, fy = (sx - self.x) / sd, (sy - self.y) / sd
                        w = math.sin(game.t * 6 + self.phase) * 0.25
                        return fx - fy * w, fy + fx * w, sp
            else:
                self.flank = None
            if dist > 140:
                w = math.sin(game.t * 6 + self.phase) * 0.55
                wx, wy = nx - ny * w, ny + nx * w
            return wx, wy, sp
        if self.state == "dash":
            if self.st <= 0:
                self.state = "walk"
            return nx, ny, sp * 2.1
        if self.state == "combo_wind":
            if self.st <= 0:
                self.state, self.st = "combo", 0.66
            return wx, wy, 0.0
        if self.state == "combo":
            marks = (0.44, 0.22, 0.0)
            while self.combo_hits < 3 and self.st <= marks[self.combo_hits]:
                if dist < 105 and not p.invincible:
                    game.hit_player(13, self.x, self.y)
                game.sounds.play("hit")
                self.combo_hits += 1
            if self.st <= 0:
                self.set_est(game, EST_REPOS)
                self.state, self.st = "retreat", 0.7
                self.orbit_dir *= -1
            return wx, wy, 0.0
        if self.state == "retreat":
            if self.st <= 0:
                self.state = "walk"
            return -nx, -ny, sp
        return wx, wy, sp

    def _bh_minelayer(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        if self.est == EST_STUN:
            return wx, wy, 0.0
        self.mine_cd = getattr(self, "mine_cd", random.uniform(1.2, 2.2)) - dt
        if self.mine_cd <= 0 and dist < 460.0 and len(game.mines) < MAX_MINES:
            game.mines.append(Mine(self.x, self.y))
            game.burst(self.x, self.y, 8, (255, 150, 70), 6, 90, 2, 220, True, 0.3)
            self.set_est(game, EST_ATTACK)
            self.mine_cd = 2.6
        if dist < 210.0:
            self.set_est(game, EST_REPOS)
            return -nx, -ny, sp
        if dist > 320.0:
            return nx, ny, sp
        return -math.sin(math.atan2(ny, nx)), math.cos(math.atan2(ny, nx)), sp * 0.8

    def _bh_echo(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        history = game.history
        if history:
            self.replay_t += dt
            tx, ty, aim, fired, dashing = history[int(self.replay_t * FPS) % len(history)]
            dx, dy = tx - self.x, ty - self.y
            gap = math.hypot(dx, dy) or 1.0
            wx, wy = dx / gap, dy / gap
            sp = self.speed * (2.1 if dashing else 1.0)
            self.replay_fired = fired
            self.replay_aim = aim
            self.replay_dashing = dashing
            if fired and not self.last_replay_fired and len(game.eshots) < MAX_BULLETS:
                game.eshots.append(EnemyShot(self.x, self.y, math.cos(aim) * 360, math.sin(aim) * 360, 12))
            self.last_replay_fired = fired
        self.shot_cd -= dt
        if self.shot_cd <= 0 and len(game.eshots) < MAX_BULLETS:
            ang = math.atan2(p.y - self.y, p.x - self.x)
            game.eshots.append(EnemyShot(self.x, self.y, math.cos(ang) * 295, math.sin(ang) * 295, 12))
            self.shot_cd = 1.35
        return wx, wy, sp

    def _bh_architect(self, dt, game, p, dist, nx, ny, wx, wy, sp):
        self.bst += dt
        if self.bsm == "intro":
            self.st -= dt
            self.drop_k = max(0.0, self.drop_k - dt / 2.2)
            if self.st <= 0.0:
                self.bsm = "search"
                self.shot_cd = 0.8
            return 0.0, 0.0, 0.0
        if self.bsm == "defeated":
            self.st -= dt
            self.death_fx_t -= dt
            if self.death_fx_t <= 0.0:
                self.death_fx_t = 0.3
                gx, gy = self.x + random.uniform(-44, 44), self.y - random.uniform(0, 80)
                game.burst(gx, gy, 10, (255, 180, 90), 16, 260, 4, 430, True, 0.5)
                game.rings.append([gx, gy, 0.0, 0.4, 70, (255, 160, 60)])
                game.shake = max(game.shake, 7)
                game.sounds.play("bomber")
            if self.st <= 0.0:
                self.defeat_done = True
                for _ in range(14):
                    if len(game.pickups) < MAX_PICKUPS:
                        game.pickups.append(Coin(self.x + random.uniform(-90, 90),
                                                 self.y + random.uniform(-60, 60)))
                if len(game.pickups) < MAX_PICKUPS:
                    game.pickups.append(Heart(self.x, self.y - 30))
                if len(game.pickups) < MAX_PICKUPS:
                    game.pickups.append(PowerPickup(self.x + 44, self.y,
                                                    random.choice(("shield", "bomb", "overcharge"))))
                bonus = int(BOSS_DEFEAT_BONUS * game.mult)
                game.score += bonus
                game.add_text(self.x, self.y - 84, "+%d" % bonus, GOLD, 34)
                game.white_flash_t = 0.5
                game.slowmo_t = 0.0
                game.boss_banner, game.boss_banner_t = "BOSS DEFEATED", 2.5
                game.sounds.play("wave_clear")
                game.boss_ref = None
                game.kill_enemy(self)
            return 0.0, 0.0, 0.0
        if self.boss_phase == 1 and self.hp <= self.maxhp * (2.0 / 3.0):
            self._enter_phase2(game)
        elif self.boss_phase == 2 and self.bsm not in ("defensive", "staggered") \
                and self.hp <= self.maxhp / 3.0:
            self.boss_phase = 3
            game.sounds.play("boss_phase")
            game.edge_flash_c, game.edge_flash_t = (255, 60, 60), 0.5
            game.rings.append([self.x, self.y, 0.0, 0.9, 210, (255, 70, 70)])
            game.shake = max(game.shake, 13)
            game.boss_banner, game.boss_banner_t = "THE ARCHITECT - OVERLOAD", 2.2
            self.shot_cd = min(self.shot_cd, 0.5)
        if self.bsm == "defensive":
            self._update_defensive(dt, game)
            return 0.0, 0.0, 0.0
        if self.bsm == "staggered":
            self.st -= dt
            if self.st <= 0.0:
                self.dmg_taken_mult = 1.0
                self.bsm = "search"
                self.shot_cd = 0.5
            return 0.0, 0.0, 0.0
        if self.enrage_t > 0.0:
            self.enrage_t -= dt
            self.shot_cd -= dt * 0.8
        if self.bsm == "enraged":
            if self.enrage_t <= 0.0:
                self.bsm = "search"
                self.shot_cd = min(self.shot_cd, 0.4)
            if self.shot_cd <= 0.0:
                self._boss_begin_attack(game, p, dist)
            return wx, wy, sp * 0.5
        if self.bsm == "attack":
            self._boss_attack(dt, game, p, dist)
            return 0.0, 0.0, 0.0
        # ---- search/pursue: keep the caller's flow-field steering, hold barriers, pick attacks
        self.barrier_cd -= dt
        if self.barrier_cd <= 0 and len(game.boss_barriers) < 2:
            game.create_boss_barrier(self.x + nx * 88, self.y + ny * 88)
            self.barrier_cd = 5.2 if self.boss_phase == 1 else 3.8
        self.shot_cd -= dt
        if self.shot_cd <= 0.0:
            self._boss_begin_attack(game, p, dist)
            return 0.0, 0.0, 0.0
        return wx, wy, sp

    def _boss_begin_attack(self, game, p, dist):
        pool = []
        for atk in BOSS_ATTACKS:
            if atk["min_phase"] > self.boss_phase:
                continue
            if atk["name"] == self.last_atk and len(BOSS_ATTACKS) > 1:
                continue
            rng = atk.get("range")
            if rng is not None and dist > rng:
                continue
            w = atk["weight"]
            if dist < 190 and atk["name"] == "HEAVY STRIKE":
                w *= 2.0
            if dist > 330 and atk["name"] in ("BARRAGE", "SHOCKWAVE", "DENIAL"):
                w *= 1.5
            if dist > 330 and atk["name"] == "HEAVY STRIKE":
                w *= 0.2
            pool.append((atk, w))
        if not pool:
            self.shot_cd = 0.6
            return
        total = sum(w for _, w in pool)
        pick = random.uniform(0.0, total)
        for atk, w in pool:
            pick -= w
            if pick <= 0.0:
                break
        else:
            atk = pool[-1][0]
        tel = atk["telegraph"]
        if self.boss_phase == 3:
            tel = max(BOSS_P3_TELEGRAPH_MIN, tel * 0.75)
        self.atk = atk
        self.atk_step = "telegraph"
        self.bsm = "attack"
        self.st = tel
        self.atk_data = {"tele_max": tel}
        self.last_atk = atk["name"]
        game.sounds.play("telegraph")
        name = atk["name"]
        if name == "HEAVY STRIKE":
            self.atk_x, self.atk_y = p.x, p.y
        elif name == "CHARGE":
            self.cx = math.atan2(p.y - self.y, p.x - self.x)
        elif name == "DENIAL":
            zones = [(p.x, p.y), (p.x + random.uniform(-70, 70), p.y + random.uniform(-70, 70))]
            safe_y = random.uniform(AY0 + 90, AY1 - 90)
            tries = 0
            while len(zones) < 5 and tries < 24:
                tries += 1
                zx = random.uniform(AX0 + 80, AX1 - 80)
                zy = random.uniform(AY0 + 60, AY1 - 40)
                if abs(zy - safe_y) < 95:
                    continue
                if all((zx - ox) ** 2 + (zy - oy) ** 2 > 150 ** 2 for ox, oy in zones):
                    zones.append((zx, zy))
            self.atk_zones = tuple(zones)
            self.atk_data["safe_y"] = safe_y

    def _boss_end_attack(self, game):
        cd = self.atk["cd"]
        chained = False
        if self.boss_phase == 3 and self.hp > 0 and random.random() < 0.45:
            chained = True
        self.atk = None
        self.atk_step = ""
        self.atk_data = None
        self.atk_zones = ()
        self.bsm = "enraged" if self.enrage_t > 0.0 else "search"
        self.shot_cd = 0.0 if chained else cd

    def _boss_attack(self, dt, game, p, dist):
        atk = self.atk
        if atk is None:
            self.bsm = "search"
            return
        name = atk["name"]
        self.st -= dt
        if self.atk_step == "telegraph":
            if self.st <= 0.0:
                self.atk_step = "windup" if atk["windup"] > 0.0 else "active"
                self.st = atk["windup"] if atk["windup"] > 0.0 else atk["active"]
                self.atk_data["t"] = 0.0
                if name == "DENIAL":
                    for zx, zy in self.atk_zones:
                        game.add_dynamic_hazard(zx, zy, 70, 0.0, atk["active"], atk["damage"])
                    game.sounds.play("bomber")
                elif name == "SHOCKWAVE":
                    game.sounds.play("boss_phase")
                elif name == "HEAVY STRIKE":
                    pass
            return
        if self.atk_step == "windup":
            if self.st <= 0.0:
                self.atk_step = "active"
                self.st = atk["active"]
                self.atk_data["t"] = 0.0
                if name == "BARRAGE":
                    base = math.atan2(p.y - self.y, p.x - self.x)
                    n = 5 if self.boss_phase == 1 else 7
                    if len(game.eshots) + n <= MAX_BULLETS:
                        for i in range(n):
                            aa = base + (i - (n - 1) / 2.0) * 0.16
                            game.eshots.append(EnemyShot(self.x, self.y, math.cos(aa) * 340,
                                                         math.sin(aa) * 340, atk["damage"]))
            return
        if self.atk_step == "active":
            self.atk_data["t"] = self.atk_data.get("t", 0.0) + dt
            if name == "HEAVY STRIKE":
                if not self.atk_data.get("hit"):
                    self.atk_data["hit"] = True
                    ax, ay = self.atk_x, self.atk_y
                    game.rings.append([ax, ay, 0.0, 0.45, 150, (255, 120, 60)])
                    game.burst(ax, ay, 12, (255, 170, 80), 26, 320, 4, 440, True, 0.55)
                    game.shake = max(game.shake, 14)
                    game.hitstop_frames = max(game.hitstop_frames, 2)
                    game.sounds.play("bomber")
                    game.decals.append([ax, ay, 26, 3.5, (20, 16, 22)])
                    if p.alive and math.hypot(p.x - ax, p.y - ay) < 158:
                        if game.raycast(ax, ay, p.x, p.y, 4.0, "shot") is None:
                            game.hit_player(atk["damage"], ax, ay)
            elif name == "SHOCKWAVE":
                t01 = clamp(self.atk_data["t"] / atk["active"], 0.0, 1.0)
                ring = 60 + 460 * t01
                if not self.atk_data.get("hit") and p.alive:
                    d = math.hypot(p.x - self.x, p.y - self.y)
                    if abs(d - ring) < 32 and d > 40:
                        if game.raycast(self.x, self.y, p.x, p.y, 4.0, "shot") is None:
                            self.atk_data["hit"] = True
                            game.hit_player(atk["damage"], self.x, self.y)
            elif name == "BARRAGE":
                if self.boss_phase >= 2 and self.atk_data["t"] >= 0.09:
                    self.atk_data["t"] = 0.0
                    aa = self.atk_data.get("spiral", math.atan2(p.y - self.y, p.x - self.x)) + 0.55
                    self.atk_data["spiral"] = aa
                    if len(game.eshots) + 1 <= MAX_BULLETS:
                        game.eshots.append(EnemyShot(self.x, self.y, math.cos(aa) * 330,
                                                     math.sin(aa) * 330, atk["damage"]))
            elif name == "SUMMON":
                if not self.atk_data.get("hit"):
                    self.atk_data["hit"] = True
                    made = 0
                    while made < 2 and self.summon_total < BOSS_SUMMON_CAP \
                            and len(game.enemies) < MAX_ENEMIES:
                        sx, sy = game.edge_spawn(240)
                        kind2 = "crawler" if random.random() < 0.6 else "splitter"
                        game.enemies.append(Enemy(kind2, sx, sy, game.wave))
                        game.wave_total += 1
                        self.summon_total += 1
                        made += 1
                    game.rings.append([self.x, self.y, 0.0, 0.5, 120, (255, 120, 220)])
                    game.sounds.play("boss_spawn")
            elif name == "CHARGE":
                sp = 660.0
                step = sp * dt
                ca, sa = math.cos(self.cx), math.sin(self.cx)
                hit = game.raycast(self.x, self.y, self.x + ca * (step + self.r), self.y + sa * (step + self.r),
                                   self.r, "move")
                nxp, nyp = self.x + ca * step, self.y + sa * step
                # Stage R: border is whatever clamp_arena would move (trapezoid-aware).
                cxp, cyp = clamp_arena(nxp, nyp, self.r)
                border = (cxp != nxp or cyp != nyp)
                if hit is not None or border:
                    if hit is not None:
                        hx, hy = hit[1], hit[2]
                        game.wall_impact(hx, hy, hit[3], hit[4], hit[5], 0.0, (255, 150, 60))
                    else:
                        hx, hy = cxp, cyp
                    game.burst(self.x + ca * self.r, self.y + sa * self.r, 14, (255, 190, 90), 20, 300, 3, 460, True, 0.5)
                    game.shake = max(game.shake, 15)
                    game.sounds.play("smash")
                    self.bsm = "staggered"
                    self.st = 2.0
                    self.dmg_taken_mult = 1.5
                    game.boss_banner, game.boss_banner_t = "THE ARCHITECT IS STAGGERED", 1.6
                    self.atk = None
                    self.atk_step = ""
                    self.atk_data = None
                    return
                self.x += ca * step
                self.y += sa * step
                self.x, self.y = clamp_arena(self.x, self.y, self.r)
                if p.alive and not self.atk_data.get("hit") and \
                        math.hypot(p.x - self.x, p.y - self.y) < self.r + p.R + 8:
                    self.atk_data["hit"] = True
                    game.hit_player(atk["damage"], self.x, self.y)
            if self.st <= 0.0:
                self.atk_step = "recovery"
                self.st = atk["recovery"]
            return
        if self.atk_step == "recovery" and self.st <= 0.0:
            self._boss_end_attack(game)

    def _enter_phase2(self, game):
        self.boss_phase = 2
        self.bsm = "defensive"
        self.st = 10.0
        self.shield_on = True
        self.atk = None
        self.atk_step = ""
        self.atk_zones = ()
        game.sounds.play("boss_phase")
        game.edge_flash_c, game.edge_flash_t = (255, 150, 60), 0.45
        game.rings.append([self.x, self.y, 0.0, 0.8, 170, (255, 150, 60)])
        game.shake = max(game.shake, 10)
        game.boss_banner, game.boss_banner_t = "THE ARCHITECT - ESCALATION", 2.2
        self.conduits = ()
        placed = []
        p = game.player
        for side in (-1, 1):
            ob = None
            for attempt in range(14):
                ang = math.pi / 2.0 * side + random.uniform(-1.1, 1.1)
                rad = 170.0 + attempt * 26.0
                cx = clamp(self.x + math.cos(ang) * rad, AX0 + 60, AX1 - 100)
                cy = clamp(self.y + math.sin(ang) * rad, AY0 + 50, AY1 - 60)
                cx, cy = game.nearest_free(cx, cy, 24)
                cand = ("destructible", int(cx) - 17, int(cy) - 15, 34, 30)
                ccx, ccy = cand[1] + 17, cand[2] + 15
                if math.hypot(ccx - p.x, ccy - p.y) < 90.0:
                    continue
                if any(game._circle_hits_obstacle(ccx, ccy, 20, other) for other in game.obstacles):
                    continue
                ob = cand
                break
            if ob is None:
                continue
            game.obstacles.append(ob)
            game.destructibles[ob] = {"hp": BOSS_CONDUIT_HP, "explosive": False, "conduit": True}
            game.block_surfaces[ob] = build_block_surface(ob, game.arena_theme)
            placed.append(ob)
        self.conduits = tuple(placed)
        game.nav_dirty = True

    def _update_defensive(self, dt, game):
        p = game.player
        self.shot_cd = 1.0
        alive = tuple(ob for ob in self.conduits if ob in game.destructibles)
        if not alive:
            self.shield_on = False
            self.bsm = "staggered"
            self.st = 2.0
            self.dmg_taken_mult = 2.0
            game.boss_banner, game.boss_banner_t = "SHIELD BROKEN", 1.6
            game.sounds.play("smash")
            game.rings.append([self.x, self.y, 0.0, 0.7, 150, (255, 220, 120)])
            game.shake = max(game.shake, 12)
            return
        self.st -= dt
        if self.st <= 0.0:
            self.shield_on = False
            self.bsm = "enraged"
            self.enrage_t = 6.0
            game.boss_banner, game.boss_banner_t = "THE ARCHITECT ENRAGES", 1.8
            game.sounds.play("boss_phase")
            game.shake = max(game.shake, 9)

    def draw_boss_attack_fx(self, surf, t):
        atk, step = self.atk, self.atk_step
        if atk is None:
            return
        name = atk["name"]
        if name == "HEAVY STRIKE" and step == "telegraph":
            k = 1.0 - self.st / max(0.01, self.atk_data["tele_max"])
            pulse = 0.45 + 0.3 * math.sin(t * 10)
            pygame.draw.circle(surf, (255, 90, 60), (int(self.atk_x), int(self.atk_y)), 150, 3)
            pygame.draw.circle(surf, mix((40, 8, 8), (255, 70, 50), 0.25 + 0.3 * pulse),
                               (int(self.atk_x), int(self.atk_y)), int(150 * min(1.0, k + 0.15)))
        elif name == "SHOCKWAVE":
            if step == "telegraph":
                pulse = 0.5 + 0.5 * math.sin(t * 12)
                pygame.draw.circle(surf, mix((90, 40, 110), (200, 110, 255), pulse),
                                   (int(self.x), int(self.y)), int(self.r + 26), 3)
            elif step == "active":
                ring = 60 + 460 * clamp(self.atk_data["t"] / atk["active"], 0.0, 1.0)
                pygame.draw.circle(surf, (200, 110, 255), (int(self.x), int(self.y)), int(ring), 5)
                pygame.draw.circle(surf, (255, 190, 255), (int(self.x), int(self.y)), int(ring), 2)
        elif name == "BARRAGE" and step in ("telegraph", "windup"):
            pulse = 0.5 + 0.5 * math.sin(t * 14)
            pygame.draw.line(surf, mix((90, 30, 30), (255, 80, 80), pulse),
                             (self.x, self.y - self.hh),
                             (self.x + math.cos(self.draw_angle) * 420,
                              self.y - self.hh + math.sin(self.draw_angle) * 420), 2)
        elif name == "CHARGE" and step == "telegraph":
            ca, sa = math.cos(self.cx), math.sin(self.cx)
            hw = self.r + 14
            length = 560
            pts = [(self.x + ca * 20 - sa * hw, self.y + sa * 20 + ca * hw),
                   (self.x + ca * length - sa * hw, self.y + sa * length + ca * hw),
                   (self.x + ca * length + sa * hw, self.y + sa * length - ca * hw),
                   (self.x + ca * 20 + sa * hw, self.y + sa * 20 - ca * hw)]
            pulse = 0.4 + 0.35 * math.sin(t * 10)
            pygame.draw.polygon(surf, mix((60, 20, 10), (255, 120, 50), pulse), pts, 3)
        elif name == "DENIAL":
            for zx, zy in self.atk_zones:
                pulse = 0.5 + 0.5 * math.sin(t * 9 + zx * 0.01)
                pygame.draw.circle(surf, mix((70, 20, 90), (230, 80, 220), pulse), (int(zx), int(zy)), 70, 3)
    def draw(self, surf, t):
        frames = _enemy_sprite_cache.get(self.kind)
        if frames:
            frame = int(self.anim * 4.0) % 3
            facing = 0 if self.face > 0 else 1
            sprite = frames[frame][facing]
            ux, uy = cast_dir(self.x, self.y)
            draw_shadow(surf, self.x + ux * self.r * .9, self.y + 2 + uy * self.r * .3, self.r * 3.0, self.r * .9, 50)
            bs, bfx, bfy = bucket_sprite((self.kind, frame, facing), sprite, depth_bucket(self.y))
            bdrop = int(110.0 * self.drop_k) if self.kind == "architect" else 0
            surf.blit(bs, (int(self.x) - bfx, int(self.y) - bfy - bdrop))
            if self.flash > 0:
                k = clamp(self.flash / .22, 0, 1)
                draw_glow(surf, self.x, self.y - self.hh, (205, 245, 255), int(self.r + 14))
                pygame.draw.ellipse(surf, shade(WHITE, .45 + .55 * k),
                                    (self.x - self.r * .8, self.y - self.hh - self.r * .8,
                                     self.r * 1.6, self.r * 1.35), 2)
            if self.hp < self.maxhp:
                width = int(self.r * 2)
                yy = int(self.y - self.hh - self.r - 9)
                pygame.draw.rect(surf, (17, 7, 24), (self.x-width//2, yy, width, 4))
                pygame.draw.rect(surf, (255, 75, 100), (self.x-width//2, yy, int(width*clamp(self.hp/self.maxhp,0,1)), 3))
        else:
            ENEMY_DRAWERS[self.kind](surf, self, int(self.x), int(self.y), t)
        if self.elite:
            draw_glow(surf, self.x, self.y-self.hh, self.elite_color, self.r+20)
            pygame.draw.circle(surf, self.elite_color, (int(self.x),int(self.y-self.hh)), self.r+8,2)
        if self.kind == "architect":
            core = ((120, 240, 255), (255, 150, 60), (255, 70, 60))[self.boss_phase - 1]
            pulse = 0.6 + 0.4 * math.sin(t * 5.0)
            draw_glow(surf, self.x, self.y - self.hh, core, int(self.r * (0.9 + 0.5 * pulse)))
            pygame.draw.circle(surf, core, (int(self.x), int(self.y - self.hh - bdrop_y(self))),
                               max(3, int(self.r * 0.28)))
            if self.shield_on:
                pygame.draw.circle(surf, (140, 205, 255), (int(self.x), int(self.y - self.hh)),
                                   int(self.r + 16), 3)
                draw_glow(surf, self.x, self.y - self.hh, (110, 180, 255), self.r + 24)
            if self.bsm == "staggered":
                pygame.draw.circle(surf, (255, 220, 120), (int(self.x), int(self.y - self.hh)),
                                   int(self.r + 12), 3)
            if self.boss_phase == 3 and int(t * 14) % 2 == 0:
                for _ in range(2):
                    aa = random.uniform(0.0, TAU)
                    pygame.draw.line(surf, (200, 230, 255),
                                     (self.x, self.y - self.hh),
                                     (self.x + math.cos(aa) * (self.r + 18),
                                      self.y - self.hh + math.sin(aa) * (self.r + 18) * 0.6), 1)
            self.draw_boss_attack_fx(surf, t)
        if self.kind == "brute" and self.state == "wind":
            ux, uy = math.cos(self.draw_angle), math.sin(self.draw_angle)
            for k in range(4):
                dd = self.r * 2 + k * 26
                pygame.draw.line(surf, (255, 170, 60),
                                 (self.x + ux * dd, self.y + uy * dd),
                                 (self.x + ux * (dd + 14), self.y + uy * (dd + 14)), 3)
        if self.miniboss and self.plate_hp > 0:
            pygame.draw.circle(surf, (255, 170, 70), (int(self.x), int(self.y - self.hh)),
                               int(self.r + 4), 4)
        if self.vuln_t > 0:
            pygame.draw.circle(surf, (210, 110, 255), (int(self.x), int(self.y - self.hh)),
                               int(self.r + 10), 2)


BEHAVIOURS = {k: getattr(Enemy, "_bh_" + k) for k in ENEMY_DEFS}


# --------------------------------------------------------------------- player
class Player:
    R = 11

    def __init__(self):
        self.reset()

    def reset(self):
        self.x, self.y = (AX0 + AX1) / 2, (AY0 + AY1) / 2
        self.hp = self.max_hp = 100
        self.shield = 0
        self.coins = 0
        self.dmg_mult = 1.0
        self.rate_mult = 1.0
        self.weapon = "pistol"
        self.weapons = {"pistol": 1}
        self.cool = 0.0
        self.aim = 0.0
        self.alive = True
        self.dash_t = self.dash_cd = self.dash_inv = 0.0
        self.dash_max_charges = self.dash_charges = 1
        self.dash_reload = 0.0
        self.dash_blast = False
        self.echo_resonance = 0
        self.phase_dash = 0
        self.momentum = 0
        self.second_wind = 0
        self.dash_hit = set()
        self.magnet_t = 0.0
        self.overcharge_t = 0.0
        self.dvx = self.dvy = 0.0
        self.inv = 0.0
        self.flash = 0.0
        self.muzzle = 0.0
        self.muzzle_color = CYAN
        self.rail_charge = 0.0
        self.rail_charging = False
        self.anim = 0.0
        self.moving = False
        self.trail = []
        self.trail_t = 0.0
        self.kx = self.ky = 0.0
        self.mvx = self.mvy = 0.0      # smoothed input velocity (accel / decel)
        self.speed_now = 0.0           # real measured speed for animation
        self.walk_phase = 0.0

    @property
    def invincible(self):
        return self.inv > 0 or self.dash_inv > 0

    def frame_index(self):
        """Cached Warden frame: 0 = standing, walk cycle 1,0,2,0 driven by real speed."""
        if self.speed_now < 18.0:
            return 0
        return (1, 0, 2, 0)[int(self.walk_phase) % 4]

    def muzzle_tip(self):
        """Screen-space tip of the gun barrel; draw_gun() and Game.fire() both use this."""
        L = GUN_LEN.get(self.weapon, 24)
        return (self.x + math.cos(self.aim) * L, self.y - SHOULDER_DY + math.sin(self.aim) * L)

    def draw_gun(self, surf, x, y):
        """Live weapon drawn from the shoulder point along the real aim angle."""
        ca, sa = math.cos(self.aim), math.sin(self.aim)
        L = GUN_LEN.get(self.weapon, 24)
        sx, sy = x, y - SHOULDER_DY
        hx, hy = sx + ca * 10, sy + sa * 10
        ex, ey = sx + ca * L, sy + sa * L
        pygame.draw.line(surf, (70, 80, 140), (sx, sy), (hx, hy), 5)
        barrel = (150, 160, 195) if self.weapon == "pistol" else (170, 182, 210)
        pygame.draw.line(surf, (70, 80, 140), (hx, hy), (hx + ca * 5, hy + sa * 5), 8 if self.weapon == "scatter" else 5)
        if self.weapon == "railgun":
            pygame.draw.line(surf, (95, 72, 48), (hx, hy), (ex, ey), 8)
            pygame.draw.line(surf, (255, 220, 130), (hx, hy - 2), (ex, ey - 2), 2)
        else:
            pygame.draw.line(surf, barrel, (hx, hy), (ex, ey), 8 if self.weapon == "scatter" else 6)
        accent = ((85, 250, 255) if self.weapon == "beam" else (255, 190, 80) if self.weapon == "scatter"
                  else (255, 205, 85) if self.weapon == "railgun" else (80, 225, 255) if self.weapon == "arc" else CYAN)
        pygame.draw.line(surf, accent, (ex - ca * 3, ey - sa * 3), (ex, ey), 3)
        if self.weapon == "scatter":
            pygame.draw.line(surf, (230, 240, 255), (hx + ca * 2 - sa * 3, hy + sa * 2 + ca * 3), (ex, ey), 2)
        elif self.weapon == "beam":
            pygame.draw.line(surf, (150, 255, 255), (hx, hy + 3), (ex, ey + 3), 2)
        if self.muzzle > 0:
            draw_glow(surf, ex + ca * 4, ey + sa * 4, self.muzzle_color, 25)
            pygame.draw.line(surf, WHITE, (ex, ey), (ex + ca * 11, ey + sa * 11), 2)

    def draw(self, surf, t):
        if not self.alive:
            return
        x, y = int(self.x), int(self.y)
        ca, sa = math.cos(self.aim), math.sin(self.aim)
        bob = abs(math.sin(self.anim * 10)) * 2 if self.moving else math.sin(t * 2.2) * 1.0
        by = y - bob

        ring_col = (70 + int(25 * (0.5 + 0.5 * math.sin(t * 3.0))), 205, 255)
        pygame.draw.ellipse(surf, ring_col,
                            (x - int(self.R * 1.7), y - int(self.R * 0.85),
                             int(self.R * 3.4), int(self.R * 1.7)), 2)
        gun = lambda: self.draw_gun(surf, x, y)

        if _warden_sprite_cache and not getattr(self, "_cache_build", False):
            frame = self.frame_index()
            facing = 0 if ca >= 0 else 1
            sprite = _warden_sprite_cache.get((frame, facing))
            if sprite is not None:
                lean = int(round(clamp(self.mvx / PLAYER_SPEED, -1.0, 1.0) * 2.0))
                breath = int(round(math.sin(t * 2.2) * 1.0)) if self.speed_now < 18.0 else 0
                for tr in self.trail:  # cached cyan afterimages of the real pose
                    ghost = _warden_ghost_cache.get((tr[3], tr[4])) if len(tr) > 4 else None
                    if ghost is not None:
                        ghost.set_alpha(int(150 * clamp(tr[2] / .35, 0, 1)))
                        surf.blit(ghost, (int(tr[0]) - SPRITE_FOOT[0], int(tr[1]) - SPRITE_FOOT[1]))
                ux, uy = cast_dir(x, y)
                draw_shadow(surf, x + ux * 13, y + 2 + uy * 4, 48, 13, 70)
                draw_shadow(surf, x, y + 2, 30, 12)
                refl = _warden_reflect_cache.get((frame, facing))
                if refl is not None:
                    surf.blit(refl, (x - SPRITE_FOOT[0], y + 2))
                if sa < -0.35:
                    gun()
                bs, bfx, bfy = bucket_sprite(("warden", frame, facing), sprite, depth_bucket(y))
                sx0, sy0 = x - bfx, y - bfy
                cut = bfy - 16   # legs stay planted; torso leans and breathes
                bw, bh = bs.get_size()
                surf.blit(bs, (sx0, sy0 + cut), pygame.Rect(0, cut, bw, bh - cut))
                surf.blit(bs, (sx0 + lean, sy0 + breath), pygame.Rect(0, 0, bw, cut + 3))
                if sa >= -0.35:
                    gun()
                if self.flash > 0:
                    draw_glow(surf, x, y-24, WHITE, 30)
                visor = mix((255, 60, 75), (50, 255, 230), clamp(self.hp/max(1,self.max_hp),0,1))
                draw_glow(surf, x + lean + ca * 5, y-37 + breath + sa * 2.5, visor, 13)
                if self.shield > 0:
                    k = .5 + .5*math.sin(t*5)
                    pygame.draw.circle(surf, mix((60,140,255),(200,230,255),k),(x,int(y-26)),27,1)
                    draw_glow(surf,x,y-26,(30,80,160),25)
                if self.dash_t > 0:
                    draw_glow(surf,x,y-20,CYAN,36)
                for tx,ty,ta,*_ in self.trail:
                    draw_glow(surf,tx,ty-20,shade(CYAN,.8*clamp(ta/.35,0,1)),22)
                return
        for tx, ty, ta, *_ in self.trail:  # dash echoes
            k = clamp(ta / 0.35, 0, 1)
            draw_glow(surf, tx, ty - 20, shade(CYAN, 0.8 * k), 26)
            pygame.draw.ellipse(surf, shade((40, 120, 160), k), (tx - 8, ty - 38, 16, 34))
        if self.inv > 0 and self.dash_inv <= 0 and int(t * 22) % 2 == 0:
            draw_shadow(surf, x, y + 2, 30, 12)
            return
        if not getattr(self, "_cache_build", False):
            draw_shadow(surf, x, y + 2, 30, 12)
        dashing = self.dash_t > 0
        hit = clamp(self.flash / 0.25, 0, 1)
        cloak = mix((38, 44, 92), WHITE, hit)
        cloak2 = mix((58, 68, 128), WHITE, hit)
        # legs
        for s in (-1, 1):
            sw = math.sin(self.anim * 10 + (0 if s < 0 else math.pi)) * 4.5 if self.moving else 0
            lx = x + s * 4
            pygame.draw.line(surf, (28, 32, 60), (lx, by - 12), (lx + sw * 0.6, y - 1 - max(0, -sw) * 0.5), 5)
            pygame.draw.rect(surf, (0, 150, 190), (lx + sw * 0.6 - 3, y - 3 - max(0, -sw) * 0.5, 6, 3))
        gun_back = sa < -0.35

        gun = lambda: self.draw_gun(surf, x, y)

        if gun_back and not getattr(self, "_cache_build", False):
            gun()
        sway = -ca * 3 + math.sin(self.anim * 10) * 1.5 * (1 if self.moving else 0)
        pygame.draw.polygon(surf, cloak, [(x - 11, by - 30), (x + 11, by - 30), (x + 15 + sway, y - 8), (x - 15 + sway, y - 8)])
        pygame.draw.polygon(surf, cloak2, [(x - 7, by - 30), (x + 7, by - 30), (x + 8 + sway * 0.6, y - 10), (x - 8 + sway * 0.6, y - 10)])
        pygame.draw.polygon(surf, (28, 38, 76), [(x-11,by-30),(x-7,by-34),(x-3,by-30),(x+3,by-30),(x+7,by-34),(x+11,by-30),(x+9,by-20),(x-9,by-20)])
        pygame.draw.polygon(surf, (98, 112, 160), [(x-7,by-30),(x-4,by-34),(x,by-30),(x+4,by-34),(x+7,by-30),(x+6,by-21),(x-6,by-21)])
        pygame.draw.line(surf, (20, 25, 50), (x-7,by-13),(x+7,by-13),3)
        pygame.draw.circle(surf, GOLD, (x,int(by-14)),2)
        pygame.draw.line(surf, CYAN, (x - 8, by - 19), (x + 8, by - 19), 2)
        hy0 = by - 37
        pygame.draw.polygon(surf, cloak, [(x - ca * 8 - 4, hy0 - 4), (x - ca * 14, hy0 - 12 + sway * 0.3), (x - ca * 8 + 5, hy0 + 4)])
        pygame.draw.circle(surf, cloak, (x, int(hy0)), 10)
        pygame.draw.circle(surf, (6, 8, 18), (int(x + ca * 3), int(hy0 + sa * 2)), 7)
        vx, vy = x + ca * 5, hy0 + sa * 2.5
        pygame.draw.rect(surf, (200, 255, 255), (vx - 5, vy - 1.5, 10, 3), border_radius=2)
        draw_glow(surf, vx, vy, CYAN, 16)
        if not gun_back and not getattr(self, "_cache_build", False):
            gun()
        if self.shield > 0:
            k = 0.5 + 0.5 * math.sin(t * 5)
            draw_glow(surf, x, by - 20, (30, 80, 160), 30)
            pygame.draw.circle(surf, mix((60, 140, 255), (200, 230, 255), k), (x, int(by - 20)), 26, 1)
        if dashing:
            draw_glow(surf, x, by - 20, CYAN, 34)



def _anchor_actor_sprite(sprite):
    """Shift cached art so its visible opaque foot pixels end at the shared actor anchor."""
    rects = pygame.mask.from_surface(sprite, 160).get_bounding_rects()
    if not rects:
        return sprite
    bottom = max(rect.bottom for rect in rects) - 1
    dy = BASE_SPRITE_FOOT[1] - 1 - bottom
    if not dy:
        return sprite
    aligned = pygame.Surface(BASE_SPRITE_SIZE, pygame.SRCALPHA)
    aligned.blit(sprite, (0, dy))
    return aligned


def build_actor_sprite_caches():
    """Pre-render upright, two-facing, three-frame actor body sprites once."""
    if _enemy_sprite_cache and _warden_sprite_cache:
        return
    state = random.getstate()
    try:
        for kind in ENEMY_DEFS:
            frames=[]
            for fi in range(3):
                dummy=Enemy(kind,64,96,10);dummy.anim=fi*.58;dummy.phase=fi*.9;dummy.face=1
                dummy.flash=0;dummy.hp=dummy.maxhp;dummy.state="walk"
                base=pygame.Surface(BASE_SPRITE_SIZE,pygame.SRCALPHA)
                ENEMY_DRAWERS[kind](base,dummy,BASE_SPRITE_FOOT[0],BASE_SPRITE_FOOT[1],fi*.22)
                base=_anchor_actor_sprite(base)
                frames.append([base, pygame.transform.flip(base, True, False)])
            _enemy_sprite_cache[kind]=frames
        for fi in range(3):
            dummy=Player();dummy._cache_build=True;dummy.x,dummy.y=BASE_SPRITE_FOOT;dummy.aim=0
            dummy.anim=fi*.8;dummy.moving=fi!=0
            base=pygame.Surface(BASE_SPRITE_SIZE,pygame.SRCALPHA)
            dummy.draw(base,fi*.2)
            _warden_sprite_cache[(fi,0)]=base
            _warden_sprite_cache[(fi,1)]=pygame.transform.flip(base,True,False)
        if S != 1.0:  # Stage R2: one scale pass over every cached actor sprite
            for kind in _enemy_sprite_cache:
                _enemy_sprite_cache[kind] = [
                    [pygame.transform.smoothscale(f, SPRITE_SIZE) for f in pair]
                    for pair in _enemy_sprite_cache[kind]]
            for key in list(_warden_sprite_cache):
                _warden_sprite_cache[key] = pygame.transform.smoothscale(
                    _warden_sprite_cache[key], SPRITE_SIZE)
        refl_h = SPRITE_FOOT[1] - int(56 * S)
        for key,base in list(_warden_sprite_cache.items()):
            ghost=base.copy()
            ghost.fill((0,130,170,0),special_flags=pygame.BLEND_RGB_ADD)
            _warden_ghost_cache[key]=ghost
            refl=pygame.transform.flip(base.subsurface(pygame.Rect(0,refl_h,SPRITE_SIZE[0],SPRITE_SIZE[1]-refl_h)).copy(),False,True)
            steps = SPRITE_SIZE[1]-refl_h
            for i in range(steps):
                refl.fill((255,255,255,int(70*(1-i/steps))),pygame.Rect(0,i,SPRITE_SIZE[0],1),pygame.BLEND_RGBA_MULT)
            _warden_reflect_cache[key]=refl
    finally:
        random.setstate(state)


# SECTION: WORLD/LEVEL
# ----------------------------------------------------------------- floor art
ARENA_MATERIALS = (
    ((8, 8, 24), (14, 12, 38), (40, 210, 245), (90, 45, 145)),   # cyan steel
    ((18, 5, 24), (34, 10, 42), (255, 65, 175), (130, 35, 115)), # magenta glass
    ((24, 10, 5), (42, 19, 8), (255, 190, 65), (145, 66, 20)),  # lava rock
    ((5, 17, 26), (9, 29, 42), (130, 255, 190), (35, 100, 145)),# ice-tech
    ((22, 6, 8), (40, 14, 16), (255, 90, 70), (150, 40, 35)),   # boss foundry (red)
)
_block_surface_cache = {}
_enemy_sprite_cache = {}
_warden_sprite_cache = {}
_warden_ghost_cache = {}
_COLORBLIND_CUES = False


# ---- Stage C helpers: themes, lamps, depth buckets, cached light pools
THEME_COLORS = ((40, 210, 245), (255, 65, 175), (255, 190, 65), (130, 255, 150))
THEME_MATERIAL = {c: i for i, c in enumerate(THEME_COLORS)}   # 0 steel, 1 glass, 2 lava rock, 3 ice-tech
WALL_BASE = ((12, 14, 34), (24, 10, 38), (32, 14, 10), (10, 28, 40), (36, 12, 14))
LAMPS = [(int(lerp(AX0 + INSET, AX1 - INSET, k)), AY0 - 14) for k in (.1, .3, .5, .7, .9)]
STEAM_VENTS = ((arena_map_x(250), arena_map_y(560)), (arena_map_x(710), arena_map_y(560)),
               (arena_map_x(480), arena_map_y(300)))   # decor-only vent grilles (S4/R1 mapped)
BLOCK_MX, BLOCK_MB, BLOCK_SKEW = 10, 10, 7
BUCKET_SCALES = (0.92, 0.97, 1.015, 1.06)   # higher on screen = smaller and darker
BUCKET_DARK = (0.78, 0.88, 0.95, 1.0)
_bucket_cache = {}
_pool_cache = {}
_warden_reflect_cache = {}


def depth_bucket(y):
    i = int((y - AY0) / (AY1 - AY0) * 4)
    return 0 if i < 0 else 3 if i > 3 else i


def bucket_sprite(key, base, b):
    """Lazily pre-scaled (and darkened) copy of a cached actor sprite: (surface, foot_x, foot_y)."""
    full = key + (b,)
    hit = _bucket_cache.get(full)
    if hit is None:
        sc = BUCKET_SCALES[b]
        w = max(1, int(round(base.get_width() * sc)))
        h = max(1, int(round(base.get_height() * sc)))
        surf = pygame.transform.smoothscale(base, (w, h))
        k = int(255 * BUCKET_DARK[b])
        if k < 255:
            surf.fill((k, k, k, 255), special_flags=pygame.BLEND_RGBA_MULT)
        hit = (surf, int(round(SPRITE_FOOT[0] * sc)), int(round(SPRITE_FOOT[1] * sc)))
        _bucket_cache[full] = hit
    return hit


def bdrop_y(e):
    return int(110.0 * getattr(e, "drop_k", 0.0))


def cast_dir(x, y):
    """Unit vector pointing away from the nearest wall lamp (direction shadows stretch)."""
    best, bd = LAMPS[0], 1e18
    for lamp in LAMPS:
        d = (x - lamp[0]) ** 2 + (y - lamp[1]) ** 2
        if d < bd:
            best, bd = lamp, d
    dx, dy = x - best[0], y - best[1]
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def pool_surf(color, rx, ry):
    key = (color, rx, ry)
    s = _pool_cache.get(key)
    if s is None:
        s = pygame.transform.smoothscale(glow_surf(color, rx), (rx * 2, ry * 2))
        _pool_cache[key] = s
    return s


def draw_pool(surf, x, y, color, rx, ry):
    rx, ry = int(rx * S), int(ry * S)  # Stage R: light pools scale with the layout
    surf.blit(pool_surf(color, rx, ry), (int(x) - rx, int(y) - ry), special_flags=pygame.BLEND_ADD)


def _half_ellipse(cx, cy, rx, ry, n=14):
    return [(cx + rx * math.cos(math.pi * i / n), cy + ry * math.sin(math.pi * i / n)) for i in range(n + 1)]


def _mat_texture(surf, rect, mat, theme, base, rng):
    """Material surface detail drawn inside rect (clipped): brushed steel, glass, lava rock, frost."""
    x, y, w, h = rect
    surf.set_clip(pygame.Rect(x, y, w, h))
    if mat == 0:
        c = shade(base, 1.22)
        for yy in range(y + 2, y + h, 4):
            pygame.draw.line(surf, c, (x, yy), (x + w, yy), 1)
    elif mat == 1:
        c = mix(base, (190, 160, 255), .28)
        for sx in range(x - h // 2, x + w, 34):
            pygame.draw.polygon(surf, c, [(sx, y + h), (sx + 8, y + h), (sx + 8 + h // 2, y), (sx + h // 2, y)])
    elif mat == 2:
        for _ in range(max(2, w // 24)):
            bx, by = x + rng.randint(0, w), y + rng.randint(0, h)
            pts = [(bx + rng.randint(-9, 9), by + rng.randint(-8, 8)) for _ in range(5)]
            pygame.draw.polygon(surf, shade(base, rng.choice((.7, 1.3))), pts)
        px, py = x + rng.randint(2, max(3, w // 3)), y
        pts = [(px, py)]
        while py < y + h:
            px += rng.randint(-7, 7)
            py += rng.randint(6, 12)
            pts.append((px, py))
        pygame.draw.lines(surf, shade(theme, .45), False, pts, 3)
        pygame.draw.lines(surf, shade(theme, .95), False, pts, 1)
    else:
        c = mix(base, (210, 245, 255), .35)
        for _ in range(max(6, w // 6)):
            fx, fy = x + rng.randint(0, w), y + rng.randint(0, h)
            pygame.draw.line(surf, c, (fx, fy), (fx + rng.randint(-5, 5), fy + rng.randint(3, 8)), 1)
    surf.set_clip(None)


def _corner_pillar(s, cx, base_y, ph, wid, wcol, accent):
    x0 = cx - wid // 2
    pygame.draw.rect(s, shade(wcol, 2.1), (x0, base_y - ph, wid, ph))
    pygame.draw.rect(s, shade(wcol, 1.3), (x0 + wid * 2 // 3, base_y - ph, wid - wid * 2 // 3, ph))
    pygame.draw.line(s, (150, 168, 205), (x0, base_y - ph), (x0, base_y), 1)
    pygame.draw.line(s, shade(accent, .8), (cx, base_y - ph + 10), (cx, base_y - 10), 2)
    pygame.draw.rect(s, (92, 102, 140), (x0 - 3, base_y - ph - 6, wid + 6, 9), border_radius=2)
    pygame.draw.ellipse(s, accent, (x0 - 2, base_y - ph - 2, wid + 4, 6), 1)
    pygame.draw.rect(s, (30, 34, 58), (x0 - 4, base_y - 8, wid + 8, 9), border_radius=2)
    draw_glow(s, cx, base_y - ph - 2, shade(accent, .5), 18)


def build_floor(theme_index=0):
    """Static cached arena: layered back wall with lamps, tapered side walls, perspective tiles,
    decals, neon reflections, thick front rim and corner pillars (per-theme material)."""
    mat = theme_index % len(ARENA_MATERIALS)
    bg, floor_base, accent, grid = ARENA_MATERIALS[mat]
    rng = random.Random(theme_index * 17 + 5)
    wcol = WALL_BASE[mat]
    s = pygame.Surface((W, H))
    for y in range(H):
        k = y / max(1, H - 1)
        pygame.draw.line(s, mix((3, 4, 14), (bg[0] + 8, bg[1] + 8, bg[2] + 16), k), (0, y), (W, y))
    wl, wr = AX0 + INSET, AX1 - INSET
    top = AY0 - WALL_H

    # --- tapered side walls: segmented faces with a light well in every segment
    for side in (-1, 1):
        if side < 0:
            in0, in1, out0, out1 = (wl, AY0), (AX0, AY1), (wl - 20, top), (AX0 - 24, AY1 + 30)
        else:
            in0, in1, out0, out1 = (wr, AY0), (AX1, AY1), (wr + 20, top), (AX1 + 24, AY1 + 30)
        nseg = 8
        for i in range(nseg):
            k0, k1 = i / nseg, (i + 1) / nseg
            a0 = (lerp(in0[0], in1[0], k0), lerp(in0[1], in1[1], k0))
            a1 = (lerp(in0[0], in1[0], k1), lerp(in0[1], in1[1], k1))
            b0 = (lerp(out0[0], out1[0], k0), lerp(out0[1], out1[1], k0))
            b1 = (lerp(out0[0], out1[0], k1), lerp(out0[1], out1[1], k1))
            quad = [a0, a1, b1, b0]
            tone = (.50 + .12 * (i % 2) + .10 * k0) * (.9 if side < 0 else .76)
            pygame.draw.polygon(s, shade(grid, tone), quad)
            pygame.draw.polygon(s, shade(wcol, 1.7), quad, 1)
            lx_ = lerp((a0[0] + a1[0]) / 2, (b0[0] + b1[0]) / 2, .2)
            ly_ = lerp((a0[1] + a1[1]) / 2, (b0[1] + b1[1]) / 2, .2)
            pygame.draw.rect(s, shade(accent, .9), (int(lx_) - 3, int(ly_) - 4, 6, 8), border_radius=2)
            draw_glow(s, lx_, ly_, shade(accent, .42), 16)
        pygame.draw.line(s, (130, 145, 185), (in0[0], in0[1]), (in1[0], in1[1]), 3)   # lit top bevel

    # --- back wall: row A cornice + pipes, row B material panels, row C base with conduits
    pygame.draw.polygon(s, wcol, [(wl - 20, top), (wr + 20, top), (wr + 8, AY0), (wl - 8, AY0)])
    pygame.draw.rect(s, shade(wcol, 1.8), (wl - 20, top, wr - wl + 40, 20))
    pygame.draw.line(s, accent, (wl - 20, top + 19), (wr + 20, top + 19), 2)
    for py_ in (top + 6, top + 12):
        pygame.draw.line(s, (62, 72, 104), (wl - 20, py_), (wr + 20, py_), 4)
        pygame.draw.line(s, (130, 145, 185), (wl - 20, py_ - 1), (wr + 20, py_ - 1), 1)
    for x in range(wl, wr, 78):
        pygame.draw.rect(s, (88, 98, 132), (x, top + 3, 6, 14))
    pan_top, pan_bot = top + 26, AY0 - 40
    for x in range(wl + 14, wr - 70, 106):
        r = pygame.Rect(x, pan_top, 86, pan_bot - pan_top)
        pygame.draw.rect(s, shade(wcol, 1.4), r, border_radius=4)
        _mat_texture(s, (r.x + 3, r.y + 3, r.w - 6, r.h - 6), mat, accent, shade(wcol, 1.5), rng)
        pygame.draw.rect(s, shade(grid, .62), r, 2, border_radius=4)
        for v in range(4):
            pygame.draw.line(s, (46, 56, 90), (x + 10, r.y + 10 + v * 5), (x + 34, r.y + 10 + v * 5), 2)
        for rx_, ry_ in ((x + 5, r.y + 5), (x + 81, r.y + 5), (x + 5, r.bottom - 6), (x + 81, r.bottom - 6)):
            pygame.draw.circle(s, (110, 122, 160), (rx_, ry_), 2)
        pygame.draw.line(s, shade(accent, .7), (x + 52, r.y + 8), (x + 52, r.bottom - 8), 2)
    for mx_ in range(wl + 6, wr - 70, 188):
        mh_ = 58 + (mx_ % 3) * 18
        pygame.draw.rect(s, (24, 28, 46), (mx_, pan_bot - mh_, 64, mh_))
        pygame.draw.rect(s, (52, 60, 92), (mx_, pan_bot - mh_, 64, mh_), 2)
        pygame.draw.rect(s, (38, 44, 72), (mx_ + 10, pan_bot - mh_ + 10, 44, 12))
        pygame.draw.circle(s, (72, 82, 116), (mx_ + 32, pan_bot - mh_ + 36), 8, 2)
        pygame.draw.line(s, (44, 52, 84), (mx_ + 32, pan_bot - mh_ + 44), (mx_ + 32, pan_bot - 8), 3)
        pygame.draw.rect(s, (30, 34, 56), (mx_ + 70, pan_bot - mh_ + 14, 8, mh_ - 14))
    pygame.draw.rect(s, shade(wcol, 2.2), (wl - 8, AY0 - 36, wr - wl + 16, 36))
    pygame.draw.line(s, (92, 102, 145), (wl - 8, AY0 - 36), (wr + 8, AY0 - 36), 3)
    for x in range(wl + 20, wr, 60):
        pygame.draw.line(s, (70, 80, 112), (x, AY0 - 34), (x, AY0 - 4), 3)
        pygame.draw.line(s, (130, 145, 185), (x - 1, AY0 - 34), (x - 1, AY0 - 4), 1)
    pygame.draw.line(s, shade(accent, .55), (wl - 8, AY0 - 3), (wr + 8, AY0 - 3), 3)
    pygame.draw.line(s, (92, 102, 145), (wl - 8, AY0), (wr + 8, AY0), 6)
    for lx, ly in LAMPS:
        pygame.draw.rect(s, (40, 46, 74), (lx - 12, ly - 12, 24, 16), border_radius=3)
        pygame.draw.rect(s, accent, (lx - 8, ly - 8, 16, 8), border_radius=2)
        draw_glow(s, lx, ly - 4, accent, 34)

    # --- perspective floor: checker tiles that widen toward the viewer, lit near the lamps
    rows, cols = 12, 18
    ys = [int(AY0 + (AY1 - AY0) * ((i / rows) ** 1.6)) for i in range(rows + 1)]

    def fxx(f, y):
        t = (y - AY0) / (AY1 - AY0)
        return lerp(lerp(wl, wr, f), lerp(AX0, AX1, f), t)

    def lamp_infl(px, py):
        return max(1.0 / (1.0 + (math.hypot(px - lx, (py - ly) * 1.5) / 105.0) ** 2) for lx, ly in LAMPS)

    for r in range(rows):
        y0, y1 = ys[r], ys[r + 1]
        if y1 <= y0:
            continue
        depth = (r + .5) / rows
        for c in range(cols):
            f0, f1 = c / cols, (c + 1) / cols
            quad = [(int(fxx(f0, y0)), y0), (int(fxx(f1, y0)), y0), (int(fxx(f1, y1)), y1), (int(fxx(f0, y1)), y1)]
            tone = mix(floor_base, (34, 28, 64), depth * .55)
            if (r + c) % 2:
                tone = shade(tone, 1.18)
            tone = mix(tone, shade(accent, .55), lamp_infl((quad[0][0] + quad[1][0]) / 2, (y0 + y1) / 2) * .22)
            pygame.draw.polygon(s, tone, quad)
    for r in range(rows + 1):
        y = ys[r]
        xl, xr = arena_x(y)
        n = 24
        for i in range(n):
            xa, xb = lerp(xl, xr, i / n), lerp(xl, xr, (i + 1) / n)
            col = mix(shade(grid, .22 + .30 * (r / rows)), accent, lamp_infl((xa + xb) / 2, y) * .85)
            pygame.draw.line(s, col, (int(xa), y), (int(xb), y), 1 if r / rows < .5 else 2)
    for c in range(cols + 1):
        f = c / cols
        for r in range(rows):
            y0, y1 = ys[r], ys[r + 1]
            if y1 <= y0:
                continue
            xa, xb = fxx(f, y0), fxx(f, y1)
            col = mix(shade(grid, .26), accent, lamp_infl((xa + xb) / 2, (y0 + y1) / 2) * .85)
            pygame.draw.line(s, col, (int(xa), y0), (int(xb), y1), 1)
    ao = pygame.Surface((W, 22), pygame.SRCALPHA)
    for i in range(22):
        pygame.draw.line(ao, (0, 0, 10, int(130 * (1 - i / 22) ** 1.5)), (wl - 8, i), (wr + 8, i))
    s.blit(ao, (0, AY0))

    # --- floor decals: hazard stripes along the edges, circuit lines, spawn ring
    for x in range(AX0 - 20, AX1, 34):
        pygame.draw.polygon(s, shade((235, 190, 40), .30), [(x, AY1 - 6), (x + 14, AY1 - 6), (x + 26, AY1 - 18), (x + 12, AY1 - 18)])
    for side in (-1, 1):
        for i in range(0, 16, 2):
            y0, y1 = AY0 + (AY1 - AY0) * i / 16, AY0 + (AY1 - AY0) * (i + 1) / 16
            xa0, xa1 = arena_x(y0), arena_x(y1)
            if side < 0:
                quad = [(xa0[0], y0), (xa0[0] + 8, y0), (xa1[0] + 8, y1), (xa1[0], y1)]
            else:
                quad = [(xa0[1], y0), (xa0[1] - 8, y0), (xa1[1] - 8, y1), (xa1[1], y1)]
            pygame.draw.polygon(s, shade((235, 190, 40), .26), [(int(px), int(py)) for px, py in quad])
    for side in (-1, 1):
        x0 = W * .5 + side * 115
        pygame.draw.lines(s, shade(accent, .22), False, [(x0, 170), (x0, 205), (x0 + side * 34, 228), (x0 + side * 34, 264)], 2)
        pygame.draw.circle(s, shade(accent, .45), (int(x0 + side * 34), 264), 7, 1)
        pygame.draw.lines(s, shade(accent, .16), False, [(x0 + side * 70, 520), (x0 + side * 70, 470), (x0 + side * 30, 440), (x0 + side * 30, 400)], 2)
    for x in range(wl + 24, wr - 24, 150):
        pygame.draw.polygon(s, shade(accent, .10), [(x, AY1 - 48), (x + 56, AY1 - 48), (x + 75, AY1 - 8), (x + 19, AY1 - 8)])
        pygame.draw.line(s, shade(accent, .44), (x + 10, AY1 - 19), (x + 62, AY1 - 19), 2)
    cx_, cy_ = W // 2, (AY0 + AY1) // 2
    for rx_, ry_, k in ((78, 30, .55), (52, 20, .40), (26, 10, .30)):
        pygame.draw.ellipse(s, shade(accent, k), (cx_ - rx_, cy_ - ry_, rx_ * 2, ry_ * 2), 2)
    for dx_, dy_ in ((1, 0), (-1, 0)):
        pygame.draw.line(s, shade(accent, .5), (cx_ + dx_ * 78, cy_), (cx_ + dx_ * 96, cy_), 2)
    s.blit(pool_surf(shade(accent, .22), 96, 36), (cx_ - 96, cy_ - 36), special_flags=pygame.BLEND_ADD)

    # --- S4 industrial wear: oil stains, cracks, scorch marks (seeded, baked once per theme)
    for _ in range(9):
        vx_ = rng.uniform(AX0 + 70, AX1 - 70)
        vy_ = rng.uniform(AY0 + 40, AY1 - 40)
        rw_ = rng.uniform(14, 42)
        pygame.draw.ellipse(s, shade(floor_base, .55), (vx_ - rw_, vy_ - rw_ * .38, rw_ * 2, rw_ * .76))
        pygame.draw.ellipse(s, shade(floor_base, .42), (vx_ - rw_ * .5, vy_ - rw_ * .2, rw_, rw_ * .4))
    for _ in range(7):
        px_, py_ = rng.uniform(AX0 + 50, AX1 - 50), rng.uniform(AY0 + 30, AY1 - 30)
        pts_ = [(px_, py_)]
        ang_ = rng.uniform(0, math.tau)
        for _seg in range(4 + rng.randrange(3)):
            ang_ += rng.uniform(-.9, .9)
            px_ += math.cos(ang_) * rng.uniform(16, 34)
            py_ += math.sin(ang_) * rng.uniform(9, 18)
            pts_.append((px_, py_))
        pygame.draw.lines(s, shade(floor_base, .5), False, [(int(a_), int(b_)) for a_, b_ in pts_], 1)
    for _ in range(3):
        sx_, sy_ = rng.uniform(AX0 + 90, AX1 - 90), rng.uniform(AY0 + 50, AY1 - 70)
        rr_ = rng.uniform(18, 38)
        pygame.draw.circle(s, shade(floor_base, .62), (int(sx_), int(sy_)), int(rr_))
        pygame.draw.circle(s, (18, 15, 24), (int(sx_), int(sy_)), int(rr_ * .6))
    for gx_, gy_ in STEAM_VENTS:
        pygame.draw.rect(s, (30, 36, 56), (int(gx_) - int(16 * S), int(gy_) - int(8 * S), int(32 * S), int(16 * S)), border_radius=3)
        for gx2_ in range(-int(10 * S), int(10 * S) + 1, max(1, int(7 * S))):
            pygame.draw.line(s, (14, 18, 30), (int(gx_) + gx2_, int(gy_) - int(5 * S)), (int(gx_) + gx2_, int(gy_) + int(5 * S)), 2)

    # --- lamp light cones, floor pools, neon reflection streaks (all additive, baked once)
    cone = pygame.Surface((int(240 * S), int(170 * SY)))
    for yy in range(cone.get_height()):
        k = yy / cone.get_height()
        half = int((10 + 105 * k) * S)
        pygame.draw.line(cone, shade(accent, .22 * (1 - k) ** 1.4), (cone.get_width() // 2 - half, yy), (cone.get_width() // 2 + half, yy))
    streak = pygame.Surface((int(16 * S), int(70 * SY)))
    for yy in range(streak.get_height()):
        pygame.draw.line(streak, shade(accent, .32 * (1 - yy / streak.get_height()) ** 1.5), (int(4 * S), yy), (int(11 * S), yy))
    band = pygame.Surface((wr - wl, int(26 * SY)))
    for yy in range(band.get_height()):
        pygame.draw.line(band, shade(accent, .10 * (1 - yy / band.get_height())), (0, yy), (wr - wl, yy))
    s.blit(band, (wl, AY0 + 1), special_flags=pygame.BLEND_ADD)
    for lx, ly in LAMPS:
        s.blit(cone, (lx - cone.get_width() // 2, ly + 4), special_flags=pygame.BLEND_ADD)
        s.blit(pool_surf(shade(accent, .45), int(150 * S), int(46 * S)), (lx - int(150 * S), AY0 + int(22 * SY) - int(46 * S)), special_flags=pygame.BLEND_ADD)
        s.blit(streak, (lx - int(8 * S), AY0 + 2), special_flags=pygame.BLEND_ADD)

    # --- thick front rim with lit top bevel, panels and segment lights
    rim_top = AY1 - int(4 * SY)
    pygame.draw.polygon(s, (7, 8, 22), [(AX0, rim_top), (AX1, rim_top), (AX1 + int(16 * S), H), (AX0 - int(16 * S), H)])
    pygame.draw.line(s, shade(accent, .48), (AX0, rim_top), (AX1, rim_top), max(2, int(6 * S)))
    pygame.draw.line(s, shade((200, 225, 255), .7), (AX0, rim_top - 2), (AX1, rim_top - 2), 1)
    pygame.draw.line(s, accent, (AX0, AY1 + int(3 * SY)), (AX1, AY1 + int(3 * SY)), 2)
    for x in range(AX0 + int(14 * S), AX1 - int(60 * S), max(1, int(92 * S))):
        pygame.draw.polygon(s, (24, 23, 48), [(x, AY1 + int(10 * SY)), (x + int(66 * S), AY1 + int(10 * SY)), (x + int(58 * S), AY1 + int(29 * SY)), (x + int(8 * S), AY1 + int(29 * SY))])
        pygame.draw.line(s, shade(grid, .8), (x + int(8 * S), AY1 + int(29 * SY)), (x + int(58 * S), AY1 + int(29 * SY)), 1)
        pygame.draw.circle(s, (110, 122, 160), (x + int(6 * S), AY1 + int(14 * SY)), 2)
        pygame.draw.circle(s, (110, 122, 160), (x + int(60 * S), AY1 + int(14 * SY)), 2)
        pygame.draw.rect(s, shade(accent, .85), (x + int(29 * S), AY1 + int(17 * SY), int(8 * S), int(4 * SY)), border_radius=1)
        draw_glow(s, x + int(33 * S), AY1 + int(19 * SY), shade(accent, .38), 14)

    # --- corner pillars
    _corner_pillar(s, wl - int(14 * S), AY0 + int(6 * SY), WALL_H + int(8 * SY), int(22 * S), wcol, accent)
    _corner_pillar(s, wr + int(14 * S), AY0 + int(6 * SY), WALL_H + int(8 * SY), int(22 * S), wcol, accent)
    _corner_pillar(s, AX0 - 6, AY1 + 14, 70, 26, wcol, accent)
    _corner_pillar(s, AX1 + 6, AY1 + 14, 70, 26, wcol, accent)
    return s


def _build_box(kind, a, b, theme, mat, front, topc, rng):
    """Thick extruded wall/barrier: lit top, panelled front, skewed side, trim, rivets, hazard band."""
    Hh = {"wall": 76, "cover": 30, "destructible": 26}.get(kind, 56)
    if kind == "destructible":
        front = (96, 74, 52) if a > 24 else (128, 88, 40)
        topc = (168, 132, 92) if a > 24 else (232, 168, 72)
    sk = BLOCK_SKEW
    w = a + BLOCK_MX + sk + 8
    h = Hh + b + 8 + BLOCK_MB
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    x0 = BLOCK_MX
    fy = h - BLOCK_MB          # ground line of the front face
    ft = fy - Hh               # top edge of the front face
    bt = ft - b                # back edge of the top face
    draw_shadow(surf, x0 + a // 2 + 4, fy + 2, a + 30, 18, 140)
    pygame.draw.polygon(surf, shade(front, .5), [(x0 + a, ft), (x0 + a + sk, bt), (x0 + a + sk, fy - b), (x0 + a, fy)])
    for t in (.28, .62):
        pygame.draw.line(surf, shade(front, .32), (x0 + a, int(ft + Hh * t)), (x0 + a + sk, int(bt + (fy - b - bt) * t)), 1)
    pygame.draw.line(surf, shade(theme, .55), (x0 + a + sk - 1, bt + 1), (x0 + a + sk - 1, fy - b - 1), 1)
    for yy in range(ft, fy):
        pygame.draw.line(surf, mix(shade(front, 1.25), shade(front, .55), (yy - ft) / Hh), (x0, yy), (x0 + a - 1, yy))
    _mat_texture(surf, (x0, ft, a, Hh), mat, theme, front, rng)
    n_p = max(1, int(round(a / 40.0)))
    pw = a / float(n_p)
    for i in range(1, n_p):
        px = int(x0 + i * pw)
        pygame.draw.line(surf, shade(front, .3), (px, ft + 4), (px, fy - 12), 2)
        pygame.draw.line(surf, shade(front, 1.45), (px + 2, ft + 4), (px + 2, fy - 12), 1)
    for yy in (ft + Hh // 3, ft + 2 * Hh // 3):
        pygame.draw.line(surf, shade(front, .3), (x0, yy), (x0 + a - 1, yy), 2)
        pygame.draw.line(surf, shade(front, 1.45), (x0, yy + 2), (x0 + a - 1, yy + 2), 1)
    for i in range(n_p + 1):
        rx_ = int(x0 + min(a - 4, max(4, i * pw)))
        for ry_ in (ft + 9, fy - 17):
            pygame.draw.circle(surf, shade(front, 1.9), (rx_, ry_), 2)
            pygame.draw.circle(surf, (230, 240, 255), (rx_ - 1, ry_ - 1), 1)
    for i in range(n_p):
        cx = int(x0 + (i + .5) * pw)
        slit = pygame.Rect(cx - 8, ft + Hh // 2 - 3, 16, 5)
        pygame.draw.rect(surf, shade(theme, .9), slit, border_radius=2)
        pygame.draw.rect(surf, shade(theme, .38), slit.inflate(6, 6), 1, border_radius=3)
    pygame.draw.line(surf, theme, (x0, ft + 1), (x0 + a - 1, ft + 1), 3)
    pygame.draw.line(surf, shade(theme, .4), (x0, ft + 4), (x0 + a - 1, ft + 4), 1)
    pygame.draw.rect(surf, (20, 20, 30), (x0, fy - 10, a, 10))
    stripe = (235, 200, 40) if kind == "wall" else ((255, 120, 60) if kind != "destructible" else (200, 150, 60))
    for xs in range(x0, x0 + a - 15, 12):
        pygame.draw.polygon(surf, stripe, [(xs, fy - 1), (xs + 6, fy - 1), (xs + 15, fy - 9), (xs + 9, fy - 9)])
    pygame.draw.line(surf, shade(front, 1.9), (x0, ft), (x0, fy - 1), 1)
    pygame.draw.line(surf, (6, 8, 16), (x0, fy - 1), (x0 + a - 1, fy - 1), 1)
    base_top = mix(shade(theme, .35), topc, .75)
    far_top = mix(shade(theme, .35), topc, .35)
    for j in range(b):
        xs = x0 + int(sk * (j + 1) / max(1, b))
        pygame.draw.line(surf, mix(base_top, far_top, j / max(1, b - 1)), (xs, ft - 1 - j), (xs + a - 1, ft - 1 - j), 1)
    pygame.draw.line(surf, (215, 238, 255), (x0 + 1, ft - 1), (x0 + a - 2, ft - 1), 1)
    pygame.draw.line(surf, shade(topc, .5), (x0 + sk, bt), (x0 + sk + a - 1, bt), 1)
    inset = [(x0 + 5, ft - 4), (x0 + a - 5, ft - 4), (x0 + a - 5 + sk - 2, bt + 3), (x0 + 5 + sk - 2, bt + 3)]
    pygame.draw.lines(surf, shade(theme, .55), True, inset, 1)
    return surf


def _build_pillar(a, theme, mat, front, topc, rng):
    """Tall round pillar: base plate, cylinder-shaded shaft with ring bands and glow strips, lit cap."""
    ry = int(a * .5)
    ph = int(a * 3.4)
    w = 2 * a + 28
    top_c = 12 + ry
    foot = top_c + ph
    h = foot + ry + 12
    cx = w // 2
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    draw_shadow(surf, cx, foot + 3, int(w * .98), ry * 2 + 8, 125)
    # base plate (wider than the shaft) with a glowing edge
    for u in range(-a - 6, a + 7):
        dy = int((ry + 3) * math.sqrt(max(0.0, 1 - (u / float(a + 6)) ** 2)))
        pygame.draw.line(surf, (14, 18, 36), (cx + u, foot + dy - 6), (cx + u, foot + dy))
    pygame.draw.ellipse(surf, (24, 30, 56), (cx - a - 6, foot - ry - 3, 2 * a + 12, 2 * ry + 6))
    pygame.draw.ellipse(surf, shade(theme, .5), (cx - a - 6, foot - ry - 3, 2 * a + 12, 2 * ry + 6), 2)
    # shaft shaded like a cylinder lit from the upper left
    fcol = shade(front, 1.5)
    for u in range(-a, a + 1):
        n = u / float(a)
        dy = int(ry * math.sqrt(max(0.0, 1 - n * n)))
        lit = 1.0 - ((n + .35) / 1.35) ** 2 * .75
        col = shade(fcol, .45 + 1.0 * lit)
        if n > .86:
            col = mix(col, theme, .35)
        pygame.draw.line(surf, col, (cx + u, top_c + dy), (cx + u, foot + dy))
    _mat_texture(surf, (cx - a, top_c, 2 * a, ph), mat, theme, shade(fcol, .9), rng)
    for f in (.22, .5, .78):
        cy = top_c + int(ph * f)
        pts = _half_ellipse(cx, cy, a, ry)
        pygame.draw.lines(surf, (8, 10, 22), False, pts, 3)
        pygame.draw.lines(surf, shade(theme, .5), False, [(px, py + 3) for px, py in pts], 1)
    for fu, kk in ((-.45, .85), (.2, .55), (.62, .8)):
        u = int(a * fu)
        dy = int(ry * math.sqrt(max(0.0, 1 - fu * fu)))
        pygame.draw.line(surf, shade(theme, .30), (cx + u, top_c + dy + 8), (cx + u, foot + dy - 12), 5)
        pygame.draw.line(surf, shade(theme, kk), (cx + u, top_c + dy + 8), (cx + u, foot + dy - 12), 2)
    # cap: thick rim band, lit top face and a glowing light ring
    for u in range(-a - 4, a + 5):
        dy = int((ry + 3) * math.sqrt(max(0.0, 1 - (u / float(a + 4)) ** 2)))
        pygame.draw.line(surf, shade(front, .75), (cx + u, top_c + dy), (cx + u, top_c + dy + 7))
    pygame.draw.ellipse(surf, (24, 30, 56), (cx - a - 4, top_c - ry - 3, 2 * a + 8, 2 * ry + 6))
    pygame.draw.ellipse(surf, mix(shade(theme, .4), topc, .55), (cx - a, top_c - ry, 2 * a, 2 * ry))
    pygame.draw.ellipse(surf, theme, (cx - a + 5, top_c - ry + 4, 2 * a - 10, 2 * ry - 8), 2)
    pygame.draw.ellipse(surf, shade(theme, .85), (cx - a // 2, top_c - ry // 2, a, ry))
    pygame.draw.line(surf, (215, 238, 255), (cx - a + 6, top_c - 2), (cx - 6, top_c - ry + 3), 1)
    return surf


def build_block_surface(ob, theme):
    """Cache one extruded obstacle sprite (wall, barrier or pillar) per (kind, size, theme)."""
    kind, ox, oy, a, b = ob
    key = (kind, int(a), int(b), tuple(theme))
    cached = _block_surface_cache.get(key)
    if cached is not None:
        return cached
    mat = THEME_MATERIAL.get(tuple(theme), 0)
    front = ((34, 42, 74), (46, 28, 76), (58, 32, 24), (30, 60, 74))[mat]
    topc = ((150, 190, 225), (210, 160, 230), (235, 170, 110), (190, 235, 245))[mat]
    rng = random.Random(int(a) * 31 + int(b) * 7 + mat)
    if kind == "pillar":
        surf = _build_pillar(int(a), theme, mat, front, topc, rng)
    else:
        surf = _build_box(kind, int(a), int(b), theme, mat, front, topc, rng)
    _block_surface_cache[key] = surf
    return surf


def block_blit_pos(ob, surf):
    """Top-left screen position that puts the cached block's ground line on its world footprint."""
    kind, ox, oy, a, b = ob
    if kind == "pillar":
        ry = int(int(a) * .5)
        return (int(ox - surf.get_width() // 2), int(oy - (surf.get_height() - ry - 12)))
    return (int(ox - BLOCK_MX), int(oy + b - (surf.get_height() - BLOCK_MB)))


def build_vignette():
    s = pygame.Surface((W, H), pygame.SRCALPHA)
    n = 16
    band = int(6 * S)
    for i in range(n):
        a = int(160 * (1 - i / n) ** 2)
        pygame.draw.rect(s, (0, 0, 8, a), (i * band, i * band, W - i * 2 * band, H - i * 2 * band), band)
    return s


# ------------------------------------------------------------------ navigation
# S2 navigation: 20 px grid over the arena, two clearance classes, Dijkstra flow
# field to the player (one field serves ALL enemies), A* for targeted paths,
# and edge spawn gates validated against the grid. Rebuilt only when obstacles
# change (dirty flag); flow fields recompute at most every 0.25 s and only when
# the player changed cell; SMALL and LARGE classes are staggered across ticks.
NAV_CELL = 20.0
NAV_CLEAR = {"S": 14.0, "L": 30.0}   # SMALL (radius <= 14) and LARGE (brute/bosses)
NAV_HAZARD_COST = 40                 # extra int cost (units of 0.1) per hazard cell
NAV_STEP_CARD = 10                   # int costs: 1.0 and 1.414 scaled by 10
NAV_STEP_DIAG = 14


class NavGrid:
    def __init__(self):
        self.cols = int((AX1 - AX0) / NAV_CELL) + 1
        self.rows = int((AY1 - AY0) / NAV_CELL) + 1
        self.n = self.cols * self.rows
        self.walk = {"S": bytearray(self.n), "L": bytearray(self.n)}
        self.dist = {"S": None, "L": None}
        self.flow = {"S": None, "L": None}
        self.parent = {"S": None, "L": None}
        self.gates = []
        self.flow_timer = 0.0
        self.flow_turn = "S"
        self.last_player_cell = {"S": None, "L": None}
        self.dirty = True

    def cell_of(self, x, y):
        c = int(clamp((x - AX0) / NAV_CELL, 0, self.cols - 1))
        r = int(clamp((y - AY0) / NAV_CELL, 0, self.rows - 1))
        return c, r

    def idx(self, c, r):
        return r * self.cols + c

    def rebuild(self, obstacles, game):
        for key in ("S", "L"):
            walk = self.walk[key]
            clear = NAV_CLEAR[key]
            padded = clear + 10.0  # obstacle inflation + half-cell reach
            walk[:] = b"\x00" * self.n
            for r in range(self.rows):
                y = AY0 + r * NAV_CELL
                xl, xr = arena_x(y)
                for c in range(self.cols):
                    x = AX0 + c * NAV_CELL
                    if xl + clear + 6 < x < xr - clear - 6 and AY0 + 14 < y < AY1 - 10:
                        walk[self.idx(c, r)] = 1
            for ob in obstacles:
                kind, ox, oy, a, b = ob
                if kind == "hazard":
                    continue
                if kind == "pillar":
                    x0, y0, x1, y1 = ox - a - padded, oy - a - padded, ox + a + padded, oy + a + padded
                else:
                    x0, y0, x1, y1 = ox - padded, oy - padded, ox + a + padded, oy + b + padded
                c0 = max(0, int((x0 - AX0) / NAV_CELL))
                c1 = min(self.cols - 1, int((x1 - AX0) / NAV_CELL))
                r0 = max(0, int((y0 - AY0) / NAV_CELL))
                r1 = min(self.rows - 1, int((y1 - AY0) / NAV_CELL))
                for r in range(r0, r1 + 1):
                    base = r * self.cols
                    for c in range(c0, c1 + 1):
                        walk[base + c] = 0
        self.hazard = bytearray(self.n)
        for ob in obstacles:
            if ob[0] != "hazard":
                continue
            _, ox, oy, a, b = ob
            c0 = max(0, int((ox - AX0) / NAV_CELL))
            c1 = min(self.cols - 1, int((ox + a - AX0) / NAV_CELL))
            r0 = max(0, int((oy - AY0) / NAV_CELL))
            r1 = min(self.rows - 1, int((oy + b - AY0) / NAV_CELL))
            for r in range(r0, r1 + 1):
                base = r * self.cols
                for c in range(c0, c1 + 1):
                    self.hazard[base + c] = 1
        self.compute_gates(game)
        self.last_player_cell = {"S": None, "L": None}

    def compute_gates(self, game):
        """Edge spawn gates: on the arena rim, walkable at SMALL clearance."""
        gates = []
        for step in range(0, 64):
            t = step / 63.0
            y = AY0 + 10 + t * (AY1 - AY0 - 20)
            xl, xr = arena_x(y)
            for x in (xl + 16, xr - 16):
                c, r = self.cell_of(x, y)
                if self.walk["S"][self.idx(c, r)]:
                    gates.append((x, y))
        for x in range(int(AX0) + 30, int(AX1) - 20, 44):
            for y in (AY0 + 12, AY1 - 12):
                c, r = self.cell_of(x, y)
                if self.walk["S"][self.idx(c, r)]:
                    gates.append((float(x), float(y)))
        self.gates = gates

    def nearest_walkable(self, key, x, y):
        c, r = self.cell_of(x, y)
        walk = self.walk[key]
        if walk[self.idx(c, r)]:
            return c, r
        for ring in range(1, 6):
            for dc in range(-ring, ring + 1):
                for dr in range(-ring, ring + 1):
                    if max(abs(dc), abs(dr)) != ring:
                        continue
                    cc, rr = c + dc, r + dr
                    if 0 <= cc < self.cols and 0 <= rr < self.rows and walk[self.idx(cc, rr)]:
                        return cc, rr
        return None

    def compute_flow(self, key, px, py):
        """Bucket Dijkstra from the player's cell, then a per-cell flow direction."""
        start = self.nearest_walkable(key, px, py)
        walk = self.walk[key]
        hazard = self.hazard
        INF = 1 << 30
        dist = [INF] * self.n
        parent = [-1] * self.n
        self.parent[key] = parent
        if start is None:
            self.dist[key] = dist
            self.flow[key] = [(0.0, 0.0)] * self.n
            return
        cols, rows = self.cols, self.rows
        si = self.idx(*start)
        dist[si] = 0
        parent[si] = 4
        buckets = [[] for _ in range(64)]
        buckets[0].append(si)
        max_bucket = 0
        bi = 0
        while True:
            while bi <= max_bucket and not buckets[bi]:
                bi += 1
            if bi > max_bucket:
                rest = [i for i in range(64, len(buckets)) if buckets[i]]
                if not rest:
                    break
                bi = rest[0]
            bucket = buckets[bi]
            cur = bucket.pop()
            dcur = dist[cur]
            if dcur < bi:
                continue  # stale entry
            c, r = cur % cols, cur // cols
            for dc, dr, step in ((1, 0, NAV_STEP_CARD), (-1, 0, NAV_STEP_CARD),
                                 (0, 1, NAV_STEP_CARD), (0, -1, NAV_STEP_CARD),
                                 (1, 1, NAV_STEP_DIAG), (1, -1, NAV_STEP_DIAG),
                                 (-1, 1, NAV_STEP_DIAG), (-1, -1, NAV_STEP_DIAG)):
                cc, rr = c + dc, r + dr
                if cc < 0 or rr < 0 or cc >= cols or rr >= rows:
                    continue
                if dr and dc:
                    if not walk[cur + dc] or not walk[cur + dr * cols]:
                        continue  # no diagonal corner cutting
                ni = self.idx(cc, rr)
                if not walk[ni]:
                    continue
                nd = dcur + step + (NAV_HAZARD_COST if hazard[ni] else 0)
                if nd < dist[ni]:
                    dist[ni] = nd
                    parent[ni] = ((-dc + 1) & 3) | ((-dr + 1) << 2)
                    if nd >= len(buckets):
                        buckets.extend([[] for _ in range(nd - len(buckets) + 32)])
                    buckets[nd].append(ni)
                    if nd > max_bucket:
                        max_bucket = nd
        self.dist[key] = dist
        flow = [(0.0, 0.0)] * self.n
        parent = self.parent[key]
        for i in range(self.n):
            p = parent[i]
            if p >= 0 and dist[i] < INF:
                dx, dy = (p & 3) - 1, (p >> 2) - 1
                inv = 1.0 / math.hypot(dx, dy)
                flow[i] = (dx * inv, dy * inv)
        self.flow[key] = flow
        self.parent[key] = parent
        self.last_player_cell[key] = self.cell_of(px, py)

    def flow_dir(self, key, x, y, lookahead=2):
        """Unit direction toward the player from (x, y), sampled a few cells ahead."""
        flow = self.flow[key]
        if flow is None:
            return None
        c, r = self.cell_of(x, y)
        i = self.idx(c, r)
        if not self.walk[key][i] or self.dist[key][i] >= (1 << 30):
            best = -1
            bestd = 0
            for rr in range(max(0, r - 4), min(self.rows, r + 5)):
                base = rr * self.cols
                for cc in range(max(0, c - 4), min(self.cols, c + 5)):
                    j = base + cc
                    if self.walk[key][j] and self.dist[key][j] < (1 << 30):
                        d = self.dist[key][j] + (abs(cc - c) + abs(rr - r)) * 10
                        if bestd == 0 or d < bestd:
                            bestd = d
                            best = j
            if best < 0:
                return None
            i = best
            c, r = best % self.cols, best // self.cols
        dx = dy = 0.0
        for _ in range(lookahead):
            d = flow[i]
            if d == (0.0, 0.0):
                break
            dx += d[0]
            dy += d[1]
            nc = int(clamp(c + (1 if d[0] > 0.3 else -1 if d[0] < -0.3 else 0), 0, self.cols - 1))
            nr = int(clamp(r + (1 if d[1] > 0.3 else -1 if d[1] < -0.3 else 0), 0, self.rows - 1))
            if nc == c and nr == r:
                break
            c, r = nc, nr
            i = self.idx(c, r)
        L = math.hypot(dx, dy)
        if L < 1e-4:
            return None
        return dx / L, dy / L

    def reachable(self, key, x, y):
        c, r = self.cell_of(x, y)
        i = self.idx(c, r)
        return bool(self.walk[key][i]) and self.dist[key] is not None and self.dist[key][i] < (1 << 30)

    def astar(self, key, x0, y0, x1, y1, cap=900):
        """A* on the nav grid with a node cap; returns world waypoints or None."""
        start = self.nearest_walkable(key, x0, y0)
        goal = self.nearest_walkable(key, x1, y1)
        if start is None or goal is None:
            return None
        walk = self.walk[key]
        hazard = self.hazard
        cols = self.cols
        si, gi = self.idx(*start), self.idx(*goal)
        if si == gi:
            return [(x1, y1)]
        import heapq
        gc = {si: 0}
        came = {si: -1}
        heap = [(0, si)]
        pops = 0
        found = False
        while heap and pops < cap:
            _, cur = heapq.heappop(heap)
            if cur == gi:
                found = True
                break
            pops += 1
            c, r = cur % cols, cur // cols
            gcur = gc[cur]
            for dc, dr, step in ((1, 0, 10), (-1, 0, 10), (0, 1, 10), (0, -1, 10),
                                 (1, 1, 14), (1, -1, 14), (-1, 1, 14), (-1, -1, 14)):
                cc, rr = c + dc, r + dr
                if cc < 0 or rr < 0 or cc >= cols or rr >= self.rows:
                    continue
                if dr and dc and (not walk[cur + dc] or not walk[cur + dr * cols]):
                    continue
                ni = self.idx(cc, rr)
                if not walk[ni]:
                    continue
                ng = gcur + step + (NAV_HAZARD_COST if hazard[ni] else 0)
                if ng < gc.get(ni, 1 << 30):
                    gc[ni] = ng
                    came[ni] = cur
                    h = 10 * max(abs(cc - goal[0]), abs(rr - goal[1])) + 4 * min(abs(cc - goal[0]), abs(rr - goal[1]))
                    heapq.heappush(heap, (ng + h, ni))
        if not found:
            return None
        path = []
        node = gi
        while node != -1:
            c, r = node % cols, node // cols
            path.append((AX0 + c * NAV_CELL, AY0 + r * NAV_CELL))
            node = came[node]
        path.reverse()
        path[-1] = (x1, y1)
        smooth = [path[0]]
        for pt in path[1:]:
            if math.hypot(pt[0] - smooth[-1][0], pt[1] - smooth[-1][1]) >= NAV_CELL * 1.5:
                smooth.append(pt)
        if smooth[-1] != path[-1]:
            smooth.append(path[-1])
        return smooth


# SECTION: GAME
# ----------------------------------------------------------------------- game
class Game:
    def __init__(self, screen):
        self.screen = screen
        build_actor_sprite_caches()
        self.debug = False
        self.fps = 0.0
        self._frame_dt_ema = 1.0 / FPS
        self.fx_quality = 1.0
        self.title_selected = 0
        self.show_howto = False
        self.pause_selected = 0
        self.shop_selected = 0
        self.run_time = 0.0
        self.edge_flash_c = (255, 70, 90)
        self.edge_flash_t = 0.0
        self.hud_hp = self.hud_hp_trail = 1.0
        self.title_rects = [pygame.Rect(W // 2 - sx(170), sy(320) + i * sy(48), sx(340), sy(42)) for i in range(4)]
        self.pause_rects = [pygame.Rect(W // 2 - sx(190), sy(226) + i * sy(54), sx(380), sy(44)) for i in range(5)]
        self.monster_viewer = False
        self.viewer_sel = 0
        self.settings_open = False
        self.settings_origin = "title"
        self.settings_selected = 0
        self.settings_rows = 17
        self.settings_scroll = 0
        self.rebinding_key = None
        self.settings = load_user_settings()
        global _COLORBLIND_CUES
        _COLORBLIND_CUES=bool(self.settings["colorblind"])
        self.virtual_mouse = [W*.5,H*.5]
        self.mouse_pos = (W // 2, H // 2)
        self.toggle_fullscreen = None
        self.fullscreen = False
        self.relative_active = False
        self.mouse_fallback = False
        self.mouse_fallback_note = ""
        self.canvas = pygame.Surface((W, H))
        self.floor_themes = [build_floor(i) for i in range(5)]
        self.floor = self.floor_themes[0]
        self.block_surfaces = {}
        self.vignette = build_vignette()
        self.hurt_overlay = pygame.Surface((W, H))
        self.hurt_overlay.fill((255, 0, 40))
        self.dim = pygame.Surface((W, H))
        self.dim.fill((0, 0, 10))
        self.dim.set_alpha(165)
        self.board = Leaderboard()
        self.net = NetLeaderboard()
        self.obstacles = []
        self.destructibles = {}
        self.decals = []
        self.wall_snd_t = 0.0
        self.nav = NavGrid()
        self.nav_dirty = True
        self.nav_stats = {"stuck": 0, "repaths": 0, "rebuilds": 0, "path_requests": 0}
        self.sep_hash = {}
        self.melee_tokens = set()
        self.ranged_tokens = set()
        self.ranger_spots = set()
        self.flank_spots = set()
        self.path_queue = []
        self.arena_index = -1
        self.arena_theme = CYAN
        self.arena_intro_t = 0.0
        self.hazard_tick = 0.0
        self.vent_t = 0.0
        self.boss_barriers = []
        self.boss_ref = None
        self.boss_intro_t = 0.0
        self.boss_banner = ""
        self.boss_banner_t = 0.0
        self.dynamic_hazards = []
        self.dyn_hazard_tick = 0.0
        self.slowmo_t = 0.0
        self.white_flash_t = 0.0
        self.stuck_t = 0.0
        self.stuck_origin = None
        self.stuck_rescues = 0
        self.debug_note = ""
        self.director = Director()
        self.sounds = SoundBank()
        self._audio_unlocked_for_menu_action = False
        self.sounds.set_levels(self.settings["master_volume"],self.settings["effects_volume"],self.settings["music_volume"])
        self.player = Player()
        self.state = TITLE
        self.t = 0.0
        self.quit = False
        self.paused = False
        self.shake = 0.0
        self.hitstop_frames = 0
        self.hurt_t = 0.0
        self.dead_t = 0.0
        self.move = (0.0, 0.0)
        self.history = []
        self.echo_records = []
        self.echo_ghost = None
        self.echo_cd = 0.0
        self.dead_phase = "name"
        self.name_buf = ""
        self.profile_path = PLAYER_PROFILE_PATH
        self.last_name = load_saved_player_name(self.profile_path)
        self.reset_world()

    # ---- setup
    def reset_world(self):
        self.enemies, self.bullets, self.pickups = [], [], []
        self.eshots, self.rings, self.beams = [], [], []
        self.mines = []
        self.particles, self.texts, self.markers = [], [], []
        self.decals = []
        self.spawn_queue = []
        self.spawn_timer = 0.0
        self.wave = 1
        self.phase = "intro"
        self.phase_t = 1.6
        self.score = 0
        self.kills = 0
        self.streak = 0
        self.best_streak = 0
        self.cards = []
        self.shop_t = 0.0
        self.shop_msg = ""
        self.shop_msg_t = 0.0
        self.bought = {c["id"]: 0 for c in CARDS}
        self.bonus_text = ""
        self.run_time = 0.0
        self.hud_hp = self.hud_hp_trail = 1.0
        self.wave_total = 0
        self.wave_log = []
        self.wave_t0 = 0.0
        self.wave_dmg = 0.0
        self.build_arena()

    def new_run(self):
        self.monster_viewer = False
        self.viewer_sel = 0
        self.director = Director()
        self.wave_log = []
        self.wave_t0 = self.t
        self.wave_dmg = 0.0
        self.player.reset()
        self.history = []
        self.echo_records = []
        self.echo_ghost = None
        self.echo_cd = 0.0
        self.dead_phase = "name"
        self.name_buf = self.last_name
        self.reset_world()
        self.state = PLAY
        self.dead_t = 0.0
        self.build_wave()

    def build_wave(self):
        w = self.wave
        self.build_arena()
        self.boss_kind = "architect" if w % 10 == 0 else "echo" if w % 10 == 5 else None
        self.boss_wave = self.boss_kind is not None
        # Step 5 budgets: fixed table for waves 1-9 (5/9 breathers), boss on 10, then a
        # repeating cycle with +5 per cycle for waves 11+.
        if w <= 9:
            self.wave_budget = BAL_WAVE_BUDGETS[w - 1]
        else:
            self.wave_budget = BAL_WAVE_BUDGETS[(w - 11) % 9] + (w - 10) * 5
        self.plan_note = self.director.plan_note
        budget = self.wave_budget
        q = []
        if self.boss_wave:
            q.append(self.boss_kind)
            budget -= 12 if self.boss_kind == "echo" else 14
        # Wave 1-12 schedule (S6): each wave introduces or recombines a threat.
        # Step 5 schedule: 1 STALKERs (forgiving)  5 + BOMBER denial (breather 12)  9 breather 20
        #  2 STALKER recombine     6 + BRUTE tanks + SPLITTER   10 ARCHITECT
        #  3 + RANGER pressure     7 + PHANTOM blink flanks     11 + MARKSMAN LOS lanes
        #  4 + RAVAGER flanks      8 + SHIELDER, elites begin   12 full recombination
        # Step 5 costs/first waves: STALKER 1 @1, RANGER 2 @3, RAVAGER 2 @4, BRUTE 4 @6,
        # PHANTOM 3 @7; derived: BOMBER 2 @5, SPLITTER 2 @6, SHIELDER 4 @8, MARKSMAN 3 @11,
# MINE LAYER 3 @6 (S6: visible timed mines punish camping; anti-camp Director weight).
        pool = [("crawler", 1, 1.8 if "gap" in self.plan_note else 1.0), ("brute", 4, 0.55 if w >= 6 else 0.0)]
        if w >= 3:
            pool.append(("spitter", 2, 0.9 if "camp" in self.plan_note else 0.45))
        if w >= 5:
            pool.append(("bomber", 2, 1.0 if "dash" in self.plan_note else 0.45))
        if w >= 4: pool.append(("ravager",2,0.8 if "gap" in self.plan_note else 0.5))
        if w >= 6: pool.append(("splitter",2,1.1 if "gap" in self.plan_note else 0.55))
        if w >= 8: pool.append(("shielder",4,0.95 if "dash" in self.plan_note else 0.35))
        if w >= 6: pool.append(("minelayer",3,0.9 if "camp" in self.plan_note else 0.4))
        if w >= 7: pool.append(("phantom",3,0.9 if "dash" in self.plan_note else 0.4))
        if w >= 11: pool.append(("sniper",3,0.9 if "camp" in self.plan_note else 0.4))
        while budget > 0 and len(q) < MAX_ENEMIES:
            options = [(kind, cost, weight) for kind, cost, weight in pool if cost <= budget and weight > 0]
            if not options:
                break
            pick = random.choices(options, weights=[entry[2] for entry in options], k=1)[0]
            q.append(pick[0])
            budget -= pick[1]
        random.shuffle(q)
        if self.boss_wave:
            q.remove(self.boss_kind)
            q.append(self.boss_kind)
        self.spawn_queue = q
        self.wave_total = len(q)
        self.spawn_timer = 0.3
        self.miniboss_done = False
        self.boss_ref = None
        self.boss_intro_t = 0.0
        self.boss_banner_t = 0.0
        self.dynamic_hazards = []
        self.slowmo_t = 0.0
        self.white_flash_t = 0.0

    # ---- input
    def poll(self):
        keys = pygame.key.get_pressed()
        use_virtual = self.relative_active and abs(self.settings["sensitivity"] - 1.0) > .015
        mouse = tuple(map(int, self.virtual_mouse)) if use_virtual else self.mouse_pos
        down = pygame.mouse.get_pressed()[0]
        return keys, mouse, down

    def handle_event(self, e):
        self._audio_unlocked_for_menu_action = False
        if e.type == pygame.QUIT:
            self.quit = True
            return
        if e.type == getattr(pygame, "WINDOWFOCUSLOST", -1) and self.state == PLAY and not self.paused:
            self.paused = True
            self.pause_selected = 0
        if e.type == pygame.KEYDOWN:
            was_unlocked = self.sounds.unlocked
            self.sounds.unlock()
            self._audio_unlocked_for_menu_action = not was_unlocked
            if e.key == pygame.K_m and not (self.state == DEAD and self.dead_phase == "name"):
                self.sounds.toggle()
                return
        elif e.type == pygame.MOUSEBUTTONDOWN:
            was_unlocked = self.sounds.unlocked
            self.sounds.unlock()
            self._audio_unlocked_for_menu_action = not was_unlocked
        if self.state == DEAD and self.dead_phase == "name":
            if e.type == pygame.TEXTINPUT:
                self.name_buf = clean_name(self.name_buf + e.text)
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_BACKSPACE:
                    self.name_buf = self.name_buf[:-1]
                elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.submit_name()
                elif e.key == pygame.K_ESCAPE:
                    self.dead_phase = "board"
                    pygame.key.stop_text_input()
            return
        if self.settings_open:
            self.handle_settings_event(e)
            return
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_PLUS,pygame.K_EQUALS,pygame.K_KP_PLUS):
                self.settings["master_volume"]=clamp(self.settings["master_volume"]+.06,0,1);self.apply_settings(True);self.sounds.play("ui_click");return
            if e.key in (pygame.K_MINUS,pygame.K_KP_MINUS):
                self.settings["master_volume"]=clamp(self.settings["master_volume"]-.06,0,1);self.apply_settings(True);self.sounds.play("ui_click");return
            k = e.key
            if k == pygame.K_F3:
                self.debug = not self.debug
                return
            if getattr(self, "monster_viewer", False) and self.state == PLAY:
                if k in (pygame.K_UP, pygame.K_w):
                    self.viewer_sel = (self.viewer_sel - 1) % len(VIEWER_KINDS)
                elif k in (pygame.K_DOWN, pygame.K_s):
                    self.viewer_sel = (self.viewer_sel + 1) % len(VIEWER_KINDS)
                elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    self._viewer_spawn()
                elif k in (pygame.K_F10, pygame.K_ESCAPE):
                    self.monster_viewer = False
                return
            if k == pygame.K_F10 and MONSTER_VIEWER_ENABLED and self.state == PLAY and self.phase != "shop":
                self.monster_viewer = True
                self.viewer_sel = 0
                return
            if k == pygame.K_F9 and self.state == PLAY and self.phase not in ("shop",):
                self.enemies = []
                self.bullets = []
                self.eshots = []
                self.mines = []
                self.pickups = []
                self.dynamic_hazards = []
                self.boss_ref = None
                self.wave = 10
                self.phase, self.phase_t = "intro", 1.8
                self.build_arena()
                self.build_wave()
                self.nav_dirty = True
                self.debug_note = "debug jump -> wave 10"
                return
            if self.state == TITLE:
                if k == pygame.K_ESCAPE and self.show_howto:
                    self.show_howto = False
                elif k in (pygame.K_UP, pygame.K_w):
                    self.title_selected = (self.title_selected - 1) % 4
                elif k in (pygame.K_DOWN, pygame.K_s):
                    self.title_selected = (self.title_selected + 1) % 4
                elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    self.title_action(self.title_selected)
            elif self.state == DEAD:
                if self.dead_phase == "board" and k == pygame.K_F5:
                    self.net.refresh()
                elif self.dead_t > 1.0 and k in (pygame.K_r, pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.new_run()
            elif self.state == PLAY:
                if self.paused:
                    if k in (pygame.K_p, pygame.K_ESCAPE):
                        self.paused = False
                    elif k in (pygame.K_UP, pygame.K_w):
                        self.pause_selected = (self.pause_selected - 1) % 5
                    elif k in (pygame.K_DOWN, pygame.K_s):
                        self.pause_selected = (self.pause_selected + 1) % 5
                    elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        self.pause_action(self.pause_selected)
                    return
                if k == self.settings["keybinds"]["pause"] or k == pygame.K_ESCAPE:
                    self.paused = True
                    self.pause_selected = 0
                elif self.paused:
                    return
                elif k == self.settings["keybinds"]["dash"]:
                    self.try_dash()
                elif k == self.settings["keybinds"].get("echo", pygame.K_e):
                    self.try_cast_echo()
                elif self.phase == "shop":
                    nums = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2,
                            pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2}
                    if k in nums:
                        self.shop_pick(nums[k])
                else:
                    if k in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                        i = k - pygame.K_1
                        if i < len(WEAPON_ORDER) and self.player.weapons.get(WEAPON_ORDER[i], 0):
                            self.player.weapon = WEAPON_ORDER[i]
                    elif k == self.settings["keybinds"]["weapon_cycle"]:
                        owned = [wid for wid in WEAPON_ORDER if self.player.weapons.get(wid, 0)]
                        if owned:
                            self.player.weapon = owned[(owned.index(self.player.weapon) + 1) % len(owned)]
        elif e.type == pygame.MOUSEWHEEL:
            if (self.state == PLAY and not self.paused and not self.settings_open
                    and self.phase != "shop"):
                owned = [wid for wid in WEAPON_ORDER if self.player.weapons.get(wid, 0)]
                if len(owned) > 1:
                    if self.player.weapon not in owned:
                        self.player.weapon = owned[0]
                    step = -1 if e.y > 0 else 1  # wheel up = previous, down = next
                    self.player.weapon = owned[(owned.index(self.player.weapon) + step) % len(owned)]
                    self.sounds.play("ui_click")
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            pos = e.pos
            if self.state == TITLE:
                if self.show_howto:
                    self.show_howto = False
                else:
                    for i, rect in enumerate(self.title_rects):
                        if rect.collidepoint(pos):
                            self.title_selected = i
                            self.title_action(i)
                            break
            elif self.state == PLAY and self.paused and not self.settings_open:
                for i, rect in enumerate(self.pause_rects):
                    if rect.collidepoint(pos):
                        self.pause_selected = i
                        self.pause_action(i)
                        break
            elif self.state == PLAY and self.phase == "shop" and not self.paused:
                for i in range(len(self.cards)):
                    if self.shop_card_rect(i).collidepoint(pos):
                        self.shop_selected = i
                        self.shop_pick(i)
                        break
            elif self.state == DEAD and self.dead_t > 1.0:
                self.new_run()
        elif e.type == pygame.MOUSEMOTION:
            if self.relative_active and not self.settings_open and abs(self.settings["sensitivity"] - 1.0) > .015:
                dx,dy=getattr(e,"rel",(0,0))
                if abs(dx)>700 or abs(dy)>700:
                    self._disable_relative_mouse("Mouse motion was unstable; using the absolute cursor.")
                else:
                    sens=self.settings["sensitivity"]
                    self.virtual_mouse[0]=clamp(self.virtual_mouse[0]+dx*sens,0,W-1)
                    self.virtual_mouse[1]=clamp(self.virtual_mouse[1]+dy*sens,0,H-1)
            if self.state == TITLE and not self.show_howto and not self.settings_open:
                for i, rect in enumerate(self.title_rects):
                    if rect.collidepoint(e.pos):
                        self.title_selected = i
            elif self.state == PLAY and self.phase == "shop" and not self.paused:
                for i in range(len(self.cards)):
                    if self.shop_card_rect(i).collidepoint(e.pos):
                        self.shop_selected = i
            elif self.state == PLAY and self.paused:
                for i, rect in enumerate(self.pause_rects):
                    if rect.collidepoint(e.pos):
                        self.pause_selected = i

    def title_action(self, index):
        self.sounds.play("ui_click")
        if index == 0:
            self.show_howto = False
            self.new_run()
        elif index == 1:
            self.show_howto = True
        elif index == 2:
            self._toggle_audio_from_menu()
        elif index == 3:
            self.open_settings("title")

    def _viewer_spawn(self):
        """Debug monster viewer: spawn the selected kind at a safe offset."""
        if len(self.enemies) >= MAX_ENEMIES:
            self.add_text(self.player.x, self.player.y - 90, "ENEMY CAP", (255, 90, 90), 18)
            return
        kind = VIEWER_KINDS[self.viewer_sel]
        p = self.player
        ang = random.uniform(0.0, TAU)
        x, y = clamp_arena(p.x + math.cos(ang) * 190.0, p.y + math.sin(ang) * 190.0, 20.0)
        x, y = self.nearest_free(x, y, 20.0)
        self.enemies.append(Enemy(kind, x, y, self.wave))
        self.add_text(p.x, p.y - 90, ENEMY_NAMES.get(kind, kind), (120, 255, 170), 20)
        self.sounds.play("ui_click")

    def draw_monster_viewer(self, scr):
        scr.blit(self.dim, (0, 0))
        draw_text(scr, "MONSTER VIEWER", 40, (120, 255, 170), (W // 2, sy(56)), "center")
        draw_text(scr, "UP/DOWN SELECT   ENTER SPAWN   F10 CLOSE   YOU ARE INVULNERABLE",
                  16, UI["secondary"], (W // 2, sy(98)), "center")
        for i, kind in enumerate(VIEWER_KINDS):
            y = sy(132) + i * sy(40)
            sel = i == self.viewer_sel
            if sel:
                pygame.draw.rect(scr, (30, 60, 52), (W // 2 - sx(260), y - sy(16), sx(520), sy(34)))
            d = ENEMY_DEFS[kind]
            draw_text(scr, ENEMY_NAMES.get(kind, kind), 22 if sel else 18,
                      (255, 255, 255) if sel else UI["secondary"], (W // 2 - sx(240), y))
            draw_text(scr, "HP %.0f  SPD %.0f  DMG %.0f" % (d["hp"], d["speed"], d["damage"]),
                      18 if sel else 15, UI["secondary"] if sel else (110, 130, 150),
                      (W // 2 + sx(240), y), "midright")

    def pause_action(self, index):
        self.sounds.play("ui_click")
        if index == 0:
            self.paused = False
        elif index == 1:
            self.paused = False
            self.new_run()
        elif index == 2:
            self._toggle_audio_from_menu()
        elif index == 3:
            self.open_settings("pause")
        elif index == 4:
            self.paused = False
            self.state = TITLE
            self.show_howto = False
            self.title_selected = 0

    def _toggle_audio_from_menu(self):
        # The unlocking gesture itself should enable sound, not immediately mute it.
        if self._audio_unlocked_for_menu_action:
            self._audio_unlocked_for_menu_action = False
        elif self.sounds.initialized:
            self.sounds.toggle()

    SETTINGS_NAMES = ("Mouse sensitivity", "Aim smoothing", "Aim assist", "Crosshair style",
                      "Crosshair size", "Crosshair color", "Screen shake", "Flash intensity",
                      "Damage numbers", "Camera sway", "Show FPS", "Master volume",
                      "Effects volume", "Music volume", "Color-blind cues", "Reduce flashing",
                      "Laser sight", "Fullscreen", "Key bindings", "Reset defaults", "Back")
    BINDING_NAMES = ("move_up", "move_down", "move_left", "move_right", "dash", "pause", "weapon_cycle", "echo")
    BINDING_LABELS = ("UP", "DOWN", "LEFT", "RIGHT", "DASH", "PAUSE", "CYCLE", "ECHO")

    def open_settings(self, origin):
        self.settings_open=True
        self.settings_origin=origin
        self.settings_selected=0
        self.settings_scroll=0
        self._disable_relative_mouse(None)

    def _disable_relative_mouse(self, note=None):
        if self.relative_active:
            try: pygame.mouse.set_relative_mode(False)
            except Exception: pass
        self.relative_active=False
        if note is not None:
            self.mouse_fallback=True
            self.mouse_fallback_note=note

    def configure_relative_mouse(self):
        want=(self.state==PLAY and not self.paused and not self.settings_open and abs(self.settings["sensitivity"]-1.0)>.015)
        if not want:
            self._disable_relative_mouse(None)
            if not self.settings_open and abs(self.settings["sensitivity"]-1.0)<=.015:
                self.mouse_fallback=False
                self.mouse_fallback_note=""
            return
        if self.relative_active or self.mouse_fallback:
            return
        try:
            setter=getattr(pygame.mouse,"set_relative_mode",None)
            if setter is None or setter(True) is False:
                raise RuntimeError("relative mouse mode unavailable")
            mx, my = self.mouse_pos
            self.virtual_mouse=[clamp(float(mx),0,W-1),clamp(float(my),0,H-1)]
            self.relative_active=True
            self.mouse_fallback=False
            self.mouse_fallback_note=""
        except Exception:
            self._disable_relative_mouse("Relative mouse mode unavailable; absolute cursor is active (sensitivity is 1x).")

    def apply_settings(self, persist=True):
        self.sounds.set_levels(self.settings["master_volume"],self.settings["effects_volume"],self.settings["music_volume"])
        global _COLORBLIND_CUES
        _COLORBLIND_CUES=bool(self.settings["colorblind"])
        self.configure_relative_mouse()
        if persist: save_user_settings(self.settings)

    def close_settings(self):
        self.settings_open=False
        self.rebinding_key=None
        self.apply_settings(True)

    def change_setting(self, row, direction):
        st=self.settings
        if row==0: st["sensitivity"]=round(clamp(st["sensitivity"]+direction*.1,.3,3.0),1)
        elif row==1: st["aim_smoothing"]=int(clamp(st["aim_smoothing"]+direction*10,0,100))
        elif row==2: st["aim_assist"]=(st["aim_assist"]+direction)%4
        elif row==3: st["crosshair"]=(st["crosshair"]+direction)%4
        elif row==4: st["crosshair_size"]=round(clamp(st["crosshair_size"]+direction*.1,.6,1.8),1)
        elif row==5: st["crosshair_color"]=(st["crosshair_color"]+direction)%len(CROSSHAIR_COLORS)
        elif row==6: st["shake"]=round(clamp(st["shake"]+direction*.1,0,1),1)
        elif row==7: st["flash"]=round(clamp(st["flash"]+direction*.1,0,1),1)
        elif row==8: st["damage_numbers"]=not st["damage_numbers"]
        elif row==9: st["camera_sway"]=not st["camera_sway"]
        elif row==10: st["show_fps"]=not st["show_fps"]
        elif row==11: st["master_volume"]=round(clamp(st["master_volume"]+direction*.05,0,1),2)
        elif row==12: st["effects_volume"]=round(clamp(st["effects_volume"]+direction*.05,0,1),2)
        elif row==13: st["music_volume"]=round(clamp(st["music_volume"]+direction*.05,0,1),2)
        elif row==14: st["colorblind"]=not st["colorblind"]
        elif row==15: st["reduce_flashes"]=not st["reduce_flashes"]
        elif row==16: st["laser_sight"]=not st["laser_sight"]
        elif row==17:
            if self.toggle_fullscreen: self.toggle_fullscreen()
            st["fullscreen"] = bool(self.fullscreen)
        self.apply_settings(True)

    def begin_rebind(self, name):
        self.rebinding_key=name

    def handle_settings_event(self,e):
        if self.rebinding_key:
            if e.type==pygame.KEYDOWN:
                if e.key==pygame.K_ESCAPE:
                    self.rebinding_key=None
                else:
                    self.settings["keybinds"][self.rebinding_key]=e.key
                    self.rebinding_key=None
                    self.apply_settings(True)
            return
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_ESCAPE:
                self.close_settings();return
            if e.key in (pygame.K_UP,pygame.K_w): self.settings_selected=(self.settings_selected-1)%len(self.SETTINGS_NAMES)
            elif e.key in (pygame.K_DOWN,pygame.K_s): self.settings_selected=(self.settings_selected+1)%len(self.SETTINGS_NAMES)
            elif e.key in (pygame.K_LEFT,pygame.K_a): self.change_setting(self.settings_selected,-1)
            elif e.key in (pygame.K_RIGHT,pygame.K_d): self.change_setting(self.settings_selected,1)
            elif e.key in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE):
                row=self.settings_selected
                if row==19:
                    self.settings=dict(DEFAULT_SETTINGS);self.settings["keybinds"]=dict(DEFAULT_SETTINGS["keybinds"])
                    if self.fullscreen and self.toggle_fullscreen: self.toggle_fullscreen()
                    self.apply_settings(True)
                elif row==20:self.close_settings()
                else:self.change_setting(row,1)
        elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
            mx,my=e.pos
            row=int((my-112)//23)
            if 0<=row<len(self.SETTINGS_NAMES):
                self.settings_selected=row
                if row==18:
                    for i,name in enumerate(self.BINDING_NAMES):
                        rect=pygame.Rect(326+i*82,112+row*23-10,77,21)
                        if rect.collidepoint(mx,my):self.begin_rebind(name);return
                elif row==19:
                    self.settings=dict(DEFAULT_SETTINGS);self.settings["keybinds"]=dict(DEFAULT_SETTINGS["keybinds"])
                    if self.fullscreen and self.toggle_fullscreen: self.toggle_fullscreen()
                    self.apply_settings(True)
                elif row==20:self.close_settings()
                elif row in (0,1,4,6,7,11,12,13):
                    frac=clamp((mx-552)/248,0,1)
                    ranges={0:(.3,3.0),1:(0,100),4:(.6,1.8),6:(0,1),7:(0,1),11:(0,1),12:(0,1),13:(0,1)}
                    lo,hi=ranges[row];value=lo+(hi-lo)*frac
                    slider_key={0:"sensitivity",1:"aim_smoothing",4:"crosshair_size",6:"shake",7:"flash",11:"master_volume",12:"effects_volume",13:"music_volume"}[row]
                    if row==0:self.settings[slider_key]=round(value,1)
                    elif row==1:self.settings[slider_key]=int(round(value/10)*10)
                    elif row==4:self.settings[slider_key]=round(value,1)
                    else:self.settings[slider_key]=round(value,2)
                    self.apply_settings(True)
                elif row in (2,3,5):self.change_setting(row,1)
                elif row in (8,9,10,14,15,16,17):self.change_setting(row,1)

    def setting_value(self,row):
        st=self.settings
        vals=("%.1fx"%st["sensitivity"],"%d%%"%st["aim_smoothing"],AIM_ASSIST_LABELS[st["aim_assist"]],
              CROSSHAIR_STYLES[st["crosshair"]],"%.1fx"%st["crosshair_size"],
              ("CYAN","GOLD","MAGENTA","WHITE")[st["crosshair_color"]],"%d%%"%int(st["shake"]*100),"%d%%"%int(st["flash"]*100),
              "ON" if st["damage_numbers"] else "OFF","ON" if st["camera_sway"] else "OFF","ON" if st["show_fps"] else "OFF",
              "%d%%"%int(st["master_volume"]*100),"%d%%"%int(st["effects_volume"]*100),"%d%%"%int(st["music_volume"]*100),
              "ON" if st["colorblind"] else "OFF","ON" if st["reduce_flashes"] else "OFF","ON" if st["laser_sight"] else "OFF",
              "ON" if getattr(self,"fullscreen",False) else "OFF","SELECT KEYS","RESET","BACK")
        return vals[row]

    def draw_settings(self,scr):
        self.dim.set_alpha(205);scr.blit(self.dim,(0,0));self.dim.set_alpha(165)
        panel=pygame.Rect(sx(45),sy(34),sx(870),sy(582))
        ui_panel(scr,panel,selected=True)
        draw_text(scr,"SETTINGS",42,UI["text"],(W//2,sy(58)),"center")
        draw_text(scr,"CONTROLS   DISPLAY   AUDIO   ACCESSIBILITY",15,UI["secondary"],(W//2,sy(88)),"center")
        slider_rows={0,1,4,6,7,11,12,13}
        for row,label in enumerate(self.SETTINGS_NAMES):
            y=sy(112)+row*sy(23)
            selected=row==self.settings_selected
            col=UI["text"] if selected else UI["secondary"]
            if selected: pygame.draw.rect(scr,UI["raised"],(sx(70),y-sy(10),sx(820),sy(23)),border_radius=5)
            draw_text(scr,label,18,col,(sx(84),y),"midleft")
            if row in slider_rows:
                low,high=sx(552),sx(800)
                pygame.draw.rect(scr,UI["border"],(low,y-3,high-low,6),border_radius=3)
                slider_key={0:"sensitivity",1:"aim_smoothing",4:"crosshair_size",6:"shake",7:"flash",11:"master_volume",12:"effects_volume",13:"music_volume"}[row]
                val=self.settings[slider_key]
                limits={0:(.3,3),1:(0,100),4:(.6,1.8),6:(0,1),7:(0,1),11:(0,1),12:(0,1),13:(0,1)}
                lo,hi=limits[row];frac=(val-lo)/(hi-lo) if hi>lo else 0
                pygame.draw.rect(scr,UI["cyan"],(low,y-3,int((high-low)*frac),6),border_radius=3)
                pygame.draw.circle(scr,UI["text"],(int(low+(high-low)*frac),y),7)
                draw_text(scr,self.setting_value(row),19,UI["cyan"],(sx(845),y),"midright")
            elif row==18:
                for i,(name,short) in enumerate(zip(self.BINDING_NAMES,self.BINDING_LABELS)):
                    rect=pygame.Rect(sx(326)+i*sx(72),y-sy(10),sx(67),sy(21))
                    active=self.rebinding_key==name
                    pygame.draw.rect(scr,UI["raised"] if active else UI["surface"],rect,border_radius=4)
                    pygame.draw.rect(scr,UI["amber"] if active else UI["border"],rect,1,border_radius=4)
                    key=self.settings["keybinds"][name]
                    draw_text(scr,("PRESS KEY" if active else short+":"+KEY_LABELS.get(key,pygame.key.name(key).upper())),13,UI["amber"] if active else UI["text"],rect.center,"center")
            else:
                draw_text(scr,self.setting_value(row),18,UI["cyan"] if selected else UI["secondary"],(sx(845),y),"midright")
        note=self.mouse_fallback_note if self.mouse_fallback_note else "Relative mode is attempted only while playing; fallback uses the normal absolute cursor."
        draw_text(scr,note,14,UI["amber"] if self.mouse_fallback else UI["secondary"],(W//2,sy(598)),"center")
        if self.rebinding_key:
            draw_text(scr,"PRESS A KEY FOR "+self.rebinding_key.upper()+"  •  ESC CANCEL",17,UI["amber"],(W//2,sy(573)),"center")

    def submit_name(self):
        name = clean_name(self.name_buf) or "Warden"
        self.name_buf = self.last_name = name
        save_player_name(name, self.profile_path)
        pygame.key.stop_text_input()
        self.board.submit(name, self.score, self.wave)
        self.net.submit(name, self.score, self.wave)
        self.dead_phase = "board"

    def try_dash(self):
        p = self.player
        if self.phase == "shop" or not p.alive or p.dash_charges <= 0 or p.dash_t > 0:
            return
        dx, dy = self.move
        if dx == 0 and dy == 0:
            dx, dy = math.cos(p.aim), math.sin(p.aim)
        d = math.hypot(dx, dy) or 1
        p.dvx, p.dvy = dx / d, dy / d
        p.dash_t, p.dash_inv = DASH_TIME, DASH_INV
        p.dash_hit.clear()
        p.dash_charges=max(0,p.dash_charges-1)
        if p.dash_charges<p.dash_max_charges and p.dash_reload<=0:p.dash_reload=DASH_CD
        p.dash_cd=p.dash_reload
        self.burst(p.x, p.y, 4, CYAN, 10, 120, 3, 200, True, 0.35)
        self.rings.append([p.x, p.y, 0.0, 0.22, 48, CYAN])
        dash_sparks = max(1, int(8 * getattr(self, "fx_quality", 1.0) + 0.5))
        for _ in range(dash_sparks):
            if len(self.particles) >= MAX_PARTICLES:
                break
            sp = random.uniform(120, 300)
            side = random.uniform(-0.6, 0.6)
            ca2, sa2 = math.cos(math.atan2(p.dvy, p.dvx) + math.pi + side), math.sin(math.atan2(p.dvy, p.dvx) + math.pi + side)
            self.particles.append(Particle(p.x, p.y, 10, ca2 * sp, sa2 * sp * 0.6, 20, 0.28, CYAN, 3, 300, True))
        if p.dash_blast:
            self.rings.append([p.x,p.y,0.0,.28,112,(255,105,90)])
            for e in list(self.enemies):
                d=math.hypot(e.x-p.x,e.y-p.y)
                if not e.dead and d<112:
                    dx,dy=e.x-p.x,e.y-p.y;den=d or 1
                    self.hit_enemy(e,24,dx/den,dy/den)
        self.sounds.play("dash")

    # ---- fx helpers
    def burst(self, x, y, z, color, n, speed=160, size=3, grav=500, glow=False, life=0.5):
        count = max(1, int(n * getattr(self, "fx_quality", 1.0) + 0.5)) if n > 0 else 0
        for _ in range(count):
            if len(self.particles) >= MAX_PARTICLES:
                return
            a = random.random() * TAU
            sp = random.uniform(0.3, 1.0) * speed
            self.particles.append(Particle(x, y, z, math.cos(a) * sp, math.sin(a) * sp * 0.6,
                                           random.uniform(0.2, 1.0) * speed * 0.8,
                                           life * random.uniform(0.6, 1.2), color, size, grav, glow))

    def add_text(self, x, y, s, color, size=22):
        if hasattr(self, "settings") and not self.settings["damage_numbers"]:
            return
        if len(self.texts) >= MAX_TEXTS:
            self.texts.pop(0)
        self.texts.append([x, y, s, color, 0.8, size])

    # ---- gameplay
    @property
    def mult(self):
        return 1 + min(self.streak // 4, 9)

    def card_available(self, card):
        if card.get("weapon"):
            return self.player.weapons.get(card["weapon"], 0) < WEAPON_MAX_LEVEL
        if card["id"]=="dash_blast":return not self.player.dash_blast
        if card["id"]=="dash_charge":return self.player.dash_max_charges<2
        if card.get("passive"):
            return PASSIVES_ENABLED and getattr(self.player, card["id"], 0) < PASSIVE_MAX[card["id"]]
        return True

    def card_info(self, card):
        level = self.player.weapons.get(card.get("weapon"), 0) if card.get("weapon") else 0
        desc = card["desc"]
        if card.get("weapon"):
            desc = "%s  MK%d -> MK%d" % (desc, level, min(WEAPON_MAX_LEVEL, level + 1))
        return card["name"], desc, self.price(card)
    def price(self, card):
        return max(1, int(card["base"] * (1 + 0.10 * (self.wave - 1)) * (1.25 ** self.bought[card["id"]]) + 0.5))

    def aim_ray(self):
        """Single geometry source for projectile fire AND the laser sight.
        Returns (gx, gy, sx, sy, ux, uy, wall_reach). The ray lives in the
        SHOULDER frame so it starts exactly at the DRAWN gun tip: (sx, sy) is
        the visible muzzle = shoulder + aim * gun length (same math as
        Player.draw_gun), (gx, gy) is the ground spawn point under it for
        bullets, (ux, uy) the unit direction from the tip to the cursor
        (falling back to shoulder->cursor when the cursor is closer than the
        muzzle, and to p.aim when degenerate). wall_reach is the distance along
        the VISUAL path until a solid footprint blocks it (probed at
        BULLET_Z below the ray, i.e. the bullet's ground line), capped at the
        cursor distance because the laser never draws past the crosshair."""
        p = self.player
        L = GUN_LEN.get(p.weapon, 24)
        ca, sa = math.cos(p.aim), math.sin(p.aim)
        sx, sy = p.x + ca * L, (p.y - SHOULDER_DY) + sa * L
        gx, gy = sx, sy + BULLET_Z
        mx, my = self.mouse_pos
        cdx, cdy = mx - p.x, my - (p.y - SHOULDER_DY)
        if math.hypot(cdx, cdy) < L - 2:
            dx, dy = cdx, cdy
        else:
            dx, dy = mx - sx, my - sy
        if math.hypot(dx, dy) < 4:
            dx, dy = ca, sa
        dl = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dl, dy / dl
        cursor_d = math.hypot(mx - sx, my - sy)
        limit = max(cursor_d, L + 40.0)
        wall_reach = limit
        step = 8.0
        px, py, dist = sx, sy, 0.0
        while dist < limit:
            d = min(step, limit - dist)
            nx, ny = px + ux * d, py + uy * d
            if self.solid_at(nx, ny + BULLET_Z, 2.0):
                lo, hi = 0.0, d
                for _ in range(5):
                    mid = (lo + hi) * 0.5
                    if self.solid_at(px + ux * mid, py + uy * mid + BULLET_Z, 2.0):
                        hi = mid
                    else:
                        lo = mid
                wall_reach = dist + hi
                break
            px, py, dist = nx, ny, dist + d
        return gx, gy, sx, sy, ux, uy, wall_reach

    def muzzle_origin(self):
        """Ground-plane muzzle point (the shoulder gun's ground projection); if a
        wall is hugged at point blank the shot origin (and impact) is clamped to
        the wall surface instead of past it."""
        p = self.player
        L = GUN_LEN.get(p.weapon, 24)
        mx = p.x + math.cos(p.aim) * L
        my = p.y + math.sin(p.aim) * L
        hit = self.raycast(p.x, p.y, mx, my, 3.0, "shot")
        if hit is not None:
            return hit[1], hit[2], True
        return mx, my, False

    def fire(self):
        p = self.player
        w = WEAPONS[p.weapon]
        level = p.weapons.get(p.weapon, 1)
        dmg = w["damage"] * p.dmg_mult * (1.0 + 0.35 * (level - 1))
        if p.weapon == "beam":
            x0, y0, blocked = self.muzzle_origin()
            reach = self.beam_reach(x0, y0, p.aim, 900)
            x1, y1 = x0 + math.cos(p.aim) * reach, y0 + math.sin(p.aim) * reach
            for e in self.enemies:
                if e.dead:
                    continue
                ex, ey = e.x, e.y - e.hh
                seg = (x1-x0)**2 + (y1-y0)**2 or 1
                t = clamp(((ex-x0)*(x1-x0)+(ey-y0)*(y1-y0))/seg, 0, 1)
                if math.hypot(ex-(x0+t*(x1-x0)), ey-(y0+t*(y1-y0))) < e.r + 10:
                    self.hit_enemy(e, dmg, math.cos(p.aim), math.sin(p.aim))
            self.beams.append([x0, y0, x1, y1, 0.1, w["color"]])
        elif p.weapon == "railgun":
            charge=clamp(p.rail_charge/1.35,0,1)
            dmg=w["damage"]*p.dmg_mult*(.6+1.4*charge)*(1.0+.35*(level-1))
            x0,y0,blocked=self.muzzle_origin()
            reach=self.beam_reach(x0,y0,p.aim,950)
            x1,y1=x0+math.cos(p.aim)*reach,y0+math.sin(p.aim)*reach
            seg=(x1-x0)**2+(y1-y0)**2 or 1
            for e in self.enemies:
                if e.dead:continue
                ex,ey=e.x,e.y-e.hh
                u=clamp(((ex-x0)*(x1-x0)+(ey-y0)*(y1-y0))/seg,0,1)
                if math.hypot(ex-(x0+u*(x1-x0)),ey-(y0+u*(y1-y0)))<e.r+13:
                    self.hit_enemy(e,dmg,math.cos(p.aim),math.sin(p.aim))
            self.beams.append([x0,y0,x1,y1,.22,w["color"]])
            p.rail_charge=0.0;p.rail_charging=False
        elif p.weapon == "arc":
            angle=p.aim;current=self.muzzle_origin()[:2];used=set();last=None
            for hop in range(4):
                choices=[]
                for e in self.enemies:
                    if e.dead or id(e) in used:continue
                    dx,dy=e.x-current[0],(e.y-e.hh)-current[1]
                    dist=math.hypot(dx,dy)
                    if dist>(560 if hop==0 else 205):continue
                    if not self.line_clear(current[0], current[1], e.x, e.y, 2.0):continue
                    aim=math.atan2(dy,dx)
                    diff=abs((aim-angle+math.pi)%TAU-math.pi)
                    if hop==0 and diff>.30:continue
                    if hop>0 and dist>190:continue
                    choices.append((dist,e))
                if not choices:break
                _,target=min(choices,key=lambda item:item[0]);used.add(id(target))
                end=(target.x,target.y-target.hh)
                self.hit_enemy(target,dmg*(.82**hop),math.cos(angle),math.sin(angle))
                if last is not None:
                    self.beams.append([last[0],last[1],end[0],end[1],.13,w["color"]])
                else:
                    self.beams.append([current[0],current[1],end[0],end[1],.13,w["color"]])
                last=end;current=end;angle=math.atan2(end[1]-(p.y-SHOULDER_DY),end[0]-p.x)
        else:
            pellets = w["pellets"] + (level - 1 if p.weapon == "scatter" else 0)
            gx, gy, sx, sy, ux, uy, wall_reach = self.aim_ray()
            base_a = math.atan2(uy, ux)
            for _ in range(pellets):
                if len(self.bullets) >= MAX_BULLETS:
                    break
                a = base_a + random.uniform(-w["spread"], w["spread"])
                ca, sa = math.cos(a), math.sin(a)
                bx, by = gx, gy  # ground plane; drawn BULLET_Z above this point
                hit = self.raycast(p.x, p.y, bx, by, 3.0, "shot")
                if hit is not None:
                    self.wall_impact(hit[1], hit[2], hit[3], hit[4], hit[5], 0.0, w["color"])
                    continue
                bu = Bullet(bx, by,
                    ca * w["speed"], sa * w["speed"], w["life"], dmg, w["color"], w["pierce"])
                bu.bounces = w.get("bounces", 0)
                self.bullets.append(bu)
        if ECHO_ABILITY_ENABLED:
            self.echo_records.append((self.t, p.x, p.y, p.aim, p.weapon))
        p.cool = w["cooldown"] / (p.rate_mult
                                  * (1.0 + (PASSIVES_ENABLED and p.momentum and p.moving and 0.06 * p.momentum or 0.0))
                                  * (1.75 if p.overcharge_t > 0 else 1.0))
        p.muzzle = 0.09 if p.weapon == "beam" else 0.075
        p.muzzle_color = w["color"]
        self.sounds.play("shoot_" + p.weapon)
        p.kx -= math.cos(p.aim) * w["recoil"]
        p.ky -= math.sin(p.aim) * w["recoil"]
        mx,my=self.muzzle_origin()[:2]
        sparks={"pistol":3,"scatter":8,"beam":5,"arc":7,"railgun":12}.get(p.weapon,3)
        self.burst(mx,my,BULLET_Z,w["color"],sparks,170,2,260,True,.2)
        # Short tumbling shell/spark flicks sell the kick without allocating surfaces.
        side_x,side_y=-math.sin(p.aim),math.cos(p.aim)
        for i in range(2 if p.weapon in ("pistol","scatter") else 1):
            if len(self.particles)>=MAX_PARTICLES:break
            sp=85+random.random()*55
            self.particles.append(Particle(mx-math.cos(p.aim)*14+side_x*3,my-math.sin(p.aim)*14+side_y*3,BULLET_Z,
                side_x*sp-math.cos(p.aim)*25,side_y*sp*.5-math.sin(p.aim)*25,
                65,0.22,(255,205,105) if p.weapon in ("pistol","scatter") else w["color"],2,240,True))

    def hit_player(self, dmg, fromx, fromy):
        p = self.player
        if p.invincible or not p.alive:
            return
        if p.shield > 0:
            ab = min(p.shield, dmg)
            p.shield -= ab
            dmg -= ab
        p.hp -= dmg
        self.wave_dmg += dmg
        self.sounds.play("hurt")
        p.inv = HIT_INV
        p.flash = 0.25
        self.hurt_t = 0.25
        self.edge_flash_c, self.edge_flash_t = (255, 38, 72), 0.48
        self.edge_flash_dir = math.atan2(fromy - p.y, fromx - p.x)  # damage came FROM here
        self.shake = max(self.shake, 9)
        if self.streak > 0:
            self.add_text(p.x, p.y - 60, "STREAK LOST", (255, 90, 90), 22)
        self.streak = 0
        d = math.hypot(p.x - fromx, p.y - fromy) or 1
        p.kx += (p.x - fromx) / d * 220
        p.ky += (p.y - fromy) / d * 220
        self.burst(p.x, p.y, 20, (255, 70, 90), 14, 200, 3, 500, True, 0.5)
        if p.hp <= 0 and PASSIVES_ENABLED and getattr(p, "second_wind", 0) > 0 and p.alive:
            p.second_wind -= 1
            p.hp = max(1.0, p.max_hp * 0.35)
            p.inv = max(p.inv, 1.2)
            self.add_text(p.x, p.y - 70, "SECOND WIND", (90, 220, 140), 24)
            self.rings.append([p.x, p.y, 0.0, 0.4, 70, (90, 220, 140)])
            self.sounds.play("pickup_shield")
            return
        if p.hp <= 0:
            p.hp = 0
            p.alive = False
            self.state = DEAD
            self.dead_t = 0.0
            near, nd = None, 1e9
            for e in self.enemies:
                dd = (e.x - p.x) ** 2 + (e.y - p.y) ** 2
                if dd < nd:
                    near, nd = e, dd
            cause = ENEMY_NAMES.get(near.kind, near.kind) + " hit" if near and nd < 260 ** 2 else "hazard/unknown"
            self._telemetry("died", cause)
            self.burst(p.x, p.y, 20, CYAN, 50, 320, 4, 400, True, 0.9)
            self.shake = 16
            self.sounds.play("death")
            self.dead_phase = "name"
            self.name_buf = self.last_name
            if self.last_name:
                self.submit_name()
            else:
                pygame.key.start_text_input()

    def hit_enemy(self, e, dmg, nx, ny):
        if getattr(e, "shield_on", False):
            dmg = 0.0
            self.burst(e.x + nx * e.r, e.y, 6, (140, 200, 255), 3, 90, 2, 300, True, 0.18)
        mult = getattr(e, "dmg_taken_mult", 1.0)
        if mult != 1.0:
            dmg *= mult
        if e.kind == "shielder" and self.player.weapon != "beam":
            toward_player = math.atan2(self.player.y-e.y,self.player.x-e.x)
            if math.cos(toward_player)*nx + math.sin(toward_player)*ny < -0.5:
                dmg *= 0.28
        if e.vuln_t > 0:
            dmg *= 1.5
        if e.plate_hp > 0:
            e.plate_hp -= dmg
            if e.plate_hp > 0:
                dmg = 0.0
            else:
                dmg = -e.plate_hp
                e.plate_hp = 0.0
                e.stun_t = max(e.stun_t, 0.8)
                e.set_est(self, EST_STUN)
                self.burst(e.x, e.y, e.hh, (255, 190, 90), 10, 190, 3, 420, True, 0.3)
                self.sounds.play("smash")
                self.shake = max(self.shake, 4.0)
        e.hp -= dmg
        e.flash = 0.22
        if dmg >= 26 and e.stun_t <= 0 and e.kind not in ("echo", "architect"):
            e.stun_t = 0.35
        if len(self.texts) < MAX_TEXTS:
            self.add_text(e.x, e.y - e.hh - 8, "-%d" % max(1, int(dmg)), (170, 235, 255), 20)
        self.sounds.play("hit")
        e.kx += nx * 260 * e.d["kb"]
        e.ky += ny * 260 * e.d["kb"]
        self.burst(e.x, e.y, e.hh, (255, 90, 160) if e.kind == "crawler" else (255, 150, 60), 4, 120, 2, 400, True, 0.3)
        if e.hp <= 0 and not e.dead:
            self.kill_enemy(e)

    def kill_enemy(self, e):
        if e.kind == "architect" and not getattr(e, "defeat_done", False):
            if not getattr(e, "defeat_started", False):
                e.defeat_started = True
                e.bsm = "defeated"
                e.st = BOSS_DEFEAT_TIME
                e.death_fx_t = 0.0
                e.shield_on = False
                e.atk = None
                e.dmg_taken_mult = 1.0
                self.slowmo_t = 1.0
                self.white_flash_t = 0.35
                self.boss_banner, self.boss_banner_t = "THE ARCHITECT FALLS", 2.0
                self.sounds.play("boss_death")
                self.shake = max(self.shake, 14)
                self.edge_flash_c, self.edge_flash_t = (255, 225, 145), 0.5
            return
        e.dead = True
        d = e.d
        if e.kind in ("brute","echo","architect"):
            self.hitstop_frames=max(self.hitstop_frames,2 if e.kind=="brute" else 3)
            self.edge_flash_c,self.edge_flash_t=(255,225,145),max(self.edge_flash_t,.2)
        if e.elite == "explosive":
            self.blast(e.x, e.y, 82, 22, (255, 110, 55), hits_player=False)
        if e.kind == "splitter":
            for side in (-1,1):
                if len(self.enemies) < MAX_ENEMIES:
                    sx,sy=self.safe_spawn(e.x+side*20,e.y+random.uniform(-14,14),6)
                    small=Enemy("crawler",sx,sy,self.wave)
                    small.hp=small.maxhp=max(7.0,small.maxhp*0.55)
                    small.speed*=1.22
                    self.enemies.append(small)
                    self.wave_total += 1
        self.kills += 1
        self.streak += 1
        self.best_streak = max(self.best_streak, self.streak)
        pts = d["points"] * self.mult
        self.score += pts
        self.add_text(e.x, e.y - e.hh - 22, "+%d" % pts, (255, 235, 140), 34 if e.kind in ("brute", "echo") else 26)
        self.edge_flash_c, self.edge_flash_t = (255, 190, 70), max(self.edge_flash_t, 0.12)
        death_fx = {
            "crawler": ((255, 65, 165), 26, 220, 4),
            "brute": ((255, 115, 45), 52, 300, 5),
            "spitter": ((100, 255, 140), 34, 240, 3),
            "bomber": ((255, 105, 35), 42, 280, 4),
            "echo": ((170, 80, 255), 88, 360, 5),
            "splitter": ((255, 75, 190), 34, 260, 4),
            "shielder": ((80, 180, 255), 42, 250, 4),
            "phantom": ((175, 95, 255), 38, 300, 4),
            "sniper": ((255, 95, 95), 36, 250, 4),
            "architect": ((255, 180, 70), 100, 370, 5),
        }
        col, count, speed, size = death_fx.get(e.kind, ((255, 120, 80), 32, 240, 4))
        self.burst(e.x, e.y, e.hh, col, count, speed, size, 500, True, 0.65)
        self.sounds.play("kill")
        if e.kind in ("echo", "architect"):
            self.burst(e.x, e.y, e.hh, (220, 190, 255) if e.kind == "echo" else (255,190,80), 64, 420, 3, 380, True, 0.85)
            self.rings.append([e.x, e.y, 0.0, 0.85, 185, (170, 80, 255) if e.kind == "echo" else (255,160,50)])
            self.shake = max(self.shake, 18)
        else:
            self.shake = max(self.shake, 4 if e.kind in ("crawler", "spitter") else 9)
        n = d["coins"] + (1 if random.random() < d["extra_coin"] else 0)
        for _ in range(n):
            if len(self.pickups) < MAX_PICKUPS:
                self.pickups.append(Coin(e.x, e.y))
        if random.random() < d["heart"] and len(self.pickups) < MAX_PICKUPS:
            self.pickups.append(Heart(e.x, e.y))
        if random.random() < 0.025 and len(self.pickups) < MAX_PICKUPS:
            self.pickups.append(PowerPickup(e.x, e.y, random.choice(("shield", "magnet", "bomb", "overcharge"))))

# ---- arena layouts and collision
    @staticmethod
    def _circle_hits_obstacle(x, y, radius, ob):
        kind, ox, oy, a, b = ob
        if kind == "pillar":
            return (x - ox) ** 2 + (y - oy) ** 2 < (a + radius) ** 2
        cx = clamp(x, ox, ox + a)
        cy = clamp(y, oy, oy + b)
        return (x - cx) ** 2 + (y - cy) ** 2 < radius * radius

    def _arena_keepouts(self):
        p = self.player
        points = [(W * 0.5, (AY0 + AY1) * 0.5, Player.R + 60),
                  (W * 0.5, AY1 - 60, Player.R + 60)]
        if p is not None:
            points.append((p.x, p.y, Player.R + 60))
        # Reserve the perimeter spawn lanes so wave markers can always arrive cleanly.
        for yy in (AY0 + 26, (AY0 + AY1) * 0.5, AY1 - 26):
            xl, xr = arena_x(yy)
            points.extend(((xl + 20, yy, 24), (xr - 20, yy, 24)))
        for xx in (W * 0.5,):
            points.extend(((xx, AY0 + 20, 28), (xx, AY1 - 20, 28)))
        for pk in getattr(self, "pickups", ()):
            points.append((pk.x, pk.y, 26))
        for marker in getattr(self, "markers", ()):
            points.append((marker[0], marker[1], 48 if "echo" in marker[2] else 36))
        return points

    def _obstacle_clear_of_keepouts(self, ob, points):
        return not any(self._circle_hits_obstacle(x, y, r, ob) for x, y, r in points)

    def build_arena(self):
        if ECHO_ABILITY_ENABLED:
            self.echo_ghost = None  # ghost paths are invalid in a new arena
        if self.wave in (10, 20):
            index = 4  # dedicated Architect arena
        else:
            index = min(3, max(0, (self.wave - 1) // 5))
        if index == self.arena_index and self.obstacles:
            return
        changed = self.arena_index >= 0 and index != self.arena_index
        if changed and hasattr(self, "player"):
            # Free the Warden under the old collision map before replacing it.
            self.recover_player()
        self.arena_index = index
        themes = ((40, 210, 245), (255, 65, 175), (255, 190, 65), (130, 255, 150), (255, 90, 70))
        self.arena_theme = themes[index]
        if hasattr(self, "floor_themes"):
            self.floor = self.floor_themes[index]
        if index == 0:
            # S4 sector 1 "Foundry approach": central lane, side pillars, bottom chokes
            raw = [
                ("wall", 380, 250, 26, 110), ("wall", 554, 250, 26, 110),
                ("pillar", 250, 310, 28, 0), ("pillar", 710, 310, 28, 0),
                ("wall", 250, 480, 120, 20), ("wall", 590, 480, 120, 20),
                ("hazard", 560, 420, 80, 52),
                ("cover", 200, 380, 80, 16), ("cover", 680, 380, 80, 16), ("cover", 440, 210, 80, 16),
                ("destructible", 300, 210, 34, 30), ("destructible", 338, 210, 34, 30),
                ("destructible", 620, 555, 22, 22), ("destructible", 648, 555, 22, 22), ("destructible", 634, 527, 22, 22),
            ]
        elif index == 1:
            # S4 sector 2 "Reactor ring": side walls, mid divider, twin hazards
            raw = [
                ("wall", 280, 250, 22, 60), ("wall", 658, 250, 22, 60),
                ("wall", 400, 430, 160, 22),
                ("pillar", 470, 192, 28, 0),
                ("hazard", 150, 300, 70, 90), ("hazard", 740, 300, 70, 90),
                ("cover", 200, 470, 90, 16), ("cover", 670, 470, 90, 16), ("cover", 350, 150, 90, 16),
                ("destructible", 250, 180, 34, 30), ("destructible", 304, 180, 34, 30),
                ("destructible", 180, 460, 22, 22), ("destructible", 180, 512, 22, 22), ("destructible", 770, 200, 22, 22),
            ]
        elif index == 2:
            # S4 sector 3 "Depot rows": long walls with a center gap, side hazards
            raw = [
                ("wall", 240, 300, 120, 22), ("wall", 600, 300, 120, 22),
                ("wall", 400, 450, 160, 22),
                ("pillar", 480, 180, 28, 0),
                ("hazard", 160, 300, 60, 80), ("hazard", 740, 300, 60, 80),
                ("cover", 200, 420, 80, 16), ("cover", 680, 420, 80, 16), ("cover", 360, 150, 90, 16),
                ("destructible", 240, 520, 34, 30), ("destructible", 296, 520, 34, 30),
                ("destructible", 770, 530, 22, 22), ("destructible", 822, 530, 22, 22),
            ]
        elif index == 3:
            # S4 sector 4 "Kill box": funnel walls, center pillar, twin hazards
            raw = [
                ("wall", 350, 250, 22, 70), ("wall", 588, 250, 22, 70),
                ("wall", 350, 454, 22, 70), ("wall", 588, 454, 22, 70),
                ("hazard", 400, 430, 46, 40), ("hazard", 514, 430, 46, 40),
                ("cover", 150, 300, 90, 16), ("cover", 720, 300, 90, 16), ("cover", 190, 520, 90, 16), ("cover", 680, 520, 90, 16),
                ("destructible", 300, 150, 34, 30), ("destructible", 370, 150, 34, 30),
                ("destructible", 640, 200, 22, 22), ("destructible", 692, 200, 22, 22), ("destructible", 700, 560, 22, 22),
            ]
        else:
            # index == 4 boss arena
            # S4 boss arena "Architect's gate": open center for the boss, symmetric
            # low cover on all four diagonals, no static hazards (the boss brings
            # its own denial zones), wide lanes for LARGE clearance.
            raw = [
                ("cover", 300, 260, 90, 16), ("cover", 570, 260, 90, 16),
                ("cover", 300, 460, 90, 16), ("cover", 570, 460, 90, 16),
                ("pillar", 200, 360, 30, 0), ("pillar", 760, 360, 30, 0),
                ("destructible", 250, 540, 34, 30), ("destructible", 300, 540, 34, 30),
                ("destructible", 660, 540, 22, 22), ("destructible", 706, 540, 22, 22),
            ]
        raw = [map_obstacle(ob) for ob in raw]  # Stage R1: re-center/re-space the authored layout
        keepouts = self._arena_keepouts()
        self.obstacles = [ob for ob in raw if self._obstacle_clear_of_keepouts(ob, keepouts)][:MAX_OBSTACLES]
        self.destructibles = {}
        for ob in self.obstacles:
            if ob[0] == "destructible":
                barrel = ob[3] <= BARREL_MAX_W
                self.destructibles[ob] = {"hp": 12.0 if barrel else 30.0, "explosive": barrel}
        self.block_surfaces = {ob: build_block_surface(ob, self.arena_theme) for ob in self.obstacles if ob[0] != "hazard"}
        self.nav_dirty = True
        self.boss_barriers = []
        self.arena_intro_t = 2.4
        if changed:
            self.player.inv = max(self.player.inv, 1.5)
            self.edge_flash_c, self.edge_flash_t = (80, 235, 255), max(self.edge_flash_t, 0.48)
            self.recover_player()

    def solid_at(self, x, y, radius=0):
        for ob in self.obstacles:
            kind, ox, oy, a, b = ob
            if kind == "pillar":
                if (x - ox) ** 2 + (y - oy) ** 2 < (a + radius) ** 2:
                    return True
            elif kind in OB_BLOCKERS and ox - radius < x < ox + a + radius and oy - radius < y < oy + b + radius:
                return True
        return False

    def raycast(self, x0, y0, x1, y1, radius=0.0, mask="shot", entities=None):
        """Earliest hit along segment (x0,y0)->(x1,y1) for a body of `radius`.

        mask "shot"/"move": every blocker (solid + cover + destructible).
        mask "los":  solid + destructible only (low cover does not block sight).
        Returns (t, hx, hy, nx, ny, ob) or None. `entities` is an optional list of
        (x, y, r, obj) circles tested together with obstacles; obj replaces ob.
        """
        kinds = OB_SOLID + ("destructible",) if mask == "los" else OB_BLOCKERS
        best_t = 2.0
        best_ob = None
        best_entity = False
        bnx = bny = 0.0
        for ob in self.obstacles:
            kind, ox, oy, a, b = ob
            if kind not in kinds:
                continue
            if kind == "pillar":
                hit = segment_circle(x0, y0, x1, y1, ox, oy, a + radius)
                if hit is not None and hit < best_t:
                    best_t, best_ob, best_entity = hit, ob, False
                    hx, hy = x0 + (x1 - x0) * hit, y0 + (y1 - y0) * hit
                    d = math.hypot(hx - ox, hy - oy) or 1.0
                    bnx, bny = (hx - ox) / d, (hy - oy) / d
            else:
                res = segment_aabb(x0, y0, x1, y1,
                                   ox - radius, oy - radius, a + 2 * radius, b + 2 * radius)
                if res is not None and res[0] < best_t:
                    best_t, best_ob, best_entity = res[0], ob, False
                    bnx, bny = res[1], res[2]
        if entities:
            for ex, ey, er, obj in entities:
                hit = segment_circle(x0, y0, x1, y1, ex, ey, er + radius)
                if hit is not None and hit < best_t:
                    best_t, best_ob, best_entity = hit, obj, True
                    hx, hy = x0 + (x1 - x0) * hit, y0 + (y1 - y0) * hit
                    d = math.hypot(hx - ex, hy - ey) or 1.0
                    bnx, bny = (hx - ex) / d, (hy - ey) / d
        if best_ob is None:
            return None
        hx = x0 + (x1 - x0) * best_t
        hy = y0 + (y1 - y0) * best_t
        return (best_t, hx, hy, bnx, bny, best_ob)

    def line_clear(self, x0, y0, x1, y1, radius=4.0):
        """True when nothing in the LOS mask stands between the two ground points."""
        return self.raycast(x0, y0, x1, y1, radius, "los") is None

    def wall_impact(self, hx, hy, hnx, hny, ob, dmg, color):
        """Shared projectile-wall impact: sparks, scorch decal, throttled sound."""
        self.burst(hx, hy, 8, mix(color, WHITE, 0.35), 6, 150, 2, 420, True, 0.22)
        if len(self.decals) < MAX_DECALS:
            self.decals.append([hx, hy, 7 + random.random() * 4, 3.5, (22, 20, 30)])
        self.wall_snd_t = max(0.0, getattr(self, "wall_snd_t", 0.0))
        if self.wall_snd_t <= 0.0:
            self.sounds.play("wall_hit")
            self.wall_snd_t = 0.06
        if ob is not None and ob[0] == "destructible" and dmg > 0:
            self.damage_obstacle(ob, dmg, hx, hy)

    def damage_obstacle(self, ob, dmg, hx, hy):
        """Destructibles take damage, spark, then burst into debris (barrels explode)."""
        info = self.destructibles.get(ob)
        if info is None:
            return
        info["hp"] -= dmg
        self.burst(hx, hy, 14, (255, 200, 120), 5, 130, 2, 380, True, 0.25)
        if info["hp"] > 0:
            return
        if ob in self.obstacles:
            self.obstacles.remove(ob)
        self.destructibles.pop(ob, None)
        self.block_surfaces.pop(ob, None)
        self.nav_dirty = True
        cx, cy = ob[1] + ob[3] / 2, ob[2] + ob[4] / 2
        self.burst(cx, cy, 16, (170, 130, 90), 16, 210, 3, 460, True, 0.5)
        self.sounds.play("smash")
        if info.get("explosive"):
            self.blast(cx, cy, 115, 34, (255, 120, 45), hits_player_damage=16, cue="barrel")
        if info.get("conduit"):
            self.burst(cx, cy, 12, (120, 210, 255), 22, 260, 3, 440, True, 0.6)
            self.rings.append([cx, cy, 0.0, 0.5, 90, (120, 210, 255)])
            self.sounds.play("smash")

    def blast(self, x, y, radius, dmg, color=(255, 110, 55), hits_player=True,
              hits_player_damage=None, hits_enemies=True, cue="bomber"):
        """LOS-gated explosion: only actors with clear line of sight take damage."""
        self.rings.append([x, y, 0.0, 0.5, radius, color])
        self.burst(x, y, 16, color, 30, 300, 4, 420, True, 0.6)
        self.shake = max(self.shake, 9)
        self.sounds.play(cue)
        if hits_enemies:
            for e in list(self.enemies):
                if e.dead:
                    continue
                d = math.hypot(e.x - x, e.y - y)
                if d > radius + e.r:
                    continue
                if d > 12 and self.raycast(x, y, e.x, e.y, 4.0, "shot") is not None:
                    continue
                inv = 1.0 / (d or 1.0)
                fall = 1.0 - 0.4 * d / max(radius, 1.0)
                self.hit_enemy(e, dmg * fall, (e.x - x) * inv, (e.y - y) * inv)
        p = self.player
        if hits_player and p.alive and not p.invincible:
            d = math.hypot(p.x - x, p.y - y)
            if d <= radius + p.R:
                if d <= 12 or self.raycast(x, y, p.x, p.y, 4.0, "shot") is None:
                    pd = hits_player_damage if hits_player_damage is not None else dmg * 0.6
                    self.hit_player(pd, x, y)

    def move_solid(self, x, y, nx, ny, radius):
        dx, dy = nx - x, ny - y
        steps = max(1, int(math.ceil(max(abs(dx), abs(dy)) / max(4.0, radius * 0.45))))
        px, py = x, y
        blocked_x = blocked_y = False
        for i in range(1, steps + 1):
            tx, ty = x + dx * i / steps, y + dy * i / steps
            if not blocked_x and not blocked_y and not self.solid_at(tx, ty, radius):
                px, py = tx, ty
                continue
            if not blocked_x:
                if not self.solid_at(tx, py, radius):
                    px = tx
                else:
                    blocked_x = True
            if not blocked_y:
                if not self.solid_at(px, ty, radius):
                    py = ty
                else:
                    blocked_y = True
            if blocked_x and blocked_y:
                break
        return clamp_arena(px, py, radius)

    def nearest_free(self, x, y, radius=10, exclude_current=False):
        x, y = clamp_arena(x, y, radius)
        if not exclude_current and not self.solid_at(x, y, radius):
            return x, y
        # Search outward in short rings, nearest candidates first; deterministic for tests.
        step = max(6, int(radius * 0.65))
        for ring in range(1, 41):
            radius_px = ring * step
            count = max(8, int(TAU * radius_px / step))
            for i in range(count):
                a = TAU * i / count
                tx, ty = clamp_arena(x + math.cos(a) * radius_px,
                                     y + math.sin(a) * radius_px, radius)
                if not self.solid_at(tx, ty, radius):
                    return tx, ty
        # Arena layouts reserve both center and perimeter lanes; one will be open.
        for yy in range(AY0 + 24, AY1 - 18, 18):
            xl, xr = arena_x(yy)
            for xx in range(int(xl + radius + 8), int(xr - radius - 8), 18):
                if not self.solid_at(xx, yy, radius):
                    return float(xx), float(yy)
        return W * 0.5, AY1 - 60

    def safe_spawn(self, x, y, radius=10):
        return self.nearest_free(x, y, radius)

    def recover_player(self):
        p = self.player
        if self.solid_at(p.x, p.y, p.R):
            old = (p.x, p.y)
            p.x, p.y = self.nearest_free(p.x, p.y, p.R)
            if self.debug:
                self.debug_note = "player unstuck %.0f,%.0f -> %.0f,%.0f" % (old[0], old[1], p.x, p.y)
        return not self.solid_at(p.x, p.y, p.R)

    def recover_enemies(self):
        for e in self.enemies:
            if not e.dead and self.solid_at(e.x, e.y, e.r * 0.5):
                e.x, e.y = self.nearest_free(e.x, e.y, e.r * 0.5)

    def hazard_at(self, x, y):
        if any(ob[0] == "hazard" and ob[1] <= x <= ob[1] + ob[3] and ob[2] <= y <= ob[2] + ob[4]
               for ob in self.obstacles):
            return True
        return any(dz[3] <= 0 and dz[4] > 0 and (x - dz[0]) ** 2 + (y - dz[1]) ** 2 < dz[2] ** 2
                   for dz in self.dynamic_hazards)

    def add_dynamic_hazard(self, x, y, r, telegraph, active, dmg):
        """Boss area-denial zone: telegraphed circle that turns dangerous (S5)."""
        if len(self.dynamic_hazards) < 12:
            self.dynamic_hazards.append([x, y, r, telegraph, active, dmg, telegraph])

    def create_boss_barrier(self, x, y):
        base_x, base_y = clamp(x, AX0 + 60, AX1 - 150), clamp(y, AY0 + 60, AY1 - 30)
        for radius in (0, 38, 76, 114, 152):
            for angle in (0, math.pi / 4, math.pi / 2, 3 * math.pi / 4,
                          math.pi, 5 * math.pi / 4, 3 * math.pi / 2, 7 * math.pi / 4):
                ox = clamp(base_x + math.cos(angle) * radius, AX0 + 60, AX1 - 150)
                oy = clamp(base_y + math.sin(angle) * radius, AY0 + 60, AY1 - 30)
                blocked = False
                for actor in [self.player] + [e for e in self.enemies if not e.dead]:
                    nearest_x = clamp(actor.x, ox, ox + 90)
                    nearest_y = clamp(actor.y, oy, oy + 12)
                    if (actor.x - nearest_x) ** 2 + (actor.y - nearest_y) ** 2 < (actor.R if actor is self.player else actor.r * 0.5) ** 2:
                        blocked = True
                        break
                if blocked:
                    continue
                if any(self._circle_hits_obstacle(ox + 45, oy + 6, 8, ob) for ob in self.obstacles):
                    continue
                ob = ("barrier", ox, oy, 90, 12)
                self.obstacles.append(ob)
                self.block_surfaces[ob] = build_block_surface(ob, self.arena_theme)
                self.boss_barriers.append([ob, 5.5])
                self.nav_dirty = True
                return True
        return False

    def beam_reach(self, x, y, angle, reach):
        """Exact distance the beam travels before a LOS blocker (walls/destructibles)."""
        hit = self.raycast(x, y, x + math.cos(angle) * reach, y + math.sin(angle) * reach, 2.0, "los")
        if hit is None:
            return reach
        return max(0.0, hit[0] * reach)

    # ---- navigation steering (S2)
    def nav_maintain(self, dt):
        """Rebuild the grid when dirty; recompute flow fields on the 0.25 s cadence,
        staggered between the SMALL and LARGE clearance classes."""
        if self.nav_dirty:
            self.nav.rebuild(self.obstacles, self)
            self.nav_dirty = False
            self.nav_stats["rebuilds"] += 1
        self.nav.flow_timer -= dt
        if self.nav.flow_timer > 0:
            return
        self.nav.flow_timer = 0.25
        px, py = self.player.x, self.player.y
        key = self.nav.flow_turn
        cell = self.nav.cell_of(px, py)
        if cell != self.nav.last_player_cell[key] or self.nav.dist[key] is None:
            self.nav.compute_flow(key, px, py)
            self.nav.flow_turn = "L" if key == "S" else "S"

    def nav_class(self, e):
        return "L" if (e.kind in ("brute", "echo", "architect") or e.r > 14) else "S"

    def nav_steer(self, e, wx, wy, sp, dt, nx, ny, dist):
        """Blend behaviour intent with the flow field, wall whiskers, melee-token
        orbiting and a turn-rate limit. Returns (wx, wy, sp)."""
        p = self.player
        if sp <= 0.01 or e.kind in ("echo", "architect"):
            return wx, wy, sp
        cur = math.atan2(e.svy, e.svx) if (e.svx or e.svy) else math.atan2(wy, wx)
        if dist < 620 and self.raycast(e.x, e.y, p.x, p.y, max(4.0, e.r * 0.5), "move") is None:
            pass  # direct-chase shortcut: behaviour direction is already valid
        else:
            d = self.nav.flow_dir(self.nav_class(e), e.x, e.y)
            if d is not None:
                wx, wy = d[0] * 0.75 + wx * 0.25, d[1] * 0.75 + wy * 0.25
                L = math.hypot(wx, wy) or 1.0
                wx, wy = wx / L, wy / L
        if (e.d["damage"] > 0 and e.kind not in ("spitter", "sniper") and dist < 150
                and id(e) not in self.melee_tokens):
            tx, ty = -ny * e.orbit_dir, nx * e.orbit_dir
            wx, wy = tx + nx * 0.4, ty + ny * 0.4
            L = math.hypot(wx, wy) or 1.0
            wx, wy = wx / L, wy / L
        lookahead = max(30.0, e.r * 3.0)
        if self.raycast(e.x, e.y, e.x + math.cos(cur) * lookahead,
                        e.y + math.sin(cur) * lookahead, e.r * 0.5, "move") is not None:
            for side in (1, -1):
                a2 = cur + side * 0.7
                if self.raycast(e.x, e.y, e.x + math.cos(a2) * lookahead,
                                e.y + math.sin(a2) * lookahead, e.r * 0.5, "move") is None:
                    cur = a2
                    break
            else:
                cur += math.pi / 2
        else:
            tgt = math.atan2(wy, wx)
            cur += clamp(angle_diff(cur, tgt), -9.0 * dt, 9.0 * dt)
        e.svx, e.svy = math.cos(cur), math.sin(cur)
        return e.svx, e.svy, sp

    def update_attack_tokens(self):
        """Melee pressure near the player is token-limited; ranged fire too."""
        p = self.player
        cap = 3 + min(3, self.wave // 6)
        cand = [e for e in self.enemies
                if not e.dead and e.d["damage"] > 0 and e.kind not in ("echo", "architect")]
        cand.sort(key=lambda e: (e.x - p.x) ** 2 + (e.y - p.y) ** 2)
        self.melee_tokens = {id(e) for e in cand[:cap]
                             if (e.x - p.x) ** 2 + (e.y - p.y) ** 2 < 260.0 ** 2}
        ranged = [e for e in self.enemies if not e.dead and e.kind in ("spitter", "sniper")]
        ranged.sort(key=lambda e: (e.x - p.x) ** 2 + (e.y - p.y) ** 2)
        self.ranged_tokens = {id(e) for e in ranged[:3]}
        self.ranger_spots = {(int(e.spot[0] // 20), int(e.spot[1] // 20)) for e in self.enemies
                             if e.kind == "spitter" and not e.dead and e.spot is not None}
        self.flank_spots = {(int(e.flank[0] // 20), int(e.flank[1] // 20)) for e in self.enemies
                            if e.kind == "ravager" and not e.dead and e.flank is not None}

    def request_path(self, e, tx, ty):
        if len(self.path_queue) < 12:
            self.path_queue.append((e, tx, ty))
            self.nav_stats["path_requests"] += 1

    def process_paths(self):
        budget = 2
        while self.path_queue and budget > 0:
            e, tx, ty = self.path_queue.pop(0)
            if e.dead:
                continue
            e.path = self.nav.astar(self.nav_class(e), e.x, e.y, tx, ty)
            e.path_i = 0
            e.path_target = (tx, ty)
            budget -= 1

    def build_separation_hash(self):
        h = {}
        for e in self.enemies:
            if e.dead:
                continue
            key = (int(e.x // 64), int(e.y // 64))
            if key in h:
                h[key].append(e)
            else:
                h[key] = [e]
        self.sep_hash = h

    # ---- spawning
    def edge_spawn(self, far=260):
        """Spawn at a nav-validated gate: reachable, far from the player, outside
        hazards and the player's current fire lane."""
        p = self.player
        gates = self.nav.gates
        random.shuffle(gates)
        for gx, gy in gates:
            if math.hypot(gx - p.x, gy - p.y) < max(far, 260.0):
                continue
            if self.hazard_at(gx, gy):
                continue
            lane = math.atan2(gy - p.y, gx - p.x)
            if abs(angle_diff(p.aim, lane)) < 0.12 and self.line_clear(p.x, p.y, gx, gy, 8.0):
                continue  # never spawn in the player's current line of fire
            if not self.nav.reachable("S", gx, gy):
                continue
            return self.safe_spawn(gx, gy, 14)
        x = y = 0
        for _ in range(6):
            side = random.choice("TBLR")
            if side == "T":
                y = AY0 + 8
                x = random.uniform(*arena_x(y))
            elif side == "B":
                y = AY1 - 6
                x = random.uniform(*arena_x(y))
            else:
                y = random.uniform(AY0 + 24, AY1 - 24)
                xl, xr = arena_x(y)
                x = xl + 12 if side == "L" else xr - 12
            if math.hypot(x - p.x, y - p.y) > far and not self.solid_at(x, y, 14):
                return self.safe_spawn(x, y, 14)
        return self.safe_spawn(x, y, 14)

    def update_spawning(self, dt):
        for m in self.markers:
            m[3] -= dt
        for m in [m for m in self.markers if m[3] <= 0]:
            self.markers.remove(m)
            for kind in m[2]:
                if len(self.enemies) >= MAX_ENEMIES:
                    break
                ox, oy = random.uniform(-40, 40), random.uniform(-40, 40)
                x, y = self.safe_spawn(m[0] + ox, m[1] + oy, 10)
                if kind == "echo":
                    x, y = self.safe_spawn(m[0], m[1], 16)
                enemy = Enemy(kind, x, y, self.wave)
                if (self.wave in (7, 13) and kind == "brute" and not self.miniboss_done
                        and len(self.enemies) > 0):
                    enemy.miniboss = True
                    enemy.elite = "miniboss"
                    enemy.elite_color = (255, 130, 40)
                    enemy.plate_hp = 70 + self.wave * 4
                    enemy.maxhp *= 1.35
                    enemy.hp = enemy.maxhp
                    enemy.d = dict(enemy.d, coins=enemy.d["coins"] + 4, heart=1.0,
                                   points=enemy.d["points"] * 2)
                    self.miniboss_done = True
                if self.wave >= 8 and kind not in ("echo", "architect") and random.random() < 0.14:
                    enemy.elite = random.choice(("fast", "armored", "explosive", "vampiric"))
                    enemy.elite_color = {"fast":(255,235,80),"armored":(100,190,255),"explosive":(255,100,60),"vampiric":(200,70,255)}[enemy.elite]
                    if enemy.elite == "fast":
                        enemy.speed = min(enemy.speed * 1.32, ELITE_FAST_CAP)
                    elif enemy.elite == "armored": enemy.maxhp *= 1.5; enemy.hp = enemy.maxhp
                    enemy.d = dict(enemy.d, coins=enemy.d["coins"]+2)
                self.enemies.append(enemy)
                if kind in ("echo", "architect"):
                    self.sounds.play("boss_spawn")
                if kind == "architect":
                    self.boss_ref = enemy
                    self.boss_intro_t = 2.5
                    self.boss_banner, self.boss_banner_t = "THE ARCHITECT", 2.5
                self.burst(x, y, 6, (255, 60, 120), 8, 160, 3, 300, True, 0.35)
        pending = sum(len(m[2]) for m in self.markers)
        if self.spawn_queue:
            self.spawn_timer -= dt
            room = MAX_ENEMIES - (len(self.enemies) + pending)
            if self.spawn_timer <= 0 and room > 0:
                kind = self.spawn_queue.pop()
                group = [kind]
                if kind == "crawler":
                    for _ in range(random.randint(1, 3)):
                        if len(group) < room and self.spawn_queue and self.spawn_queue[-1] == "crawler":
                            group.append(self.spawn_queue.pop())
                x, y = self.edge_spawn(260 if kind == "echo" else 180)
                self.markers.append([x, y, group, 1.4 if kind == "echo" else 0.8])
                self.spawn_timer = max(0.22, 1.05 - 0.06 * self.wave) * (0.6 + 0.4 * len(group))

    # ---- world update
    def update_world(self, dt, active=True):
        p = self.player
        keys, mouse, down = self.poll()
        self.recover_player()
        if p.alive and active:
            self.update_player(dt, keys, mouse, down)
            self.recover_player()
            if self.hazard_at(p.x, p.y) and not p.invincible and self.hazard_tick <= 0:
                self.hit_player(HAZARD_DPS * 0.55, p.x, p.y - 20)
                self.hazard_tick = 0.55
        for b in self.bullets:
            b.update(dt, self)
            if b.dead:
                continue
            for s in self.eshots:  # shoot enemy projectiles out of the air
                if not s.dead and (b.x - s.x) ** 2 + (b.y - s.y) ** 2 < (s.r + 5) ** 2:
                    s.dead = True
                    self.burst(s.x, s.y, 14, s.color, 6, 120, 2, 300, True, 0.25)
                    if b.pierce <= 0:
                        b.dead = True
                    break
        self.bullets = [b for b in self.bullets if not b.dead]
        for s in self.eshots:
            if not s.dead:
                s.update(dt, self)
        self.eshots = [s for s in self.eshots if not s.dead]
        for m in self.mines:
            if not m.dead:
                m.update(dt, self)
        self.mines = [m for m in self.mines if not m.dead]
        self.vent_t = getattr(self, "vent_t", 0.0) - dt
        if self.vent_t <= 0.0 and len(self.particles) < MAX_PARTICLES - 6 and self.fx_quality > 0.35:
            self.vent_t = 0.3
            vx_, vy_ = STEAM_VENTS[random.randrange(len(STEAM_VENTS))]
            self.particles.append(Particle(vx_ + random.uniform(-5, 5), vy_, 2, random.uniform(-4, 4),
                                           random.uniform(-6, -2), random.uniform(16, 30), 1.1,
                                           (150, 160, 185), 2, 0, False))
        self.wall_snd_t = max(0.0, self.wall_snd_t - dt)
        for dz in self.dynamic_hazards:
            if dz[3] > 0:
                dz[3] -= dt
            else:
                dz[4] -= dt
        self.dynamic_hazards = [dz for dz in self.dynamic_hazards if dz[4] > 0]
        for dc in self.decals:
            dc[3] -= dt
        self.decals = [dc for dc in self.decals if dc[3] > 0]
        for r in self.rings:
            r[2] += dt
        self.rings = [r for r in self.rings if r[2] < r[3]]
        for bm in self.beams:
            bm[4] -= dt
        self.beams = [bm for bm in self.beams if bm[4] > 0]
        if self.phase == "fight" or (self.phase != "shop" and self.enemies):
            self.nav_maintain(dt)
            self.update_attack_tokens()
            self.process_paths()
            self.build_separation_hash()
            self.recover_enemies()
            if self.boss_intro_t > 0.0:
                self.boss_intro_t = max(0.0, self.boss_intro_t - dt)
                if p.alive:
                    p.inv = max(p.inv, 0.1)
                for e in self.enemies:
                    if not e.dead and e.kind == "architect":
                        e.update(dt, self)
            else:
                for e in self.enemies:
                    if not e.dead:
                        e.update(dt, self)
                        if self.solid_at(e.x, e.y, e.r * 0.5):
                            e.x, e.y = self.nearest_free(e.x, e.y, e.r * 0.5)
            # spatial-hash separation (64 px buckets, replaces the O(n^2) loop)
            for a in self.enemies:
                if a.dead or a.kind == "echo":
                    continue
                cx_, cy_ = int(a.x // 64), int(a.y // 64)
                for bc in (cx_ - 1, cx_, cx_ + 1):
                    for br in (cy_ - 1, cy_, cy_ + 1):
                        bucket = self.sep_hash.get((bc, br))
                        if not bucket:
                            continue
                        for b in bucket:
                            if b is a or b.dead or b.kind == "echo":
                                continue
                            dx, dy = b.x - a.x, b.y - a.y
                            mr = (a.r + b.r) * 0.95
                            soft = (a.r + b.r) * 1.45
                            d2 = dx * dx + dy * dy
                            if d2 < soft * soft and d2 > 0.01:
                                d = math.sqrt(d2)
                                hard = d2 < mr * mr
                                push = (soft - d) * (0.5 if hard else 0.16)
                                ux, uy = dx / d, dy / d
                                ax, ay = clamp_arena(a.x - ux * push, a.y - uy * push, a.r * 0.5)
                                bx, by = clamp_arena(b.x + ux * push, b.y + uy * push, b.r * 0.5)
                                if self.solid_at(ax, ay, a.r * 0.5):
                                    ax, ay = self.safe_spawn(ax, ay, a.r * 0.5)
                                if self.solid_at(bx, by, b.r * 0.5):
                                    bx, by = self.safe_spawn(bx, by, b.r * 0.5)
                                a.x, a.y, b.x, b.y = ax, ay, bx, by
            if getattr(self, "monster_viewer", False) and p.alive:
                p.inv = max(p.inv, 0.12)
            if p.alive and self.dynamic_hazards:
                self.dyn_hazard_tick -= dt
                if self.dyn_hazard_tick <= 0 and not p.invincible:
                    for dz in self.dynamic_hazards:
                        if dz[3] > 0 or dz[4] <= 0:
                            continue
                        if (p.x - dz[0]) ** 2 + (p.y - dz[1]) ** 2 < (dz[2] + 4) ** 2:
                            self.hit_player(dz[5], dz[0], dz[1])
                            self.dyn_hazard_tick = 0.55
                            break
            if p.alive:
                for e in self.enemies:
                    if e.dead or e.d["damage"] <= 0:
                        continue
                    if math.hypot(e.x - p.x, e.y - p.y) < e.r * 0.8 + p.R:
                        if not p.invincible:
                            self.hit_player(e.d["damage"], e.x, e.y)
                            if e.elite == "vampiric":
                                e.hp = min(e.maxhp, e.hp + 5.0)
                                self.burst(e.x,e.y,e.hh,e.elite_color,3,80,2,200,True,0.2)
                            e.kx -= (p.x - e.x) * 4
                            e.ky -= (p.y - e.y) * 4
            self.enemies = [e for e in self.enemies if not e.dead]
        for pk in self.pickups:
            pk.update(dt, self)
        self.pickups = [pk for pk in self.pickups if not pk.dead]

    def update_aim(self, dt, mouse):
        p = self.player
        target_aim = math.atan2(mouse[1] - (p.y - SHOULDER_DY), mouse[0] - p.x)
        assist=self.settings["aim_assist"]
        if assist and self.enemies:
            strength=(0.0,0.10,0.20,0.32)[assist]
            best=min(self.enemies,key=lambda e:math.hypot(e.x-p.x,e.y-p.y))
            dist=math.hypot(best.x-p.x,best.y-p.y)
            enemy_aim=math.atan2(best.y-best.hh-(p.y-SHOULDER_DY),best.x-p.x)
            if dist<620:
                diff=angle_diff(target_aim,enemy_aim)
                if abs(diff)<.24:
                    target_aim += diff*strength
        p.aim = smooth_angle(p.aim, target_aim, dt, self.settings["aim_smoothing"])

    def update_player(self, dt, keys, mouse, down):
        p = self.player
        binds=self.settings["keybinds"]
        mx = int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT] or keys[binds["move_right"]])) - int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT] or keys[binds["move_left"]]))
        my = int(bool(keys[pygame.K_s] or keys[pygame.K_DOWN] or keys[binds["move_down"]])) - int(bool(keys[pygame.K_w] or keys[pygame.K_UP] or keys[binds["move_up"]]))
        self.move = (mx, my)
        p.moving = bool(mx or my) or p.dash_t > 0
        if mx or my:
            if self.stuck_origin is None:
                self.stuck_origin = (p.x, p.y)
                self.stuck_t = 0.0
            elif math.hypot(p.x - self.stuck_origin[0], p.y - self.stuck_origin[1]) >= 3.0:
                self.stuck_origin = (p.x, p.y)
                self.stuck_t = 0.0
            else:
                self.stuck_t += dt
                if self.stuck_t >= 1.5:
                    old_pos = (p.x, p.y)
                    p.x, p.y = self.nearest_free(p.x, p.y, p.R, exclude_current=True)
                    p.inv = max(p.inv, 0.35)
                    self.stuck_rescues += 1
                    if self.debug:
                        self.debug_note = "stuck rescue %.0f,%.0f" % old_pos
                    self.stuck_t = 0.0
                    self.stuck_origin = (p.x, p.y)
        else:
            self.stuck_t = 0.0
            self.stuck_origin = None
        if p.dash_t > 0:
            p.dash_t -= dt
            vx, vy = p.dvx * DASH_SPEED, p.dvy * DASH_SPEED
            if PASSIVES_ENABLED and p.phase_dash > 0:
                for e in self.enemies:
                    if e.dead or id(e) in p.dash_hit:
                        continue
                    if math.hypot(e.x - p.x, e.y - p.y) < e.r + p.R + 8:
                        p.dash_hit.add(id(e))
                        dx, dy = e.x - p.x, e.y - p.y
                        den = math.hypot(dx, dy) or 1
                        self.hit_enemy(e, 14 * p.phase_dash, dx / den, dy / den)
                        self.burst(e.x, e.y, 12, (90, 205, 255), 6, 160, 2, 320, True, 0.3)
            p.mvx, p.mvy = p.dvx * PLAYER_SPEED, p.dvy * PLAYER_SPEED  # carry run speed out of the dash
            p.trail_t -= dt
            if p.trail_t <= 0:
                p.trail.append([p.x, p.y, 0.35, p.frame_index(), 0 if math.cos(p.aim) >= 0 else 1])
                p.trail_t = 0.035
        else:
            d = math.hypot(mx, my) or 1
            tvx, tvy = mx / d * PLAYER_SPEED, my / d * PLAYER_SPEED
            rate = PLAYER_SPEED / 0.07 if (mx or my) else PLAYER_SPEED / 0.05
            if p.mvx * tvx + p.mvy * tvy < 0:
                rate *= 1.8  # reversing direction snaps instead of floating
            ddx, ddy = tvx - p.mvx, tvy - p.mvy
            dd = math.hypot(ddx, ddy)
            step = rate * dt
            if dd <= step:
                p.mvx, p.mvy = tvx, tvy
            else:
                p.mvx += ddx / dd * step
                p.mvy += ddy / dd * step
            vx, vy = p.mvx, p.mvy
        vx += p.kx
        vy += p.ky
        k = max(0.0, 1 - 10 * dt)
        p.kx *= k
        p.ky *= k
        nx, ny = clamp_arena(p.x + vx * dt, p.y + vy * dt, p.R)
        old_x, old_y = p.x, p.y
        p.x, p.y = self.move_solid(p.x, p.y, nx, ny, p.R)
        real = math.hypot(p.x - old_x, p.y - old_y) / max(dt, 1e-4)
        p.speed_now = lerp(p.speed_now, min(real, PLAYER_SPEED * 1.2), clamp(dt * 18.0, 0.0, 1.0))
        p.walk_phase += dt * (p.speed_now / PLAYER_SPEED) * 8.0
        for tr in p.trail:
            tr[2] -= dt
        p.trail = [tr for tr in p.trail if tr[2] > 0]
        p.dash_inv = max(0.0, p.dash_inv - dt)
        if p.dash_charges<p.dash_max_charges:
            p.dash_reload-=dt
            if p.dash_reload<=0:
                p.dash_charges+=1
                p.dash_reload=DASH_CD if p.dash_charges<p.dash_max_charges else 0.0
        else:
            p.dash_reload=0.0
        p.dash_cd=max(0.0,p.dash_reload)
        p.inv = max(0.0, p.inv - dt)
        p.flash = max(0.0, p.flash - dt)
        p.muzzle = max(0.0, p.muzzle - dt)
        p.magnet_t = max(0.0, p.magnet_t - dt)
        p.overcharge_t = max(0.0, p.overcharge_t - dt)
        p.cool = max(0.0, p.cool - dt)
        p.anim += dt * 1.0
        self.update_aim(dt, mouse)
        if p.weapon=="railgun" and self.phase!="shop":
            if down:
                p.rail_charging=True
                p.rail_charge=min(1.35,p.rail_charge+dt)
            elif p.rail_charging and p.cool<=0:
                self.fire()
        elif down and p.cool <= 0 and self.phase != "shop":
            p.rail_charging=False;p.rail_charge=0.0
            self.fire()
        # what THE ECHO will replay later
        self.history.append((p.x, p.y, p.aim, p.muzzle > 0, p.dash_t > 0))
        if len(self.history) > FPS * 12:
            del self.history[:len(self.history) - FPS * 12]
        if ECHO_ABILITY_ENABLED:
            self.echo_records.append((self.t, p.x, p.y, p.aim, None))
            cutoff = self.t - (ECHO_ABILITY_WINDOW + 0.5)
            while self.echo_records and self.echo_records[0][0] < cutoff:
                del self.echo_records[0]
            self.echo_cd = max(0.0, self.echo_cd - dt)
            g = self.echo_ghost
            if g is not None and g.get("pb") is not None:
                for rec in g["pb"].step(dt):
                    _, rx, ry, ra, rw = rec
                    g["pos"] = (rx, ry)
                    g["aim"] = ra
                    if rw is not None:
                        self.ghost_fire(g, rw)
                g["taunt_tick"] = g.get("taunt_tick", 0.0) - dt
                if g["taunt_tick"] <= 0.0:
                    g["taunt_tick"] = 0.5
                    self.echo_taunt(g)
                if g["pb"].done:
                    self.echo_ghost = None

    # ---- wave flow / shop
    def _telemetry(self, event, cause):
        """Step 5 tuning log: time per wave, damage taken, death cause (stdout, guarded)."""
        try:
            wtime = self.t - self.wave_t0
            row = (self.wave, event, round(wtime, 1), round(self.wave_dmg, 1), cause)
            self.wave_log.append(row)
            print("[LE-TUNE] wave=%d %s time=%.1fs dmg_taken=%.1f %s" % row, flush=True)
            self.wave_t0 = self.t
            self.wave_dmg = 0.0
        except Exception:
            pass

    def on_wave_clear(self):
        bonus = 100 * self.wave
        self.score += bonus
        self.bonus_text = "WAVE %d CLEARED   +%d" % (self.wave, bonus)
        self.edge_flash_c, self.edge_flash_t = (80, 255, 200), 0.32
        self.phase, self.phase_t = "clear", 3.0
        self.director.end_wave()
        self.eshots.clear()
        self.mines.clear()
        self._telemetry("cleared", "")
        self.sounds.play("wave_clear")
        self.burst(self.player.x, self.player.y, 20, GOLD, 30, 260, 3, 300, True, 0.7)

    def open_shop(self):
        self.phase = "shop"
        self.shop_t = SHOP_TIME
        pool = [c for c in CARDS if self.card_available(c)]
        weap = [c for c in pool if c.get("weapon")]
        rest = [c for c in pool if not c.get("weapon")]
        pick = []
        if weap and self.wave >= 2 and random.random() < 0.7:
            pick.append(random.choice(weap))
        pick += random.sample(rest, 3 - len(pick))
        random.shuffle(pick)
        self.cards = pick
        self.pickups = []
        self.bullets = []
        self.eshots = []
        self.mines = []
        self.beams = []
        self.shop_msg = ""

    def try_cast_echo(self):
        """S4 Echo ability: replay the last 4 s of the player's movement, aim and
        shots as a ghost at 50% damage. 12 s cooldown, keybind 'echo'."""
        if not ECHO_ABILITY_ENABLED:
            return False
        if (self.echo_cd > 0.0 or self.echo_ghost is not None or self.state != PLAY
                or self.phase != "fight" or not self.player.alive or self.paused):
            return False
        frames = [r for r in self.echo_records if r[0] >= self.t - ECHO_ABILITY_WINDOW]
        if len(frames) < 8:
            self.add_text(self.player.x, self.player.y - 70, "NO MEMORY", UI["secondary"], 18)
            return False
        gx, gy = self.nearest_free(frames[0][1], frames[0][2], 14.0)
        self.echo_ghost = {"pb": Playback(frames), "pos": (gx, gy), "aim": frames[0][3],
                           "taunt_tick": 0.0}
        self.echo_cd = ECHO_ABILITY_CD
        self.sounds.play("ui_click")
        return True

    def ghost_fire(self, g, weapon):
        w = WEAPONS.get(weapon)
        if w is None or w["speed"] <= 0.0 or len(self.bullets) >= MAX_BULLETS:
            return  # hitscan weapons (beam/arc/railgun) are not replayed as ghost shots
        gx, gy = g["pos"]
        ux, uy = math.cos(g["aim"]), math.sin(g["aim"])
        mx, my = gx + ux * 20.0, gy + uy * 20.0
        if self.raycast(gx, gy, mx, my, 3.0, "shot") is not None:
            return  # wall hugged at record time: no shot through the wall now
        pale = mix(w["color"], (150, 210, 255), 0.45)
        self.bullets.append(Bullet(mx, my, ux * w["speed"], uy * w["speed"],
                                   w["life"] * 0.8, w["damage"] * ECHO_GHOST_DMG * (1.0 + 0.5 * getattr(self.player, "echo_resonance", 0)), pale, 0))
        self.burst(mx, my, BULLET_Z, pale, 3, 140, 2, 220, True, 0.18)

    def echo_taunt(self, g):
        """The ghost pulls enemies that have lost the player: their last-known
        position becomes the ghost's position. Bosses and Echo enemies ignore it."""
        gx, gy = g["pos"]
        gx, gy = self.nearest_free(gx, gy, 14.0)
        g["pos"] = (gx, gy)
        cand = [e for e in self.enemies if not e.dead and e.kind not in ("echo", "architect")]
        cand.sort(key=lambda e: (e.x - gx) ** 2 + (e.y - gy) ** 2)
        for e in cand[:4]:
            if math.hypot(e.x - gx, e.y - gy) < 420.0 and not getattr(e, "seen", False):
                e.mem_x, e.mem_y, e.mem_t = gx, gy, max(e.mem_t, 1.5)

    def shop_card_rect(self, i):
        """One rectangle source for drawing AND clicking a shop card (S2)."""
        cw, gap = sx(300), sx(24)
        total = 3 * cw + 2 * gap
        x0 = W // 2 - total // 2
        return pygame.Rect(x0 + i * (cw + gap), sy(170), cw, sy(330))

    def shop_pick(self, i):
        if self.phase != "shop" or i >= len(self.cards):
            return
        card = self.cards[i]
        name, desc, price = self.card_info(card)
        p = self.player
        if p.coins < price:
            self.shop_msg, self.shop_msg_t = "NOT ENOUGH COINS", 1.0
            return
        p.coins -= price
        self.sounds.play("ui_click")
        if card.get("weapon"):
            wid = card["weapon"]
            p.weapons[wid] = min(WEAPON_MAX_LEVEL, p.weapons.get(wid, 0) + 1)
            p.weapon = wid
        else:
            CARD_EFFECTS[card["id"]](p)
        self.bought[card["id"]] += 1
        self.burst(p.x, p.y, 20, card["color"], 30, 240, 3, 300, True, 0.7)
        self.next_wave()

    def next_wave(self):
        self.wave += 1
        self.phase, self.phase_t = "intro", 1.8
        self.build_wave()

    def _update_adaptive_quality(self, dt):
        """Reduce cosmetic particle density under sustained load; recover gradually."""
        sample = clamp(float(dt), 0.0, 0.05)
        if sample <= 0.0:
            return
        self._frame_dt_ema = lerp(getattr(self, "_frame_dt_ema", 1.0 / FPS), sample,
                                  clamp(sample * 3.0, 0.04, 0.16))
        current_quality = clamp(float(getattr(self, "fx_quality", 1.0)), 0.55, 1.0)
        if self._frame_dt_ema >= 0.034:
            target = 0.55
        elif self._frame_dt_ema >= 0.028:
            target = 0.65
        elif self._frame_dt_ema >= 0.024:
            target = 0.76
        elif self._frame_dt_ema >= 0.020:
            target = 0.88
        elif self._frame_dt_ema <= 0.0175:
            target = 1.0
        else:
            target = current_quality  # hysteresis prevents quality flicker near thresholds
        self.fx_quality = clamp(lerp(current_quality, target, clamp(sample * 4.0, 0.04, 0.20)), 0.55, 1.0)

    def update(self, dt):
        self._update_adaptive_quality(dt)
        if self.slowmo_t > 0.0:
            self.slowmo_t = max(0.0, self.slowmo_t - dt)
            dt *= 0.35
        self.t += dt
        self.configure_relative_mouse()
        self.net.update(dt)
        if self.hitstop_frames>0:
            self.hitstop_frames-=1
            return
        if self.state==PLAY and not self.paused and self.phase!="shop":
            layer="boss" if self.boss_wave else "fight" if self.phase in ("fight","intro") else "calm"
        else:
            layer="calm"
        self.sounds.update_music(layer)
        if self.state == PLAY and not self.paused:
            self.run_time += dt
        hp_ratio = clamp(self.player.hp / max(1, self.player.max_hp), 0.0, 1.0)
        self.hud_hp = lerp(self.hud_hp, hp_ratio, clamp(dt * 9.0, 0.0, 1.0))
        self.hud_hp_trail = lerp(self.hud_hp_trail, hp_ratio, clamp(dt * 1.8, 0.0, 1.0))
        self.edge_flash_t = max(0.0, self.edge_flash_t - dt)
        self.boss_banner_t = max(0.0, self.boss_banner_t - dt)
        self.white_flash_t = max(0.0, self.white_flash_t - dt)
        self.dyn_hazard_tick = max(0.0, self.dyn_hazard_tick - dt)
        self.arena_intro_t = max(0.0, self.arena_intro_t - dt)
        self.hazard_tick = max(0.0, self.hazard_tick - dt)
        for barrier in list(self.boss_barriers):
            barrier[1] -= dt
            if barrier[1] <= 0:
                if barrier[0] in self.obstacles: self.obstacles.remove(barrier[0])
                self.boss_barriers.remove(barrier)
                self.nav_dirty = True
        for pt in self.particles:
            pt.update(dt)
        self.particles = [pt for pt in self.particles if pt.life > 0]
        for tx in self.texts:
            tx[1] -= 34 * dt
            tx[4] -= dt
        self.texts = [tx for tx in self.texts if tx[4] > 0]
        self.shake = max(0.0, self.shake - 38 * dt)
        self.hurt_t = max(0.0, self.hurt_t - dt)
        if self.state == TITLE:
            self.title_update(dt)
            return
        if self.paused:
            return
        if self.state == DEAD:
            self.dead_t += dt
            self.update_world(dt, active=False)
            return
        if self.phase == "intro":
            self.phase_t -= dt
            self.update_world(dt)
            if self.phase_t <= 0:
                self.phase = "fight"
        elif self.phase == "fight":
            self.update_spawning(dt)
            self.update_world(dt)
            if self.player.alive:
                self.director.sample(dt, self.player, self.enemies)
            if not self.spawn_queue and not self.markers and not self.enemies:
                self.on_wave_clear()
        elif self.phase == "clear":
            self.phase_t -= dt
            self.update_world(dt)
            if self.phase_t <= 0:
                self.open_shop()
        elif self.phase == "shop":
            self.shop_t -= dt
            self.shop_msg_t = max(0.0, self.shop_msg_t - dt)
            if self.shop_t <= 0:
                self.next_wave()

    def title_update(self, dt):
        p = self.player
        keys, mouse, down = self.poll()
        p.x, p.y = W // 2, 400
        target_aim = math.atan2(mouse[1] - (p.y - SHOULDER_DY), mouse[0] - p.x)
        p.aim = smooth_angle(p.aim, target_aim, dt, self.settings["aim_smoothing"])

    # ---- drawing
    def draw_world(self, cv):
        t = self.t
        for dc in self.decals:
            k = clamp(dc[3] / 3.5, 0.0, 1.0)
            r = max(2, int(dc[2] * (0.55 + 0.45 * k)))
            pygame.draw.circle(cv, mix(self.arena_theme, dc[4], 0.85), (int(dc[0]), int(dc[1])), r)
            pygame.draw.circle(cv, dc[4], (int(dc[0]), int(dc[1])), max(1, r // 2))
        pulse = 0.5 + 0.5 * math.sin(t * 2)
        rim = mix(self.arena_theme, MAGENTA, pulse * 0.28)
        wl, wr = AX0 + INSET, AX1 - INSET
        pts = [(wl, AY0), (wr, AY0), (AX1, AY1), (AX0, AY1)]
        pygame.draw.polygon(cv, shade(rim, 0.45), pts, 6)
        pygame.draw.polygon(cv, rim, pts, 2)
        theme = self.arena_theme
        for i in range(1, 8):
            yy = AY0 + i * (AY1 - AY0) / 8
            glint = 0.10 + 0.12 * (0.5 + 0.5 * math.sin(t * 2.1 + i * 0.7))
            xl, xr = arena_x(yy)
            pygame.draw.line(cv, shade(theme, glint), (xl, int(yy)), (xr, int(yy)), 1)
        for ob in self.obstacles:
            if ob[0] != "hazard":
                continue
            _, ox, oy, a, b = ob
            pulse = 0.20 + 0.20 * (0.5 + 0.5 * math.sin(t * 5 + ox * 0.01))
            pygame.draw.rect(cv, shade((255, 65, 75), pulse), (ox, oy, a, b), border_radius=5)
            pygame.draw.rect(cv, shade((255, 125, 100), 0.45 + pulse), (ox, oy, a, b), 2, border_radius=5)
            stripe = (115, 50, 42) if self.arena_index != 3 else (60, 105, 115)
            for yy in range(int(oy + 9), int(oy + b - 3), 14):
                pygame.draw.line(cv, stripe, (ox + 5, yy), (ox + a - 5, yy), 2)
            draw_pool(cv, ox + a / 2, oy + b / 2, shade((255, 65, 75), .22), int(a * .8) + 14, int(b * .6) + 12)
        for dz in self.dynamic_hazards:
            if dz[3] > 0:
                k = 1.0 - dz[3] / max(0.01, dz[6])
                pulse = 0.5 + 0.5 * math.sin(t * 10)
                pygame.draw.circle(cv, mix((70, 20, 90), (230, 80, 220), 0.4 + 0.4 * pulse),
                                   (int(dz[0]), int(dz[1])), int(dz[2]), 3)
                pygame.draw.circle(cv, (120, 30, 110), (int(dz[0]), int(dz[1])),
                                   int(dz[2] * min(1.0, k + 0.12)))
            else:
                pulse = 0.5 + 0.5 * math.sin(t * 8)
                pygame.draw.circle(cv, shade((255, 65, 75), 0.5 + 0.3 * pulse),
                                   (int(dz[0]), int(dz[1])), int(dz[2]))
                pygame.draw.circle(cv, (255, 140, 120), (int(dz[0]), int(dz[1])), int(dz[2]), 2)
                draw_pool(cv, dz[0], dz[1], shade((255, 65, 75), .22), int(dz[2] * 1.4), int(dz[2] * 0.8))
        # Cheap cached area light over the player; impact/bullet lights remain above it.
        draw_pool(cv, self.player.x, self.player.y, shade(theme, .30), 110, 46)
        draw_glow(cv, self.player.x, self.player.y - 20, shade(theme, .24), 104)
        for bl in self.bullets[:24]:
            draw_pool(cv, bl.x, bl.y, shade(bl.color, .30), 36, 15)
        for m in self.markers:
            total = 1.4 if "echo" in m[2] else 0.8
            k = 1 - m[3] / total
            r = int((46 if "echo" in m[2] else 30) - 14 * k)
            pygame.draw.ellipse(cv, mix((90, 10, 40), (255, 60, 90), k), (m[0] - r, m[1] - r * 0.45, r * 2, r * 0.9), 2)
            draw_glow(cv, m[0], m[1], (160, 20, 60), 26)
        for e in self.enemies:
            if e.kind == "sniper" and e.state == "aim":
                reach=self.beam_reach(e.x,e.y,e.cx,950)
                endx=e.x+math.cos(e.cx)*reach; endy=e.y-e.hh+math.sin(e.cx)*reach
                pulse=0.45+0.45*math.sin(self.t*18)
                pygame.draw.line(cv,shade((255,70,90),pulse),(e.x,e.y-e.hh),(endx,endy),2)
            if e.kind == "bomber" and e.state == "wind":
                urgency = clamp(1.0 - e.st / 0.65, 0.0, 1.0)
                pulse = 0.55 + 0.45 * math.sin(self.t * (12 + urgency * 12))
                rr = int(88 + pulse * 8)
                warning = mix((110, 48, 20), (255, 190, 55), pulse)
                pygame.draw.circle(cv, warning, (int(e.x), int(e.y)), rr, 3 if urgency < 0.7 else 5)
                draw_glow(cv, e.x, e.y, (255, 90, 30), int(18 + pulse * 10))
        for r in self.rings:
            k = r[2] / r[3]
            rad = int(r[4] * (0.25 + 0.75 * k))
            col = shade(r[5], 1 - k)
            pygame.draw.circle(cv, col, (int(r[0]), int(r[1])), rad, 3)
            draw_glow(cv, r[0], r[1], shade(r[5], 0.6 * (1 - k)), max(10, rad))
        items = [(o.y, 1, o) for o in (list(self.pickups) + self.bullets + self.eshots + self.mines + self.enemies)]
        if self.player.alive or self.state == TITLE:
            items.append((self.player.y, 1, self.player))
        for ob in self.obstacles:
            if ob[0] == "pillar":
                depth = ob[2] + int(ob[3] * .5)
            elif ob[0] == "hazard":
                continue
            else:
                depth = ob[2] + ob[4]
            items.append((depth, 0, ob))
        items.sort(key=lambda entry: (entry[0], entry[1]))
        for _, item_type, obj in items:
            if item_type:
                obj.draw(cv, t)
            else:
                surf = self.block_surfaces.get(obj)
                if surf:
                    cv.blit(surf, block_blit_pos(obj, surf))
                    if obj[0] == "destructible":
                        info = self.destructibles.get(obj)
                        if info and info["hp"] < (12.0 if obj[3] <= BARREL_MAX_W else 30.0):
                            bx, by = block_blit_pos(obj, surf)
                            fx0, fy0 = bx + 6, by + surf.get_height() - 14
                            pygame.draw.line(cv, (25, 18, 12), (fx0, fy0), (fx0 + obj[3] * 0.4, fy0 - 14), 1)
                            pygame.draw.line(cv, (25, 18, 12), (fx0 + obj[3] * 0.6, fy0), (fx0 + obj[3] * 0.3, fy0 - 20), 1)
        pl = self.player
        if (self.settings.get("laser_sight", True) and self.state == PLAY and pl.alive and not self.paused
                and self.phase != "shop"):
            gx, gy, sx, sy, ux, uy, wall_reach = self.aim_ray()
            cursor_d = math.hypot(self.mouse_pos[0] - sx, self.mouse_pos[1] - sy)
            reach = min(wall_reach, max(cursor_d, 10.0))
            lc = WEAPONS[pl.weapon]["color"]
            segs = 9
            for i in range(segs):
                a0, a1 = reach * i / segs, reach * (i + 1) / segs
                k = (1.0 - i / segs) ** 1.6 * 0.55
                if k > 0.03:
                    pygame.draw.line(cv, shade(lc, k), (sx + ux * a0, sy + uy * a0), (sx + ux * a1, sy + uy * a1), 1)
            if reach >= wall_reach - 1:
                draw_glow(cv, sx + ux * reach, sy + uy * reach, shade(lc, .5), 7)
        if ECHO_ABILITY_ENABLED and self.echo_ghost is not None:
            gx, gy = self.echo_ghost["pos"]
            pulse = 0.5 + 0.5 * math.sin(self.t * 8.0)
            gcol = mix((120, 200, 255), UI["cyan"], 0.25 + 0.25 * pulse)
            pygame.draw.circle(cv, gcol, (int(gx), int(gy - 14)), 13, 2)
            pygame.draw.circle(cv, gcol, (int(gx), int(gy - 14)), 5)
            ga = self.echo_ghost.get("aim", 0.0)
            pygame.draw.line(cv, shade(gcol, 0.6), (int(gx), int(gy - 14)),
                             (int(gx + math.cos(ga) * 30), int(gy - 14 + math.sin(ga) * 30)), 2)
        for bx0, by0, bx1, by1, life, col in self.beams:
            k = clamp(life / 0.1, 0, 1)
            pygame.draw.line(cv, shade(col, 0.5 * k), (bx0, by0), (bx1, by1), 11)
            pygame.draw.line(cv, shade(col, k), (bx0, by0), (bx1, by1), 5)
            pygame.draw.line(cv, mix((0, 0, 0), WHITE, k), (bx0, by0), (bx1, by1), 2)
            draw_glow(cv, bx1, by1, shade(col, k), 22)
        for pt in self.particles:
            pt.draw(cv)
        for x, y, s, c, life, size in self.texts:
            draw_text(cv, s, size, c, (x, y), "center")

    def draw_hud(self, scr):
        p = self.player
        if self.state == DEAD:
            return
        hp = self.hud_hp
        trail = max(self.hud_hp_trail, hp)
        # top-left: INTEGRITY panel (green bar, red damage trail, segment ticks)
        bw = sx(330)
        panel = pygame.Rect(sx(18), sy(14), bw + sx(64), sy(52))
        ui_panel(scr, panel)
        draw_text(scr, "INTEGRITY", 14, UI["secondary"], (panel.x + 12, panel.y + 12), "midleft")
        bar = pygame.Rect(panel.x + 12, panel.y + 22, bw, 16)
        pygame.draw.rect(scr, UI["surface"], bar, border_radius=3)
        pygame.draw.rect(scr, UI["danger"], (bar.x, bar.y, int(bar.w * clamp(trail, 0, 1)), bar.h), border_radius=3)
        hpcol = (70, 230, 140) if hp > 0.55 else (UI["amber"] if hp > 0.3 else UI["danger"])
        pygame.draw.rect(scr, hpcol, (bar.x, bar.y, int(bar.w * clamp(hp, 0, 1)), bar.h), border_radius=3)
        for i in range(1, 10):
            tx = bar.x + int(bar.w * i / 10)
            pygame.draw.line(scr, UI["background"], (tx, bar.y), (tx, bar.bottom))
        pygame.draw.rect(scr, (90, 200, 255), bar, 1, border_radius=3)
        draw_text(scr, "%d" % p.hp, 22, UI["text"], (bar.right + 12, bar.centery), "midleft")
        low_pulse = 1 - hp
        if low_pulse > 0.62 and p.alive:
            k = (0.5 + 0.5 * math.sin(self.t * 6)) * (low_pulse - 0.62) / 0.38
            pygame.draw.rect(scr, mix((0, 0, 0), UI["danger"], k * 0.45), (0, 0, W, H), 7)
        if p.shield > 0:
            ui_meter(scr, pygame.Rect(panel.x + 12, panel.y + 42, bw, 6), p.shield / MAX_SHIELD, (120, 200, 255))
            draw_text(scr, "%d" % p.shield, 12, (120, 200, 255), (bar.right + 12, panel.y + 45), "midleft")
        # top-center: wave, live enemy count and a labeled segment progress bar
        alive = sum(1 for e in self.enemies if not e.dead)
        pending = sum(len(m[2]) for m in self.markers) + len(self.spawn_queue)
        draw_text(scr, "WAVE %d" % self.wave, 30, UI["cyan"], (W // 2, sy(14)), "midtop")
        draw_text(scr, "ENEMIES %d" % (alive + pending) if self.phase != "shop" else "SHOP",
                  16, UI["secondary"], (W // 2, sy(48)), "midtop")
        segs, segw = 14, sx(12)
        total_w = segs * (segw + 4) - 4
        prog = clamp(1 - (self.phase_t / 1.8 if self.phase == "intro" else (self.kills / max(1, self.wave_total))), 0, 1)
        for i in range(segs):
            c = UI["cyan"] if (i + 1) / segs <= prog + 1e-9 else UI["raised"]
            pygame.draw.rect(scr, c, (W // 2 - total_w // 2 + i * (segw + 4), sy(70), segw, 6))
        # top-right: score, streak and coins grouped in one panel
        grp = pygame.Rect(W - sx(18) - sx(210), sy(14), sx(210), sy(58))
        ui_panel(scr, grp)
        draw_text(scr, "SCORE %d" % self.score, 18, UI["text"], (grp.x + 12, grp.y + 17), "midleft")
        draw_text(scr, ("STREAK x%.1f" % self.mult) if self.streak > 1 else ("MULT x%.1f" % self.mult),
                  14, GOLD if self.streak > 1 else UI["secondary"], (grp.x + 12, grp.y + 41), "midleft")
        ccx, ccy = grp.right - sx(78), grp.y + sy(29)
        pygame.draw.polygon(scr, GOLD, [(ccx, ccy - 11), (ccx + 9, ccy), (ccx, ccy + 11), (ccx - 9, ccy)])
        pygame.draw.polygon(scr, (255, 240, 170), [(ccx, ccy - 5), (ccx + 4, ccy), (ccx, ccy + 5), (ccx - 4, ccy)])
        draw_text(scr, "%d" % p.coins, 22, GOLD, (grp.right - 14, ccy), "midright")
        # bottom-right: weapon card (name + level, ammo, cooldown ring, numbered slots)
        owned = [w for w in WEAPON_ORDER if w in p.weapons]
        cw_, ch_ = sx(330), sy(66)
        card = pygame.Rect(W - sx(18) - cw_, H - sy(14) - ch_, cw_, ch_)
        ui_panel(scr, card, raised=True, selected=True)
        lvl = p.weapons[p.weapon]
        name = "%s MK%d" % (WEAPONS[p.weapon]["name"].upper(), lvl)
        nsize = 22
        while nsize > 13 and get_font(nsize).size(name)[0] > cw_ - sx(150):
            nsize -= 1
        draw_text(scr, name, nsize, UI["text"], (card.x + 14, card.y + 18), "midleft")
        draw_text(scr, "AMMO INF", 14, UI["secondary"], (card.right - sx(64), card.y + 14), "midright")
        ring_r = pygame.Rect(card.right - sx(52), card.y + sy(8), sx(36), sy(36))
        cool = clamp(1 - p.cool / max(0.001, WEAPONS[p.weapon]["cooldown"]), 0, 1)
        pygame.draw.circle(scr, UI["raised"], ring_r.center, ring_r.w // 2, 3)
        if cool > 0.02:
            pygame.draw.arc(scr, WEAPONS[p.weapon]["color"], ring_r.inflate(-3, -3),
                            math.pi / 2, math.pi / 2 + cool * 2 * math.pi, 3)
        slot_w = min(sx(74), (cw_ - sx(24)) / max(1, len(owned)))
        for i, wid in enumerate(owned):
            sel = p.weapon == wid
            r = pygame.Rect(card.x + 12 + i * slot_w, card.y + ch_ - sy(26), slot_w - 6, sy(20))
            pygame.draw.rect(scr, UI["raised"] if sel else UI["surface"], r, border_radius=4)
            pygame.draw.rect(scr, WEAPONS[wid]["color"] if sel else UI["border"], r, 1, border_radius=4)
            draw_text(scr, "%d %s" % (i + 1, WEAPONS[wid]["name"][:4].upper()), 13,
                      UI["text"] if sel else UI["secondary"], (r.centerx, r.centery), "center")
        # bottom-left: dash (with its key) and rail charge (hold LMB)
        drect = pygame.Rect(sx(18), H - sy(14) - sy(44), sx(150), sy(44))
        ui_panel(scr, drect)
        draw_text(scr, "DASH", 14, UI["secondary"], (drect.x + 10, drect.y + 13), "midleft")
        dkey = KEY_LABELS.get(self.settings.get("dash", pygame.K_SPACE), "SPACE")
        draw_text(scr, dkey, 13, UI["secondary"], (drect.right - 10, drect.y + 13), "midright")
        for i in range(max(1, p.dash_max_charges)):
            frac = 1.0 if i < p.dash_charges else (
                clamp(1 - p.dash_reload / DASH_CD, 0, 1) if i == p.dash_charges else 0.0)
            pw = 26
            px0 = drect.x + 10 + i * (pw + 6)
            pygame.draw.rect(scr, UI["raised"], (px0, drect.y + 26, pw, 9), border_radius=4)
            if frac > 0:
                pygame.draw.rect(scr, (80, 230, 255), (px0, drect.y + 26, int(pw * frac), 9), border_radius=4)
        rrect = pygame.Rect(drect.right + sx(12), drect.y, sx(170), sy(44))
        ui_panel(scr, rrect)
        draw_text(scr, "RAIL", 14, UI["secondary"], (rrect.x + 10, rrect.y + 13), "midleft")
        draw_text(scr, "HOLD LMB", 13, UI["secondary"], (rrect.right - 10, rrect.y + 13), "midright")
        rfrac = clamp(p.rail_charge / 1.35, 0, 1)
        pygame.draw.rect(scr, UI["raised"], (rrect.x + 10, rrect.y + 26, rrect.w - 20, 9), border_radius=4)
        if rfrac > 0:
            pygame.draw.rect(scr, (255, 160, 80), (rrect.x + 10, rrect.y + 26, int((rrect.w - 20) * rfrac), 9), border_radius=4)
        if ECHO_ABILITY_ENABLED:
            erect = pygame.Rect(rrect.right + sx(12), drect.y, sx(150), sy(44))
            ui_panel(scr, erect)
            ekey = KEY_LABELS.get(self.settings["keybinds"].get("echo", pygame.K_e), "E")
            draw_text(scr, "ECHO", 14, UI["secondary"], (erect.x + 10, erect.y + 13), "midleft")
            draw_text(scr, ekey, 13, UI["secondary"], (erect.right - 10, erect.y + 13), "midright")
            efrac = 1.0 - clamp(self.echo_cd / ECHO_ABILITY_CD, 0, 1)
            pygame.draw.rect(scr, UI["raised"], (erect.x + 10, erect.y + 26, erect.w - 20, 9), border_radius=4)
            ecol = UI["cyan"] if self.echo_ghost is not None else ((120, 200, 255) if efrac >= 1 else UI["border"])
            if efrac > 0:
                pygame.draw.rect(scr, ecol, (erect.x + 10, erect.y + 26, int((erect.w - 20) * efrac), 9), border_radius=4)
            if self.echo_ghost is not None:
                draw_text(scr, "ACTIVE", 13, UI["cyan"], (erect.centerx, erect.y + sy(39)), "center")
        if PASSIVES_ENABLED:
            badges = [("RS", p.echo_resonance, (150, 100, 255)), ("PD", p.phase_dash, (90, 205, 255)),
                      ("MM", p.momentum, (255, 200, 60)), ("SW", p.second_wind, (90, 220, 140))]
            bx = drect.x
            for label, stacks, col in badges:
                if stacks <= 0:
                    continue
                brect = pygame.Rect(bx, drect.y - sy(24), sx(44), sy(20))
                pygame.draw.rect(scr, UI["surface"], brect, border_radius=4)
                pygame.draw.rect(scr, col, brect, 1, border_radius=4)
                draw_text(scr, "%s%d" % (label, stacks), 12, col, (brect.centerx, brect.centery), "center")
                bx = brect.right + sx(6)
        if self.bonus_text:
            draw_text(scr, self.bonus_text, 30, GOLD, (W // 2, sy(96)), "center")
        b = self.boss_ref
        if b is not None and not b.dead and b.hp > 0 and self.state == PLAY:
            frac = clamp(b.hp / b.maxhp, 0.0, 1.0)
            bw3 = sx(430)
            bar = pygame.Rect(W // 2 - bw3 // 2, sy(68), bw3, sy(18))
            ui_panel(scr, bar)
            pygame.draw.rect(scr, UI["surface"], (bar.x + 2, bar.y + 2, bw3 - 4, 14), border_radius=7)
            bcol = (255, 170, 60) if b.boss_phase == 1 else ((255, 120, 40) if b.boss_phase == 2 else (255, 60, 60))
            pygame.draw.rect(scr, bcol, (bar.x + 2, bar.y + 2, int((bw3 - 4) * frac), 14), border_radius=7)
            for mark in (1.0 / 3.0, 2.0 / 3.0):
                mx = bar.x + 2 + int((bw3 - 4) * mark)
                pygame.draw.line(scr, UI["background"], (mx, bar.y + 2), (mx, bar.bottom - 2), 2)
            draw_text(scr, "THE ARCHITECT", 15, UI["text"], (W // 2, bar.y + 9), "center")
            if b.shield_on:
                draw_text(scr, "SHIELDED - DESTROY THE POWER CONDUITS", 14, (140, 200, 255),
                          (W // 2, bar.bottom + 7), "center")
            elif b.bsm == "staggered":
                draw_text(scr, "STAGGERED - BONUS DAMAGE", 14, UI["amber"], (W // 2, bar.bottom + 7), "center")
        if self.phase == "intro":
            k = clamp(self.phase_t / 1.8, 0, 1)
            draw_text(scr, "WAVE %d" % self.wave, 64, mix(CYAN, (0, 0, 0), k), (W // 2, sy(120) + (1 - k) * sy(-18)), "center")
        if self.debug and self.debug_note:
            draw_text(scr, self.debug_note, 15, UI["amber"], (12, H - 50), "topleft")
        if self.boss_intro_t > 0.0:
            k = clamp(self.boss_intro_t / 2.5, 0.0, 1.0)
            bh = int(sy(46) * min(1.0, k * 2.2))
            pygame.draw.rect(scr, (2, 3, 8), (0, 0, W, bh))
            pygame.draw.rect(scr, (2, 3, 8), (0, H - bh, W, bh))
            draw_text(scr, "THE ARCHITECT", 40, mix((0, 0, 0), (255, 170, 60), 1.0 - k * 0.6),
                      (W // 2, H - bh // 2 - 6), "center")

    def draw_banners(self, scr):
        if self.arena_intro_t > 0 and self.state == PLAY:
            k = clamp(self.arena_intro_t / 2.4, 0, 1)
            names = ("SECTOR 01 - CORE", "SECTOR 02 - VENTS", "SECTOR 03 - FORGE", "SECTOR 04 - CRYO",
                     "THE FOUNDRY - ARCHITECT")
            draw_text(scr, names[self.arena_index], 40, mix((0, 0, 0), UI["cyan"], k), (W // 2, sy(200)), "center")
        if self.boss_banner_t > 0.0 and self.boss_intro_t <= 0.0:
            k = clamp(self.boss_banner_t / 2.2, 0.0, 1.0)
            draw_text(scr, self.boss_banner, 32, mix((0, 0, 0), UI["amber"], min(1.0, k * 3.0)),
                      (W // 2, sy(148)), "center")

    def draw_pause(self, scr):
        scr.blit(self.dim, (0, 0))
        draw_text(scr, "PAUSED", 64, UI["text"], (W // 2, sy(120)), "center")
        labels = ("RESUME", "RESTART", "SOUND", "SETTINGS", "QUIT TO TITLE")
        mx, my = self.mouse_pos
        for i, (rect, label) in enumerate(zip(self.pause_rects, labels)):
            hover = rect.collidepoint((mx, my))
            ui_button(scr, rect, label, i == self.pause_selected, primary=(i == 0), size=26,
                      hover=hover, pressed=hover and pygame.mouse.get_pressed()[0])
        draw_text(scr, "P RESUME   •   ARROWS/CLICK SELECT", 16, UI["secondary"], (W // 2, sy(540)), "center")

    def draw_shop(self, scr):
        """Shop to mockup A3: rarity strip, key badge, icon, effect lines,
        price pill with affordability, hover lift + BUY hint (S2 design)."""
        scr.blit(self.dim, (0, 0))
        draw_text(scr, "ARMORY", 44, UI["text"], (W // 2, sy(40)), "center")
        ccx, ccy = W // 2 - sx(34), sy(86)
        pygame.draw.polygon(scr, GOLD, [(ccx, ccy - 10), (ccx + 8, ccy), (ccx, ccy + 10), (ccx - 8, ccy)])
        draw_text(scr, "%d" % self.player.coins, 26, GOLD, (ccx + sx(16), ccy), "midleft")
        draw_text(scr, "AUTO-SKIP %.1fs" % max(0.0, self.shop_t), 16, UI["secondary"], (W // 2, sy(118)), "center")
        mx, my = self.mouse_pos
        for i, card in enumerate(self.cards):
            name, desc, price = self.card_info(card)
            r = self.shop_card_rect(i)
            hover = r.collidepoint((mx, my))
            sel = self.shop_selected == i
            ok = self.player.coins >= price
            active = hover or sel
            if active:
                r = r.move(0, -10)
            pygame.draw.rect(scr, UI["raised"] if active else UI["surface"], r, border_radius=RADIUS)
            pygame.draw.rect(scr, UI["cyan"] if sel else (UI["border"] if ok else (80, 60, 60)),
                             r, 3 if active else 1, border_radius=RADIUS)
            pygame.draw.rect(scr, card["color"], (r.x + 6, r.y + 6, r.w - 12, 6), border_radius=2)
            draw_text(scr, "[%d]" % (i + 1), 18, UI["secondary"], (r.x + 14, r.y + 24), "topleft")
            draw_text(scr, name.upper(), 26, UI["text"], (r.centerx, r.y + sy(52)), "center")
            icx, icy = r.centerx, r.y + sy(96)
            if card.get("weapon"):
                pygame.draw.line(scr, card["color"], (icx - 16, icy + 6), (icx + 16, icy - 6), 4)
                pygame.draw.circle(scr, card["color"], (icx + 20, icy - 8), 4)
            else:
                pygame.draw.polygon(scr, card["color"], [(icx, icy - 12), (icx + 12, icy), (icx, icy + 12), (icx - 12, icy)], 2)
            lines = desc.split("\n")[:3]
            for li, line in enumerate(lines):
                draw_text(scr, line, 17, UI["secondary"], (r.centerx, r.y + sy(140) + li * sy(26)), "center")
            pr = pygame.Rect(r.centerx - sx(80), r.y + sy(258), sx(160), sy(44))
            pygame.draw.rect(scr, (40, 52, 76) if ok else (48, 30, 30), pr, border_radius=pr.h // 2)
            pygame.draw.rect(scr, GOLD if ok else UI["danger"], pr, 2, border_radius=pr.h // 2)
            pygame.draw.polygon(scr, GOLD if ok else UI["danger"],
                                [(pr.x + 16, pr.centery - 7), (pr.x + 25, pr.centery), (pr.x + 16, pr.centery + 7)])
            draw_text(scr, "%d" % price, 24, GOLD if ok else UI["danger"], (pr.centerx + 6, pr.centery), "center")
            if active and ok:
                draw_text(scr, "CLICK OR [%d] TO BUY" % (i + 1), 15, UI["cyan"], (r.centerx, r.y + sy(316)), "center")
            elif active:
                draw_text(scr, "TOO EXPENSIVE", 15, UI["danger"], (r.centerx, r.y + sy(316)), "center")
        bw = sx(500)
        ui_meter(scr, pygame.Rect(W // 2 - bw // 2, sy(546), bw, sy(8)), self.shop_t / SHOP_TIME)
        draw_text(scr, "CLICK A CARD OR PRESS 1 / 2 / 3   •   NO CHOICE SKIPS", 16, UI["secondary"],
                  (W // 2, sy(572)), "center")
        if self.shop_msg_t > 0:
            draw_text(scr, self.shop_msg, 28, UI["danger"], (W // 2, sy(512)), "center")

    def draw_title(self, scr):
        scr.fill(UI["background"])
        t = self.t
        for i in range(9):
            yy = sy(40) + i * sy(58)
            col = shade(UI["cyan"], 0.12 + 0.06 * math.sin(t * 1.7 + i * 0.55))
            pygame.draw.line(scr, col, (sx(30), yy), (W - sx(30), yy), 1)
        for i in range(18):
            px = int((i * sx(61) + t * (18 + i % 4 * 4)) % W)
            py = int(sy(75) + (i * 83) % sy(455) + math.sin(t * 1.5 + i) * sy(7))
            pygame.draw.circle(scr, shade(UI["cyan"], .28), (px, py), 1 + (i % 3 == 0))
        scan_y = int((t * sy(75)) % sy(410)) + sy(60)
        pygame.draw.line(scr, shade(UI["cyan"], .36), (W // 2 - sx(255), scan_y), (W // 2 + sx(255), scan_y), 1)
        draw_text(scr, "LAST ECHO", 120, UI["text"], (W // 2, sy(122)), "center", False)
        draw_text(scr, "SURVIVE THE SIGNAL. ONE LIFE.", 22, UI["secondary"], (W // 2, sy(204)), "center")
        menu_panel = pygame.Rect(W // 2 - sx(220), sy(270), sx(440), sy(242))
        ui_panel(scr, menu_panel, raised=True)
        labels = ("START RUN", "HOW TO PLAY", self.audio_button_label(), "SETTINGS")
        mx, my = self.mouse_pos
        for i, (rect, label) in enumerate(zip(self.title_rects, labels)):
            hover = (not self.show_howto) and rect.collidepoint((mx, my))
            ui_button(scr, rect, label, i == self.title_selected, primary=(i == 0), size=24,
                      hover=hover, pressed=hover and pygame.mouse.get_pressed()[0])
        best = self.board.best()
        badge = pygame.Rect(W // 2 - sx(180), sy(554), sx(360), sy(42))
        ui_panel(scr, badge)
        draw_text(scr, "LOCAL BEST  %d" % best, 23, UI["amber"], badge.center, "center")
        draw_text(scr, self.sounds.status(), 15,
                  UI["danger"] if self.sounds.status() == "AUDIO UNAVAILABLE" else UI["cyan"],
                  (W - 20, 22), "topright")
        draw_text(scr, "WASD MOVE   MOUSE AIM   HOLD CLICK FIRE   SPACE DASH   1–5 / Q WEAPONS", 16,
                  UI["secondary"], (W // 2, sy(615)), "center")
        if self.show_howto:
            panel = pygame.Rect(W // 2 - sx(280), sy(245), sx(560), sy(320))
            ui_panel(scr, panel, selected=True)
            draw_text(scr, "FIELD GUIDE", 40, UI["cyan"], (W // 2, sy(282)), "center")
            lines = ("Move with WASD; stay inside the arena.", "Aim with your mouse and hold left click to fire.",
                     "Space dashes through danger; time the invulnerability.", "Collect coins, then choose one of three upgrades.",
                     "Spitters fire, Bombers warn before they burst; Echo returns every fifth wave.")
            for i, line in enumerate(lines):
                draw_text(scr, line, 20, UI["text"], (W // 2, sy(335) + i * sy(36)), "center")
            draw_text(scr, "CLICK or ESC TO CLOSE", 18, UI["amber"], (W // 2, sy(535)), "center")

    def audio_button_label(self):
        status = self.sounds.status()
        return {"AUDIO READY": "AUDIO: ON", "AUDIO MUTED": "AUDIO: MUTED",
                "CLICK TO ENABLE AUDIO": "CLICK TO ENABLE AUDIO",
                "AUDIO UNAVAILABLE": "AUDIO UNAVAILABLE",
                "AUDIO STARTING": "AUDIO STARTING"}.get(status, status)

    def draw_dead(self, scr):
        scr.blit(self.dim, (0, 0))
        draw_text(scr, "SIGNAL LOST", 72, UI["danger"], (W // 2, sy(45)), "center")
        draw_text(scr, "SCORE %d" % self.score, 52, WHITE, (W // 2, sy(108)), "center")
        draw_text(scr, "WAVE %d   KILLS %d   BEST STREAK %d" % (self.wave, self.kills, self.best_streak), 22,
                  UI["text"], (W // 2, sy(151)), "center")
        draw_text(scr, "TIME %d:%02d     COINS %d" % (int(self.run_time) // 60, int(self.run_time) % 60, self.player.coins),
                  20, UI["secondary"], (W // 2, sy(181)), "center")
        if self.dead_phase == "name":
            draw_text(scr, "ENTER YOUR NAME", 34, UI["cyan"], (W // 2, sy(250)), "center")
            box = pygame.Rect(0, 0, sx(420), sy(62))
            box.center = (W // 2, sy(320))
            ui_panel(scr, box, selected=True)
            cur = "_" if int(self.t * 2) % 2 == 0 else " "
            draw_text(scr, self.name_buf + cur, 44, UI["text"], (box.centerx, box.centery), "center")
            draw_text(scr, "%d / %d" % (len(self.name_buf), NAME_MAX), 16, UI["secondary"], (box.right - 10, box.bottom + 14), "topright")
            draw_text(scr, "ENTER SUBMITS   •   ESC SKIPS", 20, UI["secondary"], (W // 2, sy(420)), "center")
            draw_text(scr, "YOUR NAME IS SAVED FOR NEXT RUN", 16, UI["cyan"], (W // 2, sy(470)), "center")
            return
        ui_panel(scr, pygame.Rect(W // 2 - sx(276), sy(210), sx(552), sy(366)), selected=True)
        st = self.net.state
        if st == "ok":
            title, tc = "GLOBAL TOP 10", UI["cyan"]
        elif st == "submitting":
            title, tc = "SENDING SCORE", UI["secondary"]
        elif st == "busy":
            title, tc = "CONTACTING LEADERBOARD" + "." * (1 + int(self.t * 3) % 3), UI["secondary"]
        elif st == "migration":
            title, tc = "LOCAL TOP 10 - SETUP REQUIRED", UI["amber"]
        elif st == "error":
            title, tc = "OFFLINE - LOCAL TOP 10", UI["amber"]
        else:
            title, tc = "LOCAL TOP 10", CYAN
        draw_text(scr, title, 32, tc, (W // 2, sy(220)), "center")
        rows = self.net.rows if st in ("ok", "error", "local", "migration") else []
        rows = rows[:10] if st == "ok" else best_score_rows(rows, 10)
        mine = False
        for i, (nm, sc, wv) in enumerate(rows):
            is_me = ((st == "ok" and i < len(self.net.online_ids) and self.net.player_id
                      and self.net.online_ids[i] == self.net.player_id)
                     or ((not mine) and nm.casefold() == clean_name(self.last_name).casefold()))
            if is_me:
                mine = True
            col = UI["amber"] if is_me else UI["text"]
            yy = sy(252) + i * sy(25)
            draw_text(scr, "%2d." % (i + 1), 26, col, (W // 2 - sx(230), yy), "midleft")
            draw_text(scr, nm, 26, col, (W // 2 - sx(190), yy), "midleft")
            draw_text(scr, "%d" % sc, 26, col, (W // 2 + sx(90), yy), "midright")
            draw_text(scr, "wave %d" % wv, 22, shade(col, 0.8), (W // 2 + sx(120), yy), "midleft")
        rank_rows = self.net.rows if self.net.rows else [(nm, sc, wv) for sc, wv, nm in self.board.entries]
        rank_rows = best_score_rows(rank_rows, 10)
        rank = self.net.online_rank if st == "ok" else next((i + 1 for i, row in enumerate(rank_rows)
                     if row[0].casefold() == clean_name(self.last_name).casefold()), None)
        if rank is not None:
            draw_text(scr, "YOU ARE #%d" % rank, 20, GOLD, (W // 2, sy(508)), "center")
        if self.net.note:
            draw_text(scr, self.net.note, 16, UI["amber"], (W // 2, sy(540)), "center")
        if st in ("error", "migration", "ok"):
            draw_text(scr, "F5 = RETRY ONLINE LEADERBOARD", 14, UI["secondary"], (W // 2, sy(564)), "center")
        if self.dead_t > 1.0 and int(self.t * 2) % 2 == 0:
            draw_text(scr, "CLICK OR PRESS R TO RETRY", 24, UI["amber"], (W // 2, sy(600)), "center")

    def draw_crosshair(self, scr):
        if self.state == PLAY and self.relative_active:
            mx, my = map(int, self.virtual_mouse)
        else:
            mx, my = self.mouse_pos
        settings=self.settings
        col=CROSSHAIR_COLORS[settings["crosshair_color"]]
        size=int(11*S*settings["crosshair_size"])
        style=settings["crosshair"]
        if style in (0,3):
            if style==3 and self.player.cool>0: col=(255,100,170)
            pygame.draw.circle(scr,col,(mx,my),size,1)
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                pygame.draw.line(scr,col,(mx+dx*int(size*.45),my+dy*int(size*.45)),(mx+dx*int(size*1.45),my+dy*int(size*1.45)),2)
        elif style==1:
            pygame.draw.circle(scr,col,(mx,my),max(2,size//3))
        else:
            radius=size+int(2*math.sin(self.t*5))
            pygame.draw.circle(scr,col,(mx,my),radius,2)
            pygame.draw.circle(scr,WHITE,(mx,my),2)

    def draw_debug_overlay(self, cv):
        """F3 AI overlay: nav grid, flow arrows, A* paths, states, sight lines."""
        nav = self.nav
        walk = nav.walk["S"]
        ox, oy = AX0, AY0
        for i in range(nav.n):
            if not walk[i]:
                continue
            c, r = i % nav.cols, i // nav.cols
            pygame.draw.rect(cv, (28, 46, 62), (ox + c * NAV_CELL + 7, oy + r * NAV_CELL + 7, 6, 6))
        for key in ("S",):
            flow = nav.flow[key]
            if flow:
                for i in range(0, nav.n, 2):
                    if not walk[i]:
                        continue
                    fx, fy = flow[i]
                    if fx == 0.0 and fy == 0.0:
                        continue
                    c, r = i % nav.cols, i // nav.cols
                    x0 = ox + c * NAV_CELL + NAV_CELL // 2
                    y0 = oy + r * NAV_CELL + NAV_CELL // 2
                    pygame.draw.line(cv, (0, 200, 170), (x0, y0),
                                     (x0 + fx * 9, y0 + fy * 9), 1)
                    pygame.draw.circle(cv, (0, 200, 170), (int(x0 + fx * 9), int(y0 + fy * 9)), 1)
        for e in self.enemies:
            if e.dead:
                continue
            if e.path:
                pts = [(x, y) for x, y in e.path[max(0, e.path_i - 1):]]
                if len(pts) >= 2:
                    pygame.draw.lines(cv, (255, 196, 92), False, pts, 1)
            draw_text(cv, e.state[:7], 10, (255, 236, 160), (e.x, e.y - e.hh - 26), "center")
        p = self.player
        if p.alive:
            for e in self.enemies:
                if e.dead:
                    continue
                clear = self.line_clear(p.x, p.y, e.x, e.y, 4.0)
                pygame.draw.line(cv, (90, 230, 120) if clear else (230, 70, 80),
                                 (p.x, p.y), (e.x, e.y), 1)

    def draw(self):
        cv = self.canvas
        cv.blit(self.floor, (0, 0))
        self.draw_world(cv)
        if self.debug and self.state == PLAY:
            self.draw_debug_overlay(cv)
        scr = self.screen
        scr.fill((0, 0, 6))
        ox = oy = 0
        shake_scale=self.settings["shake"]*(.35 if self.settings["reduce_flashes"] else 1.0)
        if self.shake * shake_scale > 0.5:
            ox = int(random.uniform(-1, 1) * self.shake * shake_scale)
            oy = int(random.uniform(-1, 1) * self.shake * shake_scale)
        sway_x = math.sin(self.t * 0.65) * 1.2 if self.settings["camera_sway"] else 0
        sway_y = math.cos(self.t * 0.5) * 0.8 if self.settings["camera_sway"] else 0
        self.last_world_offset = (int(ox + sway_x), int(oy + sway_y))
        scr.blit(cv, self.last_world_offset)
        scr.blit(self.vignette, (0, 0))
        if self.white_flash_t > 0.0:
            ws = getattr(self, "_white_surf", None)
            if ws is None:
                ws = self._white_surf = pygame.Surface((W, H))
                ws.fill((255, 255, 255))
            ws.set_alpha(int(255 * clamp(self.white_flash_t / 0.5, 0.0, 1.0)))
            scr.blit(ws, (0, 0))
        if self.hurt_t > 0 and not self.settings["reduce_flashes"]:
            self.hurt_overlay.set_alpha(int(110 * self.hurt_t / 0.25 * self.settings["flash"]))
            scr.blit(self.hurt_overlay, (0, 0))
        if self.edge_flash_t > 0 and not self.settings["reduce_flashes"]:
            k = clamp(self.edge_flash_t / 0.48, 0.0, 1.0) * self.settings["flash"]
            col = shade(self.edge_flash_c, k * 0.75)
            thickness = max(1, int(4 * k))
            ang = getattr(self, "edge_flash_dir", None)
            if ang is None:
                pygame.draw.rect(scr, col, (0, 0, W, H), thickness)
            else:
                # directional damage indicator: the band on the attacker's side glows hardest
                ux, uy = math.cos(ang), math.sin(ang)
                for comp, side in ((ux, "r"), (-ux, "l"), (uy, "b"), (-uy, "t")):
                    w = clamp(comp, 0.0, 1.0)
                    if w <= 0.05:
                        continue
                    bw = max(2, int(thickness * (0.5 + 2.5 * w)))
                    band = shade(col, 0.35 + 0.65 * w)
                    if side == "r":
                        pygame.draw.rect(scr, band, (W - bw, 0, bw, H))
                    elif side == "l":
                        pygame.draw.rect(scr, band, (0, 0, bw, H))
                    elif side == "b":
                        pygame.draw.rect(scr, band, (0, H - bw, W, bw))
                    else:
                        pygame.draw.rect(scr, band, (0, 0, W, bw))
        if self.state == TITLE:
            self.draw_title(scr)
        else:
            self.draw_hud(scr)
            self.draw_banners(scr)
            if self.state == PLAY and self.phase == "shop":
                self.draw_shop(scr)
            elif self.state == DEAD:
                self.draw_dead(scr)
            if self.paused and not self.settings_open:
                self.draw_pause(scr)
            if getattr(self, "monster_viewer", False) and self.state == PLAY:
                self.draw_monster_viewer(scr)
        self.draw_crosshair(scr)
        if self.debug or self.settings["show_fps"]:
            ns_ = self.nav_stats
            draw_text(scr, "FPS %.1f  ENEMIES %d  PARTICLES %d  FX %d%%  NAV stuck %d repath %d rebuild %d" % (
                self.fps, len(self.enemies), len(self.particles), int(self.fx_quality * 100 + 0.5),
                ns_["stuck"], ns_["path_requests"], ns_["rebuilds"]), 18, CYAN, (12, H - 28))
        if self.settings_open:
            self.draw_settings(scr)


# SECTION: MAIN
# ------------------------------------------------------------------- main loop
def init_browser_audio_diagnostics():
    """Install queryable browser defaults before pygame/Game/SoundBank initialize."""
    if sys.platform != "emscripten":
        return
    js = "window.__le_audio_debug = {attempted:false, initialized:false, available:false, unlocked:false, muted:false, musicInitialized:false, effectsInitialized:false, stage:'page_loaded', platform:'emscripten', pygameVersion:null, mixer:null, error:null, timestamp:null, gestureReceived:false, channelCount:0, lastSuccess:null}; window.__le_audio_error = null;"
    try: platform.window.eval(js)
    except Exception: pass

def install_browser_viewport():
    """Keep the pygbag canvas aspect-correct and add a gesture-driven fullscreen button."""
    if sys.platform != "emscripten":
        return
    js = r"""
(function(){
  if(document.getElementById('le-fullscreen')) return;
  const style=document.createElement('style');
  style.textContent='html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#050610}body{display:flex;align-items:center;justify-content:center}#canvas{width:min(100vw,177.7778vh)!important;height:min(56.25vw,100vh)!important;aspect-ratio:16/9;object-fit:contain;position:relative!important}html:fullscreen,html:fullscreen body{width:100%;height:100%;background:#050610}html:fullscreen #canvas{width:min(100vw,177.7778vh)!important;height:min(56.25vw,100vh)!important}#le-fullscreen{position:fixed;right:12px;top:12px;z-index:2147483647;padding:8px 12px;color:#d9fbff;background:#10152c;border:1px solid #00eaff;border-radius:6px;font:14px sans-serif;cursor:pointer}#le-fullscreen:hover{background:#1a2244}';
  document.head.appendChild(style);
  const b=document.createElement('button');b.id='le-fullscreen';b.textContent='Fullscreen';document.body.appendChild(b);
  b.addEventListener('click',function(){
    if(document.fullscreenElement) document.exitFullscreen().catch(function(){});
    else {const target=document.documentElement; if(target.requestFullscreen) target.requestFullscreen().catch(function(){});}
  });
  document.addEventListener('fullscreenchange',function(){b.textContent=document.fullscreenElement?'Exit fullscreen':'Fullscreen';});
})();
"""
    try:
        platform.window.eval(js)
    except Exception:
        pass


def viewport_for(dw, dh):
    """Letterboxed 16:9 viewport of the logical canvas inside a dw x dh window."""
    scale = min(dw / W, dh / H)
    vw, vh = max(1, int(W * scale)), max(1, int(H * scale))
    return scale, pygame.Rect((dw - vw) // 2, (dh - vh) // 2, vw, vh)


def logical_point_for(dw, dh, pos):
    scale, rect = viewport_for(dw, dh)
    return (max(0, min(W - 1, int((pos[0] - rect.x) / scale))),
            max(0, min(H - 1, int((pos[1] - rect.y) / scale))))


async def main():
    init_browser_audio_diagnostics()
    pygame.init()
    if sys.platform == "emscripten":
        screen = pygame.display.set_mode((W, H), 0)
    else:
        # Stage R: default window 1920x1080, clamped down to the actual desktop.
        try:
            desk = pygame.display.get_desktop_sizes()[0]
        except Exception:
            desk = (1920, 1080)
        win_w = min(1920, desk[0])
        win_h = min(1080, desk[1])
        k = min(win_w / W, win_h / H)
        screen = pygame.display.set_mode((int(W * k), int(H * k)), pygame.RESIZABLE)
    pygame.display.set_caption("LAST ECHO")
    pygame.mouse.set_visible(False)
    game = Game(pygame.Surface((W, H)))
    clock = pygame.time.Clock()
    fullscreen = False
    windowed_size = [W, H]
    game.fullscreen = False

    def toggle_fullscreen():
        nonlocal screen, fullscreen
        if not fullscreen:
            windowed_size[:] = screen.get_size()
            sizes = pygame.display.get_desktop_sizes()
            target = sizes[0] if sizes else (W, H)
            screen = pygame.display.set_mode(target, pygame.FULLSCREEN)
            fullscreen = True
        else:
            screen = pygame.display.set_mode(tuple(windowed_size), pygame.RESIZABLE)
            fullscreen = False
        game.fullscreen = fullscreen
        game.settings["fullscreen"] = fullscreen
        save_user_settings(game.settings)

    game.toggle_fullscreen = toggle_fullscreen
    install_browser_viewport()
    if sys.platform != "emscripten" and game.settings.get("fullscreen"):
        toggle_fullscreen()

    scaled_surface = None
    scaled_size = None

    def viewport():
        return viewport_for(*screen.get_size())

    def logical_point(pos):
        return logical_point_for(*screen.get_size(), pos)

    try:
        while not game.quit:
            dt = min(clock.tick(FPS) / 1000.0, 0.05)
            for ev in pygame.event.get():
                if ev.type == pygame.KEYDOWN and (ev.key == pygame.K_F11 or
                        (ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and ev.mod & pygame.KMOD_ALT)):
                    toggle_fullscreen()
                    continue
                if ev.type == pygame.VIDEORESIZE and not fullscreen:
                    windowed_size[:] = [max(int(480 * S), ev.w), max(int(320 * SY), ev.h)]
                    screen = pygame.display.set_mode(tuple(windowed_size), pygame.RESIZABLE)
                    continue
                if ev.type == pygame.MOUSEMOTION:
                    scale, _ = viewport()
                    attrs = dict(ev.dict)
                    attrs["pos"] = logical_point(ev.pos)
                    attrs["rel"] = (ev.rel[0] / scale, ev.rel[1] / scale)
                    ev = pygame.event.Event(ev.type, attrs)
                    game.mouse_pos = tuple(max(0, min((W - 1, H - 1)[i], int(ev.pos[i]))) for i in range(2))
                elif ev.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                    attrs = dict(ev.dict)
                    attrs["pos"] = logical_point(ev.pos)
                    ev = pygame.event.Event(ev.type, attrs)
                    game.mouse_pos = tuple(max(0, min((W - 1, H - 1)[i], int(ev.pos[i]))) for i in range(2))
                game.handle_event(ev)
            game.mouse_pos = logical_point(pygame.mouse.get_pos())
            game.fps = clock.get_fps()
            game.update(dt)
            game.draw()
            screen.fill((0, 0, 6))
            scale, rect = viewport()
            if rect.size == (W, H):
                screen.blit(game.screen, rect.topleft)
            else:
                if scaled_surface is None or scaled_size != rect.size:
                    scaled_surface = pygame.Surface(rect.size)
                    scaled_size = rect.size
                pygame.transform.smoothscale(game.screen, rect.size, scaled_surface)
                screen.blit(scaled_surface, rect.topleft)
            pygame.display.flip()
            await asyncio.sleep(0)
    finally:
        pygame.quit()


asyncio.run(main())

