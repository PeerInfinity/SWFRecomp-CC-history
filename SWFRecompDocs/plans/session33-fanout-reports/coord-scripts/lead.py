import re,sys
s=open(sys.argv[1]).read()
ix=re.search(r'glyph_path_index\[\d+\]\[2\] =\s*\{(.*?)\n\};',s,re.S).group(1); pd=re.search(r'glyph_path_data\[\d+\]\[3\] =\s*\{(.*?)\n\};',s,re.S).group(1)
I=[tuple(map(int,x)) for x in re.findall(r'\{ (\d+)u, (\d+)u \}',ix)]; P=[tuple(float(v) for v in re.findall(r'-?[\d.]+(?=f)',l)) for l in pd.strip().split('\n')]
bad=[(k,a,n) for k,(a,n) in enumerate(I) if n and P[a][0]!=5.0]
print(len(I),'glyphs; without a leading move:',[b[0] for b in bad])
for k,a,n in bad[:3]: print(k,P[a:a+n])
