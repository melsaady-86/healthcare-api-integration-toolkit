"""Regression tests for synthetic bookings crossing UTC date boundaries."""
import unittest

from toolkit import batch


class BookingBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(
            booking="A1", patient="P1", start="2032-03-01T02:59:00+03:00", minutes=1
        )

    def test_retry_across_leap_day_is_one_booking(self):
        retry = dict(self.row, start="2032-02-29T23:59:00Z")
        item, = batch([self.row, retry])
        self.assertEqual(item["start"], "2032-02-29T23:59:00Z")
        self.assertEqual(item["end"], "2032-03-01T00:00:00Z")

    def test_same_clock_time_with_different_offset_conflicts(self):
        changed = dict(self.row, start="2032-03-01T02:59:00Z")
        with self.assertRaisesRegex(ValueError, "conflicting booking ID"):
            batch([self.row, changed])

    def test_maximum_duration_crosses_year_boundary(self):
        row = dict(self.row, start="2031-12-31T09:00:00-05:00", minutes=1440)
        item, = batch([row])
        self.assertEqual(item["start"], "2031-12-31T14:00:00Z")
        self.assertEqual(item["end"], "2032-01-01T14:00:00Z")

    def test_one_minute_over_limit_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "1440"):
            batch([dict(self.row, minutes=1441)])


if __name__ == "__main__":
    unittest.main()
