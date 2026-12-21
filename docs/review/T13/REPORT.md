# T13 · PASS

Pre-task Git revision `b2488af5d8139d83121505213940a10d7a9a97ea`

- PASS Regeneration | Two isolated exports match 309 files. SHA-256 54bea0db93003ba0b3d8d6155bacb7125f19977a00fc72b229e7693a987f6e27
- PASS Lint | 175 native + 133 double sheets, 2693 cells | 24-color whitelist | alpha 0/255 | manifest, sizes, pivots, mirrored feet, sockets, timing, unique animation frames, wall seams OK
- PASS pytest off | 9 failed, 125 passed, 114 subtests passed in 71.31s (0:01:11) | 0 new, 0 baseline failures absent
- PASS pytest steel | 9 failed, 125 passed, 114 subtests passed in 84.70s (0:01:24) | 0 new, 0 baseline failures absent
- PASS Flag OFF | 6 exact RGB matches at default camera zoom
- PASS Review selection | ui/instrument_bezels, ui/meter_strips, ui/hud_symbols, ui/status_chips, ui/map_pins
- PASS Screenshots | 4 RGB + grayscale pairs, exact 2x, 0 unexpected steel pixels. Legacy colors remain in composites. See [pixel counts](pixels.txt).
- PASS Review boards | Color and gray lineup, task and legacy comparison silhouettes, 5 contact sheets at 4x
- PASS Performance | Steel p95 4.966 -> 5.010 ms (+0.87%, limit +10%)

Pytest compares failure identities, including the courier subtest. [OFF log](pytest_off.txt) · [Steel log](pytest_steel.txt) · [Hashes](hashes.json)

Performance uses the median of four uncapped SDL dummy p95 measurements per revision. Interleaved 10-frame blocks, seed 42, waves 2 and 5, 30 warmup and 240 measured frames per wave. [Samples](p95_ms.json). This does not measure live window FPS.

## Image index

Review color, gray, silhouettes, contacts and actual OFF captures. Reference files are immutable inputs. Automated checks cannot certify art quality.

- [boss_hud.png](boss_hud.png)
- [boss_hud_gray.png](boss_hud_gray.png)
- [lineup.png](lineup.png)
- [lineup_gray.png](lineup_gray.png)
- [low_hp.png](low_hp.png)
- [low_hp_gray.png](low_hp_gray.png)
- [off_boss.png](off_boss.png)
- [off_dash.png](off_dash.png)
- [off_idle.png](off_idle.png)
- [off_shop.png](off_shop.png)
- [off_swing.png](off_swing.png)
- [off_warning.png](off_warning.png)
- [overview.png](overview.png)
- [overview_gray.png](overview_gray.png)
- [roster/silhouettes.png](roster/silhouettes.png)
- [silhouettes.png](silhouettes.png)
- [ui__hud_symbols_4x.png](ui__hud_symbols_4x.png)
- [ui__instrument_bezels_4x.png](ui__instrument_bezels_4x.png)
- [ui__map_pins_4x.png](ui__map_pins_4x.png)
- [ui__meter_strips_4x.png](ui__meter_strips_4x.png)
- [ui__status_chips_4x.png](ui__status_chips_4x.png)
- [wave_1.png](wave_1.png)
- [wave_1_gray.png](wave_1_gray.png)
