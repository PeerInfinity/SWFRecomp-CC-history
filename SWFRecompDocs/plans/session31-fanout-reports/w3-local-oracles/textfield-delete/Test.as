class Test {
  static function main() {
    _root.createTextField("t", 1, 0, 0, 100, 30); var tf = _root.t; tf.mine = 7;
    var init = {selectable: false, multiline: true, password: true, wordWrap: true, background: true, border: true, html: true, embedFonts: true, condenseWhite: true, mouseWheelEnabled: false, maxChars: 5, restrict: "a", type: "input", autoSize: "left", textColor: 255, backgroundColor: 255, borderColor: 255, variable: "vv", tabIndex: 4, text: "abc", sharpness: 10, thickness: 20, antiAliasType: "advanced", gridFitType: "subpixel"};
    for (var k in init) tf[k] = init[k];
    var a = ["styleSheet", "mouseWheelEnabled", "condenseWhite", "restrict", "textHeight", "textWidth", "bottomScroll", "length", "selectable", "multiline", "password", "wordWrap", "background", "border", "html", "embedFonts", "maxChars", "maxhscroll", "hscroll", "variable", "htmlText", "type", "text", "autoSize", "tabIndex", "textColor", "backgroundColor", "borderColor", "maxscroll", "scroll", "filters", "sharpness", "thickness", "antiAliasType", "gridFitType", "_x", "_alpha", "mine", "nothing"];
    for (var i = 0; i < a.length; i++) { var n = a[i]; var b = String(tf[n]); var own = tf.hasOwnProperty(n); var r; r = delete tf[n]; trace(n + " own " + own + " delete " + r + " same " + (String(tf[n]) == b) + (n == "restrict" ? " " + tf[n] : "")); }
    trace("done");
  }
}
