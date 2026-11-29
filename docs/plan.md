# Reconstruction plan

Canonical unfinished work on main. Completed measurements live in docs/results/, not here.

## Finish the experiment

- #10 / #5: run the bounded deterministic recognition pass on all three immutable baselines. Review the historical Middle Coupler evidence; distinguish repeated reference cuts and cone stacks from varying seam-guide slices. Extend recognition only if needed for the concrete reconstruction.
- #10 / #3: deliver an actual improved public Forge `model.py` for the historical Coupler, authored from analyzer evidence and pinned Forge documentation (not the original target Forge code). AI-assisted authoring is allowed; a fully automatic generator is not required. Use meaningful shared dimensions and native patterns where supported. Keep the deterministic reconstruction unchanged.
- Compile and replay both routes with pinned externals; retain native models, previews, source, measurement and sampled surface reports. Compare parameter counts, native construction steps, source size/readability and selected dimension edits against stated intent. History equality is a baseline gate, not a requirement for the improved model. Preserve and report source warnings and any changed warning/shell behavior. A surface sample is not exact BREP equivalence.
- Keep fixed pattern counts where the public Forge API requires them. Record unsupported capabilities and remaining limitations instead of inventing raw-command workarounds.
- Conclude the experiment with measured results, actual usefulness of AI assistance, and a bounded integration recommendation. A negative result is valid.

## Production integration (after qualification and separate approval)

- Intended owner of reusable read-only recognition and reconstruction context: `brainboxemb/tool.cad.analyzer`. Integrate only qualified generic analysis findings into the normalized report and human/AI-facing `design-context.md`; preserve evidence, uncertainty and provenance. Keep the analyzer independent of Forge execution and AI providers.
- The experimental Coupler, comparisons, AI-provider trials and generated Forge implementations remain consumer evidence here. Any generic model-generation capability or missing Forge API requires its own ownership decision and approved change.
- No production edits in this experiment. Keep provider comparisons optional and bounded; no cloud integration prerequisite, no AI calls in CI, no unreviewed AI code execution.

