"""A dash attack must hit from the same place at every update rate."""
import unittest

import last_echo_game as lg
from tools import weapon_lab as lab
from tests.test_weapon_lab import LabCase

RATES = 30, 60, 120, 240


class Live(lab.LabGame):
    """The game's own sword in the lab's room."""

    contact = None

    def update_player(self, *args):
        lg.Game.update_player(self, *args)

    def apply_player_slash(self, ghost=None, contact=None):
        self.contact = self.contact or (round(self.player.x, 5), round(self.player.y, 5))
        health = [e.health for e in self.enemies]
        lg.Game.apply_player_slash(self, ghost, contact)
        for enemy, old in zip(self.enemies, health):
            enemy.hits += enemy.health < old


class DashContactTests(LabCase):
    def attack(self, game, direction, delay, rate, dash=True):
        """Dash at 0, attack delay/60 s later. Returns the place of first contact and the hits."""
        p = game.player
        dx, dy = lab.world_direction(*lab.SCREEN_DIRECTIONS[direction])
        for tick in range(rate):
            game.update_player(1/rate, (0, 0), tick == delay*rate//60, (p.x+4*dx, p.y+4*dy), dash and tick == 0)
        return getattr(game, "contact", None), tuple(e.hits for e in game.enemies)

    def test_same_contact_at_every_rate(self):
        for scene in ("line", "ring"):
            for direction in lab.SCREEN_DIRECTIONS:
                for delay in range(12):
                    runs = {self.attack(Live(scene), direction, delay, rate)
                            for rate in RATES if delay*rate % 60 == 0}
                    self.assertEqual(len(runs), 1, (scene, direction, delay, runs))
                    self.assertIsNotNone(next(iter(runs))[0])

    def test_draft_weapons_follow_the_same_rule(self):
        for weapon in lab.LAB_WEAPONS:
            for delay in range(12):
                runs = {self.attack(lab.LabGame("line", weapon), "right", delay, rate)[1]
                        for rate in RATES if delay*rate % 60 == 0}
                self.assertEqual(len(runs), 1, (weapon, delay, runs))

    def test_attack_speed_and_walking_are_unchanged(self):
        # Holding attack still swings every 350 ms, and the cut does not lose or add a step.
        game = Live("open")
        p, starts, old = game.player, [], 0
        for tick in range(120):
            game.update_player(1/60, (0, 0), True, (p.x+4, p.y))
            if p.attack_time > old:
                starts.append(tick)
            old = p.attack_time
        self.assertEqual({b-a for a, b in zip(starts, starts[1:])}, {21})
        game = Live("open")
        for _ in range(60):
            before = game.player.x, game.player.y
            game.update_player(1/60, (.3, 0), True, (game.player.x+4, game.player.y))
            moved = game.player.visual_motion
            lunge = .12 if game.player.attack_lunged else 0
            self.assertLessEqual(abs(game.player.x-before[0]-moved[0]), lunge+1e-9)

    def test_a_thousand_updates_a_second(self):
        # Here contact can open right at the end of an update. Nothing may run backwards then.
        for weapon in lab.LAB_WEAPONS:
            for rate in (1000, 997, 480):
                game = lab.LabGame("open", weapon)
                p = game.player
                clock = p.clock
                for tick in range(rate//5):
                    game.update_player(1/rate, (0, 0), tick == 0, (p.x+4, p.y), tick == 0)
                    self.assertGreater(p.clock, clock)
                    clock = p.clock
                    self.assertGreater(p.attack_time, 0)


if __name__ == "__main__":
    unittest.main()
