"""Offline checks for recognition hypotheses."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modules" / "experiment"))
from recognition import analyze


def snapshot(xs, radii=None):
    radii = radii or [2] * len(xs)
    features, params = [], []
    for i, (x, radius) in enumerate(zip(xs, radii)):
        name = f"radius_{i}"
        params.append({"name": name, "value": radius, "unit": "mm",
                       "expression": str(radius)})
        features.append({"detail": {
            "id": i, "name": f"Cut {i}", "type_name": "CylinderFeature",
            "inputs": [{"label": "Radius", "param": name}],
            "definition": {"operation": "cut", "component": "root",
                           "targets": ["body"], "axis": [0, 0, 1],
                           "base": [x, 0, 0]},
        }})
    return {"source": {"sha256": "test"}, "parameters": params,
            "features": features, "sketches": []}


class RecognitionTests(unittest.TestCase):
    def test_regular_primitive_family(self):
        result = analyze(snapshot([0, 5, 10, 15]))
        group, = result["groups"]
        run, = group["regular_runs"]
        self.assertEqual(run["count"], 4)
        self.assertEqual(run["pitch_mm"], 5)
        self.assertEqual(run["proposal"], "review_native_rectangular_pattern")
        self.assertEqual(len(group["shared_value_candidates"][0]["parameter_ids"]), 4)

    def test_varying_geometry_does_not_make_pattern(self):
        self.assertEqual(analyze(snapshot([0, 5, 10], [2, 3, 4]))["groups"], [])

    def test_irregular_spacing_and_duplicate_placements(self):
        for xs in ([0, 5, 11], [0, 0, 0]):
            group, = analyze(snapshot(xs))["groups"]
            self.assertEqual(group["regular_runs"], [])

    def test_intervening_history_and_warning_require_review(self):
        data = snapshot([0, 5, 10])
        data["features"].insert(1, {"detail": {"id": 99, "type_name": "FilletFeature"}})
        run, = analyze(data)["groups"][0]["regular_runs"]
        self.assertFalse(run["contiguous_feature_history"])
        self.assertEqual(run["proposal"], "review_history_and_forge_capability")
        data = snapshot([0, 5, 10])
        data["features"][1]["detail"]["warning"] = "empty cut"
        run, = analyze(data)["groups"][0]["regular_runs"]
        self.assertEqual(run["proposal"], "review_history_and_forge_capability")

    def test_translated_profile_and_varying_slice(self):
        data = snapshot([])
        for i, (x, w) in enumerate([(0, 2), (5, 2), (10, 2), (15, 3)]):
            points = [(x, 0), (x+w, 0), (x+w, 1), (x, 1)]
            curves = [{"id": j, "type": "line", "start_at": p,
                       "end_at": points[(j+1)%4]} for j, p in enumerate(points)]
            data["sketches"].append({"detail": {
                "id": 2*i, "curves": curves,
                "profiles": [{"curves": list(range(4)), "area_mm2": w}],
                "world_plane": {"origin": [0, 0, 0], "x_dir": [1, 0, 0],
                                "y_dir": [0, 1, 0]},
            }})
            data["features"].append({"detail": {
                "id": 2*i, "type_name": "Sketch",
            }})
            data["features"].append({"detail": {
                "id": 2*i+1, "name": "slice", "type_name": "ExtrudeFeature",
                "inputs": [], "definition": {"operation": "cut", "component": "root",
                    "targets": ["body"], "profiles": {"type": "all"},
                    "sketch": 2*i, "extent": {"direction": "positive"}},
            }})
        group, = analyze(data)["groups"]
        self.assertEqual(len(group["members"]), 3)
        run, = group["regular_runs"]
        self.assertEqual(run["feature_ids"], [1, 3, 5])
        self.assertEqual(run["proposal"], "review_history_and_forge_capability")


if __name__ == "__main__":
    unittest.main()
