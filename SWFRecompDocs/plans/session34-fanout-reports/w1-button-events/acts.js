// node acts.js <web dir of the probe "acts"> <mode>...     what a game sees, by mode of ?button_events=
// [..] = all of it in one browser task, between two frames. Runs of "frame n" lines are folded.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [web, ...modes] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };
const srv = http.createServer((q, r) => {
  const f = path.join(web, q.url.split('?')[0]);
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
const GO = [50, 50], PLAIN = [150, 50], EMPTY = [100, 150];
const m = p => ['mousemove', p], d = p => ['mousedown', p], u = p => ['mouseup', p];
const RUNS = {
  'move, press, let go on PLAIN, a frame or more apart': [[m(PLAIN)], [d(PLAIN)], [u(PLAIN)]],
  'click shorter than a frame [move press let-go]': [[m(PLAIN), d(PLAIN), u(PLAIN)]],
  'double click in one frame': [[m(PLAIN)], [d(PLAIN), u(PLAIN), d(PLAIN), u(PLAIN)]],
  'two buttons crossed in one frame': [[m(EMPTY)], [m(GO), m(PLAIN), m(EMPTY)]],
  'item 3: pressed beside, drawn on PLAIN in the same frame, let go there': [[m(EMPTY)], [d(EMPTY), m(PLAIN)], [u(PLAIN)]],
  'pressed on PLAIN and dragged off in one frame, let go outside': [[m(PLAIN)], [d(PLAIN), m(EMPTY)], [u(EMPTY)]],
  'GO: play() from on(release); then a click on the button that takes its place, mouse not moved': [[m(GO)], [d(GO)], [u(GO)], [], [], [d(GO)], [u(GO)]],
};
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const b = await chromium.launch({ args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--enable-features=Vulkan', '--use-vulkan=swiftshader'] });
  const jobs = Object.keys(RUNS).flatMap(k => modes.map(mode => [k, mode])), out = {};
  await Promise.all([0, 1].map(async () => {
    while (jobs.length) {
      const [k, mode] = jobs.shift(), log = [];
      const pg = await b.newPage({ viewport: { width: 800, height: 600 } });
      pg.on('console', x => log.push(...x.text().split('\n')));
      pg.on('pageerror', e => log.push('  PAGEERROR ' + e.message));
      await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html?button_events=${mode}`);
      await pg.waitForFunction(() => !document.getElementById('btn-run').disabled);
      await pg.evaluate(() => { const c = document.getElementById('canvas'); document.body.appendChild(c); c.style.cssText = 'position:fixed;left:0;top:0;margin:0;z-index:9'; document.getElementById('btn-run').click(); });
      for (let i = 0; i < 80 && log.filter(l => l === '  frame 1').length < 4; i++) await pg.waitForTimeout(100);
      log.length = 0;
      for (const step of RUNS[k]) {
        await pg.evaluate(s => { for (const [t, p] of s) document.getElementById('canvas').dispatchEvent(new MouseEvent(t, { clientX: p[0], clientY: p[1], button: 0, bubbles: true })); }, step);
        await pg.waitForTimeout(220);
        log.push('  |');
      }
      const cur = await pg.evaluate(() => document.getElementById('canvas').style.cursor);
      await pg.close();
      const o = [];
      for (const l of log.filter(l => l.startsWith('  ')).map(l => l.trim())) if (l !== o[o.length - 1] || !l.startsWith('frame')) o.push(l);
      out[k + mode] = `  mode ${mode}: ${o.join('; ').replace(/; \|/g, ' |')}   cursor ${cur}`;
    }
  }));
  for (const k in RUNS) { console.log(k); for (const mode of modes) console.log(out[k + mode]); }
  await b.close(); srv.close();
})();
