"""Compare two art packages on the same character, attack by attack. Lab only.

    python -m tools.art_compare --control OLD.zip --candidate NEW.zip --with ACTOR.zip --out DIR

Both sides see the same input. Writes compare.json, compare.md and picture boards.
Exit code 1 means that art changed a rule, one swing hit a target twice, a sector
did not come back unchanged, or the timed lance lift touched contact.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

import pygame

import last_echo_game as lg
from last_echo.weapons import WEAPONS
from tools import contact_report as report, weapon_lab as lab
from tools.art_preview import Wardrobe, fight

DRAFTS = "stackbreaker", "rail_lance"
SECTOR_WALK = "cold", "ash", "dusk", "cold"


def swing_frames(weapon, direction, dash=False, lift="off", scene="open", rate=60, skip=()):
    """Every drawn frame of one swing: (lab status, held weapon sheet and place, picture)."""
    game = lab.LabGame(scene, weapon)
    p, cam = game.player, lab.lab_camera(game)
    render = lab.lab_map(game)
    dx, dy = lab.world_direction(*lab.SCREEN_DIRECTIONS[direction])
    frames, original = [], lg.steel.blit

    def blit(dst, key, pos, *rest, **more):
        if key in lab.HELD_SHEETS[1:]:
            held.update(key=key, pos=pos)
        if key not in skip:
            return original(dst, key, pos, *rest, **more)
    if dash:
        game.update_player(1/rate, (0, 0), False, (p.x+4*dx, p.y+4*dy), True)
    with patch.object(lg.steel, "blit", blit), lab.lance_lift(lift):
        for tick in range(rate):
            game.update_player(1/rate, (0, 0), tick == 0, (p.x+4*dx, p.y+4*dy))
            if not p.attack_time:
                break
            if dash and p.swing != "DashAttack":
                raise RuntimeError("The dash attack did not start")
            held = {}
            cam.center_on(p.x, p.y)
            cam.x, cam.y = round(cam.x), round(cam.y)
            lab.draw_lab(game, render, cam, 0, still=True, clean=True)
            frames.append((lab.lab_status(game), held, lg.screen.copy()))
    return frames, [enemy.hits for enemy in game.enemies]


def tip_on_ground(weapon, direction, dash=False, move=(0, 0)):
    """The drawn tip at mid-contact in cells: along the attack and sideways from its line.

    The point is taken back to the ground plane at the height where effects are drawn.
    move asks what a hand that many native pixels away would give.
    """
    game, seen = report.drawn(weapon, direction, "contact", dash=dash)
    p = game.player
    if dash != (p.swing == "DashAttack"):
        raise RuntimeError("Wrong attack")
    (x, y), frame, row = seen["weapons/energized"]
    point = lg.steel.entries["weapons/energized"]["sockets"][row][frame]
    foot = seen["world/contact_shadow"][0]
    a = (x+move[0]+point["tip"][0]-point["grip"][0]-foot[0])/24
    b = (y+move[1]+point["tip"][1]-point["grip"][1]-foot[1]+report.HEIGHT)/12
    u, v = (a+b)/2, (b-a)/2
    dx, dy = p.attack_direction
    return {"along": round(u*dx+v*dy, 2), "side": round(abs(v*dx-u*dy), 2), "reach": round(p.swing_reach, 2)}


def effect_outside(weapon, kit, name):
    """Percent of effect pixels outside the hit shape: aimed at a drawn row, and halfway to the next."""
    spec, entry = WEAPONS[weapon], kit.entries["weapons/"+name]
    reach = spec.reach*(spec.dash_reach if name == "dash" else 1)
    half_step = 180/len(entry["rows"])
    result = {}
    for case, turn in (("on_row", 0), ("between_rows", half_step)):
        every = outside = 0
        for r, bearing in enumerate(entry["rows"]):
            c, s = math.cos(math.radians(bearing+turn)), math.sin(math.radians(bearing+turn))
            for i in range(entry["frames"]):
                cell = kit.cells["weapons/"+name, 1, r, i]
                mask = pygame.mask.from_surface(cell)
                for u in range(cell.get_width()):
                    for v in range(cell.get_height()):
                        if not mask.get_at((u, v)):
                            continue
                        a, b = (u-entry["pivot"][0])/24, (v-entry["pivot"][1])/12
                        x, y = (a+b)/2, (b-a)/2
                        forward, side = x*c+y*s, abs(y*c-x*s)
                        if spec.shape == "lane":
                            inside = 0 <= forward <= reach and side <= spec.lane_half
                        else:
                            inside = (math.hypot(x, y) <= reach and
                                      math.degrees(math.atan2(side, forward)) <= spec.arc_half)
                        every, outside = every+1, outside+(not inside)
        result[case] = round(100*outside/every, 1)
    return result


def sector_walk(closet, weapon):
    """Picture hash of the same moment while walking through the sectors and back."""
    result = []
    for sector in SECTOR_WALK:
        with patch.object(lg, "steel", closet.wear(weapon, True, True, sector)[0]):
            lab.lab_frame("open", weapon, "right", clean=True, sector=sector)
        result.append(hashlib.sha256(pygame.image.tobytes(lg.screen, "RGB")).hexdigest()[:12])
    return result


def lift_trace(weapon="rail_lance", direction="up"):
    """The upward lance frame by frame with the lift off, timed and always on.

    visible counts the pixels that change when the weapon is not drawn at all.
    """
    bare, _ = swing_frames(weapon, direction, skip=lab.HELD_SHEETS[1:])
    runs = {mode: swing_frames(weapon, direction, lift=mode) for mode in lab.LIFT_MODES}
    result = {"hits": {mode: swing_frames(weapon, direction, lift=mode, scene="ring")[1] for mode in lab.LIFT_MODES},
              "frames": []}
    for i, (status, held, picture) in enumerate(runs["off"][0]):
        line = {"ms": round(status["elapsed_ms"]), "phase": status["phase"]}
        for mode, (frames, _) in runs.items():
            _, other, shot = frames[i]
            same = pygame.mask.from_threshold(shot, (0, 0, 0), (1, 1, 1), bare[i][2]).count()
            line[mode] = {"offset": [round(a-b) for a, b in zip(other["pos"], held["pos"])],
                          "visible": shot.get_width()*shot.get_height()-same,
                          "same_picture": pygame.image.tobytes(shot, "RGB") == pygame.image.tobytes(picture, "RGB")}
        result["frames"].append(line)
    for mode in lab.LIFT_MODES:
        # The weapon rests at 0, 0 before the swing and after it.
        path = [[0, 0]]+[f[mode]["offset"] for f in result["frames"]]+[[0, 0]]
        result.setdefault("largest_step", {})[mode] = round(max(math.dist(a, b) for a, b in zip(path, path[1:])), 1)
    return result


def measure(closets):
    data = {"rules": {}, "hits": {}, "effects": {}, "tips": {}, "sectors": {}}
    first = closets["control"]
    for weapon in lab.LAB_WEAPONS:
        kits = {"today": first.live, **{n: c.wear(weapon, True, True)[0] for n, c in closets.items()}}
        base, checks = None, {}
        for name, kit in kits.items():
            with patch.object(lg, "steel", kit):
                scenes = report.scene_hits(weapon)
                now = scenes, fight(kit, weapon)[0], report.seeded_fight(kit, weapon)
                if name != "today":
                    data["tips"][f"{weapon} {name}"] = {
                        attack: {d: tip_on_ground(weapon, d, attack == "dash") for d in lab.SCREEN_DIRECTIONS}
                        for attack in ("normal", "dash")}
            base = base or now
            checks[name] = [a == b for a, b in zip(now, base)]
            data["hits"].setdefault(weapon, scenes)
            if name != "today" and weapon in DRAFTS:
                data["effects"][f"{weapon} {name}"] = {e: effect_outside(weapon, kit, e)
                                                       for e in ("cut_1", "cut_2", "dash")}
        data["rules"][weapon] = checks
        data["sectors"][weapon] = {name: sector_walk(c, weapon) for name, c in closets.items()}
    with patch.object(lg, "steel", closets["candidate"].wear("rail_lance", True, True)[0]):
        data["lift"] = lift_trace()
    return data


def problems(data):
    found = [f"{w} {kit}: the rules changed" for w, kits in data["rules"].items()
             for kit, same in kits.items() if not all(same)]
    found += [f"{w}: {scene} hit a target twice" for w, scenes in data["hits"].items()
              for scene, hits in scenes.items() if max(hits) > 1]
    found += [f"{w} {kit}: cold did not come back" for w, kits in data["sectors"].items()
              for kit, walk in kits.items() if walk[0] != walk[-1]]
    lift = data["lift"]
    if any(hits != lift["hits"]["off"] for hits in lift["hits"].values()):
        found.append("The lift changed a hit")
    if any(f["phase"] == "active" and not f["timed"]["same_picture"] for f in lift["frames"]):
        found.append("The timed lift touched contact")
    return found


def table(data):
    names = list(lab.SCREEN_DIRECTIONS)
    lines = ["# Art comparison", "", "Generated by `tools.art_compare`. Lab data only.", "",
             "## Rules", "", "Each cell: seven scenes, scripted fight, seeded wave 3 (seed 42), against today's art.", "",
             "| Weapon | today | control | candidate |", "|---|---|---|---|"]
    lines += [f"| {w} | "+" | ".join(", ".join("same" if s else "DIFFERENT" for s in kits[k]) for k in
              ("today", "control", "candidate"))+" |" for w, kits in data["rules"].items()]
    scenes = list(data["hits"]["capacitor"])
    lines += ["", "Hits per target for one swing. A second hit on the same target would show as 2.", "",
              "| Weapon | "+" | ".join(scenes)+" |", "|---|"+"---|"*len(scenes)]
    lines += [f"| {w} | "+" | ".join(" ".join(map(str, h)) for h in s.values())+" |" for w, s in data["hits"].items()]
    lines += ["", "## Effect pixels outside the hit shape", "",
              "Percent. Between rows means aiming halfway between two drawn directions, the worst case.", "",
              "| Art | Attack | On a drawn direction | Between rows |", "|---|---|---:|---:|"]
    lines += [f"| {art} | {e} | {v['on_row']} | {v['between_rows']} |"
              for art, effects in data["effects"].items() for e, v in effects.items()]
    lines += ["", "## Drawn tip against the attack line", "",
              "Cells at mid-contact: distance along the attack / distance sideways from its middle line.", "",
              "| Art | Attack | Real reach | "+" | ".join(n.replace("_", " ") for n in names)+" |",
              "|---|---|---:|"+"---|"*len(names)]
    lines += [f"| {art} | {a} | {row['up']['reach']} | "+" | ".join(f"{row[n]['along']} / {row[n]['side']}" for n in names)+" |"
              for art, attacks in data["tips"].items() for a, row in attacks.items()]
    lines += ["", "## Sector walk", "", "Picture hashes. The first and last cold must match.", "",
              "| Weapon | Art | "+" | ".join(SECTOR_WALK)+" |", "|---|---|"+"---|"*len(SECTOR_WALK)]
    lines += [f"| {w} | {kit} | "+" | ".join(walk)+" |" for w, kits in data["sectors"].items() for kit, walk in kits.items()]
    lift = data["lift"]
    lines += ["", "## Upward lance lift", "", "Offset in native pixels, then visible weapon pixels, at 60 frames a second.", "",
              "| ms | Phase | off | timed | always |", "|---:|---|---|---|---|"]
    lines += [f"| {f['ms']} | {f['phase']} | "+" | ".join("{:+d}, {:+d}: {}".format(*f[m]["offset"], f[m]["visible"])
              for m in lab.LIFT_MODES)+" |" for f in lift["frames"]]
    lines += ["", "Largest move between two frames, in pixels: "+", ".join(f"{m} {v}" for m, v in lift["largest_step"].items())+"."]
    return "\n".join(lines)+"\n"


def boards(closets, out):
    eight = tuple(lab.SCREEN_DIRECTIONS)
    for weapon in DRAFTS:
        kits = [c.wear(weapon, True)[0] for c in closets.values()]
        report.board([(k, weapon, "contact", eight, "off", 1) for k in kits], out/f"{weapon}_contact.png")
    with patch.object(lg, "steel", closets["candidate"].wear("rail_lance", True)[0]):
        rows = [[f[2] for f in swing_frames("rail_lance", "up", lift=mode)[0][1::2]] for mode in lab.LIFT_MODES]
    w, h = 90, 90
    sheet = pygame.Surface((len(rows[0])*w, len(rows)*h))
    for y, row in enumerate(rows):
        for x, shot in enumerate(row):
            area = pygame.Rect(0, 0, w, h)
            area.center = shot.get_width()//2, shot.get_height()//2-20
            sheet.blit(shot, (x*w, y*h), area)
    pygame.image.save(pygame.transform.scale_by(sheet, 2), str(out/"lance_lift_2x.png"))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--control", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--with", dest="shared", action="append", default=[], help="package for both sides")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    os.environ["LAST_ECHO_ART"] = "steel"
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    lg.init_display(42)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        closets = {"control": Wardrobe([args.control, *args.shared], a),
                   "candidate": Wardrobe([args.candidate, *args.shared], b)}
        errors = [e for c in closets.values() for e in c.review.errors]
        data = measure(closets)
        boards(closets, out)
    (out/"compare.json").write_text(json.dumps(data, indent=1)+"\n", encoding="utf8")
    (out/"compare.md").write_text(table(data), encoding="utf8")
    bad = errors+problems(data)
    print(table(data), *bad, "PASS" if not bad else "FAIL", sep="\n")
    raise SystemExit(bool(bad))


if __name__ == "__main__":
    main()
