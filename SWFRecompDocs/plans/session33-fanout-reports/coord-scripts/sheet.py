import sys,glob; from PIL import Image
fs=sorted(glob.glob(sys.argv[1])); W=int(sys.argv[2]); im=Image.new('RGB',(W*330,((len(fs)-1)//W+1)*330))
for i,f in enumerate(fs): im.paste(Image.open(f).convert('RGB').resize((330,330)),(i%W*330,i//W*330)); print(f.split('/')[-1],end=' ')
im.save(sys.argv[3])
