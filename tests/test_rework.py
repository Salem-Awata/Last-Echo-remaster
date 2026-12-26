import unittest
import last_echo_game as g


class Rework(unittest.TestCase):
    def test_replay(self):
        game = g.Game(42)
        def replay():
            p = game.player = g.Player(*game.generator.spawn)
            trace = []
            for i in range(90):
                game.update_player(1/60, (0, 0), i in (0, 24, 60),
                                   (p.x-1, p.y-1), i == 60)
                trace.append((p.swing, p.attack_pose, p.attack_time, p.attack_elapsed,
                              p.dash_time, p.combo_step, p.x, p.y, p.direction, p.left))
            return trace
        baseline = replay()
        self.assertEqual([baseline[i][0] for i in (0,24,60)], ["Attack1","Attack3","DashAttack"])
        for _ in range(100):
            self.assertEqual(replay(), baseline)

    def test_buffer(self):
        game = g.Game(4)
        for i in range(24):
            game.update_player(1/60,(0,0),i in (0,12),(1,1))
        self.assertEqual(game.player.swing,"Attack3")

    def test_elite(self):
        game = g.Game(42,5)
        self.assertTrue(any(e.elite for e in game.enemies))
        self.assertEqual(len(set(e.kind for e in game.enemies)),6)

    def test_perks(self):
        game = g.Game(1)
        game.state = "shop"
        game.shop_options = ["Reach"]
        price = game.shop_price(0)
        self.assertGreater(price,0)
        game.rewards.coins = price-1
        self.assertFalse(game.buy_shop_option(0))
        self.assertEqual(game.rewards.coins,price-1)
        self.assertEqual(game.player.reach,g.SLASH_RANGE)
        game.rewards.coins = price*3
        self.assertTrue(game.buy_shop_option(0))
        self.assertEqual(game.rewards.coins,price*2)
        reach = game.player.reach
        self.assertGreater(reach,g.SLASH_RANGE)
        # One main upgrade per shop, even with coins left.
        self.assertFalse(game.buy_shop_option(0))
        self.assertEqual(game.rewards.coins,price*2)
        self.assertEqual(game.player.reach,reach)

    def test_score(self):
        game = g.Game(42)
        game.enemies.clear()
        game.check_wave(.01)
        self.assertEqual(game.score,750)
        self.assertEqual(sum(game.breakdown.values()),game.score)

    def test_light(self):
        mask = g.vignette()
        self.assertEqual(mask.get_size(),(g.SCREEN_WIDTH,g.SCREEN_HEIGHT))
        middle = mask.get_at((g.SCREEN_WIDTH//2,g.SCREEN_HEIGHT//2))
        self.assertGreater(middle.r,mask.get_at((0,0)).r)
        self.assertGreater(g.light(20,(80,80,80)).get_at((20,20)).r,50)

    def test_500_maps(self):
        from last_echo.mapgen import MapValidator
        for seed in range(500):
            game = g.Game(seed,1+seed%15)
            self.assertFalse(MapValidator(game.grid,game.rooms,game.generator.spawn).validate(),seed)
            self.assertTrue(game.enemies,seed)
            for e in game.enemies:
                self.assertTrue(game.walkable_at(e.x,e.y,e.radius),seed)

    def test_silent_fallback(self):
        from unittest.mock import patch
        with patch("pygame.mixer.get_init",return_value=None):
            g.Audio().play("slash")
