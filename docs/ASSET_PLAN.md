# Last Echo | Steel Archive asset plan

Planning only. Snapshot of local `plan-b-steel-archive` at `f727524` including the working copy of `last_echo_game.py`. This is a source audit and PNG header inspection. Visual risks below are inferred from the drawing paths, pending a screen review. No art, runtime changes or build were produced. G below means `last_echo_game.py`. Other Python file names are relative to `last_echo/` unless stated.

**First production decision.** Build a repair android with a separate sword and three distinct strikes. The local game currently chains **Attack1 → Attack3** or selects DashAttack. It still draws a gun. Budget for a future integration pass before approving animation timing.

## 1. What ships on screen today

### Coordinates and draw order

- G `init_display, present, pointer, main` and `iso_projection.py` use **640×400** internal pixels, a **1280×800** window, nearest 2× presentation and integer mouse division by two. Camera zoom is separate. `camera.py Camera.set_zoom, enter_overview` use default 1.25, clamp .15–5, and fit overview to content. A native 48×24 tile thus occupies 60×30 internal or 120×60 window pixels at startup.
- For grid (c,r), zoom z and camera offsets in zoomed pixels, `iso_projection.world_to_screen` gives **X = (c−r)24z − cam.x + 320**, **Y = (c+r)12z − cam.y + 200**. This projects the diamond's top. `render_projected_to_screen` rounds the world and offset terms separately. G `actor_foot_anchor` adds round(12z) to Y. `screen_to_map` uses a=(X−320+cam.x)/(24z), b=(Y−200+cam.y)/(12z), then ((a+b)/2,(b−a)/2). G `main` first subtracts 12z and adds 14z to mouse Y to aim from the arm, using the presented camera including shake when zoom matches.
- G `main, RenderMap.draw_cached_floor, build_render_queue, draw_scene, draw_render_item` draw space, optional islands, 256px floor chunks with foundations, traps/target rings and map dots. Next come walls, props, enemies, death snapshots and player in **one** queue. `render_queue.py RenderItem.sort_key` sorts ascending (column+row, layer, sequence), ties actor 0 → prop 1 → wall 2. Depth uses ground position, never sprite height. Enemy-only masks restore changed pixels under foreground geometry with a translucent silhouette. Player has no such pass. Legacy beams, effect circles, drops, atmosphere, debug, numbers/sparks, HUD and menus follow. Drops can appear over cover.
- G `Game.spawn_wave`, `assets_config.py ROSTERS, BIOMES`, `sprite_colors.py biome_for_wave` select Steel Archive 1–5, Ember Wilds 6–10 and Void Marsh 11–15. Cold pool is stalker/brute/ranger/sentinel/ravager, initially restricted. Ash uses drone/ram/brute/borer/courier. Dusk mixes all ten. Architect occupies the first spawn slot every fifth wave when placement succeeds. Elite is the second slot from wave 4. `templates.py template_for_wave` cycles foundry, reactor, depot, killbox, stacks, relay, cross, ring, vault, switchback, gallery and airlock, with a boss override for qualifying boss rooms. These are placement data, not twelve backgrounds. See `mapgen.py MapGenerator._stamp_templates`, `grid_flags.py stamp_template`, `collision.py cell_half_size` for footprints.

### Live inventory

Dimensions below are at z=1 unless stated. **C** = drawn by code, **F** = file crop, **F+C** = file modified in memory. A continuous primitive has no frame strip. Static entries have one pose and fixed orientation unless indicated. Sizes are canvases or requested targets, not measurements of opaque bounds.

#### Player, machines and boss

G `draw_player, draw_enemy, screen_facing` → `machines.py draw_unit, sprite, arm` and `enemy_visuals.py resolve_state, EnemyAnimations.update, draw_enemy_pose` → `character_sprites.py enemy_render`. All mobile bodies are **C**, 36×32 source, scaled by nominal height / 28 (snaps near integers), midbottom at foot + round(2×scale). Four computed quadrants collapse to mirrored left/right. Player uses projected aim, locked during attack. Enemy direction comes from movement or locked windup. Below, H is nominal height in px and R is collision radius in grid cells from G and `assets_config.ACTORS`.

|Unit|H / R|Visible design and actions|
|---|---|---|
|Repair unit|32 / .20|Legs, service visor, rust pack. Idle, walk, dash, hurt cycle four indices at 5 steps/s except walk at 13. Death holds index 3 only. Idle/hurt often look identical. No spawn or sword body pose.|
|stalker|31 / .26|Fork walker, close arc|
|brute|40 / .29|Stacked tracks, heavy arc|
|ranger|36 / .22|Legs and scope, line beam|
|phantom|37 / .23|Hover fins, rush trail and circular warning|
|ravager|36 / .23|Hover relay, line strike and ally healing|
|drone|29 / .23|Rotor swarmer, arc and one-time replication|
|ram|34 / .29|Plow tracks, straight rush|
|borer|27 / .26|Tracked drill, sinks during windup, target ring|
|courier|37 / .23|Case carrier, escapes without contact damage|
|sentinel|37 / .30|Shield walker, frontal guard and circular strike|
|Architect|52 / .34|Crowned tracks, illuminated segments, same chassis in all three phases|

