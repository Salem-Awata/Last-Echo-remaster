"""The strict package review and the art preview.

The fixtures are recoloured copies of the live sheets with the art teams' key names,
written to a temporary folder. They are not the deliveries themselves.
"""
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from PIL import Image
import pygame

import last_echo_game as lg
from last_echo import weapons
from tests.test_weapon_lab import LabCase
from tools import art_preview, check_proposal, review_package as review, weapon_lab as lab

KIT = review.KIT.parent
LIVE = review.live_entries()
CONTRACT = review.contract_entries()
PALETTE = [tuple(bytes.fromhex(c)) for c in json.loads(review.KIT.read_bytes())["palette"]]
SWAP = {PALETTE[a]: PALETTE[b] for a, b in ((3, 18), (12, 19), (10, 23), (4, 21))}


def recolour(image):
    """Swap some palette colours, so that a preview is visibly different."""
    image = image.convert("RGBA")
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = pixels[x, y]
            pixels[x, y] = (*SWAP.get((r, g, b), (r, g, b)), a)
    return image


def png(image):
    data = io.BytesIO()
    image.save(data, "PNG")
    return data.getvalue()


def pack(entry, sheet):
    """(entry, {file name: bytes}) with an exact doubled sheet."""
    files = {entry["path"]: png(sheet)}
    if "double" in entry:
        files[entry["double"]] = png(sheet.resize((2*sheet.width, 2*sheet.height), Image.Resampling.NEAREST))
    return entry, files


def copied(source, key):
    entry = copy.deepcopy(LIVE[source])
    entry.update(key=key, path=key+".png", double=key+"_2x.png", priority="P1", wired=False,
                 preview_only=False)
    with Image.open(KIT/LIVE[source]["path"]) as image:
        return pack(entry, recolour(image))


def heavy(key, source, first=0):
    """A contract sheet filled with frames of a live sheet around the same pivot."""
    entry, live = copy.deepcopy(CONTRACT[key]), LIVE[source]
    (w, h), (u, v) = entry["cell"], live["cell"]
    dx, dy = entry["pivot"][0]-live["pivot"][0], entry["pivot"][1]-live["pivot"][1]
    sheet = Image.new("RGBA", (w*entry["frames"], h*len(entry["rows"])), (*PALETTE[0], 0))
    with Image.open(KIT/live["path"]) as image:
        image = recolour(image)
    for r in range(len(entry["rows"])):
        for i in range(entry["frames"]):
            j = i+first
            sheet.paste(image.crop((j*u, r*v, j*u+u, r*v+v)), (i*w+dx, r*h+dy))
            entry["sockets"][r][i] = {name: [x+dx, y+dy] for name, (x, y) in live["sockets"][r][j].items()}
    return pack(entry, sheet)


ACTOR = [copied("player/service_unit_"+review.live_name(a), "player/relay_tech_"+a)
         for a in review.CORE_ACTIONS+review.PLAY_ACTIONS]
READY = copied("player/service_unit_idle", "player/relay_tech_attack_ready")
ROOM = [copied("world/"+n, "world/switchyard_"+own) for n, own in review.WORLD_SHEETS.items()]
HEAVY = [heavy("weapons/stackbreaker", "weapons/capacitor_blade"),
         heavy("weapons/stackbreaker_energized", "weapons/energized"),
         heavy("weapons/stackbreaker_cut_1", "weapons/cut_1"),
         heavy("player/service_unit_stackbreaker_cut_1", "player/service_unit_finisher")]


def write(folder, sheets, name="manifest_proposal.json", edit=None):
    entries = [copy.deepcopy(e) for e, _ in sheets]
    folder = Path(folder)
    for _, files in sheets:
        for path, data in files.items():
            (folder/path).parent.mkdir(parents=True, exist_ok=True)
            (folder/path).write_bytes(data)
    if edit:
        edit(entries)
    (folder/name).write_text(json.dumps({"version": 1, "entries": entries}), encoding="utf8")
    return folder


class PackageCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)/"package"
        self.folder.mkdir()
        self.scratch = Path(temp.name)/"scratch"
        self.runs = 0

    def review(self, *paths):
        self.runs += 1
        return review.review_packages(paths or [self.folder], self.scratch/str(self.runs))

    def blocked(self, result, words):
        text = " | ".join(result.errors+[p for i in result.items.values() for p in i.problems])
        self.assertFalse(result.ok)
        self.assertIn(words, text)


