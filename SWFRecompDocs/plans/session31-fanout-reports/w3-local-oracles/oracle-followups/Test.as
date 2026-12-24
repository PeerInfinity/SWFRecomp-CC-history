package { import flash.display.*; import flash.text.*;
public class Test extends Sprite {
 private function s(t:TextField):String { return t.text + " " + t.selectionBeginIndex + "," + t.selectionEndIndex + " caret " + t.caretIndex; }
 private function al(t:TextField, w:String):void { t.appendText(""); trace(w + " default " + t.defaultTextFormat.align + " first " + t.getTextFormat(0, 1).align); t.htmlText = "y"; trace("   then " + t.htmlText); }
 public function Test() {
  for each (var ty:String in ["input", "dynamic"]) for each (var on:Boolean in [false, true]) {
   var t:TextField = new TextField(); t.type = ty; if (on) addChild(t); trace(ty + (on ? " on" : " off"));
   t.text = "abcd"; t.setSelection(1, 3); t.replaceSelectedText("XY"); trace(" replaceSelectedText " + s(t));
   t.text = "abcd"; t.setSelection(2, 2); t.replaceSelectedText("XY"); trace(" at caret 2 " + s(t));
   t.text = "abcd"; t.setSelection(1, 3); t.replaceText(0, 1, "QRS"); trace(" replaceText " + s(t));
   t.text = "abcd"; t.setSelection(1, 3); t.appendText("Z"); trace(" appendText " + s(t));
   var u:TextField = new TextField(); u.type = ty; if (on) addChild(u); u.text = "abcd"; trace(" never set " + s(u)); u.replaceSelectedText("XY"); trace(" never set, replaced " + s(u)); }
  var f:TextFormat = new TextFormat(); f.align = "center";
  var a:TextField = new TextField(); a.htmlText = "<p align='center'>x</p>"; al(a, "html");
  var b:TextField = new TextField(); b.text = "x"; b.setTextFormat(f); al(b, "setTextFormat");
  var c:TextField = new TextField(); c.multiline = true; c.htmlText = "<p align='center'>x</p>"; al(c, "html multiline");
  var d:TextField = new TextField(); d.htmlText = "x"; d.setTextFormat(f); al(d, "html then setTextFormat");
  var e:TextField = new TextField(); e.htmlText = "<p align='center'>x</p>"; e.replaceText(0, 1, "z"); trace("html replaceText default " + e.defaultTextFormat.align);
  trace("// Done"); } } }
