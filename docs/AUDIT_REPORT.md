# Last Echo | Steel Archive completeness audit

**Do not merge.** At e424a35 on art/full-production, 33 of 113 rows have any replacement PNG. The strict result is **11 done, 22 partial, 80 missing**. Only 365 of 1,524 planned authored cells are represented (24.0%). File count, art coverage, display coverage and test health are different measures. The evidence and reproducible counting rules follow.

## 1. Repository snapshot

Read-only review. All image captures, output buffers and revision comparisons were held in RAM. The only report path is docs/AUDIT_REPORT.md. Initial commands and output follow.

```text
git branch --show-current
art/full-production
git status
On branch art/full-production
Your branch is ahead of 'origin/art/full-production' by 2 commits.
  (use "git push" to publish your local commits)

nothing to commit, working tree clean

git log --oneline '@{u}..HEAD'
e424a35 art: batch 9 P2 assets
6dc6491 art: batch 1 player and sword

git log --oneline -20
e424a35 art: batch 9 P2 assets
6dc6491 art: batch 1 player and sword
5a70708 art: phase 2 engine test and batch 1
7a7d345 art: preserve Phase 2 engine test baseline
35fd6e2 Style test: Steel Archive art kit
5ad5159 Sword attack aimed at cursor
f727524 Plan B: Steel Archive redesign
0fa5df2 fix: enemy scale, outlines and visibility through cover
3fd0fe7 fix: cliff masonry and shadow fade
25056b4 fix: biome stone tint and vignette
d693ce1 fix: telegraph and breakable colors
0c3fab5 fix: player visibility
e673a50 test: verify roster, map depth, bot outcomes and windowed performance
5dc51a8 feat: staggered Echo Mind decisions and shared navigation
982c67a feat: sentinel and four wildlife roles with biome rosters
edc5bc5 feat: eight-way healer, phantom lunge and authored boss death timing
db23cb5 feat: telegraphed tower fire and destructible pillars
6bddf06 feat: map cubes and walls
fafc3a6 feat: hunter aim attacks
5209e98 feat: asset config
```

Local tracking refs only. Current remote server state is **NOT VERIFIED** because no fetch or push was performed. `git log --oneline --grep='batch' -i` returned the two commits above and 5a70708. Batch 1 has 5a70708 and 6dc6491, Batch 9 has e424a35. No identifiable Batch 2, 3, 4, 5, 6, 7 or 8 commit in this ancestry. `git branch -a` showed art/style-test and art/full-production. Work outside this checkout is **NOT VERIFIED**. The baseline is 5ad5159, parent of the initial style-test commit. Using 35fd6e2 instead would omit the first art kit.

## 2. Scope and counting

I read [the plan](ASSET_PLAN.md) lines 96–216 and 255–262, matched the independent checklist by category and name, and summed frames per authored view. All 113 names are present in the plan. Sword Guard means Guard deflect. Armor Guard is a separate row. Enemy E expands to idle/move/telegraph/attack/hurt/death. Trap T expands to inactive/warning/active. The independently summed totals match the brief.

**Strict grading decision.** A row needs matching PNGs, a matching manifest record including priority, and the intended draw coverage. Missing means no corresponding replacement sheet or entry. Partial means at least some art exists but a check is short. Only P2 is explicitly allowed to stay unwired. The deliberately reserved third strike is accepted as preview art and does not require adding a mechanic. I accepted offline angles as the later alternative to R runtime rotation wherever angle coverage is implemented. I report source size/pivot deviations separately.

Only the 11 P2 entries declare priority. **Every present P0/P1 row is partial on that check alone or has further gaps.** This is a conservative documentation criterion, not a claim that all 22 rows lack artwork. For instance, the service unit, dash strike, damage, boot, halo, contact, bulkheads, coin and panel have their planned counts and draw paths. In the table “Yes” under manifest confirms entry presence, not completeness. The priority column gives the requested value. “Some” describes partial live coverage, including cases with staged-only effects. A positive draw is supported by a reachable display branch or capture as specified in §4. Exhaustive occurrence during natural play is **NOT VERIFIED**.

**Inventory method.** I used Python -B, pathlib.rglob, json.loads and Pillow Image.open on every file under assets/steel_archive. I compared the actual file set with all path and double fields, checked cell divisions twice (manifest sizes and the independent EXPECTED sizes in tools/art/lint_assets.py), cropped cells and counted native columns × rows. Appendix A gives the dimensions, grid and paths for each native sheet. Only the space glyph was transparent throughout. The raw grid includes 1,010 slots, plus 993 additional enlarged slots in 33 offline doubles. The plan excludes zooms, mirrored views and repeated bearings. I retained two authored rows per 2M, one bearing per R, both shutter axes, all font glyphs and all static designs. The blade master is counted only once together with the ready design. A size mismatch can still represent an existing pose. The 365 equivalent slots include two energized poses in the wrong source dimensions. Excluding them gives 363 source-size matches. This accounting measures available content rather than runtime access.

## 3. Totals and checklist

|Priority|Rows|Done|Partial|Missing|Native slots|Plan equivalents|Planned|
|---|---:|---:|---:|---:|---:|---:|---:|
|P0|71|0|20|51|915|298|1036|
|P1|31|0|2|29|60|32|453|
|P2|11|11|0|0|35|35|35|
|ALL|113|11|22|80|1010|365|1524|

|Category|Rows|Done|Partial|Missing|Native slots|Plan equivalents|Planned|
|---|---:|---:|---:|---:|---:|---:|---:|
|Player|6|0|6|0|284|144|144|
|Sword|6|0|6|0|525|36|36|
|Enemy|12|0|1|11|32|16|655|
|Boss|5|0|0|5|0|0|214|
|Trap|5|0|0|5|0|0|60|
|World|15|1|3|11|39|39|119|
|Sky|4|0|0|4|0|0|6|
|Loot|4|3|1|0|18|18|18|
|Blade|8|1|1|6|2|2|8|
|Armor|4|1|0|3|1|1|4|
|Mobility|5|1|0|4|1|1|5|
|Systems|5|1|0|4|1|1|5|
|Shop|5|3|0|2|3|3|5|
|UI|15|0|4|11|104|104|165|
|FX|14|0|0|14|0|0|80|
|ALL|113|11|22|80|1010|365|1524|

|Production batch|Rows|Done|Partial|Missing|Native slots|Plan equivalents|Planned|
|---|---:|---:|---:|---:|---:|---:|---:|
|1|12|0|12|0|809|180|180|
|2|14|0|3|11|23|23|103|
|3|8|0|1|7|32|16|427|
|4|9|0|0|9|0|0|442|
|5|5|0|0|5|0|0|60|
|6|35|0|5|30|105|105|185|
|7|19|0|1|18|6|6|92|
|9|11|11|0|0|35|35|35|
|8 (integration only)|0|0|0|0|0|0|0|
|ALL|113|11|22|80|1010|365|1524|

Batch ownership follows the production list, with all optional rows assigned once to 9, including the shutter. Batch 8 is a delivery check without additional art rows. The style test supplies several early examples for later batches.

### PARTIAL

- **Player** — Service unit, Strike poses, Dash strike, Damage, Boot, Service halo
- **Sword** — Capacitor blade, Forearm, Cut 1 / return 2, Finisher / dash, Contact, Guard
- **Enemy** — Fork scout (stalker)
- **World** — Tread, Bulkheads, Contact shadows
- **Loot** — Salvage coin
- **Blade** — Edge
- **UI** — Panel, Button, Reticle, Bitmap face

### MISSING

- **Enemy** — Stack press (brute), Optic sentry (ranger), Gate guard (sentinel), Relay (ravager), Indexer (drone), Rail plow (ram), Core drill (borer), Dispatch unit (courier), Phase skid (phantom), Elite badge, Mortar column
- **Boss** — Architect chassis, Architect I, Architect II, Architect III, Core shutters
- **Trap** — Spike cassette, Steam vent, Pressure plate, Electric panel, Laser pair
- **World** — Cliff skirts, Corner inserts, Low parapets, Access tread, Rack cover, Salvage crate, Coolant drum, Service pad, Wear, Sector kits, Light pools
- **Sky** — Archive shaft, Distant gantry / cable layers, Furnace and coolant wells, Vignette
- **Blade** — Reach, Sweep, Fang, Crush, Cull, Refrain
- **Armor** — Heart, Guard, Phoenix
- **Mobility** — Stride, Lunge, Reflex, Afterimage
- **Systems** — Rhythm, Tempo, Mend, Toll
- **Shop** — Repair, Overclock
- **UI** — Instrument bezels, Meter strips, Card, Rarity trim, HUD symbols, Commands, Input caps, Title logo, Menu plates, Map pins, Status chips
- **FX** — Warning patterns, Sentry beam, Mortar impact, Electrical arc, Oil dust, Hot sparks, Steam, Shutdown burst, Dash wake, Pickup glint, Repair cross, Ambient motes, Phase shock, Arrival

### Row-level evidence

File paths are relative to assets/steel_archive/. Notes give raw native slots and equivalent/planned slots. Target fields follow size, per-state counts and states, directions and pivot. C means integer center, TL top left, 2M two authored views mirrored, R directional, 2 two axes. A dash means no file to inspect. P, S, E, W, L and U point to the named draw checks in §4. For missing rows the negative evidence is the recursive PNG/JSON inventory in Appendix A, regardless of older rendering.

