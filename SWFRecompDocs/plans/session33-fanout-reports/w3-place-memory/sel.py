import re,os,sys
from pathlib import Path
S=Path('.'); out=[]
pat=re.compile(rb'tagRemoveObject|removeMovieClip|actionRemoveSprite|actionCloneSprite|duplicateMovieClip|attachMovie|unloadMovie|unloadClip|loadMovie|loadClip|actionGetURL2|swapDepths|createEmptyMovieClip|removeTextField|createTextField')
place=re.compile(rb'tagPlaceObject2\w*\(app_context, (\d+), (\d+)')
from collections import Counter
cnt=Counter()
for c in ('avm1','from_gnash','from_shumway','timeline','visual','mixed_avm','regression'):
    for t in sorted((S/c).rglob('test.swf')):
        d=t.parent; b=b''
        for f in list((d/'RecompiledTags').glob('*.c'))+list((d/'RecompiledScripts').glob('*.c')): b+=f.read_bytes()
        cnt[c,'all']+=1
        avm2=b'avm2' in b and b'actionCallMethod' not in b
        pl=Counter(m.group(1) for m in place.finditer(b))
        if pat.search(b) or (any(v>1 for v in pl.values())):
            if avm2 and c!='mixed_avm': cnt[c,'avm2skip']+=1; continue
            out.append(f'{c}\t{d.relative_to(S/c)}'); cnt[c]+=1
open(sys.argv[1],'w').write('\n'.join(out)+'\n'); print(len(out),dict(cnt))
