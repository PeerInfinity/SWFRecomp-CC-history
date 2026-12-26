"""hits.py OUT LABELS: kept/scan/near per frame of frames 5 on"""
import re,sys,glob,os
o=sys.argv[1]
for t in sorted(os.listdir(f'{o}/{sys.argv[2]}/bench')):
    row=f'{t:28}'
    for l in sys.argv[2:]:
        r=[dict(re.findall(r'(\w+)=(\d+)',x)) for x in open(f'{o}/{l}/bench/{t}/err.txt',errors='replace') if x.startswith('RC ')][5:]
        m=lambda k: sum(int(x.get(k,0)) for x in r)/max(len(r),1)
        k,s,n=m('kept'),m('scan'),m('near'); row+=f' | {l}: kept {k:6.1f} scan {s:6.1f} hit {100*k/max(k+s,1e-9):5.1f}% near {n:5.1f} draws {m("draw"):5.0f} verts {m("verts"):8.0f} KB {(m("wbB")+m("wtB"))/1024:6.0f} n{len(r)}'
    print(row)
