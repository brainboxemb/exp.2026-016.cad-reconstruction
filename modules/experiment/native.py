"""Run one native reconstruction inside the pinned runtime."""
import json
from pathlib import Path
import sys
import time
from cad_analyzer.adapters.solidcraft import capture, sha256, write_json, check_version, run_cli
from cad_analyzer.reporting import report
from scpf import run_script
from scpf.headless import run_document
from converter import translate
from compare import compare
from prompt import prepare
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ai'))
from tasks import write_tasks


def inspect(native, folder):
    capture(native, folder / "capture")
    result = report(folder / "capture", folder / "report")
    run_cli("solidcraft-cli", ["snapshot", str(native), "--out", str(folder / "preview.png"), "--no-grid", "--no-axes"])
    return result


def main():
    folder = Path(sys.argv[1])
    case = json.loads(Path(sys.argv[2]).read_text())
    baseline = folder / "baseline"
    native = baseline / "model.sc"
    if sha256(native) != case["sha256"]:
        raise ValueError("Native baseline hash mismatch")
    version = check_version("solidcraft-cli")
    before = inspect(native, baseline)
    tasks = write_tasks(before, folder / "ai/tasks")
    print("AI_TASKS", json.dumps(tasks), flush=True)
    start = time.monotonic()
    source, mapping = translate(before)
    route = folder / "deterministic"
    route.mkdir()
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
    comparison.update(source_sha256=case["sha256"], native_version=version,
                      elapsed_seconds=round(time.monotonic()-start,3), mapped_features=len(mapping["mapped_feature_ids"]))
    write_json(route / "comparison.json", comparison)
    if sha256(native) != case["sha256"]:
        raise RuntimeError("Baseline changed")
    print("RECONSTRUCTION_RESULT", json.dumps(comparison), flush=True)
    if comparison["status"] == "blocked":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
