"""prof.py FILE: self cost by function of a callgrind file"""
import re,sys,collections
n={};c=collections.Counter();fn=None;skip=0
for l in open(sys.argv[1]):
    if l.startswith('fn='):
        m=re.match(r'fn=\((\d+)\)(?: (.*))?',l); 
        if m[2]: n[m[1]]=m[2].strip()
        fn=m[1]
    elif l.startswith('cfn='):
        m=re.match(r'cfn=\((\d+)\)(?: (.*))?',l)
        if m[2]: n[m[1]]=m[2].strip()
    elif l.startswith('calls='): skip=1
    elif l[0] in '0123456789+-*' and fn:
        if skip: skip=0; continue
        p=l.split()
        if len(p)>1: c[fn]+=int(p[1])
for k,v in c.most_common(14): print(f'{v/12e6:8.2f} M  {n.get(k,k)}')
