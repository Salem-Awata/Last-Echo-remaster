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
