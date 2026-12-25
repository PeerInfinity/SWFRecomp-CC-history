// withbox.mjs <name> <kind> <cmd...>: run a command while holding the machine's browser lock
import { homedir } from 'node:os'; import { spawnSync } from 'node:child_process';
const { takeBoxLock, releaseBoxLock } = await import(homedir() + '/CC/Archipelago-CC/scripts/procgen/boxLock.js');
const [name, kind, ...cmd] = process.argv.slice(2);
const r = takeBoxLock({ name, kind, repo: homedir() + '/CC/SWFRecomp-CC', waitSec: 600 });
if (r && r.ok === false) { console.error('box lock refused', r); process.exit(3); }
const c = spawnSync(cmd[0], cmd.slice(1), { stdio: 'inherit' }); releaseBoxLock(); process.exit(c.status ?? 1);
