// A browser's client (web/net.js) and a Blood one drive together through the real server, on a free port of its own.
//   blood build wire.meet.main --release -o /tmp/meet; node net/wire/test/meet.mjs /tmp/meet [another address, such as wss://..]
import assert from 'node:assert/strict'; import { spawn } from 'node:child_process'; import net from 'node:net';
import { createNet } from '../../../../web/net.js';
const wait = (ms) => new Promise((r) => { setTimeout(r, ms); }), port = await new Promise((r) => { const s = net.createServer().listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)); }); });
const serve = () => spawn('python3', ['-B', new URL('../../../../tools/serve.py', import.meta.url).pathname, String(port)], { stdio: 'ignore' }); let server = serve(); process.on('exit', () => { server.kill('SIGKILL'); }); await wait(700);
const url = `ws://127.0.0.1:${port}/crawler/ws`, there = process.argv[3]?.replace('PORT', port) ?? `127.0.0.1:${port}`;
const place = (t, k) => [3 * Math.sin(0.55 * t + k), 0, 3 * Math.cos(0.43 * t + k)], wall = () => (performance.timeOrigin + performance.now()) / 1000;
let text = ''; const blood = spawn(process.argv[2], [there, 'Blood "é', 'meeting', '16']); blood.stdout.on('data', (d) => { text += d; }); blood.stderr.on('data', (d) => { text += d; }); const done = new Promise((r) => { blood.once('exit', r); });
const js = createNet({ url }); js.join('Script', 'meeting'); js.setInfo({ truck: 'tank', build: { motor: 'speed' }, map: 'rocks' });
const seen = [], t0 = performance.now(); let last = t0, stopped = false, info = '', name = '', back = false;
while (performance.now() - t0 < 14500) {
  const now = performance.now(), t = wall(), p = place(t, 0), q = place(t + 0.001, 0);
  js.send({ pos: p, quat: [0, 0, 0, 1], vel: q.map((x, i) => (x - p[i]) * 1000), omega: [0, 0, 0] }, now);
  for (const o of js.players.values()) { info = JSON.stringify(o.info); name = o.name; const s = js.sample(o, (now - last) / 1000), h = js.ahead(o); if (s) { seen.push([t, s.pos[0], s.pos[2], h.pos[0], h.pos[2], js.ping]); assert.equal(s.flags, 1); if (stopped) back = true; } }
  last = now; if (!stopped && now - t0 > 6000) { stopped = true; server.kill('SIGKILL'); await wait(300); server = serve(); } await wait(16);
}
const parked = wall(); assert.equal(info, '{"truck":"scout","build":{"motor":"speed"},"map":"rocks"}'); assert.equal(name, 'Blood "é'); assert.ok(back, 'back after the server was away'); const code = await done; await wait(200); assert.equal(js.players.size, 0, 'said goodbye'); js.leave(); server.kill('SIGKILL');
console.log(text.split('\n').filter((l) => l.startsWith('#')).join('\n')); assert.equal(code, 0); assert.match(text, /Script is here/);
const mean = (a) => a.reduce((s, x) => s + x, 0) / a.length;
/** How far what was shown is from the line that was really driven, how long ago that was, and how far the guess for right now is off. */
function judge(who, rows, k) {
  const off = [], ago = [], ahead = []; for (const [t, x, z, u, v] of rows) { let best = 9, when = 0; for (let d = 0; d < 0.3; d += 0.001) { const p = place(t - d, k), e = Math.hypot(p[0] - x, p[2] - z); if (e < best) { best = e; when = d; } } off.push(best * 1000); ago.push(when * 1000); const p = place(t, k); ahead.push(Math.hypot(p[0] - u, p[2] - v) * 1000); }
  const s = [...off].sort((a, b) => a - b), g = [...ahead].sort((a, b) => a - b); console.log(`${who}: ${rows.length} frames, ${mean(off).toFixed(2)} mm off the line (99 % within ${s[Math.floor(s.length * 0.99)].toFixed(1)}), ${mean(ago).toFixed(0)} ms behind, guess for now ${mean(ahead).toFixed(1)} mm off (99 % within ${g[Math.floor(g.length * 0.99)].toFixed(1)}), ping ${rows.at(-1)[5].toFixed(1)} ms`);
  // Nine of ten frames, not the mean: when the whole computer stops for a moment, both are far off just after it.
  const most = (a) => [...a].sort((x, y) => x - y)[Math.floor(a.length * 0.9)];
  assert.ok(rows.length > 300 && most(off) < 2 && most(ago) < 110 && most(ahead) < 25, who);
}
// ROWS=file keeps every frame of both, to look into a run that went wrong.
// The script stands still from `parked` on, while the Blood client goes on for a while.
if (process.env.ROWS) (await import('node:fs')).writeFileSync(process.env.ROWS, `parked ${parked}\n${text}${seen.map((r) => `Seen ${r.join(" ")}`).join("\n")}\n`);
judge('Script sees Blood', seen, 2); judge('Blood sees Script', text.split('\n').filter((l) => l.startsWith('Script ')).map((l) => l.split(' ').slice(1).map(Number)).filter(([t]) => t < parked), 0);
