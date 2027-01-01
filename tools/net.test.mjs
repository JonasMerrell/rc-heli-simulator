// Starts the server on a free port and drives together with itself.   node tools/net.test.mjs
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import http from 'node:http';
import net from 'node:net';
import { gzipSync, gunzipSync } from 'node:zlib';
import { FIELDS, createNet, createTrack, decode, encode, serverFor } from '../web/net.js';

const here = new URL('.', import.meta.url).pathname, wait = (ms) => new Promise((r) => { setTimeout(r, ms); }), TAU = Math.PI * 2;
const until = async (f, what, ms = 5000) => { const end = Date.now() + ms; while (!f()) { if (Date.now() > end) throw new Error(`waited in vain: ${what}`); await wait(5); } };
const port = await new Promise((r) => { const s = net.createServer().listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)); }); });
const URL_WS = `ws://127.0.0.1:${port}/crawler/ws`; let server, log = '';
async function start() {
  server = spawn('python3', ['-B', `${here}serve.py`, String(port)], { stdio: ['ignore', 'pipe', 'pipe'] }); server.stdout.on('data', (d) => { log += d; }); server.stderr.on('data', (d) => { log += d; });
  for (let i = 0; ; i++) { try { await get('/nothing'); return; } catch (e) { if (i > 100) throw e; await wait(50); } }
}
const stop = () => new Promise((r) => { server.once('exit', r); server.kill('SIGKILL'); });
const get = (path, headers = {}, method = 'GET') => new Promise((ok, no) => { http.request({ host: '127.0.0.1', port, path, method, headers, agent: false }, (r) => { const all = []; r.on('data', (d) => all.push(d)); r.on('end', () => ok({ code: r.statusCode, headers: r.headers, body: Buffer.concat(all) })); }).on('error', no).end(); });

const open = []; const make = (name, room, more = {}) => { const n = createNet({ url: URL_WS, ...more }); open.push(n); n.join(name, room); return n; };
const on = (...all) => until(() => all.every((n) => n.status === 'on'), 'all connected'), quit = async () => { for (const n of open.splice(0)) n.leave(); await wait(100); };
const names = (n) => [...n.players.values()].map((p) => p.name).sort(), only = (n) => [...n.players.values()][0];
const still = (x) => ({ pos: [x, 0, 0], quat: [0, 0, 0, 1], vel: [0, 0, 0], omega: [0, 0, 0] });

/** A bare client, to do what a browser would not. */
function raw(headers = {}) {
  const s = net.connect(port, '127.0.0.1'); let text = ''; const got = Buffer.alloc(0), c = { s, frames: [], closed: false, head: '', buf: got };
  s.write(`GET /crawler/ws HTTP/1.1\r\n${Object.entries({ Host: `127.0.0.1:${port}`, Upgrade: 'websocket', Connection: 'keep-alive, Upgrade', 'Sec-WebSocket-Version': '13', 'Sec-WebSocket-Key': 'dGhlIHNhbXBsZSBub25jZQ==', ...headers }).filter(([, v]) => v !== null).map(([k, v]) => `${k}: ${v}`).join('\r\n')}\r\n\r\n`);
  s.setNoDelay(true); s.on('error', () => {}); s.on('close', () => { c.closed = true; });
  s.on('data', (d) => {
    c.buf = Buffer.concat([c.buf, d]);
    if (!c.head) { const i = c.buf.indexOf('\r\n\r\n'); if (i < 0) return; c.head = text = c.buf.subarray(0, i).toString(); c.buf = c.buf.subarray(i + 4); }
    while (c.buf.length > 1) { let n = c.buf[1] & 127, at = 2; if (n === 126) { if (c.buf.length < 4) return; n = c.buf.readUInt16BE(2); at = 4; } if (c.buf.length < at + n) return; c.frames.push({ op: c.buf[0] & 15, data: c.buf.subarray(at, at + n) }); c.buf = c.buf.subarray(at + n); }
  });
  c.frame = (op, data, { fin = true, mask = true, size } = {}) => { data = Buffer.from(data); const n = size ?? data.length, m = Buffer.from([1, 2, 3, 4]), h = Buffer.alloc(n < 126 ? 2 : n < 65536 ? 4 : 10); h[0] = (fin ? 128 : 0) | op; h[1] = (mask ? 128 : 0) | (n < 126 ? n : n < 65536 ? 126 : 127); if (h.length === 4) h.writeUInt16BE(n, 2); if (h.length === 10) h.writeBigUInt64BE(BigInt(n), 2); return Buffer.concat(mask ? [h, m, data.map((x, i) => x ^ m[i % 4])] : [h, data]); };
  c.send = (...a) => s.write(c.frame(...a)); c.hello = (o = {}) => c.send(1, JSON.stringify({ t: 'hello', v: 1, name: 'Raw', room: '', info: {}, ...o }));
  c.json = () => c.frames.filter((f) => f.op === 1).map((f) => JSON.parse(f.data)); c.code = () => { const f = c.frames.find((x) => x.op === 8); return f && (f.data.length ? f.data.readUInt16BE(0) : 0); };
  return c;
}

