# Commands

PowerShell, from the repository root, with `.venv` active. The lab needs `pygame-ce` only. The review tools also need `Pillow`, and the tests need `pytest`.

## Weapon lab

```powershell
python -m tools.weapon_lab --lab
python -m tools.weapon_lab --lab --weapon rail_lance --scene line
python -m tools.weapon_lab --lab --clean
python -m tools.weapon_lab --lab --package C:\path\to\delivery.zip
```

| Input | Effect |
|---|---|
| Mouse, left button | Aim and attack: tap, hold or release as in the game |
| W A S D, right button or Space | Move and dash |
| 1, 2, 3 | Capacitor, Stackbreaker, Rail Lance |
| R | Reset the scene |
| Tab | Next scene: ring, wall, corner, line, cover, open |
| U | Next upgrade: none, Reach, Sweep, Tempo, Rhythm, Refrain, Afterimage |
| E | Next sector: cold, ash, dusk. A preview room shows only in its own |
| G | Attack in the eight directions by itself |
| T | Hold a draft's ready art through contact when it has no energized sheet |
| L | Raised grip for the upward lance: off, timed (never during contact), always |
| V, P, N | Speed 1 / 0.25 / 0.1, pause, one frame |
| F1, C | Debug view, clean view |
| B, K | Preview character on or off, preview room on or off (with `--package`) |
| F12 | Save a clean native picture and a gray copy in `build/lab_captures` |

The lab never opens the title, the shop or a saved profile. The older commands still work:

```powershell
python -m tools.weapon_lab --weapon stackbreaker              # a whole run with one weapon
python -m tools.weapon_lab --weapon rail_lance --shots DIR    # one eight-direction board
python -m tools.weapon_lab --shots docs/review/C03/shots      # all boards and scenes
python -m tools.weapon_measure --out docs/review/C03/data     # timing table
```

## Art packages

```powershell
python -m tools.check_proposal manifest_proposal.json                     # while drawing, missing PNGs are allowed
python -m tools.review_package delivery.zip --matrix matrix.md            # strict, for a delivery
python -m tools.art_preview delivery.zip --out build\preview              # four combinations, an action board, game scenes, fixed fight
```

`review_package --sockets FILE` lists body frames whose hand misses the forearm. `python -m tools.contact_report PACKAGE --ready-only FOLDER --out DIR` compares drawn tips and effects with the real hits.

`python -m tools.art_compare --control OLD.zip --candidate NEW.zip --with ACTOR.zip --out DIR` compares two art packages under the same input and traces the lance lift frame by frame.

`python -m tools.art_audit` takes the same options and lists torn effects, overhang between drawn directions and the lance's distance from its line. `python -m tools.combat_bench --out DIR` runs four simulated fights with each weapon.

Scripts in a package are listed and never run. A refused package or entry gives exit code 1.

## Checks

```powershell
$env:SDL_VIDEODRIVER="dummy"; $env:SDL_AUDIODRIVER="dummy"
Remove-Item Env:LAST_ECHO_ART -ErrorAction SilentlyContinue
python -m pytest -q -p no:cacheprovider
$env:LAST_ECHO_ART="steel"
python -m pytest -q -p no:cacheprovider
python -m tools.off_compare --out build\off
```

Close that window afterwards, or remove the three variables, before you play.
