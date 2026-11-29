# Experiment design

All routes start from the same immutable native checkpoint, use the same installed Forge and native SolidCraft version, and compare the resulting saved model against fresh analyzer measurements. Source hashes, compile documents, replay logs, reports and a comparison JSON are retained. The original model is not modified.

Route A is a bounded feature translator, not a reverse compiler. The first implementation accepts a single body and one active history, origin-plane single-loop straight sketches, finite all-profile new/cut extrusions, explicit edge picks for fillet/chamfer, principal-axis cylinder cuts and simple/countersink holes. Unsupported/ambiguous features stop conversion. Native feature-input values are read from evaluated parameter records, never evaluated as Python expressions. Authored scalar inputs become independent editable class fields; polygon points remain coordinates. Constraint/parameter dependencies, profile identity, assembly placement and design intent are not inferred. A generated model is a baseline candidate, not optimized source.

Compare body count, closure, bounding boxes, volume, surface area and center of mass with explicit tolerances; also record ordered feature types and face-type counts. These are strong screening measurements, not proof of full geometric equivalence. Future independent mesh or symmetric difference checks are needed before promotion.

Route B uses the native reconstruction context, installed Forge skill/topic documentation and API metadata from the pinned package; no source-model retrieval. Local Ollama is optional and user-selected. See [AI provider experiment](ai-providers.md) for small structured tasks, manual ChatGPT exchange and future explicitly qualified free-tier API adapters. Route C adds a deterministic candidate to the same context. Record model identifier, prompt, answer and latency. Review generated source before executing it. No external API or model training required.

The initial Wall Hook is taken from model-dev's immutable accepted build evidence. Download native bytes only; run a fresh inspection using the pinned analyzer.
