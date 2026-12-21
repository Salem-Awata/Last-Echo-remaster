# Last Echo | Asset audit

Revision `bb59fdb` on `rework/big-update`. **38 of 151 source files reach a draw path.** Of those, 24 have no identified problem and 14 have a timing, facing or mapping concern. The most visible confirmed faults are the blinking pillars and misleading breakable objects. The 151 files represent **126 distinct file hashes**. Repeated exports and editable masters inflate the apparent unused library.

[Monster comparison](monsters_comparison.png) · [Map comparison](map_comparison.png) · [Machine-readable manifest](asset_manifest.json)

[Monster sheets](monster.png) · [Boss sheets](boss.png) · [Player sheets](player.png) · [Props](prop.png) · [Tile sources](tile.png) · [Stone pieces](tile_index.png) · [Second map pack](map_regions.png)

## Method and evidence

I scanned the project for media, including ignored files under assets, and checked the Python loaders, selectors, web staging, tests and draw calls. The source inventory contains 132 PNGs and 19 Aseprite files. Numbered entries follow sorted relative paths. For independent verification the JSON includes SHA-256 digests, duplicate IDs, native dimensions, tags, nonempty PNG columns per row, code locations and caveats.

I exercised the real sprite draw helpers offscreen for all eight player states and six enemy roles, both attack variants and three boss phases, plus terrain and tower drawing. Tracing image loads produced 38 distinct paths. This establishes reachable rendering, not frequency in a live run. I sampled generator and render data for seeds 7, 42 and 12345 at waves 1–15. The counts below are placements across those 45 layouts, before camera culling or destruction.

- **Used correctly** means a reachable draw with a matching clip and no identified defect. Creative intent remains open.
- **Used incorrectly** includes mixed-use files and playback anomalies. Reverse recovery may be deliberate. Treat those flags as review candidates.
- **Loaded but never drawn** is the closest requested bucket for 16 dormant references. Twelve are decoded by tests only. Four are reference-only and never decoded by the game or those tests (000, 067, 104, 112). No separate gameplay preload of unused sheets was observed. The JSON evidence field separates these cases.
- **Never referenced anywhere** means no binding to that file in project code. Duplicate art may be drawn from another path. Aseprite masters are expected to stay outside runtime.

The manifest also indexes 30 prior documentation images and 52 generated build PNGs. Of those 82, 42 match source files exactly. See [preview archive](other.png) and [packaging icons](icon.png). They are excluded from source totals. Build executables, dependencies, caches of Python bytecode and Git internals are outside the art library. No independent media folder was found outside assets, docs and build.

The grids show first frames per populated row, or first visible poses per source tag. Preview sizes are normalized. Aseprite previews composite visible RGBA cels, including linked frames, without editor blend-mode emulation. Tags are zero-based and inclusive. Source timeline lengths and exported frame counts can differ. The main stone atlas is one file with multiple roles. Its 39 populated cells include five trees spanning three cells each.

## Monster coverage

| Role | Live IDs and behavior | Available alternatives or gaps |
|---|---|---|
| Stalker | 009–014 Blood Monster, both attacks, hurt, death, idle and walk | 008 combined, 015–021 with shadows. Wolf 005 has run, bite, howl, idle and death in four directions. |
| Brute | 024–029 Demon, Attack02 primary | 023 combined and 030–036 shaded versions. The current blade suits a heavy strike. Boar 003 could support a charging role but lacks attack and death tags. |
| Ravager | Same six Demon files, swapped attacks and pink multiplication at character_sprites.py 106 and 177 | Mage 067 has directional casts that could distinguish the healing role. No new support pose in the Demon set. |
| Ranger | Hallokin 069, 070, 072, 073, 076. Hit exists, death is simulated | Forward 074, jump 075 and fall 071 are dormant. Compare 074 with the Mage's eight attack rows before adding new art. |
| Phantom | Shadeflit 079 and 081. Idle substitutes for attacks, damage and death | 080 is a single turn pose. No dedicated attack, hit or death sheet in this pack. Wolf or burrowing badger 002 could replace the silhouette if the role changes. |
| Architect | Wetlands 137–145, including hit and death. Phase three switches to pre, mid and end | 126–135 is a parallel export. Eight of ten files match the live pack's directory byte for byte. Mid/end are 1/5 frames there versus 4/7 live. The active boss already uses the longer version. |