Every enemy row uses four **indices** per idle/walk/windup/attack/recover/hurt/die, not necessarily four different drawings. Walk advances 11/s, idle and hurt 4/s, so .15 s hurt usually shows just index 0. Windup/attack/recovery divide the respective `npc_states.py ATTACK_PROFILES` duration into quarters. Death shrinks and fades over .4 s, .6 for drone, 3.3 for Architect (`assets_config.DEATH_TIME`). Removed couriers also enter the departed list. `enemy_render` ignores phase and variant. G `Game.update_enemies, summon_adds`, `constants.architect_phase` and `npc_states.attack_contains, attack_outline` change the boss's 2.1-cell attack from arc to line to circle by HP thirds, speed ×1/1.2/1.4, with shake, expanding ring and up to two drones per transition. No dedicated summon or transition clip.

|Other actor layer|Current art, size, state and direction|Source|
|---|---|---|
|Arm and slash|C 36×8 gun strip rotates in whole degrees around foot−14px. A separate five-**point** continuous cyan/frost polyline sweeps at swing reach. Default .95 cells, 84° full width, dash ×1.4 range. No blade or discrete slash frames.|G draw_player, Game.update_player, machines.arm, constants.py SLASH_*|
|Player shadow, halo, dash|C 20×8 ellipse, optional same-size outline, 3px horizontal streaks along .15s history. Halo comes from saved win.|machines.draw_unit, G draw_player, main|
|Enemy overlays|C shadow radii based on 39R, dark 1px rim except death, elite ring + 14×16 diamond, damaged/elite 24×3 HP bar, cropped occlusion mask.|G draw_enemy, draw_scene, enemy_visuals.rim|
|Mortar pillar|F+C assets/tower/Tower-Sheet.png 512×384, 64×96 → 38×57, base at 96% height. Fixed idle 8 slots 8–15 at 160ms, charge 7 slots 16–22, ruin 1 slot 24. No walking.|G Tower.frame/update, draw_render_item, moon_visuals.py tower_source/tower_frame/draw_tower|

#### Ground, hazards, props and set dressing

|Element|Current art and states|Source|
|---|---|---|
|Floor, corridor, edge and cliff|F+C assets/tileset.png 320×320. Seven 32×32 cells 0–6 → 48×48 cubes, 48×24 tops. Seeded weighted choices, biome grading, edge darkening, joint lines and lower fade. Foundation tile 2. C diamond fallback/debug room, corridor and hazard colors.|G RenderMap.__init__/draw_cached_floor, draw_floor, asset_visuals.py terrain_source/stone_face/terrain_tile/draw_terrain, assets_config.REGIONS|
|Perimeter|F+C 32² → 48². E/S/W/N walkable mask selects 21–24 along two axes, 26/27 bends or diagonal contacts, 35 fallback. Narrow parts get sill 2. No live tree or crack flag from border_style. C fallback wall extrusion 18px.|asset_visuals.border_style/wall_tile/draw_wall_tile, G draw_wall, camera.Camera.wall_height|
|Interior wall, cover|F+C atlas 26 and 34, trimmed 32² cells → 40px wide proportional height, foot +5. Single designs. C shaded block fallback with type height.|assets_config.PROPS, asset_visuals.prop_source/draw_moon_prop, G draw_block|
|Crate, barrel|C 32² → 34² rust planks/hoops, foot +6. Intact then removed, no fracture clip. Config IDs 35/33 do not supply these live drawings.|asset_visuals.wood/draw_moon_prop, G Game.apply_player_slash|
|Doorways, paving, cracks|F+C stairs 30–32 width 30 at doors, inset 20/25 width 22 at doors and selected corridors, cropped proportional heights. C three static 48×24 line marks near edges. No opening gate or interactive exit.|G RenderMap.draw_cached_floor, Game.check_wave, asset_visuals.floor_mark|
|Spikes, steam, plate, electric, laser pair|C each 48×44 midbottom at tile bottom. One orientation each, 4 inactive + 4 warning + 4 active. Rising tips, three puffs, concentric plate, zigzag, paired posts with horizontal beam respectively. One cell even for laser.|traps.py layout/tile/draw, G Game.trap_time/update_floor|

