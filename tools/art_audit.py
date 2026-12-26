"""Repeat the open findings of the visual (B06) and technical (Q03) reviews. Lab only.

    python -m tools.art_audit --control OLD.zip --candidate NEW.zip --with ACTOR.zip --out DIR

Three questions: did trimming tear effects apart, how much of an effect lies outside the
hit when the aim is almost at the next drawn direction, and how far is the held lance from
its own attack line. Nothing here passes or fails art. Exit code 1 means a broken package.
"""
import argparse
from contextlib import contextmanager
import json
import math
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

import pygame

import last_echo_game as lg
from last_echo.weapons import WEAPONS, lane_contains
from tools import art_compare as compare, contact_report as report, weapon_lab as lab
from tools.art_preview import Wardrobe

EFFECTS = {"stackbreaker": ("cut_1", "cut_2", "dash"), "rail_lance": ("cut_1", "dash")}
HEIGHT = report.HEIGHT
NEAR_ROW = .001             # Degrees short of the switch to the next drawn direction.


def pieces(mask):
    return mask.connected_components(minimum=1)


def torn(before, after):
    """How trimming changed one picture: (pieces cut in two, pieces gone, new single pixels)."""
    split = gone = single = 0
    for piece in pieces(before):
        left = pieces(piece.overlap_mask(after, (0, 0)))
        split += len(left) > 1
        gone += not left
        single += piece.count() > 1 and sum(p.count() == 1 for p in left)
    return split, gone, single


def fragments(old, new, name):
    """Totals for one effect sheet plus every cell where a piece was cut in two."""
    entry, key = new.entries["weapons/"+name], "weapons/"+name
    result = {"split": 0, "gone": 0, "single_pixels": 0, "cells": []}
    for r in range(len(entry["rows"])):
        for i in range(entry["frames"]):
            split, gone, single = torn(*(pygame.mask.from_surface(kit.cells[key, 1, r, i]) for kit in (old, new)))
            result["split"] += split
            result["gone"] += gone
            result["single_pixels"] += single
            if split:
                result["cells"].append([r, i])
    return result


def half_angle(weapon, kit, name):
    """Effect pixels outside the real hit just before the next row takes over: (outside, all)."""
    spec, entry = WEAPONS[weapon], kit.entries["weapons/"+name]
    reach = spec.reach*(spec.dash_reach if name == "dash" else 1)
    outside = every = 0
    for r, bearing in enumerate(entry["rows"]):
        turn = math.radians(bearing+180/len(entry["rows"])-NEAR_ROW)
        dx, dy = math.cos(turn), math.sin(turn)
        if kit.angle("weapons/"+name, dx, dy) != r:
            raise RuntimeError("The renderer picked another row")
        for i in range(entry["frames"]):
            cell = kit.cells["weapons/"+name, 1, r, i]
            mask = pygame.mask.from_surface(cell)
            for u in range(cell.get_width()):
                for v in range(cell.get_height()):
                    if mask.get_at((u, v)):
                        a, b = (u-entry["pivot"][0])/24, (v-entry["pivot"][1])/12
                        x, y = (a+b)/2, (b-a)/2
                        # The game's own two hit tests, for a target without a radius.
                        inside = (lane_contains(0, 0, dx, dy, x, y, 0, reach, spec.lane_half) if spec.shape == "lane"
                                  else lg.slash_contains(0, 0, dx, dy, x, y, 0, reach, spec.arc_half))
                        every, outside = every+1, outside+(not inside)
    return outside, every


def lance_offsets(dash=False):
    """Pixels between the drawn tip and the vertical attack line, per frame of an upward thrust."""
    found = []
    frames, _ = compare.swing_frames("rail_lance", "up", dash)
    entry = lg.steel.entries["weapons/energized"]
    row = entry["rows"].index(225.0)
    for status, held, picture in frames:
        if held["key"] == "weapons/energized":
            point = entry["sockets"][row][0]
            foot = lab_foot(picture)
            found.append([round(status["elapsed_ms"]), held["pos"][0]+point["tip"][0]-point["grip"][0]-foot])
    return found


def lab_foot(picture):
    """swing_frames keeps the camera on the player, so the line runs through the middle."""
    return picture.get_width()//2


def hand_to_line(player):
    """Native pixels that put the hand of the current body frame on the attack line.

    Effects start 14 px above the feet, so the line runs through that point.
    """
    key, i, row, _ = lg.steel.player_frame(player)
    entry = lg.steel.entries[key]
    hand = entry["sockets"][row][i]["hand"]
    x, y = hand[0]-entry["pivot"][0], hand[1]-entry["pivot"][1]+HEIGHT
    dx, dy = player.attack_direction
    along = 24*(dx-dy), 12*(dx+dy)
    share = (x*along[0]+y*along[1])/(along[0]**2+along[1]**2)
    return round(share*along[0]-x), round(share*along[1]-y)


