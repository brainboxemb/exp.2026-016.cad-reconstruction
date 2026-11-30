# Qualified design recognition and parametric Coupler candidate

## Evidence

[PR #11](https://github.com/brainboxemb/exp.2026-016.cad-reconstruction/pull/11), merged as `b5040f0798f4a73290b44d250ad1d7655eae747d`. [Run 22](https://github.com/brainboxemb/exp.2026-016.cad-reconstruction/actions/runs/46310705475) on exact head `61c837c7cc41802abecd24035e793f02e8fd1941`: 24 offline and two native tests passed. All three original reconstruction measurement/history and sampled surface checks passed.

[Evidence artifact](https://github.com/brainboxemb/exp.2026-016.cad-reconstruction/actions/runs/46310705475/artifacts/15329238804), SHA-256 `2f3c2fef3523e9df2b98f2806f8df2249a3b274c01d3d88950d334ee8a24c540`. Under `middle-coupler-historical/`, inspect `recognition.json`, `deterministic/model.py`, `improved/model.py`, `improved-diameter-edit/model.py`, `improvement-comparison.json`, native saves, previews and surface reports. Artifacts expire; the pinned experiment reproduces them.

## Observations

The historical model contains four repeated extrusion families with 36 member operations in total, five regular X/Z runs with 10 mm spacing, and two 24-member cylinder/cone families. The 48 primitive cutters form a contiguous alternating sequence. No clean, contiguous native rectangular-pattern replacement was established by recognition. The seam-guide's varying slices are not to be conflated with identical reference marks.

The reviewed candidate shares five dimensions across the 24 hole stacks and uses an ordinary Python loop with exact measured placements. Equal defaults alone are not proof that the original designer intended these fields to be shared.

| Measure | Deterministic | Improved |
| --- | ---: | ---: |
| Authored scalar fields | 260 | 145 |
| Physical Python lines | 952 | 725 |
| Nonblank lines | 949 | 722 |
| Native features | 176 | 176 |
| Native checks | 10/10 | 10/10 |
| Sampled surface screening (0.05 mm) | pass | pass |
| Native warning count | 14 | 14 |
| Final kernel shells | 3 | 3 |

The parameter edit changes the shared hole diameter from 3.0 to 3.1 mm. All 24 inspected native radii became 1.55 mm, volume decreased from 17571.287046958125 to 17559.788817846 mm³, and all six edit checks passed (body count, closure, shell count, feature count, volume direction and radius propagation). The other dimensions and locations were fixed.

## Conclusion and boundary

A deterministic analyzer report plus a reviewed authoring step can recover useful editable structure without changing baseline geometry/history within the qualified measurements. This experiment does not establish exact BREP equivalence, complete parametric reconstruction, native feature-count reduction, dynamic pattern counts, automatic design-intent recovery or comparative AI-provider performance. No provider inference was used. The existing source warnings are not repaired.

The bounded result is sufficient to propose transfer of the generic read-only recognition into the analyzer ([tool.cad.analyzer #20](https://github.com/brainboxemb/tool.cad.analyzer/issues/20)). Do not transfer the model-specific recipe. Further native-pattern or provider research is optional, not a prerequisite for using the proven analysis. No production changes were made here.
