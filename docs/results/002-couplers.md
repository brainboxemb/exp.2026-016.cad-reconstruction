# Deterministic Coupler baseline

[PR #7](https://github.com/brainboxemb/exp.2026-016.cad-reconstruction/pull/7), merged as 7590106d067bfc4b3e0d598113fa8c06bf379033. Qualification [run 46306336451](https://github.com/brainboxemb/exp.2026-016.cad-reconstruction/actions/runs/46306336451), head 66bc16df129fc19559abc59fe1a3f85de7d169a6, [complete evidence artifact](https://github.com/brainboxemb/exp.2026-016.cad-reconstruction/actions/runs/46306336451/artifacts/15328211442). Sixteen offline tests passed. No AI inference and no original target Forge source were used.

| Measure | Wall Hook | Center Coupler | Historical Middle with markings |
| --- | ---: | ---: | ---: |
| Mapped native steps | 12 | 30 | 176 |
| Sketches | 2 | 10 | 58 |
| Native pattern features | 0 | 1 | 0 |
| Original volume (mm³) | 10142.262488640552 | 17799.057468969786 | 17571.28455584011 |
| Reconstructed volume (mm³) | 10142.262488640552 | 17799.051094854727 | 17571.287046958125 |
| Absolute volume delta (mm³) | 0 | 0.006374115059 | 0.002491118015 |
| Original area (mm²) | 4646.092650563439 | 12408.873850379703 | 12742.836459845601 |
| Reconstructed area (mm²) | 4646.092650563439 | 12408.865756767727 | 12742.840494103742 |
| Original / reconstructed shells | 1 / 1 | 3 / 3 | 3 / 3 |
| Matched source warnings | 0 | 2 | 14 |
| Measurement/history checks passed | 10/10 | 10/10 | 10/10 |
| Translation/compile/replay/inspection (s) | 6.850 | 6.800 | 32.505 |

Volume and area tolerances are 0.01 mm³ and 0.01 mm²; bounds and center of mass use 0.001 mm. Both Couplers passed all checks, including face-type counts, ordered native feature types and warning inventory. They are distinct immutable checkpoints, not a controlled marking toggle pair.

Earlier replay failed on the second seam-guide extrusion because the union was sensitive to the reconstructed arc/plane representation. Retaining fixed native point-on-curve evidence as three-point arcs and the measured plane offset precision resolved that replay failure. Both changes were made together, so their individual causal contribution is not established.

The generated models are public Forge Python, compiled and replayed into native SolidCraft 0.50.0 models. Matching measurements do not prove complete surface equivalence or recover source configuration/parameter intent. Both original Couplers contain disconnected-join warnings and three final shells; the historical model also retains empty-cut warnings. These conditions are preserved, not repaired. The next comparison must test independent surface geometry and actual parameter edits, and separate genuine repeated marks from varying seam-guide slices.
