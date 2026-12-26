// node mouse_place.js <web dir of the probe "where"> [x0 y0]
// Moves a real mouse over the canvas in several styles and compares the _xmouse, _ymouse
// that the movie traces with the place worked out by hand from the style.
// x0 y0 = where the movie's frame rectangle starts (where_origin: -30 20).
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const web = process.argv[2], x0 = +(process.argv[3] || 0), y0 = +(process.argv[4] || 0);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };
const srv = http.createServer((q, r) => {
  const f = path.join(web, q.url.split('?')[0]);
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
// style; then the content box by hand: left, top, and CSS px per canvas px in x and y
const CASES = [
  ['plain', '', 20, 30, 1, 1],
  ['border 1', 'border:1px solid red', 21, 31, 1, 1],
  ['border 10', 'border:10px solid red', 30, 40, 1, 1],
  ['border 3 7 5 9', 'border-style:solid;border-width:3px 7px 5px 9px', 29, 33, 1, 1],
  ['padding 12', 'padding:12px', 32, 42, 1, 1],
  ['border 4, padding 6, border-box 220', 'border:4px solid red;padding:6px;box-sizing:border-box;width:220px;height:220px', 30, 40, 1, 1],
  ['width 400, border 5', 'border:5px solid red;width:400px;height:400px', 25, 35, 2, 2],
  ['width 300 x 100', 'width:300px;height:100px', 20, 30, 1.5, 0.5],
  ['contain 400x200', 'width:400px;height:200px;object-fit:contain', 120, 30, 1, 1],
  ['cover 400x200', 'width:400px;height:200px;object-fit:cover', 20, -70, 2, 2],
  ['none 300x300', 'width:300px;height:300px;object-fit:none', 70, 80, 1, 1],
  ['contain left top', 'width:400px;height:200px;object-fit:contain;object-position:0% 0%', 20, 30, 1, 1],
  ['transform 2, border 3', 'border:3px solid red;transform:scale(2);transform-origin:0 0', 26, 36, 2, 2],
  ['zoom 1.5, border 2', 'border:2px solid red;zoom:1.5', null, null, 1.5, 1.5],
];
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const b = await chromium.launch({ args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--enable-features=Vulkan', '--use-vulkan=swiftshader'] });
  let bad = 0;
  await Promise.all([1, 1.5].map(async dpr => {
    const pg = await b.newPage({ viewport: { width: 700, height: 600 }, deviceScaleFactor: dpr });
    let at = null, last = 0;
    pg.on('console', m => { const x = /^at (\S+) (\S+)/.exec(m.text()); if (x) { at = [+x[1], +x[2]]; last = Date.now(); } });
    // Moves, then waits until the movie has traced a place and nothing more came for 0.35 s (5 s at most).
    const move = async (x, y) => {
      at = null; const t0 = Date.now(); last = t0; await pg.mouse.move(x, y);
      while (Date.now() - t0 < 5000 && !(at && Date.now() - last > 350)) await pg.waitForTimeout(50);
    };
    await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
    await pg.waitForTimeout(1500);
    await pg.evaluate(() => { document.getElementById('btn-run').click(); });
    await pg.waitForTimeout(5000);
    for (const [name, css, l, t, kx, ky] of CASES) {
      await pg.evaluate(css => { const c = document.getElementById('canvas'); document.body.appendChild(c); c.style.cssText = 'position:fixed;left:20px;top:30px;margin:0;z-index:9;' + css; }, css);
      const L = l === null ? 33 : l, T = t === null ? 48 : t;   // zoom scales left, top and the border too
      let worst = 0, seen = [];
      for (const [mx, my] of [[60, 70], [151, 119]]) {
        const p = [Math.round(L + mx * kx), Math.round(T + my * ky)];
        if (p[1] < 35) p[1] = 60;
        await move(p[0] + 7, p[1] + 3);
        await move(...p);
        const want = [(p[0] - L) / kx + x0, (p[1] - T) / ky + y0];
        const d = at ? Math.max(Math.abs(at[0] - want[0]), Math.abs(at[1] - want[1])) : NaN;
        if (!(d <= worst)) worst = d;
        seen.push(`${at}|${want.map(v => +v.toFixed(2))}`);
      }
      const ok = worst <= 0.34 ; if (!ok) bad++;   // 1/3 px: a border of 1 CSS px is 1 device px at 1.5
      console.log(`${ok ? 'ok  ' : 'OFF '} dpr ${dpr}  ${name.padEnd(38)} worst ${Number.isNaN(worst) ? 'no event' : worst.toFixed(2)}  ${ok ? '' : seen[0]}`);
    }
  }));
  await b.close(); srv.close(); console.log(bad ? bad + ' off' : 'all ok');
})();
