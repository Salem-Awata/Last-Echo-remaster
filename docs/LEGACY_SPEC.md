# LEGACY SPEC: what to reuse from the old LAST ECHO (legacy/old_main.py)

## 0. IMPORTANT: 2D -> ISOMETRIC differences (read first)
The old game was a flat top-down arena (a trapezoid floor painted as one image). The remaster
is isometric 2.5D on a logical grid. Do NOT copy drawing or coordinates blindly.

1. Logic stays on the GROUND PLANE (old code already did this: z is visual only).
   Old visual-only numbers (hit height `hh`, BULLET_Z, SHOULDER_DY, wall height 76 px) become
   sprite offsets drawn UP the screen. Collision uses ground footprints only.
2. Layouts are authored top-down. Place them on the logical grid as (col, row) and let the
   isometric projection draw them. They will look rotated 45 degrees on screen, so lanes run
   along diagonals. Check each layout still reads well on screen. Mirror or rotate the
   LOGICAL layout if needed, never fake it in the renderer.
3. Obstacle kinds map to logical flags (not to sprites):
   wall/pillar/barrier = blocks movement + shots + sight
   cover (low wall)    = blocks movement + shots, NOT sight
   destructible        = blocks like a wall until destroyed, then the nav grid updates
   hazard              = walkable, damages the player, costs extra in pathfinding
4. Aiming and shots use WORLD vectors via screen_to_map. The old screen-space aim/muzzle
   fix must be redone in world space. Port the idea, not the code.
5. Tall objects need the unified depth-sorted render queue (sorted by foot position).
   Low cover must be a LOW sprite or it will hide enemies.
6. Units: old code uses pixels. Define one PX_PER_TILE constant and convert speeds, radii
   and ranges so balance feels the same.
7. Vertical movement on screen looks slower in 2:1 isometric. Tune speeds by playtesting.

## 1. Map layouts (hand-made templates, to be stamped into mapgen rooms)
Hybrid plan: mapgen.py builds rooms + corridors from the seed. Each COMBAT room gets one
template below, scaled to the room size. Boss room uses template 5.
Convert to fractions first: fx=(x-50)/860, fy=(y-112)/492 so templates scale to any room.
After stamping, VALIDATE: flood fill must keep ALL walkable areas connected at both
clearance sizes (small enemies ~2 tiles wide lanes, brute/boss ~3 tiles). Props must never
block a required route. Layout choice must not change the logical seed layout (use a separate RNG).
Always keep the room center and the player spawn clear.

1. FOUNDRY APPROACH (waves 1-5): a central lane between two walls, side pillars, bottom chokes.
   walls: (380,250,26,110) (554,250,26,110) (250,480,120,20) (590,480,120,20)
   pillars: (250,310,r28) (710,310,r28)
   hazard: (560,420,80,52)
   cover: (200,380,80,16) (680,380,80,16) (440,210,80,16)
   crates 34x30: (300,210) (338,210)   barrels 22x22: (620,555) (648,555) (634,527)
2. REACTOR RING (waves 6-10): side walls, mid divider, twin hazards.
   walls: (280,250,22,60) (658,250,22,60) (400,430,160,22)
   pillar: (470,192,r28)
   hazards: (150,300,70,90) (740,300,70,90)
   cover: (200,470,90,16) (670,470,90,16) (350,150,90,16)
   crates: (250,180) (304,180)   barrels: (180,460) (180,512) (770,200)
3. DEPOT ROWS (waves 11-15): long walls with a centre gap, side hazards.
   walls: (240,300,120,22) (600,300,120,22) (400,450,160,22)
   pillar: (480,180,r28)
   hazards: (160,300,60,80) (740,300,60,80)
   cover: (200,420,80,16) (680,420,80,16) (360,150,90,16)
   crates: (240,520) (296,520)   barrels: (770,530) (822,530)