Traps start wave 2, using hazard flags, treasure offsets and door/corridor groups. Shared cycle fractions 56/30/14%, period max(.8, 3−.45 floor((wave−1)/5)) seconds. Damage checks distance <.5 cell during the final interval, once per cycle, excluding dash. A pressure plate is timed, not triggered by weight. Wave clear uses a countdown and shop. A spawn marker should not imply a required exit.

#### Effects, pickups, sky and particles

|Element|Current art and motion|Source|
|---|---|---|
|Warnings|C continuously growing alarm fill with 5/2px danger/frost strokes. Arc, lane or circle follows locked world geometry. Borer 52×26 and mortar 49×24.5 rings, ram pulsating circle radius 0–8. Courier skips outline.|G draw_enemy, asset_visuals.warning/warning_ring/draw_traps, npc_states.attack_outline|
|Ranged and support|C ranger 3px line to 4.6 cells. Mortar target then burst, no traveling shell. Ravager 204×102 ellipse and plus. Phantom 54² purple glow and fading copies of body. Disabled player pulse is a line with .085s lifetime.|G draw_enemy, Tower.update, Game.fire, draw_scene|
|Impact, block, healing, death, echo and phase|C fading 2px circles, radius starts at 24×effect.radius, expands over time. Hit .2, guard .4, player hurt .35, kill .5, mortar .72, phase 1, echo uses reach. Damage digits at 2× and six radial dots radius 1–3 over .45s. Hit freeze .035s and shake .09s.|G Effect, Game.apply_player_slash/update_effects/take_hit, draw_effect, main|
|Loot|C single rust circle radius max(2,round(3z)), static, 10 coins within .65 cell. Treasure also drops coins. No world health, energy, key or perk sprite. Other awards credit directly.|rewards.py Rewards.drop/collect, constants.py, G main/Game.spawn_wave|
|Space|C 640×400 gradient, four cached nebula ovals 540×300, 290×200, 480×340, 260×180, up to 210 stars radius 1–2, three 60×50 moon/ring/rock patches. Continuous parallax. Right clouds centered beyond internal width.|visual_background.py SpaceBackground/distant_objects/nebula_glow|
|Dusk ledges|F assets_config.MOSS (tile map.png 576×384), two static 127×50/44 crops scaled .8z, eight parallax placements.|asset_visuals.scenery/islands, G RenderMap.draw_cached_floor|
|Atmosphere|C five additive 440² glows, 42/85/62 moving radius 1–2 motes cold/ash/dusk, 128×80 vignette scaled to screen. Quality toggle. Some coordinates still span 1700×800.|G atmosphere/light/vignette|

#### Interface and economy

All **C**, screen-aligned, one base drawing unless indicated.

|Element|Current size and states|Source|
|---|---|---|
|Type, frames, controls|5×7 uppercase bitmap, 6px advance, 1/2/3× scales, unknown glyph → ?. 9×9 nine-slice with 3px corners. Button cyan hover. OS cursor, no drawn reticle.|ui_panels.py GLYPHS/PixelFont.render/frame/button, G init_display/pointer|
|HUD|183×58 HP/dash panel with two 134×10 fills, HP numerals, coins and threat. 230×39 wave/remaining/biome, 150×29 score/streak, 230×31 boss phase with 216×5 HP or 381×22 onboarding strip. Wave clear text.|G draw_hud|
|Shop|544×284 panel, 3×170×95 free choices, 2×257×61 services, 169×30 reroll and 345×30 continue. Hover, unavailable, sold and 250ms denial shake. Twenty 7×7 bit patterns expanded into 16² icons. No rarity decoration.|G shop_buttons/purchase/draw_shop, ui_panels.icon|
|Menu and loading|310×161 title/pause/loss/victory panel, 130×23 buttons, 312×48 pause options. Seed, challenges, score breakdown and local top ten, text-only title and loading over space.|G draw_menu/menu_buttons/load_game_with_intro/main|
|Map and debug|Overview reuses world with radius 7 explored/unexplored dots. F1 collider outlines and 1px long aim ray, F2 cooldown/burst text, F3 atmosphere.|G main/draw_hitboxes|

The current icon names and weights are enumerated in the manifest. `rewards.py PERKS, WEIGHTS, RARITY, shop_choices` supply 9 common, 6 rare, 3 legendary. `Rewards.buy` also accepts health/speed/dash outside the displayed shop. Heal maps to Repair. Overclock is handled by G `purchase`. Reroll costs 5, Repair 15, Overclock 20. No separate inventory art.

### Replacement priorities from the audit

