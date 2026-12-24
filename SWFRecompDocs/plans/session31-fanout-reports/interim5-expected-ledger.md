# Interim 5 expected ledger (grows with each landing; grade against interim 4, code 662097b28)

- **browser-replace-setname** `878a06fc1`: new rows, pass: regression/avm1_remove_place_rename_pending_unload, regression/avm1_remove_place_clip_actions. No existing row moves. Its runtime half was priced on 30 rows only, so this run is
  its real price. (`avm1_replace_sprite_keeps_clip` is already in interim 2.)
- **coordinator golden swaps** `e0f9142bf`, pixels: visual/filters/blur_quality fail to pass; avm2/symbol_class_conflict stays failing, 5,022 to 449 channels.
- **browser-load-slot** `f4720425d` (browser only) and `c98bbca66` (dead-code removal, CI-compiled): new row, pass: regression/avm1_rewind_ratio_instance_number. No existing row moves.
- Losses: none expected.
