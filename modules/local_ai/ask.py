"""Optional local-only Ollama experiment; never execute returned source."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", required=True)
    p.add_argument("--prompt", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    prompt = a.prompt.read_text(encoding="utf-8")
    payload = {"model": a.model, "messages": [{"role":"user","content":prompt}],
               "stream":False, "format":"json", "options":{"temperature":0}}
    start = time.monotonic()
    request = Request("http://127.0.0.1:11434/api/chat", data=json.dumps(payload).encode(),
                      headers={"Content-Type":"application/json"})
    with urlopen(request, timeout=1800) as response:
        result = json.load(response)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps({"model":a.model,"prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest(),
                                "elapsed_seconds":time.monotonic()-start,"response":result}, indent=2), encoding="utf-8")
    print("Saved proposal for review; no Python was executed.")


if __name__ == "__main__":
    main()
