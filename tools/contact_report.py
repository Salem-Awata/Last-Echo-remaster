"""Compare drawn weapon tips, effects and hits with the real hit shape. Lab only.

    python -m tools.contact_report PACKAGE [more packages] --ready-only FOLDER --out DIR

PACKAGE holds ready, energized and effect sheets. --ready-only names a package without
energized sheets, for the study mode. Writes contact.json, contact.md and the boards.
Exit code 1 means that art changed a hit or that one swing hit a target twice.
"""
import argparse
import json
import math
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

import pygame

import last_echo_game as lg
from last_echo.weapons import WEAPONS
from tools import review_package as review, weapon_lab as lab
from tools.art_preview import Wardrobe, fight

HEIGHT = 14             # The renderer draws contact effects this far above the floor.
CROP = 110, 100         # Native size of one picture on a board.


def moment(spec, phase):
    """Swing progress in the middle of contact or of recovery."""
    middle = {"contact": spec.anticipation_ms+spec.active_ms/2,
              "recovery": spec.total_ms-spec.recovery_ms/2}[phase]
    return middle/spec.total_ms


def drawn(weapon, direction, phase, lift="off", **options):
    """One lab frame plus every sheet the renderer used: key -> (position, frame, row)."""
    seen, original = {}, lg.steel.blit

    def blit(dst, key, pos, z=1, i=0, r=0, **more):
        seen.setdefault(key, (pos, i, r))
        return original(dst, key, pos, z, i, r, **more)
    with patch.object(lg.steel, "blit", blit), lab.lance_lift(lift):
        game, _ = lab.lab_frame("open", weapon, direction, until=moment(WEAPONS[weapon], phase),
                                clean=True, **options)
    return game, seen


def tip_error(weapon, direction, phase, lift="off"):
    """Drawn tip minus the real end of the hit shape, in native pixels (x, y)."""
    game, seen = drawn(weapon, direction, phase, lift)
    p = game.player
    key = "weapons/energized" if phase == "contact" else "weapons/capacitor_blade"
    (x, y), frame, row = seen[key]
    point = lg.steel.entries[key]["sockets"][row][frame]
    tip = x+point["tip"][0]-point["grip"][0], y+point["tip"][1]-point["grip"][1]
    foot = seen["world/contact_shadow"][0]
    dx, dy = p.attack_direction
    real = foot[0]+24*(dx-dy)*p.swing_reach, foot[1]+12*(dx+dy)*p.swing_reach-HEIGHT
    return [round(tip[0]-real[0], 1), round(tip[1]-real[1], 1)]


def effect_size(weapon, kit):
    """The farthest and widest drawn effect pixel on the ground plane, in cells."""
    spec, result = WEAPONS[weapon], {}
    for name in ("cut_1", "dash"):
        entry, far, wide, angle = kit.entries["weapons/"+name], 0, 0, 0
        reach, every, outside = spec.reach*(spec.dash_reach if name == "dash" else 1), 0, 0
        for r, bearing in enumerate(entry["rows"]):
            c, s = math.cos(math.radians(bearing)), math.sin(math.radians(bearing))
            for i in range(entry["frames"]):
                mask = pygame.mask.from_surface(kit.cells["weapons/"+name, 1, r, i])
                for u in range(mask.get_size()[0]):
                    for v in range(mask.get_size()[1]):
                        if mask.get_at((u, v)):
                            a, b = (u-entry["pivot"][0])/24, (v-entry["pivot"][1])/12
                            x, y = (a+b)/2, (b-a)/2
                            forward, side = x*c+y*s, abs(y*c-x*s)
                            far, wide = max(far, math.hypot(x, y)), max(wide, side)
                            every, outside = every+1, outside+(math.hypot(x, y) > reach)
                            if math.hypot(x, y) > .5:
                                angle = max(angle, math.degrees(math.atan2(side, forward)))
        result[name] = {"drawn_reach": round(far, 2), "real_reach": round(reach, 2),
                        "outside_percent": round(100*outside/every)}
        if spec.shape == "lane":
            result[name].update(drawn_half_width=round(wide, 2), real_half_width=spec.lane_half)
        else:
            result[name].update(drawn_half_angle=round(angle), real_half_angle=spec.arc_half)
    return result


def scene_hits(weapon):
    """Hits per target for one swing in each scene, and for a dash attack."""
    result = {}
    for name, scene, direction, dash in (
            ("ring", "ring", "right", False), ("line", "line", "right", False),
            ("wall", "wall", 0, False), ("wall open side", "wall", 180, False),
            ("corner", "corner", 37.6, False), ("corner open side", "corner", 142.4, False),
            ("dash", "ring", "right", True)):
        game = lab.LabGame(scene, weapon)
        bearing = (lab.world_direction(*lab.SCREEN_DIRECTIONS[direction]) if isinstance(direction, str) else
                   (math.cos(math.radians(direction)), math.sin(math.radians(direction))))
        for tick in range(60):
            aim = game.player.x+4*bearing[0], game.player.y+4*bearing[1]
            # A dash attack is a press during the dash.
            press = tick == (1 if dash else 0)
            game.update_player(1/120, (0, 0), press, aim, dash and tick == 0)
            if dash and tick == 2 and game.player.swing != "DashAttack":
                raise RuntimeError("The dash attack did not start")
        result[name] = [enemy.hits for enemy in game.enemies]
    return result


