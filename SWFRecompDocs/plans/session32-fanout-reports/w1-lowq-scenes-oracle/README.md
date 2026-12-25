# lowq_static_text: static text and placed AVM1 fields at quality LOW

- **ANSWERED:** the capture is in the history repo (`session32-fanout-reports/wave-1-captures/`) and is now the golden of
  `regression/lowq_static_text`. Static text rounds like a field (object, pen, outline), the text matrix's translation
  belongs to the pen, and "advanced" static text stays anti-aliased.
- **Capture wanted:** Flash Player 32 LNX, quality LOW, tick 1, stage 1180 x 640. A `--screen` capture as well as `draw()`.
- **Rows 1 to 3:** DefineText, DefineFont3, 12 / 24 / 48 px, no CSMTextSettings.
- **Rows 4 to 6:** the same text in embedded AVM1 fields (SWF 8, antiAliasType normal).
- **Row 7:** DefineText 24 px with CSMTextSettings "advanced".
- **Columns:** flat at a whole px; flat at (.4, .6); scaled (1.5, .75); rotated 20 degrees.
- **Decides:** whether static text rounds like a field (the text object, then each pen, then the outline), whether the text
  matrix's translation (40, height + 13 twips) belongs to the object or to the pen, and whether "advanced" static text stays
  anti-aliased at LOW.
- Rebuild: `python3 create_test_swf.py ruffle-tests/tests/swfs/regression/lowq_avm2_text/test.swf test.swf`.
