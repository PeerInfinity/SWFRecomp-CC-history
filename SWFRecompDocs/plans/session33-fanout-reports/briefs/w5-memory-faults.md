**AVM1: reads outside their memory, a leak, and one quadratic walk (IMPLEMENTATION, correctness and speed; no status should move).**

Siblings found these with AddressSanitizer on clean master and left them. All are in AVM1.
1. **`isPropertyEnumerable` on an array** treats an `ASArray` as an `ASObject` (`builtin_object_isPropertyEnumerable`, `action.c`; `w3-delete-property-report.md` section 4 names five rows). Check every other `Object.prototype` method for the same fault with arrays, functions and movie clips as `this`.
2. **A collection before the first property read frees native functions that are still needed** (`w3-place-memory-report.md`, lead 1): `installAsBroadcaster` makes them, the collector does not know them until `ensureGlobalInit`. Build the movie the report describes (a dynamic text field, first property read after frame 60), show the fault, fix it, keep it as a fixture.
3. **`avm1/issue_2870`:** `ng_update_button_states_in_dl` (`tag.c`) reads a matrix through a pointer to freed memory.
4. **`from_gnash/misc-swfc.all/stackscope`:** `actionSetVariable` reads 4 bytes past the end of the VM stack.
5. **The first string constant is leaked at every use** (`w3-place-memory-report.md`, section 4).
6. **`for..in` is quadratic:** `isPropertyEnumerated` compares each name with all names seen. Use a hash set; the order must not change, and SWF 6 and below compare without case. Measure 200, 800 and 3,200 properties before and after.
Then run AddressSanitizer over a wide sample of AVM1 rows (at least 150: gnash, shumway, avm1, regression, no-graphics is enough) and fix what it finds, or list it with the stack.
Siblings: `w2-enterframe-goto` (`action_queue.c`, do not edit), `w5-clip-properties` (display properties in `action.c`).