def seeded_fight(kit, weapon, seed=42, wave=3, ticks=900):
    """A real wave with moving, attacking enemies and a fixed input script."""
    states = []
    with patch.object(lg, "steel", kit):
        game = lab.WeaponGame(seed, wave, weapon=weapon)
        render, p = lg.RenderMap(game.generator, seed), game.player
        p.max_health = p.health = 10**5         # Long enough to compare the whole script.
        for tick in range(ticks):
            live = [e for e in game.enemies if e.health > 0]
            near = min(live, key=lambda e: math.hypot(e.x-p.x, e.y-p.y), default=None)
            aim = (near.x, near.y) if near else (p.x+1, p.y)
            dx, dy = aim[0]-p.x, aim[1]-p.y
            length = math.hypot(dx, dy) or 1
            move = (dx/length, dy/length) if length > .8 else (0, 0)
            game.update(1/60, move, tick % 90 < 60, aim, tick % 200 == 150)
            if tick % 60 == 0:                  # Drawing must not feed back into the rules.
                with lab.preview_drawing(outline=False):
                    lg.draw_playfield(game, render, lab.lab_camera(game), 1/60, None, False, False, False, p.clock)
            states.append((p.x, p.y, p.health, p.attack_elapsed, p.dash_time, p.combo_step, game.score, game.state,
                           tuple((e.x, e.y, e.health) for e in game.enemies)))
    return states


