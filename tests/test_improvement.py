"""Tests for the explicit historical cutter-stack authoring recipe."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modules" / "experiment"))
from improvement import author, edit_diameter, metrics


def fixture():
    fields, lines, cylinders, cones = [], [], [], []
    for i in range(24):
        for kind, members, ident in (("Cylinder", cylinders, 2*i+1),
                                     ("Cone", cones, 2*i+2)):
            members.append({"feature_id": ident, "kind": kind+"Feature",
                            "history_index": ident, "operation": "cut", "warning": None})
            fields.extend([f"    f{ident}_radius = 3.0", f"    f{ident}_height = 2.0"])
            args = f"d=self.f{ident}_radius, h=self.f{ident}_height"
            if kind == "Cone":
                fields.append(f"    f{ident}_top_radius = 1.0")
                args += f", top_d=self.f{ident}_top_radius"
            lines.extend([f"        # Native feature {ident}: {kind}Feature",
                          f"        f{ident} = {kind}({args}, axis=Axis.Z).at({i}, 0, 0, anchor=Anchor.BOTTOM)",
                          f"        body = body - f{ident}"])
    source = "\n".join(["class Reconstructed:", *fields, "    def build(self):",
                        *lines, "        return body", ""])
    evidence = {"groups": [{"kind": "CylinderFeature", "members": cylinders},
                           {"kind": "ConeFeature", "members": cones}]}
    return source, evidence


class ImprovementTests(unittest.TestCase):
    def test_exact_defaults_and_shared_fields(self):
        source, evidence = fixture()
        candidate, assumptions = author(source, evidence)
        self.assertEqual(metrics(source)["scalar_fields"], 120)
        self.assertEqual(metrics(candidate)["scalar_fields"], 5)
        self.assertEqual(assumptions["removed_independent_fields"], 120)
        self.assertIn("for hole_position, cone_position in reference_positions:", candidate)
        self.assertIn("((23, 0, 0), (23, 0, 0))", candidate)
        edited, old, new = edit_diameter(candidate)
        self.assertEqual((old, new), (3.0, 3.1))
        self.assertIn("reference_hole_diameter = 3.1", edited)

    def test_reject_different_exact_defaults(self):
        source, evidence = fixture()
        with self.assertRaises(ValueError):
            author(source.replace("f1_radius = 3.0", "f1_radius = 3.00000001"), evidence)

    def test_reject_intervening_or_warning(self):
        source, evidence = fixture()
        evidence["groups"][0]["members"][0]["warning"] = "empty cut"
        with self.assertRaises(ValueError):
            author(source, evidence)


if __name__ == "__main__":
    unittest.main()
