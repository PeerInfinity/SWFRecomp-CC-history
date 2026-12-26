// node cost.js <web dir of a many_N probe built with timers around the mouse code> <mode>...
// Two moves at a time, 60 times a second, for 12 s. Drawing in software makes the frames slow, so
// the cost is given for a frame and for a move.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [web, ...modes] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };
const srv = http.createServer((q, r) => {
  const f = path.join(web, q.url.split('?')[0]);
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const b = await chromium.launch({ args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--enable-features=Vulkan', '--use-vulkan=swiftshader'] });
  for (const mode of modes) for (const moving of [true, false]) {
    const pg = await b.newPage({ viewport: { width: 800, height: 600 } }), v = [];
    pg.on('console', x => { const m = /^COST mode \d: mouse ([\d.]+) ms a frame, whole frame ([\d.]+)/.exec(x.text()); if (m) v.push([+m[1], +m[2]]); });
    await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html?button_events=${mode}`);
    await pg.waitForFunction(() => !document.getElementById('btn-run').disabled);
    await pg.evaluate(() => { const c = document.getElementById('canvas'); document.body.appendChild(c); c.style.cssText = 'position:fixed;left:0;top:0;margin:0;z-index:9'; document.getElementById('btn-run').click(); });
    await pg.waitForTimeout(5000);
    await pg.evaluate(moving => { let i = 0; const c = document.getElementById('canvas');
      window.sent = 0; const go = () => { i++; window.sent++; c.dispatchEvent(new MouseEvent('mousemove', { clientX: 20 + i * 3 % 150, clientY: 20 + i * 7 % 150, bubbles: true })); };
      go(); if (moving) setInterval(() => { go(); go(); }, 1000 / 60); }, moving);
    v.length = 0; const n0 = await pg.evaluate(() => window.sent); await pg.waitForTimeout(12000); const n = await pg.evaluate(() => window.sent) - n0; await pg.close();
    const sum = v.reduce((a, x) => a + x[0], 0) * 10;
    console.log(`mode ${mode} ${moving ? 'moving ' : 'resting'}: mouse ${(sum / v.length / 10).toFixed(3)} ms a frame, ${(n / v.length / 10).toFixed(1)} moves a frame, ${n ? (sum / n).toFixed(3) : '-'} ms a move, ${v.length * 10} frames`);
  }
  await b.close(); srv.close();
})();
