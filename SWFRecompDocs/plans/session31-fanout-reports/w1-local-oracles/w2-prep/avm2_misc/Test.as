package {
import flash.display.*; import flash.geom.*; import flash.net.*; import flash.utils.*; import flash.text.*; import flash.filters.*;
public class Test extends Sprite {
 private function t(name:String, f:Function):void { try { f(); } catch(e:*) { trace(name+" THREW "+e); } }
 private function bounds(n:String, s:Shape):void { addChild(s); var r:Rectangle=s.getBounds(this);
  trace(n+": w="+s.width+" h="+s.height+" b="+r+" hit="+s.hitTestPoint(12,12,true)+" hitbox="+s.hitTestPoint(12,12,false)); removeChild(s); }
 private function px(b:BitmapData):String { var a:Array=[]; for (var i:int=0;i<b.width;i++) a.push(b.getPixel32(i,0).toString(16)); return a.join(","); }
 public function Test() {
  t("tri", function():void {
   var v:Vector.<Number>=Vector.<Number>([0,0,40,0,0,40]); var s:Shape;
   s=new Shape(); s.graphics.beginFill(0xff0000); s.graphics.drawTriangles(v); bounds("tri fill",s);
   s=new Shape(); s.graphics.lineStyle(4); s.graphics.drawTriangles(v); bounds("tri line4",s);
   s=new Shape(); s.graphics.lineStyle(4); s.graphics.beginFill(0xff); s.graphics.drawTriangles(v); s.graphics.endFill(); bounds("tri fill+line4",s);
   s=new Shape(); s.graphics.drawTriangles(v); bounds("tri none",s);
   s=new Shape(); s.graphics.beginFill(0xff0000); s.graphics.drawTriangles(Vector.<Number>([0,0,40,0,0,40,60,60,90,60,60,90]),Vector.<int>([0,1,2])); bounds("tri indexed, unused verts",s);
   s=new Shape(); s.graphics.beginFill(0xff0000); s.graphics.drawTriangles(v,null,null,"positive"); bounds("tri culled positive",s);
   s=new Shape(); s.graphics.beginFill(0xff0000); s.graphics.drawTriangles(v,null,null,"negative"); bounds("tri culled negative",s);
   s=new Shape(); s.graphics.beginBitmapFill(new BitmapData(8,8,false,0xff00)); s.graphics.drawTriangles(v,null,Vector.<Number>([0,0,1,0,0,1])); bounds("tri bitmap uv",s);
  });
  for each (var q:Number in [NaN,Infinity,-Infinity,0x80000000,-2147483649,4294967297,1.6,-0.6]) (function(q:Number):void {
   t("dest "+q, function():void {
    var src:BitmapData=new BitmapData(3,1,true,0xff112233); var d:BitmapData; var r:Rectangle=new Rectangle(0,0,2,1);
    d=new BitmapData(4,1,true,0xff000000); d.copyPixels(src,r,new Point(q,0)); trace("copyPixels x="+q+": "+px(d));
    d=new BitmapData(4,1,true,0xff000000); d.copyChannel(src,r,new Point(q,0),1,1); trace("copyChannel x="+q+": "+px(d));
    d=new BitmapData(4,1,true,0xff000000); d.paletteMap(src,r,new Point(q,0)); trace("paletteMap x="+q+": "+px(d));
    d=new BitmapData(4,1,true,0xff000000); d.threshold(src,r,new Point(q,0),">=",0,0xffabcdef); trace("threshold x="+q+": "+px(d));
    d=new BitmapData(4,1,true,0xff000000); d.merge(src,r,new Point(q,0),256,256,256,256); trace("merge x="+q+": "+px(d));
    d=new BitmapData(4,1,true,0xff000000); d.copyPixels(src,new Rectangle(q,0,2,1),new Point(0,0)); trace("copyPixels srcx="+q+": "+px(d));
   }); })(q);
  t("perlin", function():void {
   for each (var c:Array in [[8,4,1,1,false,false,7,false],[8,4,2,1,false,true,7,false],[8,4,1,5,true,true,15,false],[8,4,2,9,false,false,7,true],[5,3,1,0,false,true,1,false],[8,4,1,-3,false,false,7,false],[8,4,3,77,true,true,7,false]]) {
    var b:BitmapData=new BitmapData(8,4,true,0xff102030); b.perlinNoise(c[0],c[1],c[2],c[3],c[4],c[5],c[6],c[7]);
    var a:Array=[]; for (var y:int=0;y<4;y++) for (var x:int=0;x<8;x++) a.push(b.getPixel32(x,y).toString(16)); trace("perlin "+c+": "+a.join(","));
   }
   b=new BitmapData(8,2,false,0); b.perlinNoise(6,6,2,3,false,true,7,true,[new Point(1.5,0),new Point(0,2)]); trace("perlin offsets: "+px(b));
  });
  t("regexp", function():void { trace('Z '+"ab\n".search(/ab\Z/)+" "+"ab".search(/ab\Z/)+" "+"abZ".search(/ab\Z/)+" "+"ab\nc".search(/ab\Z/)); });
  t("urlstream", function():void { var u:URLStream=new URLStream(); try{u.endian="x"}catch(e:*){trace("endian x "+e)} try{u.endian=null}catch(e:*){trace("endian null "+e)} });
  t("gdyn", function():void { for each (var o:* in [new GraphicsSolidFill(),new GraphicsEndFill(),new GraphicsStroke(),new GraphicsBitmapFill(),new GraphicsGradientFill(),new GraphicsShaderFill(),new GraphicsTrianglePath(),new GraphicsPath()]) { try { o.foo=1; trace(getQualifiedClassName(o)+" dynamic"); } catch(e:*) { trace(getQualifiedClassName(o)+" "+e); } } });
  t("cubic", function():void { trace("cubic "+("cubicCurveTo" in graphics)); });
  t("notif", function():void {
   var x:XML=<a b="1"><c>t</c><d/></a>;
   var f:Function=function(target:*,cmd:String,tgt:*,value:*,detail:*):void { trace("  "+cmd+" | target="+XML(tgt).toXMLString().replace(/\n/g,"")+" | value="+(value is XML?XML(value).toXMLString():value)+" ("+typeof value+") | detail="+(detail is XML?XML(detail).toXMLString():detail)+" ("+typeof detail+")"); };
   x.setNotification(function(ct:Object,cmd:String,tgt:Object,value:Object,detail:Object):void{f(ct,cmd,tgt,value,detail)});
   trace("append"); x.appendChild(<e/>); trace("prepend"); x.prependChild(<p/>); trace("replace c"); x.c=<c2/>; trace("replace text"); x.c2="hi"; trace("replace()"); x.replace("d",<dd/>); trace("setChildren"); x.dd.setChildren("zz"); trace("delete"); delete x.e; trace("ns"); x.addNamespace(new Namespace("q","urn:q")); trace("rmns"); x.removeNamespace(new Namespace("q","urn:q")); trace("setName"); x.setName("a2"); trace("attr"); x.@b="2"; x.@n="3"; trace("delattr"); delete x.@b; trace("setNamespace"); x.setNamespace(new Namespace("urn:z")); trace("insert"); x.insertChildAfter(null,<i/>);
  });
  t("filters", function():void { for each (var st:Number in [200,255,256,300,-1,1e10,1.234]) { var g:GlowFilter=new GlowFilter(0,1,4,4,st); var s:Shape=new Shape(); s.filters=[g]; trace("strength "+st+": "+g.strength+" -> "+s.filters[0].strength); } });
  t("tf", function():void {
   var red:TextFormat=new TextFormat(null,null,0xff0000), blue:TextFormat=new TextFormat(null,null,0xff);
   for each (var on:Boolean in [false,true]) {
    var mk:Function=function(s:String):TextField { var f:TextField=new TextField(); if(on) addChild(f); f.text=s; return f; };
    var show:Function=function(n:String,f:TextField):void { var o:Array=[]; for (var i:int=0;i<f.length;i++) o.push(uint(f.getTextFormat(i,i+1).color).toString(16)); trace((on?"on ":"off ")+n+": ["+f.text.replace(/\r/g,"|")+"] "+o.join(",")+" def="+uint(f.defaultTextFormat.color).toString(16)+" sel="+f.selectionBeginIndex+","+f.selectionEndIndex); };
    var f:TextField;
    f=mk("aabb"); f.setTextFormat(red,0,2); f.setTextFormat(blue,2,4); f.replaceText(2,2,"X"); show("insert between",f);
    f=mk("aabb"); f.setTextFormat(red,0,2); f.setTextFormat(blue,2,4); f.replaceText(1,3,"X"); show("replace across",f);
    f=mk("aabb"); f.setTextFormat(red,0,2); f.setTextFormat(blue,2,4); f.replaceText(0,0,"X"); show("insert at 0",f);
    f=mk("aabb"); f.setTextFormat(red,0,2); f.setTextFormat(blue,2,4); f.setSelection(1,3); f.replaceSelectedText("X"); show("replaceSelectedText 1-3",f);
    f=mk("aabb"); f.setTextFormat(blue,2,4); f.appendText("X"); show("append",f);
    f=mk("aa\rbb"); f.multiline=true; f.setTextFormat(red,0,2); f.setTextFormat(blue,3,5); f.appendText("X"); show("append 2 paragraphs",f);
    f=mk("aa\r"); f.multiline=true; f.setTextFormat(red,0,3); f.appendText("X"); show("append after trailing break",f);
    f=mk(""); f.multiline=true; f.htmlText="<p><font color='#ff0000'>aa</font></p><p><font color='#0000ff'>bb</font></p>"; f.appendText("X"); show("append after html paragraphs",f);
    f=mk(""); f.multiline=true; f.htmlText="<font color='#ff0000'>aa</font><a href='x'>bb</a>"; f.appendText("X"); show("append after link",f); trace("   html="+f.htmlText);
   } });
  t("hitArea", function():void {
   var a:Sprite=new Sprite(), h:Sprite=new Sprite(); a.graphics.beginFill(0); a.graphics.drawRect(0,0,20,20); h.graphics.beginFill(0); h.graphics.drawRect(100,0,20,20); addChild(a); addChild(h); a.hitArea=h;
   trace("hitArea own "+a.hitTestPoint(10,10,true)+" area "+a.hitTestPoint(110,10,true)+" under "+getObjectsUnderPoint(new Point(110,10)).length+","+getObjectsUnderPoint(new Point(10,10)).length);
  });
  trace("// Done");
 } } }