The monster table below includes every master and sheet. No separate goblin pack was found. Four critter sources have diagonal directions in layers. Badger has burrow, tunnel and unburrow. Stag has idle, walk and run. Neither has a tagged attack, hit or death. The duplicate Blood and Demon exports carry both attacks, hurt and death already represented in gameplay.

The simulation selects kinds in last_echo_game.py 290–305. EnemyAnimations chooses variant by attack parity at last_echo/enemy_visuals.py 124–129. The renderer mirrors directions 1 and 3, with no independently drawn north/south poses. The 32 px normal and 55 px boss targets at enemy_visuals.py 152 are multiplied by zoom. Independently scaling walk and idle crops can change perceived body size. Shadeflit walk has 37 visible rows against 42 idle, roughly 14% more magnification. Action crops use idle height and bottom-center alignment. Hunter attack art extends to source y=82 versus idle y=80, so effect pixels can shift the body up by about 1.6 display pixels at zoom one. No evidence that the deliberate Ravager tint is a loading error.

## Map and projection

[Raw 32 px grid](grid.png) · [Labeled pieces](tile_index.png) · [Unused gate](gate.png)

Map templates provide logical kinds at last_echo/templates.py 33–47 and last_echo/mapgen.py 1024. The renderer assigns art separately. I counted 606 wall flags, 542 cover, 192 pillars, 176 crates, 169 barrels and 379 hazard flags. Floor IDs 0–6 appeared 714, 12,773, 13,438, 4,979, 5,059, 813 and 592 times respectively. These include tiles under props. Wall flags and the outer boundary use separate draw paths.

The 320 × 320 atlas has ten columns. IDs below are zero-based row × 10 + column. Names are visual descriptions. Bounds and usage are also in manifest entry 148.

| ID | Art | Actual selection |
|---|---|---|
| 00 | Inset stone | floor |
| 01 | Smooth stone | floor |
| 02 | Worn stone | floor |
| 03 | Scattered rocks | floor |
| 04 | Raised rocks | floor |
| 05 | Rubble | floor |
| 06 | Large boulder | floor |
| 10 | Sloped edge A | Unused |
| 11 | Sloped edge B | Unused |
| 12 | Rounded corner | Unused |
| 20 | Paving A | Unused |
| 21 | Low wall A | Unused |
| 22 | High wall A | Unused |
| 23 | Low wall B | Unused |
| 24 | High wall B | Unused |
| 25 | Paving B | Unused |
| 26 | Corner A | wall flag |
| 27 | Corner B | Unused |
| 30 | Stair A | Unused |
| 31 | Corner stair | Unused |
| 32 | Stair B | Unused |
| 33 | Stone post | barrel |
| 34 | Low block | cover |
| 35 | Tall block | wall + crate |
| 40 | Bare trunk | Unused |
| 41 | Leafless tree | Unused |
| 42 | Tall fir | Unused |
| 43 | Small fir | Unused |
| 44 | Bent fir | Unused |

last_echo/iso_projection.py 11–14 defines a 48 × 24 diamond. asset_visuals.py 28–40 masks the top 32 × 16 of each floor and scales to 48 × 24 at zoom one. Both axes scale by 1.5, preserving 2:1. Side faces disappear by design. Raised details can be cut at the diamond edge. The wall scales its full square to 48 × 48 and moves up by 24 pixels (lines 60–94). The perimeter never inspects its neighbors to pick corners. Props trim transparent bounds and scale proportionally to widths of 20 or 40 with a 90% height anchor (103–126). The tower uses 38 × 57 and a 96% anchor. These offsets differ from the actor foot point. No universal stretch was found.

The tower's eight-column PNG has occupied slots 0–5, 8–22 and 24. Cycling modulo 23 at 160 ms blanks the pillar for 320 ms every 3.68 seconds. Exported rows correspond to initialization, idle, attack and ruined. Its editable canvas is 64 × 128, while its packed PNG cells are 64 × 96. Do not slice the PNG by the source canvas height.

