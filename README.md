# CAD reconstruction experiment

Compare a deterministic SolidCraft-to-Forge converter (A), a local language model with version-matched Forge knowledge (B), and a hybrid approach (C). This repository is experimental; it does not own Forge, analyzer or verification implementations.

Start with [the plan](docs/plan.md), [experiment design](docs/design.md) and [handoff](docs/handoff.md).

## Run

Install Python 3.12, Git and Docker. From a clean checkout:

```sh
python -m pip install -r requirements.txt
mkdir -p ext
vcs import --input dependencies.repos ext
python -m unittest discover -s tests -v
python modules/experiment/run.py
```

The runner uses the released Docker runtime from runtime.yml. All inputs are pinned; original Forge model source is not an experiment input. Results go to ignored build/. CI retains artifacts, including generated model.py, native measurements, replay and prompt. A negative comparison is an experiment result, not a successful reconstruction.

## Local AI

The deterministic run prepares build/wall-hook/ai/prompt.md from the analyzer context and the exact installed Forge documentation. Run Ollama locally with a model of your choice:

```sh
python modules/local_ai/ask.py --model YOUR_LOCAL_MODEL --prompt build/wall-hook/ai/prompt.md --out build/wall-hook/ai/response.json
```

The response is a proposal only. Review any generated Python before running it; no AI-generated code is executed automatically. No model is downloaded by CI.
