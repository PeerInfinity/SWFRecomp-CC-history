#!/usr/bin/env python3
"""Rebuild the header-version variants for the Flash requests in w1-fonts-embed-report.md.
Only byte 3 (the SWF version) of the source SWF changes.
Usage: make_variants.py <src.swf> <out dir> <prefix> <version>...
"""
import sys
d = open(sys.argv[1], 'rb').read()
for v in sys.argv[4:]:
    open('%s/%s_v%s.swf' % (sys.argv[2], sys.argv[3], v), 'wb').write(d[:3] + bytes([int(v)]) + d[4:])
