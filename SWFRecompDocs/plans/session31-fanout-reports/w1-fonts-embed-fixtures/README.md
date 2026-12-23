# w1-fonts-embed probes (build locally; SWFs are gitignored here, so only generators are committed)

`H` = the history repo checkout, `T` = `ruffle-tests/tests/swfs`, `F` = this directory. Every build is deterministic.

```bash
# 1. Which SWF version starts the style fallback
mkdir -p out && python3 $F/make_variants.py $T/fonts/embed_name_font_info_brute_force/test.swf out brute 9 10 11 12 13 14 15
# 2. Fields that mix a found and a missing style (SWF 8 and 15)
python3 $F/mixed_style_runs/create_test_swf.py out/mixed_v8.swf 8 && python3 $F/mixed_style_runs/create_test_swf.py out/mixed_v15.swf 15
# 3. TextLine.atomCount
python3 $F/make_atomcount_probe.py $T/avm2/textline_raw_text_length/test.swf out/atomcount.swf
# 4. SmallText textWidth ceil at SWF 6
python3 $F/make_variants.py $H/SWFRecompDocs/plans/session30-fanout-reports/w1-local-oracles/w1-rm-avm1-gnash/embeddedfont_smalltext_probe/smalltext_on.swf out smalltext_on 6
```
