# T15 · PASS

Pre-task Git revision `edd96afadd4cee31142aac03d2a9cd0dca63f60d`

- PASS Regeneration | Two isolated exports match 315 files. SHA-256 bf0b51b0f8fade8bbc0f64ab698ca0ac44acb180d844b2c3fdbe54ba0fd515e3
- PASS Lint | 181 native + 133 double sheets, 2725 cells | 24-color whitelist | alpha 0/255 | manifest, sizes, pivots, mirrored feet, sockets, timing, unique animation frames, wall seams OK
- PASS pytest off | 9 failed, 128 passed, 114 subtests passed in 72.50s (0:01:12) | 0 new, 0 baseline failures absent
- PASS pytest steel | 9 failed, 128 passed, 114 subtests passed in 84.03s (0:01:24) | 0 new, 0 baseline failures absent
- PASS Flag OFF | 6 exact RGB matches at default camera zoom
- PASS Review selection | ui/title_logo, ui/menu_plates, ui/reticle, ui/button
- PASS Screenshots | 8 RGB + grayscale pairs, exact 2x, 0 unexpected steel pixels. Legacy colors remain in composites. See [pixel counts](pixels.txt).
- PASS Review boards | Color and gray lineup, task and legacy comparison silhouettes, 4 contact sheets at 4x
- PASS Performance | Steel p95 5.870 -> 5.787 ms (-1.41%, limit +10%)

Pytest compares failure identities, including the courier subtest. [OFF log](pytest_off.txt) · [Steel log](pytest_steel.txt) · [Hashes](hashes.json)

Performance uses the median of four uncapped SDL dummy p95 measurements per revision. Interleaved 10-frame blocks, seed 42, waves 2 and 5, 30 warmup and 240 measured frames per wave. [Samples](p95_ms.json). This does not measure live window FPS.

## Image index

Review color, gray, silhouettes, contacts and actual OFF captures. Reference files are immutable inputs. Automated checks cannot certify art quality.

- [cursor_busy.png](cursor_busy.png)
- [cursor_busy_gray.png](cursor_busy_gray.png)
- [cursor_ready.png](cursor_ready.png)
- [cursor_ready_gray.png](cursor_ready_gray.png)
- [gameover.png](gameover.png)
- [gameover_gray.png](gameover_gray.png)
- [lineup.png](lineup.png)
- [lineup_gray.png](lineup_gray.png)
- [loading.png](loading.png)
- [loading_gray.png](loading_gray.png)
- [off_boss.png](off_boss.png)
- [off_dash.png](off_dash.png)
- [off_idle.png](off_idle.png)
- [off_shop.png](off_shop.png)
- [off_swing.png](off_swing.png)
- [off_warning.png](off_warning.png)
- [pause.png](pause.png)
- [pause_gray.png](pause_gray.png)
- [roster/silhouettes.png](roster/silhouettes.png)
- [silhouettes.png](silhouettes.png)
- [sold.png](sold.png)
- [sold_gray.png](sold_gray.png)
- [title.png](title.png)
- [title_gray.png](title_gray.png)
- [ui__button_4x.png](ui__button_4x.png)
- [ui__menu_plates_4x.png](ui__menu_plates_4x.png)
- [ui__reticle_4x.png](ui__reticle_4x.png)
- [ui__title_logo_4x.png](ui__title_logo_4x.png)
- [win.png](win.png)
- [win_gray.png](win_gray.png)
