**Deleting and re-ordering many properties or clips in one frame (IMPLEMENTATION, speed).**

`w2-clip-tables` made the frame loop linear except for one movie: a root that removes and attaches every clip in each frame costs 5.3 times as much at 1,600 clips as at 400 (`w2-clip-tables-report.md`, section 3 and leads 2 and 3). It lands at the moment; if `origin/master` does not hold `clipListNext` yet, merge `origin/fanout/w2-clip-tables` into your tree and say so.
1. `deleteProperty` (`object.c`) closes the gap in the property array and rebuilds the whole name table at each delete. Make a delete cost the same whatever the size. `for..in` order, `ASSetPropFlags` and every walk over `properties` rely on an array without gaps: list these walks first and choose the design from the list. A design that has to touch each of them needs a self-check build like `-DSWF_CLIP_INDEX_VERIFY`.
2. `ng_updateDisplayDepth`, `ng_swapDisplayDepths` and `ng_renameDisplayEntry` scan a list. Measure a movie that swaps the depths of every clip in one frame, then fix it if it is quadratic.
3. AVM2's dynamic properties: measure the same movie in AS3 before you touch anything.
**No graded row may move.** Measure with callgrind at 400, 1,600 and 3,200, in the three builds of `w2-clip-tables`; extend its generator `w2-clip-tables-gen.py`.
Gate: every row that deletes properties, enumerates objects or moves clips, both modes, compared by md5 with clean master; AddressSanitizer on the same rows.
Order matters more than speed here: if the exact `for..in` order after a delete and a new insert cannot be kept cheaply, say so and stop.
