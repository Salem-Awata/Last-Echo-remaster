"""Strict review of a delivered art package, before it is shown in the weapon lab.

    python -m tools.review_package FOLDER_OR_ZIP [more packages] [--matrix FILE.md]

tools.check_proposal stays the quick check while art is still being drawn. This one is
for deliveries: every declared PNG must exist and match. Only JSON and PNG files are
read. Scripts in a package are listed and never run. Nothing in the live kit changes.
Exit code 1 means that something is blocked.
"""
import argparse
from dataclasses import dataclass, field
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tempfile
import zipfile

from PIL import Image, ImageChops, UnidentifiedImageError

from tools.check_proposal import KIT, check_entry

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT/"docs/review/C02/manifest_proposal.json"
VIEWS = ["front_right", "rear_right", "front_left", "rear_left"]
LAYERS = ["over", "behind", "over", "behind"]
CHARACTERS = ("relay_tech",)
# Bodies without sword strikes, spawn or revive. A lab that never plays those may ask for one
# by name. Without that request their keys stay unknown and blocked.
RANGED_CHARACTERS = ("longshot",)
SECTORS = ("switchyard",)
# Without these five the whole character falls back. The others would swap the actor
# in the middle of play, so the character is held out of the playable choice.
CORE_ACTIONS = ("idle", "run", "dash", "hurt", "death")
# This character's strikes are drawn for one weapon, so its name is part of the key.
PLAY_ACTIONS = ("capacitor_cut_1", "capacitor_cut_2", "capacitor_dash_strike", "spawn", "revive")
INSPECTION_ACTIONS = ("attack_ready",)
# Live sheet: the room's sheet that may take its place. Columns the live sheet does not
# have stay in the gallery.
WORLD_SHEETS = {"tread": "floor", "bulkhead": "wall"}
# Room sheets that nothing draws: cell, pivot, frames and the missing hook. They are
# still checked, so that the picture and the hook can be judged apart.
FLOOR_HOOK, PROP_HOOK = "nothing places it on the floor", "cover and props are drawn from code"
WORLD_EXTRAS = {
    "corner": ([48, 48], [24, 12], 8, FLOOR_HOOK), "decal": ([48, 48], [24, 12], 6, FLOOR_HOOK),
    "indicator": ([48, 48], [24, 12], 6, "nothing places or animates it on the floor"),
    "cover": ([48, 48], [24, 36], 2, PROP_HOOK), "cabinet": ([48, 72], [24, 60], 1, PROP_HOOK),
    "drum": ([48, 72], [24, 60], 1, PROP_HOOK), "insulator": ([48, 72], [24, 60], 1, PROP_HOOK),
    "switch": ([48, 72], [24, 60], 1, PROP_HOOK)}
# Sheets that nothing draws today, whatever their quality.
NO_HOOK = {"fx/echo_core_shield": "nothing draws a shield under the player",
           **{f"world/{s}_{n}": e[3] for s in SECTORS for n, e in WORLD_EXTRAS.items()}}
INSPECT = ("weapons/stackbreaker_master", "weapons/rail_lance_master", "weapons/arc_baton_master",
           "icons/stackbreaker", "icons/rail_lance", "icons/arc_baton", "icons/echo_core", "ui/echo_core_chip")
MAX_FILE, MAX_FILES = 16*2**20, 4000


@dataclass
class Item:
    key: str
    entry: dict
    root: Path
    package: str
    problems: list = field(default_factory=list)
    note: str = ""

    @property
    def accepted(self):
        return not self.problems


@dataclass
class Review:
    items: dict = field(default_factory=dict)
    errors: list = field(default_factory=list)      # Whole-package problems.
    ignored: list = field(default_factory=list)     # Files that were not read.

    @property
    def ok(self):
        return not self.errors and all(i.accepted for i in self.items.values())

    def accepted(self):
        return {} if self.errors else {k: i for k, i in self.items.items() if i.accepted}


def live_entries():
    return json.loads(KIT.read_bytes())["assets"]


