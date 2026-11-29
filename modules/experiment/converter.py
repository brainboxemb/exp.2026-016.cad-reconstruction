"""Bounded deterministic translation of normalized native history to public SCPF."""
from math import isfinite


class Unsupported(ValueError):
    pass


def number(value):
    if type(value) not in (int, float) or not isfinite(value):
        raise Unsupported(f"Not a finite numeric value: {value!r}")
    return value


def vector(value, n):
    if not isinstance(value, (list, tuple)) or len(value) != n:
        raise Unsupported("Invalid vector")
    return tuple(number(x) for x in value)


def polygon(sketch):
    """Walk connected curve identities, not arbitrary point-list order."""
    profiles = sketch["profiles"]
    if len(profiles) != 1 or profiles[0].get("holes"):
        raise Unsupported("Expected one simple closed region")
    curves = sketch["curves"]
    if not curves or any(c["type"] != "line" or c.get("construction") for c in curves):
        raise Unsupported("Only closed straight-line profiles are supported")
    if set(profiles[0]["curves"]) != {c["id"] for c in curves}:
        raise Unsupported("Unmatched profile curves")
    by_start = {c["start"]: c for c in curves}
    if len(by_start) != len(curves):
        raise Unsupported("Branched curve loop")
    start = curves[0]["start"]
    current = start
    points = []
    visited = set()
    for _ in curves:
        if current not in by_start or current in visited:
            raise Unsupported("Disconnected curve loop")
        visited.add(current)
        c = by_start[current]
        points.append(vector(c["start_at"], 2))
        nxt = by_start.get(c["end"])
        if nxt is None or vector(c["end_at"], 2) != vector(nxt["start_at"], 2):
            raise Unsupported("Inconsistent curve endpoints")
        current = c["end"]
    if current != start or len(points) < 3 or len(set(points)) != len(points):
        raise Unsupported("Not a single closed polygon")
    return points


