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

## Small AI tasks

See [provider and task design](docs/ai-providers.md). The native run also writes build/wall-hook/ai/tasks/*/task.json and prompt.md for bounded parameter-grouping questions. These are generated without calling AI. Select a provider and model in ai.yml and explicitly enable it. Example manual exchange:

```sh
# Paste a generated prompt.md into ChatGPT, then save its JSON reply.
python modules/ai/ask.py --task build/wall-hook/ai/tasks/holefeature/task.json --reply reply.json --out build/manual-hole-proposal.json
```

For Ollama, set provider: ollama and a local model in ai.yml; omit --reply. The same validated output contract applies. One task per command, no automatic retries. See [Wall Hook results](docs/results/001-wall-hook.md) for the deterministic baseline.

## Multiple native cases

The default experiment includes Wall Hook, Center Coupler and historical Middle Coupler with reference markings (all required measurement passes). `python modules/experiment/run.py --case center-coupler` selects one case. Use a fresh build directory. Each case has an immutable catalog source and verified hash in cases/. The historical save has confirmed reference markings, but is not a proven same-model toggle pair. See [Coupler baseline results](docs/results/002-couplers.md). Read coverage.json and deterministic/comparison.json for actual evidence; Any unsupported or different result for a qualified case fails the gate.

Each passing native reconstruction now exports baseline/model.stl and deterministic/model.stl with the same chord tolerance. Read deterministic/surface-comparison.json for independent bidirectional point-to-triangle distances. This additional sampled test is experimental and separately reported; native history checks remain required. See [design](docs/design.md) for tolerances and limitations.

## Design recognition report

Each case now writes `build/<case>/recognition.json` before reconstruction. It groups translated line/arc sketch-extrusions and same-shape primitive cuts/joins by measured dimensions, operation and target, then reports axis-aligned runs of at least three equally spaced placements. The grouping uses six-decimal rounding in millimetres and is a hypothesis, not a proof of equivalence. Placement midpoint is not proof of reflected shape symmetry. Equal parameter values are candidates only; literal parameter-name references are reported, not reconstructed expressions.

Clean contiguous primitive runs get a fixed-count public Forge rectangular-pattern proposal; sketch runs, intervening history and warnings require review. The analysis does not rewrite models or call AI. Review the historical Coupler report first; select only useful improvements for a controlled Forge edit, and compare the actual replay and parameter behavior. Do not spend time on additional recognition algorithms unless the observed report needs them.
