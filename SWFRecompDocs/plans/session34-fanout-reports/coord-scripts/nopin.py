#!/usr/bin/env python3
"""nopin.py: direct_shot.py with the movie as the projector's first root (no window pin). Same options; give --window WxH (the stage
size), because an unpinned window is not 1:1. The picture is taken --delay s after the start, whether or not the movie traces. The movie's
own quality counts (HIGH if it sets none): --quality does nothing here."""
import sys, os, time
sys.path.insert(0, os.path.join(os.getcwd(), 'tools/flash-oracle'))
import run_trace, direct_shot, flashenv
class Gate(flashenv.PinGate):
    def __init__(s, *a, **k): s.t0 = time.monotonic(); s.released = 'none'
    def poll(s, denv): pass
flashenv.PinGate = Gate
if hasattr(flashenv, "XVFB_SCREEN"): flashenv.XVFB_SCREEN = "3200x2600x24"
f = run_trace.run_direct
def rd(*a, **k):
    trig = k.pop('triggers', ()); G = flashenv.PinGate
    for n in dir(flashenv):
        c = getattr(flashenv, n)
        if isinstance(c, type) and 'run' in vars(c):
            r = c.run
            def run(self, *x, _r=r, **y): y['pin_gate'] = G(''); y['screen'] = '3200x2600x24'; return _r(self, *x, **y)
            c.run = run
    return f(*a, **{**k, 'pin': False, 'triggers': ()})
run_trace.run_direct = rd
# no marker: direct_shot then grabs from its gate after --delay
o = direct_shot.os.path.exists
direct_shot.os.path.exists = lambda p: False if str(p).endswith('output.txt') else o(p)
direct_shot.main()