const rand = (() => { let s = 12345; return () => { s = (s * 1103515245 + 12345) % 2 ** 31; return s / 2 ** 31; }; })();

function helpers() {
  for (const [page, typed, want] of [['http://10.0.0.5:4180/crawler', '', 'ws://10.0.0.5:4180/crawler/ws'], ['https://play.example.org/crawler', 'other.example.org', 'wss://play.example.org/crawler/ws'], ['file:///x.html', '', null], ['file:///x.html', ' play.example.org ', 'wss://play.example.org/crawler/ws'],
    ['file:///x.html', '10.0.0.5', 'ws://10.0.0.5/crawler/ws'], ['file:///x.html', 'localhost:4180', 'ws://localhost:4180/crawler/ws'], ['file:///x.html', 'play.example.org:4180', 'ws://play.example.org:4180/crawler/ws'], ['file:///x.html', 'https://play.example.org/crawler?x=1', 'wss://play.example.org/crawler/ws'],
    ['file:///x.html', 'http://play.example.org', 'ws://play.example.org/crawler/ws'], ['file:///x.html', '[::1]:4180', 'ws://[::1]:4180/crawler/ws'], ['file:///x.html', 'wss://a.example.org:8443/deep/ws', 'wss://a.example.org:8443/deep/ws'], ['file:///x.html', 'a b', null], ['file:///x.html', 'ftp://a.example.org', null]]) assert.equal(serverFor(new URL(page), typed), want, typed || page);
  const s = { pos: [-39.1234, 1.5, 40], quat: [0.1, 0.7, -0.1, 0.7], vel: [5, -3, 0.01], omega: [1, 2, 3], front_y: 0.0123, rear_y: -0.01, front_tilt: 0.3, rear_tilt: -0.2, steer: 0.5, wheel: 100, wheel_angle: 6, wheel_l: -90, wheel_r: 90, angle_l: -1, angle_r: 700, throttle: -0.5, turret: 3, flags: 2 ** 31 + 5 };
  const b = encode(s, 123456.7), d = decode(b); assert.equal(d.time, 123456.7); assert.ok(d.state.pos.every((x, i) => Math.abs(x - s.pos[i]) < 1e-5)); assert.equal(d.state.flags, s.flags); assert.ok(Math.abs(d.state.angle_l - (TAU - 1)) < 1e-3);
  for (const k of ['front_y', 'rear_y', 'front_tilt', 'steer', 'wheel', 'throttle', 'turret']) assert.ok(Math.abs(d.state[k] - s[k]) < 0.01, k); assert.equal(decode(b.slice(1)), null); assert.ok(decode(encode({}))); assert.ok(decode(encode({ pos: [NaN, Infinity, 'x'], quat: null })));
  console.log(`addresses, and a state is ${b.byteLength} bytes for ${Object.values(FIELDS).reduce((n, f) => n + f.n, 0)} numbers`);
}

