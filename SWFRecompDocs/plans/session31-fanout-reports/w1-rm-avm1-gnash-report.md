# s31 w1-rm-avm1-gnash: 12 rm → pass from eight small rules, and new prices for the rest of the pool

New files: `session31-fanout-reports/w1-rm-avm1-gnash-report.md`, `w1-rm-avm1-gnash-prototype.patch`
(`SWFModernRuntime/src/actionmodern/action.c`, `SWFModernRuntime/src/libswf/tag.c`; no recompiler edit).
Base: `origin/master` at `f5e4b8a4`. Upstream Ruffle `3e5914c74b8000224216487897ad394362b99487`, flash-fixes applied.
All goldens cited are Flash Player 32 recordings (upstream `known_failure` rows) unless said otherwise.

## Verdicts

| section | verdict | rows moved rm → pass | was priced | is |
|---|---|---|---|---|
| R1 SWF5 visibility: `__constructor__`, Function methods, TextField link | **GO** | `Function-v5`, `Function-v5__fp13`, `toString_valueOf-v5` | S + M | S + S |
| R2 array rules (B20a) | **GO** | `array-v5`, `array-v6`, `array-v7`, `array-v8` | M | 3 × S |
| R3 `super` start depth (B17) | **GO** (closes every `super` line, flips nothing) | none | M–L | S |
| R4 depth ranges | **GO** | `displaylist_depths_test` | M | S |
| R5 duplicate of a button is a button | **GO** | `duplicate_movie_clip_test` | M | S |
| R6 path-named CallFunction | **GO** | `callFunction_test` | unpriced | S |
| R7 dotted / mixed frame paths | **GO** | `path_format_test` | "goto-rewind family" | S |
| R8 a replaced button does not survive a rewind | **GO** | `replace_buttons1test` | M | S |
| ASnative table (`ASnative-v5..v8`) | **HOLD** | 0 of 4 possible | L | M, but one Windows-only line blocks all four rows |
| `Inheritance-v5..v8` last line | **HOLD** (disposition) | 0 | — | Flash hangs there |
| init-action order (`registerclass_test3`, `movieclip_destruction_test1`) | **HOLD**, w1-exec-order | 0 | M + M, two owners | one mechanism, M–L |
| `levels`, `Transform-v8`, `BitmapData-v8` | **HOLD** | 0 | M | M |

**Priced losses: none.** 12 rows moved rm → pass (11 main rows and one variant row) and no row moved down, over 1,055
graded rows.

## Prototype sections

Every section stands alone and can land separately.

### R1. SWF5 visibility (B6 and Function-v5)

Rule: `new F` always stores `__constructor__`, with the SWF6 visibility flag (0x80). In SWF5 a function's `__proto__`
link and `TextField.prototype`'s own `__proto__` link are hidden, so nothing is inherited through them.

- `avm1StampInstanceCtor`: the one helper, used at 4 `new` sites (`actionNewObject` ×1, `actionNewMethod` ×3).
- `avm1FuncInheritedMethodHiddenV5`: the FUNCTION arm of `actionCallMethod`. `f.toString()` is a call of undefined.
- `tfHideProtoLinkV5` (called in `initTextFieldPrototype`) and `objValueOfHiddenV5` (`objectCallValueOf`,
  `objectToPrimitive`). These replace the hand-made own `toString` returning `[type Object]` that `new TextField` installed.
- Pins: `Function.as:689,719`, `Object.as:151-156`, `toString_valueOf.as:306-336`.
- Inference, not pinned: `call`, `apply`, `valueOf`, `toLocaleString` on a SWF5 function. The golden pins `toString` only.

### R2. Arrays (B20a)

1. Below SWF7 a key of the form `digits.digits` raises `length` by its integer part (`array.as:442`).
   `arrayFractionalKeyIndexV6` in the ARRAY arm of `actionSetMember`. Exponent spellings are unprobed.
2. `addProperty('3')` on an array extends `length`. `arrayExtendLengthForIndexKey` in the ARRAY arm of `actionCallMethod`.
3. A native `sort`/`sortOn` on a plain object rewrites only the slots whose element moved, in ascending order. for..in is
   newest first, so those keys come to the front. `syncArraySortMoved` in `builtin_array_method`.

### R3. Where `super` starts (B17)

`superCalleeDepth` and `methodCalleeDepth`, used at the two `super.m()` sites and the OBJECT method call in
`actionCallMethod`. SWF5/6 always step one level, wherever the method was found. SWF7+ go to the owner's level, or to the
level just below the owner when it is two or more levels up. gnash `as_super::get_super` (`libcore/as_object.cpp:195-222`)
has the same version split. Getter, setter and listener calls keep the old depth: no golden pins them. A gap of three or
more levels in SWF7+ is not pinned by a golden either.