1. G `Game.update_player` gates pulse fire off but the two attack choices share .30s before haste, active 34–62%, combo window .52s. `machines.draw_unit` still paints the gun. F1 range, wave-one FIRE hint and pulse/shot perk text conflict with melee. A five-point line is not five animation frames.
2. Distinguish rear facing, hurt, spawn, lethal collapse, guard facing, escape versus death, summon, revive, heal and boss phases. Tall cover can hide the player. Effects use inconsistent origins (G `draw_effect` uses tile top, warnings use feet). Coins and wood share rust, protected and damage borders share frost (`assets_config.CUES`).
3. Working machinery sits on recolored masonry beside wooden casks, space scenery and floating ledges. 32→48 resampling plus fractional zoom can produce uneven line weights. Replace each source family, including procedural placeholders. Keep geometric warning and debug math.
4. Do not budget the unused knight, Hunter, mage, fantasy strips, castle, hood or old enemy fallback as live roles. See `knight_sprites.py`, `assets_config.STRIPS/DIRECTIONAL`, `character_sprites.select_clip` versus `enemy_render`, `moon_visuals.castle_landmark/draw_mage`, `asset_visuals.draw_hood`, `enemy_visuals.enemy_frame`. Cache preparation is not proof of display.

## 2. Replacement manifest

These are proposed briefs, not inventory claims. P0 = must ship for the first playable slice, P1 = should ship before full replacement, P2 = optional pending design. All live roles need coverage before retiring their old paths. No animals, fantasy roles or portal.

- Sizes are untrimmed native cells. Frames follow state order per authored direction. A lone count beside a list of static variants is the total. E = idle/move/telegraph/attack/hurt/death. Reuse the last attack pose easing back to idle for recovery. Courier uses its attack slot for an evasive burst. T = inactive/warning/active.
- Directions 1 = fixed, 2 = both isometric axes, 2M = author front-right and rear-right, mirror for left, 4 = paint all four quadrants, R = one right-facing source rotated at runtime. C = geometric center, TL = top left, numeric pairs = x,y from top left. Pointer hotspot alone uses (1,1) within its cell.
- Icon codes C/R/L in the **purpose** column mean current common/rare/legendary. S = current service, B = backend-only purchase, N = proposed perk with no assigned rarity. The shop key `heal` shares Repair. No new mechanics are assumed.

