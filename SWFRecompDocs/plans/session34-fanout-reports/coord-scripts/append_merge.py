"""append_merge.py <land scratch> <repo path>: for a document that a branch only added blocks to. Puts the branch's added
blocks of lines at the end of ours (policy) or where the conflict stands (README: both sides kept). Stops if the branch changed old lines."""
import sys,difflib,re
s,f=sys.argv[1:3];k=f.replace('/','_')
o,b,t=(open(f'{s}/{x}.{k}').read() for x in 'obt')
if 'policy' in f:
    bl,tl=b.splitlines(1),t.splitlines(1); add=[]
    for op,i,j,p,q in difflib.SequenceMatcher(None,bl,tl,False).get_opcodes():
        if op=='equal': continue
        assert op=='insert',(op,bl[i:j][:2]); add+=tl[p:q]
    # difflib may shift a block by its shared last/first lines: turn it so that it starts with its heading
    txt=''.join(add); h=txt.index('## '); txt=txt[h:]+(txt[:h] if txt[:h].strip() else '')
    assert txt.count('Decision:**')>=1
    m=o.rstrip('\n')+'\n\n'+txt.strip('\n')+'\n'
else:
    m=open(f'{s}/m.{k}').read(); m=re.sub(r'^(<<<<<<< .*|=======|>>>>>>> .*)\n','',m,flags=re.M)
open(f'{s}/m.{k}','w').write(m); print('merged',f)
c=[l for l in open(f'{s}/conflicts').read().split('\n') if l and l!=f]; open(f'{s}/conflicts','w').write(''.join(x+'\n' for x in c))
