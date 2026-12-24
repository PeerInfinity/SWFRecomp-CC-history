# Flash Player 32 answers to w3-low-residues (Linux, quality LOW, 2026-12-24)

- **Request 1, `curves/` + `curves.low.lnx.png`** (960 x 792, black and white only): 144 isolated quadratics. Cell (col, row) is 80 x 66 px. p0 = (80 col + 40, 66 row + 2), p1 = p0 + (6, h),
  h = 4, 9, 16, 25, 36, 60; second difference A = p0 - 2c + p1 from the list `P` in `Test.as`, Ax negated in rows 6 to 11, |Ay| capped at h. The fill is closed by x = 80 col + 2, so each row's right
  end is the curve's x. The control point sits on a half px where Ax or h - Ay is odd.
- **Request 2, `joins/` + `joins.low.lnx.png`** (960 x 720): round joins and caps, widths 4 to 12 (rows), turns of 30, 45, 60, 90, 120 and 135 degrees in two opposite quadrants (columns). The other two quadrants are not covered.
- **Request 3** (LOW text without a field): not run.
- **Request 4, `<row>.low.lnx.png`**: the eight corpus rows whose move away from their golden had no Flash image. Results in the interim 8 ledger.