|Category|Asset name|Purpose in game|Size px|Frames per animation|States|Directions|Anchor|Priority|
|---|---|---|---|---|---|---|---|---|
|Player|Service unit|breathing visor / locomotion / boost|48×48|4/8/4|idle/run/dash|2M|24,40|P0|
|Player|Strike poses|cut / reverse / heavy follow-through|48×48|6/6/10|hit1/hit2/hit3|2M|24,40|P0|
|Player|Dash strike|extended thrust|48×48|6|dash attack|2M|24,40|P0|
|Player|Damage|recoil / shutdown|48×48|3/9|hurt/death|2M|24,40|P0|
|Player|Boot|assemble / restart|48×48|8/6|spawn/revive|2M|24,40|P1|
|Player|Service halo|win cosmetic|32×16|4|pulse|1|C|P1|
|Sword|Capacitor blade|grip to tip, positive X|32×12|1/2|ready/energized|R|5,6|P0|
|Sword|Forearm|connect shoulder to grip|16×12|2|reach|R|3,6|P0|
|Sword|Cut 1 / return 2|cyan tapered opposite sweeps|96×96|5/5|cut/return|R|C|P0|
|Sword|Finisher / dash|white broad arc / narrow wake|128×128|5/4|finish/dash|R|C|P0|
|Sword|Contact|metal fragments and flash|24×24|5/3|spark/flash|R|C|P0|
|Sword|Guard|blocked blade ricochet|24×24|4|deflect cue|R|C|P0|
|Enemy|Fork scout (stalker)|patrol claw|40×40|4/6/4/4/2/6|E|2M|20,36|P0|
|Enemy|Stack press (brute)|tracked heavy crusher|56×56|4/6/6/5/2/8|E|2M|28,48|P0|
|Enemy|Optic sentry (ranger)|line shot, telescoping lens|48×48|4/6/5/3/2/6|E|2M|24,40|P0|
|Enemy|Gate guard (sentinel)|readable shield face|56×56|4/6/5/5/3/7|E|4|28,48|P0|
|Enemy|Relay (ravager)|support mast, repair allies|48×48|4/4/5/4/2/6/5|E/heal|2M|24,40|P1|
|Enemy|Indexer (drone)|rotor swarm and split|40×40|4/4/4/3/2/5/4|E/split|2M|20,36|P0|
|Enemy|Rail plow (ram)|charger with locking brake|56×48|4/6/5/4/2/7|E|2M|28,40|P1|
|Enemy|Core drill (borer)|sink and resurface|48×48|4/6/6/5/2/6|E|2M|24,40|P1|
|Enemy|Dispatch unit (courier)|flee, separate extraction|48×48|4/8/3/4/2/6/5|E/escape|2M|24,40|P1|
|Enemy|Phase skid (phantom)|high-speed interceptor|48×48|4/4/4/5/2/6|E|2M|24,40|P1|
|Enemy|Elite badge|overlay on any role|16×16|4|double chevron|1|C|P0|
|Enemy|Mortar column|fixed pillar gun, no movement|48×72|8/5/3/2/6/1|idle/lock/fire/hurt/break/ruin|1|24,60|P0|
|Boss|Architect chassis|three banks of index lights|96×96|6/8/3/16|idle/move/hurt/death|2M|48,80|P0|
|Boss|Architect I|sweeping clamp|96×96|8/5/5|wind/arc/recover|2M|48,80|P0|
|Boss|Architect II|linear piston|96×96|8/5/5|wind/lane/recover|2M|48,80|P0|
|Boss|Architect III|radial overload|96×96|8/6/5|wind/ring/recover|2M|48,80|P0|
|Boss|Core shutters|three persistent phase plates and two transitions with drone release|96×96|3/8/8|plates/I→II/II→III|2M|48,80|P0|
|Trap|Spike cassette|teeth rise|48×48|4/4/4|T|1|24,36|P0|
|Trap|Steam vent|grille opens|48×48|4/4/4|T|1|24,36|P0|
|Trap|Pressure plate|timed compression|48×48|4/4/4|T|1|24,36|P0|
|Trap|Electric panel|contact arcs|48×48|4/4/4|T|1|24,36|P0|
|Trap|Laser pair|two posts on one tile|48×48|4/4/4|T|1|24,36|P0|
|World|Tread|plain ×3, riveted ×2, seam, cracked, hatch|48×48|8|static cubes|1|24,12|P0|
|World|Cliff skirts|left/right/end/join|48×48|4|static|1|24,12|P0|
|World|Bulkheads|full cardinal mask library incl interior blocks|48×64|16|connections|1|24,52|P0|
|World|Corner inserts|4 concave + 4 convex|48×64|8|diagonal joins|1|24,52|P0|
|World|Low parapets|same masks, shorter height|48×48|16|connections|1|24,36|P1|
|World|Access tread|door steps ×3 and corridor inlay ×2|48×24|5|static|1|C|P0|
|World|Shutter|visual gate only if approved|48×72|1/6/1|closed/opening/open|2|24,60|P2|
|World|Rack cover|low cabinet along each axis|48×40|1|static|2|24,28|P0|
|World|Salvage crate|ribbed steel case|40×40|1/5|whole/break|1|20,30|P0|
|World|Coolant drum|banded cylinder|40×40|1/5|whole/break|1|20,30|P0|
|World|Service pad|decorative arrival cue|48×24|6|boot|1|C|P1|
|World|Wear|oil, chips, paper, stencils, bolts, cracks, grate, scuffs|48×24|8|static|1|C|P1|
|World|Sector kits|archive drawers, furnace pipes, coolant cables, 4 per zone|48×64|12|static|1|24,52|P1|
|World|Light pools|service and furnace spill|96×48|2|static|1|C|P1|
|World|Contact shadows|small, medium, heavy, boss|48×24|4|static masks|1|C|P0|
|Sky|Archive shaft|far steel ribs behind floor|640×400|1|static|1|TL|P0|
|Sky|Distant gantry / cable layers|parallax loops|320×200|2|static|1|TL|P1|
|Sky|Furnace and coolant wells|other sector backdrops|640×400|2|static|1|TL|P1|
|Sky|Vignette|edge grading mask|160×100|1|static|1|TL|P1|
|Loot|Salvage coin|notched disc|16×16|6|spin|1|C|P0|
|Loot|Repair kit|health proposal|16×16|4|pulse|1|C|P2|
|Loot|Charge cell|energy proposal|16×16|4|pulse|1|C|P2|
|Loot|Access key|lock proposal|16×16|4|blink|1|C|P2|
|Blade|Edge|beveled blade damage (C)|16×16|1|icon|1|C|P0|
|Blade|Reach|extended tip range (C)|16×16|1|icon|1|C|P0|
|Blade|Sweep|wide fan arc (C)|16×16|1|icon|1|C|P0|
|Blade|Fang|drain hook leech (R)|16×16|1|icon|1|C|P0|
|Blade|Crush|broken plate finisher (R)|16×16|1|icon|1|C|P0|
|Blade|Cull|threshold notch execute (R)|16×16|1|icon|1|C|P0|
|Blade|Refrain|double slash echo (L)|16×16|1|icon|1|C|P0|
|Blade|Resonance|ripple on third hit (N)|16×16|1|icon|1|C|P2|
|Armor|Heart|reinforced HP core (C)|16×16|1|icon|1|C|P0|
|Armor|Guard|layered shield reduction (R)|16×16|1|icon|1|C|P0|
|Armor|Phoenix|restart loop revive (L)|16×16|1|icon|1|C|P0|
|Armor|Laminate|first hit plating (N)|16×16|1|icon|1|C|P2|
|Mobility|Stride|boot speed (C)|16×16|1|icon|1|C|P0|
|Mobility|Lunge|dash blade damage (R)|16×16|1|icon|1|C|P0|
|Mobility|Reflex|reset arrow cooldown (R)|16×16|1|icon|1|C|P0|
|Mobility|Afterimage|offset boots repeat (L)|16×16|1|icon|1|C|P0|
|Mobility|Slipstream|post-dash speed (N)|16×16|1|icon|1|C|P2|
|Systems|Rhythm|linked ticks combo window (C)|16×16|1|icon|1|C|P0|
|Systems|Tempo|fast clock attack rate (C)|16×16|1|icon|1|C|P0|
|Systems|Mend|clear repair wrench (C)|16×16|1|icon|1|C|P0|
|Systems|Toll|kill salvage counter (C)|16×16|1|icon|1|C|P0|
|Systems|Magnet|pickup attraction (N)|16×16|1|icon|1|C|P2|
|Shop|Repair|heal 30 cross (S)|16×16|1|icon|1|C|P0|
|Shop|Overclock|boost next sector chip (S)|16×16|1|icon|1|C|P0|
|Shop|health|max HP pack (B)|16×16|1|icon|1|C|P2|
|Shop|speed|motor boost (B)|16×16|1|icon|1|C|P2|
|Shop|dash|cooldown coil (B)|16×16|1|icon|1|C|P2|
|UI|Panel|nine-slice, 4px corners|12×12|1|base|1|TL|P0|
|UI|Instrument bezels|vitals, wave, score, boss, hint|16×16|5|nine-slice|1|TL|P0|
|UI|Meter strips|HP, dash, boss, enemy fills|16×10|4|tile and clip|1|TL|P0|
|UI|Button|menu and service actions|16×16|4|normal/hover/down/disabled|1|TL|P0|
|UI|Card|choice and wide service panels|24×24|5|idle/hover/locked/sold/denied|1|TL|P0|
|UI|Rarity trim|one/two/three tabs|24×24|3|common/rare/legendary|1|TL|P1|
|UI|HUD symbols|HP, dash, coin, threat, wave, score, streak, boss, remaining|12×12|9|static|1|C|P0|
|UI|Commands|reroll, continue, play, retry, restart, resume, menu, quit, pause, map, sound, shake, effects|16×16|13|static|1|C|P1|
|UI|Input caps|WASD, LMB, RMB, Space, numbered keys via font|16×16|4|group/mouse L/mouse R/blank|1|C|P1|
|UI|Reticle|cursor and ready/cooldown|17×17|1/1/1|pointer/ready/busy|1|C|P0|
|UI|Bitmap face|ASCII 32–126 + fallback|6×8|96|glyph cells|1|TL|P0|
|UI|Title logo|stamped catalog lettering|216×40|1|static|1|C|P1|
|UI|Menu plates|title, pause, defeat, victory, loading, shop|320×168|6|headers/backplates|1|C|P1|
|UI|Map pins|unknown, explored, player, boss|12×12|4|markers|1|C|P1|
|UI|Status chips|boost, revival, shield, combo 1–3, flawless|12×12|7|static|1|C|P1|
|FX|Warning patterns|hatch fill and edge ticks clipped to analytic shapes|8×8|4|pulse|1|TL|P0|
|FX|Sentry beam|repeat along lane|16×8|4|fire|R|0,4|P0|
|FX|Mortar impact|target strike|48×48|6|burst|1|C|P0|
|FX|Electrical arc|vent cable discharge|24×24|4|jump|R|C|P1|
|FX|Oil dust|footfall and rubble|16×16|5|fade|1|C|P1|
|FX|Hot sparks|ambient weld|12×12|4|fade|1|C|P1|
|FX|Steam|vent plume|32×48|6|rise|1|16,44|P1|
|FX|Shutdown burst|small machine and boss explosions|64×64|6/10|break/core|1|C|P0|
|FX|Dash wake|android and skid trail|48×24|4|fade|R|C|P0|
|FX|Pickup glint|collection highlight|16×16|5|blink|1|C|P1|
|FX|Repair cross|heal pulse|24×24|5|rise|1|C|P1|
|FX|Ambient motes|dust, cinder, droplet|8×8|3|static|1|C|P1|
|FX|Phase shock|expanding ellipse|128×64|8|burst|1|C|P1|
|FX|Arrival|drone deployment|48×48|6|open|1|24,36|P1|

