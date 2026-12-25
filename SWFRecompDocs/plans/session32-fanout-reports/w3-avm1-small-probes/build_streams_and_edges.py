"""Probes for three questions without a capture (uncompressed AVM1 SWFs, 24 fps).

nc_close.swf    NetConnection.close() while a stream plays, play(null) and play(false) on a playing stream, play() afterwards.
                Needs test_video.flv beside it (copied from avm1/netstream_seek_flv).
blur_edges.swf  BlurFilter(4, 4) of a source without a flat border, into targets that end on its edge, one pixel later,
                and far away: which side reads the edge pixels again?
launch.swf      System.Product: isInstalled(), isRunning(), launch(), with 0 to 2 arguments.
"""
import pathlib, shutil, struct, sys
HERE = pathlib.Path(__file__).resolve().parent
SWFS = HERE.parents[3] / 'ruffle-tests/tests/swfs'
sys.path.insert(0, str(SWFS / 'regression/_lib'))
from avm1asm import *  # noqa: E402,F403

NOT = b'\x12'
DONE = trace_str('done')


def function(params, body):
    p = b'\0' + struct.pack('<H', len(params)) + b''.join(x.encode() + b'\0' for x in params) + struct.pack('<H', len(body))
    return b'\x9B' + struct.pack('<H', len(p)) + p + body


def args(values):
    return b''.join(v if isinstance(v, bytes) else push(v) for v in reversed(values)) + push(len(values))


def new(name, *values):
    return args(values) + push(name) + b'\x40'


def new_path(path, *values):
    return args(values) + get_path(*path[:-1]) + push(path[-1]) + b'\x53'


def when(var, value, body):
    return get_var(var) + push(value) + EQUALS2 + NOT + if_(len(body)) + body


# ---- NetConnection.close(), play(null)
def log(*what):
    return concat('f', get_var('f'), ' ', *what, ' time=', get_path('ns', 'time'), ' buf=', get_path('ns', 'bufferLength'),
                  ' connected=', get_path('nc', 'isConnected')) + TRACE


def do(obj, method, *values):
    text = f"{obj}.{method}({', '.join(str(v) for v in values)})"
    return log(text) + call_method(get_var(obj), method, *values) + log('after ' + text)


def on_status(obj):
    return set_member(get_var(obj), 'onStatus', function(['i'], log(obj + ' ', get_path('i', 'code'), ' ', get_path('i', 'level'))))


events = [(12, do('nc', 'close')), (13, log('next')), (36, log('closed')), (37, do('nc', 'connect', None)),
          (40, do('ns', 'play', 'test_video.flv')), (60, set_var('ns', new('NetStream', get_var('nc'))) + on_status('ns')
           + do('ns', 'play', 'test_video.flv')), (80, do('ns', 'play', None)), (81, log('next')), (100, log('later')),
          (101, do('ns', 'play', 'test_video.flv')), (120, do('ns', 'play', False)), (121, log('next')), (140, log('later') + DONE)]
b = set_var('f', 0) + set_var('nc', new('NetConnection')) + on_status('nc') + call_method(get_var('nc'), 'connect', None)
b += set_var('ns', new('NetStream', get_var('nc'))) + on_status('ns') + do('ns', 'play', 'test_video.flv')
tick = push('f') + get_var('f') + push(1) + ADD2 + SET_VARIABLE + b''.join(when('f', n, c) for n, c in events)
b += set_member(get_var('_root'), 'onEnterFrame', function([], tick)) + STOP
swf_file(HERE / 'nc_close.swf', [do_action(b)], version=8, frame_rate=24)
shutil.copyfile(SWFS / 'avm1/netstream_seek_flv/test_video.flv', HERE / 'test_video.flv')

# ---- blur edges
W, H = 9, 7
BMP = ('flash', 'display', 'BitmapData')


def row(bmp, y, width):
    pieces = [f'  y={y}:']
    for x in range(width):
        px = call_method(get_var(bmp), 'getPixel32', x, y, discard=False)
        pieces += [' ', call_method(px, 'toString', 16, discard=False)]
    return concat(*pieces) + TRACE


# (name, source rectangle, target size, destination point)
CASES = [('same size', (0, 0, W, H), (W, H), (0, 0)), ('one wider and higher', (0, 0, W, H), (W + 1, H + 1), (0, 0)),
         ('at (1, 1), same end', (0, 0, W, H), (W + 1, H + 1), (1, 1)), ('at (1, 0)', (0, 0, W, H), (W + 6, H), (1, 0)),
         ('room all round', (0, 0, W, H), (W + 8, H + 8), (4, 4)), ('left part', (0, 0, 5, H), (W, H), (0, 0)),
         ('middle part, same size', (2, 2, 4, 3), (4, 3), (0, 0)), ('cut off', (0, 0, W, H), (W - 2, H - 2), (0, 0)),
         ('at (-1, -1)', (0, 0, W, H), (W, H), (-1, -1))]
for quality in (1, 2):
    b = set_var('s', new_path(BMP, W, H, True, 0))
    for y in range(H):
        for x in range(W):
            rgb = (40 + 23 * x) << 16 | (30 + 31 * y) << 8 | (x * 53 + y * 97) % 256
            b += call_method(get_var('s'), 'setPixel32', x, y, 0xFF000000 + rgb - (1 << 32))
    for name, (sx, sy, sw, sh), (tw, th), (dx, dy) in CASES:
        b += trace_str(f'quality {quality}: {name}') + set_var('d', new_path(BMP, tw, th, True, 0))
        b += call_method(get_var('d'), 'applyFilter', get_var('s'),
                         new_path(('flash', 'geom', 'Rectangle'), sx, sy, sw, sh), new_path(('flash', 'geom', 'Point'), dx, dy),
                         new_path(('flash', 'filters', 'BlurFilter'), 4, 4, quality))
        b += b''.join(row('d', y, tw) for y in range(th))
    swf_file(HERE / f'blur_edges_q{quality}.swf', [do_action(b + DONE + STOP)], version=8, frame_rate=24)

# ---- System.Product
b = set_var('p', new_path(('System', 'Product'), 'nosuchproduct'))
for m in ('isInstalled', 'isRunning', 'validate', 'launch'):
    for a in ((), ('x',), ('x', 'y')):
        b += trace_expr(f'{m}{a!r} = ', call_method(get_var('p'), m, *a, discard=False))
swf_file(HERE / 'launch.swf', [do_action(b + DONE + STOP)], version=8, frame_rate=24)
