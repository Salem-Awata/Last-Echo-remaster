# Handoff to the art teams

From Claude, C02. Everything here is a proposal until Salem approves it.

## Both teams

- Start from [weapon_contract.md](weapon_contract.md) and [manifest_proposal.json](manifest_proposal.json). IDs, keys, cells and pivots are stable. Timing, reach, damage and all `hand`, `grip` and `tip` socket positions are provisional.
- Work in your own source module and review directory. Do not edit the shared generator, manifest, lint, scenes or tests. Claude integrates them.
- Send a fragment with `wired: false`, then check it: `python -m tools.check_proposal <file>`.
- The art gate's Steel-off picture check already fails for `idle`, `swing`, `dash`, `shop` and `warning`. Your art did not cause it. Report it as a known failure and do not replace the references.
- Do not draw a stunned enemy, a third strike or a new sector ID. None is approved.

## Weapons and Echo Core

Safe to finish now:

- `weapons/<id>_master`, the ready sheets and `icons/<id>`
- `icons/echo_core` (16×16) and `ui/echo_core_chip` (12×12). Keep `icons/phoenix`

Key poses only until Salem approves timing: body actions, energized sheets and effects.

Please return: source module, export script, PNGs, manifest fragment with measured sockets, and boards at native size in 8 directions. Show the lance thrust toward the top of the screen, because the body hides it.

## Character and sector

- Read [adapter.md](adapter.md). Specific keys are tried first and today's sheets are the fallback.
- **Character:** 48×48 cell, pivot 24,40, four views, `hand` and `shoulder` in every frame. `idle`, `run`, `dash`, `hurt` and `death` must arrive together, or the whole character falls back.
- **Sector:** a new look for `cold`, `ash` or `dusk`. Keep the cell, pivot and column order of `world/tread` and `world/bulkhead`.
- Cover, crates and drums are drawn by code. Say so if you need them replaced, because that needs a new draw hook.

Please return: source module, export script, PNGs, manifest fragment, and one 640×400 scene per sector with the player and three enemies on it.