4. KILL BOX (waves 16-20): four funnel walls, twin hazards, flank cover.
   walls: (350,250,22,70) (588,250,22,70) (350,454,22,70) (588,454,22,70)
   hazards: (400,430,46,40) (514,430,46,40)
   cover: (150,300,90,16) (720,300,90,16) (190,520,90,16) (680,520,90,16)
   crates: (300,150) (370,150)   barrels: (640,200) (692,200) (700,560)
5. ARCHITECT'S GATE (boss waves 10 and 20): open centre, symmetric low cover, no hazards
   (the boss makes its own danger zones), wide lanes for the big boss.
   cover: (300,260,90,16) (570,260,90,16) (300,460,90,16) (570,460,90,16)
   pillars: (200,360,r30) (760,360,r30)
   crates: (250,540) (300,540)   barrels: (660,540) (706,540)
Destructibles: crate hp 30; barrel hp 12 and EXPLODES (radius 115, 34 dmg enemies, 16 player).

## 2. Enemies (names: Stalker=crawler, Ranger=spitter, Marksman=sniper)
Player: 100 HP, speed 235 (old pixel units). Enemy speed below = fraction of player speed,
then capped at 0.75 of player speed (charges/bursts may exceed it). Source: ENEMY_DEFS, BEHAVIOURS.
| Enemy     | HP  | Speed | Damage            | Cost | First wave | Behaviour |
| Stalker   | 14  | .90   | 10 contact        | 1    | 1          | leads the player's movement, packs flank sideways |
| Ranger    | 24  | .75   | 12 per shot       | 2    | 3          | needs line of sight, holds a ring spot ~280 px away, strafes |
| Ravager   | 44  | 1.05  | 3-hit combo, 13 ea| 2    | 4          | weaving, burst dashes, claims flank cells, retreats |
| Bomber    | 34  | .92   | 26 blast          | 2    | 5          | rushes, arms a 0.65 s fuse, explodes with a warning ring |
| Brute     | 80  | .55   | 30 charge         | 4    | 6          | charges only through a clear lane, 0.6 s warning, stunned if it hits a wall |
| Splitter  | 46  | .85   | 10                | 2    | 6          | splits into 2 small stalkers on death |
| Mine Layer| 38  | .62   | mine 22 / 26      | 3    | 6          | keeps distance, drops timed mines (max 24) |
| Phantom   | 34  | .95   | slash 22          | 3    | 7          | blinks beside the player (validated landing), takes 1.5x damage right after |
| Shielder  | 72  | .65   | 18                | 4    | 8          | front shield cuts frontal damage to 28% |
| Marksman  | 30  | .60   | 20 per shot       | 3    | 11         | tracks 0.7 s, locks the angle, red aim line, then fires |
Shared AI: states IDLE -> DETECT (0.18-0.42 s reaction) -> PURSUE -> ATTACK/REPOSITION/STUN,
2 s memory of the last seen position, line-of-sight checks every 3rd frame,
melee attack tokens (max 3 + min(3, wave//6) close attackers), ranged limit 3.
Waves 1-9 budgets: 6, 8, 12, 15, 12, 20, 24, 28, 20 (5 and 9 are breathers).
Wave 10 = boss; waves 11+ repeat the cycle with +5 per cycle. Waves 7 and 13: one armored mini-brute.
Wave 8+: 14% elites (fast, armored, explosive, vampiric); fast elites stay below 90% player speed.
Director: watches camping / dashing / keeping distance and shifts the wave mix for the next wave.

## 3. Boss: THE ARCHITECT (HP 620, waves 10 and 20)
Table-driven attacks (BOSS_ATTACKS): HEAVY STRIKE 22, SHOCKWAVE 18, BARRAGE 12, CHARGE 24
(hits a wall = staggered 2 s, 1.5x damage), DENIAL 14 (5 danger zones with a safe band), SUMMON.
Phase 2 at 66% HP: shield + 2 destructible conduits, destroy both in 10 s or it enrages.
Phase 3 at 33%: faster, shorter telegraphs (never below 0.45 s), 45% combo chains.
Every attack has a visible telegraph BEFORE damage. Port it AFTER the normal enemies work.

## 4. Other systems to port later (all data-driven, mostly independent)
Weapons: pistol, scatter, beam, arc, railgun (charge), ricochet (2 wall bounces); MK1-MK3.
Shop cards + 4 passives; mouse-wheel weapon switching; Echo ghost ability (replays last 4 s
at 50% damage, 12 s cooldown); damage direction indicator.

Read docs/LEGACY_SPEC.md first, then use legacy/old_main.py only as a reference for details.

I want the old map layouts and the old enemies inside the isometric remaster. The old game was
FLAT 2D and the remaster is ISOMETRIC 2.5D, so follow section 0 of the spec strictly.

Do NOT copy any drawing code, the trapezoid floor, or the old Game class.

Phase G0 (audit only, no code changes):
1. Tell me how each of the 5 map templates would map onto mapgen.py's rooms (which
   mapgen room types get which template), and what scaling/validation is needed so
   lanes stay wide enough for Brute and boss.
2. Propose the unit conversion (PX_PER_TILE) and show what Stalker, Brute and the player
   speeds become in remaster units.
3. List what in the iso renderer would be affected (depth sort for walls vs low cover,
   sight vs shot blocking flags).
4. Point out any part of the spec that you think is wrong or unclear for isometric.
Then stop and wait for my approval. After approval, port in this order, one commit each:
templates + validation, collision/raycast, flow-field navigation, Stalker AI, other enemies
one by one, waves, boss. Give me a 5-line "what changed and why" for each step.
---

## OWNER DECISIONS ADDENDUM (G0 approved)

These decisions override/clarify the legacy spec where noted:

1. PX_PER_TILE = 48, defined in ONE constants file during the port. All
   enemy speeds are expressed as ratios of player speed and all
   distances/ranges in tiles, so player speed or room scale can be
   changed in one place later. After the Stalker port there is a
   "feel check": screen-vertical movement looks slower in 2:1 isometric,
   so the player may playtest and raise player speed.
2. Clearance is RADIUS-based, not the spec's flat "3 tiles" rule: a lane
   must be at least 2*radius + a small margin for that enemy class.
   Boss (r=30 px = 0.63 tile) needs about 2 cells. Validation happens
   AFTER rasterizing obstacles onto the logical grid.
3. Corridor width becomes configurable, default 2 cells for all main
   routes (templates+validation phase). Map tests are updated
   deliberately with an explanation for every changed test.
4. Combat 'arena' rooms may grow to about 18x10 tiles so templates fit
   natively. Seed determinism and the 370 map checks must still pass.
5. HP source of truth: current ENEMY_DEFS in legacy/old_main.py. The
   HP 100/70/90/300 changelog entry was the earlier balance that Entry
   48 reverted because wave 1 was unwinnable. Also port hp_mult(wave)
   and speed_mult(wave), then the 0.75 speed cap.
6. Echo (THE ECHO, hp 420) is INCLUDED but ported LAST, after the
   Architect. Added to this spec accordingly.
7. Waves 10 and 20 use the boss arena (template 5) with the Architect
   plus a few adds from the remaining budget (wave 10: budget 20 minus
   boss cost 14). Reactor covers waves 6-9. Echo boss comes on waves
   5, 15, 25 (follow build_wave, not the "breather" comment).
8. Port order: templates + validation (logical grid only, debug colored
   blocks are fine) -> unified render queue + props -> collision/raycast
   -> flow-field navigation -> Stalker AI -> other enemies one by one ->
   waves -> boss -> Echo. One commit per step with a 5-line summary.
9. This file was legacy/md on the legacy-archive branch; it is kept here
   as docs/LEGACY_SPEC.md. legacy/old_main.py remains the reference for
   details on that branch.
