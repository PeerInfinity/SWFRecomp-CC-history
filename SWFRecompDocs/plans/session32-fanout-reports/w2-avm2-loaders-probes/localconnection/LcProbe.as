package {
    import flash.display.MovieClip;
    import flash.events.Event;
    import flash.events.StatusEvent;
    import flash.net.LocalConnection;
    import flash.net.URLLoader;
    import flash.net.URLRequest;

    // A message sent BEFORE its listener connects: who still gets it?
    // Lines: "<tick> <cell> send|connect|status <level>|RECEIVED".
    public class LcProbe extends MovieClip {
        private var tick:int = 0;
        private var keep:Array = [];

        public function LcProbe() { addEventListener(Event.ENTER_FRAME, onEnter); }

        private function say(s:String):void { trace(tick + " " + s); }

        private function send(cell:String):void {
            var c:LocalConnection = new LocalConnection();
            keep.push(c);
            c.addEventListener(StatusEvent.STATUS, function(e:StatusEvent):void { say(cell + " status " + e.level); });
            say(cell + " send");
            c.send("w2loaders-" + cell, "hit");
        }

        private function connect(cell:String):void {
            var c:LocalConnection = new LocalConnection();
            keep.push(c);
            c.client = { hit: function():void { say(cell + " RECEIVED"); } };
            c.connect("w2loaders-" + cell);
            say(cell + " connect");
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
            say("enterFrame");
            switch (tick) {
                case 3: send("same"); connect("same"); break;                  // expected: error, not received
                case 8: send("next"); break;
                case 9: connect("next"); break;                               // ordinary handler, next tick
                case 14: addEventListener(Event.EXIT_FRAME, onExit); break;
                case 15: connect("exit"); break;                              // from exitFrame, next tick
                case 20: fromPoll(function():void { send("poll0"); connect("poll0"); }); break;
                case 25: fromPoll(function():void { send("poll1"); }); break;
                case 26: connect("poll1"); break;                             // from the I/O poll, next tick (as _v9)
                case 31: fromPoll(function():void { send("poll2"); }); break;
                case 33: connect("poll2"); break;                             // ... two ticks later
                case 38: fromPoll(function():void { send("poll9"); }); break;  // never connects
                case 43: say("end"); removeEventListener(Event.ENTER_FRAME, onEnter); break;
            }
        }
    }
}
