**`propertyIsEnumerable` of XML and XMLList, and what else that row shows (IMPLEMENTATION, trace, small).**

`avm2/xml_property_is_enumerable` is a row upstream added on 2026-12-25: 23 of its 194 lines differ.
1. Take the rule from the upstream commit that added it, from avmplus (`XMLObject`, `XMLListObject`: which one overrides `propertyIsEnumerable`, and how the argument is turned into an index or a name) and from the golden. Read `ruffle-tests/policy/` first.
2. Fix it, both for direct calls and for calls through the prototype.
3. Look at the neighbours that share the code: `hasOwnProperty`, `in`, `setPropertyIsEnumerable` and `for..in` over XML and XMLList. Compare ours with avmplus's source case by case, and fix what is wrong. Anything not covered by a golden goes into one small AS3 fixture under LOCAL ORACLE REQUESTS.
4. If time is left: the other failing or `ruffle_matched` bare trace rows, cheapest first, only those without a verdict in `NO_GO_REGISTER.md` or `polish-sweep-arc.md` §33.
Headline rows: every `avm2/xml*` row and every `from_avmplus` row under `e4x/`. AVM2 runtime: `categories=full`, both modes.
