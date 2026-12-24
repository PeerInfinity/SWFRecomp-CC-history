#!/usr/bin/env python3
"""Probes for w1-gnash-core's LOCAL ORACLE REQUESTS (uncompressed AVM1 SWFs).

two_loads_swf6/7/8.swf  Two overlapping loads on one object, two different
                        files. Prints every onLoad with the document it finds.
ns_seek.swf             (SWF 8) A 2.3 s FLV: prints every NetStream event with
                        the frame and `time`; seeks while playing, while paused,
                        inside the first Play.Stop and after the last one.
                        Needs square.flv next to it (from_gnash/misc-ming.all/
                        NetStream-SquareTest/square.flv).
Run from anywhere: python3 build_probes.py
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / 'ruffle-tests/tests/swfs/regression/_lib'))
from avm1asm import (  # noqa: E402
    ADD2, EQUALS2, GET_VARIABLE, POP, SET_MEMBER, STOP, TRACE, call_method, concat, do_action, get_path,
    get_var, if_, push, set_var, swf_file)

NOT = b'\x12'
NEW_OBJECT = b'\x40'


def function(params, body):
    """Anonymous DefineFunction (type 1), left on the stack."""
    p = b'\0' + struct.pack('<H', len(params)) + b''.join(x.encode() + b'\0' for x in params)
    p += struct.pack('<H', len(body))
    return b'\x9B' + struct.pack('<H', len(p)) + p + body


def new(name, *arg_code):
    return b''.join(reversed(arg_code)) + push(len(arg_code), name) + NEW_OBJECT


def set_new(var, value_code):
    return push(var) + value_code + b'\x1D'


def handler(obj, name, params, body):
    return get_var(obj) + push(name) + function(params, body) + SET_MEMBER


def when(var, value, body):
    """if (var == value) body"""
    return get_var(var) + push(value) + EQUALS2 + NOT + if_(len(body)) + body


def two_loads(version):
    b = b''
    b += set_new('x', new('XML'))
    b += handler('x', 'onLoad', ['ok'],
                 concat('XML onLoad ', get_var('ok'), ' doc=', call_method(get_var('x'), 'toString', discard=False))
                 + TRACE)
    b += call_method(get_var('x'), 'load', push('a.xml')) + call_method(get_var('x'), 'load', push('b.xml'))
    b += set_new('v', new('LoadVars'))
    b += handler('v', 'onLoad', ['ok'],
                 concat('LoadVars onLoad ', get_var('ok'), ' a=', get_path('v', 'a'), ' b=', get_path('v', 'b'))
                 + TRACE)
    b += call_method(get_var('v'), 'load', push('a.txt')) + call_method(get_var('v'), 'load', push('b.txt'))
    b += push('loads issued') + TRACE
    swf_file(HERE / f'two_loads_swf{version}.swf', [do_action(b)] + [b''] * 28 + [do_action(STOP)],
             version=version, frame_rate=24)


def ns_seek():
    seek = lambda t: call_method(get_var('ns'), 'seek', push(t))
    log = lambda *what: concat('f', get_var('f'), ' ', *what, ' time=', get_path('ns', 'time'),
                               ' buf=', get_path('ns', 'bufferLength')) + TRACE
    b = set_var('f', 0) + set_var('stops', 0)
    b += set_new('nc', new('NetConnection')) + call_method(get_var('nc'), 'connect', push(None))
    b += set_new('ns', new('NetStream', get_var('nc')))
    first_stop = log('seek(0) in Stop') + seek(0) + log('after seek')
    on_stop = (push('stops') + get_var('stops') + push(1) + ADD2 + b'\x1D' + when('stops', 1, first_stop))
    is_stop = push('c') + get_path('i', 'code') + b'\x1D' + when('c', 'NetStream.Play.Stop', on_stop)
    b += handler('ns', 'onStatus', ['i'], log(get_path('i', 'code')) + is_stop)
    b += handler('ns', 'onMetaData', ['i'], log('onMetaData'))
    b += call_method(get_var('ns'), 'play', push('square.flv'))
    pause = lambda on: call_method(get_var('ns'), 'pause', push(on))
    step = push('f') + get_var('f') + push(1) + ADD2 + b'\x1D'
    step += when('f', 24, log('seek(1) playing') + seek(1) + log('after seek'))
    step += when('f', 36, log('pause') + pause(True) + seek(0.5) + log('after paused seek'))
    step += when('f', 48, log('resume') + pause(False))
    step += when('f', 240, log('seek(1) after the end') + seek(1) + log('after seek'))
    step += when('f', 340, push('done') + TRACE)
    b += push('_root') + GET_VARIABLE + push('onEnterFrame') + function([], step) + SET_MEMBER + STOP
    swf_file(HERE / 'ns_seek.swf', [do_action(b)], version=8, frame_rate=24)


for v in (6, 7, 8):
    two_loads(v)
ns_seek()
(HERE / 'a.xml').write_text('<a/>')
(HERE / 'b.xml').write_text('<b/>')
(HERE / 'a.txt').write_text('a=1')
(HERE / 'b.txt').write_text('b=2')
