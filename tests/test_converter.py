import ast
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modules/experiment"))
from converter import polygon, translate, Unsupported


class ConverterTests(unittest.TestCase):
    def test_loop_uses_connectivity(self):
        points = [(0,0),(2,0),(2,1),(0,1)]
        curves = [{"id":str(i),"start":str(i),"end":str((i+1)%4),"start_at":p,
                   "end_at":points[(i+1)%4],"type":"line"} for i,p in enumerate(points)]
        sketch = {"curves":[curves[i] for i in (0,2,1,3)],"profiles":[{"curves":["0","1","2","3"],"holes":[]}]}
        self.assertEqual(polygon(sketch), points)
        curves[1]["type"] = "arc"
        with self.assertRaises(Unsupported):
            polygon(sketch)

    def test_refuse_partial_snapshot(self):
        with self.assertRaises(Unsupported):
            translate({"schema":"unknown"})


if __name__ == "__main__":
    unittest.main()
