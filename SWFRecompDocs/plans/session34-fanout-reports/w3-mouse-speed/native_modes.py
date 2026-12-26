#!/usr/bin/env python3
"""native_modes.py TREE : in a scratch tree that has w2-browser-input-prototype-rebased.patch, let the native build
play its modes: SWF_BUTTON_EVENTS=1 or 2 (tagLiveMouseRest, tagLiveMouseCursor). For counting only; never land it."""
import sys,re
t=sys.argv[1]
p=t+"/SWFModernRuntime/src/libswf/tag.c"; s=open(p).read()
old="#if defined(__EMSCRIPTEN__) && !defined(NO_GRAPHICS) && !defined(OFFSCREEN_RENDER)\n// The browser's cursor"
assert s.count(old)==1; s=s.replace(old,"#if 1\n// The browser's cursor")
i=s.index("	EM_ASM({\n		document.getElementById('canvas').style.cursor"); j=s.index("	}, cursor);\n",i)+len("	}, cursor);\n")
s=s[:i]+s[j:]
old="#ifdef __EMSCRIPTEN__\n// Look again at what the mouse is on"
assert s.count(old)==1; s=s.replace(old,"#if 1\n// Look again at what the mouse is on")
open(p,"w").write(s)
p=t+"/SWFModernRuntime/src/libswf/input_events.c"; s=open(p).read()
i=s.index("void input_events_pump_tick("); j=s.index("\n}\n",i)+3
s=s[:i]+'''extern void tagLiveMouseRest(SWFAppContext*);
extern void tagLiveMouseCursor(SWFAppContext*);
// The rule of live_mouse_replay (swf.c), over the events of one tick.
void input_events_pump_tick(SWFAppContext* app_context)
{
    static int look = 0, mode = -1;
    if (mode < 0) mode = atoi(getenv("SWF_BUTTON_EVENTS") ? getenv("SWF_BUTTON_EVENTS") : "1");
    const int queued = g_event_pos < g_event_count && g_events[g_event_pos].type != EV_WAIT;
    const int press = queued && g_events[g_event_pos].type == EV_MOUSE_DOWN_LEFT;
    const int rest = mode == 2 || press || (!queued && look > 0);
    if (look > 0) look--;
    if (rest) tagLiveMouseRest(app_context);
    if (queued) look = 3;
    while (g_event_pos < g_event_count) {
        InputEvent* ev = &g_events[g_event_pos++];
        if (ev->type == EV_WAIT) break;
        input_events_deliver(app_context, ev);
        actionFlushDeferredRollEvents(app_context);
    }
    if (queued || rest) tagLiveMouseCursor(app_context);
}
'''+s[j:]
open(p,"w").write(s)
