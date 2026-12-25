**Make Flash's HIGH scan cheap enough for real-time builds (IMPLEMENTATION, speed; no picture may move).**

Start: `session32-fanout-reports/w4-high-raster-report.md` ("Decision for the coordinator", Lead 4). `hqs_*` in `render_webgpu.c` draws one rectangle per run of equal coverage: about 10 times the vertices of the triangles for large shapes, and 14 (`HIGH_SCAN=2`) to 26 ms (`=1`) of CPU per frame for 300 moving shapes against 2.0 ms with the scan off.
Goal: 300 moving shapes at 4 ms or less, and a static scene with at most twice the vertices of the triangles. If you cannot reach it, a table that says where the time goes is a full deliverable.

Leads, in the order I would try them; measure each alone:
1. **Profile first** (callgrind on both scenes of that report; rebuild its movies): span generation, sorting in `hqs_compose`, coverage counting, colour averaging, vertex writing, hashing in `hqs_hash_place`.
2. **Interior as triangles or tall rectangles, edge as runs.** Merge full-coverage runs of equal x range over rows, or draw the fully covered inside from the shape's own triangles and only the edge pixels as runs. Mind translucent fills: no pixel may be painted twice.
3. **Smaller vertices:** a run is four small integers and a colour. A storage buffer that the vertex shader expands would cut 6 vertices of 16 bytes to one record. Keep the off path unchanged.
4. **Reuse under translation:** a shape that moves by whole 1/4 px steps has the same scan. The kept vertices (`hqs_kept`) are keyed by the whole matrix; key them by the matrix without its whole-pixel part and add an offset at draw time. Check the ties on held-out positions before you trust it.
5. The scan itself: an active edge list instead of all segments per row, fixed point instead of doubles, no sort where the order is known.

`HIGH_SCAN=1` must give the same pictures as now, by md5, on every HIGH row (about 385); so must `=2` where it does today. Real-time builds stay at 0: turning it on is the maintainer's decision, after a real-GPU timing that the coordinator makes. For that timing, deliver the two benchmark SWFs and one line each saying what to build (`-DHIGH_SCAN=0/2`), and check that a browser configuration at least passes `-fsyntax-only`.
Report CPU ms per frame, instructions, vertices, bytes uploaded: off, before, after.
Siblings in `render_webgpu.c`: `w1-high-loaded-fills` (which shapes reach `hqs_restage`), `w1-high-masks` (`render_webgpu_begin_clip_mask`), `w1-high-curves` (`lqs_*` curves and joins), `w1-gpu-uploads` (buffer uploads at the end of a pass). You own the inside of `hqs_compose`, `hqs_paint_run`, `hqs_rect`, `hqs_kept` and the vertex format of the scan.
