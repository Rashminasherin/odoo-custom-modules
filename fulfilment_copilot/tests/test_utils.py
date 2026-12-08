import unittest
from datetime import date

from ..utils import pick_incoming_date

D = date


class TestPickIncomingDate(unittest.TestCase):
    def test_first_receipt_covers(self):
        self.assertEqual(pick_incoming_date(5, [(D(2026, 1, 9), 10)]), D(2026, 1, 9))

    def test_needs_two_receipts_in_date_order(self):
        incoming = [(D(2026, 1, 20), 4), (D(2026, 1, 10), 3)]
        self.assertEqual(pick_incoming_date(6, incoming), D(2026, 1, 20))

    def test_never_covered(self):
        self.assertIsNone(pick_incoming_date(50, [(D(2026, 1, 9), 10)]))
