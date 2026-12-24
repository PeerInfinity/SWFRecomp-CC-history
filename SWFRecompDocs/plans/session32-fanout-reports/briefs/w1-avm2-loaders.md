**Loader timing across movies: which tick and which order (DIAGNOSIS with prototypes; land-ready patches welcome).**

| row | our lines | known |
|---|---|---|
| `from_shumway/as3-loader/LoaderTest` | 2 | `enterFrame` against a Loader event |
| `mixed_avm/avm1_loads_avm2` | 4 (fails) | an AVM1 parent never gets an AVM2 child running |
| `from_shumway/avm1movie` | 12 | the loaded AVM1 movie's init and complete events, and hit tests |
| `mixed_avm/avm2_loads_avm1_events` | 18 | frame events of the loaded movie |
| `avm2/loader_events_2` | 30 | tick order of a loaded child |
| `avm2/avm1_root` | 12 (fails) | register §1a: "do not build a third gate". Read only: does your model explain it? |

Every golden is Flash (`session28-fanout-reports/trace-provenance.md`). They were priced one by one in s28 to s31 as "loader timing, M to L"; nobody has asked whether ONE model of the load queue explains them. Write that model down first: for a load started in tick n, in which tick and in which place among
enterFrame, frameConstructed, frame scripts, exitFrame and render do `open`, `progress`, `init`, `complete`, the child's constructor and the child's frame 1 run, for each pair of VMs? Fill the table from the goldens, mark the cells no golden decides, and send probes for those as LOCAL ORACLE REQUESTS (built SWFs).
Prior work: memory of the loader slots is in `session26..31-fanout-reports` (grep `executor`, `load tick`, `loaded child`), arc §22 to §32. In our runtime a load completes when a queue is drained (`avm2_display.c`, `avm2_loader*`, `swf.c`).

Then prototype, smallest first: `LoaderTest`, `avm1movie`, `avm2_loads_avm1_events`, `loader_events_2`, `avm1_loads_avm2`. A patch that flips a row with 0 losses is wanted as `w1-avm2-loaders-prototype.patch`; if the model needs two steps, deliver step one.
Gate: every AVM2 row with `load` in its name, `from_shumway/as3-loader/*`, `mixed_avm/*`, `import_assets/*`, the loaded-movie fixtures of `regression/`, both modes.
