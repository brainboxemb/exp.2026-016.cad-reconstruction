"""Materialize one immutable native input and launch native experiment."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
from urllib.request import urlopen
import yaml
from cases import materialize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', action='append', dest='cases')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    deps = yaml.safe_load((root / "dependencies.repos").read_text())["repositories"]
    for name, spec in deps.items():
        path = root / "ext" / name
        sha = subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"], text=True).strip()
        if sha != spec["version"] or subprocess.check_output(["git","-C",str(path),"status","--porcelain"], text=True).strip():
            raise ValueError(f"External checkout is not the clean pinned revision: {name}")
    config = yaml.safe_load((root / "runtime.yml").read_text())["solidcraft"]
    selected = args.cases or ["wall-hook", "center-coupler", "middle-coupler-historical"]
    available = {p.stem:p for p in (root/"cases").glob("*.json")}
    if len(set(selected)) != len(selected) or not set(selected) <= available.keys():
        raise ValueError("Unknown or duplicate case selection")
    for name in selected:
        materialize(available[name],root/"build"/name,lambda url:urlopen(url,timeout=120).read())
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
        'python -m pip install --target /tmp/recon /output/wheels/*.whl rtree==1.4.1 && '
        'PYTHONPATH=/tmp/recon python -m unittest discover -s /project/tests/native -v && '
        'status=0; for name do PYTHONPATH=/tmp/recon python /project/modules/experiment/native.py "/output/$name" "/output/$name/case.json" || status=1; done; exit $status',
        "reconstruction", *selected]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
