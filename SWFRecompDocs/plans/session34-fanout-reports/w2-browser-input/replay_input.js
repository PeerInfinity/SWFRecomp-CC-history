// w1-button-events/replay_input.js, with the right `buttons` in the moves of --burst: a move that says
// "no button is down" now lets go of one that is held.
// node replay_input.js [--wait ms] [--burst n] [--tail ms] [--show] <web root> <tests dir> <mode,mode..> <fixture>...
// tools/browser-test/child_probe/replay_input.py for a box with Playwright for Node only.
// Plays a fixture's input.json on the page of build_child_probe.sh and compares its trace
// with output.txt, for each value of ?button_events=.
//   default    real mouse events, --wait ms (120) at every "Wait"
//   --burst n  n steps (up to a "Wait") at a time in ONE browser task, so that all of
//              them reach the movie between two frames; n = 0: the whole file at once
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const av = process.argv.slice(2), opt = { wait: 120, burst: -1, tail: 500, show: false };
while (av[0].startsWith('--')) { const k = av.shift().slice(2); opt[k] = k === 'show' ? true : +av.shift(); }
const [root, tests, modes, ...names] = av;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };
const srv = http.createServer((q, r) => {
  const f = path.join(root, q.url.split('?')[0]);
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
const keep = l => /^(move|down|up|  )/.test(l);
function lcs(a, b) {   // lines in common, in order
  let p = new Uint16Array(b.length + 1);
  for (const x of a) { const c = new Uint16Array(b.length + 1); b.forEach((y, j) => c[j + 1] = x === y ? p[j] + 1 : Math.max(p[j + 1], c[j])); p = c; }
  return p[b.length];
}
async function run(b, name, mode) {
  const pg = await b.newPage({ viewport: { width: 1000, height: 900 } }), log = [];
  pg.on('console', m => log.push(...m.text().split('\n')));
  pg.on('pageerror', e => log.push('PAGEERROR ' + e.message));
  await pg.goto(`http://127.0.0.1:${srv.address().port}/${name}/index.html?button_events=${mode}`);
  await pg.waitForFunction(() => !document.getElementById('btn-run').disabled);
  await pg.evaluate(() => {
    const c = document.getElementById('canvas');
    document.body.appendChild(c); c.style.cssText = 'position:fixed;left:0;top:0;margin:0;z-index:9';
    document.getElementById('btn-run').click();
  });
  for (let i = 0; i < 100 && !log.includes('ready'); i++) await pg.waitForTimeout(100);
  await pg.waitForTimeout(5000);   // the first frames are slow: shaders are built
  const ev = JSON.parse(fs.readFileSync(path.join(tests, name, 'input.json')));
  if (opt.burst < 0) {
    for (const e of ev) {
      if (e.pos) await pg.mouse.move(...e.pos);
      if (e.type === 'MouseDown') await pg.mouse.down();
      else if (e.type === 'MouseUp') await pg.mouse.up();
      else if (e.type === 'Wait') await pg.waitForTimeout(opt.wait);
    }
  } else {
    const steps = [[]];
    for (const e of ev) if (e.type === 'Wait') steps.push([]); else steps[steps.length - 1].push(e);
    const real = steps.filter(s => s.length), n = opt.burst || real.length;
    for (let i = 0; i < real.length; i += n) {
      await pg.evaluate(evs => {
        const c = document.getElementById('canvas');
        const send = (t, p, bs) => c.dispatchEvent(new MouseEvent(t, { clientX: p[0], clientY: p[1], button: 0, buttons: bs, bubbles: true }));
        for (const e of evs) {
          if (e.pos) { window.lastPos = e.pos; send('mousemove', e.pos, window.lastDown || 0); }
          if (e.type === 'MouseDown') { window.lastDown = 1; send('mousedown', window.lastPos, 1); }
          if (e.type === 'MouseUp') { window.lastDown = 0; send('mouseup', window.lastPos, 0); }
        }
      }, real.slice(i, i + n).flat());
      await pg.waitForTimeout(opt.wait);
    }
  }
  await pg.waitForTimeout(opt.tail);
  await pg.close();
  const got = log.filter(keep), want = fs.readFileSync(path.join(tests, name, 'output.txt'), 'utf8').split('\n').filter(keep);
  const same = lcs(want, got), errors = log.filter(l => /PAGEERROR|abort/i.test(l));
  const equal = same === want.length && got.length === want.length;
  console.log(`${equal ? 'EQUAL ' : 'differs'} ${name} button_events=${mode}: ${same} of Flash's ${want.length} lines in order, ${got.length} printed ${errors.slice(0, 2)}`);
  if (opt.show && !equal) { fs.writeFileSync(`/tmp/want.${name}`, want.join('\n') + '\n'); fs.writeFileSync(`/tmp/got.${name}.${mode}`, got.join('\n') + '\n'); }
}
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const b = await chromium.launch({ args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--enable-features=Vulkan', '--use-vulkan=swiftshader'] });
  const jobs = names.flatMap(n => modes.split(',').map(m => [n, m]));
  await Promise.all([0, 1, 2].map(async () => { while (jobs.length) await run(b, ...jobs.shift()); }));
  await b.close(); srv.close();
})();