It closes 6 check lines in v6 and 2 each in v7 and v8. Each `Inheritance` row then has one extra line left (see HOLD).

### R4. Depth ranges

- The RemoveSprite **opcode** removes only AS depths 0..1048575. The `removeMovieClip` **method** keeps its wider range
  (pinned by `avm1/remove_movie_clip`). `actionRemoveSprite`.
- `swapDepths` does nothing when the clip's **current** depth is outside -16384..2130690044. `actionCallMethod`.

### R5. Duplicating a button

`buttonCloneFinish`: the clone is a button (typeof `object`, Button.prototype) and the init object is ignored. Called from
the `duplicateMovieClip` arm of `actionCallMethod`.

### R6. Path-named CallFunction

The member of a path is what follows the right-most `:` or `.`; `/` never separates it. So `/mc1/:gotoAndStop` and
`_root:mc1:gotoAndStop` resolve, and `/_root/mc1/mc11/gotoAndStop` does not. `cfPathLastSep` replaces four copies of a
`.`-or-`/` scan in `actionCallFunction`. Same rule as Ruffle `Activation::get_variable`.

### R7. Dotted and mixed frame paths

`framePathClip`, used by `actionGotoFrame2` and `actionCall`: `_root.mc1.frame5`, `_root.mc1:frame6`, `_root:mc1:4`. It
runs only for strings the existing `/a/b:frame` parser cannot read. A label that contains a dot stays a label when its
prefix names no clip. The `mc.gotoAndStop(path)` **method** has its own parser and is not changed.

### R8. A replaced button does not survive a rewind

`tagPlaceObject2`, `tagPlaceObject2Ratio` and `ng_loopback_entry_survives` (`tag.c`) decided "is a MovieClip" from
`sprite_display_list != NULL`. Buttons own one too, for their state children, so a button that the timeline had replaced
survived a backward goto. It kept the **later frame's character** as well as its script properties. The three tests now
exclude `CHAR_TYPE_BUTTON`, and `rewindDropButtonWrapper` drops the cached wrapper. This can change rendered pixels, so
wave 2 should run the render canary for it; I did not.

## Refuted premises

- "SWF5 `new` sets no `__constructor__`": it is set, but hidden. `ASSetPropFlags` reveals it (`Object.as:151-156`).
- "`Function-v5:689` needs a Flash probe" (s28): the golden already pins it.
- "The enumeration order after `sort` is the hard one": one S rule.
- "Class 103 Date by id is the bulk of ASnative": `actionDateGetASnativeMethod` (`date.c`) already serves 0-20, 128-143,
  256 and 257. Only **calling** 103/256 as a plain function is wrong.
- "`movieclip_destruction_test1` is about destruction" and "`registerclass_test3` is registerClass + attach": most of the
  failing lines in both are init-action order.
- "`path_format_test` belongs to the goto-rewind family": it is string parsing.

## Gates

All runs use the exact patch delivered here, with the graphics build unless noted. "Base" is unmodified `f5e4b8a4`.

| gate | rows | result |
|---|---|---|
| 260 avm1 rows chosen by name, all 404 gnash rows, 241 `regression` rows (`-O0`) | 905 | 783 pass → pass, 11 rm → pass, 111 not passing before or after |
| content of those 111 against base | 111 | 108 byte-identical; `Inheritance-v6`, `-v7`, `-v8` differ, which is R3's improvement |
| every `<test>__<variant>` row of the three suites (`-O0`) | 150 | `Function-v5__fp13` rm → pass; no other status change caused by the patch |
| the 12 flips at the default `-O2` | 12 | 12 pass |
| the 12 flips and 4 neighbours, no-graphics (`-O0`) | 16 | 16 pass |

- Base statuses: I ran base for 594 of the 905 rows, including every row that does not pass with the patch. The rest come
  from the session baseline lists. For variant rows, the lists are the base, plus the two base runs below.
- Four rows fail here on **unmodified base** although the session lists count them as passing:
  `avm1/bitmapdata_copypixels_alpha_point`, `avm1/bitmapdata_copypixels_alpha_point_properties`,
  `avm1/load_vars_allow_networking__internal` and `__none`. Patched output is byte-identical to base for all four. The two
  `bitmapdata` rows are new upstream tests already listed in `wave1-new-failing.txt`. I did not look for the cause of the
  two `load_vars` rows.