def translate(snapshot):
    if snapshot.get("schema") != "snapshot/0.1" or snapshot["document"]["units"] != "mm":
        raise Unsupported("Unsupported snapshot schema/units")
    history = snapshot["features"]
    if snapshot["document"]["marker"] != len(history) or len(snapshot["bodies"]) != 1:
        raise Unsupported("Only one body and complete active history")
    params = {p["name"]: p for p in snapshot["parameters"]}
    sketches = {s["detail"]["id"]: s["detail"] for s in snapshot["sketches"]}
    fields, lines, mapped = [], [], []
    pending = {}
    body = None
    component = None

    def scalar(detail, label, factor=1):
        inputs = [p for p in detail["inputs"] if p["label"] == label]
        if len(inputs) != 1:
            raise Unsupported(f"Missing unambiguous {label}")
        native = params[inputs[0]["param"]]
        if native.get("error"):
            raise Unsupported("Unresolved feature parameter")
        value = number(native["value"]) * factor
        # Independent editable defaults; native expression dependencies are not reconstructed.
        name = f"f{detail['id']}_{label.lower().replace(' ', '_')}"
        fields.append(f"    {name} = {value!r}")
        return "self." + name

    def append(detail, statement):
        lines.append(f"        # Native feature {detail['id']}: {detail['type_name']}")
        lines.extend("        " + row for row in statement.splitlines())
        mapped.append(detail["id"])

    def target_ok(d):
        targets = d.get("targets", d.get("participants", [d.get("body")]))
        if body is None or targets != [body]:
            raise Unsupported("Ambiguous or unsupported body target")

    for item in history:
        detail = item["detail"]
        if not detail or detail.get("suppressed") or detail.get("rolled_back") or detail.get("error") or detail.get("warning"):
            raise Unsupported("Inactive or unhealthy feature")
        d = detail["definition"]
        kind = detail["type_name"]
        if component is None:
            component = d["component"]
        if component != d["component"]:
            raise Unsupported("Multiple feature components")
        if kind == "Sketch":
            s = sketches[detail["id"]]
            plane = d["plane"]
            frames = {"XY": ([1,0,0],[0,1,0]), "XZ": ([1,0,0],[0,0,-1])}
            if plane.get("type") != "origin" or plane.get("name") not in frames:
                raise Unsupported("Only qualified origin-plane frames")
            frame = s["world_plane"]
            x, y = frames[plane["name"]]
            if frame["origin"] != [0,0,0] or frame["x_dir"] != x or frame["y_dir"] != y:
                raise Unsupported("Unexpected native sketch frame")
            pending[detail["id"]] = (detail, plane["name"], polygon(s))
            continue
        if kind == "ExtrudeFeature":
            if d["profiles"] != {"type":"all"} or d["sketch"] not in pending:
                raise Unsupported("Unsupported extrusion profile selection")
            sk, plane, points = pending.pop(d["sketch"])
            if d["extent"]["direction"] not in ("positive", "negative", "symmetric"):
                raise Unsupported("Unsupported extrusion direction")
            distance = scalar(detail, "Distance")
            direction = d["extent"]["direction"]
            sym = direction == "symmetric"
            if sym and d["extent"].get("convention") != "total_distance":
                raise Unsupported("Unknown symmetric distance convention")
            if direction == "negative":
                distance = "-" + distance
            append(sk, f"with Sketch(name={sk['name']!r}, plane={plane!r}) as s{sk['id']}:\n"
                       f"    s{sk['id']}.add(Polygon2D({points!r}, plane={plane!r}))")
            if d["operation"] == "new_body" and body is None and len(d["body_names"]) == 1:
                body = d["body_names"][0]
                append(detail, f"body = s{sk['id']}.extrude({distance}, sym={sym})")
            elif d["operation"] == "cut":
                target_ok(d)
                append(detail, f"body = body - s{sk['id']}.extrude({distance}, sym={sym})")
            else:
                raise Unsupported("Unsupported extrusion operation")
        elif kind in ("FilletFeature", "ChamferFeature"):
            target_ok(d)
            edges = [vector(p, 3) for p in d["edges"]]
            if not edges:
                raise Unsupported("Empty edge selection")
            if kind == "FilletFeature":
                if d.get("turn", "auto") != "auto":
                    raise Unsupported("Unsupported fillet turn")
                append(detail, f"body = body.fillet({scalar(detail, 'Radius')}, edges={edges!r})")
            else:
                if "distance2" in d:
                    raise Unsupported("Asymmetric chamfer")
                append(detail, f"body = body.chamfer({scalar(detail, 'Distance')}, edges={edges!r})")
        elif kind == "CylinderFeature":
            target_ok(d)
            if d["operation"] != "cut":
                raise Unsupported("Only cylinder cuts")
            axis = vector(d["axis"], 3)
            axes = {(1,0,0):("X","LEFT"), (0,1,0):("Y","FRONT"), (0,0,1):("Z","BOTTOM")}
            if axis not in axes:
                raise Unsupported("Unsupported cylinder axis")
            a, anchor = axes[axis]
            pos = vector(d["base"], 3)
            diameter, height = scalar(detail, "Radius", 2), scalar(detail, "Height")
            coords = ", ".join(repr(x) for x in pos)
            append(detail, f"body = body - Cylinder(d={diameter}, h={height}, axis=Axis.{a}).at({coords}, anchor=Anchor.{anchor})")
        elif kind == "HoleFeature":
            target_ok(d)
            pos, direction = vector(d["position"], 3), vector(d["direction"], 3)
            args = f"d={scalar(detail, 'Diameter')}, depth={scalar(detail, 'Depth')}, direction={direction!r}"
            h = d["hole"]["type"]
            if h == "countersink":
                args += f", countersink_d={scalar(detail, 'Countersink diameter')}, countersink_angle={scalar(detail, 'Countersink angle')}"
                constructor = "CountersinkHole"
            elif h == "simple":
                constructor = "Hole"
            else:
                raise Unsupported(f"Unsupported hole type: {h}")
            append(detail, f"body = body - {constructor}({args}).at{pos!r}")
        else:
            raise Unsupported(f"Unsupported native feature {detail['id']}: {kind}")
    if pending or body is None or mapped != [x["detail"]["id"] for x in history]:
        raise Unsupported("Unconsumed or reordered history")
    # Reject non-identity or multiple occurrences rather than losing assembly transforms.
    components = snapshot["components"]
    children = [c for item in components for c in item.get("children", [])]
    identity = [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
    if len(children) > 1 or any(c["transform"] != identity for c in children):
        raise Unsupported("Assembly placement not supported")
    source = "\n".join([
        '"""Generated from native evidence; independent editable feature values, not recovered design intent."""',
        "from scpf import Sketch, Polygon2D, Cylinder, Anchor, Axis, Hole, CountersinkHole",
        "", "class Reconstructed:", *fields, "", "    def build(self):", *lines, "        return body", "", "Reconstructed()", ""
    ])
    return source, {"mapped_feature_ids": mapped, "limitations": [
        "Original constraints, expression dependencies and semantic parameter sharing are not reconstructed.",
        "Sketch coordinates and native edge picks are fixed; downstream edits are not qualified.",
        "Single body only; source component name and occurrence identity are not recovered."
    ]}
