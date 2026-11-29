"""Materialize one immutable native input and launch native experiment."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
from urllib.request import urlopen
import yaml


def main():
    root = Path(__file__).resolve().parents[2]
    deps = yaml.safe_load((root / "dependencies.repos").read_text())["repositories"]
    for name, spec in deps.items():
        path = root / "ext" / name
        sha = subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"], text=True).strip()
        if sha != spec["version"] or subprocess.check_output(["git","-C",str(path),"status","--porcelain"], text=True).strip():
            raise ValueError(f"External checkout is not the clean pinned revision: {name}")
    config = yaml.safe_load((root / "runtime.yml").read_text())["solidcraft"]
    case_path = root / "cases/wall-hook.json"
    case = json.loads(case_path.read_text())
    folder = root / "build" / case["id"]
    (folder / "baseline").mkdir(parents=True, exist_ok=False)
    url = f"https://raw.githubusercontent.com/{case['repository']}/{case['commit']}/{case['path']}"
    data = urlopen(url, timeout=60).read()
    if hashlib.sha256(data).hexdigest() != case["sha256"]:
        raise ValueError("Source download hash mismatch")
    (folder / "baseline/model.sc").write_bytes(data)
    # Build wheels from temporary copies; setuptools may write egg-info.
    wheel_dir = root / "build" / "wheels"
    wheel_dir.mkdir()
    with tempfile.TemporaryDirectory() as work:
        for name, subdir in (("forge", "cadlib"), ("analyzer", "."), ("verification", ".")):
            source = root / "ext" / name / subdir
            copy = Path(work) / name
            shutil.copytree(source, copy, ignore=shutil.ignore_patterns(".git", "build", "__pycache__", "*.egg-info"))
            subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-deps", "--wheel-dir", str(wheel_dir), str(copy)], check=True)
    image = config["image"]
    subprocess.run(["docker","pull",image], check=True)
    # Use installed pinned packages, never import target-model source.
    command = ["docker","run","--rm","-v",f"{root}:/project:ro","-v",f"{root/'build'}:/output","-w","/tmp","-e","HOME=/tmp"]
    if hasattr(os,"getuid"):
        command += ["--user", f"{os.getuid()}:{os.getgid()}"]
    command += [image, "sh", "-ec",
        'python -m pip install --target /tmp/recon /output/wheels/*.whl && '
        'PYTHONPATH=/tmp/recon python /project/modules/experiment/native.py /output/wall-hook /project/cases/wall-hook.json']
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
