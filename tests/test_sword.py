"""Sword melee tests. Pure logic: runs headless like the rest of the suite."""
import unittest

import last_echo_game as lg
import last_echo.character_sprites as cs


def open_direction(game):
    """Return a (dx, dy) step to a walkable cell next to the spawn room."""
    px, py = round(game.player.x), round(game.player.y)
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        if game.grid.is_walkable(px + dx, py + dy):
            return dx, dy
    raise AssertionError("no open cell next to the spawn room")


class SwordTests(unittest.TestCase):
    def test_swing_hits_enemy_in_front(self):
        game = lg.Game(42)
        dx, dy = open_direction(game)
        game.enemies = [lg.Enemy(round(game.player.x) + dx, round(game.player.y) + dy, 1)]
        enemy = game.enemies[0]
        game.update(1 / 60, (0, 0), True, (game.player.x + dx * 3, game.player.y + dy * 3))
        self.assertLess(enemy.health, enemy.max_health)

    def test_swing_ignores_enemy_behind(self):
        game = lg.Game(42)
        dx, dy = open_direction(game)
        px, py = round(game.player.x), round(game.player.y)
        if not game.grid.is_walkable(px - dx, py - dy):
            self.skipTest("no cell behind the player")
        game.enemies = [lg.Enemy(px - dx, py - dy, 1)]
        enemy = game.enemies[0]
        game.update(1 / 60, (0, 0), True, (game.player.x + dx * 3, game.player.y + dy * 3))
        self.assertEqual(enemy.health, enemy.max_health)

    def test_swing_cooldown_prevents_double_hits(self):
        game = lg.Game(42)
        dx, dy = open_direction(game)
        game.enemies = [lg.Enemy(round(game.player.x) + dx, round(game.player.y) + dy, 1)]
        enemy = game.enemies[0]
        game.update(1 / 60, (0, 0), True, (game.player.x + dx * 3, game.player.y + dy * 3))
        health = enemy.health
        game.update(1 / 60, (0, 0), True, (game.player.x + dx * 3, game.player.y + dy * 3))
        self.assertEqual(enemy.health, health)

    def test_attack_animation_state(self):
        game = lg.Game(42)
        dx, dy = open_direction(game)
        game.update(1 / 60, (0, 0), True, (game.player.x + dx * 3, game.player.y + dy * 3))
        self.assertGreater(game.player.attack_timer, 0.0)

    def test_attack_sheets_registered(self):
        for pose in ("attack", "alternate"):
            path, width = cs.SHEETS["hunter"][pose]
            self.assertTrue((cs.ROOT / path).is_file(), path)


if __name__ == "__main__":
    unittest.main()
