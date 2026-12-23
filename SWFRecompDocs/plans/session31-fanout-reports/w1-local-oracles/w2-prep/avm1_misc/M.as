import flash.display.BitmapData; import flash.geom.*; import flash.filters.*;
class M {
 static function px(b){ var a=[]; for (var i=0;i<b.width;i++) a.push((b.getPixel32(i,0)>>>0).toString(16)); return a.join(","); }
 static function main(mc) {
  var ms=[0,1,128,255,256,257,512,-1,2147483648,-2147483648,4294967297];
  for (var i=0;i<ms.length;i++) { var m=ms[i];
   var s=new BitmapData(2,1,true,0xff80c040), d=new BitmapData(2,1,true,0xff402010);
   d.merge(s,new Rectangle(0,0,1,1),new Point(0,0),m,m,m,m); trace("merge "+m+": "+px(d)); }
  var s2=new BitmapData(4,1,true,0xff80c040); s2.setPixel32(1,0,0xff112233);
  var d2=new BitmapData(4,1,true,0xff000000);
  var f=new DisplacementMapFilter(undefined,new Point(0,0),1,2,20,20,"clamp",0,1); 
  trace("map undefined "+d2.applyFilter(s2,s2.rectangle,new Point(0,0),f)+" "+px(d2));
  var mp=new BitmapData(4,1,true,0xffffffff); d2=new BitmapData(4,1,true,0xff000000);
  f=new DisplacementMapFilter(mp,new Point(0,0),1,2,2,0,"clamp",0,1); trace("map ok "+d2.applyFilter(s2,s2.rectangle,new Point(0,0),f)+" "+px(d2));
  mp.dispose(); d2=new BitmapData(4,1,true,0xff000000); trace("map disposed "+d2.applyFilter(s2,s2.rectangle,new Point(0,0),f)+" "+px(d2));
  f=new ColorMatrixFilter([1,0,0,0,200,0,1,0,0,100,0,0,1,0,50,0,0,0,1,0]); var tr=new BitmapData(3,1,true,0); tr.setPixel32(1,0,0x80402010); tr.setPixel32(2,0,0xff402010); d2=new BitmapData(3,1,true,0xff000000);
  trace("colormatrix "+tr.applyFilter(tr,tr.rectangle,new Point(0,0),f)+" "+px(tr));
  f=new ColorMatrixFilter([1,0,0,0,200,0,1,0,0,100,0,0,1,0,50,0,0,0,1,64]); tr=new BitmapData(3,1,true,0); tr.setPixel32(1,0,0x80402010); tr.applyFilter(tr,tr.rectangle,new Point(0,0),f); trace("colormatrix alpha+64 "+px(tr));
  var c=mc.createEmptyMovieClip("c",1); c.lineStyle(2,0); c.beginFill(0xff0000); c.moveTo(0,0); c.lineTo(20,0); c.lineTo(20,20);
  var b=new BitmapData(24,24,true,0); b.draw(c); trace("open fill+line, no endFill: diag "+(b.getPixel32(10,10)>>>0).toString(16)+" inside "+(b.getPixel32(15,5)>>>0).toString(16)+" b="+c._width+","+c._height);
  c.endFill(); b=new BitmapData(24,24,true,0); b.draw(c); trace("after endFill: diag "+(b.getPixel32(10,10)>>>0).toString(16)+" inside "+(b.getPixel32(15,5)>>>0).toString(16));
  trace("// Done");
 } }
