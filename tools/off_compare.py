"""Compare the art gate's six fixed scenes without touching any reference.

    python -m tools.off_compare --out DIR               # this tree against docs/review/T00/reference
    python -m tools.off_compare --out DIR --rev SHA     # an older commit against the same references
    python -m tools.off_compare --out DIR --against DIR2  # this tree against earlier captures
    python -m tools.off_compare --out DIR --against DIR2 --art steel

Writes the captures, one expected/actual/difference strip per scene and
counts.json into --out. References are only ever read.
"""
import argparse
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT/"docs/review/T00/reference"
# Runs inside the checkout that is being captured, with the gate's own renderer.
CAPTURE = """
import sys
sys.path.insert(0, "tools/art")
import gate_render, scenes
gate_render.initialize(sys.argv[2] == "steel")
for scene in scenes.REFERENCE:
    gate_render.render(scene).save(sys.argv[1]+"/"+scene.name+".png")
"""


def capture(folder, root=ROOT, art="off"):
    folder = Path(folder).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PYTHONHASHSEED="0")
    subprocess.run([sys.executable, "-B", "-c", CAPTURE, str(folder), art],
                   cwd=root, env=env, check=True)


def capture_revision(folder, revision, art="off"):
    """Capture an older commit from a temporary copy. No branch is switched."""
    data = subprocess.check_output(["git", "archive", "--format=zip", revision,
                                    "last_echo_game.py", "last_echo", "assets"], cwd=ROOT)
    with tempfile.TemporaryDirectory() as temp:
        with zipfile.ZipFile(io.BytesIO(data)) as files:
            files.extractall(temp)
        shutil.copytree(ROOT/"tools/art", Path(temp)/"tools/art")
        capture(folder, temp, art)


def compare(expected, actual, strips=None):
    """Changed pixels per scene. A missing capture is an error, not a match."""
    counts = {}
    for path in sorted(Path(expected).glob("*.png")):
        if not (Path(actual)/path.name).is_file():
            raise FileNotFoundError(f"No capture for {path.name}")
        with Image.open(path) as a, Image.open(Path(actual)/path.name) as b:
            a, b = a.convert("RGB"), b.convert("RGB")
        if a.size != b.size:
            raise ValueError(f"{path.name}: {a.size} against {b.size}")
        difference = ImageChops.difference(a, b)
        # Any channel that differs marks the pixel, however small the change.
        red, green, blue = difference.split()
        mask = ImageChops.lighter(ImageChops.lighter(red, green), blue).point(lambda v: 255 if v else 0)
        counts[path.stem] = {"changed": mask.histogram()[255], "total": a.width*a.height,
                             "box": mask.getbbox()}
        if strips:
            board = Image.new("RGB", (3*a.width+16, a.height), (255, 0, 255))
            for i, part in enumerate((a, b, mask.convert("RGB"))):
                board.paste(part, (i*(a.width+8), 0))
            Path(strips).mkdir(parents=True, exist_ok=True)
            board.save(Path(strips)/f"strip_{path.name}")
    if not counts:
        raise FileNotFoundError(f"No pictures in {expected}")
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    parser.add_argument("--rev", help="capture this commit instead of the working tree")
    parser.add_argument("--against", default=REFERENCE, help="folder with the expected pictures")
    parser.add_argument("--art", choices=("off", "steel"), default="off")
    args = parser.parse_args()
    out = Path(args.out)
    if out.resolve() in (REFERENCE.resolve(), Path(args.against).resolve()):
        parser.error("--out must not be a reference folder")
    if args.rev:
        capture_revision(out, args.rev, args.art)
    else:
        capture(out, art=args.art)
    counts = compare(args.against, out, out/"strips")
    (out/"counts.json").write_text(json.dumps(counts, indent=1)+"\n", encoding="utf8")
    for name, c in counts.items():
        print(f"{name:8} {c['changed']:7} of {c['total']} changed  {c['box']}")


if __name__ == "__main__":
    main()
