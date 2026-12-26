"""Release checks for the difficulty snapshot (C02 review). Rules only, no balance."""
import ast
import asyncio
import copy
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

import pygame

import last_echo_game as lg
from last_echo import rewards, steel_tactics
from last_echo.constants import (
    LATE_SPEED_CAP, STEEL_MIN_WINDUP, steel_attack_group, steel_elite_boss_wave,
    steel_miniboss_wave,
)
from last_echo.difficulty import CORE_PROTECTION_SECONDS, DIFFICULTIES
from last_echo.npc_states import ATTACK_PROFILES
from tests.test_difficulty import STEEL, SteelCase, make, open_shop
from tools import build_web, qa_runner

ROOT = Path(__file__).resolve().parents[1]
REPAIR = {4: 19, 10: 26, 20: 38}


def shown_repair(game, steel):
    """Text drawn on the Repair card by the real shop drawing code."""
    texts = []
    with patch.object(lg, "steel", steel), patch.object(lg, "screen", MagicMock()), \
            patch.object(lg, "pointer", lambda: (0, 0)), \
            patch.object(lg, "panel"), patch.object(lg, "button"), \
            patch.object(lg, "label", lambda text, x, y, *a: texts.append((str(text), x, y))):
        lg.draw_shop(game)
    card = lg.shop_buttons()[3]
    return next(t for t, x, y in texts if card.collidepoint(x, y) and "COINS" in t)


class RepairTests(SteelCase):
    def shop(self, wave, level="normal"):
        game = make(level, wave)
        open_shop(game)
        game.boss_reward = None
        game.player.health = 10
        return game

    def test_shown_price_is_charged(self):
        for wave, price in REPAIR.items():
            with self.subTest(wave=wave):
                game = self.shop(wave)
                game.rewards.coins = price
                self.assertEqual(shown_repair(game, MagicMock()), f"{price} COINS")
                lg.purchase(game, 3, Mock())
                self.assertEqual((game.rewards.coins, game.player.health), (0, 40))

    def test_one_coin_short_is_refused(self):
        for wave, price in REPAIR.items():
            game = self.shop(wave)
            game.rewards.coins = price-1
            self.assertIn("NEED 1", shown_repair(game, MagicMock()))
            lg.purchase(game, 3, Mock())
            self.assertEqual((game.rewards.coins, game.player.health, game.shop_repairs),
                             (price-1, 10, 0))
            self.assertEqual(game.denied[0], 3)

    def test_full_health_is_refused(self):
        game = self.shop(10)
        game.rewards.coins = 500
        game.player.health = game.player.max_health
        self.assertIn("FULL HP", shown_repair(game, MagicMock()))
        self.assertFalse(game.repair())
        self.assertEqual((game.rewards.coins, game.shop_repairs), (500, 0))
        game.player.health -= 1
        self.assertTrue(game.repair())
        self.assertEqual(game.player.health, game.player.max_health)

    def test_limit_is_per_visit(self):
        for key, limit in (("hard", 2), ("hardcore", 1)):
            game = self.shop(4, key)
            game.rewards.coins = 10**4
            game.player.max_health = 1000
            for _ in range(2):
                self.assertEqual([game.repair() for _ in range(3)],
                                 [i < limit for i in range(3)])
                game.leave_shop()
                game.shop_completed = False
                game.check_wave(1)
                self.assertEqual((game.state, game.repairs_left()), ("shop", limit))

    def test_legacy_costs_15(self):
        with patch.object(lg, "steel", None):
            for wave in REPAIR:
                game = self.shop(wave)
                game.rewards.coins = 15
                self.assertEqual(shown_repair(game, None), "15 COINS")
                lg.purchase(game, 3, Mock())
                self.assertEqual((game.rewards.coins, game.player.health), (0, 40))


