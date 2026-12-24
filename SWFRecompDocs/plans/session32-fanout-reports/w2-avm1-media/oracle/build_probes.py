#!/usr/bin/env python3
"""Probes for w2-avm1-media's LOCAL ORACLE REQUESTS (uncompressed AVM1 SWFs, SWF 8, 24 fps).

ns_live_seek.swf    seek() on a playing and a paused stream whose file has a keyframe every 0.667 s, seek(0) while
                    playing, close(), play() after close(), and a seek past the last keyframe. Needs test_video.flv.
ns_natural_end.swf  A stream that reaches its end, seek(0) in its Play.Stop, then seek(1) after the second end.
                    Needs square.flv.
ns_no_duration.swf  square_nometa.flv (square.flv without its script tag): does it play to its last tag?
stage_fullscreen.swf  Every scaleMode with displayState set to fullScreen and back: which onResize come, with which size.
blur_zero.swf       BitmapData.applyFilter with BlurFilter (0,0), (1,1), (0,4), (4,0) and (4,4).
load_bitmap.swf     `transparent` and two pixels of BitmapData.loadBitmap for a JPEG, a 24-bit lossless image and an
                    opaque 32-bit lossless image.
Run from anywhere (Pillow needed for the JPEG): python3 build_probes.py
The two .flv files are copied from the downloaded corpus.
"""
import io
import shutil
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SWFS = HERE.parents[4] / 'ruffle-tests/tests/swfs'
sys.path.insert(0, str(SWFS / 'regression/_lib'))
from avm1asm import (  # noqa: E402
    ADD2, EQUALS2, GET_VARIABLE, SET_MEMBER, SET_VARIABLE, STOP, TRACE, call_method, concat, do_action, get_path,
    get_var, if_, push, set_member, set_var, swf_file, tag)

NOT = b'\x12'


def function(params, body):
    p = b'\0' + struct.pack('<H', len(params)) + b''.join(x.encode() + b'\0' for x in params)
    p += struct.pack('<H', len(body))
    return b'\x9B' + struct.pack('<H', len(p)) + p + body


def args(values):
    return b''.join(v if isinstance(v, bytes) else push(v) for v in reversed(values)) + push(len(values))


def new(name, *values):
    return args(values) + push(name) + b'\x40'


def new_path(path, *values):
    return args(values) + get_path(*path[:-1]) + push(path[-1]) + b'\x53'


def handler(obj, name, params, body):
    return get_var(obj) + push(name) + function(params, body) + SET_MEMBER


def when(var, value, body):
    return get_var(var) + push(value) + EQUALS2 + NOT + if_(len(body)) + body


def count(var):
    return push(var) + get_var(var) + push(1) + ADD2 + SET_VARIABLE


def out(name, code):
    swf_file(HERE / name, [do_action(code)], version=8, frame_rate=24)


# ------------------------------------------------------------ NetStream
def log(*what):
    return concat('f', get_var('f'), ' ', *what, ' time=', get_path('ns', 'time'),
                  ' buf=', get_path('ns', 'bufferLength')) + TRACE


def stream(flv, on_stop=b''):
    b = set_var('f', 0) + set_var('stops', 0) + set_var('nc', new('NetConnection'))
    b += call_method(get_var('nc'), 'connect', push(None)) + set_var('ns', new('NetStream', get_var('nc')))
    b += handler('ns', 'onStatus', ['i'], log(get_path('i', 'code'), ' ', get_path('i', 'level'))
                 + set_var('c', get_path('i', 'code')) + when('c', 'NetStream.Play.Stop', count('stops') + on_stop))
    b += handler('ns', 'onMetaData', ['i'], log('onMetaData'))
    return b + call_method(get_var('ns'), 'play', flv)


def step(*events):
    body = count('f') + b''.join(when('f', n, code) for n, code in events)
    return push('_root') + GET_VARIABLE + push('onEnterFrame') + function([], body) + SET_MEMBER + STOP


def do(method, *values):
    text = f"{method}({', '.join(str(v) for v in values)})"
    return log(text) + call_method(get_var('ns'), method, *values) + log('after ' + text)


DONE = push('done') + TRACE
out('ns_live_seek.swf', stream('test_video.flv') + step(
    (12, do('seek', 0.5)), (13, log('next')), (24, do('seek', 1.5)), (25, log('next')), (36, do('seek', 0)),
    (37, log('next')), (48, do('pause', True)), (49, do('seek', 2)), (50, log('next')), (60, do('pause', False)),
    (72, do('seek', 0.3)), (73, log('next')), (84, do('close')), (96, log('closed')), (97, do('seek', 0)),
    (108, do('play', 'test_video.flv')), (132, do('seek', 6.2)), (133, log('next')), (160, DONE)))
out('ns_natural_end.swf', stream('square.flv', when('stops', 1, do('seek', 0))) + step(
    (200, do('seek', 1)), (220, DONE)))
out('ns_no_duration.swf', stream('square_nometa.flv') + step((30, log('still playing?')), (120, DONE)))

