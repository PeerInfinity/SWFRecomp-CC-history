#!/usr/bin/env python3
"""Two Stage3D movies without a compiler. Usage: make_stage3d_probes.py <repo root>
mips.swf     a 64 x 64 texture whose level k is one flat colour, drawn at 2^s texels per pixel
             with every mip filter and LOD bias. Trace: "<filter> <mip> bias <b> lod <s>: <colour>".
dispose.swf  makes, draws with and disposes 1,000 textures (256 x 256), vertex buffers and programs, then
             the context. keep.swf is the same without dispose(),
             dispose_textures.swf with one program for all.
clear.swf    clears the 64 x 64 back buffer green and presents it, without a draw."""
import struct
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(sys.argv[1]) / 'ruffle-tests/tests/swfs/regression/_lib'))
import abcasm  # noqa: E402

VA, VC, FT, OUT, V, FS = 0, 1, 2, 3, 4, 5


def dst(kind, n=0):
    return struct.pack('<HBB', n, 15, kind)


def src(kind, n=0):
    return struct.pack('<HBBBBBB', n, 0, 0xE4, kind, 0, 0, 0)


def sampler(filt, mip, bias, wrap=1):
    return struct.pack('<HbBI', 0, int(bias * 8), 0, FS | wrap << 20 | mip << 24 | filt << 28)


def agal(frag, *ops):
    return b'\xa0\x01\0\0\0\xa1' + bytes([frag]) + b''.join(
        struct.pack('<I', op) + d + a + (b or bytes(8)) for op, d, a, b in ops)


VERT = agal(0, (0, dst(OUT), src(VA, 0), None), (0, dst(V), src(VA, 1), None))


def frag(*s):
    return agal(1, (0x28, dst(FT), src(V), sampler(*s)), (0, dst(OUT), src(FT), None))


BA, D3 = 'flash.utils.ByteArray', 'flash.display3D.'
COLOURS = [0xFF0000, 0x00FF00, 0x0000FF, 0xFFFF00, 0xFF00FF, 0x00FFFF, 0xFFFFFF]


def new(c, cls, *args):
    c.op('findpropstrict', cls)
    for a in args:
        c.push(a)
    return c.op('constructprop', cls, len(args))