def contract_entries():
    return {e["key"]: e for e in json.loads(CONTRACT.read_text(encoding="utf8"))["entries"]}


def live_name(action):
    """The live action that a character's sheet stands for."""
    return action.removeprefix("capacitor_")


def expected(key, live, contract, ranged=()):
    """The sheet this key must match in layout, or None for an unknown ID."""
    for name in ranged:
        action = key.removeprefix(f"player/{name}_")
        if action != key and action in CORE_ACTIONS:
            return live["player/service_unit_"+action]
    if key in contract:
        return contract[key]
    for name in CHARACTERS:
        action = key.removeprefix(f"player/{name}_")
        if action != key:
            if action in INSPECTION_ACTIONS:
                return live["player/service_unit_idle"]
            return (contract.get("player/service_unit_"+action) or
                    (live["player/service_unit_"+live_name(action)]
                     if action in CORE_ACTIONS+PLAY_ACTIONS else None))
    for name in SECTORS:
        part = key.removeprefix(f"world/{name}_")
        for sheet, own in WORLD_SHEETS.items():
            if part == own:
                return live["world/"+sheet]
        if part in WORLD_EXTRAS:
            cell, pivot, frames, _ = WORLD_EXTRAS[part]
            return {"cell": cell, "pivot": pivot, "rows": ["fixed"], "frames": frames,
                    "sockets": [[{}]], "double": True}
    return None


# ------------------------------------------------------------- opening a package

def unsafe_name(name):
    """Why an archive member or declared path must not be opened, or an empty string."""
    parts = PurePosixPath(name).parts
    if not name or "\\" in name or "\0" in name or name.startswith("/") or re.match(r"[A-Za-z]:", name):
        return "absolute or not a plain relative path"
    if ".." in parts:
        return "leaves the package"
    return ""


def unpack(archive, folder, review):
    """Copy only JSON and PNG members. Returns False when the archive is refused."""
    try:
        pack = zipfile.ZipFile(archive)
    except (OSError, zipfile.BadZipFile) as error:
        review.errors.append(f"{archive}: not a readable ZIP ({error})")
        return False
    with pack:
        members = [m for m in pack.infolist() if not m.is_dir()]
        before = len(review.errors)
        names = set()
        if len(members) > MAX_FILES:
            review.errors.append(f"{archive}: more than {MAX_FILES} files")
        for m in members:
            # Zipfile cleans names up, so check what the archive really stores.
            why = unsafe_name(m.orig_filename)
            if stat.S_ISLNK(m.external_attr >> 16):
                why = "is a link"
            elif m.filename.lower() in names:
                why = "appears twice"
            elif m.file_size > MAX_FILE:
                why = "is larger than 16 MB"
            names.add(m.filename.lower())
            if why:
                review.errors.append(f"{archive}: {m.orig_filename!r} {why}")
        if len(review.errors) > before:
            return False
        for m in members:
            if Path(m.filename).suffix.lower() not in (".json", ".png"):
                review.ignored.append(m.filename)
                continue
            target = folder/m.filename
            try:
                data = pack.read(m)
            except (zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError) as error:
                review.errors.append(f"{archive}: {m.filename} cannot be read ({error})")
                return False
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    return True


def no_repeats(pairs):
    names = [name for name, _ in pairs]
    if len(set(names)) != len(names):
        raise ValueError("the same field appears twice in one object")
    return dict(pairs)


