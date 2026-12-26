import unittest
from types import SimpleNamespace

from last_echo import steel_tactics
from last_echo.constants import STEEL_BOSS_KINDS, STEEL_BOSS_MIN_WINDUP
from last_echo.npc_states import ATTACK_PROFILES, attack_outline, update_attack_state


class BossWarningTests(unittest.TestCase):
    def test_all_boss_and_miniboss_warnings_are_at_least_0_6s_over_waves_1_60(self):
        for wave in range(1, 61):
            for kind in STEEL_BOSS_KINDS:
                base = ATTACK_PROFILES[kind][0]
                steel = steel_tactics.attack_profile(kind, wave)[0]
                self.assertGreaterEqual(base, STEEL_BOSS_MIN_WINDUP,
                                        (wave, kind, "legacy"))
                self.assertGreaterEqual(steel, STEEL_BOSS_MIN_WINDUP,
                                        (wave, kind, "steel"))
                self.assertGreater(len(attack_outline(kind, (1.0, 0.0))), 2,
                                   (wave, kind))
            for pattern in (1, 2, 3):
                profile = steel_tactics.attack_profile("architect", wave)
                enemy = SimpleNamespace(kind="architect", attack_phase="ready",
                                        phase_time=0.0, attack_count=0,
                                        pattern=pattern)
                self.assertFalse(update_attack_state(enemy, 2.1, 0.0, True, profile))
                self.assertFalse(update_attack_state(
                    enemy, 2.1, profile[0] - 0.01, True, profile))
                self.assertEqual(enemy.attack_phase, "windup",
                                 (wave, pattern))
                self.assertTrue(update_attack_state(enemy, 2.1, 0.02, True, profile))
                self.assertEqual(enemy.attack_phase, "attack",
                                 (wave, pattern))
                self.assertGreater(len(attack_outline("architect", (1.0, 0.0), pattern)), 2)


if __name__ == "__main__":
    unittest.main()
