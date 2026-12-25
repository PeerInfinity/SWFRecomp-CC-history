#!/usr/bin/env python3
"""The methods of Object.prototype with an array, a function and a clip as `this`.

A native method gets a bare pointer, and an array is not laid out like an object:
isPropertyEnumerable, watch, unwatch and addProperty walked an array as if it were an
object (reads outside its memory), and valueOf through .call returned it as an object.
Every method is called directly and through Function.prototype.call. Probe for a Flash capture:
the wide form of regression/avm1_object_proto_array_receiver.
"""
import struct
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / 'ruffle-tests/tests/swfs/regression/_lib'))
from avm1asm import *  # noqa

INIT_ARRAY = b'\x42'
RETURN = b'\x3e'


def function(params, body):
    """Anonymous DefineFunction, left on the stack."""
    p = b'\x00' + struct.pack('<H', len(params)) + b''.join(x.encode() + b'\x00' for x in params)
    p += struct.pack('<H', len(body))
    return b'\x9b' + struct.pack('<H', len(p)) + p + body


def both(who, method, *args):
    """who.method(args) and Object.prototype.method.call(who, args), traced on one line."""
    label = who + '.' + method + '(' + ', '.join(x for x in args if isinstance(x, str)) + ') '
    direct = call_method(get_var(who), method, *args, discard=False)
    called = call_method(get_path('Object', 'prototype', method), 'call', get_var(who), *args, discard=False)
    return trace_expr(label, direct, ' ', called)


def main():
    code = set_var('a', push('y', 'x', 2) + INIT_ARRAY)
    code += set_member(get_var('a'), 'foo', 1)
    code += set_var('f', function([], b''))
    code += set_member(get_var('f'), 'foo', 1)
    code += call_method(get_var('_root'), 'createEmptyMovieClip', 'm', 1)
    code += set_member(get_var('m'), 'foo', 1)
    for who in ('a', 'f', 'm'):
        for name in ('0', '7', 'length', 'foo', 'nope'):
            for method in ('hasOwnProperty', 'isPropertyEnumerable'):
                code += both(who, method, name)
        same = call_method(get_path('Object', 'prototype', 'valueOf'), 'call', get_var(who), discard=False)
        code += trace_expr(who + '.valueOf ',
                           call_method(get_var(who), 'valueOf', discard=False) + get_var(who) + STRICT_EQUALS, ' ',
                           same + get_var(who) + STRICT_EQUALS)
    getter = function([], push('got') + RETURN)
    add = get_path('Object', 'prototype', 'addProperty')
    for who in ('a', 'f', 'm'):
        code += trace_expr(who + '.addProperty ',
                           call_method(add, 'call', get_var(who), 'virt', getter, None, discard=False), ' ',
                           get_path(who, 'virt'), ' ',
                           call_method(get_var(who), 'isPropertyEnumerable', 'virt', discard=False))
    watcher = function(['name', 'old', 'new'], push('new') + GET_VARIABLE + RETURN)
    for who in ('a', 'f'):
        code += trace_expr(who + '.watch ',
                           call_method(get_path('Object', 'prototype', 'watch'), 'call', get_var(who), 'w', watcher,
                                       discard=False), ' ',
                           call_method(get_path('Object', 'prototype', 'unwatch'), 'call', get_var(who), 'w',
                                       discard=False), ' ',
                           call_method(get_path('Object', 'prototype', 'unwatch'), 'call', get_var(who), 'w',
                                       discard=False))
    code += trace_expr('a ', get_var('a'), ' ', get_path('a', 'length'))
    swf_file(HERE / 'test.swf', [do_action(code + STOP)], version=8)


if __name__ == '__main__':
    main()
