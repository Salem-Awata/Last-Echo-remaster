# What Codex One must export for A05

The lab can now show a raised weapon during the windup. It was tested with placeholder art only. **No pose is accepted until A05 arrives.**

## Sheets

| Key | Cell | Pivot | Rows | Frames | `durations_ms` |
|---|---|---|---|---:|---|
| `weapons/stackbreaker_raised` | 72×72 | 36,36 | 8 bearings: 0, 45, 90, 135, 180, 225, 270, 315 | 1 | 0 |
| `player/<body>_stackbreaker_cut_1`, `_cut_2`, `_dash_strike` | 48×48 | 24,40 | `front_right`, `rear_right`, `front_left`, `rear_left` | 8 | 70 70 80, 50 60, 60 65 65 |
| `player/<body>_rail_lance_thrust`, `_dash_strike` | 48×48 | 24,40 | the same four | 6 | 65 85, 35 45, 80 70 |

`<body>` is `service_unit` or `relay_tech`. Commas separate windup, contact and recovery. You may move time inside a phase, but the phase totals must stay exact.

## Fields in every entry

- `key`, `path` (`<key>.png`), `double` (`<key>_2x.png`, an exact doubled copy)
- `cell`, `pivot`, `rows`, `frames`, `durations_ms`
- `palette_version`: 1, `priority`, `wired`: false, `mirror_allowed`: true for bodies, false for weapons
- `hit_markers`: [3, 4] for Stackbreaker bodies, [2, 3] for lance bodies, [] for the raised weapon
- `sockets`, one list per row, one object per frame: `hand` and `shoulder` for bodies, `grip` and `tip` for weapons. `grip` equals the pivot.
- `blade_layer` for bodies: `over`, `behind`, `over`, `behind`

Fragment file: `{"version": 1, "entries": [...]}`. `docs/review/C02/manifest_proposal.json` has a full template for every Service Unit and weapon entry. For Relay Tech, copy the Service Unit entry and change the key, `path` and `double`.

## How the lab uses them

- During the windup it draws `weapons/stackbreaker_raised` at the body's `hand`. At contact it switches to `_energized`, in recovery to the ready sheet.
- This happens per attack, and only if that body has its own sheet for that attack. Otherwise the ready weapon stays and the lab shows a warning. A raised weapon is never put in a low hand, and one body never borrows the other's.
- The lance needs no raised sheet. Thrust and recoil come from its body sheet and the `hand` socket.

## Three things to watch

1. **The forearm is one stiff, level picture.** Hand minus shoulder should stay at 10,2 or 9,1 in right views, mirrored in left views. To lift the weapon, lift both points together. In front views the forearm is drawn over the body, so at head height it crosses the face. Keep both points clear of the visor. If that cannot look right, tell me and I will propose a second forearm sheet.
2. **One hand point serves several directions.** There are only four body views, so no hand position puts the lance on its line in all eight directions. `python -m tools.art_audit` lists the move each direction needs, for example 16 px left when Relay Tech aims up, and draws a before and after picture. I can add that correction in the lab, so draw the thrust for a hand near the body's middle line and leave the last pixels to code.
3. **In rear views the weapon is behind the body,** so a lance on the line is mostly hidden by the head when aiming up. The pose has to bring the tip above the helmet.
