# LAST ECHO — V0 Audit

**Status:** Read-only audit for owner review; no implementation approved by this document.
**Audit base:** `main` at `cc90488` (`Merge wave-transition and rendering fixes`).
**Related draft:** PR #4, head `419096b`, is open and unmerged.
**Sources:** current remaster code, `docs/LEGACY_SPEC.md`, `legacy/old_main.py`, and the game-design brief pasted in the conversation.
**Source limitation:** `docs/GAME_DESIGN.md` is not present in the repository or restored uploads. Section 10 references below therefore use the pasted brief, not a claim that the missing file was read.

## Five-line “what changed and why”

1. No code was changed for this audit; PR #4 remains a separate, unmerged draft.
2. The waist-gun appearance comes from a fixed screen-space draw offset, not a real hand or shoulder anchor.
3. Aiming uses world coordinates, but bullets and muzzle effects use a separate ground-plane origin, so they do not share the visible gun muzzle.
4. The recommended next work is review and planning of sprites, depth order, UI, and run structure—not continued implementation yet.
5. `ef8f39f` is confirmed in `main` and in PR #4’s base; the missing `GAME_DESIGN.md` and unavailable browser tools are explicit audit limitations.

## 1. Why the gun is at the waist, and how aim/muzzle work today

### Player drawing and anchors

In `last_echo_game.py:524-556` on the audit base, the Warden is still a collection of geometric shapes. There is no sprite sheet, facing state, hand anchor, shoulder anchor, or muzzle metadata.

- `cam.world_to_screen(player.x, player.y)` supplies the projected position.
- `y` is shifted by `cam.zoomed_half_height`, putting the drawing anchor at the projected tile center/foot region.
- The gun is a line beginning at `(x, y - 17 * zoom)` (`last_echo_game.py:530-533`). That fixed upward offset is around the lower torso/waist area.
- The endpoint uses `player.aim_x * 26 * zoom` horizontally and `player.aim_y * 13 * zoom` vertically. This approximates an isometric direction but is not derived from a hand anchor or a facing-specific sprite.
- The arms are fixed lines and do not move to hold that gun. Consequently, changing the mouse direction moves the barrel line but does not create a real hand/shoulder posing system.

The required model is a metadata chain:

```text
world player position
  -> facing
  -> hand anchor in sprite space
  -> muzzle offset in world space
  -> projectile, laser, and muzzle-flash origin
```

Visual height may be an upward screen offset, but collision and aim must remain on the ground plane.

### Aim, bullets, and muzzle effects

- `last_echo_game.py:831` converts mouse screen coordinates with `cam.screen_to_map(...)`.
- `last_echo_game.py:239-243` subtracts the player’s world position and normalizes the result into `aim_x/aim_y`.
- `last_echo_game.py:247-250` creates a projectile `0.4` world units ahead of the player, using that same world vector.
- `last_echo_game.py:585-590` draws the projectile at its world ground position.
- `last_echo_game.py:593-599` draws the muzzle effect at that same world position, without the gun’s visual height offset.

Thus the visible barrel and the actual shot origin are disconnected. PR #4’s draft render queue changes object ordering only; it does not fix this anchor/muzzle mismatch.

Enemies are also still generic shapes: `draw_enemy()` at `last_echo_game.py:559-582` draws nearly the same red rounded body, circle, and lines for every enemy, with hit flash and a conditional health bar as the main variations.

## 2. Pygbag-compatible sprite plan

### Proposed representation

- Generate sprites in Python with `pygame.draw` onto transparent `pygame.Surface` objects.
- Generate and cache them once during loading; do not create sprite surfaces in the gameplay loop.
- Cache by actor, facing, frame, and a small set of zoom buckets.
- Store per-sprite metadata: foot anchor, hand anchor, muzzle offset, sprite height, and shadow anchor.
- Support eight facings, or four facings with cached mirrored variants.
- Start with three frames per actor: idle, move, and attack/action.
- Keep hit flashes, death effects, glows, and shadows as separate cached effects where practical.
- For mirrored facings, transform hand and muzzle metadata as well as pixels; a screen mirror must not silently change the world-space shot direction.

### Memory estimate

These are raw RGBA estimates before Pygame surface overhead, UI/glow caches, and zoom buckets. The actor count assumption is one Warden + ten enemies + two bosses = 13 actors.

| Sprite size and layout | Frames per actor | Memory per actor | 13 actors at that size |
|---|---:|---:|---:|
| 64×64, 8 facings × 3 frames | 24 | 0.375 MiB | 4.88 MiB |
| 64×64, 4 facings × 3 frames | 12 | 0.188 MiB | 2.44 MiB |
| 96×96, 8 facings × 3 frames | 24 | 0.844 MiB | 10.97 MiB |
| 128×128 boss, 8 facings × 3 frames | 24 | 1.5 MiB per boss | 3 MiB for both bosses |

### CPU estimate and risks