The second pack (099–100) contains two color treatments. Each has three upper caps, a wide strip, a vertical piece, a thin lip and a large hollow surround. All 14 large alpha regions are indexed by pixel bounds in the manifest. These look like side-view platforms. No isometric grid is verified. Castle 000–001 and gates 146–147 are unused. The current gate is procedural (last_echo/gate_visuals.py 7–27). Template hazards color the debug floor at last_echo_game.py 1166–1170. The separate timed trap diamonds use 274 and 1621–1626. Neither reads a hazard sheet. The same stone art is graded for three biomes at last_echo/sprite_colors.py 16–29 and 66–67. Dust, hit particles, HUD and synthesized audio have no independent source sheets or sound files.

## Per-file cross-check

C = last_echo/character_sprites.py, E = last_echo/enemy_visuals.py, G = last_echo_game.py, A = last_echo/asset_visuals.py, M = last_echo/moon_visuals.py. Ranges refer to the audited revision. Names repeat across directories. Use the ID in the manifest for the exact path and crop information.

### Monster

| ID | File | Frame × count | Current assignment | Assessment | Evidence |
|---|---|---|---|---|---|
| 002 | critter_badger.aseprite | 142×121 / 74 | — | Never referenced anywhere.  | — |
| 003 | critter_boar.aseprite | 46×32 / 11 | — | Never referenced anywhere.  | — |
| 004 | critter_stag.aseprite | 32×41 / 45 | — | Never referenced anywhere.  | — |
| 005 | critter_wolf.aseprite | 64×256 / 48 | — | Never referenced anywhere.  | — |
| 006 | Blood Monster_A.aseprite | 100×100 / 38 | — | Never referenced anywhere.  | — |
| 007 | Demon_A.aseprite | 100×100 / 36 | — | Never referenced anywhere.  | — |
| 008 | Blood Monster_A.png | 100×100 / 38 | — | Never referenced anywhere.  | — |
| 009 | Blood Monster_A_Attack01.png | 100×100 / 8 | stalker / attack | Used incorrectly. Recovery plays the tail backwards (progress 1 to 0.75) after the forward strike. Review apparent recoil and strike timing. | C:20,48 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 010 | Blood Monster_A_Attack02.png | 100×100 / 8 | stalker / alternate | Used incorrectly. Recovery plays the tail backwards (progress 1 to 0.75) after the forward strike. Review apparent recoil and strike timing. | C:20,48 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 011 | Blood Monster_A_Death.png | 100×100 / 4 | stalker / die | Used correctly.  | C:49 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 · E:131–137 · G:1027 |
| 012 | Blood Monster_A_Hurt.png | 100×100 / 4 | stalker / hurt | Used correctly.  | C:49 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 013 | Blood Monster_A_Idle.png | 100×100 / 6 | stalker / idle | Used correctly.  | C:20 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 014 | Blood Monster_A_Walk.png | 100×100 / 8 | stalker / walk | Used correctly.  | C:20 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 015 | Blood Monster_A.png | 100×100 / 38 | — | Never referenced anywhere.  | — |
| 016 | Blood Monster_A_Attack01.png | 100×100 / 8 | — | Never referenced anywhere.  | — |
| 017 | Blood Monster_A_Attack02.png | 100×100 / 8 | — | Never referenced anywhere.  | — |
| 018 | Blood Monster_A_Death.png | 100×100 / 4 | — | Never referenced anywhere.  | — |
| 019 | Blood Monster_A_Hurt.png | 100×100 / 4 | — | Never referenced anywhere.  | — |
| 020 | Blood Monster_A_Idle.png | 100×100 / 6 | — | Never referenced anywhere.  | — |
| 021 | Blood Monster_A_Walk.png | 100×100 / 8 | — | Never referenced anywhere.  | — |
| 022 | Blood Monster_A.aseprite | 100×100 / 38 | — | Never referenced anywhere.  | — |
| 023 | Demon_A.png | 100×100 / 36 | — | Never referenced anywhere.  | — |
| 024 | Demon_A_Attack01.png | 100×100 / 7 | brute / alternate, ravager / attack | Used incorrectly. Recovery plays the tail backwards (progress 1 to 0.75) after the forward strike. Review apparent recoil and strike timing. | C:52,56 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 · C:106,177 |
| 025 | Demon_A_Attack02.png | 100×100 / 7 | brute / attack, ravager / alternate | Used incorrectly. Recovery plays the tail backwards (progress 1 to 0.75) after the forward strike. Review apparent recoil and strike timing. | C:52,56 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 · C:106,177 |
| 026 | Demon_A_Death.png | 100×100 / 4 | brute / die, ravager / die | Used correctly.  | C:53,57 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 · E:131–137 · G:1027 · C:106,177 |
| 027 | Demon_A_Hurt.png | 100×100 / 4 | brute / hurt, ravager / hurt | Used correctly.  | C:53,57 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 · C:106,177 |
| 028 | Demon_A_Idle.png | 100×100 / 6 | brute / idle, ravager / idle | Used correctly.  | C:21,24 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 · C:106,177 |
| 029 | Demon_A_Walk.png | 100×100 / 8 | brute / walk, ravager / walk | Used correctly.  | C:21,24 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 · C:106,177 |
| 030 | Demon_A.png | 100×100 / 36 | — | Never referenced anywhere.  | — |
| 031 | Demon_A_Attack01.png | 100×100 / 7 | — | Never referenced anywhere.  | — |
| 032 | Demon_A_Attack02.png | 100×100 / 7 | — | Never referenced anywhere.  | — |
| 033 | Demon_A_Death.png | 100×100 / 4 | — | Never referenced anywhere.  | — |
| 034 | Demon_A_Hurt.png | 100×100 / 4 | — | Never referenced anywhere.  | — |
| 035 | Demon_A_Idle.png | 100×100 / 6 | — | Never referenced anywhere.  | — |
| 036 | Demon_A_Walk.png | 100×100 / 8 | — | Never referenced anywhere.  | — |
| 037 | Demon_A.aseprite | 100×100 / 36 | — | Never referenced anywhere.  | — |
| 069 | attack up.png | 192×128 / 6 | ranger / alternate | Used incorrectly. Vertical strike selected by parity even for a horizontal ranger beam. No aim elevation test. | C:60 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 · G:928–931 |
| 070 | attack-2.png | 192×128 / 7 | ranger / attack | Used incorrectly. Forward melee action cycles against a 4.6-tile beam. Recovery rewinds the final quarter. | C:60 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 · G:928–931 |
| 071 | fall.png | 192×128 / 3 | — | Never referenced anywhere.  | — |
| 072 | hit.png | 192×128 / 1 | ranger / hurt | Used correctly.  | C:61 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 073 | idle.png | 192×128 / 6 | ranger / idle | Used correctly.  | C:22 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 074 | jump - attack forwared.png | 192×128 / 5 | — | Never referenced anywhere.  | — |
| 075 | jump.png | 192×128 / 3 | — | Never referenced anywhere.  | — |
| 076 | run.png | 192×128 / 4 | ranger / walk | Used correctly.  | C:22 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 077 | SHADOW Series - Hallokin (free).aseprite | 192×128 / 36 | — | Never referenced anywhere.  | — |
| 078 | sprite sheet 9x12 (free).png | 192×128 / 47 | — | Never referenced anywhere.  | — |
| 079 | idle.png | 277×161 / 6 | phantom / idle | Used correctly.  | C:23 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 080 | run-turn.png | 277×161 / 1 | — | Never referenced anywhere.  | — |
| 081 | run.png | 277×161 / 6 | phantom / walk | Used correctly.  | C:23 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |

