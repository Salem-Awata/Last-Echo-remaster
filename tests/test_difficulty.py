import copy
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import last_echo_game as lg
from last_echo import miniboss_attacks, steel_tactics
from last_echo.difficulty import (
    CORE_PROTECTION_SECONDS, DIFFICULTIES, cycle, difficulty,
)
from last_echo.echo_mind import Profile
from last_echo.rewards import PERKS, WEIGHTS, boss_upgrade, shop_choices

STEEL = lg.steel or SimpleNamespace(shifts={}, blocks={}, split_attacks={})
GENERATORS = {}


def make(level="normal", wave=1, seed=42):
    if (seed, wave) not in GENERATORS:
        generator = lg.MapGenerator(lg.make_generator_config(wave))
        generator.generate(seed)
        GENERATORS[seed, wave] = generator
    return lg.Game(seed, wave, generator=copy.deepcopy(GENERATORS[seed, wave]), level=level)


def open_shop(game):
    game.enemies.clear()
    game.boss_fall = 0
    game.check_wave(1/60)
    game.check_wave(4)


class SteelCase(unittest.TestCase):
    def setUp(self):
        patcher = patch.object(lg, "steel", STEEL)
        patcher.start()
        self.addCleanup(patcher.stop)


class LevelTests(SteelCase):
    def test_lookup_and_cycle(self):
        for bad in (None, "", "nightmare", 3, ["hard"]):
            self.assertEqual(difficulty(bad).key, "normal")
        self.assertEqual([cycle(k) for k in DIFFICULTIES],
                         ["normal", "hard", "hardcore", "easy"])
        self.assertEqual(cycle("easy", -1), "hardcore")
        self.assertEqual(lg.parse_level(["--wave", "4", "--level", "HARD"]), "hard")
        self.assertIsNone(lg.parse_level(["--level", "nightmare"]))

    def test_normal_changes_nothing(self):
        level = DIFFICULTIES["normal"]
        self.assertEqual((level.enemy_damage, level.enemy_health, level.warning_time,
                          level.attack_group, level.counter_picks, level.start_cores,
                          level.repairs_per_shop), (1, 1, 1, 0, 1, 0, None))

    def test_warnings_are_never_shortened(self):
        for level in DIFFICULTIES.values():
            self.assertGreaterEqual(level.warning_time, 1)

    def test_enemy_stats(self):
        base = make().make_enemy(1, 1, "brute", wave=7)
        for key, level in DIFFICULTIES.items():
            enemy = make(key).make_enemy(1, 1, "brute", wave=7)
            self.assertAlmostEqual(enemy.damage, base.damage*level.enemy_damage)
            self.assertAlmostEqual(enemy.max_health, base.max_health*level.enemy_health)
            self.assertEqual(enemy.health, enemy.max_health)
            self.assertEqual(enemy.speed, base.speed)

    def test_same_seed_gives_same_sector(self):
        spawns = {key: [(e.x, e.y) for e in make(key, 7).enemies] for key in DIFFICULTIES}
        self.assertEqual(len({tuple(v) for v in spawns.values()}), 1)

    def test_warning_time_reaches_every_attack(self):
        for key, scale in (("normal", 1), ("easy", 1.15)):
            for wave, kind in ((1, "stalker"), (7, "brute"), (17, "ranger")):
                game = make(key, wave)
                p = game.player
                enemy = game.make_enemy(p.x+.5, p.y, kind)
                game.enemies = [enemy]
                base = (steel_tactics.attack_profile(kind, wave)
                        if wave >= 6 else lg.ATTACK_PROFILES[kind])[0]
                p.health = p.max_health = 10**6
                frames = 0
                for _ in range(400):
                    p.x, p.y = enemy.x+.5, enemy.y
                    game.update_enemies(.01)
                    phase = getattr(enemy, "attack_phase", "ready")
                    frames += phase == "windup"
                    if phase == "attack":
                        break
                self.assertAlmostEqual(frames*.01, base*scale, delta=.03, msg=(key, kind))
        normal, easy = (SimpleNamespace(kind="brute", miniboss=True, x=0, y=0) for _ in range(2))
        player = SimpleNamespace(x=1, y=0)
        miniboss_attacks.start(normal, player, None, 8, 0)
        miniboss_attacks.start(easy, player, None, 8, 0, 1.15)
        self.assertAlmostEqual(easy.special_windup, normal.special_windup*1.15)

    def test_attack_group(self):
        game = make(wave=7)
        p = game.player
        enemies = []
        for i in range(8):
            enemy = game.make_enemy(p.x+.3, p.y+.01*i, "stalker")
            enemies.append(enemy)
        sizes = [len(steel_tactics.select_attackers(enemies, p, game.grid, 7, extra))
                 for extra in (-1, 0, 1, -9)]
        self.assertEqual(sizes, [1, 2, 3, 1])

    def test_counter_picks(self):
        profile = Profile(seconds=10, dodges=9)
        wanted = {"easy": 1, "normal": 1, "hard": 2, "hardcore": 3}
        pool = ("sentinel", "drone", "brute", "stalker")
        self.assertEqual(profile.preferences(pool), ["sentinel", "drone", "brute"])
        self.assertEqual(profile.preference(pool), "sentinel")
        biome = lg.biome_for_wave(7)
        for key, count in wanted.items():
            game = make(key, 7)
            game.enemies = []
            game.room_profiles = {0: profile}
            with patch.dict(lg.ROSTERS, {biome: ("stalker",)}), \
                    patch.object(Profile, "preferences", lambda *_: ["sentinel", "drone", "brute"]):
                game.spawn_wave(7)
            kinds = [e.kind for e in game.enemies if e.kind != "stalker"]
            self.assertEqual(sorted(kinds), sorted(["sentinel", "drone", "brute"][:count]))


