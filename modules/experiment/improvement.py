"""One reviewed historical Coupler improvement, not a generic optimizer."""
import ast
import re


def author(source, recognition):
    """Share cutter dimensions and express the measured 24 pairs as one loop."""
    families = {}
    for kind in ("CylinderFeature", "ConeFeature"):
        matches = [g["members"] for g in recognition["groups"]
                   if g["kind"] == kind and len(g["members"]) == 24]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one 24-member {kind} family")
        families[kind] = matches[0]
    cylinders, cones = families["CylinderFeature"], families["ConeFeature"]
    rows = sorted(cylinders + cones, key=lambda r: r["history_index"])
    if ([r["kind"] for r in rows] != ["CylinderFeature", "ConeFeature"] * 24
            or any(r["operation"] != "cut" or r["warning"] for r in rows)
            or [r["history_index"] for r in rows] !=
               list(range(rows[0]["history_index"], rows[0]["history_index"]+48))):
        raise ValueError("Measured reference cutter sequence does not match recipe")

    # Read the trusted converter's exact numeric literals, not rounded signatures.
    fields = {}
    remove = set()
    for kind, members, prefix, labels in (
        ("CylinderFeature", cylinders, "reference_hole", ("radius", "height")),
        ("ConeFeature", cones, "reference_cone", ("radius", "height", "top_radius")),
    ):
        for label in labels:
            names = [f"f{r['feature_id']}_{label}" for r in members]
            values = []
            for name in names:
                match = re.search(r"^    " + re.escape(name) + r" = (.+)$", source, re.M)
                if not match:
                    raise ValueError(f"Missing converter field {name}")
                values.append(ast.literal_eval(match[1]))
                remove.add(name)
            if any(type(v) not in (int, float) or v != values[0] for v in values):
                raise ValueError("Exact defaults differ; do not merge these parameters")
            suffix = {"radius": "diameter", "height": "depth",
                      "top_radius": "top_diameter"}[label]
            fields[f"{prefix}_{suffix}"] = values[0]

    locations, orientations, spans = [], {}, []
    for row in rows:
        ident = row["feature_id"]
        kind = row["kind"]
        constructor = "Cylinder" if kind == "CylinderFeature" else "Cone"
        pattern = (rf"^        # Native feature {ident}: {kind}\n"
                   rf"        f{ident} = {constructor}\(([^\n]+)\)\.at\(([^\n]+), anchor=Anchor\.([A-Z]+)\)\n"
                   rf"        body = body - f{ident}\n")
        match = re.search(pattern, source, re.M)
        if not match:
            raise ValueError(f"Unexpected primitive source for {ident}")
        args, coords, anchor = match.groups()
        expected = f"d=self.f{ident}_radius, h=self.f{ident}_height"
        if constructor == "Cone":
            expected += f", top_d=self.f{ident}_top_radius"
        axis = re.fullmatch(re.escape(expected) + r", axis=Axis\.([XYZ])", args)
        if not axis:
            raise ValueError("Unexpected primitive dimensions or orientation")
        orientation = (axis[1], anchor)
        if constructor in orientations and orientations[constructor] != orientation:
            raise ValueError("Variable orientation within cutter family")
        orientations[constructor] = orientation
        location = ast.literal_eval("(" + coords + ")")
        if not isinstance(location, tuple) or len(location) != 3:
            raise ValueError("Unexpected cutter placement")
        locations.append(location)
        spans.append(match.span())
    if any(a[1] != b[0] for a, b in zip(spans, spans[1:])):
        raise ValueError("Cutter source is not contiguous")
    if not source[spans[-1][1]:].startswith("        return body\n"):
        raise ValueError("Cutter handles might be used by later operations")

    pairs = list(zip(locations[::2], locations[1::2]))
    cylinder_axis, cylinder_anchor = orientations["Cylinder"]
    cone_axis, cone_anchor = orientations["Cone"]
    loop = [
        "        # Reference hole stacks: exact measured positions, shared cutter dimensions.",
        "        reference_positions = [",
        *(f"            {pair!r}," for pair in pairs),
        "        ]",
        "        for hole_position, cone_position in reference_positions:",
        "            hole = Cylinder(d=self.reference_hole_diameter, h=self.reference_hole_depth,"
        f" axis=Axis.{cylinder_axis}).at(*hole_position, anchor=Anchor.{cylinder_anchor})",
        "            body = body - hole",
        "            cone = Cone(d=self.reference_cone_diameter, h=self.reference_cone_depth,"
        " top_d=self.reference_cone_top_diameter,"
        f" axis=Axis.{cone_axis}).at(*cone_position, anchor=Anchor.{cone_anchor})",
        "            body = body - cone",
    ]
    result = source[:spans[0][0]] + "\n".join(loop) + "\n" + source[spans[-1][1]:]
    result = "\n".join(line for line in result.split("\n")
                       if not any(line.startswith(f"    {name} = ") for name in remove))
    result = result.replace("class Reconstructed:\n", "class Reconstructed:\n" +
                            "".join(f"    {name} = {value!r}\n" for name, value in fields.items()), 1)
    result = result.replace(
        "Generated from native evidence; independent editable feature values, not recovered design intent.",
        "Historical Coupler candidate: shared reference cutter dimensions; other design intent unresolved.")
    ast.parse(result)
    return result, {"shared_fields": fields, "removed_independent_fields": len(remove),
                    "feature_ids": [r["feature_id"] for r in rows],
                    "assumption": "All 24 reference hole stacks should share cutter dimensions.",
                    "limits": "Exact measured placements, not inferred pitch or dynamic counts."}


def metrics(source):
    """Count authored scalar fields and physical/nonblank source lines."""
    tree = ast.parse(source)
    model = next(n for n in tree.body if isinstance(n, ast.ClassDef))
    return {"scalar_fields": sum(isinstance(n, ast.Assign) for n in model.body),
            "physical_lines": len(source.splitlines()),
            "nonblank_lines": sum(bool(line.strip()) for line in source.splitlines())}


def edit_diameter(source, delta=0.1):
    """One explicit controlled edit; leave cone dimensions and placements fixed."""
    pattern = r"^    reference_hole_diameter = (.+)$"
    match = re.search(pattern, source, re.M)
    if not match:
        raise ValueError("Missing shared hole diameter")
    old = ast.literal_eval(match[1])
    new = old + delta
    return re.sub(pattern, f"    reference_hole_diameter = {new!r}", source, count=1, flags=re.M), old, new
