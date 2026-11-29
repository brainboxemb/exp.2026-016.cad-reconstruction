# First deterministic Wall Hook run

Run [46302353936](https://github.com/brainboxemb/exp.2026-016.cad-reconstruction/actions/runs/46302353936), source commit bec6e1ed67a6425f01b620b6b66ad9b3f065b838. Native runtime SolidCraft 0.50.0. All 12 features compiled and replayed; one closed body with matching bounds and ordered feature types. Status: **different**, not qualified.

| Measure | Native | Reconstructed |
| --- | ---: | ---: |
| Volume (mm³) | 10142.262488640552 | 10077.088351755681 |
| Surface area (mm²) | 4646.092650563439 | 4691.59918701225 |
| Cone faces | 28 | 27 |
| Cylinder faces | 16 | 16 |
| Plane faces | 38 | 40 |

The saved native candidate definition revealed a cylinder placement mismatch. The native base was [6, 0, 17], while the generated definition used -height/2 + 6 along X (evaluates to -7). The public Shape.at() defaults to Anchor.CENTER even when the primitive constructor specifies another anchor. Fix the generic translator to pass the axial anchor to at(), with an offline test. This is a diagnosed translation error, not a Forge defect. Re-run before claiming a pass.

Evidence: [artifact 15325654893](https://github.com/brainboxemb/exp.2026-016.cad-reconstruction/actions/runs/46302353936/artifacts/15325654893). No original Forge model source was used.

## Corrected deterministic baseline

Run [46302553592](https://github.com/brainboxemb/exp.2026-016.cad-reconstruction/actions/runs/46302553592), commit 0c7cb87ebcc402193305f7810714e2c7274e6fc3. Three offline tests passed. After explicitly selecting the cylinder base anchor in at(), the fresh native replay passed all eight measurement/history checks: one closed body, identical bounds, volume 10142.262488640552 mm³, area 4646.092650563439 mm², center of mass, face-type counts and all 12 ordered feature types. Measured translation/compile/replay/inspection time 6.243 seconds (not checkout/build/runtime setup). [Complete run evidence](https://github.com/brainboxemb/exp.2026-016.cad-reconstruction/actions/runs/46302553592/artifacts/15326154346).

This is a deterministic baseline measurement pass. No AI inference was used. Exact shape equivalence and editable design-intent recovery remain unqualified; independent feature parameters, literal sketch coordinates and fixed edge picks remain in the generated source.