|Category|Row|Priority|File path|In manifest|Size OK|Frames OK|States OK|Directions OK|Pivot OK|Drawn in game with flag ON|Status|Notes|
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|Player|Service unit|P0|player/service_unit_idle.png<br>player/service_unit_run.png<br>player/service_unit_dash.png|Yes|Yes|Yes|Yes|Yes|Yes|Yes|PARTIAL|P · All three move states. 64 raw, 32/32 plan. Target 48×48 · 4/8/4 idle/run/dash · 2M @ 24,40.|
|Player|Strike poses|P0|player/service_unit_cut_1.png<br>player/service_unit_cut_2.png<br>player/service_unit_finisher.png|Yes|Yes|Yes|Yes|Yes|Yes|Some|PARTIAL|P · Only hit1 and hit2 live. Finisher preview_only per brief. 88 raw, 44/44 plan. Target 48×48 · 6/6/10 hit1/hit2/hit3 · 2M @ 24,40.|
|Player|Dash strike|P0|player/service_unit_dash_strike.png|Yes|Yes|Yes|Yes|Yes|Yes|Yes|PARTIAL|P · DashAttack. 24 raw, 12/12 plan. Target 48×48 · 6 dash attack · 2M @ 24,40.|
|Player|Damage|P0|player/service_unit_hurt.png<br>player/service_unit_death.png|Yes|Yes|Yes|Yes|Yes|Yes|Yes|PARTIAL|P · Hurt and shutdown. 48 raw, 24/24 plan. Target 48×48 · 3/9 hurt/death · 2M @ 24,40.|
|Player|Boot|P1|player/service_unit_spawn.png<br>player/service_unit_revive.png|Yes|Yes|Yes|Yes|Yes|Yes|Yes|PARTIAL|P · Timed wave arrival and Phoenix consumption. 56 raw, 28/28 plan. Target 48×48 · 8/6 spawn/revive · 2M @ 24,40.|
|Player|Service halo|P1|player/halo.png|Yes|Yes|Yes|Yes|Yes|Yes|Yes|PARTIAL|P · Profile cosmetic. 4 raw, 4/4 plan. Target 32×16 · 4 pulse · 1 @ C.|
|Sword|Capacitor blade|P0|weapons/capacitor_blade_master.png<br>weapons/capacitor_blade.png<br>weapons/energized.png|Yes|No|Yes|Yes|Baked|No|Yes|PARTIAL|S · Only the ready master meets the source spec. Both live sheets 56×56 at 28,28 with 8 baked angles. No energized 32×12 master. 25 raw, 3/3 plan. Target 32×12 · 1/2 ready/energized · R @ 5,6.|
|Sword|Forearm|P0|weapons/forearm.png|Yes|Yes|Yes|Yes|No|Yes|Yes|PARTIAL|S · Two poses, left/right rows only. Shoulder socket compensates on left. No R turn. 4 raw, 2/2 plan. Target 16×12 · 2 reach · R @ 3,6.|
|Sword|Cut 1 / return 2|P0|weapons/cut_1.png<br>weapons/cut_2.png|Yes|Yes|Yes|Yes|Baked|Yes|Yes|PARTIAL|S · Opposite sweeps. Fixed silhouette diverges from collision. 160 raw, 10/10 plan. Target 96×96 · 5/5 cut/return · R @ C.|
|Sword|Finisher / dash|P0|weapons/finish.png<br>weapons/dash.png|Yes|Yes|Yes|Yes|Baked|Yes|Some|PARTIAL|S · Dash live. Finish preview_only per brief. 144 raw, 9/9 plan. Target 128×128 · 5/4 finish/dash · R @ C.|
|Sword|Contact|P0|weapons/spark.png<br>weapons/flash.png|Yes|Yes|Yes|Yes|Baked|Yes|Yes|PARTIAL|S · Impact by color/lifetime. 128 raw, 8/8 plan. Target 24×24 · 5/3 spark/flash · R @ C.|
|Sword|Guard|P0|weapons/guard.png|Yes|Yes|Yes|Yes|Baked|Yes|Yes|PARTIAL|S · Block cue. Arc stays on the same side across rows. 64 raw, 4/4 plan. Target 24×24 · 4 deflect cue · R @ C.|
|Enemy|Fork scout (stalker)|P0|enemies/fork_scout_idle.png<br>enemies/fork_scout_windup.png|Yes|Yes|No|No|Yes|Yes|Some|PARTIAL|E · Idle 4 and windup 4 only. Lacks move 6, attack 4, hurt 2, death 6 per authored view. 32 raw, 16/52 plan. Target 40×40 · 4/6/4/4/2/6 E · 2M @ 20,36.|
|Enemy|Stack press (brute)|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. tracked heavy crusher. 0 raw, 0/62 plan. Target 56×56 · 4/6/6/5/2/8 E · 2M @ 28,48.|
|Enemy|Optic sentry (ranger)|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. line shot, telescoping lens. 0 raw, 0/52 plan. Target 48×48 · 4/6/5/3/2/6 E · 2M @ 24,40.|
|Enemy|Gate guard (sentinel)|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. readable shield face. 0 raw, 0/120 plan. Target 56×56 · 4/6/5/5/3/7 E · 4 @ 28,48.|
|Enemy|Relay (ravager)|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. support mast, repair allies. 0 raw, 0/60 plan. Target 48×48 · 4/4/5/4/2/6/5 E/heal · 2M @ 24,40.|
|Enemy|Indexer (drone)|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. rotor swarm and split. 0 raw, 0/52 plan. Target 40×40 · 4/4/4/3/2/5/4 E/split · 2M @ 20,36.|
|Enemy|Rail plow (ram)|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. charger with locking brake. 0 raw, 0/56 plan. Target 56×48 · 4/6/5/4/2/7 E · 2M @ 28,40.|
|Enemy|Core drill (borer)|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. sink and resurface. 0 raw, 0/58 plan. Target 48×48 · 4/6/6/5/2/6 E · 2M @ 24,40.|
|Enemy|Dispatch unit (courier)|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. flee, separate extraction. 0 raw, 0/64 plan. Target 48×48 · 4/8/3/4/2/6/5 E/escape · 2M @ 24,40.|
|Enemy|Phase skid (phantom)|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. high-speed interceptor. 0 raw, 0/50 plan. Target 48×48 · 4/4/4/5/2/6 E · 2M @ 24,40.|
|Enemy|Elite badge|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. overlay on any role. 0 raw, 0/4 plan. Target 16×16 · 4 double chevron · 1 @ C.|
|Enemy|Mortar column|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. fixed pillar gun, no movement. 0 raw, 0/25 plan. Target 48×72 · 8/5/3/2/6/1 idle/lock/fire/hurt/break/ruin · 1 @ 24,60.|
|Boss|Architect chassis|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. three banks of index lights. 0 raw, 0/66 plan. Target 96×96 · 6/8/3/16 idle/move/hurt/death · 2M @ 48,80.|
|Boss|Architect I|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. sweeping clamp. 0 raw, 0/36 plan. Target 96×96 · 8/5/5 wind/arc/recover · 2M @ 48,80.|
|Boss|Architect II|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. linear piston. 0 raw, 0/36 plan. Target 96×96 · 8/5/5 wind/lane/recover · 2M @ 48,80.|
|Boss|Architect III|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. radial overload. 0 raw, 0/38 plan. Target 96×96 · 8/6/5 wind/ring/recover · 2M @ 48,80.|
|Boss|Core shutters|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. three persistent phase plates and two transitions with drone release. 0 raw, 0/38 plan. Target 96×96 · 3/8/8 plates/I→II/II→III · 2M @ 48,80.|
|Trap|Spike cassette|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. teeth rise. 0 raw, 0/12 plan. Target 48×48 · 4/4/4 T · 1 @ 24,36.|
|Trap|Steam vent|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. grille opens. 0 raw, 0/12 plan. Target 48×48 · 4/4/4 T · 1 @ 24,36.|
|Trap|Pressure plate|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. timed compression. 0 raw, 0/12 plan. Target 48×48 · 4/4/4 T · 1 @ 24,36.|
|Trap|Electric panel|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. contact arcs. 0 raw, 0/12 plan. Target 48×48 · 4/4/4 T · 1 @ 24,36.|
|Trap|Laser pair|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. two posts on one tile. 0 raw, 0/12 plan. Target 48×48 · 4/4/4 T · 1 @ 24,36.|
|World|Tread|P0|world/tread.png|Yes|Yes|No|No|Yes|Yes|Some|PARTIAL|W · Three plain, riveted and cracked. Missing second riveted, seam and hatch. 5 raw, 5/8 plan. Target 48×48 · 8 static cubes · 1 @ 24,12.|
|World|Cliff skirts|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. left/right/end/join. 0 raw, 0/4 plan. Target 48×48 · 4 static · 1 @ 24,12.|
|World|Bulkheads|P0|world/bulkhead.png|Yes|Yes|Yes|Yes|Yes|Yes|Yes|PARTIAL|W · Masks 0–15. See wall review. 16 raw, 16/16 plan. Target 48×64 · 16 connections · 1 @ 24,52.|
|World|Corner inserts|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. 4 concave + 4 convex. 0 raw, 0/8 plan. Target 48×64 · 8 diagonal joins · 1 @ 24,52.|
|World|Low parapets|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. same masks, shorter height. 0 raw, 0/16 plan. Target 48×48 · 16 connections · 1 @ 24,36.|
|World|Access tread|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. door steps ×3 and corridor inlay ×2. 0 raw, 0/5 plan. Target 48×24 · 5 static · 1 @ C.|
|World|Shutter|P2|world/shutter.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 16 raw, 16/16 plan. Target 48×72 · 1/6/1 closed/opening/open · 2 @ 24,60.|
|World|Rack cover|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. low cabinet along each axis. 0 raw, 0/2 plan. Target 48×40 · 1 static · 2 @ 24,28.|
|World|Salvage crate|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. ribbed steel case. 0 raw, 0/6 plan. Target 40×40 · 1/5 whole/break · 1 @ 20,30.|
|World|Coolant drum|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. banded cylinder. 0 raw, 0/6 plan. Target 40×40 · 1/5 whole/break · 1 @ 20,30.|
|World|Service pad|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. decorative arrival cue. 0 raw, 0/6 plan. Target 48×24 · 6 boot · 1 @ C.|
|World|Wear|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. oil, chips, paper, stencils, bolts, cracks, grate, scuffs. 0 raw, 0/8 plan. Target 48×24 · 8 static · 1 @ C.|
|World|Sector kits|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. archive drawers, furnace pipes, coolant cables, 4 per zone. 0 raw, 0/12 plan. Target 48×64 · 12 static · 1 @ 24,52.|
|World|Light pools|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. service and furnace spill. 0 raw, 0/2 plan. Target 96×48 · 2 static · 1 @ C.|
|World|Contact shadows|P0|world/contact_shadow.png|Yes|Yes|No|No|Yes|Yes|Some|PARTIAL|W · Small and medium only. Missing heavy and boss. 2 raw, 2/4 plan. Target 48×24 · 4 static masks · 1 @ C.|
|Sky|Archive shaft|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. far steel ribs behind floor. 0 raw, 0/1 plan. Target 640×400 · 1 static · 1 @ TL.|
|Sky|Distant gantry / cable layers|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. parallax loops. 0 raw, 0/2 plan. Target 320×200 · 2 static · 1 @ TL.|
|Sky|Furnace and coolant wells|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. other sector backdrops. 0 raw, 0/2 plan. Target 640×400 · 2 static · 1 @ TL.|
|Sky|Vignette|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. edge grading mask. 0 raw, 0/1 plan. Target 160×100 · 1 static · 1 @ TL.|
|Loot|Salvage coin|P0|loot/salvage_coin.png|Yes|Yes|Yes|Yes|Yes|Yes|Yes|PARTIAL|L · Six-frame spin. 6 raw, 6/6 plan. Target 16×16 · 6 spin · 1 @ C.|
|Loot|Repair kit|P2|loot/repair_kit.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 4 raw, 4/4 plan. Target 16×16 · 4 pulse · 1 @ C.|
|Loot|Charge cell|P2|loot/charge_cell.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 4 raw, 4/4 plan. Target 16×16 · 4 pulse · 1 @ C.|
|Loot|Access key|P2|loot/access_key.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 4 raw, 4/4 plan. Target 16×16 · 4 blink · 1 @ C.|
|Blade|Edge|P0|icons/edge.png|Yes|Yes|Yes|Yes|Yes|Yes|No|PARTIAL|U · Shop still uses procedural Edge. 1 raw, 1/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Blade|Reach|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. extended tip range (C). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Blade|Sweep|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. wide fan arc (C). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Blade|Fang|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. drain hook leech (R). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Blade|Crush|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. broken plate finisher (R). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Blade|Cull|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. threshold notch execute (R). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Blade|Refrain|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. double slash echo (L). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Blade|Resonance|P2|icons/resonance.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 1 raw, 1/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Armor|Heart|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. reinforced HP core (C). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Armor|Guard|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. layered shield reduction (R). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Armor|Phoenix|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. restart loop revive (L). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Armor|Laminate|P2|icons/laminate.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 1 raw, 1/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Mobility|Stride|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. boot speed (C). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Mobility|Lunge|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. dash blade damage (R). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Mobility|Reflex|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. reset arrow cooldown (R). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Mobility|Afterimage|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. offset boots repeat (L). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Mobility|Slipstream|P2|icons/slipstream.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 1 raw, 1/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Systems|Rhythm|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. linked ticks combo window (C). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Systems|Tempo|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. fast clock attack rate (C). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Systems|Mend|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. clear repair wrench (C). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Systems|Toll|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. kill salvage counter (C). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Systems|Magnet|P2|icons/magnet.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 1 raw, 1/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Shop|Repair|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. heal 30 cross (S). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Shop|Overclock|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. boost next sector chip (S). 0 raw, 0/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Shop|health|P2|icons/health.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 1 raw, 1/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Shop|speed|P2|icons/speed.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 1 raw, 1/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|Shop|dash|P2|icons/dash.png|Yes|Yes|Yes|Yes|Yes|Yes|No|DONE|P2 confirmed, wired=false. 1 raw, 1/1 plan. Target 16×16 · 1 icon · 1 @ C.|
|UI|Panel|P0|ui/panel.png|Yes|Yes|Yes|Yes|Yes|Yes|Yes|PARTIAL|U · HUD and shop nine-slice. 1 raw, 1/1 plan. Target 12×12 · 1 base · 1 @ TL.|
|UI|Instrument bezels|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. vitals, wave, score, boss, hint. 0 raw, 0/5 plan. Target 16×16 · 5 nine-slice · 1 @ TL.|
|UI|Meter strips|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. HP, dash, boss, enemy fills. 0 raw, 0/4 plan. Target 16×10 · 4 tile and clip · 1 @ TL.|
|UI|Button|P0|ui/button.png|Yes|Yes|Yes|Yes|Yes|Yes|Some|PARTIAL|U · Disabled exists but selector returns only 0–2. Menu still legacy. 4 raw, 4/4 plan. Target 16×16 · 4 normal/hover/down/disabled · 1 @ TL.|
|UI|Card|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. choice and wide service panels. 0 raw, 0/5 plan. Target 24×24 · 5 idle/hover/locked/sold/denied · 1 @ TL.|
|UI|Rarity trim|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. one/two/three tabs. 0 raw, 0/3 plan. Target 24×24 · 3 common/rare/legendary · 1 @ TL.|
|UI|HUD symbols|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. HP, dash, coin, threat, wave, score, streak, boss, remaining. 0 raw, 0/9 plan. Target 12×12 · 9 static · 1 @ C.|
|UI|Commands|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. reroll, continue, play, retry, restart, resume, menu, quit, pause, map, sound, shake, effects. 0 raw, 0/13 plan. Target 16×16 · 13 static · 1 @ C.|
|UI|Input caps|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. WASD, LMB, RMB, Space, numbered keys via font. 0 raw, 0/4 plan. Target 16×16 · 4 group/mouse L/mouse R/blank · 1 @ C.|
|UI|Reticle|P0|ui/reticle.png|Yes|Yes|Yes|Yes|Yes|Yes|Some|PARTIAL|U · Hotspots present. Only ready and busy drawn. OS cursor elsewhere. 3 raw, 3/3 plan. Target 17×17 · 1/1/1 pointer/ready/busy · 1 @ C.|
|UI|Bitmap face|P0|ui/font.png|Yes|Yes|Yes|Yes|Yes|Yes|Some|PARTIAL|U · 16×6 grid with space and fallback. HUD/shop labels only, menu still legacy. 96 raw, 96/96 plan. Target 6×8 · 96 glyph cells · 1 @ TL.|
|UI|Title logo|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. stamped catalog lettering. 0 raw, 0/1 plan. Target 216×40 · 1 static · 1 @ C.|
|UI|Menu plates|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. title, pause, defeat, victory, loading, shop. 0 raw, 0/6 plan. Target 320×168 · 6 headers/backplates · 1 @ C.|
|UI|Map pins|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. unknown, explored, player, boss. 0 raw, 0/4 plan. Target 12×12 · 4 markers · 1 @ C.|
|UI|Status chips|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. boost, revival, shield, combo 1–3, flawless. 0 raw, 0/7 plan. Target 12×12 · 7 static · 1 @ C.|
|FX|Warning patterns|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. hatch fill and edge ticks clipped to analytic shapes. 0 raw, 0/4 plan. Target 8×8 · 4 pulse · 1 @ TL.|
|FX|Sentry beam|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. repeat along lane. 0 raw, 0/4 plan. Target 16×8 · 4 fire · R @ 0,4.|
|FX|Mortar impact|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. target strike. 0 raw, 0/6 plan. Target 48×48 · 6 burst · 1 @ C.|
|FX|Electrical arc|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. vent cable discharge. 0 raw, 0/4 plan. Target 24×24 · 4 jump · R @ C.|
|FX|Oil dust|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. footfall and rubble. 0 raw, 0/5 plan. Target 16×16 · 5 fade · 1 @ C.|
|FX|Hot sparks|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. ambient weld. 0 raw, 0/4 plan. Target 12×12 · 4 fade · 1 @ C.|
|FX|Steam|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. vent plume. 0 raw, 0/6 plan. Target 32×48 · 6 rise · 1 @ 16,44.|
|FX|Shutdown burst|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. small machine and boss explosions. 0 raw, 0/16 plan. Target 64×64 · 6/10 break/core · 1 @ C.|
|FX|Dash wake|P0|—|No|—|—|—|—|—|No|MISSING|No replacement match. android and skid trail. 0 raw, 0/4 plan. Target 48×24 · 4 fade · R @ C.|
|FX|Pickup glint|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. collection highlight. 0 raw, 0/5 plan. Target 16×16 · 5 blink · 1 @ C.|
|FX|Repair cross|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. heal pulse. 0 raw, 0/5 plan. Target 24×24 · 5 rise · 1 @ C.|
|FX|Ambient motes|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. dust, cinder, droplet. 0 raw, 0/3 plan. Target 8×8 · 3 static · 1 @ C.|
|FX|Phase shock|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. expanding ellipse. 0 raw, 0/8 plan. Target 128×64 · 8 burst · 1 @ C.|
|FX|Arrival|P1|—|No|—|—|—|—|—|No|MISSING|No replacement match. drone deployment. 0 raw, 0/6 plan. Target 48×48 · 6 open · 1 @ 24,36.|

