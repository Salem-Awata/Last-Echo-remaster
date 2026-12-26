"""Show reviewed art in the weapon lab without touching the live kit.

    python -m tools.art_preview FOLDER_OR_ZIP [more packages] --out DIR

A copy of the loaded kit gets the candidate's pictures under the live sheet names, so
the unchanged renderer draws them. The live manifest and PNGs are only read. Entries
stay wired=false. Writes baseline, actor only, room only and both, when available, a
board of every character action beside today's, and the result of one scripted fight
that must play out identically with and without the art.
"""
import argparse
import copy
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
from weakref import WeakKeyDictionary

import pygame

import last_echo_game as lg
from last_echo import weapons
from tools import review_package as review

# Live sheet: the draft weapon's sheet that takes its place in the lab.
WEAPON_SHEETS = {
    "stackbreaker": {"weapons/capacitor_blade": "", "weapons/energized": "_energized",
                     "weapons/cut_1": "_cut_1", "weapons/cut_2": "_cut_2", "weapons/dash": "_dash"},
    "rail_lance": {"weapons/capacitor_blade": "", "weapons/energized": "_energized",
                   "weapons/cut_1": "_thrust", "weapons/cut_2": "_thrust", "weapons/dash": "_dash"},
}
# The game has one floor and one wall sheet for all three sectors. The lab shows a room's
# art only in the sector it was drawn for.
ROOM_SECTOR = {"switchyard": "cold"}
WEAPON_ACTIONS = {
    "stackbreaker": {"cut_1": "cut_1", "cut_2": "cut_2", "dash_strike": "dash_strike"},
    "rail_lance": {"cut_1": "thrust", "cut_2": "thrust", "dash_strike": "dash_strike"},
}


def retimed(spec, durations):
    """Durations that show each frame at its own time under the lab's retimed clock.

    The lab maps a draft swing onto the sword's 34 % and 62 % contact marks. A sheet
    drawn for the draft's own timing has to go through the same mapping.
    """
    total, passed, marks = sum(durations), 0, [0.0]
    for ms in durations:
        passed += ms
        marks.append(weapons.art_progress(spec, passed/total)*1000)
    return [b-a for a, b in zip(marks, marks[1:])]


def replacements(accepted, weapon, actor=None, room=None, study=False):
    """Which accepted item is drawn in place of each live sheet, plus warnings.

    study holds a draft's ready sheet through contact when its energized one is missing.
    Without it the sword's energized blade appears for that moment.
    """
    result, notes = {}, []
    for sheet, suffix in WEAPON_SHEETS.get(weapon, {}).items():
        item = accepted.get(f"weapons/{weapon}{suffix}")
        if item:
            result[sheet] = item, None
    ready = accepted.get(f"weapons/{weapon}")
    if ready and WEAPON_SHEETS.get(weapon) and "weapons/energized" not in result:
        if study:
            result["weapons/energized"] = ready, None
            notes.append(f"STUDY {weapon}: ready art held through contact, no energized sheet")
        else:
            notes.append(f"{weapon}: no energized sheet, the sword's blade shows at contact")
    character = "service_unit"
    if actor:
        state, _ = review.character_state(accepted, actor)
        if state == "playable":
            character = actor
            for action in review.CORE_ACTIONS+review.PLAY_ACTIONS:
                live = "player/service_unit_"+review.live_name(action)
                result[live] = accepted[f"player/{actor}_{action}"], None
            if weapon != "capacitor":
                notes.append(f"{actor}: its capacitor strikes stand in for {weapon}, as today's body does")
        else:
            notes.append(review.character_warning(accepted, actor))
    for action, own in WEAPON_ACTIONS.get(weapon, {}).items():
        # Never borrow the other character's body for one action.
        item = accepted.get(f"player/{character}_{weapon}_{own}")
        if item:
            result["player/service_unit_"+action] = item, weapons.WEAPONS[weapon]
    raised = accepted.get(f"weapons/{weapon}_raised")
    if raised:
        # A raised weapon in a low hand looks broken, so each action needs its own body sheet too.
        ready_for = [a for a in WEAPON_ACTIONS[weapon] if f"player/{character}_{weapon}_{WEAPON_ACTIONS[weapon][a]}" in accepted]
        if ready_for:
            result["weapons/raised"] = raised, None
        missing = [a for a in WEAPON_ACTIONS[weapon] if a not in ready_for]
        if missing:
            notes.append(f"{weapon}: raised weapon not used for {', '.join(missing)}, "
                         f"{character} has no own body sheet there")
    if room:
        for name, own in review.WORLD_SHEETS.items():
            item = accepted.get(f"world/{room}_{own}")
            if item:
                result["world/"+name] = item, None
        if not any(k.startswith("world/") for k in result):
            notes.append(f"{room}: no accepted floor or wall sheet, the cold kit stays")
    return result, notes