def fragments(folder, label, review):
    """Every JSON file with an entries list. Malformed JSON is an error."""
    found = []
    for base, folders, files in os.walk(folder):
        folders.sort()
        for name in sorted(files):
            path = Path(base)/name
            shown = f"{label}/{path.relative_to(folder).as_posix()}"
            if path.suffix.lower() != ".json":
                if path.suffix.lower() != ".png":
                    review.ignored.append(shown)
                continue
            if path.is_symlink() or path.stat().st_size > MAX_FILE:
                review.errors.append(f"{shown}: a link or larger than 16 MB")
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=no_repeats)
            except (ValueError, RecursionError) as error:
                review.errors.append(f"{shown}: malformed JSON ({error})")
                continue
            if isinstance(data, dict) and str(data.get("key")).endswith(INSPECTION_ACTIONS):
                # An inspection pose may come alone, outside the import fragments.
                found.append((path, shown, [data]))
                continue
            if not isinstance(data, dict) or "entries" not in data:
                if "manifest" in name or "fragment" in name:
                    review.errors.append(f"{shown}: has no entries list")
                continue
            if type(data.get("version")) is not int or data["version"] != 1:
                review.errors.append(f"{shown}: version must be 1")
            if not isinstance(data["entries"], list) or not data["entries"]:
                review.errors.append(f"{shown}: the entries list is empty or not a list")
                continue
            found.append((path, shown, data["entries"]))
    if not found and not any(e.startswith(label) for e in review.errors):
        review.errors.append(f"{label}: no manifest fragment found")
    return found


# ------------------------------------------------------------- checking one entry

def numbers(value, count=None):
    return (isinstance(value, list) and all(type(v) is int for v in value)
            and (count is None or len(value) == count))


def shape_problems(e):
    """Types first, so that no later check can trip over a malformed entry."""
    bad = []
    if not numbers(e.get("cell"), 2) or not all(1 <= v <= 1024 for v in e["cell"]):
        bad.append("cell must be two positive whole numbers")
    if not numbers(e.get("pivot"), 2):
        bad.append("pivot must be two whole numbers")
    if type(e.get("frames")) is not int or not 1 <= e["frames"] <= 64:
        bad.append("frames must be 1 to 64")
    rows = e.get("rows")
    if (not isinstance(rows, list) or not 1 <= len(rows) <= 64
            or any(type(r) not in (str, int, float) for r in rows) or len(set(rows)) != len(rows)):
        bad.append("rows must be a list of different names or bearings")
    for name in ("durations_ms", "hit_markers"):
        if not numbers(e.get(name)):
            bad.append(f"{name} must be a list of whole numbers")
    sockets = e.get("sockets")
    if not (isinstance(sockets, list) and all(
            isinstance(row, list) and all(
                isinstance(cell, dict) and all(numbers(p, 2) for p in cell.values()) for cell in row)
            for row in sockets)):
        bad.append("sockets must be rows of frames of named [x, y] points")
    if "blade_layer" in e and not isinstance(e["blade_layer"], list):
        bad.append("blade_layer must be a list")
    return bad


def file_problem(root, name):
    """Why a declared PNG cannot be opened safely, or an empty string."""
    why = unsafe_name(name)
    if why:
        return why
    path = root
    for part in PurePosixPath(name).parts:
        if not path.is_dir() or part not in os.listdir(path):
            return "is missing (names are case-sensitive)"
        path = path/part
        if path.is_symlink():
            return "is a link"
    if root.resolve() not in path.resolve().parents:
        return "leaves the package"
    if not path.is_file() or path.stat().st_size > MAX_FILE:
        return "is not a file of at most 16 MB"
    return ""


def picture_problems(e, root, needs_double):
    bad, sheets = [], {}
    double = e.get("double")
    if double is None:
        if needs_double:
            bad.append("double is not declared")
    elif double != e["key"]+"_2x.png":
        bad.append("double must be key_2x.png")
    for name, z in ((e["path"], 1), (double, 2)):
        if name is None:
            continue
        if not isinstance(name, str):
            bad.append("path and double must be text")
            continue
        why = file_problem(root, name)
        if why:
            bad.append(f"{name} {why}")
            continue
        size = e["cell"][0]*e["frames"]*z, e["cell"][1]*len(e["rows"])*z
        try:
            with Image.open(root/name) as image:
                # Compare the header before decoding, so a huge picture is never unpacked.
                if image.format != "PNG" or image.size != size:
                    bad.append(f"{name} is {image.format} {image.size}, expected PNG {size}")
                    continue
                sheets[z] = image.convert("RGBA")
        except (OSError, SyntaxError, ValueError, UnidentifiedImageError,
                Image.DecompressionBombError) as error:
            bad.append(f"{name} cannot be read ({error})")
    return bad, sheets


