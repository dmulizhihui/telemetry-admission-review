import copy
import unittest
import review


class Review(unittest.TestCase):
    def setUp(self):
        self.s=review.read("snapshot.json")

    def test_identity_set(self):
        self.assertEqual(sum(review.tally(self.s,exact=True).values()),18)
        self.s["rows"].reverse()
        review.tally(self.s,exact=True)

    def test_partial(self):
        self.s["rows"].pop()
        with self.assertRaisesRegex(ValueError,"partial"):
            review.tally(self.s)

    def test_duplicates(self):
        self.s["rows"][0]=self.s["rows"][1]
        with self.assertRaisesRegex(ValueError,"duplicate"):
            review.tally(self.s)

    def test_wrong_contributor_or_intent(self):
        with self.assertRaisesRegex(ValueError,"contributor"):
            review.tally(dict(self.s,submitter="someone else"))
        self.s["rows"][0]["intent_id"]="other"
        with self.assertRaisesRegex(ValueError,"intent"):
            review.tally(self.s)

    def test_substitution(self):
        self.s["rows"][0]["row_hash"]="f"*64
        with self.assertRaisesRegex(ValueError,"different set"):
            review.tally(self.s,exact=True)

    def test_no_promotion(self):
        self.s["rows"][0].update(status="quarantine",reason_code="needs_review")
        counts=review.tally(self.s)
        self.assertEqual(counts[("quarantine","needs_review")],
                         sum(r["status"]=="quarantine" for r in self.s["rows"]))

    def test_schema(self):
        x=review.read("mcp.json")["result"]
        review.check_schema(x)
        for k in ("params","answer_fields"):
            bad=copy.deepcopy(x)
            bad[k]=[]
            with self.assertRaises(ValueError):
                review.check_schema(bad)