async function pages() {
  for (const [path, file] of [['/', 'heli-sim.html'], ['/index.html', 'heli-sim.html'], ['/crawler', 'rock-crawler.html'], ['/crawler/', 'rock-crawler.html'], ['/crawler?x=1', 'rock-crawler.html']]) {
    const name = `${here}../dist/www/${file}`; if (!existsSync(name)) { console.log(`${file} is not built, skipped`); continue; }
    const want = readFileSync(name), a = await get(path), z = await get(path, { 'Accept-Encoding': 'gzip' }), n = await get(path, { 'If-None-Match': a.headers.etag }), h = await get(path, {}, 'HEAD');
    assert.equal(a.code, 200); assert.ok(a.body.equals(want)); assert.equal(z.headers['content-encoding'], 'gzip'); assert.ok(gunzipSync(z.body).equals(want)); assert.equal(n.code, 304); assert.equal(n.body.length, 0); assert.equal(h.body.length, 0); assert.equal(+h.headers['content-length'], want.length); assert.equal(a.headers.vary, 'Accept-Encoding');
  }
  assert.equal((await get('/net.js')).code, 404); assert.equal((await get('/crawler/ws')).code, 426); assert.ok(gzipSync('x')); console.log('both pages come out byte for byte, gzipped, and as 304');
}

async function together() {
  const events = [], a = make(' Ann\u0000\n ', '', { onEvent: (...e) => events.push(e) }); await on(a); assert.deepEqual([a.me.name, a.me.room, a.players.size], ['Ann', 'everyone', 0]); a.setInfo({ truck: 'one' });
  const b = make('ann', 'EVERYONE'); await on(b); assert.equal(b.me.name, 'ann 2'); await until(() => a.players.size === 1 && only(b)?.info.truck === 'one', 'info of the first');
  b.setInfo({ truck: 'two', build: { a: [1, 'é'] } }); await until(() => only(a).info.build?.a[1] === 'é', 'info that changes'); b.rename('Bob'); await until(() => names(a)[0] === 'Bob' && b.me.name === 'Bob', 'name'); b.rename('ANN'); await until(() => names(a)[0] === 'ANN 2' && b.me.name === 'ANN 2', 'taken name');
  b.event('horn', { long: true }); await until(() => events.length, 'event'); assert.deepEqual([events[0][0], events[0][1], events[0][2].id], ['horn', { long: true }, b.me.id]); for (let i = 0; i < 50; i++) b.event('hit', i); await wait(100); assert.ok(events.length > 15 && events.length < 25);
  const c = make('Other', 'elsewhere'); await on(c); for (let i = 0; i < 20; i++) { for (const n of [a, b, c]) n.send(still(i / 100)); await wait(16); } assert.equal(c.players.size, 0); assert.equal(a.players.size, 1); assert.ok(a.sample(only(a), 0.016)); assert.equal(only(b).id, a.me.id); assert.ok(Math.abs(a.ahead(only(a)).pos[0] - 0.19) < 0.02);
  b.leave(); await until(() => a.players.size === 0, 'leaving'); assert.equal(b.status, 'off'); await until(() => a.ping > 0, 'ping'); await quit(); console.log(`two together: info, names, events, rooms apart; ping ${a.ping.toFixed(1)} ms`);
}

