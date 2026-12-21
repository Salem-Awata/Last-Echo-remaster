# Steel Archive engine test

On art/style-test, set LAST_ECHO_ART=steel before initializing the display. Without that exact value the original renderer is used. Desktop only. The web staging manifest is unchanged.

## Compass and joins

|Bit|Grid neighbor|Screen offset at 1×|
|---|---|---|
|E 1|+column|+24,+12|
|S 2|+row|−24,+12|
|W 4|−column|−24,−12|
|N 8|−row|+24,−12|

`last_echo/grid_flags.py` CellFlags and OBSTACLE_FLAGS describe per-cell behavior, not a directional wall mask. `last_echo/asset_visuals.py` border_style uses this same bit order for **walkable** neighbors and selects an old atlas piece for wall_tile. The new renderer recomputes connectivity from actual drawn walls (perimeter plus template wall blocks). Inverting walkability would join voids, and checking blocks_move would join crates. Mask 5 runs along columns, 10 along rows. The wall strip in ../style_test/wall_strip.png covers these axes, corner, tee and cross. Continuous side bands meet at each join. Orange nodes mark ends and junctions.

## Verification

Run the following from the repository root in PowerShell with pygame-ce and Pillow installed.

```powershell
.venv\Scripts\python.exe -B tools/art/generate.py
.venv\Scripts\python.exe -B tools/art/lint_assets.py
.venv\Scripts\python.exe -B tools/art/preview.py
.venv\Scripts\python.exe -B tools/art/engine_shots.py
```

Wave 1, seed 42. The same playfield draw function runs in the game and the dummy display. Default and explicit 1× intentionally coincide. Swing filenames use world degrees from +column toward +row. Shop and coin are staged with the regular shop choices and drop list. No progression or save is required. The art test samples the existing swing window, independent of collision. Only cut 1 is represented.

Camera zoom 1 replaces 1.25, so objects are 20% smaller and 25% more world fits on each axis. Wheel selects 1 or 2 using offline doubles. The overview centers at 1 and can crop large maps. The 640×400 logical canvas is always presented at 2×. At camera 2, world source pixels therefore occupy 4×4 display blocks before compositing. UI stays on the screen grid. No runtime sprite transform is needed.

`audit.txt` counts logical pixels. Each saved image is compared pixel for pixel to an independent nearest-neighbor doubling of the logical frame. The tool also checks sampled world cells against native sources. Old colors are isolated by rendering the same frame without atmosphere and translucent floor marks, then suppressing the new art draws. Grayscale uses a luminance conversion after compositing. This checks the captured frames, not all possible waves or live GPU presentation.

The old backdrop, islands, vignette and motes, paving, steps, marks, props, towers, traps, non-scout machines and boss remain. Legacy warning and damage overlays, dash trail, halo, HP fills, numbers, sparks, death snapshots, debug, menu and shop icons remain. The scout uses idle outside windup. The android has only idle/run body sheets. Some old strings still say FIRE. The two regular attack choices and dash attack are unchanged.

Flag-off baseline on this branch ran 91 tests with 7 failures and 2 errors. Afterward 100 ran with the same failures and errors. The 9 new tests passed. Existing discrepancies concern GATE, hunter_state, cue hues, courier contact, four template checks and vignette dimensions.