class CoreTests(SteelCase):
    def test_start_and_limit(self):
        for key, level in DIFFICULTIES.items():
            self.assertEqual(make(key).player.revive, level.start_cores)
        self.assertEqual(DIFFICULTIES["hardcore"].max_cores, 0)

    def test_enemy_and_trap_deaths_use_the_core_the_same_way(self):
        def by_enemy(game):
            game.take_hit("brute", 500)

        def by_trap(game):
            game.player.health = 1
            game.traps = [(game.player.x, game.player.y)]
            game.trap_cycle = -1
            with patch.object(lg.Game, "trap_time", lambda _: 5.9):
                game.update_floor(0)
        for hit in (by_enemy, by_trap):
            game = make("easy")
            p = game.player
            hit(game)
            self.assertEqual((p.revive, p.health, game.state), (0, 50, "playing"))
            self.assertEqual(p.revive_guard, CORE_PROTECTION_SECONDS)
            hit_health = p.health
            game.take_hit("brute", 500)
            game.trap_cycle = -1
            with patch.object(lg.Game, "trap_time", lambda _: 6.9):
                game.update_floor(0)
            self.assertEqual(p.health, hit_health)
            for _ in range(130):
                game.update_player(.01, (0, 0), False, (p.x+1, p.y))
            self.assertEqual(p.revive_guard, 0)
            hit(game)
            self.assertEqual(game.state, "gameover")

    def test_protection_does_not_stack_cores(self):
        game = make("easy")
        game.player.revive = 2
        for _ in range(5):
            game.take_hit("brute", 500)
        self.assertEqual(game.player.revive, 1)

    def test_shop_never_sells_a_revive(self):
        clean = 0
        for seed in range(400):
            old, new = shop_choices(seed, 3), shop_choices(seed, 3, ("Phoenix",))
            self.assertNotIn("Phoenix", new)
            self.assertEqual(len(set(new)), 3)
            if "Phoenix" not in old:
                clean += 1
                self.assertEqual(old, new)
        self.assertGreater(clean, 350)

    def test_boss_upgrade(self):
        for seed in range(100):
            pick = boss_upgrade(seed, 5, ("Fang", "Guard"))
            self.assertLess(WEIGHTS[pick], 10)
            self.assertNotIn(pick, ("Phoenix", "Fang", "Guard"))

    def test_reward_only_after_boss_waves(self):
        for wave, offered in ((4, False), (5, True), (15, True)):
            game = make(wave=wave)
            open_shop(game)
            self.assertEqual(game.state, "shop")
            self.assertEqual(bool(game.boss_reward), offered)

    def test_reward_choices(self):
        game = make(wave=5)
        open_shop(game)
        self.assertTrue(game.take_boss_reward(0))
        self.assertEqual(game.player.revive, 1)
        self.assertFalse(game.take_boss_reward(1))
        game.offer_boss_reward()
        self.assertFalse(game.take_boss_reward(0))  # Already holds the limit.
        self.assertEqual(game.player.revive, 1)
        name = game.boss_reward[1][1]
        attr, amount, _ = PERKS[name]
        before = getattr(game.player, attr)
        self.assertTrue(game.take_boss_reward(1))
        self.assertAlmostEqual(getattr(game.player, attr), before+amount)
        self.assertFalse(game.shop_bought)
        game.offer_boss_reward()
        coins, bonus = game.rewards.coins, game.boss_reward[2][1]
        self.assertGreater(bonus, 0)
        self.assertTrue(game.take_boss_reward(2))
        self.assertEqual(game.rewards.coins, coins+bonus)

    def test_hardcore_has_no_revive(self):
        game = make("hardcore", 5)
        open_shop(game)
        self.assertEqual([kind for kind, _ in game.boss_reward], ["upgrade", "coins"])
        game.take_hit("architect", 500)
        self.assertEqual(game.state, "shop")
        game.state = "playing"
        game.take_hit("architect", 500)
        self.assertEqual(game.state, "gameover")

    def test_repair_limits(self):
        for key, level in DIFFICULTIES.items():
            game = make(key, 4)
            open_shop(game)
            game.rewards.coins = 10**4
            done = 0
            for _ in range(5):
                game.player.health = 1
                done += game.repair()
            self.assertEqual(done, 5 if level.repairs_per_shop is None else level.repairs_per_shop)


class LegacyTests(unittest.TestCase):
    def test_legacy_ignores_levels(self):
        with patch.object(lg, "steel", None):
            game = make("hardcore", 5)
            self.assertEqual(game.level.key, "normal")
            open_shop(game)
            self.assertIsNone(game.boss_reward)
            self.assertEqual(game.shop_options, shop_choices(game.seed, 5))
            game.state = "playing"
            game.player.revive = 1
            game.take_hit("brute", 500)
            self.assertEqual(game.player.revive_guard, 0)
            self.assertEqual([n for _, n in lg.menu_buttons("title")],
                             ["PLAY", "FULLSCREEN", "QUIT"])


if __name__ == "__main__":
    unittest.main()
