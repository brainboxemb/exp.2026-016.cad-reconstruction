import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"modules/experiment"))
from health import warning_kind


class HealthTests(unittest.TestCase):
    def test_known_warning_scope(self):
        message="the joined piece doesn't touch \x60Body\x60, so \x60Body\x60 is now in 2 separate pieces (New Body makes it a body of its own)"
        self.assertEqual(warning_kind({"warning":message,"definition":{"operation":"join"}}),"disconnected_join")
        self.assertTrue(warning_kind({"warning":message,"definition":{"operation":"cut"}}).startswith("unknown:"))
        self.assertIsNone(warning_kind({}))
