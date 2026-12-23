# w1-lowq-pixels answers (coordinator, 2026-12-23)
- DefineFont3 baselines at LOW round in local y through SWF 9 and in world y from SWF 10, for every alignment. The report's "justified" rule was wrong.
- A cached scrollRect crop is floored, not rounded; an uncached one is not cut to whole pixels.
Both corrections are in main-repo commit `3c688e8a5`.
