#!/usr/bin/env python3
"""Base movie: a button (40 x 40 square in every state) placed as `b`. usage: make_base.py <avm1asm dir> <out.swf>"""
import sys, pathlib, struct
sys.path.insert(0, sys.argv[1])
from avm1asm import *
btn = tag(34, struct.pack('<HBH', 3, 0, 0) + bytes([15]) + struct.pack('<HH', 1, 1) + b'\0\0\0')
swf_file(pathlib.Path(sys.argv[2]), [place_object2(1, 3, 'b', 200, 200)], prefix=define_shape_rect(1, 40, 40) + btn)
