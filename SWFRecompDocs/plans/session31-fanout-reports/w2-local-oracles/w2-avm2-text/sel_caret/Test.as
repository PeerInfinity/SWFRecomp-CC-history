package { import flash.display.*; import flash.text.*;
public class Test extends Sprite { public function Test() {
 for each (var on:Boolean in [false,true]) for each (var foc:Boolean in [false,true]) { if (foc && !on) continue;
  var t:TextField=new TextField(); t.type="input"; if(on) addChild(t); t.text="abcd"; if(foc) stage.focus=t; var a:String=t.selectionBeginIndex+","+t.selectionEndIndex+","+t.caretIndex;
  t.setSelection(1,3); var b:String=t.selectionBeginIndex+","+t.selectionEndIndex+","+t.caretIndex; t.replaceSelectedText("X");
  trace((on?"on":"off")+(foc?" focus":"")+" initial "+a+" set(1,3) "+b+" -> "+t.text+" "+t.selectionBeginIndex+","+t.selectionEndIndex);
  t.text="abcd"; t.setSelection(2,2); t.replaceSelectedText("Y"); trace("   caret 2 -> "+t.text+" "+t.selectionBeginIndex+","+t.selectionEndIndex);
  t.text="abcd"; t.replaceText(1,3,"Z"); trace("   replaceText -> "+t.text+" "+t.selectionBeginIndex+","+t.selectionEndIndex); t.replaceSelectedText("W"); trace("   then replaceSelectedText -> "+t.text);
 } trace("// Done"); } } }