def picture(weapon, direction, phase, zoom=1, lift="off"):
    """The area around the player from a clean frame."""
    game, _ = drawn(weapon, direction, phase, lift, zoom=zoom)
    cam = lab.lab_camera(game, zoom)
    x, y = cam.world_to_screen(game.player.x, game.player.y)
    w, h = CROP[0]*zoom, CROP[1]*zoom
    cut = pygame.Surface((w, h))
    cut.blit(lg.screen, (0, 0), (round(x)-w//2, round(y)-round(h*.6), w, h))
    return cut


def board(rows, path):
    """Rows of (kit, weapon, phase, directions, lift, zoom) pictures in one file."""
    lines = []
    for kit, weapon, phase, directions, lift, zoom in rows:
        with patch.object(lg, "steel", kit):
            lines.append([picture(weapon, d, phase, zoom, lift) for d in directions])
    gap = 2
    sheet = pygame.Surface((max(sum(p.get_width()+gap for p in line) for line in lines),
                            sum(line[0].get_height()+gap for line in lines)))
    sheet.fill((90, 20, 90))
    y = 0
    for line in lines:
        x = 0
        for part in line:
            sheet.blit(part, (x, y))
            x += part.get_width()+gap
        y += line[0].get_height()+gap
    path.parent.mkdir(parents=True, exist_ok=True)
    pygame.image.save(sheet, str(path))
    pygame.image.save(pygame.transform.grayscale(sheet), str(path.with_name(path.stem+"_gray.png")))


def mask_board(kits, path):
    """All 16 wall pieces, one row per kit, at double size."""
    sheet = pygame.Surface((16*100, len(kits)*132))
    sheet.fill((90, 20, 90))
    for r, kit in enumerate(kits):
        for i in range(16):
            sheet.blit(kit.cells["world/bulkhead", 2, 0, i], (i*100+2, r*132+2))
    pygame.image.save(sheet, str(path))


def measure(live, full, ready):
    """Everything that ends up in contact.json. Each kit is a function of the weapon."""
    data = {"tips": {}, "effects": {}, "hits": {}, "same_rules": {}}
    for weapon in lab.LAB_WEAPONS:
        kits = {"today": live, "candidate": full(weapon), "study": ready(weapon)}
        for name, kit in kits.items():
            if name != "today" and kit is live:
                continue                        # No candidate art for the sword.
            with patch.object(lg, "steel", kit):
                for lift in ("off", "always") if weapon == "rail_lance" and kit is not live else ("off",):
                    data["tips"][f"{weapon} {name}{' lifted' if lift != 'off' else ''}"] = {
                        phase: {d: tip_error(weapon, d, phase, lift) for d in lab.SCREEN_DIRECTIONS}
                        for phase in ("contact", "recovery")}
        data["effects"][weapon] = {"today": effect_size(weapon, live)}
        if kits["candidate"] is not live:
            data["effects"][weapon]["candidate"] = effect_size(weapon, kits["candidate"])
        results = []
        for kit in kits.values():
            with patch.object(lg, "steel", kit):
                results.append(scene_hits(weapon))
        data["hits"][weapon] = results[0]
        data["same_rules"][weapon] = {
            "scenes": all(r == results[0] for r in results),
            "scripted fight": all(fight(k, weapon)[0] == fight(live, weapon)[0] for k in kits.values()),
            "seeded wave 3": all(seeded_fight(k, weapon) == seeded_fight(live, weapon)
                                 for k in (kits["candidate"], kits["study"]))}
    return data


def problems(data):
    found = [f"{w}: {name} changed" for w, checks in data["same_rules"].items()
             for name, same in checks.items() if not same]
    return found+[f"{w}: {scene} hit a target twice" for w, scenes in data["hits"].items()
                  for scene, hits in scenes.items() if max(hits) > 1]


def table(data):
    names = list(lab.SCREEN_DIRECTIONS)
    lines = ["# Contact report", "", "Generated by `tools.contact_report`. Lab data only.", "",
             "## Drawn tip minus real reach", "",
             "Native pixels, x then y, at the height where effects are drawn. Middle of contact and of recovery.", "",
             "| Art | Phase | "+" | ".join(n.replace("_", " ") for n in names)+" |", "|---|---|"+"---|"*len(names)]
    for art, phases in data["tips"].items():
        for phase, row in phases.items():
            lines.append(f"| {art} | {phase} | "+" | ".join("{:+g}, {:+g}".format(*row[n]) for n in names)+" |")
    lines += ["", "## Effect size against the hit shape", "",
              "Cells from the player's center. Pixels farther out than the real reach promise too much.", "",
              "| Weapon | Art | Effect | Drawn reach | Real reach | Pixels past reach | Drawn width | Real width |",
              "|---|---|---|---:|---:|---:|---|---|"]
    for weapon, arts in data["effects"].items():
        for art, effects in arts.items():
            for name, e in effects.items():
                if "real_half_angle" in e:
                    size = f"±{e['drawn_half_angle']}°", f"±{e['real_half_angle']:g}°"
                else:
                    size = f"±{e['drawn_half_width']} cells", f"±{e['real_half_width']} cells"
                lines.append(f"| {weapon} | {art} | {name} | {e['drawn_reach']} | {e['real_reach']} | "
                             f"{e['outside_percent']}% | "
                             f"{size[0]} | {size[1]} |")
    lines += ["", "## Hits per target, one swing", "", "| Weapon | "+" | ".join(data["hits"]["capacitor"])+" |",
              "|---|"+"---|"*len(data["hits"]["capacitor"])]
    lines += [f"| {w} | "+" | ".join(" ".join(map(str, h)) for h in scenes.values())+" |"
              for w, scenes in data["hits"].items()]
    lines += ["", "## Same rules with today's art, the candidate and the study art", "",
              "| Weapon | Seven scenes | Scripted fight, 720 ticks | Seeded wave 3, 900 ticks |", "|---|---|---|---|"]
    lines += [f"| {w} | "+" | ".join("same" if same else "DIFFERENT" for same in checks.values())+" |"
              for w, checks in data["same_rules"].items()]
    return "\n".join(lines)+"\n"


def boards(live, full, ready, room, out):
    eight = tuple(lab.SCREEN_DIRECTIONS)
    for weapon in lab.LAB_WEAPONS:
        kits = [live] if weapon == "capacitor" else [live, ready(weapon), full(weapon)]
        board([(kit, weapon, phase, eight, "off", 1) for phase in ("contact", "recovery") for kit in kits],
              out/f"{weapon}_8_directions.png")
        board([(kit, weapon, "contact", ("right", "down", "left", "up"), "off", 2) for kit in kits],
              out/f"{weapon}_contact_2x.png")
    lance = full("rail_lance")
    board([(lance, "rail_lance", phase, ("up",)*1, lift, 2) for phase in ("contact", "recovery")
           for lift in ("off", "always")], out/"lance_up_lift_2x.png")
    if room is not live:
        mask_board([live, room], out/"wall_masks_2x.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("packages", nargs="+")
    parser.add_argument("--ready-only", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    os.environ["LAST_ECHO_ART"] = "steel"
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    lg.init_display(42)
    out = Path(args.out)
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        closet, plain = Wardrobe(args.packages, a), Wardrobe([args.ready_only], b)
        for error in closet.review.errors+plain.review.errors:
            print("ERROR", error)

        def full(weapon):
            return closet.wear(weapon)[0]

        def ready(weapon):
            return plain.wear(weapon, study=True)[0]
        data = measure(closet.live, full, ready)
        boards(closet.live, full, ready, closet.wear("capacitor", False, True)[0], out)
        (out/"matrix.md").write_text(review.matrix_text(closet.review), encoding="utf8")
    (out/"contact.json").write_text(json.dumps(data, indent=1)+"\n", encoding="utf8")
    (out/"contact.md").write_text(table(data), encoding="utf8")
    bad = problems(data)
    print(table(data), *bad, "PASS" if not bad else "FAIL", sep="\n")
    raise SystemExit(bool(bad))


if __name__ == "__main__":
    main()
