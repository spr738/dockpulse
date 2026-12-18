import unittest
from domain import summarize, events


class ReliabilityTests(unittest.TestCase):
    def test_durations(self):
        result = summarize(events())
        self.assertEqual(result["minutes"], {"available": 18, "unavailable": 7, "unknown": 5})
        self.assertEqual(result["duplicates_removed"], 1)

    def test_conflicting_events(self):
        with self.assertRaises(ValueError):
            summarize([(0, "available"), (0, "unavailable")])

    def test_initial_gap(self):
        self.assertEqual(summarize([(10, "available")])["minutes"]["unknown"], 10)

