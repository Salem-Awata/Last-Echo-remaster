"""Prepare a small web build without including the desktop virtual environment."""
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "build" / "archive_stage"
sys.path.insert(0, str(ROOT))
from last_echo.assets_config import RUNTIME_SHEETS, MOSS
MODULES = (
    "main.py", "last_echo/echo_mind.py", "last_echo/assets_config.py", "last_echo/audio.py", "last_echo_game.py", "last_echo/__init__.py", "last_echo/camera.py", "last_echo/collision.py", "last_echo/constants.py",
    "last_echo/enemy_visuals.py", "last_echo/enemy_navigation.py", "last_echo/character_sprites.py", "last_echo/npc_states.py", "last_echo/machines.py", "last_echo/traps.py", "last_echo/grid_flags.py", "last_echo/iso_projection.py",
    "last_echo/knight_sprites.py", "last_echo/asset_visuals.py", "last_echo/moon_visuals.py", "last_echo/mapgen.py",
    "last_echo/render_queue.py", "last_echo/rewards.py", "last_echo/sprite_colors.py", "last_echo/templates.py",
    "last_echo/ui_panels.py", "last_echo/visual_background.py",
)
def main():
    # Local playtest staging only. No publication or distribution manifest.
    print("Private preview only. See docs/LICENSES_TODO.md before distribution.")
    local_art = (MOSS,)
    for name in MODULES + RUNTIME_SHEETS + tuple(p.relative_to(ROOT).as_posix() for p in local_art):
        source = ROOT / name
        if not source.is_file():
            raise FileNotFoundError(source)
        target = STAGE / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    print("Web source prepared at", STAGE, flush=True)
    subprocess.run(["pygbag", "--build", str(STAGE)], check=True)
    page = STAGE / "build/web/index.html"
    pixel_style = """<style>canvas{image-rendering:pixelated!important}</style>
<script>
window.addEventListener("load", () => {
  for (const canvas of document.querySelectorAll("canvas")) {
    // Use the existing SDL context without claiming a WebGL canvas.
    const ctx = window.Module?.ctx;
    if (ctx?.canvas === canvas && "imageSmoothingEnabled" in ctx)
      ctx.imageSmoothingEnabled = false;
  }
});
</script>"""
    page.write_text(page.read_text(encoding="utf8")+pixel_style,encoding="utf8")


if __name__ == "__main__":
    main()