class WaveTests(SteelCase):
    def test_boss_cadence_and_rewards(self):
        for wave in range(1, 51):
            game = make(wave=wave)
            bosses = [e for e in game.enemies if e.kind == "architect"]
            self.assertEqual(len(bosses), int(wave % 5 == 0), wave)
            self.assertEqual(any(e.miniboss for e in game.enemies), steel_miniboss_wave(wave))
            if bosses:
                self.assertEqual(bosses[0].elite, steel_elite_boss_wave(wave))
            open_shop(game)
            self.assertEqual(bool(game.boss_reward), wave % 5 == 0)

    def test_endless_runner_crosses_wave_15(self):
        game = qa_runner.check_progression(42, 1, target=16)
        self.assertEqual((game.wave, game.state), (16, "shop"))

    def test_boss_coins_and_upgrade_are_free(self):
        for wave in (5, 10, 20):
            game = make(wave=wave)
            open_shop(game)
            offered = dict(game.boss_reward)
            self.assertEqual(offered["coins"], game.shop_price(0))
            self.assertNotIn(offered["upgrade"], game.shop_options)
            game.rewards.coins = 0
            self.assertTrue(game.take_boss_reward(1))
            self.assertEqual(game.rewards.coins, 0)
            self.assertEqual(game.shop_purchases, 0)

    def test_one_reward_per_boss(self):
        for key in DIFFICULTIES:
            for index in range(3):
                game = make(key, 5)
                open_shop(game)
                count = 3 if DIFFICULTIES[key].max_cores else 2
                self.assertEqual(len(game.boss_reward), count)
                self.assertEqual(game.take_boss_reward(index), index < count)
                if index < count:
                    self.assertFalse(any(game.take_boss_reward(i) for i in range(3)))
                    game.rewards.coins = 10**4
                    self.assertTrue(game.reroll_shop())
                    self.assertIsNone(game.boss_reward)


class LevelRuleTests(SteelCase):
    def test_same_geometry_for_every_level(self):
        for seed in (1, 42, 777):
            for wave in (1, 8, 16):
                maps = set()
                for key in DIFFICULTIES:
                    game = lg.Game(seed, wave, level=key)
                    grid = game.grid
                    flags = tuple((x, y, f.kind) for y, row in enumerate(grid.flags)
                                  for x, f in enumerate(row) if f)
                    cells = tuple(grid.get(x, y) for y in range(grid.height)
                                  for x in range(grid.width))
                    maps.add((cells, flags, game.generator.spawn,
                              tuple((e.x, e.y, e.spawn_timer) for e in game.enemies)))
                self.assertEqual(len(maps), 1, (seed, wave))

    def test_damage_and_health(self):
        wanted = {"easy": .8, "normal": 1, "hard": 1.15, "hardcore": 1.2}
        self.assertEqual({k: v.enemy_damage for k, v in DIFFICULTIES.items()}, wanted)
        for kind in ATTACK_PROFILES:
            for wave in (3, 10, 20, 30, 50):
                base = make().make_enemy(0, 0, kind, kind == "architect", wave)
                for key, scale in wanted.items():
                    enemy = make(key).make_enemy(0, 0, kind, kind == "architect", wave)
                    self.assertEqual(enemy.max_health, base.max_health)
                    self.assertEqual(enemy.speed, base.speed)
                    self.assertAlmostEqual(enemy.damage, base.damage*scale)

    def test_warning_floor(self):
        for wave in range(6, 61):
            for kind in ATTACK_PROFILES:
                self.assertGreaterEqual(steel_tactics.attack_profile(kind, wave)[0], STEEL_MIN_WINDUP)
        self.assertEqual({k: v.warning_time for k, v in DIFFICULTIES.items()},
                         {"easy": 1.15, "normal": 1, "hard": 1, "hardcore": 1})

    def test_coordinated_attackers(self):
        wanted = {6: (1, 2, 3, 3), 9: (2, 3, 4, 4), 15: (4, 5, 6, 6), 50: (4, 5, 6, 6)}
        for wave, counts in wanted.items():
            self.assertEqual(tuple(max(1, steel_attack_group(wave)+v.attack_group)
                                   for v in DIFFICULTIES.values()), counts)

    def test_late_speed_cap(self):
        for wave in (16, 20, 30, 50, 60):
            for key in DIFFICULTIES:
                game = make(key)
                for kind in ATTACK_PROFILES:
                    for elite, miniboss in ((False, False), (True, False), (False, True)):
                        enemy = game.make_enemy(0, 0, kind, elite, wave, miniboss)
                        top = 1.4 if kind == "architect" else 1
                        self.assertLessEqual(enemy.speed*top, LATE_SPEED_CAP + 1e-9)

    def test_counter_pick_counts(self):
        self.assertEqual([v.counter_picks for v in DIFFICULTIES.values()], [1, 1, 2, 3])


