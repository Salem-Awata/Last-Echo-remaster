# Last Echo

An isometric wave-based game built with Python and pygame-ce.

## Run locally

Create a virtual environment and install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Pass a seed directly to the game module for a repeatable map:

```powershell
.\.venv\Scripts\python.exe last_echo_game.py 12345
```

## Controls

- WASD moves. Shift runs.
- Mouse aims. Left click swings the sword.
- Space or right click dashes.
- M toggles the map. The mouse wheel changes zoom.
- Escape pauses. F1 toggles the obstacle overlay.
- In the shop, use 1–3 to buy, R to reroll, or Enter to continue.

## Project layout

- `main.py` starts the game.
- `last_echo_game.py` contains the game loop, state updates and rendering integration.
- `last_echo/` contains the supporting runtime modules. Map generation and obstacles live in `mapgen.py`, `templates.py` and `grid_flags.py`.
- NPC behavior and navigation live in `last_echo/npc_states.py` and `last_echo/enemy_navigation.py`.
- Camera, projection, visuals and sprites also live in `last_echo/`.
- `tests/` contains the automated test suite.
- `tools/` contains build and QA utilities.
- `docs/` contains project notes and `docs/previews/` holds development screenshots.
- `legacy/` contains preserved prototypes and lessons.

## Checks

```powershell
.\.venv\Scripts\python.exe -m unittest discover
```

The web build utility stages runtime files in `build/web_stage` and requires Pygbag:

```powershell
.\.venv\Scripts\python.exe tools/build_web.py
```
