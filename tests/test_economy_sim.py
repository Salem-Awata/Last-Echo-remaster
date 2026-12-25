import unittest

import last_echo_game as lg
from last_echo.constants import COIN_VALUE
from tools.economy_sim import simulate, wave_sources


class EconomySimTests(unittest.TestCase):
    def test_wave_sources_add_up_to_total(self):
        game = lg.Game(1, wave=6)
        base = wave_sources(game, 6)
        tolled = wave_sources(game, 6, toll=True)
        for sources in (base, tolled):
            sources_total = (
                sources["kill"] + sources["courier"] + sources["boss"]
                + sources["toll"] + sources["breakable"] + sources["treasure"])
            self.assertEqual(sources["total"], sources_total)
            self.assertEqual(sources["kill"] % COIN_VALUE, 0)
            self.assertEqual(sources["breakable"] % COIN_VALUE, 0)
            self.assertEqual(sources["treasure"] % COIN_VALUE, 0)
        self.assertGreaterEqual(tolled["total"], base["total"])
        self.assertGreater(tolled["toll"], 0)

    def test_wave_one_to_thirty_purchase_pacing(self):
        rows, summary = simulate(range(1, 5), 30)
        self.assertGreaterEqual(summary["purchases"], 18)
        self.assertLessEqual(summary["purchases"], 24)
        self.assertLessEqual(summary["max_gap"], 2)
        self.assertLessEqual(summary["trailing_gap"], 2)
        for row in rows:
            self.assertLess(row["left"], 1.5 * row["price"])
        self.assertGreater(rows[-1]["price"], rows[0]["price"])
        self.assertGreater(rows[-1]["reroll"], rows[0]["reroll"])


if __name__ == "__main__":
    unittest.main()