- `-O0` was used only to make the gate fast. Apart from the 12 flips, nothing was re-run at `-O2`.

Not run: avm2, avmplus, shumway, the misc suites and the render canary. Every edit is in an AVM1 builtin or in the
display-list placement code named in R8.

## HOLD, priced

| rows | what is missing | completion mechanism | price | needs |
|---|---|---|---|---|
| `ASnative-v5..v8` (4) | (a) `ASnative.as:179`: FP32 on Windows prints `asin(0.3)` as `...397`; ours is `...398`. The double is one step lower. **This one line is platform-only.** (b) About 16 ids | (a) a Linux FP32 golden. (b) In `builtin_asnative`: 103/256 called as a function returns the Date string; 200/18 and 200/19 are isNaN and isFinite; 251/3-4 and 102/0-1 are upper and lower case; 666/1-8 are Stage; 2106/202 and 204 are SharedObject; plus `ASconstructor` and Number/Boolean ids 106 and 107 for `ASSetNative`. `valueOf` is counted 26 times by Flash and 27 by us | M | Request 1. Without (a), (b) flips nothing |
| `Inheritance-v5..v8` (4) | our extra `PASSED: !a instanceof b` (`Inheritance.as:640`) | Flash hangs on a cyclic `instanceof`. `GNASH_ACCEPTED_DIFFS.md` rules that we do not copy a hang. Either keep that ruling and list the rows as accepted, or abort the script on such a cycle (probably S, not measured) | S | a ruling by the maintainer |
| `registerclass_test3`, `movieclip_destruction_test1` | DoInitAction must run **after** its frame's PlaceObject tags, while the class is still attached later (`libItem2.__proto__` is MovieClip.prototype in the init action and the class prototype in the next action) | `swf.cpp` puts `current_frame_init_actions` in the frame prologue. Move it after the tags and delay constructor binding until after it. `registerclass_test3` also needs `dup1` to run the registered class | M–L | none; w1-exec-order owns frame order |
| `levels` | `_level5.swapDepths(10)` must turn `_level5` into `_level16394` (13 checks) | re-key the level table in the `swapDepths` arm, including name lookup and unload | M | none |
| `Transform-v8` | (a) two colorTransform multiplier lines; (b) `_xscale`, `_yscale`, `_rotation` keep the old value after `transform.matrix = ...` (3 lines) | (a) Flash's 8.8 arithmetic does not clamp to -128. (b) the matrix setter must not refresh the cached scale and rotation | S–M + M | none |
| `BitmapData-v8` | six `near()` lines, `BitmapData.as:571-591` | edge pixels of `draw()` | M | none |

## For wave 2

- Functions touched in `action.c`: `actionNewObject`, `actionNewMethod`, `actionCallMethod`, `actionCallFunction`,
  `actionSetMember`, `actionRemoveSprite`, `actionGotoFrame2`, `actionCall`, `builtin_array_method`, `objectCallValueOf`,
  `objectToPrimitive`, `initTextFieldPrototype`, and the helpers named above. In `tag.c`: `tagPlaceObject2`,
  `tagPlaceObject2Ratio`, `ng_loopback_entry_survives`.
- Not touched: `setupNativeFuncOwnProps`, the native table, `action_queue.c`, the frame loops. **w1-version-gating** should
  know that R1 sets the 0x80 flag on `__constructor__` and on TextField.prototype's `__proto__`. **w1-exec-order** should
  know about R8.
- `GNASH_ACCEPTED_DIFFS.md`, Inheritance category 1b, is out of date once R3 lands.
- `RUFFLE_VS_FLASH_DIFFERENCES.md` entries to add: each of R1-R5 and R8 where Ruffle's golden differs (the rows are
  `known_failure` upstream). R6 follows Ruffle's own rule.
- Fixtures: every rule is pinned by the corpus rows above, so I added none.

## New unclaimed leads

1. The `mc.gotoAndStop(path)` method in `actionCallMethod` strips everything before the first `:` and applies the frame to
   the receiver. Ruffle's `goto_frame` moves the clip the path names. No failing row shows it.
2. Other code that reads `sprite_display_list != NULL` as "is a MovieClip" may have the R8 bug.

## LOCAL ORACLE REQUESTS

1. FLASH: `from_gnash/actionscript.all/ASnative-v5` and `ASnative-v8` (corpus SWFs), trace, 30 frames, direct on Linux FP32.
   Compare `ASnative.as:179` (`asin(0.3)`). If Linux prints `...398`, the golden can be replaced through `flash_fixes` and
   the id table becomes worth four rows. If it prints `...397`, our `asin` is one step off and needs its own fix.
