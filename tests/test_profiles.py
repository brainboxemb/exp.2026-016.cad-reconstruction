import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"modules/experiment"))
from profiles import regions, ProfileError
from expressions import evaluate, ExpressionError


class ProfileTests(unittest.TestCase):
    def test_arc_and_line(self):
        sketch={"curves":[{"id":"a","type":"arc","start_at":[1,0],"end_at":[-1,0],"center_at":[0,0],"radius":1},
                          {"id":"l","type":"line","start_at":[1,0],"end_at":[-1,0]}],
                "profiles":[{"curves":["a","l"],"area_mm2":math.pi/2,"holes":[]}]}
        result=regions(sketch)
        self.assertEqual(result[0][1],[("arc",(-1,0),(0,0),False),("line",(1,0))])
        sketch["profiles"][0]["area_mm2"]=1
        with self.assertRaises(ProfileError):
            regions(sketch)

    def test_native_expression_subset(self):
        params={"mid":{"value":80,"unit":"mm"}}
        self.assertEqual(evaluate("-(mid - mid + 14.5 mm)",params),-14.5)
        self.assertEqual(evaluate("min(2 mm, floor(mid / 10 mm))",params),2)
        for expression in ("__import__('os')","mid.__class__","round(2.5)","1/0"):
            with self.assertRaises(ExpressionError):
                evaluate(expression,params)