### Boss

| ID | File | Frame × count | Current assignment | Assessment | Evidence |
|---|---|---|---|---|---|
| 126 | SHADOW Series - The Shadowed Wetlands Boss.aseprite | 247×87 / 96 | — | Never referenced anywhere.  | — |
| 127 | Attack 1.png | 247×87 / 10 | — | Never referenced anywhere.  | — |
| 128 | Attack 2.png | 247×87 / 9 | — | Never referenced anywhere.  | — |
| 129 | idle.png | 247×87 / 14 | — | Never referenced anywhere.  | — |
| 130 | death.png | 247×87 / 33 | — | Never referenced anywhere.  | — |
| 131 | end-Attack 3.png | 247×87 / 5 | — | Never referenced anywhere.  | — |
| 132 | hit.png | 247×87 / 1 | — | Never referenced anywhere.  | — |
| 133 | mid-Attack 3.png | 247×87 / 1 | — | Never referenced anywhere.  | — |
| 134 | Pre-Attack 3.png | 247×87 / 3 | — | Never referenced anywhere.  | — |
| 135 | walk.png | 247×87 / 14 | — | Never referenced anywhere.  | — |
| 136 | SHADOW Series - The Shadowed Wetlands Boss.aseprite | 247×87 / 96 | — | Never referenced anywhere.  | — |
| 137 | Attack 1.png | 247×87 / 10 | architect / attack | Used incorrectly. Recovery plays the tail backwards (progress 1 to 0.75) after the forward strike. Review apparent recoil and strike timing. | C:64 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 138 | Attack 2.png | 247×87 / 9 | architect / alternate | Used incorrectly. Recovery plays the tail backwards (progress 1 to 0.75) after the forward strike. Review apparent recoil and strike timing. | C:64 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 139 | idle.png | 247×87 / 14 | architect / idle | Used correctly.  | C:25 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 140 | death.png | 247×87 / 33 | architect / die | Used incorrectly. 33 frames compressed into 0.4 seconds. At 60 Hz at most 24 samples are displayed. | C:68 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 · E:131–137 · G:1027 |
| 141 | end-Attack 3.png | 247×87 / 7 | architect / recover | Used correctly.  | C:67 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 142 | hit.png | 247×87 / 1 | architect / hurt | Used correctly.  | C:68 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 143 | mid-Attack 3.png | 247×87 / 4 | architect / special | Used correctly.  | C:66 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 144 | Pre-Attack 3.png | 247×87 / 3 | architect / windup | Used correctly.  | C:65 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |
| 145 | walk.png | 247×87 / 14 | architect / walk | Used correctly.  | C:25 · C:77,123,288–315 · E:127–129,153,157 · G:925,1025 |

