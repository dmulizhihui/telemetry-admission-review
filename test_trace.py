import itertools
import json
import unittest
from pathlib import Path
from routing import check_path
from walkthrough import inspect


class Audit(unittest.TestCase):
    def setUp(self):
        self.log=json.loads(Path(__file__).with_name("mcp-routing.json").read_text())

    def test_schema_and_ranking(self):
        self.assertEqual(check_path(self.log),(26,15,270))

    def test_route_substitution(self):
        self.log[1]["selection"]=self.log[2]["selection"]
        with self.assertRaisesRegex(ValueError,"substitution"):
            check_path(self.log)

    def test_missing_field(self):
        self.log[1]["selection"]["params"]=[]
        with self.assertRaisesRegex(ValueError,"request"):
            check_path(self.log)

    def test_incomplete_evidence(self):
        with self.assertRaisesRegex(ValueError,"incomplete"):
            check_path(self.log[:3])

    def test_interval_grid(self):
        # Integer hundredths versus decimal intervals, independent of protected pairs.
        count=0
        for age,x,margin,auth in itertools.product((-1,0,3,4),range(585,716,5),(0,1,5,20),(True,False,None)):
            flags=inspect(age_ms=age,max_age_ms=3,value=x/100,uncertainty=margin/100,
                          low=6,high=7,verified=auth)
            expected=(age in (0,3) and min(x-600,700-x)>=margin and auth is True)
            self.assertEqual(flags["use"],expected)
            if auth is None:self.assertEqual(flags["integrity"],"unknown")
            count+=1
        self.assertEqual(count,1296)

    def test_invalid_data(self):
        args=dict(age_ms=0,max_age_ms=1,value=0,uncertainty=0,low=0,high=1,verified=True)
        for bad in ({"value":"nan"},{"low":9},{"uncertainty":-1},{"verified":"false"},{"verified":1}):
            with self.assertRaises(ValueError):
                inspect(**{**args,**bad})
