"""Hard-links identical files of a kept build folder (nothing is lost)."""
import os,hashlib,sys
S=sys.argv[2]+'/'; seen={}; saved=0
for d,_,fs in os.walk(S+sys.argv[1]):
    for f in fs:
        p=d+'/'+f; st=os.lstat(p)
        if not os.path.isfile(p) or os.path.islink(p) or st.st_size<8192 or f.startswith('test_run'): continue
        if st.st_nlink>1: continue
        key=(st.st_size,st.st_mode,hashlib.md5(open(p,'rb').read()).digest()); q=seen.get(key)
        if q is None: seen[key]=p; continue
        try: os.link(q,p+'.lnk_'); os.replace(p+'.lnk_',p); saved+=st.st_size
        except OSError: seen[key]=p
print(sys.argv[1],saved>>20,'MB')