class ValidTests(PackageCase):
    def test_complete_packages_pass(self):
        write(self.folder, ACTOR+[READY]+ROOM+HEAVY)
        result = self.review()
        self.assertEqual((result.errors, [i.problems for i in result.items.values() if i.problems]), ([], []))
        self.assertEqual(len(result.accepted()), 10+1+2+4)
        self.assertEqual(review.character_state(result.accepted(), "relay_tech"), ("playable", []))
        # The older check still accepts the same fragment.
        self.assertEqual(check_proposal.check(self.folder/"manifest_proposal.json"), ([], 0))

    def test_zip_is_read_but_never_run(self):
        write(self.folder, ROOM)
        marker = self.folder.parent/"ran"
        (self.folder/"export.py").write_text(f"open({str(marker)!r}, 'w')")
        archive = self.folder.parent/"room.zip"
        with zipfile.ZipFile(archive, "w") as out:
            for path in self.folder.rglob("*"):
                out.write(path, path.relative_to(self.folder))
        result = self.review(archive)
        self.assertTrue(result.ok, result.errors)
        self.assertEqual(result.ignored, ["export.py"])
        self.assertEqual(list(self.scratch.rglob("*.py")), [])
        self.assertFalse(marker.exists())

    def test_matrix_separates_the_four_states(self):
        write(self.folder, ROOM[:1]+HEAVY[:1], edit=lambda e: e[1].update(frames=2))
        rows = {r["key"]: r for r in review.matrix(self.review())}
        self.assertEqual({k: rows[k]["status"] for k in (
            "world/switchyard_floor", "weapons/stackbreaker", "world/switchyard_wall", "world/tread")},
            {"world/switchyard_floor": "accepted for preview", "weapons/stackbreaker": "blocked",
             "world/switchyard_wall": "absent", "world/tread": "live"})
        self.assertIn("no draw hook", rows["world/switchyard_cover"]["detail"])
        self.assertNotIn("wired", {r["status"] for r in rows.values()})


    def test_extra_floor_columns_stay_in_the_gallery(self):
        entry, files = ROOM[0]
        with Image.open(io.BytesIO(files[entry["path"]])) as image:
            wide = Image.new("RGBA", (48*8, 48))
            wide.paste(image, (0, 0))
            wide.paste(image.crop((0, 0, 48*3, 48)), (48*5, 0))
        entry = {**entry, "frames": 8, "durations_ms": [0]*8, "sockets": [[{}]*8]}
        write(self.folder, [pack(entry, wide)])
        result = self.review()
        self.assertTrue(result.ok, result.items)
        self.assertIn("columns 0 to 4", result.items["world/switchyard_floor"].note)
        write(self.folder, [pack({**entry, "frames": 4, "durations_ms": [0]*4, "sockets": [[{}]*4]},
                                 wide.crop((0, 0, 48*4, 48)))])
        self.blocked(self.review(), "needs 5")

    def test_undrawn_room_sheets_are_still_checked(self):
        cover = copied("world/tread", "world/switchyard_cover")
        cover[0].update(frames=2, pivot=[24, 36], durations_ms=[0]*2, sockets=[[{}]*2])
        with Image.open(io.BytesIO(cover[1][cover[0]["path"]])) as image:
            cover = pack(cover[0], image.crop((0, 0, 96, 48)))
        write(self.folder, [cover])
        self.blocked(self.review(), "The sheet itself passes")
        write(self.folder, [cover], edit=lambda e: e[0].update(pivot=[24, 30]))
        self.blocked(self.review(), "pivot is [24, 30]")
        self.assertNotIn("itself passes", str(self.review().items["world/switchyard_cover"].problems))

    def test_inspection_pose_outside_the_fragments(self):
        write(self.folder, ACTOR)
        entry, files = READY
        for path, data in files.items():
            (self.folder/path).write_bytes(data)
        (self.folder/"study.json").write_text(json.dumps(entry), encoding="utf8")
        result = self.review()
        self.assertTrue(result.ok, result.errors)
        self.assertEqual(result.items[entry["key"]].note, "inspection only")

    def test_a_hand_away_from_the_forearm_is_noted(self):
        for action in review.CORE_ACTIONS+review.PLAY_ACTIONS:
            self.assertEqual(review.grip_gap(LIVE["player/service_unit_"+review.live_name(action)], LIVE), 0)

        def shorten(entries):
            hand = entries[0]["sockets"][0][0]["hand"]
            hand[0] -= 6
        write(self.folder, ACTOR[:1], edit=shorten)
        result = self.review()
        self.assertIn("from the end of today's forearm", result.items["player/relay_tech_idle"].note)
        text = review.socket_text(result)
        self.assertIn("1 of 16 checked frames", text)
        self.assertIn("| `relay_tech_idle` | front_right | 0 |", text)


