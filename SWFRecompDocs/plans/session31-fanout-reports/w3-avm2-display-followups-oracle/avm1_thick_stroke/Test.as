// AVM1 twin of thick_stroke_paint, plus hitTest with the shape flag.
// mtasc -cp <std> -main -header 400:400:12 Test.as -swf test.swf -version 8
class Test {
    static function quarter(d:Number, x:Number, y:Number, kind:String, w:Number) {
        var m:MovieClip = _root.createEmptyMovieClip("m" + d, d);
        m._x = x + 70; m._y = y + 70;
        m.lineStyle(w, 0x0000ff, 100, false, "normal", "none", "round");
        if (kind == "circle") {
            m.moveTo(50, 30); m.curveTo(50, 38.284, 44.142, 44.142); m.curveTo(38.284, 50, 30, 50);
            m.curveTo(21.716, 50, 15.858, 44.142); m.curveTo(10, 38.284, 10, 30);
            m.curveTo(10, 21.716, 15.858, 15.858); m.curveTo(21.716, 10, 30, 10);
            m.curveTo(38.284, 10, 44.142, 15.858); m.curveTo(50, 21.716, 50, 30);
        } else {
            m.moveTo(10, 10); m.lineTo(50, 10);
            if (kind == "square") m.lineTo(50, 50);
            m.lineTo(10, 50); m.lineTo(10, 10);
        }
        // A row and a column of samples through (30, 30); stage coordinates.
        var h = "", v = "";
        for (var i = -80; i <= 80; i += 5) {
            h += m.hitTest(x + 100 + i, y + 100, true) ? "1" : "0";
            v += m.hitTest(x + 100, y + 100 + i, true) ? "1" : "0";
        }
        trace(kind + " " + w + " h " + h);
        trace(kind + " " + w + " v " + v);
    }
    static function main() {
        quarter(1, 0, 0, "square", 120);
        quarter(2, 200, 0, "circle", 120);
        quarter(3, 0, 200, "triangle", 120);
        quarter(4, 200, 200, "square", 60);
        trace("// Done");
    }
}