### Player

| ID | File | Frame × count | Current assignment | Assessment | Evidence |
|---|---|---|---|---|---|
| 038 | 180Turn.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 039 | CastSpell.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 040 | CrouchIdle.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 041 | CrouchRun.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 042 | Die.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 043 | FrontFlip.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 044 | Idle.png | 128×128 / 120 | — | Loaded but never drawn. Test loader and web staging only. | last_echo/knight_sprites.py:20–30 · tests/test_knight_poses.py:21 · tools/build_web.py:21–25 |
| 045 | Idle2.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 046 | Kick.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 047 | Melee.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 048 | Melee2.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 049 | MeleeRun.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 050 | MeleeSpin.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 051 | Pummel.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 052 | Rolling.png | 128×128 / 120 | — | Loaded but never drawn. Test loader and web staging only. | last_echo/knight_sprites.py:20–30 · tests/test_knight_poses.py:21 · tools/build_web.py:21–25 |
| 053 | Run.png | 128×128 / 120 | — | Loaded but never drawn. Test loader and web staging only. | last_echo/knight_sprites.py:20–30 · tests/test_knight_poses.py:21 · tools/build_web.py:21–25 |
| 054 | RunBackwards.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 055 | ShieldBlockMid.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 056 | ShieldBlockStart.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 057 | Slide.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 058 | SlideEnd.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 059 | SlideStart.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 060 | Special1.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 061 | Special2.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 062 | StrafeLeft.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 063 | StrafeRight.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 064 | TakeDamage.png | 128×128 / 120 | — | Loaded but never drawn. Test loader and web staging only. | last_echo/knight_sprites.py:20–30 · tests/test_knight_poses.py:21 · tools/build_web.py:21–25 |
| 065 | UnSheathSword.png | 128×128 / 120 | — | Never referenced anywhere.  | — |
| 066 | Walk.png | 128×128 / 120 | — | Loaded but never drawn. Test loader and web staging only. | last_echo/knight_sprites.py:20–30 · tests/test_knight_poses.py:21 · tools/build_web.py:21–25 |
| 067 | Mage-Sheet.png | 32×48 / 144 | — | Loaded but never drawn. Dormant loader and web staging only. No gameplay decode. | M:11 · tools/build_web.py:19 |
| 068 | Mage.aseprite | 32×48 / 144 | — | Never referenced anywhere.  | — |
| 082 | SHADOW Series - The Blind Huntress.aseprite | 240×128 / 130 | — | Never referenced anywhere.  | — |
| 083 | SHADOW Series - The Blind Huntress.png | 240×128 / 72 | — | Never referenced anywhere.  | — |
| 084 | 1 - Idle.png | 240×128 / 12 | — | Never referenced anywhere.  | — |
| 085 | 10 - attack 1.png | 240×128 / 3 | — | Never referenced anywhere.  | — |
| 086 | 11 - attack 3.png | 240×128 / 5 | — | Never referenced anywhere.  | — |
| 087 | 12 - dash attack.png | 240×128 / 3 | — | Never referenced anywhere.  | — |
| 088 | 13 - spetial dash.png | 240×128 / 5 | — | Never referenced anywhere.  | — |
| 089 | 14 - hit.png | 240×128 / 1 | — | Never referenced anywhere.  | — |
| 090 | 15 - death.png | 240×128 / 10 | — | Never referenced anywhere.  | — |
| 091 | 2 - Run.png | 240×128 / 8 | — | Never referenced anywhere.  | — |
| 092 | 3 - jump.png | 240×128 / 4 | — | Never referenced anywhere.  | — |
| 093 | 4 - mid-air.png | 240×128 / 1 | — | Never referenced anywhere.  | — |
| 094 | 5 - fall.png | 240×128 / 4 | — | Never referenced anywhere.  | — |
| 095 | 6 - dash.png | 240×128 / 4 | — | Never referenced anywhere.  | — |
| 096 | 7 - jump-up-attack.png | 240×128 / 4 | — | Never referenced anywhere.  | — |
| 097 | 8 - jump-down-attack.png | 240×128 / 4 | — | Never referenced anywhere.  | — |
| 098 | 9 - idle-up-attack.png | 240×128 / 4 | — | Never referenced anywhere.  | — |
| 101 | Full Animation.aseprite | 147×93 / 68 | — | Never referenced anywhere.  | — |
| 102 | The Blind Huntress.aseprite | 896×896 / 24 | — | Never referenced anywhere.  | — |
| 103 | 1 - Idle.png | 240×128 / 12 | hunter / idle | Used correctly.  | C:30 · C:123,190–192,233,237 · G:906 |
| 104 | 1. Idle 48 x 48.png | 48×48 / 12 | — | Loaded but never drawn. Binding overwritten before load. No decode. | C:18 · C:29 |
| 105 | 10 - attack 1.png | 240×128 / 3 | hunter / attack | Used incorrectly. Mirrored horizontal strike for every aim elevation. Vertical aim can hit above or below while art extends sideways. | C:39 · C:123,190–192,233,237 · G:906 · G:418,428–433,899–906 |
| 106 | 11 - attack 3.png | 240×128 / 5 | hunter / alternate | Used incorrectly. Mirrored horizontal strike for every aim elevation. Vertical aim can hit above or below while art extends sideways. | C:40 · C:123,190–192,233,237 · G:906 · G:418,428–433,899–906 |
| 107 | 12 - dash attack.png | 240×128 / 3 | hunter / dash_attack | Used incorrectly. Mirrored horizontal strike for every aim elevation. Vertical aim can hit above or below while art extends sideways. | C:41 · C:123,190–192,233,237 · G:906 · G:418,428–433,899–906 |
| 108 | 13 - spetial dash.png | 240×128 / 5 | hunter / special_dash | Loaded but never drawn. Registered, staged and loaded by sheet tests only. No live CLIPS state. | C:42 · tests/test_character_sprites.py:13 · C:70 |
| 109 | 14 - hit.png | 240×128 / 1 | hunter / hurt | Used correctly.  | C:43 · C:123,190–192,233,237 · G:906 |
| 110 | 15 - death.png | 240×128 / 10 | hunter / die | Used correctly.  | C:44 · C:123,190–192,233,237 · G:906 |
| 111 | 2 - Run.png | 240×128 / 8 | hunter / walk | Used correctly.  | C:31 · C:123,190–192,233,237 · G:906 · C:243,256 · G:897 |
| 112 | 2. Run 48 x 48.png | 48×48 / 8 | — | Loaded but never drawn. Binding overwritten before load. No decode. | C:19 · C:29 |
| 113 | 3 - jump.png | 240×128 / 4 | hunter / jump | Loaded but never drawn. Registered, staged and loaded by sheet tests only. No live CLIPS state. | C:32 · tests/test_character_sprites.py:13 · C:70 |
| 114 | 3. Jump 48 x 48.png | 48×48 / 4 | — | Never referenced anywhere.  | — |
| 115 | 4 - mid-air.png | 240×128 / 1 | hunter / mid_air | Loaded but never drawn. Registered, staged and loaded by sheet tests only. No live CLIPS state. | C:33 · tests/test_character_sprites.py:13 · C:70 |
| 116 | 4. Fall 48 x 48.png | 48×48 / 4 | — | Never referenced anywhere.  | — |
| 117 | 5 - fall.png | 240×128 / 4 | hunter / fall | Loaded but never drawn. Registered, staged and loaded by sheet tests only. No live CLIPS state. | C:34 · tests/test_character_sprites.py:13 · C:70 |
| 118 | 5. Attack 131 x 56.png | 131×56 / 15 | — | Never referenced anywhere.  | — |
| 119 | 6 - dash.png | 240×128 / 4 | hunter / dash | Used correctly.  | C:35 · C:123,190–192,233,237 · G:906 |
| 120 | 6. Dash 112 x 56.png | 112×56 / 10 | — | Never referenced anywhere.  | — |
| 121 | 7 - jump-up-attack.png | 240×128 / 4 | hunter / jump_up_attack | Loaded but never drawn. Registered, staged and loaded by sheet tests only. No live CLIPS state. | C:36 · tests/test_character_sprites.py:13 · C:70 |
| 122 | 7. Hit 48 x 48.png | 48×48 / 4 | — | Never referenced anywhere.  | — |
| 123 | 8 - jump-down-attack.png | 240×128 / 4 | hunter / jump_down_attack | Loaded but never drawn. Registered, staged and loaded by sheet tests only. No live CLIPS state. | C:37 · tests/test_character_sprites.py:13 · C:70 |
| 124 | 8. Death 76 x 48.png | 76×48 / 10 | — | Never referenced anywhere.  | — |
| 125 | 9 - idle-up-attack.png | 240×128 / 4 | hunter / idle_up_attack | Loaded but never drawn. Registered, staged and loaded by sheet tests only. No live CLIPS state. | C:38 · tests/test_character_sprites.py:13 · C:70 |

