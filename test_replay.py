from dataclasses import replace
from itertools import permutations
import unittest

from replay import Delivery, state_at


class ReplayTest(unittest.TestCase):
    def setUp(self):
        self.packet = Delivery("m", "length", "a", 0, 30, 31, 75)

    def at(self, time, *records):
        return state_at(records, "m", "length", time, 4, 70, 80)

    def test_knowledge_cutoff_inclusive(self):
        self.assertEqual(self.at(30, self.packet), ("no evidence", None))
        self.assertEqual(self.at(31, self.packet), ("usable", 75))

    def test_does_not_use_future_correction(self):
        fix = replace(self.packet, revision=2, arrived=33, reading=90)
        self.assertEqual(self.at(32, fix, self.packet), ("usable", 75))
        self.assertEqual(self.at(33, self.packet, fix), ("out of band", 90))

    def test_late_traffic_never_refreshes_a_sample(self):
        again = replace(self.packet, arrived=35)
        self.assertEqual(self.at(34, self.packet, again), ("usable", 75))
        self.assertEqual(self.at(35, again, self.packet), ("stale", 75))

    def test_wrong_channel_or_no_verified_origin(self):
        for field in [dict(sensor="other"), dict(metric="rate"), dict(verified=False),
                      dict(verified=None), dict(verified=1)]:
            other = replace(self.packet, reading=71, **field)
            self.assertEqual(self.at(31, other, self.packet), ("usable", 75))

    def test_event_and_revision_precedence(self):
        m = self.packet
        a = replace(m, observation="b", taken=32, arrived=32, reading=68)
        corrected = replace(a, revision=1, arrived=33, reading=80)
        old_revision = replace(a, arrived=34)
        old_event = replace(m, revision=13, arrived=34)
        expected = [("usable", 75), ("out of band", 68), ("usable", 80), ("usable", 80)]
        for log in permutations([m, a, corrected, old_revision, old_event]):
            self.assertEqual([self.at(t, *log) for t in range(31, 35)], expected)

    def test_conflict_is_not_a_valid_measurement(self):
        for changed, reason in [(dict(taken=29), "time conflict"),
                                (dict(observation="b"), "ambiguous event"),
                                (dict(reading=76), "value conflict")]:
            self.assertEqual(self.at(31, self.packet, replace(self.packet, **changed)), (reason, None))

    def test_reject_invalid_evidence(self):
        for change in (dict(arrived=29), dict(revision=-1), dict(reading=True), dict(observation="")):
            with self.assertRaises(ValueError):
                self.at(33, replace(self.packet, **change))
