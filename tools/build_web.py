"""Prepare a small web build without including the desktop virtual environment."""
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "build" / "web_stage"
sys.path.insert(0, str(ROOT))
from last_echo.character_sprites import RUNTIME_SHEETS
MODULES = (
    "main.py", "last_echo/audio.py", "last_echo_game.py", "last_echo/__init__.py", "last_echo/camera.py", "last_echo/collision.py", "last_echo/constants.py",
    "last_echo/enemy_visuals.py", "last_echo/enemy_navigation.py", "last_echo/character_sprites.py", "last_echo/npc_states.py", "last_echo/gate_visuals.py", "last_echo/grid_flags.py", "last_echo/iso_projection.py",
    "last_echo/knight_sprites.py", "last_echo/asset_visuals.py", "last_echo/moon_visuals.py", "last_echo/mapgen.py",
    "last_echo/render_queue.py", "last_echo/rewards.py", "last_echo/sprite_colors.py", "last_echo/templates.py",
    "last_echo/ui_panels.py", "last_echo/visual_background.py",
)
ASSETS = (
    "assets/tileset.png", "assets/mage/Mage-Sheet.png",
    "assets/tower/Tower-Sheet.png", "assets/castle/castle-Sheet.png",
    "assets/knight/Spritesheets/With shadows/Idle.png",
    "assets/knight/Spritesheets/With shadows/Walk.png",
    "assets/knight/Spritesheets/With shadows/Run.png",
    "assets/knight/Spritesheets/With shadows/TakeDamage.png",
    "assets/knight/Spritesheets/With shadows/Rolling.png",
)


def main():
    for name in MODULES + ASSETS + RUNTIME_SHEETS:
        source = ROOT / name
        if not source.is_file():
            raise FileNotFoundError(source)
        target = STAGE / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    print("Web source prepared at", STAGE, flush=True)
    subprocess.run(["pygbag", "--build", str(STAGE)], check=True)


if __name__ == "__main__":
    main()
