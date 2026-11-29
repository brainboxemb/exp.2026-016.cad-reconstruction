"""Run one explicit manual or local Ollama task; never execute AI output."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen
import yaml
from tasks import prompt, validate_task, validate


def load_config(path):
    c = yaml.safe_load(Path(path).read_text(encoding="utf-8"))["ai"]
    if c.get("enabled") is not True:
        raise ValueError("AI is disabled; explicitly enable in ai.yml")
    if c.get("provider") not in ("manual","ollama"):
        raise ValueError("Only manual and Ollama providers are implemented")
    if not isinstance(c.get("model"),str) or not c["model"].strip():
        raise ValueError("Specify a model identity")
    limits = c["limits"]
    if limits.get("allow_paid") is not False or type(limits.get("max_requests")) is not int or limits["max_requests"] != 1:
        raise ValueError("This experiment allows one request per invocation, no paid providers")
    if type(limits.get("max_prompt_chars")) is not int or not 1 <= limits["max_prompt_chars"] <= 16000:
        raise ValueError("Invalid prompt limit")
    if c["provider"] == "ollama" and (":cloud" in c["model"].lower() or "-cloud" in c["model"].lower()):
        raise ValueError("Use a local-only model")
    return c


def ask(task, config, reply=None):
    validate_task(task)
    text = prompt(task)
    if len(text) > config["limits"]["max_prompt_chars"]:
        raise ValueError("Prompt exceeds configured limit")
    start = time.monotonic()
    raw = None
    if config["provider"] == "manual":
        if reply is None:
            raise ValueError("Save the manual JSON reply and pass --reply")
        answer = Path(reply).read_text(encoding="utf-8")
        count = None
    else:
        if reply is not None:
            raise ValueError("--reply is only for manual exchange")
        payload = {"model":config["model"],"messages":[{"role":"user","content":text}],
                   "stream":False,"format":"json","options":{"temperature":config["temperature"]}}
        request = Request("http://127.0.0.1:11434/api/chat",data=json.dumps(payload).encode(),
                          headers={"Content-Type":"application/json"})
        with urlopen(request,timeout=600) as response:
            raw = json.load(response)
        answer = raw["message"]["content"]
        count = 1
    proposal = validate(task, json.loads(answer))
    return {"schema":"ai-proposal/1","task":task,"provider":config["provider"],"model":config["model"],
            "prompt_sha256":hashlib.sha256(text.encode()).hexdigest(),"prompt_chars":len(text),
            "answer_chars":len(answer),"api_requests":count,
            "elapsed_seconds":round(time.monotonic()-start,3) if count else None,
            "raw_provider_response":raw,"raw_answer":answer,"proposal":proposal,
            "status":"unreviewed","geometry_verified":False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, default=Path("ai.yml"))
    p.add_argument("--task", type=Path, required=True)
    p.add_argument("--reply", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    if a.out.exists():
        p.error("Choose a fresh output path; retain prior evidence")
    result = ask(json.loads(a.task.read_text(encoding="utf-8")),load_config(a.config),a.reply)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print("Validated proposal saved for human review; no CAD changes applied.")


if __name__ == "__main__":
    main()
