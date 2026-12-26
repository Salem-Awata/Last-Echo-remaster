# Adapter proposal: new character and new sector (DRAFT)

How accepted art will be connected. Nothing here is implemented except `weapons.sheet()`, and no unavailable art is imported.

## One rule

Ask for the specific key first, then the current one. A key counts only when it is in the live manifest and wired.

```python
def pick(entries, *keys):          # Last key is always an existing live sheet.
    for key in keys[:-1]:
        if weapons.sheet(entries, key, None):
            return key
    return keys[-1]
```

This lets each sheet arrive alone, and removing a sheet restores today's picture.

## Character

`<character>` is a stable ID. Today's is `service_unit`.

| Order | Key |
|---|---|
| 1 | `player/<character>_<weapon>_<action>` |
| 2 | `player/<character>_<action>` |
| 3 | `player/service_unit_<action>` |

- **Actions:** `idle`, `run`, `dash`, `cut_1`, `cut_2`, `dash_strike`, `hurt`, `death`, `spawn`, `revive`.
- **Keep from the current sheets:** 48×48 cell, pivot 24,40, the four view names, `blade_layer`, and `hand` and `shoulder` sockets in every frame.
- **Do not mix characters.** If `idle`, `run`, `dash`, `hurt` or `death` is missing, the whole character falls back to `service_unit`.
- The collision radius stays 0.20 cells. A new silhouette must keep its feet inside the current contact shadow.
- One place changes in the renderer: `SteelArt.player_frame`.

## Sector

Sectors today are `cold` (waves 1 to 5), `ash` (6 to 10) and `dusk` (11 onward).

| Current sheet | Sector key |
|---|---|
| `world/tread` | `world/<sector>_tread` |
| `world/bulkhead` | `world/<sector>_bulkhead` |
| Backdrop | `sky/<sector>_well` |

- **Keep from the current sheets:** cell, pivot, number and order of columns. Bulkhead columns are wall masks 0 to 15, with E 1, S 2, W 4 and N 8.
- Cover, crates and drums are drawn by code in Steel, so replacing them needs a new draw hook.
- Art changes no walkable cell, spawn, trap or exit.
- **New sector IDs or wave ranges are a gameplay change** and need Salem's approval. A new look for an existing sector does not.
- Three places change: the floor cache, the wall draw and `ArchiveBackground.BASES`.

## Order of integration

1. The fragment passes `python -m tools.check_proposal`.
2. Salem accepts the review images.
3. Claude moves the source module into the shared generator, extends the lint and adds the entries with `wired` still false.
4. The draw hook and `wired: true` land together, with a check that Steel off is pixel-identical.
