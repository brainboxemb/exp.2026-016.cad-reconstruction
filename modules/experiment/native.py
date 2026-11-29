"""Run one native reconstruction inside the pinned runtime."""
import json
from pathlib import Path
import sys
import time
from cad_analyzer.adapters.solidcraft import capture, sha256, write_json, check_version, run_cli
from cad_analyzer.reporting import report
from scpf import run_script
from scpf.headless import run_document
from converter import translate, Unsupported
from coverage import summarize
from compare import compare
from surface import measure, export_stl, compare_surfaces, load_mesh
from recognition import analyze
from improvement import author, metrics, edit_diameter
from prompt import prepare
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ai'))
from tasks import write_tasks


def inspect(native, folder):
    capture(native, folder / "capture")
    result = report(folder / "capture", folder / "report")
    run_cli("solidcraft-cli", ["snapshot", str(native), "--out", str(folder / "preview.png"), "--no-grid", "--no-axes"])
    return result


def replay_candidate(source, folder):
    folder.mkdir()
    model = folder / "model.py"
    model.write_text(source, encoding="utf-8")
    compiled = run_script(model)
    write_json(folder / "compiled.json", compiled)
    run_document(compiled, save=folder / "model.sc", results_out=folder / "results.json",
                 replay_log_out=folder / "replay-log.json")
    return inspect(folder / "model.sc", folder)


def qualify_improvement(before, baseline, source, recognition, folder):
    """Qualify one authored candidate separately from the baseline gate."""
    result = {"status": "blocked"}
    try:
        candidate, assumptions = author(source, recognition)
        improved = folder / "improved"
        after = replay_candidate(candidate, improved)
        result.update(
            assumptions=assumptions, baseline_metrics=metrics(source),
            candidate_metrics=metrics(candidate),
            native_feature_counts={"source": len(before["features"]),
                                   "candidate": len(after["features"])},
            native_comparison=compare(before, after),
        )
        mesh, response = export_stl(improved / "model.sc", improved, run_cli)
        surface = compare_surfaces(load_mesh(baseline / "model.stl"), load_mesh(mesh))
        surface["candidate_export"] = response
        write_json(improved / "surface-comparison.json", surface)
        result["surface_status"] = surface["status"]
        if result["native_comparison"]["status"] != "pass" or surface["status"] != "pass":
            result["status"] = "different"
        else:
            edited, old, new = edit_diameter(candidate)
            edited_report = replay_candidate(edited, folder / "improved-diameter-edit")
            params = {p["name"]: p for p in edited_report["parameters"]}
            tail = [e["detail"] for e in edited_report["features"][-48:]]
            radius_values = [params[i["param"]]["value"] for d in tail
                             if d["type_name"] == "CylinderFeature"
                             for i in d["inputs"] if i["label"] == "Radius"]
            a, b = after["bodies"][0], edited_report["bodies"][0]
            edit_checks = {
                "all_24_radii_follow_parameter": len(radius_values) == 24 and
                    all(abs(v - new/2) < 1e-8 for v in radius_values),
                "body_count_unchanged": len(edited_report["bodies"]) == len(after["bodies"]),
                "closed_body": b["closed"] is True,
                "shell_count_unchanged": a["kernel"]["shells"] == b["kernel"]["shells"],
                "volume_decreases": b["volume_mm3"] < a["volume_mm3"],
                "feature_count_unchanged": len(edited_report["features"]) == len(after["features"]),
            }
            result["parameter_edit"] = {"old_diameter_mm": old, "new_diameter_mm": new,
                "checks": edit_checks, "observed_radii_mm": radius_values,
                "volume_before_mm3": a["volume_mm3"], "volume_after_mm3": b["volume_mm3"]}
            result["status"] = "pass" if all(edit_checks.values()) else "different"
    except Exception as exc:
        result.update(status="blocked", error=f"{type(exc).__name__}: {exc}")
    write_json(folder / "improvement-comparison.json", result)
    print("IMPROVEMENT_RESULT", json.dumps(result), flush=True)


def main():
    folder = Path(sys.argv[1])
    case = json.loads(Path(sys.argv[2]).read_text())
    baseline = folder / "baseline"
    native = baseline / "model.sc"
    if sha256(native) != case["sha256"]:
        raise ValueError("Native baseline hash mismatch")
    version = check_version("solidcraft-cli")
    before = inspect(native, baseline)
    coverage = summarize(before)
    write_json(folder / "coverage.json", coverage)
    print("CASE_COVERAGE", case["id"], json.dumps({k:coverage[k] for k in ("feature_count","feature_types","sketch_count","curve_types")}), "patterns",len(coverage["native_patterns"]),"mark candidates",len(coverage["named_mark_candidates"]),flush=True)
    recognition = analyze(before)
    write_json(folder / "recognition.json", recognition)
    print("DESIGN_RECOGNITION", case["id"], json.dumps({
        "groups": [{"kind": g["kind"], "members": len(g["members"]),
                    "runs": g["regular_runs"]} for g in recognition["groups"]],
        "skipped": recognition["skipped"],
    }), flush=True)
    tasks = write_tasks(before, folder / "ai/tasks")
    print("AI_TASKS", json.dumps(tasks), flush=True)
    start = time.monotonic()
    route = folder / "deterministic"
    route.mkdir()
    try:
        source, mapping = translate(before)
    except Unsupported as exc:
        result = {"status":"unsupported","case":case["id"],"reason":str(exc),"source_sha256":case["sha256"],"native_version":version}
        write_json(route / "comparison.json",result)
        prepare((baseline / "report/design-context.md").read_text(encoding="utf-8"), "", folder / "ai")
        if sha256(native) != case["sha256"]:
            raise RuntimeError("Baseline changed")
        print("RECONSTRUCTION_RESULT",json.dumps(result),flush=True)
        if case.get("mode","gate") == "gate":
            raise SystemExit(1)
        return
    model = route / "model.py"
    model.write_text(source, encoding="utf-8")
    write_json(route / "mapping.json", mapping)
    prepare((baseline / "report/design-context.md").read_text(encoding="utf-8"), source, folder / "ai")
    try:
        compiled = run_script(model)
        write_json(route / "compiled.json", compiled)
        run_document(compiled, save=route / "model.sc", results_out=route / "results.json",
                     replay_log_out=route / "replay-log.json")
        after = inspect(route / "model.sc", route)
        comparison = compare(before, after)
    except Exception as exc:
        comparison = {"status": "blocked", "error": f"{type(exc).__name__}: {exc}"}
    comparison.update(case=case["id"], source_sha256=case["sha256"], native_version=version,
                      elapsed_seconds=round(time.monotonic()-start,3), mapped_features=len(mapping["mapped_feature_ids"]))
    write_json(route / "comparison.json", comparison)
    if sha256(native) != case["sha256"]:
        raise RuntimeError("Baseline changed")
    print("RECONSTRUCTION_RESULT", json.dumps(comparison), flush=True)
    if comparison["status"] == "pass":
        surface = measure(baseline, route, run_cli)
        write_json(route / "surface-comparison.json", surface)
        print("SURFACE_RESULT", case["id"], json.dumps({k:surface[k] for k in ("status","source_to_candidate","candidate_to_source")}), flush=True)
        if case["id"] == "middle-coupler-historical" and surface["status"] == "pass":
            qualify_improvement(before, baseline, source, recognition, folder)
        if sha256(native) != case["sha256"]:
            raise RuntimeError("Baseline changed during mesh export or improvement")
    if comparison["status"] == "blocked" or (case.get("mode","gate") == "gate" and comparison["status"] != "pass"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