- Startup performs a few hundred small surface generations; normal frames become cached blits rather than repeated shape rasterization. Exact startup CPU time must be measured once the factory exists.
- Continuous camera zoom is a design risk. Scaling a cached sprite every frame can create surfaces and violate the no-per-frame-surface rule. Use cached zoom buckets or explicitly approve another scaling policy.
- Isometric depth sorting must use the foot anchor, not the sprite’s top-left corner.
- Tall sprites can occlude actors incorrectly and may need wall splitting or occlusion anchors.
- Low cover must remain low enough not to hide actors in front of it.
- Browser memory and startup time are unmeasured until the sprite factory and a Pygbag build exist.

## 3. Next five commits, pairing logic and look

PR #4 (`419096b`) is already the render-queue draft. It should be reviewed and, if approved, merged separately; it must not be duplicated. After that review, the next five **new** commits are proposed as follows:

1. **Warden sprite + hand/muzzle anchors + world-space shot origin**
   Include the 8-facing contact sheet and projectile-origin/collision tests. This combines the hero look step with the collision/raycast step because raycasts need the muzzle origin.
2. **Navigation repair + Stalker AI + Stalker sprite/effects**
   Include navigation/AI tests and the Stalker contact sheet.
3. **Ranger AI + sprite + eye telegraph**
   Include line-of-sight/ranged tests and the Ranger contact sheet.
4. **Brute AI + sprite + charge-lane telegraph**
   Include charge/collision/stun tests and the Brute contact sheet.
5. **Ravager AI + sprite + wind-up/combo telegraph**
   Include combo/flanking tests and the Ravager contact sheet.

Each enemy commit follows **AI + look + test + contact-sheet image**. The reorder is intentional: collision belongs with the Warden muzzle work, and navigation belongs with the first enemy that needs it. Remaining enemies should follow one at a time; bosses, UI, and polish should not jump ahead of that pipeline.

## 4. Contact-sheet tool plan

Proposed future tool: `tools/contact_sheet.py`. It has not been created.

For the Warden and every enemy/boss, generate one image per actor containing:

- rows for all facings;
- columns for the three animation frames;
- 1× and 3× review panels;
- a cyan cross at the foot anchor;
- a magenta marker at the muzzle point;
- facing, frame, and anchor-coordinate labels;
- optionally a short shot-direction line from the muzzle.

The tool should import the same sprite factory and metadata used by runtime, preventing the review images from drifting away from the game. It may save PNGs for desktop review only; runtime must continue generating and caching its own surfaces and must not depend on those PNG files. This preserves Pygbag compatibility.

## 5. HUD/menu restyle and legacy UI portability

### Proposed restyle

`docs/GAME_DESIGN.md` is missing, so this plan uses section 10 from the pasted brief:

- dark translucent panels, cyan outlines, 8 px spacing, a small font ladder, and visible hover/pressed/keyboard-focus states;
- top left: integrity and shield;
- top center: wave, enemies remaining, segment progress;
- top right: score, coins, and minimap;
- bottom left: dash, Echo cooldown, Rail charge;
- bottom right: current weapon, MK level, cooldown, and numbered weapon slots;
- Armory: three cards with rarity strip, icon, effect lines, price pill, click/1–3 selection, and five-second auto-skip;
- title, pause, death, and settings screens using the same components, with no UI over the arena center.

The current `draw_hud()` at `last_echo_game.py:652` is prototype UI. The game-over overlay also creates a `pygame.Surface` at `last_echo_game.py:697`; that allocation should be cached during a future UI restyle.

### What can be ported from `legacy/old_main.py`

`legacy/old_main.py` is present and was inspected.

- `ui_panel` and `ui_button` at `legacy/old_main.py:791-815` are the closest reusable primitives. They are simple Pygame drawing helpers, but they depend on legacy `UI`, `RADIUS`, `draw_text`, `mix`, and font-cache code. They can be reused literally only after those small dependencies are supplied and adapted; they are not a complete drop-in UI system.
- The HUD layout in `draw_hud()` at `legacy/old_main.py:6282` and later is a useful visual reference, but it is coupled to the old `Game`, player fields, `sx/sy` scaling, old weapon/dash/Echo state, and flat-screen input model. Do not copy it unchanged into the isometric remaster.
- The Armory card drawing in `draw_shop()` at `legacy/old_main.py:6460` and later has useful card layout ideas, but it is coupled to old card dictionaries, prices, shop phase, coins, selection state, and click handlers. Port the design pattern, not the implementation as-is.
- No complete legacy HUD, menu, or Armory screen can be confirmed as portable unchanged. Reimplement those screens against the current game state and the new design system. The legacy text cache is a useful caching model, but browser audio and other legacy behavior still require separate Pygbag verification.

## 6. Brief/code/mapgen/Pygbag contradictions and risks

Because `docs/GAME_DESIGN.md` is absent, this is an audit against the pasted brief rather than a direct file-to-file comparison.

