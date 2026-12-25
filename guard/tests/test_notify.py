import datetime
import unittest

import fake  # noqa: F401  (puts the package on the path)
from rescape_guard import notify, overview
from rescape_guard.result import Result


def result(check_id, state, notify_=True):
    return Result(check_id, state, check_id.title(), notify=notify_)


class News(unittest.TestCase):
    def test_once_until_it_gets_worse(self):
        fresh, told = notify.news([result("updates", "advice")], set(), {})
        self.assertEqual(len(fresh), 1)
        fresh, told = notify.news([result("updates", "advice")], set(), told)
        self.assertEqual(fresh, [])
        fresh, told = notify.news([result("updates", "problem")], set(), told)
        self.assertEqual(len(fresh), 1)

    def test_fixed_then_broken_is_news_again(self):
        _, told = notify.news([result("firewall", "problem")], set(), {})
        _, told = notify.news([result("firewall", "good")], set(), told)
        fresh, _ = notify.news([result("firewall", "problem")], set(), told)
        self.assertEqual(len(fresh), 1)

    def test_a_check_that_failed_does_not_forget(self):
        _, told = notify.news([result("firewall", "problem")], set(), {})
        _, told = notify.news([result("firewall", "unknown")], set(), told)
        self.assertEqual(notify.news([result("firewall", "problem")], set(), told)[0], [])

    def test_quiet_and_hidden(self):
        results = [result("disk", "advice", False), result("sources", "advice")]
        self.assertEqual(notify.news(results, {"sources"}, {})[0], [])


class Words(unittest.TestCase):
    def test_headline_never_says_safe(self):
        self.assertEqual(overview.headline([], "x"), "No problems found")
        self.assertEqual(overview.headline([], None), "Not checked yet")
        self.assertEqual(overview.headline([result("a", "unknown")], "x"), "Some things could not be checked")
        self.assertEqual(overview.headline([result("a", "problem")], "x"), "1 thing needs attention")

    def test_a_problem_cannot_be_hidden(self):
        attention, _, put_away = overview.split([result("a", "problem"), result("b", "advice")], {"a", "b"})
        self.assertEqual([r.id for r in attention], ["a"])
        self.assertEqual([r.id for r in put_away], ["b"])

    def test_when(self):
        now = datetime.datetime(2026, 12, 25, 18, 0).astimezone()
        self.assertEqual(overview.when(now.replace(hour=9, minute=12).isoformat(), now), "Checked today at 09:12")


if __name__ == "__main__":
    unittest.main()
