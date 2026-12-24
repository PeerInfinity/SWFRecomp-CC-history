package { import flash.display.*; import flash.text.*;
public class Test extends Sprite {
 private function p(w:String, f:TextFormat):void { trace("  " + w + " align " + f.align + " blockIndent " + f.blockIndent + " indent " + f.indent + " left " + f.leftMargin + " right " + f.rightMargin + " leading " + f.leading + " bullet " + f.bullet + " size " + f.size + " bold " + f.bold + " spacing " + f.letterSpacing + " tabs " + f.tabStops); }
 private function all():TextFormat { var f:TextFormat = new TextFormat("_sans", 20, 0xff0000, true); f.align = "right"; f.blockIndent = 3; f.indent = 4; f.leftMargin = 5; f.rightMargin = 6; f.leading = 7; f.bullet = true; f.letterSpacing = 2; f.tabStops = [30, 60]; return f; }
 private function after(w:String, t:TextField):void { trace(w); p("default", t.defaultTextFormat); p("text", t.getTextFormat(0, 1)); }
 public function Test() {
  var a:TextField = new TextField(); a.defaultTextFormat = all(); a.htmlText = "y"; after("default set, html y", a); trace(a.htmlText);
  a.text = "q"; after("then text q", a);
  a = new TextField(); a.defaultTextFormat = all(); a.htmlText = "<p>y</p>"; after("default set, html <p>y</p>", a);
  a = new TextField(); a.text = "x"; a.setTextFormat(all()); a.htmlText = "y"; after("setTextFormat, html y", a);
  a = new TextField(); a.text = "x"; a.setTextFormat(all()); a.appendText(""); after("setTextFormat, append", a); a.htmlText = "y"; after("then html y", a);
  a = new TextField(); a.text = "x"; a.setTextFormat(all()); a.replaceText(0, 1, "z"); after("setTextFormat, replaceText", a);
  a = new TextField(); a.text = "xx"; a.setTextFormat(all(), 0, 1); a.appendText("z"); after("half setTextFormat, append", a);
  trace("// Done"); } } }
