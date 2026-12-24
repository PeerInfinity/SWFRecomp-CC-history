# Flash Player 32 answers (Linux, 2026-12-23), against our build of `6c04945a8`

| request | Flash | ours | action |
|---|---|---|---|
| 1 `pen_rounding`, trace | every method rounds to the nearest twip, half twips to the even one | same for all methods, ellipse included | proven |
| 1, curve bounds | `cubicCurveTo` bounds are much tighter than ours (anchor 0.0125: h = 11.55, ours 20; control: x = -10, ours -20); `curveTo` differs by one twip in 6 of 28 lines | the control-point box | fix |
| 1, number format | sizes keep the binary noise (`w=10.000000000000002`) | rounded | low value |
| 1, image | | 372 channels over 8 | open |
| 2 `rotation3d` | `rotationX`, `rotationY`, `scaleZ` are stored, not wrapped, build a Matrix3D (even for 0 or NaN) and change width and height through the perspective; `rotationZ` sizes are whole pixels (30 degrees: 14 x 14); Infinity is kept and gives a NaN matrix | X, Y and scaleZ ignored; rotationZ size 13.65; Infinity reads 0 | fix, 43 lines |
| 3 `thick_curve_paint` | see the image | 28,166 channels over 8 | the circle's hole, open |
| 4 `avm1_thick_stroke` | AVM1 has the hole too, painted and in `hitTest` (square 120, circle 120), and the hit box ends sit elsewhere | no hole | fix |
| 5 `pixel_dissolve` | `n = 0` returns another seed (0 gives 3, 7 gives 7); 2x2 areas visit their pixels in another order; 14 of 119 lines | see `pixel_dissolve.lnx.txt` | fix |
