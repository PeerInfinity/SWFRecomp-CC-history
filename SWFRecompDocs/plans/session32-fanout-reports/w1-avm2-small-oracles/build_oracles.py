#!/usr/bin/env python3
"""Build the oracle SWFs of w1-avm2-small by editing tags of two corpus tests.

usage: build_oracles.py <ruffle-tests/tests/swfs> <output dir>

button_*: avm2/simplebutton_childevents_script_order with a third main frame,
  and the DefineButton2 records rewritten. The frame 2 scripts of the main
  timeline and of the states call stop(): those calls are replaced in place
  (pop, nop, nop), so the states go back to their frame 1 on the third frame.
text_*:   from_shumway/acid/acid-text-x with the field's left and right bounds
  moved by 1 to 3 twips, so the centred text lands on half twips of each parity.
Each SWF goes to <output dir>/<name>/test.swf.
"""
import os
import struct
import sys
import zlib


def load(path):
    raw = open(path, "rb").read()
    body = zlib.decompress(raw[8:]) if raw[:1] == b"C" else raw[8:]
    p = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
    head, tags = bytearray(body[:p]), []
    while p < len(body):
        h = struct.unpack_from("<H", body, p)[0]
        p += 2
        n = h & 63
        if n == 63:
            n = struct.unpack_from("<I", body, p)[0]
            p += 4
        tags.append([h >> 6, bytearray(body[p:p + n])])
        p += n
    return raw[3], head, tags


def save(out, name, version, head, tags):
    body = bytes(head)
    for t, d in tags:
        body += struct.pack("<HI", t << 6 | 63, len(d)) + bytes(d)
    os.makedirs(os.path.join(out, name), exist_ok=True)
    with open(os.path.join(out, name, "test.swf"), "wb") as f:
        f.write(b"CWS" + bytes([version]) + struct.pack("<I", len(body) + 8)
                + zlib.compress(body, 9))


UP, OVER, DOWN, HIT = 1, 2, 4, 8
MATRIX = b"\x0f\x62\xc0"            # as in the test; the up record has b"\0"


def button(records):
    """records: (state, character, depth), in file order."""
    d = b"\x09\x00\x00\x00\x00"      # id 9, not a menu, no actions
    for state, char, depth in records:
        d += struct.pack("<BHH", state, char, depth) + MATRIX + b"\x04"
    return bytearray(d + b"\x00")


BUTTONS = {
    # the test's own records; only the third frame is new (control)
    "button_a_control": [(UP, 7, 1), (OVER, 6, 2), (DOWN, 5, 1), (HIT, 1, 1)],
    # record order reversed: down, over, up
    "button_b_records_reversed": [(DOWN, 5, 1), (OVER, 6, 2), (UP, 7, 1), (HIT, 1, 1)],
    # record order kept, depths 3, 2, 1
    "button_c_depths": [(UP, 7, 3), (OVER, 6, 2), (DOWN, 5, 1), (HIT, 1, 1)],
    # record order and depths kept, characters rotated: the up state is the
    # "Down" class (first character id), over is "Up", down is "Over"
    "button_d_characters": [(UP, 5, 1), (OVER, 7, 2), (DOWN, 6, 1), (HIT, 1, 1)],
}


class Bits:
    def __init__(self, data):
        self.v = "".join(format(b, "08b") for b in data)
        self.i = 0

    def u(self, n):
        r = int(self.v[self.i:self.i + n] or "0", 2)
        self.i += n
        return r


def move_bounds(tag, dx0, dx1):
    r = Bits(tag[2:20])
    n = r.u(5)
    vals = []
    for _ in range(4):
        v = r.u(n)
        vals.append(v - (1 << n) if v >> (n - 1) else v)
    size = (r.i + 7) // 8
    vals[0] += dx0
    vals[1] += dx1
    n += 1
    s = format(n, "05b") + "".join(format(v & ((1 << n) - 1), "0%db" % n) for v in vals)
    s += "0" * (-len(s) % 8)
    rect = bytes(int(s[k:k + 8], 2) for k in range(0, len(s), 8))
    return bytearray(bytes(tag[:2]) + rect + bytes(tag[2 + size:])), vals


def drop_stops(abc):
    for mn in (51, 58, 70, 86):          # the four `stop` names of this ABC
        pat = bytes([0x4F, mn, 0x00])    # callpropvoid stop, 0
        assert abc.count(pat) == 1, mn
        k = abc.index(pat)
        abc[k:k + 3] = b"\x29\x02\x02"


def main(root, out):
    v, head, tags = load(os.path.join(
        root, "avm2/simplebutton_childevents_script_order/test.swf"))
    last = max(i for i, t in enumerate(tags) if t[0] == 1)
    tags.insert(last, [1, bytearray()])
    head[-2:] = struct.pack("<H", 3)
    drop_stops([t for t in tags if t[0] == 82][0][1])
    which = [i for i, t in enumerate(tags) if t[0] == 34]
    assert len(which) == 1
    for name, recs in BUTTONS.items():
        tags[which[0]] = [34, button(recs)]
        save(out, name, v, head, tags)
        print(name)

    v, head, tags = load(os.path.join(root, "from_shumway/acid/acid-text-x/test.swf"))
    which = [i for i, t in enumerate(tags) if t[0] == 37]
    assert len(which) == 1
    orig = tags[which[0]][1]
    for dx0, dx1 in ((0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (-1, 0)):
        new, vals = move_bounds(orig, dx0, dx1)
        tags[which[0]] = [37, new]
        name = "text_l%+d_r%+d" % (dx0, dx1)
        save(out, name, v, head, tags)
        print(name, "xmin xmax ymin ymax", vals)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
