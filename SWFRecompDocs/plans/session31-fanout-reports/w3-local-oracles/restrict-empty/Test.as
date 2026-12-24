class Test {
  static function q(tf, v) { return (v === null ? "null" : v === undefined ? "undefined" : typeof(v) + " '" + v + "'"); }
  static function run(name, tf) {
    trace(name + " default " + q(tf, tf.restrict));
    var a = ["", "a", "", null, "", undefined, "", "b", null, undefined, new String(""), false];
    for (var i = 0; i < a.length; i++) { tf.restrict = a[i]; trace(name + " set " + i + " " + q(tf, a[i]) + " -> " + q(tf, tf.restrict)); }
    tf.restrict = ""; tf.text = "abc"; tf.replaceText(0, 1, "x"); trace(name + " text " + tf.text);
    delete tf.restrict; trace(name + " deleted " + q(tf, tf.restrict));
  }
  static function main() {
    _root.createTextField("d", 1, 0, 0, 100, 30); run("dynamic", _root.d);
    _root.createTextField("n", 2, 0, 40, 100, 30); _root.n.type = "input"; run("input", _root.n);
    trace("done");
  }
}
