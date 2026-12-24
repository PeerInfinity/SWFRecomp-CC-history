**LOW: round caps and joins in any direction (IMPLEMENTATION, with a real chance of a NO-GO).**

At LOW a stroke 4 px or wider is an outline with whole-px offsets; round caps are arcs in 45 degree steps from the leg. That fits legs at multiples of 45 degrees and misses the others: 161 wrong px over 60 end caps (`session31-fanout-reports/w3-low-curves-report.md`, "What is not explained", lists the 24 subdivisions that were worse).
The capture it asked for exists: `pre-launch-oracles/low_caps.low.lnx.png` (one 28 px leg every 7.5 degrees over the full circle, widths 6, 8, 10 and 12, both ends capped; layout in `low_caps/Test.as`; the far end is rounded to a whole px, so use the leg's real direction). The older ones: `w3-local-oracles/low-residues/joins*`.

1. Extract the cap outlines from the picture: for each of the 192 legs, which pixels beyond the butt end are painted at each end. Check first how the two ends of one leg relate (turned by 180 degrees, or mirrored with a tie rule), and which directions are exact copies of each other. That tells you in which space Flash rounds.
2. Look for the construction, not for a table: control points of the arc curves rounded to whole px (or twips, or 1/4 px) before or after they are turned by the leg's direction; an arc that starts at the leg's normal or at a fixed angle; the direction itself taken from a fixed-point sine table or from a normalised integer vector. The curve walk (`lqs_bent`)
   is known to be right to about 1 px, so compare the painted rows, and allow for the walk's own errors.
3. Then joins, with the same construction: `from_shumway/acid/acid-stroke-0` (174 px), `visual/simple_shapes/layers` (31 px at width 10), `regression/lowq_join_probe`.

Every golden named here is Flash. If no construction fits, deliver the outlines as data with what you excluded: that is a full result. Make the capture a `regression/` fixture either way. Fit on widths 6, 10 and hold 8, 12 out.
Gate: every LOW comparison (255 tests), 0 pass to fail, HIGH byte-identical. Siblings: `w1-lowq-curves` edits the curve walk in the same file; keep your edits in `lqs_join` and the cap code.
