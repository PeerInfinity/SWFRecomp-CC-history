package {
    import flash.display.Loader;
    import flash.display.MovieClip;
    import flash.events.Event;
    import flash.net.URLRequest;

    // When does an AVM1 child stop? Every line of the parent is "<tick> <what>";
    // the children trace "a1".."a4" / "b1".."b4" (frame scripts), "a tick"
    // (onEnterFrame) and "a timer" (setInterval, 40 ms); c stops itself in frame 2.
    public class UnloadProbe extends MovieClip {
        private var tick:int = 0;
        private var a:Loader = new Loader();
        private var b:Loader = new Loader();
        private var c:Loader = new Loader();

        public function UnloadProbe() {
            a.contentLoaderInfo.addEventListener(Event.UNLOAD, function(e:Event):void { say("a unload event"); });
            a.contentLoaderInfo.addEventListener(Event.COMPLETE, function(e:Event):void { say("a complete"); });
            b.contentLoaderInfo.addEventListener(Event.COMPLETE, function(e:Event):void { say("b complete"); });
            addChild(a);
            addChild(b);
            a.load(new URLRequest("a.swf"));
            b.load(new URLRequest("b.swf"));
            addChild(c);
            c.load(new URLRequest("c.swf"));
            addEventListener(Event.ENTER_FRAME, onEnter);
        }

        private function say(s:String):void { trace(tick + " " + s); }

        private function onEnter(e:Event):void {
            tick++;
            say("enterFrame");
            switch (tick) {
                case 7: say("removeChild(b)"); removeChild(b); break;          // Loader off the stage
                case 10: say("addChild(b)"); addChild(b); break;
                case 13: say("a.unload()"); a.unload(); break;                 // plain unload
                case 17: say("a.load() again"); a.load(new URLRequest("a.swf")); break;
                case 21: say("a.load() over it"); a.load(new URLRequest("a.swf")); break;
                case 26: say("a.unloadAndStop()"); a.unloadAndStop(); break;
                case 29: say("b.unload()"); b.unload(); break;
                case 33: say("end"); removeEventListener(Event.ENTER_FRAME, onEnter); break;
            }
        }
    }
}