### Tile

| ID | File | Frame × count | Current assignment | Assessment | Evidence |
|---|---|---|---|---|---|
| 099 | tile map.aseprite | 576×384 / 1 | — | Never referenced anywhere.  | — |
| 100 | tile map.png | unknown / ? | — | Never referenced anywhere.  | — |
| 148 | tileset.png | 32×32 / atlas | floor, wall, cover, crate, barrel | Used incorrectly. Mixed use. Cell 33 is a masonry post for a barrel, 35 is both perimeter wall and crate. Floor sampling clips raised silhouettes. | A:20,28–32,53,60,94,103,120–126 · G:810,826,1014,1065–1071,1170 |

### Prop

| ID | File | Frame × count | Current assignment | Assessment | Evidence |
|---|---|---|---|---|---|
| 000 | castle-Sheet.png | 256×416 / 10 | — | Loaded but never drawn. Dormant loader and web staging only. No gameplay decode. | M:61,73 · tools/build_web.py:20 |
| 001 | castle.aseprite | 256×416 / 10 | — | Never referenced anywhere.  | — |
| 146 | SHADOW Series - Abyssal Gate.png | unknown / ? | — | Never referenced anywhere.  | — |
| 147 | SHADOW Series - Void Gate.aseprite | 225×90 / 1 | — | Never referenced anywhere.  | — |
| 149 | Tower-Sheet.png | 64×96 / 22 | pillar | Used incorrectly. Playback 0–22 includes empty slots 6 and 7. Slot 24 (ruin) never plays. Combat phases loop on static pillars. | M:36,39,52–56 · G:1012 |
| 150 | Tower.aseprite | 64×128 / 22 | — | Never referenced anywhere.  | — |


