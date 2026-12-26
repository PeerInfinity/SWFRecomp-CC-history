"""mkchange.py OUTDIR: movies of 8 frames in which ONE thing changes from frame to frame. The rest of the stage stands still: 12 cells
of _lib/group_alpha.py before the one that changes and 12 after it. Needs REPO=<SWFRecomp-CC>. AVM1 and AVM2 (a1_*, a2_*)."""
import os, struct, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.environ['REPO'] + '/ruffle-tests/tests/swfs/regression/_lib')
sys.argv, OUT = [sys.argv[0], sys.argv[1]], sys.argv[1]
import group_alpha as g, abcasm
from group_alpha import put, alpha, cxform, tag, a1, KINDS, GROUNDS, A, B, C, HALF, MASK, BLUR
N = 8
FX = lambda v: struct.pack('<i', round(v * 65536))
glow = lambda s, r=4: b'\x01\x02' + bytes((255, 120, 0, 255)) + FX(r) + FX(r) + struct.pack('<h', round(s * 256)) + b'\x21'
blur = lambda r: b'\x01\x01' + FX(r) + FX(r) + b'\x08'
def again(depth, cx=None, blend=None, filt=b'', cab=None, xy=None):
    """PlaceObject3 that changes the object at `depth`."""
    d = bytes([1 | (4 if xy else 0) | (8 if cx else 0), (1 if filt else 0) | (2 if blend is not None else 0) | (4 if cab is not None else 0)])
    d += struct.pack('<H', depth) + (g.move(*xy) if xy else b'') + (cx or b'') + filt
    return tag(70, d + (bytes([blend]) if blend is not None else b'') + (bytes([cab]) if cab is not None else b''))
def film(m, frames):
    m.cid += 1
    m.t += tag(39, struct.pack('<HH', m.cid, len(frames)) + b''.join(f + tag(1, b'') for f in frames) + tag(0, b''))
    return m.cid
def still(m, r0):
    body = m.sprite(KINDS['overlap']); modes = (11, 12, 9, 10, 14, 3, 2, 8)
    for r in range(2):
        for c in range(6):
            m.cell(c, r0 + r, m.sprite(GROUNDS + put(3, body, cx=alpha(256 - 19 * c), blend=modes[(c + 6 * r + r0) % 8])), blend=2, cab=r == 1 and c % 2)
W = lambda f, lo, hi: round(lo + (hi - lo) * f / (N - 1))
def child(mode, first, step, kind='overlap', ground=GROUNDS, **parent):
    """A child of a LAYER (or `parent`): placed with `first`, changed by step(frame)."""
    def make(m):
        k = m.sprite(KINDS[kind])
        return film(m, [ground + put(3, k, blend=mode, **first)] + [again(3, **step(f)) for f in range(1, N)]), {**dict(blend=2), **parent}
    return make
def parent(first, step, blend=11, **kid):
    """The LAYER itself changes; its child is in `blend`."""
    def make(m): return m.sprite(GROUNDS + put(3, m.sprite(KINDS['overlap']), blend=blend, **kid)), first, step
    return make
def paint_moves(m):
    """The two paints of an INVERT child meet elsewhere."""
    k = film(m, [put(1, A) + put(2, B)] + [again(2, xy=(f, f / 2)) for f in range(1, N)])
    return m.sprite(put(1, HALF) + put(2, k, blend=10)), dict(blend=2)
def group_in(m):
    k = film(m, [put(1, m.sprite(put(1, A) + put(2, B)), blend=2)] + [again(1, cx=alpha(256 - 30 * f)) for f in range(1, N)])
    return m.sprite(put(1, HALF) + put(2, k, blend=9)), dict(blend=2)