## 3. Art direction and delivery contract

### Style card — the last working records floor

A municipal records vault after decades of leaks. Put accession stripes, drawer pulls, punched index tabs and cable runs into silhouettes. Use clean service-white enamel and a single cyan eye on the repair unit. Hostiles have recessed red optics. A fork means pursuit, broad plow means charge, solid door means guard, stacked drawers mean mass. Keep the existing three sector names pending approval. Differentiate archive racks and cold strip lights, furnace grates and soot, flooded conduits and violet reflections. The same fasteners and hazard marks recur in all three.

**Proposed 24 swatches.** First eight match `assets_config.PALETTE` in order. Other ramps are new. Transparency is a separate alpha channel.

|Use|Dark → light or role order|
|---|---|
|Core ink, gunmetal, slate, steel, frost, service, rust, alarm|#0C1421 #1C2B3D #354C63 #6789A0 #CCE4E8 #48DEE4 #C76E42 #E7424A|
|Quiet floor and seams|#162335 #25394E #40596E #506D83|
|Edge metal and hot blade|#87A7B8 #AACAD2 #A6F5F1 #F4FFFF|
|Oxide and salvage|#603B36 #925038 #E59A59 #FFD579|
|Danger shade, repair, deep coolant, violet glint|#902D42 #68D6A1 #383650 #897EB6|

