"""Unit tests for the routing spec. Run: python -m unittest discover -s tests"""
import sys
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "data"))
from routing import add_business_hours, business_hours_between, load_rules, route  # noqa: E402

RULES = load_rules()


class BusinessHours(unittest.TestCase):
    def test_same_day(self):
        self.assertEqual(add_business_hours(datetime(2026, 12, 7, 10, 0), 4), datetime(2026, 12, 7, 14, 0))

    def test_rolls_to_next_day(self):
        self.assertEqual(add_business_hours(datetime(2026, 12, 7, 15, 0), 4), datetime(2026, 12, 8, 11, 0))

    def test_friday_to_monday(self):
        self.assertEqual(add_business_hours(datetime(2026, 12, 11, 16, 0), 4), datetime(2026, 12, 14, 12, 0))

    def test_weekend_start(self):
        self.assertEqual(add_business_hours(datetime(2026, 12, 12, 11, 0), 8), datetime(2026, 12, 14, 17, 0))

    def test_evening_start(self):
        self.assertEqual(add_business_hours(datetime(2026, 12, 7, 20, 0), 24), datetime(2026, 12, 10, 17, 0))

    def test_between(self):
        self.assertAlmostEqual(business_hours_between(datetime(2026, 12, 11, 16, 0),
                                                      datetime(2026, 12, 14, 12, 0)), 4)


class Routing(unittest.TestCase):
    def test_price(self):
        self.assertEqual(route("Price request", "price for 50 pcs?", RULES), ("Price check", "Medium"))

    def test_invoice_beats_price(self):
        self.assertEqual(route("Wrong price on invoice", "", RULES)[0], "Billing")

    def test_urgent(self):
        self.assertEqual(route("Tracking SO-1", "URGENT please.", RULES), ("Delivery status", "High"))

    def test_low(self):
        self.assertEqual(route("Datasheet request", "No rush.", RULES), ("Missing documents", "Low"))

    def test_word_start_only(self):
        # "eta" must not fire inside "details"
        self.assertEqual(route("Contact details", "see details below", RULES)[0], "Other")

    def test_no_match(self):
        self.assertEqual(route("Thank you", "Thanks for the help", RULES), ("Other", "Medium"))


if __name__ == "__main__":
    unittest.main()