async function eight() {
  const all = []; for (let i = 0; i < 8; i++) { all.push(make(`P${i}`, 'full house')); all[i].setInfo({ i }); if (i > 3) await on(...all); } await on(...all); await until(() => all.every((n) => n.players.size === 7 && [...n.players.values()].every((p) => `P${p.info.i}` === p.name)), 'eight see each other'); assert.equal(new Set(all.map((n) => n.me.id)).size, 8);
  const ninth = make('P9', 'Full House'); await until(() => ninth.status === 'off', 'turned away'); assert.match(ninth.problem, /full/); const t0 = Date.now(); let k = 0;
  while (Date.now() - t0 < 1500) { for (const n of all) n.send({ ...still(k * 0.03), vel: [1.8, 0, 0] }); k++; await wait(16); } await wait(50); for (const n of all) for (const p of n.players.values()) assert.ok(n.ahead(p).pos[0] > k * 0.03 - 0.2);
  all[3].leave(); await until(() => all[0].players.size === 6, 'one leaves'); const again = make('New', 'full house'); await on(again); assert.equal(again.players.size, 7); await quit(); console.log('eight together, the ninth is turned away');
}

async function rude() {
  const a = make('Ann', 'rude'), b = make('Bob', 'rude'); await on(a, b); await until(() => a.players.size === 1, 'both');
  // Gone without a word: the connection breaks, or just goes silent.
  const c = raw(); await until(() => c.head, 'handshake'); assert.match(c.head, /101[\s\S]*s3pPLMBiTxaQ9kYGzzhZRbK\+xOo=/); c.hello({ room: 'rude' }); await until(() => a.players.size === 2, 'raw joins'); c.s.destroy(); await until(() => a.players.size === 1, 'broken connection'); const t0 = Date.now();
  const d = raw(); await until(() => d.head, 'handshake'); d.hello({ room: 'rude', name: 'Silent' }); await until(() => a.players.size === 2, 'silent joins'); await until(() => a.players.size === 1, 'silent one is dropped', 12000); console.log(`silent client gone after ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  // One that does not read, while the others drive on.
  const e = raw(); await until(() => e.head, 'handshake'); e.hello({ room: 'rude', name: 'Stalled' }); await until(() => a.players.size === 2, 'stalled joins'); e.s.pause(); const pong = setInterval(() => { if (!e.closed) e.send(10, ''); }, 1000);
  const f = raw(), late = []; let fl = 0; await until(() => f.head, 'handshake'); f.hello({ room: 'rude', name: 'Flood' }); await wait(50); const seen = raw(); await until(() => seen.head, 'handshake'); seen.hello({ room: 'rude', name: 'Eye' }); await wait(50); let read = 0;
  const push = setInterval(() => { const x = Buffer.alloc(2000); x.writeDoubleBE(performance.now()); f.send(2, x); fl++; for (const q of seen.frames.splice(0)) if (q.op === 2) { late.push(performance.now() - q.data.readDoubleBE(1)); read++; } else if (q.op === 9) seen.send(10, ''); f.frames.splice(0).forEach((q) => { if (q.op === 9) f.send(10, ''); }); }, 12);
  await wait(11000); clearInterval(push); clearInterval(pong); late.sort((x, y) => x - y); assert.ok(read > fl * 0.8, `${read} of ${fl}`); assert.ok(late[Math.floor(late.length * 0.99)] < 60, `late ${late.at(-1)}`); console.log(`beside a stalled client (${fl * 2} kB sent, ${/leave Stalled/.test(log) ? 'dropped in the end' : 'still there'}): ${read} of ${fl} arrive, half within ${late[late.length >> 1].toFixed(1)} ms (up to 12 is this test), 99 % within ${late[Math.floor(late.length * 0.99)].toFixed(1)} ms`);
  for (const x of [e, f, seen]) x.s.destroy();
  // Rubbish.
  const cases = { 'no hello': [(x) => x.send(1, '{"t":"info"}'), 1008], 'not JSON': [(x) => x.send(1, 'hoi'), 1008], 'a list': [(x) => x.send(1, '[]'), 1008], NaN: [(x) => x.send(1, '{"t":"hello","v":1,"info":{"a":NaN}}'), 1008], '1e999': [(x) => x.send(1, '{"t":"hello","v":1,"info":{"a":1e999}}'), 1008], deep: [(x) => x.send(1, `{"t":"hello","v":1,"info":{"a":${'['.repeat(1500)}${']'.repeat(1500)}}}`), 1008], 'very deep': [(x) => x.send(1, '['.repeat(8000)), 1008], 'other version': [(x) => x.hello({ v: 2 }), 1008], 'broken UTF-8': [(x) => x.send(1, [0xc3, 0x28]), 1007],
    'no mask': [(x) => x.send(1, 'x', { mask: false }), 1002], 'unknown opcode': [(x) => x.send(5, 'x'), 1002], 'stray continuation': [(x) => x.send(0, 'x'), 1002], 'long ping': [(x) => x.send(9, 'x'.repeat(126)), 1002], 'split ping': [(x) => x.send(9, 'x', { fin: false }), 1002], 'long text': [(x) => x.send(1, 'x'.repeat(8193)), 1009], 'huge text': [(x) => x.send(1, 'x', { size: 2 ** 40 }), 1009], 'long binary': [(x) => { x.hello(); x.send(2, Buffer.alloc(2049)); }, 1009], 'long in pieces': [(x) => { x.hello(); x.send(1, 'x'.repeat(5000), { fin: false }); x.send(0, 'x'.repeat(5000)); }, 1009],
    'endless pieces': [(x) => { x.hello(); x.send(2, '', { fin: false }); for (let i = 0; i < 1000; i++) x.send(0, '', { fin: false }); }, 1008], 'too many messages': [(x) => { x.hello(); for (let i = 0; i < 100; i++) x.send(1, '{"t":"info","info":{}}'); }, 1008], 'bad close code': [(x) => { x.hello(); x.send(8, [3, 0xed]); }, 1002], goodbye: [(x) => { x.hello(); x.send(8, [3, 0xe8]); }, 1000] };
  await Promise.all(Object.entries(cases).map(async ([name, [f, code]]) => { const x = raw(); await until(() => x.head, name); f(x); await until(() => x.closed, `${name} closes`); assert.equal(x.code(), code, name); if (name === 'other version') assert.equal(x.json()[0].why, 'version'); }));
  for (let i = 0; i < 40; i++) { const x = raw(); await until(() => x.head, 'noise'); if (i % 2) x.hello({ room: 'rude' }); x.s.write(Buffer.from(Array.from({ length: 1 + rand() * 3000 }, () => rand() * 256))); x.s.end(); }
  const p = raw(); await until(() => p.head, 'pieces'); const h = Buffer.from(JSON.stringify({ t: 'hello', v: 1, name: '👩\u202e<b>Zoë</b> with a long name', room: 'x'.repeat(100), info: { big: 'x'.repeat(5000) } })); for (let i = 0; i < h.length; i += 700) { p.send(i ? 0 : 1, h.subarray(i, i + 700), { fin: i + 700 >= h.length }); if (!i) p.send(9, 'hi'); }
  await until(() => p.json().length, 'hello in pieces'); assert.equal(p.json()[0].room.length, 24); assert.equal(p.json()[0].name, '👩<b>Zoë</b> with'); assert.equal(p.frames.find((x) => x.op === 10).data.toString(), 'hi'); p.s.destroy();
  const mute = raw(), t1 = Date.now(); await until(() => mute.closed, 'one that never says hello', 9000); assert.ok(Date.now() - t1 < 6500);
  for (const [origin, code] of [[`http://127.0.0.1:${port}`, 101], ['null', 101], ['file://', 101], ['http://evil.example', 403], ['http://127.0.0.1:1', 403], ['127.0.0.1', 403]]) { const x = raw({ Origin: origin }); await until(() => x.head, origin); assert.match(x.head, new RegExp(` ${code} `), origin); x.s.destroy(); }
  for (const [host, origin] of [['play.example.org', 'https://play.example.org'], ['play.example.org:443', 'https://play.example.org']]) { const x = raw({ Host: host, Origin: origin }); await until(() => x.head, origin); assert.match(x.head, / 101 /); x.s.destroy(); }
  for (const [head, code] of [[{ 'Sec-WebSocket-Version': '8' }, 426], [{ 'Sec-WebSocket-Key': 'x' }, 400], [{ 'Sec-WebSocket-Key': null }, 400]]) { const x = raw(head); await until(() => x.head, 'bad handshake'); assert.match(x.head, new RegExp(` ${code} `)); }
  await wait(300); const many = Array.from({ length: 70 }, () => raw()); await until(() => many.every((x) => x.head), 'seventy at once'); assert.equal(many.filter((x) => / 101 /.test(x.head)).length, 62); assert.equal(many.filter((x) => / 503 /.test(x.head)).length, 8); many.forEach((x) => x.s.destroy());
  assert.equal(a.status, 'on'); assert.equal(b.status, 'on'); await until(() => a.players.size === 1, 'only the two are left', 12000); await quit(); assert.ok(!/Traceback/.test(log), log); console.log(`${Object.keys(cases).length} kinds of rubbish, foreign origins and too many connections are turned away, the others drive on`);
}

async function again() {
  const a = make('Ann', 'again'), b = make('Bob', 'again'); a.setInfo({ truck: 'one' }); await on(a, b); await until(() => a.players.size === 1, 'both'); await stop(); await until(() => a.status === 'lost' && b.status === 'lost', 'lost'); assert.match(a.problem, /Trying again/); assert.equal(a.players.size, 0); await wait(1200); b.setInfo({ truck: 'two' }); const t0 = Date.now(); await start(); await on(a, b); await until(() => names(a)[0] === 'Bob' && only(b)?.info.truck === 'one' && only(a).info.truck === 'two', 'back with the same info'); assert.equal(a.problem, '');
  // Cut off on one side only: the server still has the old one when the same player comes back.
  const socks = [], c = make('Cy', 'again', { WebSocketClass: class extends WebSocket { constructor(u) { super(u); socks.push(this); } close() {} } }); await on(c); await until(() => a.players.size === 2, 'three'); socks[0].onclose(); await until(() => c.status === 'on' && socks.length === 2, 'back'); await wait(100); assert.deepEqual(names(a), ['Bob', 'Cy']); assert.deepEqual(names(c), ['Ann', 'Bob']); assert.equal(c.me.name, 'Cy');
  const none = createNet({ url: null }); none.join('x'); assert.equal(none.status, 'off'); assert.ok(none.problem); await quit(); for (const s of socks) WebSocket.prototype.close.call(s); console.log(`after a restart everyone is back within ${Date.now() - t0} ms, without doubles`);
}

/** Counts what `send` lets through. */
function rate() {
  const got = []; let t = 0; class Fake { constructor() { this.readyState = 1; this.bufferedAmount = 0; queueMicrotask(() => { this.onopen(); this.onmessage({ data: JSON.stringify({ t: 'welcome', id: 1, name: 'x', room: 'y', players: [] }) }); }); } send(d) { if (typeof d !== 'string') got.push({ at: t, m: decode(d) }); } close() {} }
  const n = createNet({ url: 'ws://x', WebSocketClass: Fake, now: () => t }); n.join('x'); return wait(1).then(() => {
    const out = {}; for (const hz of [30, 60, 75, 144]) { got.length = 0; const from = t; while (t < from + 4000) { t += 1000 / hz; n.send({ ...still(t / 1000), vel: [1, 0, 0] }); } out[hz] = got.length / 4; assert.ok(out[hz] <= 30.5 && out[hz] > 24, `${hz}: ${out[hz]}`); }
    const x = t / 1000; n.send(still(x)); t += 50; got.length = 0; const from = t; while (t < from + 4000) { t += 1000 / 60; n.send(still(x + Math.sin(t) * 1e-4)); } const idle = got.length / 4; assert.ok(idle > 3.5 && idle <= 4.5, `${idle}`);
    t += 1000 / 60; n.send(still(x + 0.01)); assert.ok(got.at(-1).at === t); const last = got.at(-1).m; assert.ok(last.held > 15 && last.held < 18, `${last.held}`); n.leave(); console.log(`per second: ${Object.entries(out).map(([k, v]) => `${v} at ${k} Hz`).join(', ')}, ${idle} while it stands still`);
  });
}

// A winding drive: 2 to 4 m/s in bends down to half a metre, over bumps.
const place = (t) => [4 * Math.sin(0.55 * t) + 0.8 * Math.sin(1.9 * t), 0.02 * Math.sin(9 * t), 4 * Math.sin(0.43 * t + 1) + 0.7 * Math.cos(2.1 * t)];
function truth(t) {
  const d = 1e-4, p = place(t), a = place(t - d), b = place(t + d), vel = b.map((x, i) => (x - a[i]) / 2 / d), h = Math.atan2(vel[0], vel[2]), c = place(t + 2 * d), e = place(t - 2 * d), h1 = Math.atan2(c[0] - p[0], c[2] - p[2]), h0 = Math.atan2(p[0] - e[0], p[2] - e[2]), w = ((h1 - h0 + 3 * Math.PI) % TAU - Math.PI) / 2 / d;
  return { pos: p, vel, quat: [0, Math.sin(h / 2), 0, Math.cos(h / 2)], omega: [0, w, 0], wheel: 90 + 10 * Math.sin(t), wheel_angle: 90 * t - 10 * Math.cos(t) };
}
const angle = (p, q) => 2 * Math.acos(Math.min(1, Math.abs(p.reduce((n, x, i) => n + x * q[i], 0)))) * 180 / Math.PI;

/** Plays `seconds` of `path` through a made-up line: `late(k)` ms on the way, never overtaking. */
function play(path, seconds, late, { fps = 60, shift = 777777, from = 1, wobble = 0, way = 20 } = {}) {
  const track = createTrack(), queue = []; let free = 0; for (let k = 0, t = 0; t < seconds * 1000; k++, t += 1000 / 30) { const l = late(k, t); if (l === null) continue; free = Math.max(free, t + l); queue.push({ at: free, d: encode(path(t / 1000), t + shift, 0, way / 2) }); }
  const r = { n: 0, sum: 0, max: 0, turn: 0, spin: 0, back: 0, step: 0, ahead: 0, aheadMax: 0, delay: 0, errs: [] }; let before = null, was = 0; const dt = 1000 / fps;
  for (let t = 0; t < seconds * 1000; t += dt) {
    const real = t + wobble * rand(); while (queue[0]?.at <= real) { const q = queue.shift(); track.push(decode(q.d), q.at); }
    const s = track.sample(dt / 1000, real); if (!s) continue; if (t < from * 1000) { before = [...s.pos]; was = t; continue; }
    // Where it is on the path does not depend on the clock: compare with the nearest moment close to what it should show.
    const about = (t - way - track.delay) / 1000; let best = Infinity, when = about; for (let u = about - 0.15; u < about + 0.15; u += 0.001) { const e = Math.hypot(...path(u).pos.map((x, i) => x - s.pos[i])); if (e < best) { best = e; when = u; } }
    const w = path(when), timed = Math.hypot(...path(about).pos.map((x, i) => x - s.pos[i])); r.n++; r.sum += best; r.max = Math.max(r.max, best); r.errs.push(timed); if (Math.hypot(...w.vel) > 1) r.turn = Math.max(r.turn, angle(s.quat, w.quat)); r.delay += track.delay;
    if (w.wheel_angle !== undefined) r.spin = Math.max(r.spin, Math.abs(Math.atan2(Math.sin(s.wheel_angle - w.wheel_angle), Math.cos(s.wheel_angle - w.wheel_angle))));
    if (before) { const go = s.pos.map((x, i) => x - before[i]), v = Math.hypot(...w.vel); if (v > 0.1) r.back = Math.min(r.back, go.reduce((n, x, i) => n + x * w.vel[i], 0) / v); r.step = Math.max(r.step, Math.hypot(...go) / (t - was)); }
    before = [...s.pos]; was = t; const g = track.ahead(real, way / 2), e = Math.hypot(...path(t / 1000).pos.map((x, i) => x - g.pos[i])); r.ahead += e; r.aheadMax = Math.max(r.aheadMax, e);
  }
  r.mean = r.sum / r.n; r.ahead /= r.n; r.delay /= r.n; r.timed = r.errs.reduce((a, b) => a + b, 0) / r.n; return r;
}
const mm = (x) => (x * 1000).toFixed(1);
function smooth() {
  const top = Math.max(...Array.from({ length: 6000 }, (_, i) => Math.hypot(...truth(i / 100).vel))); console.log(`smoothing, up to ${top.toFixed(1)} m/s:`);
  const lines = [['steady line', () => 20, 3, 8], ['30 ms jitter', () => 20 + rand() * 30, 6, 60], ['30 ms jitter, 5 % late by 60 to 160 ms', () => 20 + rand() * 30 + (rand() < 0.05 ? 60 + rand() * 100 : 0), 8, 130], ['the same, and a 300 ms hole every 5 s', (k, t) => 20 + rand() * 30 + (rand() < 0.05 ? 60 + rand() * 100 : 0) + Math.max(0, 300 - t % 5000), 15, 500]];
  for (const [name, late, mean, max] of lines) {
    const r = play(truth, 60, late, { wobble: 3 }); console.log(`  ${name}: ${mm(r.mean)} mm off the path on average, ${mm(r.max)} at most, ${mm(r.timed)} counting time; ${r.delay.toFixed(0)} ms behind the quickest message; wheels off by ${r.spin.toFixed(2)} rad at most; turned wrong ${r.turn.toFixed(1)}° at most; most backwards in a frame ${mm(-r.back)} mm; fastest ${(r.step * 1000).toFixed(1)} m/s; 'ahead' off by ${mm(r.ahead)}, at most ${mm(r.aheadMax)}`);
    assert.ok(r.mean * 1000 < mean && r.max * 1000 < max, name); assert.ok(r.back > -0.0005, 'no way back');
  }
  // Standing, driving off, braking hard: how far it ever leaves the line it drives on.
  const go = (t) => { const u = t % 4, v = u < 1 ? 0 : u < 2 ? 3 * (u - 1) : u < 3 ? 3 : u < 3.2 ? 3 - 15 * (u - 3) : 0, x = Math.floor(t / 4) * 4.8 + (u < 1 ? 0 : u < 2 ? 1.5 * (u - 1) ** 2 : u < 3 ? 1.5 + 3 * (u - 2) : u < 3.2 ? 4.5 + 3 * (u - 3) - 7.5 * (u - 3) ** 2 : 4.8); return { pos: [x, 0, 0], vel: [v, 0, 0], quat: [0, 0, 0, 1], omega: [0, 0, 0] }; };
  const b = play(go, 60, lines[1][1]); console.log(`  stop and go: ${mm(b.timed)} mm counting time, most backwards in a frame ${mm(-b.back)} mm`); assert.ok(b.back > -0.004);
  // Set back somewhere else: from one frame to the next, nothing in between.
  const tr = createTrack(), seen = new Set(); let n = 0; for (let t = 0; t < 2000; t += 1000 / 60) { if (n++ % 2 === 0) tr.push(decode(encode(still(t < 1000 ? 0 : 3), t)), t + 10); const s = tr.sample(1 / 60, t + 11); seen.add(s.pos[0]); } assert.deepEqual([...seen], [0, 3]);
  assert.equal(tr.sample(1 / 60, 6000), null); console.log('  a teleport is one step, and it is gone after 3 s of silence');
}

try { helpers(); await rate(); smooth(); await start(); await pages(); await together(); await eight(); await rude(); await again(); console.log('all good'); } catch (e) { console.error(e, log.slice(-3000)); process.exitCode = 1; } finally { await quit(); server?.kill('SIGKILL'); }
