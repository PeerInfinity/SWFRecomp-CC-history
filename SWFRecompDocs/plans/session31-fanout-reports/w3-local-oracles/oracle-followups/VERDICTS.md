# Flash Player 32 answers to w3-oracle-followups (Linux, 2026-12-23)

| request | Flash | action at landing |
|---|---|---|
| 1 raw log of `avm1/form_loader_encoding_2` | the first line holds the UTF-8 file's plain bytes; Linux == Windows. The golden was converted from cp1252 as a whole afterwards | flash_fixes entry; `loadVariables` keeps the bytes |
| 2 what moves the caret after `replaceSelectedText` | the SWF version only: through 14 a caret behind the new text, from 15 the selection stays (run at 9, 10, 11, 14, 15, 38). Input and dynamic fields, on and off the stage, are the same | the input-field condition is gone |
| 3 `defaultTextFormat` after an edit | paragraph properties carry over at every version, from html or from `setTextFormat`. The next `htmlText` drops everything the edit lent, back to the default script last set; below SWF 11 the letter spacing stays (`html_reset/`) | the version test is gone, `spans_drop_lent_default` added |
| 4 buttons in a rewind | not run | open |

Corrects `w2-local-oracles/VERDICTS.md`: below SWF 11 an unfocused field inserts at the caret it had before `setSelection`, not at the selection's start.