**Extra and dangling files.** The path-set subtraction in Appendix A found no missing native or double files, no unlisted PNG and no unrelated art family. The sole non-image is manifest.json. The 33 *_2x.png files are export derivatives beyond the planned designs. weapons/capacitor_blade_master.png is a source/reference alongside the live directional blade. Its ready pose overlaps the runtime design. The baked blade, energized, forearm, slash and impact orientation rows and mirrored bodies add storage beyond the plan. Each derivative's exact path is recoverable from the manifest and the diff in Appendix C.


## 4. Integration and remaining legacy visuals

**Evidence key.** G = last_echo_game.py, A = last_echo/steel_art.py. I read the named functions and the full G diff from 5ad5159. G init_display:988–1000 imports A only for LAST_ECHO_ART=steel. A SteelArt.__init__:43–58 loads and slices every listed sheet, including wired=false and preview_only entries. Loading alone provides no display evidence. The following list distinguishes sampled output from conditional paths.

- **P · Player.** G build_render_queue:1226–1265 sorts at x+y. draw_render_item:1344 → draw_player:1118 → last_echo/machines.draw_unit:133 → A observe/pose/player:83–155 chooses motion, dash, Attack1/Attack3/DashAttack, hurt, death, spawn and revive. Halo reads the profile at G:1861/2001. I ran batch1_shots.states in RAM and inspected the paired lineup. Finisher body is preview_only. There is no live third hit. Legacy dash trail lines remain. G draw_scene:1267–1316 protects obscured enemies only. Its verify branch checks a camera rectangle, not visible player pixels. Actual loss behind every wall configuration is **NOT VERIFIED**.
- **S · Sword.** G draw_player normalizes the active interval. A player uses the hand, shoulder, arm joint, blade layer and precomputed angle rows. A impact:156–160 consumes the guard and short damage effects selected at G draw_playfield:1820–1826. I saw both cuts, dash, and impact/guard fixtures in the state run. weapons/finish and the ready master lack a live draw. G draw_effect still draws shrinking-brightness circles for other effect events including hurt, kills, healing, mortar, echoes and phase changes. G draw_scene:1317 retains a beam path, gated pulse generation is off.
- **E · Enemies and boss.** I imported ACTORS and ROSTERS from last_echo/assets_config.py:75–86,159–166 and the sentinel assignment. Their union is the ten roster roles plus architect (raw output below). Only stalker has steel files. G draw_enemy:1196 and A scout:161 use windup or idle for all live states. No distinct move, attack, damage or death replacement. Brute, ranger, sentinel, ravager, drone, ram, borer, courier, phantom and architect still use draw_enemy_sprite → last_echo/character_sprites.enemy_render:318 → machines.sprite. G draw_render_item:1348 routes departed poses including stalker to draw_enemy_pose. G draw_enemy:1155–1216 retains warning outlines, burrow and rush rings, repair aura/cross, phantom glow and translucent trail, elite ellipse/diamond, ranger beam and HP bars. G draw_scene retains the translucent enemy occlusion pass. All boss phase art, elite badge and mortar column replacements are absent.
- **W · Environment.** G RenderMap.draw_cached_floor:1528–1556 maps seven style indices to 0,1,2,0,1,3,4. EMPTY uses tread zero. G draw_scene:1283 and A wall_mask:14 use 16 cardinal masks for walls and wall blocks. G draw_player/A player and G draw_enemy:1190 use medium or radius-selected contact shadows. I checked seed 42 RenderMap.blocks and floor_styles on waves 1, 2, 5 and 10 (output below). Legacy door stairs, corridor slabs, floor marks and debug floor persist. G draw_render_item:1330 uses moon_visuals.draw_tower, asset_visuals.draw_moon_prop or fallback blocks for pillars, cover, crates and barrels. No shutter is drawn.
- **Traps.** G draw_playfield:1813 → last_echo/asset_visuals.draw_traps:278 retains mortar target rings and last_echo/traps.draw:96 → tile:54. All five types still use procedural 48×44 surfaces. None of the planned 48×48 sheets exists. See §6.
- **Sky and FX.** G draw_playfield:1810,1838 calls visual_background.draw (gradient sky, nebula, stars, distant shapes, crescent and ring) and atmosphere:1094 (additive disks, biome motes, multiplied vignette). No sky or FX manifest family exists. Legacy floating numbers and radial dots remain at G:1843–1849. The weapon spark and player halo do not satisfy ambient hot sparks or arrival.
- **L · Pickup.** G draw_playfield:1828 and A frame/blit use salvage_coin on drops. The grayscale coin fixture shows it. Optional kit, cell and key have no draw.
- **U · UI.** G label:1577, draw_hud:1697 and draw_shop:1613 use A Bitmap.render, panel and nine. A button:187 selects only normal/hover/down on reroll and continue. G:1852 selects only ready/busy during play. OS cursor remains outside gameplay. The pointer cell, disabled button and steel Edge lack calls. Procedural fills, HP/dash/boss bars, card borders, labels, old 7-bit icons, overview circles and F1/F2 overlays remain. G draw_menu:1735, load_game_with_intro:1785 and main:2103–2117 retain menu panels/buttons, title, loading, scores, pause settings and old font paths. Steel Bitmap recolors glyphs using caller colors. Full UI palette compliance is not implied by source lint.

**Rewards reconciliation.** Imported PERKS, SHOP_PRICES and ui_panels.ICONS, compared key sets, and read rewards.py:34–56,88 onward, constants.py:31, G:1598–1646. All 18 perks and both service names have legacy icons. Only Edge has a replacement perk icon and it is not called. Missing steel icons are Reach, Sweep, Fang, Crush, Cull, Refrain, Heart, Guard, Phoenix, Stride, Lunge, Reflex, Afterimage, Rhythm, Tempo, Mend, Toll, Repair (also heal) and Overclock. The backend health, speed and dash purchases have files but no live shop cards. Do not equate health with heal.

**All eleven wired=false entries**, from manifest.json and the P2 gallery, are Shutter, Repair kit, Charge cell, Access key, Resonance, Laminate, Slipstream, Magnet, health, speed and dash. They meet the explicitly unwired P2 rule.

```text
ROSTERS union, ACTORS, PERKS, prices, missing legacy icons and metadata probes
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.3)
['borer', 'brute', 'courier', 'drone', 'phantom', 'ram', 'ranger', 'ravager', 'sentinel', 'stalker'] ['architect', 'borer', 'brute', 'courier', 'drone', 'phantom', 'ram', 'ranger', 'ravager', 'sentinel', 'stalker']
['Edge', 'Stride', 'Reach', 'Sweep', 'Rhythm', 'Tempo', 'Heart', 'Mend', 'Toll', 'Fang', 'Crush', 'Lunge', 'Guard', 'Reflex', 'Cull', 'Refrain', 'Afterimage', 'Phoenix'] {'health': 25, 'heal': 15, 'speed': 30, 'dash': 25} []
[('weapons/finish', True, None, None), ('player/service_unit_finisher', True, None, None), ('world/bulkhead', None, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], None), ('ui/reticle', None, None, [[1, 1], [8, 8], [8, 8]])]
Wall strip equality and wave, block kinds, floor indices
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.3)
wall strip same True
1 set() {0, 1, 2, 3, 4, 5, 6}
2 {'destructible_barrel', 'destructible_crate', 'cover', 'wall', 'pillar'} {0, 1, 2, 3, 4, 5, 6}
5 {'destructible_barrel', 'destructible_crate', 'cover', 'wall', 'pillar'} {0, 1, 2, 3, 4, 5, 6}
10 {'destructible_barrel', 'destructible_crate', 'cover', 'wall', 'pillar'} {0, 1, 2, 3, 4, 5, 6}
```

## 5. Automated checks

I used the project .venv interpreter with -B for no bytecode. The two current runs used `python -B -m pytest -q -p no:cacheprovider --color=no` with PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 and LAST_ECHO_ART=off or steel. Appendix B includes captured failure output. I also ran pytest with --tb=no on 5ad5159 modules loaded via git show and compile in memory, ignoring the two added tests files. The diff shows these are the only added test modules and no existing tests changed. This is a source comparison sharing the current environment, **not an isolated historical installation**.

