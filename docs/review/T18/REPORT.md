# T18 · PASS

Pre-task Git revision `d99154c1531df8a8c2d30355b41db264093912ea`

- PASS Regeneration | Two isolated exports match 345 files. SHA-256 b52adc9f71c8cdb7ecae47f47f645ee06094cb008179624b02ce88418662e4c3
- PASS Lint | 196 native + 148 double sheets, 2805 cells | 24-color whitelist | alpha 0/255 | manifest, sizes, pivots, mirrored feet, sockets, timing, unique animation frames, wall seams OK
- PASS pytest off | 9 failed, 128 passed, 114 subtests passed in 72.06s (0:01:12) | 0 new, 0 baseline failures absent
- PASS pytest steel | 9 failed, 128 passed, 114 subtests passed in 83.83s (0:01:23) | 0 new, 0 baseline failures absent
- PASS Flag OFF | 6 exact RGB matches at default camera zoom
- PASS Review selection | ui/title_logo, player/service_unit_idle, boss/architect_idle, ui/card
- PASS Screenshots | 4 RGB + grayscale pairs, exact 2x, 0 unexpected steel pixels. Legacy colors remain in composites. See [pixel counts](pixels.txt).
- PASS Review boards | Color and gray lineup, task and legacy comparison silhouettes, 4 contact sheets at 4x
- PASS Performance | Steel p95 6.396 -> 6.469 ms (+1.14%, limit +10%)
- PASS Renderer comparison | OFF 9.623 ms, Steel 5.892 ms p95 (-38.77%). [Samples](off_on_ms.json)

Pytest compares failure identities, including the courier subtest. [OFF log](pytest_off.txt) · [Steel log](pytest_steel.txt) · [Hashes](hashes.json)

Performance uses the median of four uncapped SDL dummy p95 measurements per revision. Interleaved 10-frame blocks, seed 42, waves 2 and 5, 30 warmup and 240 measured frames per wave. [Samples](p95_ms.json). This does not measure live window FPS.

## Image index

Review color, gray, silhouettes, contacts and actual OFF captures. Reference files are immutable inputs. Automated checks cannot certify art quality.

- [boss.png](boss.png)
- [boss__architect_idle_4x.png](boss__architect_idle_4x.png)
- [boss_gray.png](boss_gray.png)
- [hover.png](hover.png)
- [hover_gray.png](hover_gray.png)
- [lineup.png](lineup.png)
- [lineup_gray.png](lineup_gray.png)
- [off_boss.png](off_boss.png)
- [off_dash.png](off_dash.png)
- [off_idle.png](off_idle.png)
- [off_shop.png](off_shop.png)
- [off_swing.png](off_swing.png)
- [off_warning.png](off_warning.png)
- [play.png](play.png)
- [play_gray.png](play_gray.png)
- [player__service_unit_idle_4x.png](player__service_unit_idle_4x.png)
- [roster/silhouettes.png](roster/silhouettes.png)
- [silhouettes.png](silhouettes.png)
- [title.png](title.png)
- [title_gray.png](title_gray.png)
- [ui__card_4x.png](ui__card_4x.png)
- [ui__title_logo_4x.png](ui__title_logo_4x.png)