- Light from upper left. One ink pixel around moving silhouettes, selective two-pixel undersides on heavy machines. Break the line for tiny lit corners. No black lattice around floor tiles. Use three flat values per material plus a few one-pixel glints. No painted blur or antialiasing. Keep highlights on the same side after flipping with separate lighting overlays where needed.
- Floor stays in the middle-dark ramp. Limit busy marks to edges. Preserve a clear value step from floor to feet, weapon to body and red lens to casing. Limit cyan to service hardware and player actions, amber to notched loot, rusty bands to breakables, green crosses to repair, red growing hatches with frost borders to harm. Guard uses a hollow bracket. Verify shape contrast in grayscale and at overview scale.
- Bake small occlusion under rivets and lips. Use a separate ink contact ellipse at about 45% alpha, slightly right/down for machinery, stable under hovering bodies. Static projected shadows can enter floor chunks only for permanent geometry. Breakables and actors lose their shadows when removed. Keep atmospheric light below warnings and UI.

### Projection, animation and occlusion

Use the manifest's 48×24 ground diamond throughout. Floor top vertices at (24,0), (48,12), (24,24), (0,12) in continuous boundary coordinates. Paint within half-open pixel bounds with a shared edge rule. The remaining 24 rows carry cliff depth. Put each upright object's ground center at its listed pivot, including the 48×64 wall's (24,52). Align base corners to neighbors. Build wall connections from **wall** neighbors E=1, S=2, W=4, N=8. Sixteen masks give isolated, four ends, two straights, four turns, four T joins and cross. Select concave/convex overlays from diagonals. Translate the current walkable-neighbor mask explicitly. Split multi-cell shelves and gate posts into depth slices, never sort a whole row by its middle. Keep floors, shadows, trap plates and warning decals below bodies. Sort uprights by the existing queue. Restore only genuinely covered actor pixels using a low-alpha mask for player and enemies, preserving opaque near faces. Keep weapon and arm attached to the actor's slot. Revisit culling margins, overview bounds and foreground rectangles for the largest cells.

**Cursor sword.** Two authored body views plus mirrors give readable backs while leaving every cursor angle available. Use a per-frame shoulder socket and a hand pivot. Mirror both, and layer the blade behind a rear-facing torso or above the near arm. Lock the world angle at swing start. Project each world sweep vector (dx,dy) as (24(dx−dy),12(dx+dy)) before turning the blade. For the R crescents, rotate a top-down mask in world space then project it into the diamond plane. Match radius and angular extent to the actual swing, including Reach, Sweep and dash. Do not treat screen circles as collision geometry. Precompute quantized visuals only. Keep the hit test continuous.

**Timing targets.** Run at 10–13 frames/s, idle 5–7, dash 4 frames over the existing .15s, hurt 3 over .15s. For planning use 260/280/500ms strikes, 60/60/120ms windups and 80/80/100ms contact, remainder recovery, pending approval. Map the five crescent samples only to contact. Until gameplay changes, bind visual events to the existing normalized window and haste. Use actual `ATTACK_PROFILES` clocks for machine actions, including a distinct silhouette before impact. Hold the final death frame through removal. Trap warning must fill the full .30 fraction with no early damage flash. Avoid a second independent damage clock.

### Export and packaging (future work)

