import json,sys,collections
a=json.load(open(sys.argv[1]));b=json.load(open(sys.argv[2]))
print(len(a),collections.Counter(a.values()));print(len(b),collections.Counter(b.values()))
m=collections.defaultdict(list)
for k in sorted(set(a)|set(b)):
  if a.get(k)!=b.get(k): m[(a.get(k),b.get(k))].append(k)
for t,v in m.items(): print(t,len(v),*v)
