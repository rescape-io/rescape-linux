import unittest
import xml.dom.minidom

import fake  # noqa: F401
from rescape_guard import art, overview
from rescape_guard.result import Result


class Emblem(unittest.TestCase):
    def test_every_state_draws_its_own_mark_and_is_valid(self):
        pictures = [art.emblem(state, ["good", "problem"]) for state in art.MARKS]
        for picture in pictures:
            xml.dom.minidom.parseString(picture)
        self.assertEqual(len(set(art.MARKS.values())), 4)

    def test_one_piece_for_each_check(self):
        for count in (1, 2, 8):
            self.assertEqual(art.ring(["good"] * count).count("<path"), count)
        self.assertIn("<circle", art.ring([]))

    def test_the_picture_follows_the_worst(self):
        def results(*states):
            return [Result("x", state, "X") for state in states]
        self.assertEqual(overview.overall(results("advice", "problem"), "t"), "problem")
        self.assertEqual(overview.overall(results("unknown"), "t"), "unknown")
        self.assertEqual(overview.overall([], "t"), "good")
        self.assertEqual(overview.overall([], None), "unknown")
        self.assertEqual(overview.tally(results("good", "advice")), "1 of 2 checks are good")


if __name__ == "__main__":
    unittest.main()