## Needs manual review

- [Hallokin ninth strip](hallokin_row9.png) has 12 occupied cells and no matching standalone animation. Row four has three frames but does not exactly match fall.png. The other seven strips match pixel for pixel.
- The untagged 896 × 896 Hunter source 102 contains 24 timeline frames. Its internal layout is unconfirmed. The full Hunter atlas 083 exactly matches the 15 numbered strips row by row. Eight live states use 103, 105–107, 109–111 and 119. Aerial and special sheets are registered but excluded by CLIPS. All 15 live-directory exports have exact duplicates at 084–098.
- Check direction order for the 29 Knight sheets against the original export. Each holds 8 × 15 cells. The manifest distinguishes the old code assumption from verified art. Single-view attack art can move in both directions. The engine mirrors horizontally.
- Confirm castle timing, gate slicing and the secondary pack's intended cuts. No uniform grid is asserted for 100 or 146. Critter layers need individual exports before in-game use. Confirm animation row order where inferred from source tags. See manual_review fields.
- Attack recovery moves from progress 1 to 0.75 at character_sprites.py 309–313. The six standard strike files flagged for this alone may be intentional recoil. The Hunter’s three strike files are valid horizontal clips, but their vertical visual coverage differs from the simulated arc. These are review flags, not proof of corrupted data.

