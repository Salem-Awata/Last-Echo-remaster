"""The weapon test room. Expected values come from docs/review/C02/weapon_contract.md."""
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import pygame

import last_echo_game as lg
from last_echo import rewards, weapons
from last_echo.weapons import WEAPONS
from tools import weapon_lab as lab
from tools.weapon_measure import Bench, RADIUS, STEP, SWEEP_WIDTHS, second_press, starts_while_holding, swing

ROOT = Path(__file__).resolve().parents[1]
# Contact start, contact end, total, next press, chain window, first repeat (ms).
CONTRACT = {"capacitor": (102, 186, 300, 350, 520, 280),
            "stackbreaker": (220, 330, 520, 620, 790, 424),
            "rail_lance": (150, 230, 380, 440, 610, 324)}
REACH = {"capacitor": (.95, 1.33), "stackbreaker": (1.15, 1.38), "rail_lance": (1.40, 1.75)}


class LabCase(unittest.TestCase):
    """Runs with real Steel art, then restores whatever renderer was active."""
    NAMES = ("steel", "window", "screen", "clock", "title_font", "font", "small_font", "big_font",
             "background")

    @classmethod
    def setUpClass(cls):
        cls.kept = {name: getattr(lg, name, None) for name in cls.NAMES}
        with patch.dict(os.environ, {"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy",
                                     "LAST_ECHO_ART": "steel"}):
            lg.init_display(42)

    @classmethod
    def tearDownClass(cls):
        for name, value in cls.kept.items():
            setattr(lg, name, value)


class TimingTests(LabCase):
    def test_contact_and_next_press(self):
        for key, (start, end, total, again, _, _) in CONTRACT.items():
            game = swing(key)
            self.assertAlmostEqual(game.contacts[0]*1000, start, delta=1.1)
            self.assertAlmostEqual(game.contacts[-1]*1000, end, delta=1.1)
            self.assertEqual(WEAPONS[key].total_ms, total)
            held = starts_while_holding(key)
            self.assertAlmostEqual(held[1][0]*1000, again, delta=1.1)

    def test_press_release_and_buffer(self):
        for key, (_, _, _, again, _, _) in CONTRACT.items():
            # One tap is one swing, however long the wait.
            self.assertEqual(len(starts_while_holding(key, count=2)), 2)
            self.assertIsNone(second_press(key, 5))
            # A press is remembered for 220 ms, so an earlier one is lost.
            self.assertIsNone(second_press(key, (again-225)/1000))
            self.assertAlmostEqual(second_press(key, (again-210)/1000)[0]*1000, again, delta=1.1)

    def test_chain_and_reset(self):
        for key, (_, _, _, _, window, _) in CONTRACT.items():
            self.assertEqual([s for _, s in starts_while_holding(key)], ["Attack1", "Attack3", "Attack1"])
            self.assertEqual(second_press(key, (window-3)/1000)[1], "Attack3")
            self.assertEqual(second_press(key, (window+3)/1000)[1], "Attack1")
            self.assertEqual(second_press(key, (window+190)/1000, "Rhythm")[1], "Attack3")
            self.assertEqual(second_press(key, (window+210)/1000, "Rhythm")[1], "Attack1")

    def test_aim_is_locked_at_the_press(self):
        for key in CONTRACT:
            game = Bench(key, ((.7, 0), (0, .7)))
            for i in range(700):
                game.tick(.001, i == 0, angle=0 if i == 0 else math.pi/2)
            hits = [e.hits for e in game.enemies]
            self.assertEqual(hits, [1, 0], key)

    def test_frame_rates_and_a_long_frame(self):
        for key, (start, *_) in CONTRACT.items():
            for dt in (1/30, 1/60, 1/120, .3, .34):
                with self.subTest(weapon=key, dt=dt):
                    game = swing(key, ((.6, 0), (.5, .1)), dt=dt, seconds=1)
                    self.assertEqual([e.hits for e in game.enemies], [1, 1])
                    late = game.contacts[0]*1000-start
                    self.assertGreaterEqual(late, -1e-6)
                    self.assertLess(late, dt*1000+1e-6)

    def test_upgrades(self):
        for key, (start, end, _, again, _, repeat) in CONTRACT.items():
            fast = swing(key, (), "Tempo")
            self.assertAlmostEqual(fast.contacts[0]*1000, start/1.1, delta=1.1)
            self.assertAlmostEqual(starts_while_holding(key, "Tempo")[1][0]*1000, again/1.1, delta=1.1)
            dashed = swing(key, (), "Afterimage", dash=True, seconds=1)
            self.assertEqual(len(dashed.repeats), 1)
            self.assertAlmostEqual(dashed.repeats[0]*1000, repeat, delta=1.1)
            self.assertEqual(swing(key, (), "Refrain").repeats, [])     # First swing never repeats.
            game = Bench(key, (), "Refrain")
            for _ in range(round(2.2*again)):
                game.tick(.001, game.now < 2*again/1000-.05)
            self.assertAlmostEqual(game.repeats[0]*1000-again, repeat, delta=2.1)
            self.assertGreater(repeat, end)


