# vs_ci.py <ptimg outdir>: every picture of the run against the results in the tree
import json,glob,re,sys,os
c={}
for f in glob.glob('ruffle-tests/tests/swfs/**/_results/image_results_graphics.json',recursive=True):
    for e in json.load(open(f))['results']: c[(e['suite']+'_'+e['test']).replace('/','_'),re.sub(r'.*__(?=output)','',e['comparison'])if 0 else e['comparison']]=(e['status'],e.get('outliers'),e.get('max_diff'))
n=0
for f in sorted(glob.glob(sys.argv[1]+'/*.txt')):
    k=os.path.basename(f)[:-4]
    for m in re.finditer(r'\[image:([^\]]+)\] (\w+) - (.*)',open(f).read()):
        d=re.search(r'(\d+) outliers',m[3]); x=re.search(r'max difference (\d+)',m[3]); b=(m[2].lower(),int(d[1]) if d else None,int(x[1]) if x else None); a=c.get((k,m[1])); n+=1
        if a!=b: print('STATUS' if not a or a[0]!=b[0] else '      ',k,m[1],a,'->',b)
print(n,'pictures')
