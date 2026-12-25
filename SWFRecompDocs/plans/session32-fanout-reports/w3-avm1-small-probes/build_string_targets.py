"""Probe: which clip a target string names for setMask, Selection.setFocus and ActionStartDrag. SWF 6 and 8."""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / 'ruffle-tests/tests/swfs/regression/_lib'))
from avm1asm import *
from avm1asm import _rec
START_DRAG, END_DRAG = _rec(0x27), _rec(0x28)
GET_PROPERTY = _rec(0x22)
PATHS = ['a','a.child','a/child','a:child','/a','/a/child','/a:child','_level0.a.child','_level0/a/child','_level0:a:child',
 '_root.a','_root/a/child','a/','a:','a/../a','A/CHILD','ref','o.ref','a.s','this','this.a','_parent','/','_level0','','nope']
def body():
    b = set_var('ref', get_path('a','child')) + set_var('a:s','str') + push('o') + push(0) + _rec(0x43) + SET_VARIABLE + set_member(get_var('o'),'ref',get_path('a','child'))
    for c in (get_var('a'), get_path('a','child'), get_var('_root')): b += set_member(c,'tabEnabled',True) + set_member(c,'focusEnabled',True)
    for p in PATHS:
        b += trace_str('path [' + p + ']')
        b += trace_expr('  setMask ', call_method(get_var('m'), 'setMask', p, discard=False)) + call_method(get_var('m'),'setMask',None)
        b += trace_expr('  setFocus ', call_method(get_var('Selection'), 'setFocus', p, discard=False), ' ', call_method(get_var('Selection'),'getFocus',discard=False))
        b += call_method(get_var('Selection'),'setFocus',None)
        # locked to the centre and held at (150, 150): the clip jumps there when the drag ends
        b += push(150, 150, 150, 150, 1, 1, p) + START_DRAG + END_DRAG
        b += trace_expr('  dragged _x: a ', get_path('a','_x'), ' child ', get_path('a','child','_x'), ' root ', get_path('_root','_x'))
        for c in (('a',),('a','child'),('_root',)):
            b += set_member(get_path(*c) if len(c)>1 else get_var(c[0]),'_x',{'a':40,'_root':0}.get(c[0]) if len(c)==1 else 20)
            b += set_member(get_path(*c) if len(c)>1 else get_var(c[0]),'_y',0)
    return b
for v in (6, 8):
    pre = define_shape_rect(3,20,20) + define_sprite(1,[place_object2(1,3)]) + define_sprite(2,[place_object2(1,3)+place_object2(2,1,'child',20,0)])
    swf_file(HERE / f'string_targets_swf{v}.swf', [place_object2(1,2,'a',40,0)+place_object2(2,1,'m',80,0)+do_action(body()+STOP)], version=v, prefix=pre)
