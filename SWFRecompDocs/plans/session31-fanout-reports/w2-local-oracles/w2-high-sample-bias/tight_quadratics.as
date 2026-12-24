package { import flash.display.*;
[SWF(width="900",height="620",backgroundColor="#ffffff",frameRate="12")]
public class Test extends Sprite { public function Test() {
 // rows: scale (1,1) (2,1) (4,1) (1,4); columns: angle at the control point 20, 45, 90 degrees, then lineStyle 4 instead of 10 at 45
 var sc:Array=[[1,1],[2,1],[4,1],[1,4]], ys:Array=[20,90,160,230];
 for (var r:int=0;r<4;r++) { var x:Number=20; for (var c:int=0;c<4;c++) {
  var a:Number=[20,45,90,45][c]*Math.PI/360, h:Number=[50,40,25,40][c], w:Number=h*Math.tan(a);
  var s:Shape=new Shape(); s.graphics.lineStyle(c==3?4:10,0); s.graphics.moveTo(10,5+h); s.graphics.curveTo(10+w,5,10+2*w,5+h);
  s.scaleX=sc[r][0]; s.scaleY=sc[r][1]; s.x=x; s.y=ys[r]; addChild(s); trace(r,c,"at",s.x,s.y,"w",w,"h",h,"scale",sc[r]); x+=(2*w+30)*sc[r][0]+10; } }
 trace("// Done"); } } }
