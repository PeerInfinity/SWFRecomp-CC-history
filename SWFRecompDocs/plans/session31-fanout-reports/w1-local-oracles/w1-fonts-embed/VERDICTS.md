# w1-fonts-embed answers (coordinator, 2026-12-23)
- The style fallback starts exactly at SWF 9 (`brute_v8` .. `brute_v15`).
- At SWF 8 a run in a missing style measures 0 by itself: `<b>II</b>II` = 31. Ours needs a per-run skip.
- `atomcount`: 3, as predicted.
- `smalltext_on_v6`: the width of tf1 matches; tf2 and later differ at SWF 6 and are not analysed.
