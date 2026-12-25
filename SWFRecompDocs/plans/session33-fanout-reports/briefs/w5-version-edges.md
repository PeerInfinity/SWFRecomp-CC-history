**Why the same edge is drawn differently in a version 8 and a version 15 movie (DIAGNOSIS first, then IMPLEMENTATION, pixels).**

Three slots met the same thing from different sides:
- `w4-enlarged-bitmap-report.md`, lead 1: slanted edges of the same bitmaps and lines differ by single pixels at LOW and one sub-sample at HIGH between SWF 8 (AVM1) and SWF 15 (AVM2). Ours fits version 15.
- `w3-fill-paints-report.md`, lead 4: the gradient line of `gradient_after_bitmap`, 694 and 294 channels in AVM1, 0 in AVM2.
- `w3-morph-scan-report.md`, lead 1: ties of plain shapes in some SWF 8 movies go up, in others to even. `w1-clip-masks-report.md`, lead 1: "SWF 5 rounds up" in `lqs_add` may be the capture path. `w4-scene-subpixels` (its second report): the capture wrapper gives 9 of 16 where the movie as the projector's root gives 10.
**The first question is whether it is the version, the VM, or how the capture was taken** (pin stub that loads the movie, `--no-pin`, `direct_shot.py`, quality set by script or by the stub). Build in your first hour a small set of probe SWFs that separate these: the same shapes (slanted fills, slanted and curved strokes with exact ties, one gradient line) as SWF 5, 6, 8, 9 (AVM1), 9 and 15 (AVM2), each once with the quality set in its own first frame and once without.
Push them with an interim report under "LOCAL ORACLE REQUESTS", with the capture modes you want for each; the answers come to `wave-5-captures/w5-version-edges/`.
Then: one rule, in `lqs_*` and `hqs_*` alike, that fits all captures. If a golden of ours was taken in a way that shifts it, say which, and what the right one would be. Never raise a limit.
Siblings: `w4-scene-subpixels` (`hqs_*`, still delivering; keep your edits in small functions and merge master before you finish).
