"""Prepare a small web build without including the desktop virtual environment."""
from pathlib import Path
import json
import os
import tarfile
import tempfile
import zipfile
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
    "last_echo/steel_art.py", "last_echo/ui_panels.py", "last_echo/viewport.py", "last_echo/visual_background.py",
    "last_echo/difficulty.py", "last_echo/late_attacks.py", "last_echo/miniboss_attacks.py", "last_echo/steel_tactics.py",
)

def steel_files():
    kit = ROOT / "assets/steel_archive"
    manifest = kit / "manifest.json"
    yield manifest.relative_to(ROOT).as_posix()
    for entry in json.loads(manifest.read_bytes())["assets"].values():
        for name in (entry["path"], entry.get("double")):
            if name is None:
                continue
            path = kit
            for part in name.split("/"):
                if not part or part in (".","..") or part not in os.listdir(path):
                    raise ValueError(f"Missing or incorrectly cased Steel path: {name}")
                path = path / part
            yield path.relative_to(ROOT).as_posix()


def main():
    print("Private preview only. See docs/LICENSES_TODO.md before distribution.")
    names = set(MODULES) | set(RUNTIME_SHEETS) | {MOSS.relative_to(ROOT).as_posix()}
    names.update(steel_files())
    STAGE.parent.mkdir(exist_ok=True)
    # Keep previous previews intact. Every pack starts in an empty directory.
    stage = STAGE
    if stage.exists():
        stage = Path(tempfile.mkdtemp(prefix="archive_stage_", dir=STAGE.parent))
    for name in sorted(names):
        target = stage / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, target)
    # Pygbag scans the entry script for dependencies before importing the game.
    entry = stage / "main.py"
    prefix = b"import pygame\n"
    if os.environ.get("LAST_ECHO_ART") == "steel":
        prefix += b'import os\nos.environ["LAST_ECHO_ART"] = "steel"\n'
    entry.write_bytes(prefix + entry.read_bytes())
    print("Web source prepared at", stage, flush=True)
    subprocess.run([sys.executable, "-m", "pygbag", "--build", "--no_opt", "--width", "1280", "--height", "800", str(stage)], check=True)
    web = stage / "build/web"
    archive, = web.glob("*.apk")
    with zipfile.ZipFile(archive) as pack:
        for name in sorted(names):
            member = "assets/" + name
            if pack.read(member) != (stage / name).read_bytes():
                raise ValueError(f"Packaged content differs: {name}")
    # The browser fetches the tarball on the current Pygbag runtime.
    bundle, = web.glob("*.tar.gz")
    with tarfile.open(bundle) as pack:
        for name in sorted(names):
            with pack.extractfile("assets/" + name) as member:
                if member.read() != (stage / name).read_bytes():
                    raise ValueError(f"Web bundle differs: {name}")
    page = web / "index.html"
    pixel_style = """<style>
canvas{image-rendering:pixelated!important}
#canvas.emscripten{
  position:fixed!important; inset:0!important; margin:auto!important;
  width:640px!important; height:400px!important;
}
@media(min-width:1280px) and (min-height:800px){
  #canvas.emscripten{width:1280px!important;height:800px!important}
}
</style>
<script>
window.addEventListener("load", () => {
  for (const canvas of document.querySelectorAll("canvas")) {
    // Use the existing SDL context without claiming a WebGL canvas.
    const ctx = window.Module?.ctx;
    if (ctx?.canvas === canvas && "imageSmoothingEnabled" in ctx)
      ctx.imageSmoothingEnabled = false;
  }
});
</script>
<script>
window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
</script>
<script defer src="/_vercel/insights/script.js"></script>
<script>
window.si = window.si || function () { (window.siq = window.siq || []).push(arguments); };
</script>
<script defer src="/_vercel/speed-insights/script.js"></script>"""
    page.write_text(page.read_text(encoding="utf8")+pixel_style,encoding="utf8")


    print("Web bundle bytes", bundle.stat().st_size)
    print(f"Verified {len(names)} files. Archive {archive.stat().st_size} bytes.")
    print("Web directory bytes", sum(f.stat().st_size for f in web.rglob("*") if f.is_file()))


if __name__ == "__main__":
    main()
