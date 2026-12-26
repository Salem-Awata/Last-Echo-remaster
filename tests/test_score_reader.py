"""Reading damaged, old and mixed score files.

Desktop cases use a temporary profile.json. Browser cases use a fake localStorage.
The player's real profile is never opened.
"""
import copy
import json
from pathlib import Path
import platform
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

import last_echo_game as lg
from last_echo import rewards
from last_echo.difficulty import DIFFICULTIES
from tests import test_release_checks as release

GOOD = {"name": "ANA", "score": 300, "level": "hard"}
OLD = {"name": "BO", "score": 200}
# Case name: stored score rows, then the rows the reader must return.
ROWS = {
    "null row": ([GOOD, None, OLD], [GOOD, OLD]),
    "text, true and empty list rows": ([GOOD, "junk", "90", True, [], [None], OLD], [GOOD, OLD]),
    "named row without a score": ([{"name": "ANA"}, OLD], [{"name": "ANA", "score": 0}, OLD]),
    "old row without a score": ([{"seed": 3}, OLD], [{"name": "---", "score": 0}, OLD]),
    "score is text": ([{"name": "ANA", "score": "300"}, {"score": "300"}, OLD], [OLD]),
    "score is null, true, a list or an object": (
        [{"name": "A", "score": bad} for bad in (None, True, [5], {"x": 1})]+[OLD], [OLD]),
    "score is a decimal": ([{"name": "ANA", "score": 12.5}, 90.7],
                           [{"name": "ANA", "score": 12.5}, {"name": "---", "score": 90}]),
    "zero is a real score": ([{"name": "ANA", "score": 0}, 0, [0, 42], {"score": 0}],
                             [{"name": "ANA", "score": 0}]+3*[{"name": "---", "score": 0}]),
    "old formats without a level": ([120, [90, 42], {"score": 70, "seed": 3}, OLD],
                                    [{"name": "---", "score": 120}, {"name": "---", "score": 90},
                                     {"name": "---", "score": 70}, OLD]),
    "extra fields stay": ([{**GOOD, "date": "2026"}], [{**GOOD, "date": "2026"}]),
    "name cannot be shown": ([{"name": None, "score": 5}, {"name": ["x"], "score": 4, "level": "easy"}],
                             [{"name": "---", "score": 5}, {"name": "---", "score": 4, "level": "easy"}]),
    "level cannot be looked up": ([{"name": "ANA", "score": 5, "level": ["hard"]},
                                   {"name": "BO", "score": 4, "level": "retired"}],
                                  [{"name": "ANA", "score": 5}, {"name": "BO", "score": 4, "level": "retired"}]),
    "stored order and more than ten rows": ([{"name": str(i), "score": i % 5} for i in range(14)],
                                            [{"name": str(i), "score": i % 5} for i in range(14)]),
}
# Raw stored text that is not a usable profile.
BROKEN = {
    "empty file": "", "cut off": '{"scores": [{"name": "ANA", "sco', "not JSON": "hello",
    "a list": "[1, 2]", "null": "null", "scores missing": '{"name": "ANA"}',
    "scores is an object": '{"scores": {"name": "ANA"}}',
}
# json.loads accepts these even though they are not standard JSON.
SPECIAL = '{"scores": [{"name": "A", "score": NaN}, Infinity, {"score": -Infinity}, ' \
          '{"name": "BO", "score": 200}]}'


class Desktop:
    """A temporary profile.json."""
    empty_backup = ""

    def __init__(self, text=None):
        self.text = text

    def __enter__(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name)/"saves"/"profile.json"
        if self.text is not None:
            self.path.parent.mkdir()
            self.path.write_text(self.text, encoding="utf8")
        self.patch = patch.object(rewards, "SAVE", self.path)
        self.patch.start()
        return self

    def __exit__(self, *error):
        self.patch.stop()
        self.folder.cleanup()

    def stored(self):
        return self.path.read_text(encoding="utf8") if self.path.is_file() else None

    def damaged(self):
        path = self.path.with_name("profile.damaged.json")
        return path.read_text(encoding="utf8") if path.is_file() else None


class Browser:
    """localStorage as Pygbag exposes it: platform.window.localStorage."""
    empty_backup = None         # An empty value holds nothing worth keeping.

    def __init__(self, text=None):
        self.items = {} if text is None else {"last_echo": text}
        self.writes = 0

    def getItem(self, key):
        return self.items.get(key)

    def setItem(self, key, value):
        self.writes += 1
        self.items[key] = value

    def __enter__(self):
        self.patches = [patch.object(rewards, "WEB", True),
                        patch.object(platform, "window", SimpleNamespace(localStorage=self), create=True),
                        patch.object(rewards, "SAVE", Path("/must/not/be/used"))]
        for p in self.patches:
            p.start()
        return self

    def __exit__(self, *error):
        for p in self.patches:
            p.stop()

    def stored(self):
        return self.items.get("last_echo")

    def damaged(self):
        return self.items.get("last_echo_damaged")


def board_after(scores, result):
    """The same expression as main() uses after a run."""
    return sorted(scores+[result], key=lambda e: e["score"], reverse=True)[:10]