def movie():
    m = abcasm.Movie(version=21)
    for n in ('ctx', 'ib', 'vb', 'prog', 'tex', 'bmp'):
        m.slot(n)
    c = m.iinit
    s3d = lambda x: x.get(0).op('getproperty', 'stage').op('getproperty', 'stage3Ds').push(0).op('getproperty', None)
    s3d(c).push('context3DCreate').get(0).op('getproperty', 'onContext').op('callpropvoid', 'addEventListener', 2)
    s3d(c).op('callpropvoid', 'requestContext3D', 0)
    # bytes(hex): a little-endian ByteArray
    b = m.method('bytes', 1)
    new(b, BA).op('coerce_a').set(2)
    b.get(2).push('littleEndian').op('setproperty', 'endian').push(0).set(3)
    b.op('jump', 'test').loop('go')
    b.get(2).op('findpropstrict', 'parseInt').get(1).get(3).push(2).op('callproperty', 'AS3:substr', 2).push(16)
    b.op('callproperty', 'parseInt', 2).op('callpropvoid', 'writeByte', 1)
    b.get(3).push(2).op('add').op('convert_i').set(3)
    b.at('test').get(3).get(1).op('getproperty', 'length').op('iflt', 'go')
    b.get(2).op('returnvalue')
    # program(hex)
    p = m.method('program', 1)
    p.get(0).op('getproperty', 'ctx').op('callproperty', 'createProgram', 0).op('coerce_a').set(2)
    p.get(2).get(0).push(VERT.hex()).op('callproperty', 'bytes', 1).get(0).get(1).op('callproperty', 'bytes', 1)
    p.op('callpropvoid', 'upload', 2).get(2).op('returnvalue')
    # quad(hex of x y z u v per corner)
    q = m.method('quad', 1)
    q.get(0).op('getproperty', 'ctx').push(4).push(5).op('callproperty', 'createVertexBuffer', 2).op('coerce_a').set(2)
    q.get(2).get(0).get(1).op('callproperty', 'bytes', 1).push(0).push(0).push(4).op('callpropvoid', 'uploadFromByteArray', 4)
    q.get(2).op('returnvalue')
    # level(k, colour): one flat level of this.tex
    v = m.method('level', 2)
    v.get(0).op('getproperty', 'tex').op('findpropstrict', 'flash.display.BitmapData')
    v.op('findpropstrict', 'Math').push(64).op('coerce_a').set(3)
    v.op('pop')
    v.push(64).get(1).b.append(0xA6)                       # rshift
    v.op('dup').push(False).get(2).op('constructprop', 'flash.display.BitmapData', 4).get(1)
    v.op('callpropvoid', 'uploadFromBitmapData', 2).op('returnvoid')
    # draw(program, buffer)
    d = m.method('draw', 2)
    ctx = lambda: d.get(0).op('getproperty', 'ctx')
    ctx().push(0.5).push(0.5).push(0.5).op('callpropvoid', 'clear', 3)
    ctx().get(1).op('callpropvoid', 'setProgram', 1)
    ctx().push(0).get(2).push(0).push('float3').op('callpropvoid', 'setVertexBufferAt', 4)
    ctx().push(1).get(2).push(3).push('float2').op('callpropvoid', 'setVertexBufferAt', 4)
    ctx().push(0).get(0).op('getproperty', 'tex').op('callpropvoid', 'setTextureAt', 2)
    ctx().get(0).op('getproperty', 'ib').op('callpropvoid', 'drawTriangles', 1)
    d.op('returnvoid')
    # read(): the colour in the middle
    r = m.method('read')
    r.get(0).op('getproperty', 'ctx').get(0).op('getproperty', 'bmp').op('callpropvoid', 'drawToBitmapData', 1)
    r.get(0).op('getproperty', 'bmp').push(33).push(30).op('callproperty', 'getPixel', 2).push(16)
    r.op('callproperty', 'AS3:toString', 1).op('returnvalue')
    # onContext(e)
    o = m.method('onContext', 1)
    o.get(0).get(1).op('getproperty', 'target').op('getproperty', 'context3D').op('setproperty', 'ctx')
    o.get(0).op('getproperty', 'ctx').push(64).push(64).push(0).push(False).op('callpropvoid', 'configureBackBuffer', 4)
    o.get(0)
    new(o, 'flash.display.BitmapData', 64, 64, False, 0).op('setproperty', 'bmp')
    o.get(0).get(0).op('getproperty', 'ctx').push(6).op('callproperty', 'createIndexBuffer', 1).op('setproperty', 'ib')
    o.get(0).op('getproperty', 'ib').get(0).push(struct.pack('<6H', 0, 1, 2, 2, 1, 3).hex()).op('callproperty', 'bytes', 1)
    o.push(0).push(0).push(6).op('callpropvoid', 'uploadFromByteArray', 4)
    return m, o


def quad(scale):
    return b''.join(struct.pack('<5f', x, y, 0, (x + 1) / 2 * scale, (1 - y) / 2 * scale)
                    for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1))).hex()


def texture(o, size):
    o.get(0).get(0).op('getproperty', 'ctx').push(size).push(size).push('bgra').push(False)
    o.op('callproperty', 'createTexture', 4).op('setproperty', 'tex')


def case(o, name, prog, scale, state=None):
    if state:
        o.get(0).op('getproperty', 'ctx').push(0)
        for s in state:
            o.push(s)
        o.op('callpropvoid', 'setSamplerStateAt', 4)
    o.get(0).get(0).push(prog.hex()).op('callproperty', 'program', 1).get(0).push(quad(scale)).op('callproperty', 'quad', 1)
    o.op('callpropvoid', 'draw', 2)
    o.trace(name + ': ', lambda: o.get(0).op('callproperty', 'read', 0))


