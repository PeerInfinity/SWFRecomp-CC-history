**AVM1 text: TextSnapshot, mixed style runs, SWF5 string bytes (IMPLEMENTATION, M each).**

1. **`from_gnash/misc-ming.all/TextSnapshotTest`** (-81/+81, priced M-L in session 28, bucket B15): the TextSnapshot selection API (`setSelected`, `getSelected`, `getSelectedText`, `getTextRunInfo`, `hitTestTextNearPos`,
   `findText`, `setSelectColor`) over static text. The golden is FP32. Read gnash's `TextSnapshot_as.cpp` for the argument rules and Ruffle for what it has. A selection also has a drawn highlight in Flash:
   price that, do not build it.
2. **Mixed style runs, SWF 8 and below.** FP32 (`w1-local-oracles/w1-fonts-embed/`, `mixed_v8.lnx.txt`, `VERDICTS.md`): a run whose style has no embedded font measures 0 by itself and draws nothing; from SWF 9 it
   falls back to the font's other style. Ours decides for the whole field. Give measuring and the glyph walk (`actionIterateTextFieldGlyphs`, the `ng_findEmbeddedFontId` call for each run) a per-run skip, and turn
   `w1-fonts-embed-fixtures` `mixed_v8` / `mixed_v15` into `regression/` tests with the captures as goldens. Also analyse `smalltext_on_v6.lnx.txt` (tf1 matches, tf2 and later differ at SWF 6).
3. **SWF5 strings are byte strings** (session 28 bucket B7): `from_gnash/actionscript.all/String-v5` (5 to 8 lines) and `XML-v5` (9 lines). Literals and `trace` pass bytes through, `ord`/`chr` work on
   bytes, and SWF5 `XML.load` decodes the file as cp1252. The recompiler decodes literals in `escape_c_string`. Decide how trace output of a non-ASCII byte is spelled in the golden first. Re-measure
   both rows: wave 1 changed SWF5 visibility rules. Land it only with 0 losses over every SWF5 row in avm1, from_gnash and regression (110 rows by header version).
Out of scope: device-font metrics (`TextFormat-v7/v8`, `TextFieldTest`), input-driven rows.
