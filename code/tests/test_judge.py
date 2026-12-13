"""Chapter 12: the judge's plumbing, offline (the live calibration run is in the chapter)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

from judge import CALIBRATION, Item, agreement, calibrate, judge  # noqa: E402


class JudgeTest(unittest.TestCase):
    def test_parses_and_fails_closed(self):
        item = Item("x", "s", "q", "a")
        self.assertEqual(judge(item, lambda p: 'Sure. {"verdict": "pass", "reason": "ok"}')["verdict"], "pass")
        self.assertEqual(judge(item, lambda p: "I think it passes")["verdict"], "fail")
        self.assertEqual(judge(item, lambda p: '{"verdict": "maybe"}')["verdict"], "fail")

    def test_kappa_discounts_chance(self):
        self.assertEqual(agreement([("pass", "pass"), ("fail", "fail")])["kappa"], 1.0)
        always_pass = agreement([("pass", "pass"), ("pass", "pass"), ("pass", "pass"), ("fail", "pass")])
        self.assertEqual(always_pass["accuracy"], 0.75)      # looks good...
        self.assertEqual(always_pass["kappa"], 0.0)          # ...but is no better than chance

    def test_calibrate_reports_disagreements(self):
        lazy = calibrate(CALIBRATION, lambda p: '{"verdict": "pass", "reason": "lazy"}')
        self.assertEqual(lazy["n"], 8)
        self.assertEqual(sorted(lazy["disagreements"]), ["guesses", "invented", "off-topic", "partial-wrong"])
        self.assertLessEqual(lazy["kappa"], 0.0)


if __name__ == "__main__":
    unittest.main()
