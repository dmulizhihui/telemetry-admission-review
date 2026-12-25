import itertools
import unittest
from dataclasses import replace

from corroboration import Event, corroborate


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.policy = dict(now=1200, limit=100, low=-1, high=1, needed=2)
        self.a = Event("north", 1160, "0.7", True)
        self.b = Event("south", 1100, "-1.0", True)

    def verify(self, *events):
        return corroborate(events, **self.policy)

    def test_replay_and_decimal_alias(self):
        self.assertEqual(self.verify(*([self.a]*12)), (["north"], False))
        same = replace(self.a, value="0.70")
        self.assertEqual(self.verify(self.a, self.b, same), (["north", "south"], True))

    def test_no_fallback_on_conflict_in_any_arrival_order(self):
        earlier = replace(self.b, taken=1120)
        current = replace(self.b, taken=1170)
        other = replace(current, value="1")
        for events in itertools.permutations([self.a, earlier, current, other]):
            self.assertEqual(self.verify(*events), (["north"], False))

    def test_new_clean_sample_can_supersede_conflict(self):
        other = replace(self.b, value="0.1")
        current = replace(self.b, taken=1190)
        for events in itertools.permutations([self.a, self.b, other, current]):
            self.assertEqual(self.verify(*events), (["north", "south"], True))

    def test_expired_future_and_new_out_of_bounds(self):
        for t in (1099, 1201):
            self.assertFalse(self.verify(self.a, replace(self.b, taken=t))[1])
        self.assertFalse(self.verify(self.a, self.b, replace(self.b, taken=1200, value="-1.001"))[1])

    def test_unverified_cannot_replace_or_corrupt_verified(self):
        for flag, t in itertools.product((None, False), (1100, 1190)):
            packet = replace(self.b, taken=t, value="0", verified=flag)
            self.assertFalse(self.verify(self.a, packet)[1])
            self.assertTrue(self.verify(self.a, self.b, packet)[1])

    def test_invalid_policy_and_source(self):
        for change in (dict(needed=0), dict(needed=True), dict(limit=-1),
                       dict(low=8), dict(high="NaN")):
            with self.assertRaises(ValueError):
                corroborate([], **{**self.policy, **change})
        for change in (dict(device=" "), dict(taken=False), dict(value="NaN")):
            with self.assertRaises(ValueError):
                self.verify(replace(self.a, **change))