def dressed(art, changes):
    """A separate kit with these sheets replaced. The kit passed in is not changed."""
    result = copy.copy(art)
    result.entries, result.cells, result.flashes = dict(art.entries), dict(art.cells), dict(art.flashes)
    for name in ("blocks", "split_attacks", "shifts"):
        setattr(result, name, WeakKeyDictionary())
    result.raised_actions = ()
    if "weapons/raised" in changes:
        # The same body sheets that replacements() asked for. They are the only ones with a spec.
        result.raised_actions = tuple(k.removeprefix("player/service_unit_") for k, (_, spec) in changes.items() if spec)
    for sheet, (item, spec) in changes.items():
        entry = {**art.entries.get(sheet, art.entries["weapons/capacitor_blade"]), **item.entry}
        if sheet.startswith("world/"):
            entry["frames"] = art.entries[sheet]["frames"]      # Extra columns stay in the gallery.
        if spec:
            entry["durations_ms"] = retimed(spec, entry["durations_ms"])
        result.entries[sheet] = entry
        for old in [k for k in result.cells if k[0] == sheet]:
            del result.cells[old]
        for z, field in ((1, "path"), (2, "double")):
            picture = pygame.image.load(str(item.root/item.entry[field])).convert_alpha()
            w, h = (v*z for v in entry["cell"])
            for r in range(len(entry["rows"])):
                for i in range(entry["frames"]):
                    result.cells[sheet, z, r, i] = picture.subsurface(i*w, r*h, w, h)
    return result


class Wardrobe:
    """Builds each combination once from the untouched live kit."""

    def __init__(self, packages, scratch):
        self.review = review.review_packages(packages, scratch) if packages else review.Review()
        self.accepted = self.review.accepted()
        self.live, self.cache = lg.steel, {}
        self.actor = next((c for c in review.CHARACTERS
                           if any(k.startswith(f"player/{c}_") for k in self.review.items)), None)
        self.room = next((s for s in review.SECTORS
                          if any(k.startswith(f"world/{s}_") for k in self.review.items)), None)

    def choice(self, weapon, actor, room, sector, study=False):
        fits = room and self.room and ROOM_SECTOR[self.room] == sector
        return weapon, actor and self.actor, self.room if fits else None, study

    def wear(self, weapon, actor=False, room=False, sector="cold", study=False):
        """Return the kit for this choice and the warnings that belong on screen."""
        choice = self.choice(weapon, actor, room, sector, study)
        if choice not in self.cache:
            changes, notes = replacements(self.accepted, *choice)
            self.cache[choice] = (dressed(self.live, changes) if changes else self.live), notes, changes
        return self.cache[choice][:2]

    def changed(self, weapon, actor=False, room=False, sector="cold", study=False):
        """The live sheets that this choice replaces."""
        self.wear(weapon, actor, room, sector, study)
        return self.cache[self.choice(weapon, actor, room, sector, study)][2]


# Every body action, how to put a player into it, and the moments to draw.
BOARD = ("idle", "run", "dash", "cut_1", "cut_2", "dash_strike", "hurt", "death", "spawn", "revive")
SCREEN_ROWS = ("down_right", "up_right", "down_left", "up_left")


def posed(action, moment, direction):
    """A lab game whose player is at this moment (0 to 1) of an action."""
    from tools import weapon_lab as lab
    game = lab.LabGame("open", "capacitor")
    p, art = game.player, lg.steel
    p.clock, game.started, p.visual_move_requested = 10.0, -99, True
    p.aim_x, p.aim_y = p.attack_direction = lab.world_direction(*lab.SCREEN_DIRECTIONS[direction])
    entry = art.entries["player/service_unit_"+action]
    index = min(entry["frames"]-1, int(moment*entry["frames"]))
    at = (sum(entry["durations_ms"][:index])+entry["durations_ms"][index]/2)/1000
    share = at*1000/sum(entry["durations_ms"])
    if action in ("cut_1", "cut_2", "dash_strike"):
        p.swing = {"cut_1": "Attack1", "cut_2": "Attack3", "dash_strike": "DashAttack"}[action]
        p.attack_duration = p.weapon.total_ms/1000
        p.attack_elapsed = share*p.attack_duration
        p.attack_time = p.attack_duration-p.attack_elapsed
    elif action == "dash":
        p.dash_time = (1-share)*p.dash_duration
    elif action == "hurt":
        p.visual_hurt = (1-share)*.15
    elif action == "death":
        p.health = 0
    elif action == "spawn":
        game.started = p.clock-at
    else:
        p.clock = at
        p.visual_motion = (.05, 0) if action == "run" else (0, 0)
    # The renderer notices a new player first, then keeps these two clocks.
    art.observe(game, 0)
    if action == "death":
        art.dead = at
    elif action == "revive":
        art.reboot = p.clock-at
    return game


