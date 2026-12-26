import json,sys,glob,os
for f in sorted(glob.glob(sys.argv[1]+'/*.json')):
    d=json.load(open(f)); rows=d.get('results') or d.get('tests') or d
    rows=rows if isinstance(rows,list) else list(rows.values())
    for r in rows:
        if not isinstance(r,dict): continue
        im=r.get('images') or r.get('image_results') or r.get('image_comparisons')
        print(os.path.basename(f)[:-5], r.get('status'), json.dumps(im)[:260] if im else sorted(r))
