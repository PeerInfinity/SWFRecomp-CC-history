# Interim 1 expected ledger (code 12953aa24a8f1f534de9eb7121a318501e8a237b, run 51449751016, graded against baseline 51429328803)

Trace, fail to pass (19 + 3):
- w1-shared-objects (7): avm1/shared_object, avm1/shared_object_deserialize_amf0_{date_reference_limit,hidden_date_binding,strict_array_date_fallback}, avm1/shared_object_localhost_network, avm1/system_capabilities_player_type, avm2/shared_object
- w1-net-fileref (12): avm1/allow_networking (+__internal, __none), avm1/load_vars_allow_networking (+__internal, __none), avm1/file_reference_{download_request,download_cancel_request,post_data}, avm2/allow_networking (+__internal, __none)
- coordinator, from the FP32 sandbox captures (ruffle_matched to pass, 3): gnash NetConnection-v6, -v7, -v8. Their __fp9 rows stay ruffle_matched

Trace, ruffle_matched to pass (12), w1-rm-avm1-gnash: gnash Function-v5, Function-v5__fp13, toString_valueOf-v5, array-v5..v8, displaylist_depths_test, duplicate_movie_clip_test, callFunction_test, path_format_test, replace_buttons1test

New rows, all pass (10): avm1/shared_object__reload, avm1/shared_object_self_ref__reload, avm1/shared_object_serialize_xml_node_unsupported__reload, avm1/shared_object_deserialize_amf0_{date_constructor_fallbacks,date_lookup_without_date,native_date_constructor_declines,native_date_without_constructor,strict_array_date_detection}__reload, avm1/system_capabilities_player_type__air, avm2/shared_object__reload

Expected totals: 5,210 rows; pass 4,802 + 34 + 10 = 4,846; ruffle_matched 210 - 15 = 195; failing 188 - 19 = 169.
Losses: none. Pixels: none expected; watch gnash button rows (the rewind change in tag.c had no render canary).

Coordinator changes on top of w1-net-fileref: XMLSocket.connect refuses only a port above 65535 (the worker's host heuristic was wrong; gnash passes 1090929898);
NetConnection.connect answers true for every URL, except in the local-with-filesystem sandbox, which verify_output.py now sets for from_gnash.
Evidence: w1-local-oracles/w1-net-fileref/ (trusted, `.untrusted`, xp).
