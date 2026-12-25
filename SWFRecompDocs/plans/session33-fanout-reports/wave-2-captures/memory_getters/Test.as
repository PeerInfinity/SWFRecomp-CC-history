package {
	import flash.display.Sprite;
	import flash.system.System;
	// The four memory getters of flash.system.System: their types and signs, not their values.
	public class Test extends Sprite {
		public function Test() {
			trace("totalMemory is uint", System.totalMemory is uint, System.totalMemory > 0);
			trace("totalMemoryNumber is Number", System.totalMemoryNumber is Number, System.totalMemoryNumber > 0);
			trace("freeMemory is Number", System.freeMemory is Number, System.freeMemory > 0);
			trace("privateMemory is Number", System.privateMemory is Number, System.privateMemory > 0);
			trace("private >= total", System.privateMemory >= System.totalMemoryNumber);
			trace("equal", System.totalMemory == System.totalMemoryNumber);
			trace("ok");
		}
	}
}
