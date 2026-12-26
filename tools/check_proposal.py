"""Check an art team's manifest fragment before integration.

    python -m tools.check_proposal docs/review/<TASK>/manifest_proposal.json [--root DIR]

DIR holds the exported PNGs (default: the fragment's folder). A PNG that does not
exist yet is reported as pending, not as a failure. Nothing is written.
"""
import argparse
import json
from pathlib import Path
import re

from last_echo.weapons import WEAPONS

KIT = Path(__file__).resolve().parents[1]/"assets/steel_archive/manifest.json"
FIELDS = {"key": str, "path": str, "cell": list, "pivot": list, "rows": list, "frames": int,
          "durations_ms": list, "sockets": list, "mirror_allowed": bool, "priority": str,
          "palette_version": int, "hit_markers": list, "wired": bool}
# Action part of a body key, and the weapon whose phases it must follow.
BODY = re.compile(r"player/[a-z0-9_]+?_(%s)_(cut_1|cut_2|thrust|snap|dash_strike)$" % "|".join(WEAPONS))


def check_entry(e, live, root):
    bad = [f"missing or wrong type: {k}" for k, t in FIELDS.items() if type(e.get(k)) is not t]
    if bad:
        return bad, True
    (w, h), (x, y) = e["cell"], e["pivot"]
    rows, frames = len(e["rows"]), e["frames"]
    if not re.fullmatch(r"[a-z]+/[a-z0-9_]+", e["key"]) or e["path"] != e["key"]+".png":
        bad.append("key must be folder/snake_case and path must be key.png")
    if e["key"] in live and "replaces" not in e:
        bad.append("key already exists in the live manifest")
    if not (0 <= x < w and 0 <= y < h):
        bad.append("pivot outside the cell")
    if len(e["durations_ms"]) != frames or min(e["durations_ms"], default=-1) < 0:
        bad.append("one duration per frame is required")
    if len(e["sockets"]) != rows or any(len(r) != frames for r in e["sockets"]):
        bad.append("sockets must be indexed by row, then frame")
    elif any(not (0 <= u < w and 0 <= v < h) for r in e["sockets"] for f in r for u, v in f.values()):
        bad.append("socket outside the cell")
    if any(not 0 <= i < frames for i in e["hit_markers"]):
        bad.append("hit marker outside the clip")
    if e["wired"] or e["palette_version"] != 1 or e["priority"] not in ("P0", "P1", "P2"):
        bad.append("needs wired=false, palette_version=1 and priority P0, P1 or P2")
    if e["key"].startswith("player/") and len(e.get("blade_layer", ())) != rows:
        bad.append("body sheets need one blade_layer per row")
    body = BODY.match(e["key"])
    if body and not bad:
        spec, hits, d = WEAPONS[body[1]], e["hit_markers"], e["durations_ms"]
        phases = ((sum(d[:hits[0]]), sum(d[i] for i in hits), sum(d[hits[-1]+1:])) if hits else ())
        if phases != (spec.anticipation_ms, spec.active_ms, spec.recovery_ms):
            bad.append(f"phases {phases} differ from the {spec.id} contract")
    pending = False
    for name, z in ((e["path"], 1), (e.get("double"), 2)):
        if not name:
            continue
        file = root/name
        if not file.is_file():
            pending = True
            continue
        from PIL import Image
        palette = {tuple(bytes.fromhex(c.lstrip("#"))) if isinstance(c, str) else tuple(c[:3])
                   for c in json.loads(KIT.read_bytes())["palette"]}
        with Image.open(file) as image:
            if image.size != (w*frames*z, h*rows*z):
                bad.append(f"{name} is {image.size}, expected {(w*frames*z, h*rows*z)}")
            colors = image.convert("RGBA").getcolors(1 << 24)
            if {c[3] for _, c in colors} - {0, 255} or {c[:3] for _, c in colors} - palette:
                bad.append(f"{name} uses partial alpha or colors outside palette v1")
    return bad, pending


def check(path, root=None):
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf8"))
    live = json.loads(KIT.read_bytes())["assets"]
    errors, waiting = [], 0
    if not isinstance(data.get("version"), int) or not isinstance(data.get("entries"), list):
        return ["the fragment needs an integer version and an entries list"], 0
    keys = [e.get("key") for e in data["entries"]]
    errors += [f"{k}: duplicate key" for k in sorted({str(k) for k in keys if keys.count(k) > 1})]
    for e in data["entries"]:
        bad, pending = check_entry(e, live, Path(root) if root else path.parent)
        errors += [f"{e.get('key')}: {b}" for b in bad]
        waiting += pending
    return errors, waiting


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("fragment")
    parser.add_argument("--root")
    args = parser.parse_args()
    errors, waiting = check(args.fragment, args.root)
    print("\n".join(errors) or "PASS fragment", f"| {waiting} sheets without PNG yet")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
