import unittest
from datetime import date

from ..utils import margin_pct, pick_incoming_date, priority_score, risk_level, risk_score

D = date


class TestPickIncomingDate(unittest.TestCase):
    def test_first_receipt_covers(self):
        self.assertEqual(pick_incoming_date(5, [(D(2026, 1, 9), 10)]), D(2026, 1, 9))

    def test_needs_two_receipts_in_date_order(self):
        incoming = [(D(2026, 1, 20), 4), (D(2026, 1, 10), 3)]
        self.assertEqual(pick_incoming_date(6, incoming), D(2026, 1, 20))

    def test_never_covered(self):
        self.assertIsNone(pick_incoming_date(50, [(D(2026, 1, 9), 10)]))


class TestScoring(unittest.TestCase):
    def test_margin(self):
        self.assertAlmostEqual(margin_pct(200, 150), 25.0)
        self.assertEqual(margin_pct(0, 10), 0.0)

    def test_priority_caps_and_order(self):
        self.assertEqual(priority_score("standard", 0), 0)
        self.assertEqual(priority_score("strategic", 80, -3), 35 + 50 + 14)
        self.assertGreater(priority_score("gold", 10, 2), priority_score("silver", 10, 2))
        self.assertEqual(priority_score("standard", 10, 30), 10)


class TestRisk(unittest.TestCase):
    def test_score(self):
        self.assertEqual(risk_score(0, 0, False), 0)
        self.assertEqual(risk_score(20, 1, True), 100)
        self.assertEqual(risk_score(2, 0.5, False), 25)

    def test_levels(self):
        self.assertEqual([risk_level(x) for x in (0, 20, 45, 70)], ["low", "medium", "high", "critical"])
