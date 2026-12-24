# Flash Player 32 answers to w3-3d-queries (Linux, HIGH, 2026-12-24)

Captured, not analysed: `turned_container.lnx.txt` (trace) and `cubic_split.lnx.png` (picture). Compiled with the Flex SDK's `mxmlc -target-player=11.1` (SWF 14).
Compare with ours after `w3-3d-queries` lands. The trace shows that a turned container DOES find its flat child by `hitTestPoint` (18 to 23 of the grid's points).
