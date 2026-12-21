# Batch 9 · P2 review

[All 11 assets](p2_unwired.png) · [Native 640×400](p2_native.png) · [Grayscale](p2_gray.png) · [Icon comparison](icons_gray.png) · [4× contacts](contacts/) · [Engine captures](engine/) · [Audit](audit.txt)

This branch's previous batch is [Batch 1](../batch_1/README.md). Batches 2–8 were absent from this checkout. The gallery compares against the artwork actually present.

| Sheet group | Native grid | Contents |
|---|---|---|
| world/shutter | 48×72, pivot 24,60 | +column and +row, each with a closed hold, six lift frames and an open hold |
| loot | 16×16, center pivot | Repair kit, charge cell and access key, four frames each |
| icons | 16×16, center pivot | Resonance, Laminate, Slipstream, Magnet, health, speed and dash |

All 35 cells are art only. Each new manifest entry has `wired: false`. In this build `Rewards.buy` implements health, speed and dash, but `last_echo_game.draw_shop` offers three perks, Repair and Overclock. No cards draw the backend purchases. The generator assigns a 450 ms lift and 550 ms pickup loop for review. The shutter's first and last cells are static holds. No game clock, inventory, spawn, wave or purchase rule changed.

## Verification

- Full lint passed across 45 native sheets, 33 doubles and 1,010 cells. All 35 new PNG cells matched the pygame loader byte for byte. The color gallery used only the 24 swatches and exact 2× blocks.
- The [gray comparison](icons_gray.png) places the seven new icons above the steel Edge and all 20 legacy icons. Slipstream and Reach were the closest pair by pixel difference. They still differ at 64 of 256 pixels by at least 40 luminance steps. This metric supplements visual review. The repair kit uses a case silhouette while the health icon uses a heart outline.
- The seed 42 headless wave at zoom 1 reached the shop with 92 HP on tick 372. All five color captures and their gray counterparts matched Batch 1 exactly. The existing full scene still exceeds the palette due to legacy rendering. The gameplay screenshots intentionally contain no P2 art.
- Both flag settings ran 111 tests with 102 passes, 7 failures and 2 errors each, matching Batch 1. The existing failures cover hue separation, courier contact, four template checks and vignette size. The errors reference missing GATE and hunter_state.

## Reproduce

Run from the root with pygame-ce and Pillow available.

```powershell
python -B tools/art/generate.py
python -B tools/art/lint_assets.py
python -B tools/art/p2_gallery.py
$env:LAST_ECHO_ART = "off"
python -B -m unittest discover
$env:LAST_ECHO_ART = "steel"
python -B -m unittest discover
```

Source grids and exposures live in `tools/art/sprites/p2.py`. The generator registers them in `assets/steel_archive/manifest.json`. The gallery uses the existing display and wave capture helpers without modifying the renderer.
