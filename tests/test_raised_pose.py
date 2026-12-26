"""The raised-pose adapter, checked with placeholder art. It says nothing about real poses."""
import copy
import random
import unittest
from unittest.mock import patch

import pygame

import last_echo_game as lg
from tests.test_review_package import ACTOR, HEAVY, PackageCase, heavy, write
from tests.test_weapon_lab import LabCase
from tools import art_preview, weapon_lab as lab

BODY = [heavy("player/service_unit_stackbreaker_"+a, "player/service_unit_finisher", 1)
        for a in ("cut_1", "cut_2", "dash_strike")]
RAISED = heavy("weapons/stackbreaker_raised", "weapons/capacitor_blade")


def state(game):
    """Everything the rules use, without the few fields that only drawing reads."""
    p = game.player
    return (p.x, p.y, p.health, p.aim_x, p.aim_y, p.attack_direction, p.attack_time, p.attack_elapsed,
            p.attack_cooldown, p.combo_step, p.combo_timer, p.buffer, p.dash_time, p.dash_cooldown, p.swing,
            game.score, game.state, tuple((e.x, e.y, e.health, e.hit_flash) for e in game.enemies))


class RaisedPoseTests(LabCase, PackageCase):
    def kit(self, *sheets, actor=False):
        write(self.folder, list(sheets))
        closet = art_preview.Wardrobe([self.folder], self.scratch/"kit")
        self.assertEqual([i.problems for i in closet.review.items.values() if i.problems], [])
        return closet.wear("stackbreaker", actor)

    def sheets(self, kit, until, **options):
        """Names of the held weapon sheets drawn at this moment of a swing."""
        seen, original = [], kit.blit

        def blit(dst, key, *args, **more):
            seen.append(key)
            return original(dst, key, *args, **more)
        with patch.object(lg, "steel", kit), patch.object(kit, "blit", blit):
            lab.lab_frame("open", "stackbreaker", "right", until=until, clean=True, **options)
        return [k for k in seen if k in lab.HELD_SHEETS[1:]], pygame.image.tobytes(lg.screen, "RGB")

    def test_windup_only(self):
        kit, _ = self.kit(*HEAVY[:3], *BODY, RAISED)
        self.assertEqual(kit.raised_actions, ("cut_1", "cut_2", "dash_strike"))
        spec = lab.weapons.WEAPONS["stackbreaker"]
        for until, wanted in ((.05, "raised"), (.35, "raised"), ((spec.active_start+spec.active_end)/2, "energized"),
                              (.9, "capacitor_blade")):
            self.assertEqual(self.sheets(kit, until)[0], ["weapons/"+wanted], until)
        self.assertEqual(self.sheets(kit, .2, dash=True)[0], ["weapons/raised"])

    def test_fallback_is_the_ready_weapon(self):
        plain, _ = self.kit(*HEAVY[:3])
        expected = self.sheets(plain, .2)
        kit, notes = self.kit(*HEAVY[:3], RAISED)       # No body sheet, so no raised weapon.
        self.assertEqual((kit.raised_actions, self.sheets(kit, .2)), ((), expected))
        self.assertIn("raised weapon not used for cut_1, cut_2, dash_strike", " ".join(notes))
        kit, notes = self.kit(*HEAVY[:3], RAISED, BODY[1])
        self.assertEqual((kit.raised_actions, self.sheets(kit, .2)), (("cut_2",), expected))
        self.assertIn("not used for cut_1, dash_strike", " ".join(notes))
        # Relay Tech never borrows the Service Unit's raised body.
        kit, notes = self.kit(*HEAVY[:3], RAISED, *BODY, *ACTOR, actor=True)
        self.assertEqual(kit.raised_actions, ())
        self.assertIn("relay_tech has no own body sheet", " ".join(notes))
        self.assertFalse(getattr(lg.steel, "raised_actions", ()))
        # Broken art is refused before it reaches the adapter.
        write(self.folder, [*HEAVY[:3], *BODY, RAISED], edit=lambda es: es[-1].update(cell=[70, 72]))
        kit, _ = art_preview.Wardrobe([self.folder], self.scratch/"bad").wear("stackbreaker")
        self.assertEqual((kit.raised_actions, "weapons/raised" in kit.entries), ((), False))

    def test_drawing_never_changes_the_rules(self):
        kit, _ = self.kit(*HEAVY[:3], *BODY, RAISED)
        for weapon in lab.LAB_WEAPONS:
            runs = []
            for draws, art in ((0, lg.steel), (1, lg.steel), (1, kit), (3, kit)):
                random.seed(7)
                states = []
                with patch.object(lg, "steel", art):
                    game = lab.WeaponGame(42, 3, weapon=weapon)
                    p, render = game.player, lg.RenderMap(game.generator, 42)
                    p.max_health = p.health = 10**5
                    for tick in range(240):
                        aim = p.x+(1 if tick % 80 < 40 else -1), p.y+(tick % 50)/25-1
                        game.update(1/60, (.4, 0) if tick % 90 < 20 else (0, 0), tick % 70 < 50, aim, tick % 100 == 60)
                        before, luck = copy.copy(vars(p)), random.getstate()
                        for _ in range(draws):
                            lab.draw_lab(game, render, lab.lab_camera(game), 1/60, clean=True)
                        self.assertEqual(state(game)[3:9], (before["aim_x"], before["aim_y"], before["attack_direction"],
                                                            before["attack_time"], before["attack_elapsed"],
                                                            before["attack_cooldown"]))
                        self.assertEqual(random.getstate(), luck)
                        states.append(state(game))
                runs.append(states)
            self.assertTrue(any(s[6] for s in runs[0]), "The script never attacked")
            for run in runs[1:]:
                self.assertEqual(run, runs[0], weapon)


if __name__ == "__main__":
    unittest.main()