1. Keep layered Aseprite sources under `art_source/steel_archive/<category>/` outside distribution. Export lossless RGBA PNGs and one JSON manifest under `assets/steel_archive/{player,weapons,enemies,boss,traps,world,sky,loot,icons,ui,fx}/` with manifest at the common root. Use lowercase ASCII snake case, e.g. `enemies/rail_plow_windup.png`. IDs map to existing keys such as ram. Preserve original packs separately.
2. One clip per sheet, time across columns, direction down rows (front-right, rear-right for 2M, front-right/front-left/rear-right/rear-left for 4). Fixed cells, no trimming or packing rotation. Record relative path, ID, state, cell size, rows, counts, duration, loop, ground pivot, sockets, mirror permission, hit markers, palette version, author and license. Use row-major grids for icon/font libraries and store their index maps. Keep text, fills and collision geometry dynamic.
3. After display initialization load each sheet once via pygame.image.load and convert_alpha. Resolve paths from `assets_config.ROOT`. Validate bounds, frame counts and transparency before slicing. Cache source cells, mirrored poses and nearest-scaled surfaces by clip/frame/zoom. Bound angle caches and warm only current roles plus summons. Avoid changing physics or trimming the foot baseline. Test fractional zoom and rapid mouse movement.
4. `tools/build_web.py main` explicitly copies MODULES, RUNTIME_SHEETS (tileset and tower) and MOSS into `build/archive_stage`, runs pygbag --build, then patches canvas pixelation. It does not discover a new art directory. Later derive the staging list from the manifest, include JSON and any loader module, preserve case and relative paths, and remove old dependencies only after the last caller migrates. Validate a clean stage, no desktop-only fallbacks, first-load latency, memory and missing requests. The script labels this private preview and refers to `docs/LICENSES_TODO.md`. Track original-art rights before release.

## 4. Production plan

**Scope estimate** — 113 manifest rows. Count each listed frame or static design once per authored view, including overlay variants, 96 glyphs, and full mask outputs. Exclude runtime mirrors, rotations, zooms, opacity steps, string combinations, reused icons and stretched UI. These are output cells, not 1,524 unique hand paintings or a file count.

|Priority|Rows|Cells|
|---|---:|---:|
|P0|71|1036|
|P1|31|453|
|P2|11|35|
|Total|113|1,524|

1. **Lock scale and readability.** Approve palette, pivots, one floor, straight wall, inside corner, shadow, player and scout idle together at native and default zoom. Check all four sides of a column, grayscale and an overview.
2. **Playable first room.** Finish movement, all sword events, damage, death, dash, scout, crate, salvage, warning, reticle, minimal font and bars. Review cursor alignment at eight screen targets and hit timing at normal and increased haste. Resolve the third-hit gameplay contract before final polish.
3. **First boss slice.** Complete P0 wall masks, cover, traps, mortar, cold roster including Relay pulled forward from P1, elite overlays, summoned drone, Architect phases, cards and service icons. Review shield side, phase changes and readable danger under overlap.
4. **Full replacement.** Finish ash and dusk machines, sector kits, backdrops, UI states, particles and remaining P1. Review all templates, all 15 waves, ties at the feet, destroyed props, revive and low-zoom movement. Retire fallback imagery only after desktop and clean web parity. Keep optional P2 work gated.
5. **Production method.** Hand-author silhouettes, timing keys, anticipation, recoil, sword arcs, boss transitions, icon metaphors, font, corner masters and light ramps. Use a deterministic exporter for grid packing, mask combinations, controlled tier accents, mirrored socket data, contact masks and previews. Check every generated corner for lighting and seams. Lint palette, missing IDs, duplicate frames, alpha bounds, pivot drift, hot spots, case-sensitive paths and web size. Compare crowded scenes against a 60fps target on agreed hardware. No performance measurements were made in this audit.

### Risks and decisions before commissioning

- Which branch and timing table should production target for the three-hit combo? Should the disabled pulse mode ever receive replacement art?
- Keep all three named biomes as facility sectors, or rename them? This determines signage and title copy.
- Is the default 1.25 zoom mandatory? Native 48px assets still resample there. Choose the reference zoom before approving one-pixel details.
- Should tall walls reveal a masked player or fade locally? Confirm whether hidden enemies should remain visible too.
- Are the gate and arrival pad purely decorative? Moving to an exit would change the automatic wave flow.
- Should health, energy, keys, backend purchases and the four proposed perks enter scope? No energy or lock system was identified in the active loop.
- Which languages, target browsers, minimum devices and download budget are required? The proposed ASCII face does not cover Arabic shaping or right-to-left layout.
- Who owns the editable sources and approves distribution? Resolve this before bundling any retained third-party material.