Both settings report 9 failed, 103 passed and 114 passed subtests. The same nine identifiers failed on the pre-art run. **No new failing case found.** Pytest reports both AttributeErrors as failures and courier as a subtest. This reconciles the supplied 7 failures + 2 errors without equating pytest pass counts to unittest. The two missing attributes are GATE and hunter_state. Other failures cover shared damage/protected color, courier contact, four template checks and vignette resolution. A passing test run is not claimed.

```text
Pre-art comparison
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.3)
..F...........F...........................F.... [ 51%]
.F..F..................F...........F.F......           [100%]
=========================== short test summary info ===========================
FAILED tests/test_asset_usage.py::AssetUsage::test_sheets - AttributeError: m...
FAILED tests/test_cues.py::CueTests::test_hue_separation - AssertionError: 0....
SUBFAILED(role='courier') tests/test_echo_mind.py::RoomBot::test_roles - Asse...
FAILED tests/test_last_echo.py::TemplateTests::test_each_template_stamps_in_sample_seeds
FAILED tests/test_last_echo.py::TemplateTests::test_native_room_minimum_and_iterable_generation
FAILED tests/test_last_echo.py::TemplateTests::test_template_for_wave - Asser...
FAILED tests/test_last_echo_step0.py::StepZeroTests::test_boss_template_every_fifth_wave
FAILED tests/test_rework.py::Rework::test_light - AssertionError: Tuples diff...
FAILED tests/test_rework.py::Rework::test_replay - AttributeError: module 'la...
9 failed, 83 passed, 114 subtests passed in 68.45s (0:01:08)

python -B tools/art/lint_assets.py
PASS 45 native + 33 double sheets, 1010 cells | 24-color whitelist | alpha 0/255 | manifest, sizes, pivots, mirrored feet, sockets, timing, unique animation frames, wall seams OK
```

The lint checks its own EXPECTED inventory, alpha, palette, timing, pivots, dimensions, doubles, sockets and mirrored foot columns. I read tools/art/lint_assets.py:56–125. Duplicate detection is per timed row and shutter, not semantic uniqueness across states. The wall assertion compares two face columns per side within each mask. It cannot certify every neighbor composition. The 45-entry expected set does not enforce 113 rows.

**Headless screenshots and pixel audit.** I imported tools/art/engine_shots.py and called main, then tools/art/batch1_shots.py silhouettes, states and wave after init_display(42). I redirected Pillow save/open to BytesIO and suppressed mkdir and report writes in the harness. PNG decoding and pixel comparisons still ran. No screenshot was saved over an earlier one. “Unexpected 0” excludes colors attributed to old draws and overlays. The strict whole scene palette test **fails**. Integer presentation passed. The staged state shots demonstrate renderability, not natural timing of all states.

```text
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.3)
default: 2x OK, unexpected 0, legacy 8353, legacy overlays 111730
grayscale: 2x OK, unexpected 0, legacy 8353, legacy overlays 111730
zoom_1: 2x OK, unexpected 0, legacy 8353, legacy overlays 111730
zoom_2: 2x OK, unexpected 0, legacy 2, legacy overlays 123352
coin: 2x OK, unexpected 0, legacy 8353, legacy overlays 111730
swing_000: 2x OK, unexpected 0, legacy 8697, legacy overlays 111520
swing_045: 2x OK, unexpected 0, legacy 8913, legacy overlays 111692
swing_090: 2x OK, unexpected 0, legacy 8579, legacy overlays 111958
swing_135: 2x OK, unexpected 0, legacy 8301, legacy overlays 112072
swing_180: 2x OK, unexpected 0, legacy 8062, legacy overlays 112031
swing_225: 2x OK, unexpected 0, legacy 7860, legacy overlays 111826
swing_270: 2x OK, unexpected 0, legacy 8186, legacy overlays 111561
swing_315: 2x OK, unexpected 0, legacy 8468, legacy overlays 111458
shop: 2x OK, unexpected 0, legacy 551, legacy overlays 66792
PASS 14 PNGs, 640x400 to 1280x800. Counts in native pixels. Grayscale checked against converted reference.

idle 2x exact | batch outside palette 0 | full scene outside palette 120201
run 2x exact | batch outside palette 0 | full scene outside palette 120201
dash 2x exact | batch outside palette 0 | full scene outside palette 120201
cut_1 2x exact | batch outside palette 0 | full scene outside palette 120201
cut_2 2x exact | batch outside palette 0 | full scene outside palette 120201
dash_strike 2x exact | batch outside palette 0 | full scene outside palette 120201
hurt 2x exact | batch outside palette 0 | full scene outside palette 120201
death 2x exact | batch outside palette 0 | full scene outside palette 120201
spawn 2x exact | batch outside palette 0 | full scene outside palette 120208
revive 2x exact | batch outside palette 0 | full scene outside palette 120200
halo 2x exact | batch outside palette 0 | full scene outside palette 120201
guard 2x exact | batch outside palette 0 | full scene outside palette 120201
Isolated player and sword lineup 2x exact | outside palette 0
wave_0000 2x exact | batch outside palette 0 | full scene outside palette 120209
wave_0116 2x exact | batch outside palette 0 | full scene outside palette 145969
wave_0164 2x exact | batch outside palette 0 | full scene outside palette 140820
wave_0188 2x exact | batch outside palette 0 | full scene outside palette 139314
wave_0372 2x exact | batch outside palette 0 | full scene outside palette 69304
Wave 1 cleared at tick 372, HP 92
```


## 6. Visual review

**Images inspected.** I opened the following PNGs with Pillow and viewed them, using integer reductions for large sheets. Paths are relative to docs. Contact sheets are historical evidence. I used the current in-memory renders to check the live result.

- style_test/{wall_strip, fork_scout_windup_4x, tread_4x, edge_4x, reticle_4x, contact_shadow_4x, panel_4x, button_4x, font_4x}.png
- batch_1/contacts/{capacitor_blade_4x, forearm_4x, service_unit_run_4x, service_unit_death_4x, guard_4x, spark_4x, halo_4x}.png and art_gallery/p2_native.png
- Current RAM captures from §5 including default, gray coin, shop, swing crops every 45°, front/rear lineup, black silhouettes, wave_0116_gray and wave_0372. I also inspected an eight-bearing idle/active pair from A.player and all five legacy traps in color and gray. **NOT VERIFIED** that every historical contact sheet matches today's source. I did compare preview.wall_strip output to the checked-in strip with ImageChops.difference and obtained no difference.

**Blade and arc measurements.** I wrapped A.blit in RAM and compared actual blit origins plus sockets for the ready and energized blade against the hand, and the forearm joint against the shoulder. I used eight world bearings at 45° intervals at zoom 1 and 2, one idle and six phases (.01, .20, .40, .55, .70, .95) for each of the three swing choices. Automatic facing covers both front and rear. The renderer picks one facing per bearing. Every hypothetical angle crossed with forced opposite views is **NOT VERIFIED**. At 225° the up-facing blade is nearly swallowed by the helmet. In a rear swing the white crescent appears above it. Correct pivot placement alone does not ensure a visible grip.

For each opaque native sweep pixel I inverted the 48×24 projection around the effect center, using Δcol = x/48 + y/24 and Δrow = y/24 − x/48. I called G slash_contains for the row angle and zero target radius at .95 reach (dash ×1.4) and 42° half-angle. The visual includes glints, sits 14 px above the foot and shows a moving slice of a cone. The test removes that cosmetic height offset. It measures **visual overshoot**, not false damage. tools/art/generate.py cut:205 uses fixed width/radius profiles. A.player has no reach or arc input to the crescent selection. Exact hit-area agreement fails even though timing follows the active interval. Upgrades and target radii further separate the shapes.

```text
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.3)
304 grips and arm origins match
weapons/cut_1 1716 of 4930 opaque samples outside base point cone including sparks
weapons/cut_2 1716 of 4930 opaque samples outside base point cone including sparks
weapons/dash 1478 of 5118 opaque samples outside base point cone including sparks
trap frame 2 0.68 10
```

**Walls.** In [the strip](style_test/wall_strip.png), both axes have continuous horizontal courses and rust stripes. The elbow, tee and cross meet without a large black hole. Fine top rails terminate at dark square nodes and there is a visible crease down the inner joint. The tee/cross examples have no separate diagonal corner inserts. All possible room boundaries and zooms are **NOT VERIFIED**.

**Grayscale and warnings.** I viewed the seed 42 wave 1 gray scene and coin capture. The visor and blade stay bright, while the feet meet the dark contact patch. The coin remains a small bright vertical sliver. Scouts lose the red lens distinction and their dark bases approach the floor value. Two stacked scouts are harder to separate. I called traps.tile at width 48 for each kind with inactive frame 0, all four warning frames and active frame 2, then viewed the grayscale conversion. I also centered a wave 2 camera on the first sorted trap at a staged .68 cycle fraction. Electric traces looked like floor markings. Alternating white and rusty borders make warnings 1 and 3 markedly dimmer. The plate's solid center obscures the earliest inner cue. Warnings are **not unmistakable**. G update_floor checks phase > .86 and traps.draw uses .56–.86 for warning. Optional loot was reviewed in the color gallery only. In-play P2 readability is **NOT VERIFIED** because there is no draw.

**Silhouettes.** I ran batch1_shots.silhouettes and viewed the black-on-slate result. It uses the steel scout and player plus machines.sprite for the other roles. Ram and borer both look like tracked wedges. Phantom and drone share floating side pods. Courier and ranger are bipeds with a right-side projection. Architect is easiest to pick out by width and crown. These are current proxies for missing designs.

### Fifteen weakest observed visuals

Ranked by readability and feedback risk. The source in each row is the inspected image or code probe above. Absent future files are not treated as seen.

|Rank|Visual|Observed weakness and evidence|
|---:|---|---|
|1|Electric panel, legacy|Gray warning zigzag disappears among seams in the wave 2 sample.|
|2|Pressure plate, legacy|Filled center masks the small warning diamond in the tile sequence.|
|3|Ram, legacy|Silhouette reads as a short stepped block with little forward plow.|
|4|Borer, legacy|Silhouette lacks a distinct drill tip and resembles a smaller ram.|
|5|Phantom, legacy|Detached rectangles read like drone pods in black.|
|6|Drone, legacy|Only two thin bars separate its rotor profile from phantom.|
|7|Fork scout|Windup sheet compresses a rectangular box. Rear vent replaces the optic and the fork stays narrow. Idle substitutes for pursuit.|
|8|Rear capacitor blade|Upward grip and most of the blade disappear behind the head in the idle bearing test.|
|9|Return slash|White sweep merges into the blade in the lineup. The point-cone test shows overshoot.|
|10|Guard deflect|The same left-facing parenthesis appears across the guard rows. burst:407 changes fragment direction but fixes the arc angles.|
|11|Forearm|Two short gray bars in the contact sheet give little indication of reach or elevation.|
|12|Contact shadows|Two dotted ovals offer no heavy or boss footprint. The player's dark feet merge into the medium shape in gray.|
|13|Plain tread|Three designs differ by tiny marks. The default room reads as a repeating uniform field.|
|14|Reticle|Fine dark brackets are hard to pick out against blue seams in the default view. The pointer design is unused.|
|15|Shop perk icons, legacy|Stride and Tempo are sparse diagonal marks and a ring. The shop capture lacks the material detail seen in the P2 gallery.|

## 7. Safety, gameplay and baseline

`git diff --stat 5ad5159 HEAD` returned 216 files, 8,712 insertions, 55 deletions. Full output is in Appendix C. `git diff --diff-filter=D --name-only 5ad5159 HEAD` returned no paths. The stat shows new steel art and no changes to old asset files. No tracked original art was deleted between those revisions. Untracked historical files are **NOT VERIFIED**.

I read `git diff 5ad5159 HEAD -- last_echo_game.py`, the machines.py diff and `git diff --name-status 5ad5159 HEAD -- ':!docs' ':!assets' ':!tools/art'`. These are all changes outside the art, tool and documentation trees.