## Summary by source category

| Category | Owned | Correct | Incorrect or flagged | Dormant | Unreferenced | All unused |
|---|---:|---:|---:|---:|---:|---:|
| Player | 73 | 5 | 3 | 15 | 50 | 65 |
| Monster | 49 | 13 | 6 | 0 | 30 | 30 |
| Boss | 20 | 6 | 3 | 0 | 11 | 11 |
| Tile / floor | 3 | 0 | 1 | 0 | 2 | 2 |
| Prop / decoration | 6 | 0 | 1 | 1 | 4 | 5 |
| Standalone wall, hazard, effect, UI, icon, audio, other | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **151** | **24** | **14** | **16** | **97** | **113** |

Count each source path once. Walls and trees are inside the tile atlas. Generated browser icons are in the appendix. Unused includes dormant and unreferenced paths.

## Ten biggest opportunities

1. Remove empty tower frames from playback and reserve the ruin for destruction.
2. Give breakable crates and barrels silhouettes distinct from masonry.
3. Select straight walls and both corners from neighbors using 21–24, 26 and 27.
4. Match the Hunter's upward and downward poses to aim without changing combo selection.
5. Give the Ranger a forward beam pose using Hallokin 074 or the eight-direction Mage.
6. Separate the healing Ravager visually from the Brute with a caster silhouette.
7. Use the Wolf's diagonal bite and death frames for a fast enemy trial.
8. Add Shadeflit's turn frame and commission the missing attack, hurt and death poses.
9. Use the five intact tree regions on biome edges and the spare stairs at transitions.
10. Give the Architect's 33-frame death enough time to read and compare both third-strike exports.

## Gaps

Dedicated breakable states, hazard warnings and active trap art, a ranged release, an unmistakable healing pose, Phantom reactions, Ranger death, directional Hunter swings and biome-specific wall sets are missing or incomplete. The current three palettes share silhouettes. There is no separate audio library.

## Licensing

No standalone license or credit file was found in the source packs. Folder names identify packs, including several labeled free. Redistribution terms and attribution requirements remain unverified. The root README declares the synthesized audio CC0 1.0. That statement covers generated sound only.

## Decisions for the owner

- Is reversed recovery intended recoil or should the last pose hold?
- Should a pillar behave like a live tower or remain static?
- Should the Ravager read as a caster or a melee demon that also heals?
- Which boss export is authoritative for the third attack?
- Should the archive preserve every duplicate pack for provenance?
- Are the original download pages or attribution files available for the artwork?
