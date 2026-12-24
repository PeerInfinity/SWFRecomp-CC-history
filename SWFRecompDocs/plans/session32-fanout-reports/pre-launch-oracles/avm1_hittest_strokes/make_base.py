#!/usr/bin/env python3
"""Base movie for Test.as: a 40 x 40 timeline rectangle in sprite 2, placed as `s` at (100.35, 300.6) px. usage: make_base.py <avm1asm dir> <out.swf>"""
import sys, pathlib
sys.path.insert(0, sys.argv[1])
from avm1asm import *
swf_file(pathlib.Path(sys.argv[2]), [place_object2(1, 2, 's', 2007, 6012)], w=400, h=400,
         prefix=define_shape_rect(1, 40, 40) + define_sprite(2, [place_object2(1, 1, tx=0, ty=0)]))