class CoreRuleTests(SteelCase):
    def test_start_and_maximum(self):
        self.assertEqual([(v.start_cores, v.max_cores) for v in DIFFICULTIES.values()],
                         [(1, 2), (0, 1), (0, 1), (0, 0)])
        for key, level in DIFFICULTIES.items():
            game = make(key, 5)
            for _ in range(4):
                open_shop(game)
                game.offer_boss_reward()
                if game.boss_reward[0][0] == "core":
                    game.take_boss_reward(0)
            self.assertEqual(game.player.revive, level.max_cores)

    def test_full_core_card_still_offers_a_choice(self):
        game = make("normal", 5)
        game.player.revive = 1
        open_shop(game)
        self.assertEqual([game.can_take_boss_reward(i) for i in range(3)], [False, True, True])

    def test_protection_lasts_exactly_1_2_seconds(self):
        self.assertEqual(CORE_PROTECTION_SECONDS, 1.2)
        for fps in (20, 30, 60, 100, 144):
            game = make("easy")
            game.enemies.clear()
            p = game.player
            game.take_hit("brute", 500)
            frames = 0
            while p.revive_guard:
                before = p.health
                game.take_hit("brute", 500)
                self.assertEqual(p.health, before)
                game.update_player(1/fps, (0, 0), False, (p.x+1, p.y))
                frames += 1
            self.assertEqual(frames, math.ceil(1.2*fps - 1e-9))
            game.take_hit("brute", 500)
            self.assertEqual(game.state, "gameover")

    def test_two_lethal_hits_in_one_frame_use_one_core(self):
        game = make("easy")
        game.player.revive = 2
        game.player.max_health = 140
        p = game.player
        for i in (-1, 1):
            enemy = game.make_enemy(p.x+i*.4, p.y, "stalker")
            enemy.damage = 500
            enemy.attack_phase, enemy.phase_time, enemy.attack_count = "windup", 9, 0
            enemy.attack_facing = (-i, 0)
            enemy.target = enemy.origin = (p.x, p.y)
            game.enemies = [*(game.enemies if i > 0 else ()), enemy]
        game.update_enemies(1/60)
        self.assertEqual([e.attack_phase for e in game.enemies], ["attack", "attack"])
        self.assertEqual((p.revive, p.health, game.state), (1, 70, "playing"))

    def test_steel_never_grants_phoenix(self):
        for key in DIFFICULTIES:
            game = make(key, 5)
            open_shop(game)
            game.boss_reward = None
            game.rewards.coins = 10**6
            seen = set(game.shop_options)
            for _ in range(80):
                self.assertTrue(game.reroll_shop())
                seen |= set(game.shop_options)
            self.assertNotIn("Phoenix", seen)
            self.assertGreater(len(seen), 14)