def action_board(kits, out, weapon="capacitor"):
    """Four views of every action: each kit in turn, drawn by the real renderer."""
    from tools import weapon_lab as lab
    moments, size, saved = (0, .34, .67, .99), 80, []
    for action in BOARD:
        board = pygame.Surface((size*(len(moments)*len(kits)+len(kits)-1), size*len(SCREEN_ROWS)))
        board.fill((12, 20, 33))
        for k, kit in enumerate(kits):
            with patch.object(lg, "steel", kit):
                for r, direction in enumerate(SCREEN_ROWS):
                    for i, moment in enumerate(moments):
                        game = posed(action, moment, direction)
                        lab.draw_lab(game, lg.RenderMap(game.generator, 42), lab.lab_camera(game), 0,
                                     still=True, clean=True)
                        board.blit(lg.screen, ((k*(len(moments)+1)+i)*size, r*size),
                                   (320-size//2, 200-size//2-12, size, size))
        path = Path(out)/f"actions_{action}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(board, str(path))
        saved.append(path)
    return saved


def game_scenes(kits, out):
    """Three fixed scenes of the real game, with each named kit. Not lab scenes."""
    sys.path.insert(0, str(review.ROOT/"tools/art"))
    try:
        import gate_render
        import scenes
    finally:
        sys.path.pop(0)
    for name, kit in kits.items():
        with patch.object(lg, "steel", kit):
            for scene in scenes.REFERENCE:
                if scene.name in ("swing", "warning", "boss"):
                    path = Path(out)/f"game_{scene.name}_{name}.png"
                    path.parent.mkdir(parents=True, exist_ok=True)
                    gate_render.render(scene).save(path)


def fight(kit, weapon="capacitor"):
    """A fixed input script. Returns the rules' state per tick and the drawn body per tick."""
    from tools import weapon_lab as lab
    states, bodies = [], []
    with patch.object(lg, "steel", kit):
        kit.age, kit.reboot, kit.dead = 0, -100, 0
        game = lab.LabGame("ring", weapon)
        p = game.player
        for tick in range(720):
            kit.age += 1/60
            angle = lab.SCREEN_DIRECTIONS[list(lab.SCREEN_DIRECTIONS)[tick//45 % 8]]
            aim = lab.world_direction(*angle)
            move = (.7, .7) if 60 <= tick % 180 < 90 else (0, 0)
            press = tick > 40 and (tick % 60 < 35 or tick % 180 == 118)      # The last one is a dash attack.
            game.update_player(1/60, move, press, aim, tick % 180 in (112, 175))
            if tick in (200, 420):
                p.visual_hurt = .15
            if tick == 500:
                kit.reboot = p.clock
            states.append((p.x, p.y, p.attack_elapsed, p.attack_cooldown, p.dash_time, p.combo_step, p.swing,
                           tuple(e.hits for e in game.enemies)))
            key, frame, row, _ = kit.player_frame(p)
            bodies.append((key, frame, row))
    return states, bodies


def comparison(packages, out, weapon="capacitor"):
    """Four pictures of the same moment: baseline, actor only, room only and both."""
    from tools import weapon_lab as lab
    out, saved = Path(out), []
    with tempfile.TemporaryDirectory() as scratch:
        wardrobe = Wardrobe(packages, scratch)
        for name, actor, room in (("baseline", False, False), ("actor_only", True, False),
                                  ("room_only", False, True), ("both", True, True)):
            kit, notes = wardrobe.wear(weapon, actor, room)
            shown = {k.split("/")[0] for k in wardrobe.changed(weapon, actor, room)}
            if actor and "player" not in shown or room and "world" not in shown:
                print(f"{name}: not available", *notes)
                continue
            with patch.object(lg, "steel", kit):
                lab.lab_frame("open", weapon, "down_right", clean=True)
                lab.save_picture(out/f"{weapon}_{name}.png")
            saved.append(name)
            if name == "actor_only":
                action_board((wardrobe.live, kit), out)
            if name == "both":
                game_scenes({"baseline": wardrobe.live, "both": kit}, out)
                same = fight(wardrobe.live, weapon)[0] == fight(kit, weapon)[0]
                print("Scripted fight, 720 ticks:", "same rules result" if same else "FAIL, the rules changed")
        (out/"matrix.md").write_text(review.matrix_text(wardrobe.review), encoding="utf8")
    return saved


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("packages", nargs="+")
    parser.add_argument("--out", required=True)
    parser.add_argument("--weapon", choices=("capacitor", *WEAPON_SHEETS), default="capacitor")
    args = parser.parse_args()
    os.environ["LAST_ECHO_ART"] = "steel"
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    lg.init_display(42)
    print("Saved", *comparison(args.packages, args.out, args.weapon))


if __name__ == "__main__":
    main()