class MalformedTests(PackageCase):
    def test_bad_fields(self):
        cases = {
            "cell must": lambda e: e.update(cell=[48]),
            "pivot must": lambda e: e.update(pivot="24,40"),
            "frames must": lambda e: e.update(frames=True),
            "rows must": lambda e: e.update(rows=["front_right"]*4),
            "rows is": lambda e: e.update(rows=e["rows"][::-1]),
            "durations_ms must": lambda e: e.update(durations_ms=[1.5]*4),
            "sockets must": lambda e: e.update(sockets=[[{"hand": [1]}]]),
            "sockets must be indexed": lambda e: e["sockets"].pop(),
            "socket outside": lambda e: e["sockets"][0][0].update(hand=[48, 0]),
            "needs hand and shoulder": lambda e: e["sockets"][1][2].pop("shoulder"),
            "still placeholders": lambda e: [c.update(hand=[24, 40], shoulder=[24, 40])
                                             for row in e["sockets"] for c in row],
            "blade_layer must be [": lambda e: e.update(blade_layer=["over"]*4),
            "one blade_layer per row": lambda e: e.pop("blade_layer"),
            "wired=false": lambda e: e.update(wired=True),
            "missing or wrong type: priority": lambda e: e.pop("priority"),
            "pivot outside": lambda e: e.update(pivot=[60, 40]),
            "path must": lambda e: e.update(path="player/other.png"),
            "double is not declared": lambda e: e.pop("double"),
            "expected PNG": lambda e: e.update(cell=[40, 48]),
        }
        write(self.folder, ACTOR[:1])
        good = (self.folder/"manifest_proposal.json").read_text(encoding="utf8")
        self.assertTrue(self.review().ok)
        for words, change in cases.items():
            with self.subTest(words):
                data = json.loads(good)
                change(data["entries"][0])
                (self.folder/"manifest_proposal.json").write_text(json.dumps(data), encoding="utf8")
                result = self.review()
                self.blocked(result, words)
                self.assertEqual(result.accepted(), {})

    def test_swing_phases_must_match_the_sword(self):
        cut = next(s for s in ACTOR if s[0]["key"].endswith("cut_1"))
        write(self.folder, [cut], edit=lambda e: e[0].update(durations_ms=[42, 60, 45, 49, 60, 54]))
        self.blocked(self.review(), "differ from the capacitor contract")

    def test_missing_pictures_and_wrong_case(self):
        write(self.folder, ROOM)
        (self.folder/"world/switchyard_floor_2x.png").unlink()
        self.blocked(self.review(), "switchyard_floor_2x.png is missing")
        # The same package is only pending for the older check.
        self.assertEqual(check_proposal.check(self.folder/"manifest_proposal.json"), ([], 1))
        os.rename(self.folder/"world/switchyard_wall.png", self.folder/"world/Switchyard_wall.png")
        self.blocked(self.review(), "switchyard_wall.png is missing")

    def test_bad_pixels(self):
        def change(name, edit):
            for file, z in ((f"world/{name}.png", 1), (f"world/{name}_2x.png", 2)):
                with Image.open(self.folder/file) as image:
                    image = image.convert("RGBA")
                edit(image, z)
                image.save(self.folder/file)

        def fill(color):
            return lambda image, z: image.paste(color, (20*z, 14*z, 21*z, 15*z))
        for words, edit in (("palette", fill((1, 2, 3, 255))), ("palette", fill((*PALETTE[3], 128))),
                            ("palette", fill((9, 9, 9, 0))),
                            ("empty frame", lambda image, z: image.paste((*PALETTE[0], 0), (0, 0, 48*z, 48*z))),
                            ("exact doubled", lambda image, z: z == 2 and image.putpixel((40, 30), (*PALETTE[7], 255)))):
            with self.subTest(words):
                write(self.folder, ROOM[:1])
                self.assertTrue(self.review().ok)
                change("switchyard_floor", edit)
                self.blocked(self.review(), words)
        (self.folder/"world/switchyard_floor.png").write_bytes(b"not a picture")
        self.blocked(self.review(), "cannot be read")
        write(self.folder, ACTOR[:1])

        def repeat(image, z):
            image.paste(image.crop((0, 0, 48*z, 48*z)), (48*z, 0))
        for file, z in (("idle", 1), ("idle_2x", 2)):
            with Image.open(self.folder/f"player/relay_tech_{file}.png") as image:
                image = image.convert("RGBA")
            repeat(image, z)
            image.save(self.folder/f"player/relay_tech_{file}.png")
        self.blocked(self.review(), "repeats a frame")

    def test_duplicate_keys_across_fragments(self):
        write(self.folder, ROOM)
        write(self.folder, ROOM[:1], name="second.json")
        result = self.review()
        self.blocked(result, "declared twice")
        self.assertEqual(result.accepted(), {})
        other = self.folder.parent/"other"
        other.mkdir()
        write(other, ROOM[:1])
        (self.folder/"second.json").unlink()
        self.assertTrue(self.review().ok)
        self.blocked(self.review(self.folder, other), "declared twice")

    def test_empty_and_malformed_fragments(self):
        self.blocked(self.review(), "no manifest fragment")
        file = self.folder/"manifest_proposal.json"
        for text, words in (('{"version": 1, "entries": []}', "empty"), ('{"version": 1, "entries": {}}', "empty"),
                            ('{"version": 1}', "no entries list"), ('{"version": 1, "ent', "malformed"),
                            ('{"version": 1, "entries": [], "entries": [1]}', "appears twice"),
                            ('{"version": 2, "entries": [{"key": "world/x"}]}', "version must be 1"),
                            ('{"version": 1, "entries": [5, {"key": null}, {"key": "../x"}]}', "no usable key")):
            with self.subTest(words):
                file.write_text(text)
                self.blocked(self.review(), words)
        self.blocked(self.review(self.folder/"nowhere"), "not a folder")

    def test_unsafe_paths(self):
        write(self.folder, ROOM[:1])
        outside = self.folder.parent/"outside.png"
        outside.write_bytes((self.folder/"world/switchyard_floor.png").read_bytes())
        for name in ("/etc/hostname", "../outside.png", "C:/x.png", "C:x.png", "world\\x.png", "//host/x.png"):
            self.assertTrue(review.file_problem(self.folder, name), name)
            write(self.folder, ROOM[:1], edit=lambda e: e[0].update(double=name))
            self.blocked(self.review(), "double must be")
        write(self.folder, ROOM[:1])
        target = self.folder/"world/switchyard_floor.png"
        target.unlink()
        try:
            target.symlink_to(outside)
        except OSError:
            self.skipTest("Windows needs a permission to create links")
        self.blocked(self.review(), "is a link")

    def test_unsafe_archives(self):
        def member(name, data=b"{}", link=False):
            path = self.folder.parent/"bad.zip"
            info = zipfile.ZipInfo("placeholder")
            info.filename = name
            if link:
                info.create_system = 3
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
            with zipfile.ZipFile(path, "w") as out:
                out.writestr("ok.json", "{}")
                out.writestr(info, data)
            return path
        for name in ("../escape.json", "/abs.json", "a/../../b.json", "C:/x.json", "a\\b.json"):
            with self.subTest(name):
                self.blocked(self.review(member(name)), "bad.zip")
        self.blocked(self.review(member("link.png", b"/etc/hostname", link=True)), "is a link")
        self.blocked(self.review(member("OK.json")), "appears twice")
        with patch.object(review, "MAX_FILE", 10):
            self.blocked(self.review(member("big.json", b" "*11)), "larger than")
        (self.folder.parent/"text.zip").write_text("no archive")
        self.blocked(self.review(self.folder.parent/"text.zip"), "not a readable ZIP")
        self.assertEqual([p for p in self.folder.parent.rglob("*") if p.name in ("escape.json", "b.json")], [])

    def test_unknown_live_and_undrawn_ids(self):
        def rename(key):
            return lambda e: e[0].update(key=key, path=key+".png", double=key+"_2x.png")
        for key, words in (("weapons/plasma_whip", "unknown ID"), ("player/other_robot_idle", "unknown ID"),
                           ("player/relay_tech_dance", "unknown ID"), ("world/tread", "already live"),
                           ("world/harbour_floor", "unknown ID"), ("world/switchyard_rack_cover", "unknown ID"),
                           ("player/relay_tech_cut_1", "unknown ID"), ("world/switchyard_decal", "no draw hook")):
            with self.subTest(key):
                write(self.folder, ROOM[:1], edit=rename(key))
                self.blocked(self.review(), words)
                self.assertEqual(self.review().accepted(), {})