# ---- mips.swf
m, o = movie()
texture(o, 64)
o.get(0).push(0).push(COLOURS[0]).op('callpropvoid', 'level', 2)
case(o, 'level 0 only, linear miplinear bias 0 lod 2', frag(1, 2, 0), 4)
o.get(0).push(1).push(COLOURS[1]).op('callpropvoid', 'level', 2)
o.get(0).push(3).push(COLOURS[3]).op('callpropvoid', 'level', 2)
case(o, 'levels 0, 1, 3, linear miplinear bias 0 lod 3', frag(1, 2, 0), 8)
o.get(0).push(2).push(COLOURS[2]).op('callpropvoid', 'level', 2)
for k in (4, 5, 6):
    o.get(0).push(k).push(COLOURS[k]).op('callpropvoid', 'level', 2)
MIP = ['mipnone', 'mipnearest', 'miplinear']
for f, fn in enumerate(('nearest', 'linear')):
    for mip in range(3):
        for bias, lod in ((0, 0), (0, 1), (0, 2), (0, 1.5), (0, 6), (1, 1), (-1, 2), (0.5, 1), (-0.125, 1), (2, -1)):
            case(o, f'{fn} {MIP[mip]} bias {bias} lod {lod}', frag(f, mip, bias), 2 ** lod)
o.op('returnvoid')
m.save(HERE / 'mips.swf')

# ---- dispose.swf, keep.swf
for name in ('dispose', 'keep', 'dispose_textures'):
    m, o = movie()
    prog = frag(1, 0, 0).hex()
    o.get(0).get(0).push(prog).op('callproperty', 'program', 1).op('setproperty', 'prog')
    o.push(0).set(4)
    new(o, 'flash.display.BitmapData', 256, 256, False, 0x336699).op('coerce_a').set(5)
    o.loop('again')
    texture(o, 256)
    o.get(0).op('getproperty', 'tex')
    o.get(5).op('callpropvoid', 'uploadFromBitmapData', 1)
    if name != 'dispose_textures':
        o.get(0).get(0).push(prog).op('callproperty', 'program', 1).op('setproperty', 'prog')
    o.get(0).get(0).push(quad(1)).op('callproperty', 'quad', 1).op('setproperty', 'vb')
    o.get(0).get(0).op('getproperty', 'prog').get(0).op('getproperty', 'vb').op('callpropvoid', 'draw', 2)
    if name != 'keep':
        for x in ('tex', 'vb', 'prog')[:3 if name == 'dispose' else 2]:
            o.get(0).op('getproperty', x).op('callpropvoid', 'dispose', 0)
    # every 100th picture is read and shown
    o.get(4).op('increment_i').set(4)
    o.get(4).push(100).b.append(0xA4)                      # modulo
    o.op('iftrue', 'on')
    o.trace(lambda: o.get(4), lambda: o.get(0).op('callproperty', 'read', 0))
    o.get(0).op('getproperty', 'ctx').op('callpropvoid', 'present', 0)
    o.at('on').get(4).push(1000).op('iflt', 'again')
    if name != 'keep':
        # a disposed texture, buffer and program: calls do nothing
        o.get(0).op('getproperty', 'tex')
        new(o, 'flash.display.BitmapData', 256, 256, False, 0).op('callpropvoid', 'uploadFromBitmapData', 1)
        o.get(0).op('getproperty', 'tex').op('callpropvoid', 'dispose', 0)
    texture(o, 64)
    o.get(0).push(0).push(0x00FF00).op('callpropvoid', 'level', 2)
    case(o, 'after', frag(1, 0, 0), 1)
    o.get(0).op('getproperty', 'ctx').op('callpropvoid', 'present', 0)
    o.get(0).op('getproperty', 'ctx').op('callpropvoid', 'dispose', 0)
    o.trace('context: ', lambda: o.get(1).op('getproperty', 'target').op('getproperty', 'context3D'))
    o.trace('ok').op('returnvoid')
    m.save(HERE / f'{name}.swf')

# ---- clear.swf
m, o = movie()
o.get(0).op('getproperty', 'ctx').push(0).push(1).push(0).op('callpropvoid', 'clear', 3)
o.get(0).op('getproperty', 'ctx').op('callpropvoid', 'present', 0)
o.trace('ok').op('returnvoid')
m.save(HERE / 'clear.swf')
