#!/usr/bin/env python3
"""wide_shot.py: direct_shot.py on a 3200 px wide X screen, for stages wider than about 1,300 px. Same options."""
import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), 'tools/flash-oracle'))
import flashenv, direct_shot
for n in dir(flashenv):
    c = getattr(flashenv, n)
    if isinstance(c, type) and 'run' in vars(c): c.run.__defaults__ = tuple('3200x2600x24' if v == flashenv.XVFB_SCREEN else v for v in c.run.__defaults__)
direct_shot.main()