class ScoreTests(unittest.TestCase):
    def test_old_and_new_records_load(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"profile.json"
            path.write_text(json.dumps({"scores": [
                120, [90, 42], {"score": 70, "seed": 3}, {"name": "A", "score": 50},
                {"name": "B", "score": 40, "level": "hard"}]}))
            with patch.object(rewards, "SAVE", path):
                scores = rewards.profile()["scores"]
        self.assertEqual([e["score"] for e in scores], [120, 90, 70, 50, 40])
        self.assertEqual([e.get("level") for e in scores], [None]*4+["hard"])
        game = SimpleNamespace(wave=1, score=0, breakdown={}, board=scores,
                               rewards=SimpleNamespace(coins=0),
                               level=DIFFICULTIES["normal"])
        rows = []
        with patch.object(lg, "steel", MagicMock()), patch.object(lg, "screen", MagicMock()), \
                patch.object(lg, "text_image", lambda f, text, c: rows.append(text) or MagicMock()), \
                patch.object(lg, "label"):
            lg.draw_menu("gameover", game)
        self.assertTrue(any(r.startswith(" 5. B") and r.endswith(" H") for r in rows))
        self.assertTrue(any(r.startswith(" 1. ---") and r.endswith("120") for r in rows))


class MainLoopLevelTests(unittest.TestCase):
    """Drive the real Steel loop with events and a temporary profile."""
    NAMES = ("steel", "window", "screen", "clock", "title_font", "font", "small_font",
             "big_font", "background")

    def play(self, script, argv=(), stored=None):
        """script(games) yields one list of events per frame."""
        games = []
        for name in self.NAMES:
            self.addCleanup(setattr, lg, name, getattr(lg, name, None))
        load = lg.load_game_with_intro

        async def record(*args, **kwargs):
            games.append(await load(*args, **kwargs))
            return games[-1]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"profile.json"
            if stored:
                path.write_text(json.dumps(stored))
            with patch.dict(os.environ, {"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy",
                                         "LAST_ECHO_ART": "steel"}), \
                    patch.object(rewards, "SAVE", path), \
                    patch.object(sys, "argv", ["last_echo_game.py", "--seed", "42", *argv]), \
                    patch.object(lg, "load_game_with_intro", record), \
                    patch.object(pygame.event, "get", side_effect=script(games)):
                asyncio.run(lg.main())
                saved = rewards.profile()
        return games, saved

    @staticmethod
    def key(code):
        return [pygame.event.Event(pygame.KEYDOWN, key=code, unicode="")]

    @staticmethod
    def click(x, y):
        return [pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(2*x, 2*y))]

    QUIT = [pygame.event.Event(pygame.QUIT)]

    def test_mouse_keyboard_retry_and_title_return(self):
        with patch.object(lg, "steel", STEEL):
            level = next(r for r, n in lg.menu_buttons("title") if n == "LEVEL")
            play = next(r for r, n in lg.menu_buttons("title") if n == "PLAY")
            retry, title = (r for r, _ in lg.menu_buttons("gameover"))

        def script(games):
            yield self.click(level.centerx, level.centery)    # normal to hard
            yield self.click(level.left+5, level.centery)     # back to normal
            yield self.key(pygame.K_RIGHT)
            yield self.key(pygame.K_RIGHT)                    # hardcore
            yield self.click(*play.center)
            yield []
            games[-1].take_hit("brute", 10**4)
            yield []
            yield self.click(*retry.center)
            yield []
            games[-1].take_hit("brute", 10**4)
            yield []
            yield self.click(*title.center)
            yield self.key(pygame.K_LEFT)                     # hardcore to hard
            yield self.key(pygame.K_LEFT)                     # normal
            yield self.key(pygame.K_LEFT)                     # easy
            yield self.key(pygame.K_RETURN)
            yield []
            yield self.QUIT
        games, saved = self.play(script)
        self.assertEqual([g.level.key for g in games],
                         ["normal", "hardcore", "hardcore", "easy"])
        self.assertEqual(games[1].seed, games[2].seed)
        self.assertEqual(games[3].player.revive, 1)
        self.assertEqual(saved["level"], "easy")
        self.assertEqual([e["level"] for e in saved["scores"]], ["hardcore", "hardcore"])

    def test_cli_and_saved_level(self):
        def script(games):
            yield []
            yield self.QUIT
        for argv, stored, wanted in (
                (["--wave", "3", "--level", "hard"], None, "hard"),
                (["--wave", "3"], {"scores": [], "level": "easy"}, "easy"),
                (["--wave", "3", "--level", "hardcore"], {"scores": [], "level": "easy"}, "hardcore"),
                (["--wave", "3"], {"scores": [], "level": "broken"}, "normal")):
            games, saved = self.play(script, argv, stored)
            self.assertEqual(games[0].level.key, wanted)
            # The command line applies to this start only.
            self.assertEqual(saved.get("level"), (stored or {}).get("level"))


class WebStageTests(unittest.TestCase):
    def test_every_runtime_import_is_staged(self):
        """A missing module only fails in the browser, after a green build."""
        todo, seen = ["main.py"], set()
        while todo:
            name = todo.pop()
            if name in seen:
                continue
            seen.add(name)
            for node in ast.walk(ast.parse((ROOT/name).read_text(encoding="utf8"))):
                found = []
                if isinstance(node, ast.Import):
                    found = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    base = ("last_echo." if node.level else "")+(node.module or "")
                    base = base.rstrip(".")
                    found = [base, *(f"{base}.{a.name}" for a in node.names)]
                for module in found:
                    path = module.replace(".", "/")
                    todo += [p for p in (path+".py", path+"/__init__.py") if (ROOT/p).is_file()]
        self.assertIn("last_echo/difficulty.py", seen)
        self.assertEqual(seen-set(build_web.MODULES), set())


if __name__ == "__main__":
    unittest.main()