def frame_problems(e, sheets):
    bad = []
    sheet, (w, h) = sheets[1], e["cell"]
    if 2 in sheets and ImageChops.difference(
            sheet.resize(sheets[2].size, Image.Resampling.NEAREST), sheets[2]).getbbox(alpha_only=False):
        bad.append("the 2x sheet is not an exact doubled copy")
    for r, row in enumerate(e["rows"]):
        cells = [sheet.crop((i*w, r*h, i*w+w, r*h+h)) for i in range(e["frames"])]
        if any(c.getchannel("A").getbbox() is None for c in cells):
            bad.append(f"row {row} has an empty frame")
        # The contract asks for a different picture in every timed frame.
        if sum(e["durations_ms"]) and len({c.tobytes() for c in cells}) != len(cells):
            bad.append(f"row {row} repeats a frame")
    return bad


def layout_problems(e, wanted):
    """Compare with the contract sheet, or with the live sheet that would be replaced."""
    key, bad = e["key"], []
    for name in ("cell", "pivot", "rows"):
        if e[name] != wanted[name]:
            bad.append(f"{name} is {e[name]}, expected {wanted[name]}")
    inspection = key.endswith(INSPECTION_ACTIONS)
    room = key.startswith("world/") and key.rsplit("_", 1)[-1] in WORLD_SHEETS.values()
    if room and e["frames"] < wanted["frames"]:
        bad.append(f"frames is {e['frames']}, the live sheet needs {wanted['frames']}")
    if not inspection and not room and e["frames"] != wanted["frames"]:
        bad.append(f"frames is {e['frames']}, expected {wanted['frames']}")
    if "states" in wanted and e.get("states", wanted["states"]) != wanted["states"]:
        bad.append(f"states must stay {wanted['states']}")
    needed = ()
    if key.startswith("player/"):
        needed = ("hand", "shoulder")
        if e.get("blade_layer") != LAYERS:
            bad.append(f"blade_layer must be {LAYERS}")
    elif "grip" in wanted["sockets"][0][0]:
        needed = ("grip", "tip")
    if needed:
        cells = [cell for row in e["sockets"] for cell in row]
        if any(not set(needed) <= set(cell) for cell in cells):
            bad.append(f"every frame needs {' and '.join(needed)} sockets")
        elif all(cell[needed[0]] == cell[needed[1]] for cell in cells):
            bad.append("sockets are still placeholders")
    return bad


def grip_gaps(e, live):
    """(row, frame, hand minus shoulder, nearest good value, pixels apart) for every cell.

    The renderer hangs one stiff forearm picture from the shoulder and draws the weapon at
    the hand. Today's body keeps the two together by never changing hand minus shoulder.
    """
    def reach(cell):
        return tuple(a-b for a, b in zip(cell["hand"], cell["shoulder"]))
    rows = []
    for r, row in enumerate(e["sockets"]):
        good = sorted({reach(cell) for name in ("idle", "run")
                       for cell in live["player/service_unit_"+name]["sockets"][r]})
        for i, cell in enumerate(row):
            near = min(good, key=lambda g: math.dist(g, reach(cell)))
            rows.append((r, i, reach(cell), near, math.dist(near, reach(cell))))
    return rows


def grip_gap(e, live):
    """The worst frame of grip_gaps, in pixels."""
    return max(row[-1] for row in grip_gaps(e, live))


def socket_text(review, limit=2):
    """Every body frame whose hand is more than limit pixels from the forearm's end."""
    live = live_entries()
    lines = ["# Hand sockets that miss today's forearm", "",
             f"Listed: every frame more than {limit} px away. `death` and `attack_ready` are left out, because the "
             "game hides the arm or never plays them.", "",
             "Fix: move `hand`, `shoulder` or both until hand minus shoulder equals the target.", "",
             "| Sheet | Row | Frame | Hand | Shoulder | Hand minus shoulder | Target | Off by, px |",
             "|---|---|---:|---|---|---|---|---:|"]
    checked = 0
    for key, item in review.items.items():
        if not key.startswith("player/") or item.problems or key.endswith(("_death", *INSPECTION_ACTIONS)):
            continue
        for r, i, seen, near, gap in grip_gaps(item.entry, live):
            checked += 1
            if gap > limit:
                cell = item.entry["sockets"][r][i]
                lines.append(f"| `{key.split('/')[1]}` | {item.entry['rows'][r]} | {i} | {cell['hand']} | "
                             f"{cell['shoulder']} | {list(seen)} | {list(near)} | {gap:.1f} |")
    lines.insert(2, f"{len(lines)-8} of {checked} checked frames are listed.")
    lines.insert(3, "")
    return "\n".join(lines)+"\n"


