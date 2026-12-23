# ASnative asin(0.3) (coordinator, 2026-12-23)

Windows FP32 matches the ASnative-v5 and -v8 goldens exactly. Linux FP32 (pinned and unpinned) prints `...398` for asin(0.3), like ours, and counts `valueOf`
25 times where the golden has 26. WIN and LNX differ, so there is no flash_fixes entry. The four rows stay HOLD: the golden is Windows-only.