tint = lambda f: cxform((256, 256, 256, 256), (0, 0, 0, W(f, 0, -120)))
MOV = dict(
    alpha_alpha=child(11, dict(cx=alpha(256)), lambda f: dict(cx=alpha(W(f, 256, 20)))),
    alpha_erase=child(12, dict(cx=alpha(256)), lambda f: dict(cx=alpha(W(f, 256, 20)))),
    alpha_invert=child(10, dict(cx=alpha(256)), lambda f: dict(cx=alpha(W(f, 256, 20))), ground=put(1, HALF)),
    tint_alpha=child(11, dict(cx=tint(0)), lambda f: dict(cx=tint(f))),
    tint_erase=child(12, dict(cx=tint(0)), lambda f: dict(cx=tint(f))),
    tint_layer=child(2, dict(cx=tint(0)), lambda f: dict(cx=cxform((256, 256 - 20 * f, 256, 256), (0, 9 * f, 0, -8 * f)))),
    mode=child(11, {}, lambda f: dict(blend=(11, 12, 9, 10, 14, 3, 2, 8)[f]), ground=put(1, HALF)),
    mode_cached=child(11, {}, lambda f: dict(blend=(11, 12, 9, 10, 14, 3, 2, 8)[f]), ground=put(1, HALF), blend=0, cab=True),
    child_cab=child(10, {}, lambda f: dict(cab=f % 2), ground=put(1, HALF)),
    cab_layer=parent(dict(blend=2), lambda f: dict(cab=f % 2)), cab_plain=parent(dict(), lambda f: dict(cab=f % 2)),
    cab_invert=parent(dict(blend=2), lambda f: dict(cab=f % 2), 10), cab_plain_invert=parent(dict(), lambda f: dict(cab=f % 2), 10),
    parent_alpha=parent(dict(blend=2), lambda f: dict(cx=alpha(256 - 30 * f))), parent_mode=parent(dict(blend=2), lambda f: dict(blend=(2, 3, 2, 4, 8, 14, 13, 2)[f])),
    glow_child=child(0, dict(filt=glow(.2)), lambda f: dict(filt=glow(.2 + .3 * f))), glow_erase=child(12, dict(filt=glow(.2)), lambda f: dict(filt=glow(.2 + .3 * f))),
    blur_child=child(0, dict(filt=blur(1)), lambda f: dict(filt=blur(1 + f))), glow_parent=parent(dict(blend=2, filt=glow(.2)), lambda f: dict(filt=glow(.2 + .3 * f))),
    glow_stage=parent(dict(filt=glow(.2)), lambda f: dict(filt=glow(.2 + .3 * f)), 0), paint_moves=paint_moves, group_in=group_in)
def write(name, vm, make, ver=13):
    m = g.Movie(240, 200); still(m, 0)
    r = make(m); step = r[2] if len(r) > 2 else None
    m.cell(3, 2, r[0], **r[1]); d = m.depth; still(m, 3)
    s = m.stage; low = b''
    if vm == 2:
        a = abcasm.Movie(version=ver, base='flash.display.MovieClip', name='Test', sealed=False); a.iinit.trace('drawn')
        s += tag(82, struct.pack('<I', 1) + b'\0' + a.abc()) + tag(76, struct.pack('<HH', 1, 0) + b'Test\0')
    body = a1.stage_rect(240, 200) + struct.pack('<HH', 24 << 8, N) + tag(69, struct.pack('<I', 8 if vm == 2 else 0)) + tag(9, b'\xff' * 3) + m.t + s
    for f in range(N): body += (again(d, **step(f)) if step and f else b'') + tag(1, b'')
    body += tag(0, b''); p = f'{OUT}/a{vm}_{name}'; os.makedirs(p, exist_ok=True)
    open(p + '/test.swf', 'wb').write(b'FWS' + bytes([ver]) + struct.pack('<I', len(body) + 8) + body)
    open(p + '/output.txt', 'w').write('drawn\n' if vm == 2 else '')
    open(p + '/test.toml', 'w').write(f'num_ticks = {N}\n\n' + ''.join(f'[image_comparisons.f{i}]\ntolerance = 0\ntrigger = {i}\n\n' for i in range(1, N + 1)) + '[player_options]\nwith_renderer = { optional = false, quality = "high" }\n')
if __name__ == '__main__':
    for k, v in MOV.items():
        for vm in (1, 2): write(k, vm, v)
    print(len(MOV) * 2, 'movies')