|File|Reason and scope verified in diff or source|
|---|---|
|last_echo_game.py|Optional loader, draw hooks, art masks, HUD, death menu display time, cursor visibility, integer camera handling and playfield extraction.|
|last_echo/machines.py|Optional parameters on draw_unit and early return for steel. Existing fallback remains.|
|last_echo/steel_art.py|New cache, sheet validation, animation selection, visual clocks, socket and HUD drawing.|
|tests/test_steel_art.py|New loader validation, pivots, mask and cache coverage.|
|tests/test_service_art.py|New visual state, timing and layer checks.|

Other non-PNG changes in Appendix C are the manifest, docs/ASSET_PLAN.md, README.md and audit.txt in art_gallery, batch_1 and engine_test, plus tools/art/{generate,lint_assets,preview,engine_shots,batch1_shots,p2_gallery}.py and tools/art/sprites/{blade,p2,service}.py. These describe the plan, record checks, export art, define indexed sources and exercise the renderer.

The diff contains no simulation update, collision, damage, AI, balance, perk or combat timer changes. The implementation is broader than draw calls alone. Steel changes camera zoom/overview, cursor visibility, visible world extent and game-over menu presentation. Cursor-to-world conversion depends on view zoom. The default path now calls extracted draw_playfield and play_camera even when disabled.

**Flag off comparison.** I loaded the 5ad5159 versions of machines and G directly from git show into memory. For the old inline frame I extracted main's block from render_map.prepare through draw_shop, passed a fixed 1 s background clock, then compared current draw_playfield using the same clock, default camera, seed 42 wave 1, 10 updates at 1/60 s and identical inputs. The following SHA-256 prefixes of native RGB bytes match pairwise. No flag-off difference detected in these samples. Universal equivalence, real input timing, saves, audio, every menu and long play are **NOT VERIFIED**.

```text
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.3)
Off seed 42 idle swing shop debug dash ['126bf5fbc6445d91', 'e7bc129362792e45', '21aa8c361968db0d', '766f30dcffcaf4af', '82bfb089154d565a'] ['126bf5fbc6445d91', 'e7bc129362792e45', '21aa8c361968db0d', '766f30dcffcaf4af', '82bfb089154d565a'] True
```

**Sword state.** G main:2023–2030 maps pointer through screen_to_map with arm offset and last view, then passes click or held LMB. G update_player:487–539 uses atan2 and stores attack_direction. Normal chain is Attack1 → Attack3, internally steps 1 and 2. DashAttack is an alternative with 1.4× reach. The .52 s combo timer starts at the first swing. The 300 ms base duration is divided by 1+haste. Damage uses 34–62%, one .12 step via slide_move and one hit set per swing. G slash_contains:232 and apply_player_slash:572–637 check a radius-aware cone plus clear_view and directional sentinel guard. A hit sets .035 s freeze, .09 s shake and .15 s enemy flash. Ready targets move .16 on hit. G:2100 applies horizontal camera shake. The steel scout draw has no separate hurt sheet. G:84/515/548 keeps pulse fire disabled. There is no live third attack, distinct gameplay parry or reach-aware sweep art. The reserved finisher is deliberate. G:1723 still says HOLD LMB FIRE, rewards.py:38,40,51 still refer to pulse, fire rate and shot. Pause help at G:2109 already says Slash.

## 8. Web and performance

I opened tools/build_web.py, its MODULES list and main, and checked RUNTIME_SHEETS and MOSS in last_echo/assets_config.py. Staging copies a fixed module list plus legacy atlas, tower and moss. It does not derive files from the manifest or stage steel_art.py. An enabled clean web build therefore lacks those dependencies. A stale stage could conceal this. **Build not run** because main creates build/archive_stage, copies files, invokes pygbag and rewrites HTML. Build size, errors, browser performance and web loading are **NOT VERIFIED**. No FPS or runtime performance benchmark was made. Dummy SDL and pytest durations are not performance evidence.


## Appendix A · Measured file inventory

Rows give the extensionless path, cell W H, measured PNG columns and rows, pivot, priority, distinct RGBA cells within this sheet, explicit states where present and wired flag. A dash means no field. Blank state fields use filenames, row metadata and the loader branches in §4. Raw distinct images across directional rows do not imply distinct planned poses. I checked the native sizes against the independent lint grid. For the mirror probe I compared reflected columns 1 through width−1 about the center pivot. All 140 player pairs match. Scout rows differ in color detail and pass the foot-column test.

```text
unknown {'manifest.json'} missing set()
player/service_unit_idle 48 48 4 4 [24, 40] - 16  -
player/service_unit_run 48 48 8 4 [24, 40] - 32  -
player/service_unit_dash 48 48 4 4 [24, 40] - 16  -
player/service_unit_cut_1 48 48 6 4 [24, 40] - 24  -
player/service_unit_cut_2 48 48 6 4 [24, 40] - 24  -
player/service_unit_dash_strike 48 48 6 4 [24, 40] - 24  -
player/service_unit_finisher 48 48 10 4 [24, 40] - 40  -
player/service_unit_hurt 48 48 3 4 [24, 40] - 12  -
player/service_unit_death 48 48 9 4 [24, 40] - 36  -
player/service_unit_spawn 48 48 8 4 [24, 40] - 32  -
player/service_unit_revive 48 48 6 4 [24, 40] - 24  -
player/halo 32 16 4 1 [16, 8] - 4  -
enemies/fork_scout_idle 40 40 4 4 [20, 36] - 16  -
enemies/fork_scout_windup 40 40 4 4 [20, 36] - 16  -
weapons/capacitor_blade_master 32 12 1 1 [5, 6] - 1  -
weapons/capacitor_blade 56 56 1 8 [28, 28] - 8  -
weapons/energized 56 56 2 8 [28, 28] - 16  -
weapons/forearm 16 12 2 2 [3, 6] - 4  -
weapons/cut_1 96 96 5 16 [48, 48] - 80  -
weapons/cut_2 96 96 5 16 [48, 48] - 80  -
weapons/finish 128 128 5 16 [64, 64] - 80  -
weapons/dash 128 128 4 16 [64, 64] - 64  -
weapons/spark 24 24 5 16 [12, 12] - 80  -
weapons/flash 24 24 3 16 [12, 12] - 48  -
weapons/guard 24 24 4 16 [12, 12] - 64  -
world/tread 48 48 5 1 [24, 12] - 5 ['plain_a', 'plain_b', 'plain_c', 'riveted', 'cracked'] -
world/bulkhead 48 64 16 1 [24, 52] - 16  -
world/contact_shadow 48 24 2 1 [24, 12] - 2 ['small', 'medium'] -
loot/salvage_coin 16 16 6 1 [8, 8] - 6  -
ui/panel 12 12 1 1 [0, 0] - 1  -
ui/button 16 16 4 1 [0, 0] - 4 ['normal', 'hover', 'down', 'disabled'] -
ui/reticle 17 17 3 1 [8, 8] - 3 ['pointer', 'ready', 'busy'] -
ui/font 6 8 16 6 [0, 0] - 96  -
icons/edge 16 16 1 1 [8, 8] - 1  -
world/shutter 48 72 8 2 [24, 60] P2 16 ['closed', 'opening', 'opening', 'opening', 'opening', 'opening', 'opening', 'open'] False
loot/repair_kit 16 16 4 1 [8, 8] P2 4 pulse False
loot/charge_cell 16 16 4 1 [8, 8] P2 4 pulse False
loot/access_key 16 16 4 1 [8, 8] P2 4 blink False
icons/resonance 16 16 1 1 [8, 8] P2 1 icon False
icons/laminate 16 16 1 1 [8, 8] P2 1 icon False
icons/slipstream 16 16 1 1 [8, 8] P2 1 icon False
icons/magnet 16 16 1 1 [8, 8] P2 1 icon False
icons/health 16 16 1 1 [8, 8] P2 1 icon False
icons/speed 16 16 1 1 [8, 8] P2 1 icon False
icons/dash 16 16 1 1 [8, 8] P2 1 icon False

Independent grid check (native slots, double slots, exact mirrored pairs)
empty ui/font 0 0
1010 993 140
priorities 11
blade [0.0, 45.0, 90.0, 135.0, 180.0, 225.0, 270.0, 315.0]
glyph 32 95
paths 45
Mirror mismatches per sheet
player/service_unit_idle 0 []
player/service_unit_run 0 []
enemies/fork_scout_idle 8 [(0, 0, None), (0, 1, None)]
enemies/fork_scout_windup 8 [(0, 0, None), (0, 1, None)]
player/service_unit_dash 0 []
player/service_unit_cut_1 0 []
player/service_unit_cut_2 0 []
player/service_unit_finisher 0 []
player/service_unit_dash_strike 0 []
player/service_unit_hurt 0 []
player/service_unit_death 0 []
player/service_unit_spawn 0 []
player/service_unit_revive 0 []
```

## Appendix B · Captured pytest output

The progress markers are joined across console reads. The failure bodies and final counts follow.

### Flag off