class PreviewTests(LabCase, PackageCase):
    def wardrobe(self, *sheets, edit=None):
        write(self.folder, list(sheets), edit=edit)
        self.runs += 1
        return art_preview.Wardrobe([self.folder], self.scratch/str(self.runs))

    def picture(self, kit, weapon="capacitor", direction="down_right", until=None):
        with patch.object(lg, "steel", kit):
            game, _ = lab.lab_frame("open", weapon, direction, clean=True, until=until)
        return pygame.image.tobytes(lg.screen, "RGB"), game

    def test_no_package_is_the_live_kit(self):
        empty = art_preview.Wardrobe([], self.scratch)
        for weapon in lab.LAB_WEAPONS:
            self.assertIs(empty.wear(weapon, True, True)[0], lg.steel)

    def test_actor_room_and_both(self):
        before = hashlib.sha256(review.KIT.read_bytes()).hexdigest()
        entries, cells = dict(lg.steel.entries), dict(lg.steel.cells)
        closet = self.wardrobe(*ACTOR, *ROOM)
        seen = {self.picture(closet.wear("capacitor", *choice)[0])[0]
                for choice in ((False, False), (True, False), (False, True), (True, True))}
        self.assertEqual(len(seen), 4)
        # Taking the art off again leaves nothing behind.
        self.assertIs(closet.wear("capacitor")[0], lg.steel)
        self.assertEqual((lg.steel.entries, lg.steel.cells), (entries, cells))
        self.assertEqual(hashlib.sha256(review.KIT.read_bytes()).hexdigest(), before)
        self.assertEqual(self.picture(lg.steel)[0], self.picture(closet.wear("capacitor")[0])[0])

    def test_the_room_shows_only_in_its_own_sector(self):
        closet = self.wardrobe(*ACTOR, *ROOM)
        world = {"world/"+name for name in review.WORLD_SHEETS}
        self.assertLessEqual(world, set(closet.changed("capacitor", True, True, "cold")))
        for sector in ("ash", "dusk"):
            changed = set(closet.changed("capacitor", True, True, sector))
            self.assertFalse(changed & world)
            self.assertIn("player/service_unit_idle", changed)      # The character goes everywhere.
            self.assertIs(closet.wear("capacitor", False, True, sector)[0], lg.steel)

    def test_sector_changes_leave_nothing_behind(self):
        closet = self.wardrobe(*ROOM)
        seen = []
        for sector in ("cold", "ash", "dusk", "cold"):
            with patch.object(lg, "steel", closet.wear("capacitor", False, True, sector)[0]):
                lab.lab_frame("cover", "capacitor", "right", clean=True, sector=sector)
            seen.append(pygame.image.tobytes(lg.screen, "RGB"))
        self.assertEqual(seen[0], seen[3])
        self.assertEqual(len(set(seen)), 3)
        for i, sector in ((1, "ash"), (2, "dusk")):
            lab.lab_frame("cover", "capacitor", "right", clean=True, sector=sector)
            self.assertEqual(seen[i], pygame.image.tobytes(lg.screen, "RGB"))

    def test_a_missing_room_sheet_falls_back_alone(self):
        for sheet, live in zip(ROOM, review.WORLD_SHEETS):
            closet = self.wardrobe(sheet)
            self.assertEqual(set(closet.changed("capacitor", False, True)), {"world/"+live})
            other = next("world/"+n for n in review.WORLD_SHEETS if n != live)
            kit = closet.wear("capacitor", False, True)[0]
            self.assertIs(kit.cells[other, 1, 0, 0], lg.steel.cells[other, 1, 0, 0])

    def test_study_mode_holds_the_ready_art_through_contact(self):
        ready, energized = HEAVY[:2]
        closet = self.wardrobe(ready)
        plain, notes = closet.wear("stackbreaker")
        self.assertIs(plain.cells["weapons/energized", 1, 0, 0], lg.steel.cells["weapons/energized", 1, 0, 0])
        self.assertIn("sword's blade shows", notes[0])
        study, notes = closet.wear("stackbreaker", study=True)
        self.assertIn("STUDY", notes[0])
        for row in range(8):
            self.assertEqual(*(pygame.image.tobytes(study.cells[key, 1, row, 0], "RGBA")
                               for key in ("weapons/energized", "weapons/capacitor_blade")))
        self.assertEqual(art_preview.fight(plain, "stackbreaker"), art_preview.fight(study, "stackbreaker"))
        # A real energized sheet always wins, and the sword is never touched.
        closet = self.wardrobe(ready, energized)
        self.assertEqual(closet.wear("stackbreaker", study=True)[1], [])
        self.assertIs(closet.wear("capacitor", study=True)[0], lg.steel)

    def test_missing_pose_means_full_fallback(self):
        for gone in review.CORE_ACTIONS:
            closet = self.wardrobe(*[s for s in ACTOR if not s[0]["key"].endswith("_"+gone)])
            kit, notes = closet.wear("capacitor", True)
            self.assertIs(kit, lg.steel)
            self.assertIn("full fallback", notes[0])
            self.assertIn(gone, notes[0])

    def test_a_swap_during_play_holds_the_character_out(self):
        for gone in review.PLAY_ACTIONS:
            closet = self.wardrobe(*[s for s in ACTOR if not s[0]["key"].endswith("_"+gone)], READY)
            kit, notes = closet.wear("capacitor", True)
            self.assertIs(kit, lg.steel)
            self.assertIn("REVIEW WARNING", notes[0])
            self.assertIn(review.live_name(gone), notes[0])

    def test_blocked_sheet_counts_as_missing(self):
        closet = self.wardrobe(*ACTOR, edit=lambda e: e[1].update(pivot=[24, 39]))
        kit, notes = closet.wear("capacitor", True)
        self.assertIs(kit, lg.steel)
        self.assertIn("run", notes[0])

    def test_draft_weapon_art_keeps_its_own_timing(self):
        closet = self.wardrobe(*HEAVY)
        self.assertEqual(closet.review.ok, True)
        kit, _ = closet.wear("stackbreaker")
        self.assertIsNot(kit, lg.steel)
        self.assertIs(closet.wear("rail_lance")[0], lg.steel)       # Each sheet falls back alone.
        spec, entry = weapons.WEAPONS["stackbreaker"], CONTRACT["player/service_unit_stackbreaker_cut_1"]
        ends = [sum(entry["durations_ms"][:i+1]) for i in range(entry["frames"])]
        for ms in range(1, spec.total_ms, 7):
            wanted = next(i for i, end in enumerate(ends) if ms < end)
            shown = kit.frame("player/service_unit_cut_1", progress=weapons.art_progress(spec, ms/spec.total_ms))
            self.assertEqual(shown, wanted, ms)
        old, a = self.picture(lg.steel, "stackbreaker")
        new, b = self.picture(kit, "stackbreaker")
        self.assertNotEqual(old, new)
        self.assertEqual(vars(a.player)["attack_elapsed"], vars(b.player)["attack_elapsed"])
        self.assertEqual(weapons.outline(a.player), weapons.outline(b.player))

    def test_another_body_is_never_borrowed_for_one_swing(self):
        closet = self.wardrobe(*ACTOR, *HEAVY)
        changes, _ = art_preview.replacements(closet.accepted, "stackbreaker", "relay_tech")
        self.assertEqual({i.key.split("_")[0] for k, (i, _) in changes.items() if k.startswith("player/")},
                         {"player/relay"})

    def test_the_art_never_changes_the_rules(self):
        closet = self.wardrobe(*ACTOR, *ROOM)
        for weapon in lab.LAB_WEAPONS:
            old, bodies = art_preview.fight(lg.steel, weapon)
            new, dressed = art_preview.fight(closet.wear(weapon, True, True)[0], weapon)
            self.assertEqual(old, new)
            self.assertEqual(bodies, dressed)
            self.assertGreater(sum(old[-1][-1]), 0)
        seen = {key.removeprefix("player/service_unit_") for key, _, _ in bodies}
        self.assertEqual(seen, set(art_preview.BOARD)-{"death"})

    def test_every_action_can_be_posed(self):
        for action in art_preview.BOARD:
            frames = set()
            for moment in (0, .34, .67, .99):
                game = art_preview.posed(action, moment, "down_right")
                key, frame, _, _ = lg.steel.player_frame(game.player)
                self.assertEqual(key, "player/service_unit_"+action)
                frames.add(frame)
            self.assertGreaterEqual(len(frames), 3, action)

    def test_comparison_pictures(self):
        write(self.folder, ROOM)
        out = self.folder.parent/"out"
        self.assertEqual(art_preview.comparison([self.folder], out), ["baseline", "room_only"])
        self.assertTrue((out/"matrix.md").is_file())


if __name__ == "__main__":
    unittest.main()
