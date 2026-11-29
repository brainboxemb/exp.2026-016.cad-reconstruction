"""Run with the same mesh dependencies as the native experiment."""
from pathlib import Path
import sys
import unittest
import trimesh

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"modules/experiment"))
from surface import compare_surfaces


class SurfaceTests(unittest.TestCase):
    def test_equal_with_different_tessellation(self):
        original=trimesh.creation.box(extents=[2,3,4])
        candidate=original.subdivide()
        result=compare_surfaces(original,candidate)
        self.assertEqual(result["status"],"pass")
        self.assertLess(result["source_to_candidate"]["max_mm"],1e-8)
        self.assertLess(result["candidate_to_source"]["max_mm"],1e-8)

    def test_displaced_surface(self):
        original=trimesh.creation.box()
        candidate=original.copy()
        candidate.apply_translation([0.2,0,0])
        result=compare_surfaces(original,candidate)
        self.assertEqual(result["status"],"different")
        self.assertGreater(result["source_to_candidate"]["max_mm"],0.19)
        self.assertGreater(result["candidate_to_source"]["max_mm"],0.19)