```text
..F...........F...........................F.... [ 42%]
.F..F..................F...........F.F................ [ 90%]
..........                                                               [100%]
================================== FAILURES ===================================
___________________________ AssetUsage.test_sheets ____________________________

self = <tests.test_asset_usage.AssetUsage testMethod=test_sheets>

    def test_sheets(self):
        for path in art.RUNTIME_SHEETS:
            self.assertTrue((art.ROOT / path).is_file(), path)
        for clips in art.STRIPS.values():
            for path, w, h, count in clips.values():
                image = pygame.image.load(art.ROOT / path)
                self.assertEqual(image.get_size(), (w * count, h), path)
        for skin, (path, (w,h), rows, clips) in art.DIRECTIONAL.items():
            cols, lines = art.GRID_SIZE[skin]
            self.assertEqual(pygame.image.load(path).get_size(), (cols*w, lines*h))
            self.assertEqual(len(set(rows)), 8 if skin=="ravager" else 4)
            for start, count in clips.values():
                self.assertGreater(count, 0)
                for row in rows:
                    self.assertLessEqual(row + (start+count-1)//cols, lines-1)
        w,h,n,rows = art.KNIGHT_GRID
>       for path, size in [(art.GATE,(160,59)), (art.MOSS,(576,384)), (art.ATLAS,(320,320)), (art.TOWER,(512,384)),
                            ^^^^^^^^
                           (art.CASTLE,(2560,416)),
                           *((p,(w*n,h*rows)) for p in art.KNIGHT_FILES.values())]:
E                          AttributeError: module 'last_echo.assets_config' has no attribute 'GATE'. Did you mean: 'SLATE'?

tests\test_asset_usage.py:28: AttributeError
________________________ CueTests.test_hue_separation _________________________

self = <tests.test_cues.CueTests testMethod=test_hue_separation>

    def test_hue_separation(self):
        for a,b in itertools.combinations(CUES,2):
            for x,y in itertools.product(CUES[a],CUES[b]):
                h,s,_ = colorsys.rgb_to_hsv(*x)
                k,t,_ = colorsys.rgb_to_hsv(*y)
                if min(s,t) > .05:
>                   self.assertGreater(min(abs(h-k),1-abs(h-k))*360,9,(a,b,x,y))
E                   AssertionError: 0.0 not greater than 9 : ('damage', 'protected', (204, 228, 232), (204, 228, 232))

tests\test_cues.py:14: AssertionError
_____________________ RoomBot.test_roles (role='courier') _____________________

self = <tests.test_echo_mind.RoomBot testMethod=test_roles>

    def test_roles(self):
        for kind in ACTORS:
            with self.subTest(role=kind):
                g = arena(kind)
                pair = g.enemies[:]
                warnings = {}
                recoveries = set()
                moved = set()
                hits = 0
                stacked = 0
                original = g.take_hit
                def check_hit(source,damage):
                    nonlocal hits
                    self.assertTrue(any(e.kind==source and e.attack_phase=="attack" and
                                        warnings.get(e,0)>=int(60*ATTACK_PROFILES[source][0])-1
                                        for e in g.enemies))
                    hits += 1
                    original(source,damage)
                g.take_hit = check_hit
                for i in range(360):
                    g.player.health = 100
                    old = {e:(e.x,e.y) for e in g.enemies}
                    g.update_enemies(1/60)
                    for e in old:
                        self.assertLess(math.dist(old[e],(e.x,e.y)),.23)
                        if math.dist((e.start_x,e.start_y),(e.x,e.y))>.45:
                            moved.add(e)
                        if e.attack_phase=="windup":
                            warnings[e] = warnings.get(e,0)+1
                        if e.attack_phase=="recover":
                            recoveries.add(e)
                            warnings[e] = 0
                    a,b = pair
                    stacked = stacked+1 if math.hypot(a.x-b.x,a.y-b.y)<.2 else 0
                    self.assertLess(stacked,12)
                self.assertTrue(all(e in moved for e in pair))
                if kind!="stag":
>                   self.assertGreater(hits,0)
E                   AssertionError: 0 not greater than 0

tests\test_echo_mind.py:61: AssertionError
___________ TemplateTests.test_each_template_stamps_in_sample_seeds ___________

self = <tests.test_last_echo.TemplateTests testMethod=test_each_template_stamps_in_sample_seeds>

    def test_each_template_stamps_in_sample_seeds(self):
        template_waves = {"foundry": 3, "reactor": 7, "depot": 13,
                          "killbox": 17, "boss": 10}
        seen = set()
        for key, wave in template_waves.items():
            for seed in range(5):
                gen = MapGenerator(GeneratorConfig(
                    room_count=rooms_for_wave(wave), wave=wave))
                gen.generate(seed)
                for (_rid, stamped_key, _ori, _placed) in gen.stamped:
                    if stamped_key == key:
                        seen.add(key)
>       self.assertEqual(seen, set(template_waves))
E       AssertionError: Items in the second set but not the first:
E       'depot'
E       'foundry'
E       'reactor'
E       'killbox'

tests\test_last_echo.py:236: AssertionError
------------------------------ Captured log call ------------------------------
WARNING  last_echo.mapgen:mapgen.py:1101 seed 0 room 0: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 0 room 2: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 2 room 0: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 2 room 1: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 2 room 2: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 4 room 2: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 0 room 1: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 1 room 4: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 1 room 6: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 2 room 4: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 2 room 7: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 3 room 1: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 3 room 4: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 3 room 5: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 3 room 6: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 4 room 2: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 4 room 6: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 4 room 7: template stacks failed validation in all orientations; fell back to an EMPTY room
_______ TemplateTests.test_native_room_minimum_and_iterable_generation ________

self = <tests.test_last_echo.TemplateTests testMethod=test_native_room_minimum_and_iterable_generation>

    def test_native_room_minimum_and_iterable_generation(self):
        for wave in (3, 7, 13, 17, 10):
            gen = MapGenerator(GeneratorConfig(
                room_count=rooms_for_wave(wave), wave=wave))
            gen.generate(42)
            for room in gen.rooms:
                if room.room_type in ("arena", "boss"):
>                   self.assertGreaterEqual(room.w, 18)
E                   AssertionError: 12 not greater than or equal to 18

tests\test_last_echo.py:267: AssertionError
------------------------------ Captured log call ------------------------------
WARNING  last_echo.mapgen:mapgen.py:1101 seed 42 room 0: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 42 room 1: template cross failed validation in all orientations; fell back to an EMPTY room
____________________ TemplateTests.test_template_for_wave _____________________

self = <tests.test_last_echo.TemplateTests testMethod=test_template_for_wave>

    def test_template_for_wave(self):
        self.assertEqual(template_for_wave(1, "arena"), "foundry")
        self.assertEqual(template_for_wave(5, "boss"), "boss")
>       self.assertIsNone(template_for_wave(5, "arena"))
E       AssertionError: 'stacks' is not None

tests\test_last_echo.py:195: AssertionError
______________ StepZeroTests.test_boss_template_every_fifth_wave ______________

self = <tests.test_last_echo_step0.StepZeroTests testMethod=test_boss_template_every_fifth_wave>

    def test_boss_template_every_fifth_wave(self):
        for wave in (5, 10, 15, 20, 25, 30):
            self.assertEqual(template_for_wave(wave, "boss"), "boss")
>           self.assertIsNone(template_for_wave(wave, "arena"))
E           AssertionError: 'stacks' is not None

tests\test_last_echo_step0.py:43: AssertionError
______________________________ Rework.test_light ______________________________

self = <tests.test_rework.Rework testMethod=test_light>

    def test_light(self):
>       self.assertEqual(g.vignette().get_size(),(1280,800))
E       AssertionError: Tuples differ: (640, 400) != (1280, 800)
E
E       First differing element 0:
E       640
E       1280
E
E       - (640, 400)
E       + (1280, 800)

tests\test_rework.py:48: AssertionError
_____________________________ Rework.test_replay ______________________________

self = <tests.test_rework.Rework testMethod=test_replay>

    def test_replay(self):
        game = g.Game(42)
        def replay():
            p = game.player = g.Player(*game.generator.spawn)
            trace = []
            for i in range(90):
                game.update_player(1/60, (0, 0), i in (0, 24, 60),
                                   (p.x-1, p.y-1), i == 60)
                trace.append((g.hunter_state(p), g.hunter_frame(p), p.left))
            return trace
>       baseline = replay()
                   ^^^^^^^^

tests\test_rework.py:16:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

    def replay():
        p = game.player = g.Player(*game.generator.spawn)
        trace = []
        for i in range(90):
            game.update_player(1/60, (0, 0), i in (0, 24, 60),
                               (p.x-1, p.y-1), i == 60)
>           trace.append((g.hunter_state(p), g.hunter_frame(p), p.left))
                          ^^^^^^^^^^^^^^
E           AttributeError: module 'last_echo_game' has no attribute 'hunter_state'

tests\test_rework.py:14: AttributeError
=========================== short test summary info ===========================
FAILED tests/test_asset_usage.py::AssetUsage::test_sheets - AttributeError: m...
FAILED tests/test_cues.py::CueTests::test_hue_separation - AssertionError: 0....
SUBFAILED(role='courier') tests/test_echo_mind.py::RoomBot::test_roles - Asse...
FAILED tests/test_last_echo.py::TemplateTests::test_each_template_stamps_in_sample_seeds
FAILED tests/test_last_echo.py::TemplateTests::test_native_room_minimum_and_iterable_generation
FAILED tests/test_last_echo.py::TemplateTests::test_template_for_wave - Asser...
FAILED tests/test_last_echo_step0.py::StepZeroTests::test_boss_template_every_fifth_wave
FAILED tests/test_rework.py::Rework::test_light - AssertionError: Tuples diff...
FAILED tests/test_rework.py::Rework::test_replay - AttributeError: module 'la...
9 failed, 103 passed, 114 subtests passed in 71.44s (0:01:11)
```

### Steel

```text
..F...........F...........................F.... [ 42%]
.F..F..................F...........F.F................ [ 90%]
..........                                                               [100%]
================================== FAILURES ===================================
___________________________ AssetUsage.test_sheets ____________________________

self = <tests.test_asset_usage.AssetUsage testMethod=test_sheets>

    def test_sheets(self):
        for path in art.RUNTIME_SHEETS:
            self.assertTrue((art.ROOT / path).is_file(), path)
        for clips in art.STRIPS.values():
            for path, w, h, count in clips.values():
                image = pygame.image.load(art.ROOT / path)
                self.assertEqual(image.get_size(), (w * count, h), path)
        for skin, (path, (w,h), rows, clips) in art.DIRECTIONAL.items():
            cols, lines = art.GRID_SIZE[skin]
            self.assertEqual(pygame.image.load(path).get_size(), (cols*w, lines*h))
            self.assertEqual(len(set(rows)), 8 if skin=="ravager" else 4)
            for start, count in clips.values():
                self.assertGreater(count, 0)
                for row in rows:
                    self.assertLessEqual(row + (start+count-1)//cols, lines-1)
        w,h,n,rows = art.KNIGHT_GRID
>       for path, size in [(art.GATE,(160,59)), (art.MOSS,(576,384)), (art.ATLAS,(320,320)), (art.TOWER,(512,384)),
                            ^^^^^^^^
                           (art.CASTLE,(2560,416)),
                           *((p,(w*n,h*rows)) for p in art.KNIGHT_FILES.values())]:
E                          AttributeError: module 'last_echo.assets_config' has no attribute 'GATE'. Did you mean: 'SLATE'?

tests\test_asset_usage.py:28: AttributeError
________________________ CueTests.test_hue_separation _________________________

self = <tests.test_cues.CueTests testMethod=test_hue_separation>

    def test_hue_separation(self):
        for a,b in itertools.combinations(CUES,2):
            for x,y in itertools.product(CUES[a],CUES[b]):
                h,s,_ = colorsys.rgb_to_hsv(*x)
                k,t,_ = colorsys.rgb_to_hsv(*y)
                if min(s,t) > .05:
>                   self.assertGreater(min(abs(h-k),1-abs(h-k))*360,9,(a,b,x,y))
E                   AssertionError: 0.0 not greater than 9 : ('damage', 'protected', (204, 228, 232), (204, 228, 232))

tests\test_cues.py:14: AssertionError
_____________________ RoomBot.test_roles (role='courier') _____________________

self = <tests.test_echo_mind.RoomBot testMethod=test_roles>

    def test_roles(self):
        for kind in ACTORS:
            with self.subTest(role=kind):
                g = arena(kind)
                pair = g.enemies[:]
                warnings = {}
                recoveries = set()
                moved = set()
                hits = 0
                stacked = 0
                original = g.take_hit
                def check_hit(source,damage):
                    nonlocal hits
                    self.assertTrue(any(e.kind==source and e.attack_phase=="attack" and
                                        warnings.get(e,0)>=int(60*ATTACK_PROFILES[source][0])-1
                                        for e in g.enemies))
                    hits += 1
                    original(source,damage)
                g.take_hit = check_hit
                for i in range(360):
                    g.player.health = 100
                    old = {e:(e.x,e.y) for e in g.enemies}
                    g.update_enemies(1/60)
                    for e in old:
                        self.assertLess(math.dist(old[e],(e.x,e.y)),.23)
                        if math.dist((e.start_x,e.start_y),(e.x,e.y))>.45:
                            moved.add(e)
                        if e.attack_phase=="windup":
                            warnings[e] = warnings.get(e,0)+1
                        if e.attack_phase=="recover":
                            recoveries.add(e)
                            warnings[e] = 0
                    a,b = pair
                    stacked = stacked+1 if math.hypot(a.x-b.x,a.y-b.y)<.2 else 0
                    self.assertLess(stacked,12)
                self.assertTrue(all(e in moved for e in pair))
                if kind!="stag":
>                   self.assertGreater(hits,0)
E                   AssertionError: 0 not greater than 0

tests\test_echo_mind.py:61: AssertionError
___________ TemplateTests.test_each_template_stamps_in_sample_seeds ___________

self = <tests.test_last_echo.TemplateTests testMethod=test_each_template_stamps_in_sample_seeds>

    def test_each_template_stamps_in_sample_seeds(self):
        template_waves = {"foundry": 3, "reactor": 7, "depot": 13,
                          "killbox": 17, "boss": 10}
        seen = set()
        for key, wave in template_waves.items():
            for seed in range(5):
                gen = MapGenerator(GeneratorConfig(
                    room_count=rooms_for_wave(wave), wave=wave))
                gen.generate(seed)
                for (_rid, stamped_key, _ori, _placed) in gen.stamped:
                    if stamped_key == key:
                        seen.add(key)
>       self.assertEqual(seen, set(template_waves))
E       AssertionError: Items in the second set but not the first:
E       'foundry'
E       'depot'
E       'killbox'
E       'reactor'

tests\test_last_echo.py:236: AssertionError
------------------------------ Captured log call ------------------------------
WARNING  last_echo.mapgen:mapgen.py:1101 seed 0 room 0: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 0 room 2: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 2 room 0: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 2 room 1: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 2 room 2: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 4 room 2: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 0 room 1: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 1 room 4: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 1 room 6: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 2 room 4: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 2 room 7: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 3 room 1: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 3 room 4: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 3 room 5: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 3 room 6: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 4 room 2: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 4 room 6: template stacks failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 4 room 7: template stacks failed validation in all orientations; fell back to an EMPTY room
_______ TemplateTests.test_native_room_minimum_and_iterable_generation ________

self = <tests.test_last_echo.TemplateTests testMethod=test_native_room_minimum_and_iterable_generation>

    def test_native_room_minimum_and_iterable_generation(self):
        for wave in (3, 7, 13, 17, 10):
            gen = MapGenerator(GeneratorConfig(
                room_count=rooms_for_wave(wave), wave=wave))
            gen.generate(42)
            for room in gen.rooms:
                if room.room_type in ("arena", "boss"):
>                   self.assertGreaterEqual(room.w, 18)
E                   AssertionError: 12 not greater than or equal to 18

tests\test_last_echo.py:267: AssertionError
------------------------------ Captured log call ------------------------------
WARNING  last_echo.mapgen:mapgen.py:1101 seed 42 room 0: template cross failed validation in all orientations; fell back to an EMPTY room
WARNING  last_echo.mapgen:mapgen.py:1101 seed 42 room 1: template cross failed validation in all orientations; fell back to an EMPTY room
____________________ TemplateTests.test_template_for_wave _____________________

self = <tests.test_last_echo.TemplateTests testMethod=test_template_for_wave>

    def test_template_for_wave(self):
        self.assertEqual(template_for_wave(1, "arena"), "foundry")
        self.assertEqual(template_for_wave(5, "boss"), "boss")
>       self.assertIsNone(template_for_wave(5, "arena"))
E       AssertionError: 'stacks' is not None

tests\test_last_echo.py:195: AssertionError
______________ StepZeroTests.test_boss_template_every_fifth_wave ______________

self = <tests.test_last_echo_step0.StepZeroTests testMethod=test_boss_template_every_fifth_wave>

    def test_boss_template_every_fifth_wave(self):
        for wave in (5, 10, 15, 20, 25, 30):
            self.assertEqual(template_for_wave(wave, "boss"), "boss")
>           self.assertIsNone(template_for_wave(wave, "arena"))
E           AssertionError: 'stacks' is not None

tests\test_last_echo_step0.py:43: AssertionError
______________________________ Rework.test_light ______________________________

self = <tests.test_rework.Rework testMethod=test_light>

    def test_light(self):
>       self.assertEqual(g.vignette().get_size(),(1280,800))
E       AssertionError: Tuples differ: (640, 400) != (1280, 800)
E
E       First differing element 0:
E       640
E       1280
E
E       - (640, 400)
E       + (1280, 800)

tests\test_rework.py:48: AssertionError
_____________________________ Rework.test_replay ______________________________

self = <tests.test_rework.Rework testMethod=test_replay>

    def test_replay(self):
        game = g.Game(42)
        def replay():
            p = game.player = g.Player(*game.generator.spawn)
            trace = []
            for i in range(90):
                game.update_player(1/60, (0, 0), i in (0, 24, 60),
                                   (p.x-1, p.y-1), i == 60)
                trace.append((g.hunter_state(p), g.hunter_frame(p), p.left))
            return trace
>       baseline = replay()
                   ^^^^^^^^

tests\test_rework.py:16:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

    def replay():
        p = game.player = g.Player(*game.generator.spawn)
        trace = []
        for i in range(90):
            game.update_player(1/60, (0, 0), i in (0, 24, 60),
                               (p.x-1, p.y-1), i == 60)
>           trace.append((g.hunter_state(p), g.hunter_frame(p), p.left))
                          ^^^^^^^^^^^^^^
E           AttributeError: module 'last_echo_game' has no attribute 'hunter_state'

tests\test_rework.py:14: AttributeError
=========================== short test summary info ===========================
FAILED tests/test_asset_usage.py::AssetUsage::test_sheets - AttributeError: m...
FAILED tests/test_cues.py::CueTests::test_hue_separation - AssertionError: 0....
SUBFAILED(role='courier') tests/test_echo_mind.py::RoomBot::test_roles - Asse...
FAILED tests/test_last_echo.py::TemplateTests::test_each_template_stamps_in_sample_seeds
FAILED tests/test_last_echo.py::TemplateTests::test_native_room_minimum_and_iterable_generation
FAILED tests/test_last_echo.py::TemplateTests::test_template_for_wave - Asser...
FAILED tests/test_last_echo_step0.py::StepZeroTests::test_boss_template_every_fifth_wave
FAILED tests/test_rework.py::Rework::test_light - AssertionError: Tuples diff...
FAILED tests/test_rework.py::Rework::test_replay - AttributeError: module 'la...
9 failed, 103 passed, 114 subtests passed in 72.67s (0:01:12)
```

