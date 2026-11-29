"""Immutable native case inputs; verify source before using it."""
import hashlib
import json
from pathlib import Path
import re


def validate_case(case, name):
    if case.get("id") != name or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",name):
        raise ValueError("Invalid case identity")
    if not re.fullmatch(r"[0-9a-f]{40}",case["commit"]):
        raise ValueError("Expected immutable source commit")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",case["repository"]):
        raise ValueError("Invalid repository")
    path = Path(case["path"])
    if path.is_absolute() or ".." in path.parts or path.suffix != ".sc":
        raise ValueError("Expected native source path")
    if "sha256" not in case and "git_blob" not in case:
        raise ValueError("Source must have a pinned hash")
    if case.get("mode","gate") not in ("gate","research"):
        raise ValueError("Unknown case mode")
    return case


def verify_source(data, case):
    actual = hashlib.sha256(data).hexdigest()
    blob = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
    if ("sha256" in case and actual != case["sha256"]) or ("git_blob" in case and blob != case["git_blob"]):
        raise ValueError("Source download hash mismatch")
    return {"sha256": actual, "git_blob": blob}


def materialize(case_path, folder, fetch):
    case = validate_case(json.loads(case_path.read_text()),case_path.stem)
    url = f"https://raw.githubusercontent.com/{case['repository']}/{case['commit']}/{case['path']}"
    data = fetch(url)
    hashes = verify_source(data,case)
    (folder/"baseline").mkdir(parents=True,exist_ok=False)
    (folder/"baseline/model.sc").write_bytes(data)
    resolved = {**case, **hashes}
    (folder/"case.json").write_text(json.dumps(resolved,indent=2)+"\n")
    return resolved