class HitTests(LabCase):
    def test_reach_edges(self):
        for key, (reach, _) in REACH.items():
            for extra, card in ((0, ()), (.18, ("Reach",))):
                far = reach+extra+STEP+RADIUS
                for distance, hits in ((far-.002, 1), (far+.002, 0)):
                    game = swing(key, ((distance, 0),), *card)
                    self.assertEqual(game.enemies[0].hits, hits, (key, card, distance))

    def test_dash_reach_and_travel(self):
        for key, (_, reach) in REACH.items():
            empty = swing(key, dash=True, seconds=.7)
            player = empty.player
            self.assertAlmostEqual(player.swing_reach, reach)
            travelled = player.x-Bench(key).player.x        # Includes the forward step.
            for error, hits in ((-.002, 1), (.002, 0)):
                game = swing(key, ((travelled+reach+RADIUS+error, 0),), dash=True, seconds=.7)
                # The sword stops hitting at 186 ms, after the 150 ms dash has ended.
                self.assertEqual(game.enemies[0].hits, hits, key)

    def test_heavy_contact_starts_after_the_dash(self):
        game = Bench("stackbreaker")
        ended = None
        for i in range(300):
            game.tick(.001, i == 0, i == 0)
            if ended is None and not game.player.dash_time:
                ended = game.now*1000
        self.assertAlmostEqual(ended, 150, delta=1.1)
        self.assertAlmostEqual(game.contacts[0]*1000-ended, 70, delta=2.1)

    def test_dash_cancels_every_phase(self):
        for key, (start, end, total, again, _, _) in CONTRACT.items():
            for at, hits in ((start//2, 0), ((start+end)//2, 1), ((end+total)//2, 1)):
                with self.subTest(weapon=key, at=at):
                    game = Bench(key, ((.6, 0),))
                    for i in range(at+1):
                        game.tick(.001, i == 0, i == at)
                    self.assertEqual(game.player.attack_time, 0)
                    self.assertAlmostEqual(game.player.attack_cooldown*1000, again-at, delta=1.1)
                    for _ in range(600):
                        game.tick(.001)
                    self.assertEqual(game.enemies[0].hits, hits)

    def test_two_targets_are_independent(self):
        for key in CONTRACT:
            both = swing(key, ((.6, 0), (.9, .1)))
            self.assertEqual([e.hits for e in both.enemies], [1, 1])
            one = swing(key, ((.6, 0), (-.9, 0)))
            self.assertEqual([e.hits for e in one.enemies], [1, 0])
            self.assertEqual(one.enemies[1].health, 10**6)
            self.assertEqual((one.enemies[1].x, one.enemies[1].y), one.enemies[1].home)

    def test_wall_and_corner(self):
        for key in CONTRACT:
            for scene, blocked, open_side in (("wall", 0, 180), ("corner", 37.6, 142.4)):
                with self.subTest(weapon=key, scene=scene):
                    game, _ = lab.lab_frame(scene, key, blocked)
                    self.assertEqual([e.hits for e in game.enemies], [0, 0])
                    game, _ = lab.lab_frame(scene, key, open_side)
                    # Only the lance reaches the far target of the wall scene.
                    reaches = scene == "corner" or key == "rail_lance"
                    self.assertEqual([e.hits for e in game.enemies], [0, int(reaches)])

    def test_sweep_widths_change_only_the_lab(self):
        kept = weapons.LANE_SWEEP_CELLS_PER_DEGREE
        for name, extra in SWEEP_WIDTHS.items():
            with patch.object(weapons, "LANE_SWEEP_CELLS_PER_DEGREE", extra/8):
                for error, hits in ((-.002, 1), (.002, 0)):
                    game = swing("rail_lance", ((.9, .2+extra+RADIUS+error),), "Sweep")
                    self.assertEqual(game.enemies[0].hits, hits, name)
        self.assertEqual(weapons.LANE_SWEEP_CELLS_PER_DEGREE, kept)
        self.assertAlmostEqual(8*kept, SWEEP_WIDTHS["C02 draft"])


class ViewTests(LabCase):
    def picture(self, *args, **options):
        game, mouse = lab.lab_frame(*args, **options)
        return pygame.image.tobytes(lg.screen, "RGB"), game, mouse

    def test_mouse_projection_hits_all_eight_directions(self):
        for zoom in (1, 2):
            for name, screen in lab.SCREEN_DIRECTIONS.items():
                game, _ = lab.lab_frame("ring", "capacitor", name, zoom=zoom)
                wanted = lab.world_direction(*screen)
                for a, b in zip(game.player.attack_direction, wanted):
                    self.assertAlmostEqual(a, b, delta=.02)
                index = list(lab.SCREEN_DIRECTIONS).index(name)
                self.assertEqual(game.enemies[index].hits, 1)

    def test_layers_and_sides(self):
        art = lg.steel
        for key in lab.LAB_WEAPONS:
            for name, (sx, sy) in lab.SCREEN_DIRECTIONS.items():
                drawn, original = [], art.blit

                def blit(dst, sheet, pos, z=1, i=0, r=0, **kwargs):
                    drawn.append((sheet, r))
                    return original(dst, sheet, pos, z, i, r, **kwargs)
                with patch.object(art, "blit", blit):
                    lab.lab_frame("open", key, name)
                body = next((s, r) for s, r in drawn if s.startswith("player/service_unit_"))
                view = art.entries[body[0]]["rows"][body[1]]
                with self.subTest(weapon=key, direction=name):
                    self.assertEqual(view.startswith("rear"), sy < 0)
                    if sx:
                        self.assertEqual(view.endswith("left"), sx < 0)
                    blade = next(i for i, (s, _) in enumerate(drawn) if s == "weapons/energized")
                    self.assertEqual(blade < drawn.index(body), sy < 0)
                    bearing = art.entries["weapons/energized"]["rows"][drawn[blade][1]]
                    dx, dy = lab.world_direction(sx, sy)
                    error = abs((math.degrees(math.atan2(dy, dx))-bearing+180) % 360-180)
                    self.assertLessEqual(error, 22.5)

    def test_a_wall_hides_the_body_and_shows_the_cue(self):
        cyan = pygame.Color(72, 222, 228)
        counts = []
        for scene in ("open", "cover"):
            lab.lab_frame(scene, "rail_lance", "up", clean=True)
            counts.append(pygame.transform.threshold(None, lg.screen, cyan, set_behavior=0,
                                                     threshold=(1, 1, 1)))
        self.assertGreater(counts[1], counts[0]+100)

    def test_status_follows_the_damage_clock(self):
        for key, (start, end, total, again, _, _) in CONTRACT.items():
            game = Bench(key, ((.6, 0),))
            seen = {}
            for i in range(again+20):
                game.tick(.001, i == 0)
                status = lab.lab_status(game)
                seen.setdefault(status["phase"], i)
                if game.player.attack_time:
                    self.assertAlmostEqual(status["elapsed_ms"], i, delta=.01)
                    self.assertEqual(status["phase"] == "active", bool(game.contacts and game.contacts[-1] > (i-.5)/1000))
            for phase, at in (("anticipation", 0), ("active", start), ("recovery", end),
                              ("cooldown", total), ("ready", again)):
                self.assertAlmostEqual(seen[phase], at, delta=1.1)
            self.assertEqual(lab.lab_status(game)["hits"], 1)

    def test_same_scene_same_picture_and_clean_mode(self):
        first = self.picture("line", "rail_lance", "right")
        again = self.picture("line", "rail_lance", "right")
        self.assertEqual(first[0], again[0])
        clean = self.picture("line", "rail_lance", "right", clean=True)
        self.assertNotEqual(first[0], clean[0])
        # Nothing of the lab's text or panel is left in the clean corner.
        corner = lg.screen.subsurface((0, 0, 240, 60)).copy()
        lab.lab_frame("line", "capacitor", "right", clean=True)
        self.assertEqual(pygame.image.tobytes(corner, "RGB"),
                         pygame.image.tobytes(lg.screen.subsurface((0, 0, 240, 60)), "RGB"))

    def test_moving_the_drawn_weapon_never_moves_the_hit(self):
        control = self.picture("ring", "rail_lance", "up")
        with lab.weapon_offset(9, -12):
            moved = self.picture("ring", "rail_lance", "up")
        self.assertNotEqual(control[0], moved[0])
        self.assertEqual(control[2], moved[2])
        self.assertEqual([e.hits for e in control[1].enemies], [e.hits for e in moved[1].enemies])
        self.assertEqual(weapons.outline(control[1].player), weapons.outline(moved[1].player))
        self.assertEqual(control[0], self.picture("ring", "rail_lance", "up")[0])


    def test_the_lance_lift_moves_only_the_straight_up_lance(self):
        for key in lab.LAB_WEAPONS:
            for name in lab.SCREEN_DIRECTIONS:
                with self.subTest(key=key, direction=name):
                    plain, game, _ = self.picture("ring", key, name)
                    with lab.lance_lift():
                        lifted, moved, _ = self.picture("ring", key, name)
                    self.assertEqual(plain != lifted, (key, name) == ("rail_lance", "up"))
                    self.assertEqual([e.hits for e in game.enemies], [e.hits for e in moved.enemies])

    def test_a_moved_weapon_leaves_the_effect_in_place(self):
        seen = []
        original = lg.steel.blit
        with patch.object(lg.steel, "blit", lambda dst, key, pos, *a, **k: seen.append((key, pos)) or
                          original(dst, key, pos, *a, **k)):
            self.picture("open", "rail_lance", "up")
            plain, seen[:] = dict(seen), []
            with lab.lance_lift():
                self.picture("open", "rail_lance", "up")
        for key, (x, y) in dict(seen).items():
            step = lab.LANCE_LIFT if key in lab.HELD_SHEETS else (0, 0)
            self.assertEqual((x-plain[key][0], y-plain[key][1]), step, key)


class IsolationTests(LabCase):
    def run_lab(self, events, frames=12):
        class Args:
            weapon, scene, sector, clean, package = None, "ring", "cold", False, []
            captures, study, lift = "unused", False, "off"
        Args.frames = frames
        script = iter(events)
        with patch.object(pygame.event, "get", side_effect=lambda: next(script, [])), \
                patch.object(pygame, "quit"), patch.dict(os.environ, {"LAST_ECHO_ART": "steel"}):
            return lab.run_lab(Args)

    def test_choice_reset_and_scene_keys(self):
        def key(code):
            return [pygame.event.Event(pygame.KEYDOWN, key=code)]
        for code, wanted in ((pygame.K_1, "capacitor"), (pygame.K_2, "stackbreaker"),
                             (pygame.K_3, "rail_lance")):
            self.assertEqual(self.run_lab([key(code)]).player.weapon.id, wanted)
        game = self.run_lab([key(pygame.K_TAB), key(pygame.K_u)])
        self.assertEqual((game.scene, game.upgrade), ("wall", "Reach"))
        with patch.object(lab, "lab_map", wraps=lab.lab_map) as maps:
            self.run_lab([key(pygame.K_e)]*3)
        self.assertEqual([c.args[1] for c in maps.call_args_list], ["cold", "ash", "dusk", "cold"])
        self.assertEqual([lab.lab_map(game, s).biome for s in lab.SECTORS], ["cold", "ash", "dusk"])
        held = self.run_lab([key(pygame.K_g)], frames=60)
        self.assertGreater(held.player.clock, 0)
        fresh = self.run_lab([key(pygame.K_g)]+[[]]*58+[key(pygame.K_r)], frames=60)
        self.assertEqual(lab.lab_status(fresh)["hits"], 0)
        self.assertLess(fresh.player.clock, .06)

    def test_the_game_and_the_profile_stay_untouched(self):
        kept = lg.Game, lg.draw_player, lg.draw_hud, lg.save
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(rewards, "SAVE", Path(folder)/"profile.json"):
            game = self.run_lab([[pygame.event.Event(pygame.KEYDOWN, key=pygame.K_g)]], frames=20)
            self.assertEqual(os.listdir(folder), [])
        self.assertEqual((lg.Game, lg.draw_player, lg.draw_hud, lg.save), kept)
        self.assertEqual((game.state, game.wave, game.rewards.coins), ("playing", 1, 0))
        self.assertNotIn("arc_baton", lab.LAB_WEAPONS)

    def test_command_line_still_works(self):
        def run(*args):
            env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
            return subprocess.run([sys.executable, "-B", "-m", "tools.weapon_lab", *args], cwd=ROOT, env=env,
                                  capture_output=True, text=True)
        with tempfile.TemporaryDirectory() as folder:
            done = run("--weapon", "arc_baton", "--shots", folder)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(os.listdir(folder), ["arc_baton_directions.png"])
        self.assertEqual(run("--lab", "--weapon", "arc_baton").returncode, 2)
        self.assertEqual(run("--lab", "--weapon", "rail_lance", "--frames", "3").returncode, 0)


if __name__ == "__main__":
    unittest.main()
