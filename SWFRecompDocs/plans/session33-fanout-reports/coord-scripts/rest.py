# rest.py <rows> <sum...> : rows not yet in the sums
import re,sys
d=set()
for f in sys.argv[2:]:
    for l in open(f):
        m=re.match(r'(\S+) \[1/1\] (\S+?)\.\.\.',l)
        if m: d.add(m[1]+' '+m[2])
print('\n'.join(l.strip() for l in open(sys.argv[1]) if l.strip() and l.strip() not in d))