shutil.copyfile(SWFS / 'avm1/netstream_seek_flv/test_video.flv', HERE / 'test_video.flv')
square = (SWFS / 'from_gnash/misc-ming.all/NetStream-SquareTest/square.flv').read_bytes()
(HERE / 'square.flv').write_bytes(square)
assert square[13] == 18
skip = 11 + int.from_bytes(square[14:17], 'big') + 4
(HERE / 'square_nometa.flv').write_bytes(square[:13] + square[13 + skip:])

# ---------------------------------------------------------------- Stage
size = lambda what: concat(what, ' ', get_path('Stage', 'scaleMode'), ' ', get_path('Stage', 'displayState'), ' ',
                           get_path('Stage', 'width'), 'x', get_path('Stage', 'height'), ' fullScreen ',
                           get_path('Stage', 'fullScreenWidth'), 'x', get_path('Stage', 'fullScreenHeight')) + TRACE
b = set_var('l', new('Object'))
b += handler('l', 'onResize', [], size('  onResize')) + handler('l', 'onFullScreen', ['on'], size('  onFullScreen'))
b += call_method(get_var('Stage'), 'addListener', get_var('l'))
for mode in ('showAll', 'noScale', 'exactFit', 'noBorder'):
    b += set_member(get_var('Stage'), 'scaleMode', mode) + size('window')
    b += set_member(get_var('Stage'), 'displayState', 'fullScreen') + size('full')
    b += set_member(get_var('Stage'), 'displayState', 'normal') + size('back')
b += set_member(get_var('Stage'), 'displayState', 'fullScreen')
b += set_member(get_var('Stage'), 'scaleMode', 'noScale') + size('noScale while full')
b += set_member(get_var('Stage'), 'displayState', 'normal') + DONE + STOP
out('stage_fullscreen.swf', b)

# ----------------------------------------------------------- BitmapData
hexa = lambda bmp, x, y: call_method(call_method(get_var(bmp), 'getPixel32', x, y, discard=False), 'toString', 16,
                                     discard=False)
PIX = [(2, 2), (3, 2), (4, 2), (3, 3), (6, 6)]


def pixels(bmp, what):
    pieces = [what]
    for x, y in PIX:
        pieces += [f' {x},{y}=', hexa(bmp, x, y)]
    return concat(*pieces) + TRACE


b = b''
for alpha in (True, False):
    b += set_var('s', new_path(('flash', 'display', 'BitmapData'), 8, 8, alpha, 0x20102030))
    for x, y, c in ((2, 2, -1), (3, 2, 0x80FF0000 - (1 << 32)), (4, 2, 0x4000FF00), (3, 3, 0x010203)):
        b += call_method(get_var('s'), 'setPixel32', x, y, c)
    b += pixels('s', f'source alpha={alpha}')
    for bx, by in ((0, 0), (1, 1), (0, 4), (4, 0), (4, 4)):
        b += set_var('d', new_path(('flash', 'display', 'BitmapData'), 8, 8, alpha, 0x55AABBCC))
        b += set_var('r', call_method(get_var('d'), 'applyFilter', get_var('s'), get_path('s', 'rectangle'),
                                      new_path(('flash', 'geom', 'Point'), 0, 0),
                                      new_path(('flash', 'filters', 'BlurFilter'), bx, by, 1), discard=False))
        b += pixels('d', concat(f'blur {bx},{by} returns ', get_var('r')))
out('blur_zero.swf', b + DONE + STOP)


def lossless(code, char_id, fmt_pixel):
    data = zlib.compress(fmt_pixel * 16)
    return tag(code, struct.pack('<HBHH', char_id, 5, 4, 4) + data)


from PIL import Image  # noqa: E402
buf = io.BytesIO()
Image.new('RGB', (4, 4), (200, 100, 50)).save(buf, 'JPEG', quality=95)
defs = tag(21, struct.pack('<H', 1) + buf.getvalue())            # DefineBitsJPEG2
defs += lossless(20, 2, bytes([0, 200, 100, 50]))                # DefineBitsLossless, 24-bit
defs += lossless(36, 3, bytes([255, 200, 100, 50]))              # DefineBitsLossless2, alpha 255
names = ('jpeg', 'lossless24', 'lossless32')
defs += tag(56, struct.pack('<H', 3) + b''.join(struct.pack('<H', i + 1) + n.encode() + b'\0'
                                                for i, n in enumerate(names)))
b = b''
for n in names:
    b += set_var('m', call_method(get_path('flash', 'display', 'BitmapData'), 'loadBitmap', n, discard=False))
    b += concat(n, ' transparent=', get_path('m', 'transparent'), ' ', get_path('m', 'width'), 'x',
                get_path('m', 'height'), ' 1,1=', hexa('m', 1, 1)) + TRACE
    b += call_method(get_var('m'), 'setPixel32', 1, 1, 0x40112233)
    b += concat(n, ' after setPixel32(0x40112233)=', hexa('m', 1, 1)) + TRACE
swf_file(HERE / 'load_bitmap.swf', [do_action(b + DONE + STOP)], version=8, frame_rate=24, prefix=defs)
