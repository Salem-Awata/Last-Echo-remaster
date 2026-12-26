import unittest
from unittest.mock import patch

import last_echo_game as lg
from last_echo import steel_tactics
from last_echo.assets_config import ACTORS, ROSTERS
from last_echo.constants import (
    STEEL_CHARGER_KINDS, STEEL_CHARGER_MIN_WINDUP,
    STEEL_KIND_COLORS, STEEL_MONSTER_ROLES, STEEL_ROLE_KINDS,
    STEEL_SUPPORT_BUFF_DAMAGE, STEEL_SUPPORT_BUFF_DURATION,
    STEEL_SUPPORT_BUFF_SPEED, steel_warning_color,
)
from last_echo.constants import ENEMY_SPEED_SCALE
from last_echo.enemy_visuals import enemy_kind
from last_echo.mapgen import MapGrid, ROOM
from last_echo.steel_art import ENEMY_KITS
from last_echo.npc_states import (
    ATTACK_PROFILES, ATTACK_SHAPES, attack_outline, update_attack_state,
)


def arena(wave=1):
    game = lg.Game(42, wave)
    game.grid = MapGrid(20, 20, ROOM)
    game.player.x, game.player.y = 10.0, 10.0
    game.enemies = []
    return game


def make(game, kind, x, y):
    enemy = lg.Enemy(x, y, game.wave)
    enemy.kind = enemy.skin = kind
    enemy.radius = ACTORS[kind][2]
    enemy.attack_phase = "ready"
    enemy.phase_time = 0.0
    enemy.attack_count = 0
    return enemy


class SteelMonsterRoleTests(unittest.TestCase):
    def test_five_roles_have_distinct_stats_attack_silhouette_color_and_warning(self):
        roles = ("swarm", "tank", "ranged", "charger", "support")
        seen = {key: set() for key in ("speed", "attack", "silhouette", "color", "warning")}
        rosters = set().union(*ROSTERS.values())
        for role in roles:
            kind = STEEL_ROLE_KINDS[role]
            with self.subTest(role=role, kind=kind):
                self.assertEqual(STEEL_MONSTER_ROLES[kind], role)
                self.assertIn(kind, rosters)
                seen["speed"].add(round(ENEMY_SPEED_SCALE[kind], 4))
                seen["attack"].add(ATTACK_PROFILES[kind] + ATTACK_SHAPES[kind])
                seen["silhouette"].add((ACTORS[kind][1], ACTORS[kind][2], ENEMY_KITS[kind]))
                seen["color"].add(STEEL_KIND_COLORS[kind])
                seen["warning"].add(steel_warning_color(kind))
        for key, values in seen.items():
            self.assertEqual(len(values), len(roles), key)
        self.assertEqual(steel_warning_color("ram", elite=True), (184, 120, 255))
        self.assertEqual(len(set(STEEL_KIND_COLORS.values())), len(STEEL_KIND_COLORS))

    def test_legacy_rollout_still_introduces_kinds_one_at_a_time(self):
        self.assertEqual({enemy_kind(1, i) for i in range(4)}, {"stalker"})
        self.assertEqual({enemy_kind(4, i) for i in range(8)}, {"stalker", "brute"})
        self.assertEqual({enemy_kind(7, i) for i in range(12)},
                         {"stalker", "brute", "ranger"})
        self.assertIn("ravager", {enemy_kind(15, i) for i in range(30)})
        self.assertEqual(enemy_kind(5, 0), "architect")

    def test_charger_dash_has_telegraphed_warning_of_at_least_0_6s(self):
        for kind in STEEL_CHARGER_KINDS:
            for wave in (6, 12, 20, 30):
                with self.subTest(kind=kind, wave=wave):
                    profile = steel_tactics.attack_profile(kind, wave)
                    self.assertGreaterEqual(profile[0], STEEL_CHARGER_MIN_WINDUP)
                    self.assertEqual(profile[1], ATTACK_PROFILES[kind][1])
                    self.assertEqual(profile[3], ATTACK_PROFILES[kind][3])
        self.assertEqual(ATTACK_SHAPES["ram"][0], "line")
        self.assertEqual(len(attack_outline("ram", (1.0, 0.0))), 4)
        self.assertEqual(ATTACK_SHAPES["borer"][0], "circle")
        ram = make(arena(), "ram", 5, 10)
        self.assertFalse(update_attack_state(ram, 3.0, 0.0, True))
        self.assertFalse(update_attack_state(ram, 3.0, 0.60, True))
        self.assertEqual(ram.attack_phase, "windup")
        self.assertTrue(update_attack_state(ram, 3.0, 0.29, True))
        self.assertEqual(ram.attack_phase, "attack")

    def test_support_heals_and_buffs_allies_only_under_steel(self):
        for enabled in (True, False):
            with self.subTest(steel=enabled), patch.object(lg, "steel", object() if enabled else None):
                game = arena()
                source = make(game, "ravager", 10, 10)
                source.aura = 0.001
                ally = make(game, "stalker", 11, 10)
                ally.health -= 8
                far = make(game, "stalker", 16, 10)
                far.health -= 8
                game.enemies = [source, ally, far]
                game.update_enemies(0.01)
                self.assertEqual(ally.health, ally.max_health - 3)
                self.assertEqual(far.health, far.max_health - 8)
                self.assertEqual(hasattr(ally, "support_buff"), enabled)
                if enabled:
                    self.assertGreater(ally.support_buff, game.player.clock)
                    self.assertLessEqual(
                        ally.support_buff - game.player.clock,
                        STEEL_SUPPORT_BUFF_DURATION + 1e-6)

    def test_support_buff_increases_ally_movement_and_damage(self):
        with patch.object(lg, "steel", object()):
            game = arena()
            runner = make(game, "stalker", 5, 10)
            game.enemies = [runner]
            game.update_enemies(0.1)
            plain = runner.x - 5.0
            runner.x, runner.y = 5.0, 10.0
            runner.support_buff = game.player.clock + 1.0
            game.update_enemies(0.1)
            boosted = runner.x - 5.0
            self.assertAlmostEqual(boosted, plain * STEEL_SUPPORT_BUFF_SPEED, places=4)

            attacker = make(game, "stalker", 9, 10)
            attacker.attack_phase, attacker.phase_time, attacker.attack_count = "windup", 0.31, 0
            attacker.attack_facing = (1.0, 0.0)
            attacker.support_buff = game.player.clock + 1.0
            game.player.x, game.player.y = 9.5, 10.0
            game.enemies = [attacker]
            hits = []
            game.take_hit = lambda source, damage: hits.append((source, damage))
            game.update_enemies(0.02)
            self.assertEqual(hits, [("stalker", attacker.damage * STEEL_SUPPORT_BUFF_DAMAGE)])

    def test_courier_stays_non_contact_and_excluded_from_coordination(self):
        with patch.object(lg, "steel", object()):
            game = arena()
            courier = make(game, "courier", 10, 10)
            courier.attack_phase, courier.phase_time = "windup", 0.35
            courier.escape = 1.0
            game.enemies = [courier]
            hits = []
            game.take_hit = lambda source, damage: hits.append(source)
            game.update_enemies(0.02)
            self.assertEqual(hits, [])
            self.assertIn(courier, game.enemies)
            self.assertNotIn(courier, steel_tactics.select_attackers(
                game.enemies, game.player, game.grid, 10))
            self.assertIsNone(steel_tactics.coordinate(
                courier, game.player, game.grid, set(), {}, 1.4))
            courier.escape = 0.001
            game.update_enemies(0.02)
            self.assertNotIn(courier, game.enemies)


if __name__ == "__main__":
    unittest.main()