class ReaderCases:
    """Every case runs once per storage."""

    def test_rows(self):
        for case, (stored, wanted) in ROWS.items():
            with self.subTest(case), self.storage(json.dumps({"scores": stored, "level": "easy"})) as box:
                before = box.stored()
                data = rewards.profile()
                self.assertEqual(data, {"scores": wanted, "level": "easy"})
                self.assertEqual([type(e["score"]) for e in data["scores"]],
                                 [type(e["score"]) for e in wanted])
                self.assertEqual(box.stored(), before)

    def test_broken_storage_is_empty_and_left_alone(self):
        for case, text in BROKEN.items():
            with self.subTest(case), self.storage(text) as box:
                self.assertEqual(rewards.profile(), {"scores": []})
                self.assertEqual(box.stored(), text)
        with self.storage() as box:
            self.assertEqual(rewards.profile(), {"scores": []})
            self.assertIsNone(box.stored())

    def test_unusable_name_and_level_are_dropped(self):
        for bad in (None, 5, True, ["x"], {"x": 1}):
            with self.subTest(bad), self.storage(json.dumps(
                    {"scores": [GOOD], "name": bad, "level": bad, "halo": True})):
                self.assertEqual(rewards.profile(), {"scores": [GOOD], "halo": True})

    def test_an_unreadable_profile_is_set_aside_by_the_next_save(self):
        for case, text in BROKEN.items():
            with self.subTest(case), self.storage(text) as box:
                rewards.save({"scores": [OLD]})
                self.assertEqual(rewards.profile(), {"scores": [OLD]})
                self.assertEqual(box.damaged(), text or box.empty_backup)
                # A normal save afterwards leaves the copy alone.
                rewards.save({"scores": [GOOD]})
                self.assertEqual(box.damaged(), text or box.empty_backup)

    def test_no_copy_of_a_missing_or_readable_profile(self):
        for text in (None, '{"scores": [null, 5]}'):
            with self.subTest(text), self.storage(text) as box:
                rewards.save({"scores": [OLD]})
                self.assertIsNone(box.damaged())

    def test_not_a_number_and_infinity(self):
        with self.storage(SPECIAL):
            self.assertEqual(rewards.profile()["scores"], [OLD])

    def test_every_returned_board_can_be_sorted_and_drawn(self):
        for case, (stored, _) in ROWS.items():
            with self.subTest(case), self.storage(json.dumps({"scores": stored})):
                board = board_after(rewards.profile()["scores"], {"name": "NEW", "score": 1})
                game = SimpleNamespace(wave=1, score=0, breakdown={}, board=board,
                                       rewards=SimpleNamespace(coins=0), level=DIFFICULTIES["normal"])
                with patch.object(lg, "steel", MagicMock()), patch.object(lg, "screen", MagicMock()), \
                        patch.object(lg, "text_image", lambda *a: MagicMock()), patch.object(lg, "label"):
                    lg.draw_menu("gameover", game)

    def test_ten_best_with_ties(self):
        rows = [{"name": f"P{i}", "score": s} for i, s in enumerate((50, 90, 50, 10, 70, 90, 30, 20, 60, 40, 80))]
        with self.storage(json.dumps({"scores": [None]+rows})):
            board = board_after(rewards.profile()["scores"], {"name": "NEW", "score": 50})
        # Equal scores keep their stored order and a new run goes after them.
        self.assertEqual([e["name"] for e in board],
                         ["P1", "P5", "P10", "P4", "P8", "P0", "P2", "NEW", "P9", "P6"])

    def test_save_and_reload(self):
        data = {"scores": [GOOD, OLD, {"name": "Zoë", "score": 0}], "name": "ANA", "level": "hard",
                "halo": False}
        with self.storage() as box:
            rewards.save(copy.deepcopy(data))
            self.assertEqual(rewards.profile(), data)
            first = box.stored()
            rewards.save(rewards.profile())
            self.assertEqual(box.stored(), first)


class DesktopTests(ReaderCases, unittest.TestCase):
    storage = Desktop

    def test_bytes_that_are_not_text(self):
        with Desktop("x") as box:
            box.path.write_bytes(b"\xff\xfe\x00{")
            self.assertEqual(rewards.profile(), {"scores": []})
            self.assertEqual(box.path.read_bytes(), b"\xff\xfe\x00{")


class BrowserTests(ReaderCases, unittest.TestCase):
    storage = Browser

    def test_loading_never_writes(self):
        for text in (*BROKEN.values(), json.dumps({"scores": [None, 5]})):
            with Browser(text) as box:
                rewards.profile()
                self.assertEqual(box.writes, 0)


class GameOverTests(release.MainLoopLevelTests):
    """The real main loop with a mixed file: play, lose, save, reload."""
    test_mouse_keyboard_retry_and_title_return = None
    test_cli_and_saved_level = None

    def test_a_mixed_file_survives_a_run(self):
        def script(games):
            yield []
            games[-1].take_hit("brute", 10**4)
            yield []
            yield self.QUIT
        stored = {"scores": [GOOD, None, {"name": "X", "score": "9"}, OLD], "level": "hardcore"}
        _, saved = self.play(script, ["--wave", "1"], stored)
        self.assertEqual(saved["scores"], [GOOD, OLD, {"name": "Player", "score": 0, "level": "hardcore"}])
        self.assertEqual(saved["level"], "hardcore")

    def test_a_name_that_is_not_text_survives_a_run(self):
        def script(games):
            yield []
            games[-1].take_hit("brute", 10**4)
            yield []
            yield self.QUIT
        _, saved = self.play(script, ["--wave", "1"], {"scores": [GOOD], "name": 7, "level": ["hard"]})
        self.assertEqual([e["name"] for e in saved["scores"]], ["ANA", "Player"])


if __name__ == "__main__":
    unittest.main()