def check(item, live, contract, ranged=()):
    e, key = item.entry, item.key
    wanted = expected(key, live, contract, ranged)
    if key in live:
        return ["this key is already live and cannot be replaced by a package"]
    if wanted is None:
        return ["unknown ID, not in the contract or this preview"]
    bad = shape_problems(e)
    if bad:
        return bad
    if not isinstance(e.get("path"), str) or e["path"] != key+".png":
        return ["path must be key.png"]
    bad, sheets = picture_problems(e, item.root, "double" in wanted)
    if not bad:
        # The palette, alpha, timing and flag rules stay in one place.
        found, _ = check_entry(e, live, item.root)
        bad += found
    if not bad:
        bad += layout_problems(e, wanted)+frame_problems(e, sheets)
    if key in NO_HOOK:
        bad.append("no draw hook: "+NO_HOOK[key]+("" if bad else ". The sheet itself passes"))
    elif key.endswith(INSPECTION_ACTIONS) or key in INSPECT:
        item.note = "inspection only"
    elif "arc_baton" in key:
        item.note = "data only, the lab does not offer the baton"
    elif key.startswith("player/") and not bad and not key.endswith("_death") and grip_gap(e, live) > 2:
        item.note = f"hand up to {grip_gap(e, live):.1f} px from the end of today's forearm"
    elif key.startswith("world/") and not bad and e["frames"] > wanted["frames"]:
        item.note = f"columns 0 to {wanted['frames']-1} are shown, the rest stay in the gallery"
    return bad


def review_packages(paths, scratch, ranged=()):
    """Review explicitly named local packages. scratch receives copies out of ZIP files.

    ranged names the characters of RANGED_CHARACTERS that the calling lab can show.
    """
    if not set(ranged) <= set(RANGED_CHARACTERS):
        raise ValueError(f"not a ranged character: {ranged}")
    review, live, contract = Review(), live_entries(), contract_entries()
    for number, path in enumerate(map(Path, paths)):
        label, folder = path.name, path
        if path.is_file():
            folder = Path(scratch)/str(number)
            folder.mkdir(parents=True)
            if not unpack(path, folder, review):
                continue
        elif not path.is_dir():
            review.errors.append(f"{path}: not a folder or ZIP")
            continue
        for file, shown, entries in fragments(folder, label, review):
            for e in entries:
                key = e.get("key") if isinstance(e, dict) else None
                if not isinstance(key, str) or not re.fullmatch(r"[a-z]+/[a-z0-9_]+", key):
                    review.errors.append(f"{shown}: an entry has no usable key ({key!r})")
                elif key in review.items:
                    review.errors.append(f"{key}: declared twice, in {review.items[key].package} and {shown}")
                else:
                    review.items[key] = Item(key, e, file.parent, shown)
    for item in review.items.values():
        item.problems = check(item, live, contract, ranged)
    return review


# ------------------------------------------------------------- what may be shown

def character_state(accepted, character):
    """playable, held or fallback, with the missing actions."""
    def missing(actions):
        return [a for a in actions if f"player/{character}_{a}" not in accepted]
    if missing(CORE_ACTIONS):
        return "fallback", missing(CORE_ACTIONS+PLAY_ACTIONS)
    if missing(PLAY_ACTIONS):
        return "held", missing(PLAY_ACTIONS)
    return "playable", []