- **Run structure:** the brief describes a persistent room-to-room run; the current generator creates a new map for each wave and moves the player to its spawn.
- **Wave 1:** the only room is the start room, so no arena/boss template is stamped. The brief’s Foundry-first-wave expectation is not met.
- **Bosses:** `templates.py:25` recognizes Architect waves 10 and 20 only. Echo bosses on waves 5/15/25 are not implemented.
- **Features:** weapons, dash, Echo ability, shop/passives, leaderboard, settings, room locking, and a real minimap are not implemented in the remaster.
- **Rendering:** `main` still has separate behind-player/front-player wall passes. PR #4’s unified queue is only a draft. In that draft, props remain F1/debug-only until collision flags are wired.
- **Performance:** the renderer still iterates all floor entries each frame. Larger maps and additional sprites need culling and measurement.
- **Sprite caching versus zoom:** continuous zoom conflicts with a strict cached-surface/no-per-frame-allocation rule unless zoom buckets or another policy are chosen.
- **Pygbag:** generated/cached Pygame surfaces and the existing async loop are compatible goals, but no threads or new runtime dependencies should be introduced. Contact-sheet PNGs are development tools, not runtime assets. `requirements.txt` still lists NumPy, so the actual web dependency path needs verification.
- **Verification limits:** this environment has neither `pygame` nor `pygbag`; desktop and browser checks could not be run.

## 7. Current wave experience and the A/B cost

`rooms_for_wave()` is at `mapgen.py:132`. With default template settings, generated modules use the native 18×10 minimum. The following was checked with seed 42; actual room count can be slightly below target when generation stalls, although these examples matched their targets.

| Wave | Target/actual rooms | Current player experience |
|---|---:|---|
| 1 | 1 / 1 | One 18×10 start room, no template stamp. Enemies spawn in that same room because there is no non-start room. |
| 5 | 3 / 3 | A new three-room map with 18×10 modules: start, boss, and one other room in the inspected seed. Foundry stamps eligible arena/boss rooms; the start room is unstamped. The player is moved to the new spawn. |
| 10 | 5 / 5 | A new five-room map with 18×10 modules. Only the boss room receives Architect’s Gate; ordinary arena rooms are unstamped on this boss wave. The player is moved to the new spawn. |

There is no persistent room chain, door locking, Armory visit, or room-to-room traversal.

### A — new map every wave

**Lower implementation cost and the recommended interim structure.** It preserves the tested generator and cooperative next-wave preparation. Its costs are repeated generation as maps grow, less coherent station-run storytelling, and no persistent doors, Armory location, discovered-room minimap, or room progression. Wave 1 still needs a separate design decision.

### B — one map per run with room-to-room progression

This better matches the brief but is a larger redesign: persistent room state, locked/cleared doors, per-room spawning, traversal and camera transitions, Armory placement and purchase state, discovered-room minimap behavior, boss/run progression, retry/reset semantics, and validation of the complete persistent map. It may generate once per run or sector instead of every wave, but initial loading and architectural complexity increase.

## 8. Giving wave 1 a Foundry-style layout

### Option 1: add a second combat room

- Change wave 1 from one room to start + combat room.
- Stamp Foundry in the combat room while keeping the start room clear.
- This preserves the current arena/boss stamping rule and spawn safety.
- Cost: the room-count formula and old tests must be updated deliberately. The current native minimum makes the new room 18×10 unless a separate small-template rule is approved.

### Option 2: use a light Foundry layout in the start room

- Keep one room and add a reduced Foundry arrangement.
- Keep spawn, center, doors, and firing lanes clear.
- Cost: a special start-room stamping exception, new keepout rules, and fairness/validation tests. The full Foundry defining walls may not fit safely.

**Recommendation:** choose Option 1 if wave 1 must immediately show Foundry combat. Otherwise, keep wave 1 as a safe start room and introduce Foundry at wave 2 rather than adding a special case.

## 9. Commit ancestry confirmation

- `ef8f39f` is **“Native template sizing and cooperative wave generation.”**
- `git merge-base --is-ancestor ef8f39f main` returned success; `origin/main` also contains it.
- PR #4’s API base is `main` at `cc90488bb642b33833e28d15c1d15de72cd908a2`, so **`ef8f39f` is in PR #4’s base**.
- PR #4’s head is `419096b737fea6eba92c643309f6f97e121f023a`; it remains **open, draft, and unmerged**. This audit did not merge it or continue building.

## Verification limits

- `pygame` import failed with `ModuleNotFoundError`; `pygbag` is not installed.
- No F9/T/F1 visual inspection, contact-sheet generation, desktop run, or browser wave-transition measurement was performed.
- `docs/GAME_DESIGN.md` was not available; `legacy/old_main.py` was available and inspected.
- This audit created no code changes. The only requested deliverable is `docs/V0_AUDIT.md`.
