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
                trace.append((g.hunter_state(p), g.hunter_frame(p), p.left))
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
