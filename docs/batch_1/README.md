# Steel Archive | Batch 1

Use LAST_ECHO_ART=steel to see the new player. The existing renderer remains the default. No simulation or combat changes.

[Lineup at 1×](lineup.png) · [4×](lineup_4x.png) · [Gray](lineup_gray.png) · [All sweeps](sweeps.png) · [Silhouettes](silhouettes.png) · [4× sheets](contacts/) · [Pixel counts](audit.txt)

## Draw decisions

- The service unit has two authored orientations plus pivot mirrors. The indexed helmet, chest, pack, boots, joints and gloves share exposure tables in tools/art/sprites/service.py. The rear grip and blade draw behind the body. The eight bearings use four authored blade grids and their opposite bearings in tools/art/sprites/blade.py. The 32×12 master stays available. A 56×56 cell leaves room for the angled tip.
- Game.update_player selects Attack1, Attack3 or DashAttack. SteelArt.pose maps them to cut 1, return 2 or dash strike. Frames 2 and 3 cover 102–186 ms of the 300 ms base swing. Haste scales the presentation through normalized progress. The two finisher assets are marked preview_only. There is no third hit.
- SteelArt.observe follows existing wave age, lost Phoenix charges and elapsed display time during game over. Movement and attacks can interrupt arrival. The short white flash, contact sparks and guard ricochet identify existing effects by color and lifetime. Guard is visual feedback only.
- last_echo_game.py routes the flagged draw through last_echo/machines.py and last_echo/steel_art.py. The generator and lint live under tools/art. PNGs and metadata live under assets/steel_archive. tests/test_service_art.py covers the new paths. tools/art/engine_shots.py recognizes the energized blade.

## Verification

Run the following from the project root using the pygame-ce and Pillow environment.

```powershell
python -B tools/art/generate.py
python -B tools/art/lint_assets.py
python -B tools/art/batch1_shots.py
$env:LAST_ECHO_ART = "off"
python -B -m unittest discover
$env:LAST_ECHO_ART = "steel"
python -B -m unittest discover
```

Lint passed for 34 native sheets, 29 doubles and 975 cells across the entire kit. It checks wall face edge profiles, mirrored feet and sockets, timing, duplicate frames within animated rows, palette, binary alpha, manifest membership and exact 2× exports.

The [opening](wave_0000.png), [two remaining](wave_0116.png), [last target](wave_0164.png), [clear](wave_0188.png) and [shop](wave_0372.png) show an automated seed 42 wave at zoom 1, with 92 HP left after 372 updates. The other 12 captures stage poses through the live playfield renderer. Every capture has a matching _gray.png. Saved color images use the native 640×400 grid. The audit compares the dummy display against a separate nearest-neighbor doubling.

All 17 display samples matched exactly. Replaying the player and sword alone produced zero off-palette pixels. The full composite fails the strict palette requirement with 69,304–145,969 off-palette pixels per frame. Legacy atmosphere, backdrop, UI and other draws remain enabled. Grayscale and black silhouette sheets are diagnostic conversions.

Both flag settings ran 111 tests each. Each had 102 passes, 7 failures and 2 errors. All 11 new tests passed. The same nine problems appear in the [Phase 2 baseline](../engine_test/README.md). Missing GATE and hunter_state cause the errors. Cue hue separation, courier contact, four template expectations and vignette dimensions fail. These remain outside the draw-only change.

## Review notes and open questions

The visor and cuts remain distinct in gray. The rear blade can merge with the crescent at peak exposure. The thin projected arcs are weakest at the first and last exposures. The current ram and borer share a similar wedge profile. Phantom and drone both have detached side pods. Only the existing scout uses steel enemy art. The legacy FIRE hint remains visible.

- Should the rear crescent cross in front of the torso while the blade stays behind it?
- Should future art track upgrades that change reach and arc with additional pre-rendered sheets? These sweeps depict base reach and dash reach.
- Should the game eventually reserve time for the full reboot clip when the player immediately attacks? The current animation yields to live actions.
