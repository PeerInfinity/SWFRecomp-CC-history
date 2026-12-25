package {
    import flash.display.MovieClip;
    import flash.display.Loader;
    import flash.events.Event;
    import flash.events.StatusEvent;
    import flash.net.LocalConnection;
    import flash.net.URLLoader;
    import flash.net.URLRequest;

    // A message sent BEFORE its listener connects: who still gets it?
    // Lines: "<tick> <cell> send|connect|status <level>|RECEIVED".
    public class LcLoader extends MovieClip {
        private var tick:int = 0;
        private var keep:Array = [];

        public function LcLoader() { addEventListener(Event.ENTER_FRAME, onEnter); }

        private function say(s:String):void { trace(tick + " " + s); }

        private function send(cell:String):void {
            var c:LocalConnection = new LocalConnection();
            keep.push(c);
            c.addEventListener(StatusEvent.STATUS, function(e:StatusEvent):void { say(cell + " status " + e.level); });
            say(cell + " send");
            c.send("w2lcl-" + cell, "hit");
        }

        private function connect(cell:String):void {
            var c:LocalConnection = new LocalConnection();
            keep.push(c);
            c.client = { hit: function():void { say(cell + " RECEIVED"); } };
            c.connect("w2lcl-" + cell);
            say(cell + " connect");
        }

        private var pending:String;
        private var mark:int;
        private function fromLoader(f:Function):void {
            var l:Loader = new Loader();
            keep.push(l);
            l.contentLoaderInfo.addEventListener(Event.COMPLETE, function(e:Event):void { say("complete"); f(); });
            l.load(new URLRequest("c.swf"));
        }

        private function fromPoll(f:Function):void {
            var u:URLLoader = new URLLoader();
            keep.push(u);
            u.addEventListener(Event.COMPLETE, function(e:Event):void { f(); });
            u.load(new URLRequest("data.txt"));
        }

        private function onExit(e:Event):void { removeEventListener(Event.EXIT_FRAME, onExit); send("exit"); }

        private function onEnter(e:Event):void {
            tick++;
            if (pending && tick > mark) { connect(pending); pending = null; }
            say("enterFrame");
            switch (tick) {
                case 3: fromLoader(function():void { send("same"); connect("same"); }); break;
                case 10: fromLoader(function():void { send("next"); mark = tick; pending = "next"; }); break;
                case 20: fromLoader(function():void { send("two"); mark = tick + 1; pending = "two"; }); break;
                case 30: fromLoader(function():void { send("never"); }); break;
                case 43: say("end"); removeEventListener(Event.ENTER_FRAME, onEnter); break;
            }
        }
    }
}
