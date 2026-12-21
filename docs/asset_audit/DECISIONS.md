# Decisions (owner-approved defaults; change freely)

## Direction
- Un-mask floor tiles; draw full cubes. Reduce the blue-grey grading; keep native tan/navy contrast, tint lightly per biome.
- Never play attack recovery frames backwards; hold the last pose.
- Scale sprites by integer factors with nearest-neighbor where possible, so pixel size stays consistent across enemies.

## Roster (art -> role)
- Stalker: Blood Monster (009-014). Fast pack unit.
- Brute: Demon (024-029). Slow, long telegraph.
- Ravager: becomes a caster/healer using Mage (067), 8 directions. Demon no longer reused.
- Ranger: Hallokin; use 074 for the cast. Check 078 ninth strip as projectile.
- Phantom: Shadeflit. Lunge attack (glow, dash, afterimages). Run frames reused.
- NEW Sentinel: Knight. Frontal shield block (ShieldBlock), spin attack with telegraph. Verify direction order first.
- NEW Pack hunter: Wolf (005). Howl summons 1-2 wolves, bite attack. Needs per-layer export.
- NEW Charger: Boar (003). Telegraph, straight-line charge.
- NEW Ambusher: Badger (002). Burrow/tunnel/unburrow with warning ring.
- NEW Treasure runner: Stag (004). Flees; bonus score and coins if killed in time.
- Boss: Wetlands boss. Use the long third-attack export (already live). Full 33-frame death at real speed.

## Biomes (proposal)
- Steel Archive: Knight, Mage, Hallokin, Brute.
- Ember Wilds: Wolf, Boar, Badger, Stag, Demon; trees on the edges.
- Void Marsh: Blood Monster, Shadeflit, Wetlands boss; Void Gate exit; moss floating islands.

## Hunter
- Pick attack clip by aim: side / up-screen / down-screen using 096-098 (or 121,123,125).
- Wire special dash (108) so it plays when intended.
- Compare the 15-frame attack (118) and 10-frame dash (120) against the current 3/4-frame clips. Screenshot both, keep the better one, keep the other behind a config flag.

## Props
- Tower is a live turret (idle/attack) that becomes ruined (slot 24) when destroyed. Remove the empty slots 6-7 from playback.
- Crates/barrels: new warm wood look, drawn in code. Must not look like stone.
- Void Gate (146) is the sector exit portal.
- Pack 3 (099/100) moss platforms: background parallax islands only.

## Housekeeping
- Keep all duplicate exports; do not delete.
- Licensing: no license files found. Before the repo or web build is made public, check each pack's original download page.

## Needs the owner's eye
- Knight direction order (verify in a screenshot).
- Whether the 15-frame Hunter attack looks consistent with the live art.

## Verified

- Starting state at 81df36c had eight active Hunter clips. Jump, mid-air, fall, both aerial attacks, idle-up and special dash had definitions but no live state. Preloading is not playback.
- The [direction board](after/directions.png) shows Knight idle, guard and spin, then Mage. Guard, sword sweep and cast direction indicate Knight rows E, SE, S, SW, W, NW, N, NE. Mage groups are S, SW, W, NW, N, SE, E, NE.
- [Hallokin row nine](hallokin_row9.png) starts with the entire pumpkin figure igniting and dissolving into trailing sparks. It is not a standalone projectile. Use the existing beam and forward cast 074.
- Tower cells are 64 by 96. Slots 6 and 7 are transparent. The continuous charge occupies 16–22. The alpha test also caught an empty slot at 23 and rubble is at 24. Gate 146 is one 160 by 59 arch. Pack 3 has hollow frames at the bottom, so the two solid moss ledges above them are better background silhouettes.

- [Hunter comparison](after/hunter_cuts.png) at native scale shows comparable body height but 118 translates across the canvas and 120 reverses direction halfway. Keep 105 and 119. COMPACT_HUNTER enables the older cuts with individual pivot corrections. A chained dash strike uses 108. Upward swings use 125 then 121, downward swings use 123. No free jumping.
- [Boss attack comparison](after/third_attack.png) shows the long set adds three spinning silhouettes and two lead-out frames. Keep 144/143/141 and let the authored end play forward. Other recoveries hold the last attack frame.

- [Same room before and after](after/depth.png). Full 32 by 32 cubes with depth-sorted chunks restore side faces. A first hue rotation made Archive stone pink. The final 32% RGB blend preserves native caps and navy sides. The closest door opens when a sector clears. Reaching it skips the remaining countdown. Automatic transition remains available.
