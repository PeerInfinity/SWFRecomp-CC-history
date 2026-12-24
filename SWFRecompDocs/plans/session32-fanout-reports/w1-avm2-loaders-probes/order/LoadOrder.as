package {
    import flash.display.Loader;
    import flash.display.MovieClip;
    import flash.events.Event;
    import flash.events.ProgressEvent;
    import flash.net.URLLoader;
    import flash.net.URLRequest;

    // Which tick and which place each step of a load takes. Every line is
    // "<tick> <what>"; tick n starts at the n-th enterFrame.
    public class LoadOrder extends MovieClip {
        private var tick:int = 0;
        private var loaders:Array = [];

        public function LoadOrder() {
            say("ctor");
            addEventListener(Event.ENTER_FRAME, onEnter);
            addEventListener(Event.FRAME_CONSTRUCTED, function(e:Event):void { say("frameConstructed"); });
            addEventListener(Event.EXIT_FRAME, function(e:Event):void { say("exitFrame"); });
            addEventListener(Event.RENDER, function(e:Event):void { say("render"); });
            // Tick 0: one request of each kind from the root's constructor.
            start("ctor-image", "image.png", true);
            text("ctor-text");
        }

        private function say(s:String):void { trace(tick + " " + s); }

        private function start(tag:String, url:String, onStage:Boolean, chain:String = null):void {
            var l:Loader = new Loader();
            loaders.push(l);
            say(tag + " load(), name " + l.name);
            l.contentLoaderInfo.addEventListener(Event.OPEN, function(e:Event):void { say(tag + " open"); });
            l.contentLoaderInfo.addEventListener(ProgressEvent.PROGRESS, function(e:ProgressEvent):void {
                say(tag + " progress " + e.bytesLoaded); });
            l.addEventListener(Event.ADDED, function(e:Event):void {
                if (e.target != l) say(tag + " content added"); });
            l.contentLoaderInfo.addEventListener(Event.INIT, function(e:Event):void {
                say(tag + " init, content " + l.content + " name " + l.content.name); });
            l.contentLoaderInfo.addEventListener(Event.COMPLETE, function(e:Event):void {
                say(tag + " complete");
                if (chain != null) start(tag + "-chained", chain, onStage);
            });
            if (onStage) addChild(l);
            l.load(new URLRequest(url));
        }

        private function text(tag:String):void {
            var u:URLLoader = new URLLoader();
            u.addEventListener(Event.OPEN, function(e:Event):void { say(tag + " open"); });
            u.addEventListener(Event.COMPLETE, function(e:Event):void { say(tag + " complete"); });
            say(tag + " load()");
            u.load(new URLRequest("data.txt"));
        }

        private function onEnter(e:Event):void {
            tick++;
            say("enterFrame");
            stage.invalidate();
            switch (tick) {
                case 4: start("enter-avm2", "child.swf", true); break;          // load in an enterFrame handler
                case 8: start("enter-avm1", "avm1_child.swf", true, "avm1_child.swf"); break;
                case 13: start("enter-image", "image.png", true, "image.png"); break;
                case 18: start("offstage-avm2", "child.swf", false); break;
                case 22:                                                        // three at once: who is first?
                    start("a", "child.swf", true);
                    start("b", "avm1_child.swf", true);
                    start("c", "child.swf", true);
                    text("d");
                    break;
                case 27: removeEventListener(Event.ENTER_FRAME, onEnter); break;
            }
        }
    }
}