@contextmanager
def held_on_line():
    """Diagnostic picture only: slide the arm and lance sideways onto the attack line."""
    art = lg.steel
    original = art.blit

    def blit(dst, key, pos, z=1, *args, **kwargs):
        if key in lab.HELD_SHEETS and art.subject.attack_time:
            dx, dy = hand_to_line(art.subject)
            pos = pos[0]+dx*z, pos[1]+dy*z
        return original(dst, key, pos, z, *args, **kwargs)
    with patch.object(art, "blit", blit):
        yield


def line_study():
    """Per direction: the hand move at mid-contact, and the tip's distance before and after it."""
    result = {}
    for name in lab.SCREEN_DIRECTIONS:
        game, _ = report.drawn("rail_lance", name, "contact")
        move = hand_to_line(game.player)
        result[name] = {"move": move, "before": compare.tip_on_ground("rail_lance", name),
                        "after": compare.tip_on_ground("rail_lance", name, move=move)}
    return result


def line_board(path):
    pictures = []
    for name in lab.SCREEN_DIRECTIONS:
        pair = [report.picture("rail_lance", name, "contact", 2)]
        with held_on_line():
            pair.append(report.picture("rail_lance", name, "contact", 2))
        pictures.append(pair)
    w, h = pictures[0][0].get_size()
    sheet = pygame.Surface((len(pictures)*w, 2*h))
    for x, pair in enumerate(pictures):
        for y, picture in enumerate(pair):
            sheet.blit(picture, (x*w, y*h))
    pygame.image.save(sheet, str(path))


def measure(closets):
    data = {"fragments": {}, "half_angle": {}, "lance_up": {}}
    for weapon, names in EFFECTS.items():
        old, new = (closets[n].wear(weapon, True)[0] for n in ("control", "candidate"))
        for name in names:
            data["fragments"][f"{weapon} {name}"] = fragments(old, new, name)
            data["half_angle"][f"{weapon} {name}"] = {n: half_angle(weapon, k, name)
                                                      for n, k in (("control", old), ("candidate", new))}
    for body, actor in (("service_unit", False), ("relay_tech", True)):
        with patch.object(lg, "steel", closets["candidate"].wear("rail_lance", actor)[0]):
            data["lance_up"][body] = {"normal": lance_offsets(), "dash": lance_offsets(True)}
            data.setdefault("line_study", {})[body] = line_study()
    return data


def table(data):
    lines = ["# Repeated findings", "", "Generated by `tools.art_audit`. Measured in the lab.", "",
             "## Effects torn by trimming", "",
             "| Effect | Pieces cut in two | Pieces gone | New single pixels | Cells with a cut (row, frame) |",
             "|---|---:|---:|---:|---|"]
    lines += [f"| {n} | {f['split']} | {f['gone']} | {f['single_pixels']} | "
              f"{' '.join(f'{r},{i}' for r, i in f['cells']) or 'none'} |" for n, f in data["fragments"].items()]
    lines += ["", "## Outside the hit, just before the next drawn direction", "",
              "| Effect | Control | Candidate |", "|---|---:|---:|"]
    lines += [f"| {n} | "+" | ".join(f"{o:,} of {e:,} ({100*o/e:.1f}%)" for o, e in (h["control"], h["candidate"]))+" |"
              for n, h in data["half_angle"].items()]
    half = WEAPONS["rail_lance"].lane_half*math.sqrt(2)*24
    lines += ["", "## Upward lance", "",
              f"Pixels from the attack line to the drawn tip during contact. The hit reaches {half:.1f} px to each side.", "",
              "| Body | Attack | ms: px |", "|---|---|---|"]
    lines += [f"| {body} | {name} | "+", ".join(f"{ms}: {x:+g}" for ms, x in row)+" |"
              for body, attacks in data["lance_up"].items() for name, row in attacks.items()]
    lines += ["", "## Study: the hand moved onto the attack line", "",
              "Mid-contact. Hand move in native px (x, y), then the tip in cells: along the attack / beside its line.", "",
              "| Body | Direction | Hand move | Tip today | Tip on the line | Real reach |", "|---|---|---|---|---|---:|"]
    lines += [f"| {body} | {d.replace('_', ' ')} | {s['move'][0]:+d}, {s['move'][1]:+d} | "
              f"{s['before']['along']} / {s['before']['side']} | {s['after']['along']} / {s['after']['side']} | "
              f"{s['before']['reach']} |" for body, rows in data["line_study"].items() for d, s in rows.items()]
    return "\n".join(lines)+"\n"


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
        if not errors:
            data = measure(closets)
            with patch.object(lg, "steel", closets["candidate"].wear("rail_lance", True)[0]):
                line_board(out/"lance_on_line_2x.png")
            (out/"audit.json").write_text(json.dumps(data)+"\n", encoding="utf8")
            (out/"audit.md").write_text(table(data), encoding="utf8")
            print(table(data))
    print(*errors, "MEASURED" if not errors else "BROKEN PACKAGE", sep="\n")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