## Appendix C · git diff --stat 5ad5159 HEAD

```text
 assets/steel_archive/enemies/fork_scout_idle.png   |  Bin 0 -> 2263 bytes
 .../steel_archive/enemies/fork_scout_idle_2x.png   |  Bin 0 -> 4180 bytes
 assets/steel_archive/enemies/fork_scout_windup.png |  Bin 0 -> 2184 bytes
 .../steel_archive/enemies/fork_scout_windup_2x.png |  Bin 0 -> 4041 bytes
 assets/steel_archive/icons/dash.png                |  Bin 0 -> 192 bytes
 assets/steel_archive/icons/edge.png                |  Bin 0 -> 250 bytes
 assets/steel_archive/icons/health.png              |  Bin 0 -> 235 bytes
 assets/steel_archive/icons/laminate.png            |  Bin 0 -> 252 bytes
 assets/steel_archive/icons/magnet.png              |  Bin 0 -> 204 bytes
 assets/steel_archive/icons/resonance.png           |  Bin 0 -> 299 bytes
 assets/steel_archive/icons/slipstream.png          |  Bin 0 -> 210 bytes
 assets/steel_archive/icons/speed.png               |  Bin 0 -> 259 bytes
 assets/steel_archive/loot/access_key.png           |  Bin 0 -> 407 bytes
 assets/steel_archive/loot/access_key_2x.png        |  Bin 0 -> 519 bytes
 assets/steel_archive/loot/charge_cell.png          |  Bin 0 -> 448 bytes
 assets/steel_archive/loot/charge_cell_2x.png       |  Bin 0 -> 583 bytes
 assets/steel_archive/loot/repair_kit.png           |  Bin 0 -> 489 bytes
 assets/steel_archive/loot/repair_kit_2x.png        |  Bin 0 -> 611 bytes
 assets/steel_archive/loot/salvage_coin.png         |  Bin 0 -> 419 bytes
 assets/steel_archive/loot/salvage_coin_2x.png      |  Bin 0 -> 548 bytes
 assets/steel_archive/manifest.json                 | 6023 ++++++++++++++++++++
 assets/steel_archive/player/halo.png               |  Bin 0 -> 420 bytes
 assets/steel_archive/player/halo_2x.png            |  Bin 0 -> 536 bytes
 assets/steel_archive/player/service_unit_cut_1.png |  Bin 0 -> 7292 bytes
 .../steel_archive/player/service_unit_cut_1_2x.png |  Bin 0 -> 10089 bytes
 assets/steel_archive/player/service_unit_cut_2.png |  Bin 0 -> 7691 bytes
 .../steel_archive/player/service_unit_cut_2_2x.png |  Bin 0 -> 10477 bytes
 assets/steel_archive/player/service_unit_dash.png  |  Bin 0 -> 5748 bytes
 .../steel_archive/player/service_unit_dash_2x.png  |  Bin 0 -> 7911 bytes
 .../player/service_unit_dash_strike.png            |  Bin 0 -> 7215 bytes
 .../player/service_unit_dash_strike_2x.png         |  Bin 0 -> 9798 bytes
 assets/steel_archive/player/service_unit_death.png |  Bin 0 -> 9830 bytes
 .../steel_archive/player/service_unit_death_2x.png |  Bin 0 -> 13906 bytes
 .../steel_archive/player/service_unit_finisher.png |  Bin 0 -> 10639 bytes
 .../player/service_unit_finisher_2x.png            |  Bin 0 -> 14969 bytes
 assets/steel_archive/player/service_unit_hurt.png  |  Bin 0 -> 4284 bytes
 .../steel_archive/player/service_unit_hurt_2x.png  |  Bin 0 -> 7051 bytes
 assets/steel_archive/player/service_unit_idle.png  |  Bin 0 -> 4959 bytes
 .../steel_archive/player/service_unit_idle_2x.png  |  Bin 0 -> 7169 bytes
 .../steel_archive/player/service_unit_revive.png   |  Bin 0 -> 7993 bytes
 .../player/service_unit_revive_2x.png              |  Bin 0 -> 11439 bytes
 assets/steel_archive/player/service_unit_run.png   |  Bin 0 -> 8229 bytes
 .../steel_archive/player/service_unit_run_2x.png   |  Bin 0 -> 11332 bytes
 assets/steel_archive/player/service_unit_spawn.png |  Bin 0 -> 8287 bytes
 .../steel_archive/player/service_unit_spawn_2x.png |  Bin 0 -> 12337 bytes
 assets/steel_archive/ui/button.png                 |  Bin 0 -> 319 bytes
 assets/steel_archive/ui/font.png                   |  Bin 0 -> 1175 bytes
 assets/steel_archive/ui/font_2x.png                |  Bin 0 -> 1460 bytes
 assets/steel_archive/ui/panel.png                  |  Bin 0 -> 149 bytes
 assets/steel_archive/ui/reticle.png                |  Bin 0 -> 396 bytes
 assets/steel_archive/weapons/capacitor_blade.png   |  Bin 0 -> 2122 bytes
 .../steel_archive/weapons/capacitor_blade_2x.png   |  Bin 0 -> 4088 bytes
 .../weapons/capacitor_blade_master.png             |  Bin 0 -> 268 bytes
 assets/steel_archive/weapons/cut_1.png             |  Bin 0 -> 12286 bytes
 assets/steel_archive/weapons/cut_1_2x.png          |  Bin 0 -> 25472 bytes
 assets/steel_archive/weapons/cut_2.png             |  Bin 0 -> 12334 bytes
 assets/steel_archive/weapons/cut_2_2x.png          |  Bin 0 -> 25385 bytes
 assets/steel_archive/weapons/dash.png              |  Bin 0 -> 14367 bytes
 assets/steel_archive/weapons/dash_2x.png           |  Bin 0 -> 32767 bytes
 assets/steel_archive/weapons/energized.png         |  Bin 0 -> 3231 bytes
 assets/steel_archive/weapons/energized_2x.png      |  Bin 0 -> 5557 bytes
 assets/steel_archive/weapons/finish.png            |  Bin 0 -> 18891 bytes
 assets/steel_archive/weapons/finish_2x.png         |  Bin 0 -> 41470 bytes
 assets/steel_archive/weapons/flash.png             |  Bin 0 -> 3303 bytes
 assets/steel_archive/weapons/flash_2x.png          |  Bin 0 -> 5035 bytes
 assets/steel_archive/weapons/forearm.png           |  Bin 0 -> 454 bytes
 assets/steel_archive/weapons/forearm_2x.png        |  Bin 0 -> 575 bytes
 assets/steel_archive/weapons/guard.png             |  Bin 0 -> 4317 bytes
 assets/steel_archive/weapons/guard_2x.png          |  Bin 0 -> 7265 bytes
 assets/steel_archive/weapons/spark.png             |  Bin 0 -> 5496 bytes
 assets/steel_archive/weapons/spark_2x.png          |  Bin 0 -> 7993 bytes
 assets/steel_archive/world/bulkhead.png            |  Bin 0 -> 2834 bytes
 assets/steel_archive/world/bulkhead_2x.png         |  Bin 0 -> 5023 bytes
 assets/steel_archive/world/contact_shadow.png      |  Bin 0 -> 252 bytes
 assets/steel_archive/world/contact_shadow_2x.png   |  Bin 0 -> 370 bytes
 assets/steel_archive/world/shutter.png             |  Bin 0 -> 5348 bytes
 assets/steel_archive/world/shutter_2x.png          |  Bin 0 -> 8510 bytes
 assets/steel_archive/world/tread.png               |  Bin 0 -> 1198 bytes
 assets/steel_archive/world/tread_2x.png            |  Bin 0 -> 1781 bytes
 docs/ASSET_PLAN.md                                 |  279 +
 docs/art_gallery/README.md                         |   36 +
 docs/art_gallery/audit.txt                         |    9 +
 docs/art_gallery/contacts/access_key_4x.png        |  Bin 0 -> 1502 bytes
 docs/art_gallery/contacts/charge_cell_4x.png       |  Bin 0 -> 1611 bytes
 docs/art_gallery/contacts/repair_kit_4x.png        |  Bin 0 -> 1565 bytes
 docs/art_gallery/contacts/shutter_4x.png           |  Bin 0 -> 16141 bytes
 docs/art_gallery/engine/silhouettes.png            |  Bin 0 -> 3635 bytes
 docs/art_gallery/engine/wave_0000.png              |  Bin 0 -> 34952 bytes
 docs/art_gallery/engine/wave_0000_gray.png         |  Bin 0 -> 17399 bytes
 docs/art_gallery/engine/wave_0116.png              |  Bin 0 -> 37361 bytes
 docs/art_gallery/engine/wave_0116_gray.png         |  Bin 0 -> 18798 bytes
 docs/art_gallery/engine/wave_0164.png              |  Bin 0 -> 35276 bytes
 docs/art_gallery/engine/wave_0164_gray.png         |  Bin 0 -> 17986 bytes
 docs/art_gallery/engine/wave_0188.png              |  Bin 0 -> 35608 bytes
 docs/art_gallery/engine/wave_0188_gray.png         |  Bin 0 -> 18288 bytes
 docs/art_gallery/engine/wave_0372.png              |  Bin 0 -> 19424 bytes
 docs/art_gallery/engine/wave_0372_gray.png         |  Bin 0 -> 10573 bytes
 docs/art_gallery/icons_gray.png                    |  Bin 0 -> 5752 bytes
 docs/art_gallery/p2_gray.png                       |  Bin 0 -> 11532 bytes
 docs/art_gallery/p2_native.png                     |  Bin 0 -> 11974 bytes
 docs/art_gallery/p2_unwired.png                    |  Bin 0 -> 17443 bytes
 docs/batch_1/README.md                             |   42 +
 docs/batch_1/audit.txt                             |   19 +
 docs/batch_1/contacts/capacitor_blade_4x.png       |  Bin 0 -> 6870 bytes
 .../batch_1/contacts/capacitor_blade_master_4x.png |  Bin 0 -> 1445 bytes
 docs/batch_1/contacts/cut_1_4x.png                 |  Bin 0 -> 69653 bytes
 docs/batch_1/contacts/cut_2_4x.png                 |  Bin 0 -> 69625 bytes
 docs/batch_1/contacts/dash_4x.png                  |  Bin 0 -> 89249 bytes
 docs/batch_1/contacts/energized_4x.png             |  Bin 0 -> 13902 bytes
 docs/batch_1/contacts/finish_4x.png                |  Bin 0 -> 115016 bytes
 docs/batch_1/contacts/flash_4x.png                 |  Bin 0 -> 16061 bytes
 docs/batch_1/contacts/forearm_4x.png               |  Bin 0 -> 1992 bytes
 docs/batch_1/contacts/guard_4x.png                 |  Bin 0 -> 19187 bytes
 docs/batch_1/contacts/halo_4x.png                  |  Bin 0 -> 1527 bytes
 docs/batch_1/contacts/service_unit_cut_1_4x.png    |  Bin 0 -> 16946 bytes
 docs/batch_1/contacts/service_unit_cut_2_4x.png    |  Bin 0 -> 18080 bytes
 docs/batch_1/contacts/service_unit_dash_4x.png     |  Bin 0 -> 12510 bytes
 .../contacts/service_unit_dash_strike_4x.png       |  Bin 0 -> 16559 bytes
 docs/batch_1/contacts/service_unit_death_4x.png    |  Bin 0 -> 27423 bytes
 docs/batch_1/contacts/service_unit_finisher_4x.png |  Bin 0 -> 26364 bytes
 docs/batch_1/contacts/service_unit_hurt_4x.png     |  Bin 0 -> 11839 bytes
 docs/batch_1/contacts/service_unit_idle_4x.png     |  Bin 0 -> 12242 bytes
 docs/batch_1/contacts/service_unit_revive_4x.png   |  Bin 0 -> 24054 bytes
 docs/batch_1/contacts/service_unit_run_4x.png      |  Bin 0 -> 19550 bytes
 docs/batch_1/contacts/service_unit_spawn_4x.png    |  Bin 0 -> 23594 bytes
 docs/batch_1/contacts/spark_4x.png                 |  Bin 0 -> 19989 bytes
 docs/batch_1/cut_1.png                             |  Bin 0 -> 34861 bytes
 docs/batch_1/cut_1_gray.png                        |  Bin 0 -> 17482 bytes
 docs/batch_1/cut_2.png                             |  Bin 0 -> 34940 bytes
 docs/batch_1/cut_2_gray.png                        |  Bin 0 -> 17510 bytes
 docs/batch_1/dash.png                              |  Bin 0 -> 34805 bytes
 docs/batch_1/dash_gray.png                         |  Bin 0 -> 17424 bytes
 docs/batch_1/dash_strike.png                       |  Bin 0 -> 34964 bytes
 docs/batch_1/dash_strike_gray.png                  |  Bin 0 -> 17529 bytes
 docs/batch_1/death.png                             |  Bin 0 -> 34384 bytes
 docs/batch_1/death_gray.png                        |  Bin 0 -> 17193 bytes
 docs/batch_1/guard.png                             |  Bin 0 -> 34904 bytes
 docs/batch_1/guard_gray.png                        |  Bin 0 -> 17476 bytes
 docs/batch_1/halo.png                              |  Bin 0 -> 34801 bytes
 docs/batch_1/halo_gray.png                         |  Bin 0 -> 17446 bytes
 docs/batch_1/hurt.png                              |  Bin 0 -> 34602 bytes
 docs/batch_1/hurt_gray.png                         |  Bin 0 -> 17313 bytes
 docs/batch_1/idle.png                              |  Bin 0 -> 34744 bytes
 docs/batch_1/idle_gray.png                         |  Bin 0 -> 17402 bytes
 docs/batch_1/lineup.png                            |  Bin 0 -> 13093 bytes
 docs/batch_1/lineup_4x.png                         |  Bin 0 -> 30854 bytes
 docs/batch_1/lineup_gray.png                       |  Bin 0 -> 8353 bytes
 docs/batch_1/revive.png                            |  Bin 0 -> 34586 bytes
 docs/batch_1/revive_gray.png                       |  Bin 0 -> 17284 bytes
 docs/batch_1/run.png                               |  Bin 0 -> 34689 bytes
 docs/batch_1/run_gray.png                          |  Bin 0 -> 17373 bytes
 docs/batch_1/silhouettes.png                       |  Bin 0 -> 3635 bytes
 docs/batch_1/spawn.png                             |  Bin 0 -> 34801 bytes
 docs/batch_1/spawn_gray.png                        |  Bin 0 -> 17315 bytes
 docs/batch_1/sweeps.png                            |  Bin 0 -> 31862 bytes
 docs/batch_1/wave_0000.png                         |  Bin 0 -> 34952 bytes
 docs/batch_1/wave_0000_gray.png                    |  Bin 0 -> 17399 bytes
 docs/batch_1/wave_0116.png                         |  Bin 0 -> 37361 bytes
 docs/batch_1/wave_0116_gray.png                    |  Bin 0 -> 18798 bytes
 docs/batch_1/wave_0164.png                         |  Bin 0 -> 35276 bytes
 docs/batch_1/wave_0164_gray.png                    |  Bin 0 -> 17986 bytes
 docs/batch_1/wave_0188.png                         |  Bin 0 -> 35608 bytes
 docs/batch_1/wave_0188_gray.png                    |  Bin 0 -> 18288 bytes
 docs/batch_1/wave_0372.png                         |  Bin 0 -> 19424 bytes
 docs/batch_1/wave_0372_gray.png                    |  Bin 0 -> 10573 bytes
 docs/engine_test/README.md                         |   35 +
 docs/engine_test/audit.txt                         |   15 +
 docs/engine_test/coin.png                          |  Bin 0 -> 50910 bytes
 docs/engine_test/default.png                       |  Bin 0 -> 50744 bytes
 docs/engine_test/grayscale.png                     |  Bin 0 -> 23987 bytes
 docs/engine_test/shop.png                          |  Bin 0 -> 24322 bytes
 docs/engine_test/swing_000.png                     |  Bin 0 -> 50659 bytes
 docs/engine_test/swing_045.png                     |  Bin 0 -> 50199 bytes
 docs/engine_test/swing_090.png                     |  Bin 0 -> 50763 bytes
 docs/engine_test/swing_135.png                     |  Bin 0 -> 50950 bytes
 docs/engine_test/swing_180.png                     |  Bin 0 -> 50606 bytes
 docs/engine_test/swing_225.png                     |  Bin 0 -> 50453 bytes
 docs/engine_test/swing_270.png                     |  Bin 0 -> 50375 bytes
 docs/engine_test/swing_315.png                     |  Bin 0 -> 51114 bytes
 docs/engine_test/zoom_1.png                        |  Bin 0 -> 50744 bytes
 docs/engine_test/zoom_2.png                        |  Bin 0 -> 46987 bytes
 docs/style_test/bulkhead_4x.png                    |  Bin 0 -> 11419 bytes
 docs/style_test/button_4x.png                      |  Bin 0 -> 1282 bytes
 docs/style_test/capacitor_blade_4x.png             |  Bin 0 -> 6870 bytes
 docs/style_test/capacitor_blade_master_4x.png      |  Bin 0 -> 1445 bytes
 docs/style_test/contact_shadow_4x.png              |  Bin 0 -> 1492 bytes
 docs/style_test/cut_1_4x.png                       |  Bin 0 -> 70504 bytes
 docs/style_test/edge_4x.png                        |  Bin 0 -> 1301 bytes
 docs/style_test/font_4x.png                        |  Bin 0 -> 3888 bytes
 docs/style_test/fork_scout_idle_4x.png             |  Bin 0 -> 8182 bytes
 docs/style_test/fork_scout_windup_4x.png           |  Bin 0 -> 8086 bytes
 docs/style_test/panel_4x.png                       |  Bin 0 -> 1038 bytes
 docs/style_test/reticle_4x.png                     |  Bin 0 -> 1486 bytes
 docs/style_test/room_1x.png                        |  Bin 0 -> 12703 bytes
 docs/style_test/room_2x.png                        |  Bin 0 -> 22072 bytes
 docs/style_test/room_3x.png                        |  Bin 0 -> 31329 bytes
 docs/style_test/room_gray.png                      |  Bin 0 -> 7809 bytes
 docs/style_test/salvage_coin_4x.png                |  Bin 0 -> 1521 bytes
 docs/style_test/service_unit_idle_4x.png           |  Bin 0 -> 10300 bytes
 docs/style_test/service_unit_run_4x.png            |  Bin 0 -> 15718 bytes
 docs/style_test/tread_4x.png                       |  Bin 0 -> 3592 bytes
 docs/style_test/wall_strip.png                     |  Bin 0 -> 9949 bytes
 last_echo/machines.py                              |    4 +-
 last_echo/steel_art.py                             |  212 +
 last_echo_game.py                                  |  199 +-
 tests/test_service_art.py                          |   84 +
 tests/test_steel_art.py                            |   71 +
 tools/art/batch1_shots.py                          |  171 +
 tools/art/engine_shots.py                          |  137 +
 tools/art/generate.py                              |  464 ++
 tools/art/lint_assets.py                           |  129 +
 tools/art/p2_gallery.py                            |  115 +
 tools/art/preview.py                               |  144 +
 tools/art/sprites/blade.py                         |   78 +
 tools/art/sprites/p2.py                            |  261 +
 tools/art/sprites/service.py                       |  240 +
 216 files changed, 8712 insertions(+), 55 deletions(-)
```

## 9. Decision and open questions

The 80 absent rows, missing priority data on 34 sheets, incomplete scout and world variants, mixed rendering, unreadable warning frames, whole-scene palette failures and incomplete web staging prevent sign-off. The baseline failures persist. The tests identified no additional failing case. See §3 for every missing and partial row and §6 for the 15 weakest visuals.

- Is another branch or checkout intended to contain Batches 2–8?
- Should a missing priority field block approval when the art and live draw otherwise pass?
- Are the eight-angle 56×56 blade exports an approved permanent revision to the 32×12 master requirement?
- Should a sweep depict the upgraded attack boundary or remain a cosmetic accent?

**Exact next step.** Locate the intended Batch 2–8 revision and compare its manifest to e424a35 before commissioning duplicate assets. If this checkout is authoritative, resume Batch 2 with the second riveted tread, seam and hatch, then verify all eight floor variants in a seeded room. Leave the optional gallery assets unwired.

ALL 113 ROWS COMPLETE: NO
READY TO MERGE: NO — 80 missing rows, 22 partial rows and incomplete integration and web staging.
