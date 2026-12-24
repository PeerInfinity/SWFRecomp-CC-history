"""Identity of the native classes: is it one object however a script reaches it?

  python3 mk_identity.py OUTDIR     (needs avm1asm.py beside it)

For every class, one line:  <tag> X: enum name inst borrow proto cross
  enum    the value a for..in over the unhidden _global (or its package) found === the one read by name
  inst    new X().__proto__.constructor === X   (new through a variable)
  named   new X().__proto__ === X.prototype     (new by name)
  borrow  X.prototype.constructor === X, and a method taken from an instance === the prototype's
  root    === the class the root movie sees (only in a child)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from avm1asm import *  # noqa
ENUM2, IF, JUMP, STRICT, NEWM = op(0x55), 0x9d, 0x99, op(0x66), op(0x53)
STORE0 = op(0x87, b'\0')
TOP = '''TextSnapshot:getText PrintJob:start MovieClipLoader:loadClip LocalConnection:send Video:clear
TextFormat:getTextExtent TextField:getDepth Button:getDepth LoadVars:load XML:load XMLNode:appendChild Sound:start
Array:push String:charAt Date:getTime Boolean:toString Number:toString RemoteLSOUsage: AssetCache: AsSetupError:
Error:toString ContextMenu:copy ContextMenuItem:copy SharedObject:flush Microphone:setRate Camera:setMode
NetStream:play NetConnection:connect Color:setRGB AsBroadcaster: XMLSocket:connect MovieClip:play Object:toString
Function:call'''.split()
PKG = '''flash.geom.Matrix:clone flash.geom.Point:clone flash.geom.Rectangle:clone flash.geom.ColorTransform:concat
flash.filters.BlurFilter:clone flash.filters.GlowFilter:clone flash.filters.BitmapFilter:clone
flash.display.BitmapData:clone flash.net.FileReference:browse flash.net.FileReferenceList:browse
flash.external.ExternalInterface: System.Product:launch'''.split()

def setv(n, code): return push(n) + code + SETVAR
def eq(a, b): return a + b + STRICT
def new_by_name(x): return push(0, x) + NEWOBJ
def new_var(var): return push(0, var) + NEWOBJ
def new_path(p):
    o, _, m = p.rpartition('.')
    return push(0) + get(o) + push(m) + NEWM
def unhide(obj): return push(1, 0, NULL) + obj + push(4, 'ASSetPropFlags') + CALLF + POP
def enum_into(var, obj):   # var[k] = obj[k] for k in obj
    body = get(var) + push(Reg(0)) + obj + push(Reg(0)) + GETMEM + SETMEM
    loop = STORE0 + push(NULL) + EQ2 + op(IF, struct.pack('<h', len(body) + 5)) + body
    loop += op(JUMP, struct.pack('<h', -(len(loop) + 5)))
    return setv(var, new_by_name('Object')) + obj + ENUM2 + loop

def blocks(tagname, child):
    out = [unhide(get('_global')) + enum_into('eg', get('_global'))]
    pk = sorted({c.split(':')[0].rpartition('.')[0] for c in PKG})
    for i, p in enumerate(pk):
        out.append(unhide(get(p)) + enum_into('ep%d' % i, get(p)))
    for c in TOP + PKG:
        x, m = c.split(':')
        o, _, leaf = x.rpartition('.')
        ev = 'ep%d' % pk.index(o) if o else 'eg'
        code = setv('C', get(x)) + setv('iv', new_var('C')) + setv('in', new_path(x) if o else new_by_name(x))
        P = get(x) + push('prototype') + GETMEM
        parts = ['%s %s: type=' % (tagname, x), get('C') + TYPEOF, ' enum=', eq(get(ev) + push(leaf) + GETMEM, get('C')),
                 ' inst=', eq(get('iv') + push('__proto__') + GETMEM + push('constructor') + GETMEM, get('C')),
                 ' named=', eq(get('in') + push('__proto__') + GETMEM, P),
                 ' ctor=', eq(P + push('constructor') + GETMEM, get('C'))]
        if m:
            parts += [' borrow=', eq(get('iv') + push(m) + GETMEM, P + push(m) + GETMEM), ' ', get('iv') + push(m) + GETMEM + TYPEOF]
        if child:
            parts += [' root=', eq(get('_root.r_' + leaf), get('C'))]
        out.append(code + trace_concat(*parts))
    return out

def movie(ver, bl):
    return swf(ver, b'', [b''.join(doaction(b) for b in bl) + doaction(STOP)], w=200, h=150)
def root(ver, tagname):
    b = [setv('r_' + c.split(':')[0].rpartition('.')[2], get(c.split(':')[0])) for c in TOP + PKG]
    f = doaction(b''.join(b)) + doaction(callm('_root', 'createEmptyMovieClip', 'c', 1) + callm('c', 'loadMovie', 'child.swf'))
    last = b''.join(doaction(x) for x in blocks(tagname, False)) + doaction(STOP)
    return swf(ver, b'', [f] + [b''] * 8 + [last], w=200, h=150)

def main():
    out = sys.argv[1]
    for d, rv, cv in (('identity_v8', 8, 0), ('identity_v6', 6, 0), ('identity_v6root_v8child', 6, 8), ('identity_v8root_v6child', 8, 6)):
        os.makedirs(os.path.join(out, d), exist_ok=True)
        w = lambda n, b: open(os.path.join(out, d, n), 'wb').write(b)
        if cv:
            w('test.swf', root(rv, 'root-v%d' % rv)); w('child.swf', movie(cv, blocks('child-v%d' % cv, True)))
        else:
            w('test.swf', movie(rv, blocks('v%d' % rv, False)))
        open(os.path.join(out, d, 'test.toml'), 'w').write('num_ticks = 12\n')
        open(os.path.join(out, d, 'output.txt'), 'w').write('')
if __name__ == "__main__": main()
