"""Prepare a small web build without including the desktop virtual environment."""
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "build" / "web_stage"
MODULES = (
    "main.py", "last_echo_game.py", "camera.py", "collision.py", "constants.py",
    "enemy_visuals.py", "enemy_navigation.py", "gate_visuals.py", "grid_flags.py", "iso_projection.py",
    "knight_sprites.py", "asset_visuals.py", "moon_visuals.py", "mapgen.py",
    "render_queue.py", "rewards.py", "sprite_colors.py", "templates.py",
    "ui_panels.py", "visual_background.py",
)
ASSETS = (
    "assets/tileset.png", "assets/mage/Mage-Sheet.png",
    "assets/tower/Tower-Sheet.png", "assets/castle/castle-Sheet.png",
    "assets/knight/Spritesheets/With shadows/Idle.png",
    "assets/knight/Spritesheets/With shadows/Walk.png",
    "assets/knight/Spritesheets/With shadows/Run.png",
)


def main():
    for name in MODULES + ASSETS:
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
