"""Inventory native evidence independently of converter success."""
from collections import Counter


def summarize(snapshot):
    features = snapshot["features"]
    sketches = snapshot["sketches"]
    kinds = Counter(x["summary"]["type"] for x in features)
    curve_types = Counter()
    sketch_rows = []
    for entry in sketches:
        detail = entry["detail"]
        if not detail:
            continue
        curves = Counter(c["type"] for c in detail.get("curves",[]))
        curve_types.update(curves)
        sketch_rows.append({"id":detail["id"],"name":detail["name"],
            "curve_types":dict(curves),"profiles":len(detail.get("profiles",[])),
            "constraints":len(detail.get("constraints",[])),
            "world_plane":detail.get("world_plane"),
            "arc_example":next((c for c in detail.get("curves",[]) if c["type"]=="arc"),None)})
    # Names are search evidence, not proof of a pattern. Preserve definitions
    # and counts so repeated geometry and native patterns can be distinguished.
    native_patterns = []
    mark_candidates = []
    for entry in features:
        detail = entry["detail"]
        if not detail:
            continue
        row = {"id":detail["id"],"name":detail["name"],"type":detail["type_name"],
               "suppressed":detail.get("suppressed",False),"definition":detail["definition"]}
        if "pattern" in row["type"].lower():
            native_patterns.append(row)
        name = row["name"].lower()
        if any(s in name for s in ("reference","tick","stripe","mark")):
            mark_candidates.append(row)
    return {"feature_count":len(features),"feature_types":dict(kinds),
        "sketch_count":len(sketches),"curve_types":dict(curve_types),
        "native_patterns":native_patterns,"named_mark_candidates":mark_candidates,
        "sketches":sketch_rows,"bodies":snapshot["bodies"],
        "note":"Named mark candidates are hints only; verify their geometry and state."}
