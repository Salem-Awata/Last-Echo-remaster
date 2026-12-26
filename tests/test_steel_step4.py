import unittest
from types import SimpleNamespace
from unittest.mock import patch

import last_echo_game as lg
from last_echo.constants import (
    ENEMY_DAMAGE_SCALE, ENEMY_HEALTH_SCALE, LATE_SPEED_CAP, STEEL_ELITE_BOSS_ADDS,
    STEEL_ELITE_BOSS_DAMAGE, STEEL_ELITE_BOSS_HEALTH,
    STEEL_MINIBOSS_CADENCE, STEEL_MINIBOSS_DAMAGE, STEEL_MINIBOSS_HEALTH,
    STEEL_MINIBOSS_KINDS, STEEL_MINIBOSS_SPEED, STEEL_MINIBOSS_START,
    STEEL_PLATED_HEALTH, STEEL_VETERAN_DAMAGE, STEEL_VETERAN_HEALTH,
    STEEL_VICIOUS_DAMAGE, architect_health_scale, steel_elite_boss_wave,
    steel_miniboss_kind, steel_miniboss_wave, steel_modifier_multipliers,
    steel_wave_modifier, wave_scaling,
)


def steel_on():
    return patch.object(lg, "steel", object())


class SteelStep4Tests(unittest.TestCase):
    def test_step4_cadence_helpers(self):
        self.assertEqual([w for w in range(1, 35) if steel_miniboss_wave(w)],
                         list(range(STEEL_MINIBOSS_START, 35, STEEL_MINIBOSS_CADENCE)))
        self.assertFalse(any(steel_miniboss_wave(w) for w in (4, 5, 6, 10, 15, 20)))
        self.assertEqual(steel_miniboss_kind(3), STEEL_MINIBOSS_KINDS[0])
        self.assertEqual(steel_miniboss_kind(8), STEEL_MINIBOSS_KINDS[1])
        self.assertEqual(steel_miniboss_kind(23), STEEL_MINIBOSS_KINDS[4])
        self.assertEqual(steel_miniboss_kind(28), STEEL_MINIBOSS_KINDS[0])
        self.assertEqual([w for w in range(1, 55) if steel_wave_modifier(w)],
                         [10, 20, 30, 40, 50])
        self.assertEqual([steel_wave_modifier(w) for w in (10, 20, 30, 40, 50)],
                         ["plated", "vicious", "veteran", "plated", "vicious"])
        self.assertEqual(steel_wave_modifier(9), None)
        self.assertEqual(steel_modifier_multipliers("plated"),
                         (STEEL_PLATED_HEALTH, 1.0))
        self.assertEqual(steel_modifier_multipliers("vicious"),
                         (1.0, STEEL_VICIOUS_DAMAGE))
        self.assertEqual(steel_modifier_multipliers("veteran"),
                         (STEEL_VETERAN_HEALTH, STEEL_VETERAN_DAMAGE))
        self.assertEqual([w for w in range(1, 65) if steel_elite_boss_wave(w)],
                         [20, 40, 60])

    def test_miniboss_spawns_between_boss_waves(self):
        with steel_on():
            for wave in range(STEEL_MINIBOSS_START, 34, STEEL_MINIBOSS_CADENCE):
                with self.subTest(wave=wave):
                    game = lg.Game(42, wave=wave)
                    minis = [e for e in game.enemies if e.miniboss]
                    self.assertEqual(len(minis), 1)
                    mini = minis[0]
                    kind = steel_miniboss_kind(wave)
                    self.assertEqual(mini.kind, kind)
                    self.assertFalse(mini.elite)
                    with patch.object(lg, "steel", None):
                        base = game.make_enemy(0, 0, kind, False, wave=wave)
                    self.assertAlmostEqual(mini.max_health,
                                           base.max_health * STEEL_MINIBOSS_HEALTH)
                    self.assertAlmostEqual(mini.damage,
                                           base.damage * STEEL_MINIBOSS_DAMAGE)
                    speed = base.speed * STEEL_MINIBOSS_SPEED
                    if wave >= 16:
                        speed = min(LATE_SPEED_CAP, speed)
                    self.assertAlmostEqual(mini.speed, speed)

    def test_modifier_spawns_every_tenth_wave(self):
        cases = (
            (10, "plated", STEEL_PLATED_HEALTH, 1.0),
            (20, "vicious", 1.0, STEEL_VICIOUS_DAMAGE),
            (30, "veteran", STEEL_VETERAN_HEALTH, STEEL_VETERAN_DAMAGE),
        )
        with steel_on():
            for wave, name, hp_scale, damage_scale in cases:
                game = lg.Game(42, wave=wave)
                self.assertEqual(game.wave_modifier, name)
                for enemy in game.enemies:
                    if wave == 20 and enemy.kind == "architect":
                        hp_scale_here = STEEL_ELITE_BOSS_HEALTH
                        damage_scale_here = (STEEL_ELITE_BOSS_DAMAGE
                                             * STEEL_VICIOUS_DAMAGE)
                    else:
                        hp_scale_here, damage_scale_here = hp_scale, damage_scale
                    with patch.object(lg, "steel", None):
                        base = game.make_enemy(0, 0, enemy.kind, enemy.elite, wave=wave)
                    with self.subTest(wave=wave, kind=enemy.kind, elite=enemy.elite):
                        self.assertAlmostEqual(enemy.max_health,
                                               base.max_health * hp_scale_here)
                        self.assertAlmostEqual(enemy.damage,
                                               base.damage * damage_scale_here)

    def test_elite_boss_every_twentieth_wave(self):
        with steel_on():
            for wave in (5, 10, 15):
                game = lg.Game(42, wave=wave)
                boss = next(e for e in game.enemies if e.kind == "architect")
                self.assertFalse(boss.elite)
            for wave in (20, 40):
                with self.subTest(wave=wave):
                    game = lg.Game(42, wave=wave)
                    boss = next(e for e in game.enemies if e.kind == "architect")
                    self.assertTrue(boss.elite)
                    stats = wave_scaling(wave)
                    hp_mult, damage_mult = steel_modifier_multipliers(
                        steel_wave_modifier(wave))
                    self.assertAlmostEqual(
                        boss.max_health,
                        stats["health"] * ENEMY_HEALTH_SCALE.get("architect", 1.0)
                        * architect_health_scale(wave)
                        * STEEL_ELITE_BOSS_HEALTH * hp_mult)
                    self.assertAlmostEqual(
                        boss.damage,
                        stats["damage"] * ENEMY_DAMAGE_SCALE.get("architect", 1.0)
                        * STEEL_ELITE_BOSS_DAMAGE * damage_mult)

    def test_elite_boss_phase_summons_extra_adds(self):
        art = SimpleNamespace(shifts={})
        with steel_on():
            game = lg.Game(42, wave=20)
        boss = next(e for e in game.enemies if e.kind == "architect")
        game.enemies = [boss]
        boss.health = boss.max_health // 4
        with patch.object(lg, "steel", art), \
             patch.object(game, "summon_adds", wraps=game.summon_adds) as summon:
            game.update_enemies(.001)
        summon.assert_called_once_with(boss, STEEL_ELITE_BOSS_ADDS)

    def test_step4_is_gated_by_steel(self):
        with patch.object(lg, "steel", None):
            for wave in (3, 8, 10, 20):
                game = lg.Game(42, wave=wave)
                self.assertFalse(any(e.miniboss for e in game.enemies))
                self.assertIsNone(game.wave_modifier)
            boss = next(e for e in lg.Game(42, wave=20).enemies
                        if e.kind == "architect")
            self.assertFalse(boss.elite)
            stats = wave_scaling(20)
            self.assertAlmostEqual(
                boss.max_health,
                stats["health"] * architect_health_scale(20))
            self.assertAlmostEqual(
                boss.damage,
                stats["damage"] * ENEMY_DAMAGE_SCALE.get("architect", 1.0))


if __name__ == "__main__":
    unittest.main()