def character_warning(accepted, character):
    state, missing = character_state(accepted, character)
    if state == "fallback":
        return f"{character}: full fallback to service_unit, missing {', '.join(missing)}"
    if state == "held":
        return (f"REVIEW WARNING {character}: held out of play. It would turn into service_unit during "
                f"{', '.join(map(live_name, missing))}")
    return ""


def matrix(review):
    """One row per expected or delivered entry, for the three art packages."""
    live, contract, rows = live_entries(), contract_entries(), []
    wanted = ([("A02", k) for k in contract]
              + [("B03", f"player/relay_tech_{a}") for a in CORE_ACTIONS+PLAY_ACTIONS+INSPECTION_ACTIONS]
              + [("B04", f"world/switchyard_{n}") for n in (*WORLD_SHEETS.values(), *WORLD_EXTRAS)])
    # The sheets these would replace, so that live and preview are never confused.
    wanted += ([("today", "weapons/"+n) for n in ("capacitor_blade", "energized", "cut_1", "cut_2", "dash")]
               + [("today", "player/service_unit_"+live_name(a)) for a in CORE_ACTIONS+PLAY_ACTIONS]
               + [("today", "world/"+n) for n in WORLD_SHEETS])
    known = {k for _, k in wanted}
    wanted += [("other", k) for k in review.items if k not in known]
    for team, key in wanted:
        item = review.items.get(key)
        entry = live.get(key)
        if entry and entry.get("wired", True) and not entry.get("preview_only"):
            status, detail = "live", "already drawn by the game"
        elif item and review.errors:
            status, detail = "blocked", "; ".join(item.problems) or "the package was refused, see the errors"
        elif item:
            status = "accepted for preview" if item.accepted else "blocked"
            detail = "; ".join(item.problems) or item.note
        else:
            status, detail = "absent", "no draw hook: "+NO_HOOK[key] if key in NO_HOOK else ""
            if key.endswith(INSPECTION_ACTIONS):
                detail = "inspection pose, never part of play"
        rows.append({"package": team, "key": key, "status": status, "detail": detail})
    return rows


def matrix_text(review):
    rows = matrix(review)
    count = {s: sum(r["status"] == s for r in rows)
             for s in ("accepted for preview", "blocked", "absent", "live")}
    lines = ["# Art compatibility matrix", "",
             ", ".join(f"{n} {s}" for s, n in count.items())+".", "",
             "\"Accepted for preview\" means that the sheet may be shown in the lab. It does not mean wired.", ""]
    lines += [f"- **Error:** {e}" for e in review.errors]
    lines += ["", "| Package | Entry | Status | Detail |", "|---|---|---|---|"]
    lines += [f"| {r['package']} | `{r['key']}` | {r['status']} | {r['detail']} |" for r in rows]
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("packages", nargs="*", help="folders or ZIP files; none lists what is expected")
    parser.add_argument("--matrix", help="write the per-entry matrix to this Markdown file")
    parser.add_argument("--sockets", help="write every body frame whose hand misses the forearm to this file")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as scratch:
        review = review_packages(args.packages, scratch)
        for error in review.errors:
            print("ERROR", error)
        for item in review.items.values():
            print("OK   " if item.accepted else "BLOCK", item.key, "|", "; ".join(item.problems) or item.note)
        for name in CHARACTERS:
            if any(k.startswith(f"player/{name}_") for k in review.items):
                print(character_warning(review.accepted(), name) or f"{name}: complete, may be played in the lab")
        if review.ignored:
            print("Not read:", ", ".join(review.ignored[:20]), "..." if len(review.ignored) > 20 else "")
        if args.matrix:
            Path(args.matrix).parent.mkdir(parents=True, exist_ok=True)
            Path(args.matrix).write_text(matrix_text(review), encoding="utf8")
        if args.sockets:
            Path(args.sockets).parent.mkdir(parents=True, exist_ok=True)
            Path(args.sockets).write_text(socket_text(review), encoding="utf8")
        print("PASS" if review.ok else "BLOCKED", f"| {len(review.accepted())} accepted for preview")
    raise SystemExit(not review.ok)


if __name__ == "__main__":
    main()
