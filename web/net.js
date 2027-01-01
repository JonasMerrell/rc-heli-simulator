// Driving together: talks to the server (tools/serve.py) and works out where the others are in between their messages.
//   const net = createNet({ url: serverFor(location, typed), onChange, onEvent }); net.join('Name', 'room');
//   every frame:  net.send(state, time);  for (const p of net.players.values()) { const s = net.sample(p, dt); ... }
// Works without a page too, so that node can test it.
const TAU = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), wrap = (a) => a - TAU * Math.round(a / TAU), turn = (a) => { const v = a - TAU * Math.floor(a / TAU); return v < TAU ? v : 0; };
const VERSION = 1, RATE = 1000 / 30, IDLE = 250, STALE = 3000;

/**
 * What is sent of a vehicle, in this order. `n` numbers of `type`, each multiplied by `scale`. `still`: a smaller change is
 * not movement. `mix`: how it goes from one message to the next: 'path' (a curve with the speed in `vel`), 'turn' (rotation),
 * 'line', 'angle' (the short way, or with the speed in `by`, which may be several turns), 'step' (the newest).
 */
export const FIELDS = {
  pos: { n: 3, type: 'f32', scale: 1, still: 0.0005, mix: 'path', unit: 'm, in the world' },
  quat: { n: 4, type: 'i16', scale: 32767, still: 0.001, mix: 'turn', unit: 'x, y, z, w, unit length' },
  vel: { n: 3, type: 'i16', scale: 1000, still: 0.02, mix: 'line', unit: 'm/s, in the world, up to 32' },
  omega: { n: 3, type: 'i16', scale: 500, still: 0.05, mix: 'line', unit: 'rad/s, around the axes of the vehicle, up to 65' },
  front_y: { n: 1, type: 'i16', scale: 1e5, still: 0.0003, mix: 'line', unit: 'm, up to 0.32' },
  rear_y: { n: 1, type: 'i16', scale: 1e5, still: 0.0003, mix: 'line', unit: 'm, up to 0.32' },
  front_tilt: { n: 1, type: 'i16', scale: 1e4, still: 0.002, mix: 'line', unit: 'rad, up to 3.2' },
  rear_tilt: { n: 1, type: 'i16', scale: 1e4, still: 0.002, mix: 'line', unit: 'rad, up to 3.2' },
  steer: { n: 1, type: 'i16', scale: 1e4, still: 0.005, mix: 'line', unit: 'rad, up to 3.2' },
  wheel: { n: 1, type: 'i16', scale: 50, still: 0.1, mix: 'line', unit: 'rad/s, up to 650' },
  wheel_angle: { n: 1, type: 'angle', still: 0.02, mix: 'angle', by: 'wheel', unit: 'rad, comes out as 0 to 2 pi' },
  wheel_l: { n: 1, type: 'i16', scale: 50, still: 0.1, mix: 'line', unit: 'rad/s, up to 650' },
  wheel_r: { n: 1, type: 'i16', scale: 50, still: 0.1, mix: 'line', unit: 'rad/s, up to 650' },
  angle_l: { n: 1, type: 'angle', still: 0.02, mix: 'angle', by: 'wheel_l', unit: 'rad, comes out as 0 to 2 pi' },
  angle_r: { n: 1, type: 'angle', still: 0.02, mix: 'angle', by: 'wheel_r', unit: 'rad, comes out as 0 to 2 pi' },
  throttle: { n: 1, type: 'i8', scale: 100, still: 0.03, mix: 'line', unit: '-1 to 1' },
  turret: { n: 1, type: 'angle', still: 0.005, mix: 'angle', unit: 'rad, comes out as 0 to 2 pi' },
  flags: { n: 1, type: 'u32', still: 0, mix: 'step', unit: 'bits' },
};
const LIST = Object.entries(FIELDS).map(([name, f]) => ({ name, ...f })), SIZE = { f32: 4, i16: 2, i8: 1, angle: 2, u32: 4 }, TOP = { i16: 32767, i8: 127 };
const LINES = LIST.filter((f) => f.mix === 'line' && f.n === 1).map((f) => f.name), ANGLES = LIST.filter((f) => f.mix === 'angle');
// In front: version (u8), time of the sender in 0.1 ms (u32), how long it stood still just before in 0.1 ms (u16), its delay to the server in ms (u8).
const HEAD = 8, BYTES = HEAD + LIST.reduce((n, f) => n + f.n * SIZE[f.type], 0);

/** A state as bytes. Anything missing or not a number is sent as 0. */
export function encode(state, time = 0, held = 0, lag = 0) {
  const v = new DataView(new ArrayBuffer(BYTES)); let at = HEAD;
  v.setUint8(0, VERSION); v.setUint32(1, Math.round(time * 10) % 2 ** 32); v.setUint16(5, clamp(Math.round(held * 10), 0, 65535)); v.setUint8(7, clamp(Math.round(lag), 0, 255));
  for (const f of LIST) for (let i = 0; i < f.n; i++) {
    let x = +(f.n > 1 ? state[f.name]?.[i] : state[f.name]); if (!Number.isFinite(x)) x = f.name === 'quat' && i === 3 ? 1 : 0;
    if (f.type === 'f32') v.setFloat32(at, x); else if (f.type === 'u32') v.setUint32(at, x); else if (f.type === 'angle') v.setUint16(at, Math.round(x / TAU * 65536));
    else { const q = Math.round(clamp(x * f.scale, -TOP[f.type], TOP[f.type])); if (f.type === 'i8') v.setInt8(at, q); else v.setInt16(at, q); }
    at += SIZE[f.type];
  }
  return v.buffer;
}

/** Bytes back to { time, held, lag, state }, or null if they make no sense. */
export function decode(buffer, from = 0) {
  if (buffer.byteLength - from !== BYTES) return null;
  const v = new DataView(buffer, from), state = {}; let at = HEAD; if (v.getUint8(0) !== VERSION) return null;
  for (const f of LIST) {
    const out = [];
    for (let i = 0; i < f.n; i++) { out.push(f.type === 'f32' ? v.getFloat32(at) : f.type === 'u32' ? v.getUint32(at) : f.type === 'angle' ? v.getUint16(at) / 65536 * TAU : (f.type === 'i8' ? v.getInt8(at) : v.getInt16(at)) / f.scale); at += SIZE[f.type]; }
    state[f.name] = f.n > 1 ? out : out[0];
  }
  const l = Math.hypot(...state.quat); if (!(l > 0.5) || !state.pos.every((x) => Math.abs(x) < 1e4)) return null;
  state.quat = state.quat.map((x) => x / l);
  return { time: v.getUint32(1) / 10, held: v.getUint16(5) / 10, lag: v.getUint8(7), state };
}

const mul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], ONE = [0, 0, 0, 1];
function slerp(a, b, t) {
  let c = dot(a, b) + a[3] * b[3]; const s = c < 0 ? -1 : 1; c *= s; let p = 1 - t, q = t;
  if (c < 0.9999) { const w = Math.acos(c), d = Math.sin(w); p = Math.sin(p * w) / d; q = Math.sin(q * w) / d; }
  const r = a.map((x, i) => x * p + b[i] * q * s), l = Math.hypot(...r); return r.map((x) => x / l);
}
/** Turned on for `s` seconds at `w` rad/s around its own axes. */
function spun(q, w, s) { const l = Math.hypot(...w), h = l * s / 2; if (h < 1e-6) return q; const k = Math.sin(h) / l; return mul(q, [w[0] * k, w[1] * k, w[2] * k, Math.cos(h)]); }
/** How far ahead it is guessed when nothing came for `ms`: all of it at first, then ever less, never more than 200 ms. */
const reach = (ms) => (ms < 120 ? Math.max(ms, 0) : 200 - 80 * Math.exp((120 - ms) / 80));

/** Follows one vehicle through the messages that come in. Times are in ms; the sender's clock may differ from ours. */
export function createTrack() {
  let snaps = [], late = [], clock = 0, lag = 0, base = 0, delay = 80, gap = RATE, play = null, heard = -Infinity, asked = 0, acc = [0, 0, 0], out = null;
  let off = null; // what is still shown beside the newest guess, after a guess turned out wrong

  // Where it was at `t`, or will be if that has not come in yet.
  function at(t) {
    let k = snaps.length - 1; const last = snaps[k];
    if (t >= last.t) return guess(last, reach(t - last.t) / 1000);
    while (k > 0 && snaps[k - 1].t > t) k--;
    if (!k) return snaps[0]; const a = snaps[k - 1], b = snaps[k], h = (b.t - a.t) / 1000, f = (t - a.t) / 1000 / h;
    if (b.jump) return a;
    // The speed at both ends bends the path, but not beyond where it went: it may have hit something in between.
    const move = b.pos.map((x, i) => x - a.pos[i]), far = 3 * Math.hypot(...move), ka = Math.min(1, far / (Math.hypot(...a.vel) * h || 1)), kb = Math.min(1, far / (Math.hypot(...b.vel) * h || 1));
    const e = f * f * (3 - 2 * f), u = f * (1 - f) ** 2 * h * ka, v = f * f * (f - 1) * h * kb, s = { pos: a.pos.map((x, i) => x + move[i] * e + a.vel[i] * u + b.vel[i] * v), quat: slerp(a.quat, b.quat, f), flags: a.flags };
    for (const n of ['vel', 'omega']) s[n] = a[n].map((x, i) => x + (b[n][i] - x) * f);
    for (const n of LINES) s[n] = a[n] + (b[n] - a[n]) * f;
    for (const { name, by } of ANGLES) { const rolled = by ? (a[by] + b[by]) / 2 * h : 0; s[name] = a[name] + (rolled + wrap(b[name] - a[name] - rolled)) * f; }
    return s;
  }
  function guess(a, s) {
    if (!s) return a; const slowing = dot(a.vel, acc), k = slowing < 0 ? Math.min(s, -dot(a.vel, a.vel) / slowing) : s, g = k < s ? 0 : 1; // brakes to a stop, not into reverse
    const r = { ...a, pos: a.pos.map((x, i) => x + a.vel[i] * k + acc[i] * k * k / 2), vel: a.vel.map((x, i) => (x + acc[i] * k) * g), quat: spun(a.quat, a.omega, s) };
    for (const { name, by } of ANGLES) if (by) r[name] = a[name] + a[by] * s;
    return r;
  }
  // The picture must not jump when what we know changes: keep the difference, and let it fade.
  function blend(change) {
    const had = snaps.length && play !== null, old = had && at(play); change(); if (!had) return; const now = at(play); if (old === now) return;
    const d = old.pos.map((x, i) => x - now.pos[i]); if (Math.hypot(...d) > (snaps.at(-1).jump ? 0.5 : 1.5)) { off = null; return; }
    off ??= { pos: [0, 0, 0], quat: ONE, k: {} }; off.pos = off.pos.map((x, i) => x + d[i]); off.quat = mul(off.quat, mul(old.quat, [-now.quat[0], -now.quat[1], -now.quat[2], now.quat[3]]));
    for (const n of LINES) off.k[n] = (off.k[n] ?? 0) + old[n] - now[n]; for (const { name } of ANGLES) off.k[name] = wrap((off.k[name] ?? 0) + old[name] - now[name]);
  }
  return {
    get delay() { return delay; },
    push(m, now) {
      let last = snaps.at(-1); const t = last ? clock + ((Math.round((m.time - clock) * 10) | 0) / 10) : m.time; // the sender's clock starts again after five days
      if (last && (t > last.t + 1000 || t < last.t - 1000)) { snaps = []; late = []; play = off = last = null; }
      if (last && t <= last.t) return; clock = t; heard = now; lag = m.lag; const s = { ...m.state, t };
      // How late messages are, counted from the quickest of the last six seconds.
      late.push({ at: now, by: now - t }); while (late.length > 200 || late[0].at < now - 6000) late.shift();
      const by = late.map((x) => x.by).sort((a, b) => a - b); base = by[0]; if (last && t - last.t < 80) gap += (t - last.t - gap) * 0.1;
      delay = clamp(gap + by[Math.floor((by.length - 1) * 0.9)] - base + 6, 50, 120);
      blend(() => {
        if (last) {
          const still = t - m.held; if (m.held && still > last.t + 1) { last = { ...last, t: still, jump: false }; snaps.push(last); }
          const h = (t - last.t) / 1000; s.jump = Math.hypot(...s.pos.map((x, i) => x - last.pos[i] - (last.vel[i] + s.vel[i]) / 2 * h)) > 0.5;
        }
        snaps.push(s); while (snaps.length > 60 || (snaps.length > 4 && snaps[1].t < play)) snaps.shift();
        // Speeding up, braking and bends, from about the last 70 ms.
        const from = snaps.findLast((x) => x.t < t - 50), h = from && (t - from.t) / 1000; acc = [0, 0, 0];
        if (h && h < 0.2 && !snaps.some((x) => x.jump && x.t > from.t)) { acc = s.vel.map((x, i) => (x - from.vel[i]) / h); const l = Math.hypot(...acc); if (l > 12) acc = acc.map((x) => x * 12 / l); }
      });
    },
    sample(dt, now) {
      if (!snaps.length || now - heard > STALE) { play = off = null; return null; }
      // Runs on smoothly with the frames, a little faster or slower to stay `delay` behind the newest that could be here.
      const passed = now - asked, step = Math.abs(dt * 1000 - passed) < 20 ? dt * 1000 : passed, want = now - base - delay; asked = now;
      if (play === null) play = want; else { play += step; const wrong = want - play; if (Math.abs(wrong) > 250) blend(() => { play = want; }); else play += clamp(wrong * 0.05, -0.1 * step, 0.1 * step); }
      const s = at(play); out ??= {}; for (const f of LIST) out[f.name] = s[f.name];
      if (off) {
        const k = Math.exp(-step / 90); off.pos = off.pos.map((x) => x * k); off.quat = slerp(ONE, off.quat, k); for (const n in off.k) off.k[n] *= k;
        out.pos = out.pos.map((x, i) => x + off.pos[i]); out.quat = mul(off.quat, out.quat); for (const n in off.k) out[n] += off.k[n];
        if (Math.hypot(...off.pos) < 1e-4 && off.quat[3] > 0.999999 && Object.values(off.k).every((x) => Math.abs(x) < 1e-3)) off = null;
      }
      for (const { name } of ANGLES) out[name] = turn(out[name]); return out;
    },
    ahead(now, mine = 0) {
      const last = snaps.at(-1); if (!last || now - heard > STALE) return null;
      const { pos, quat, vel, omega } = at(now - base + lag + mine); return { pos: [...pos], quat: [...quat], vel: [...vel], omega: [...omega] };
    },
  };
}

/**
 * The address to connect to. A page that came from a server uses that one; a page opened from disk uses what was typed:
 * a name, an address with or without a port, or a whole link. null if there is nothing to go by.
 */
export function serverFor(location, typed = '') {
  const web = /^https?:$/.test(location?.protocol ?? ''), text = web ? `${location.protocol}//${location.host}` : String(typed ?? '').trim(); if (!text) return null;
  const [, scheme, rest] = /^(?:(\w+):\/\/)?(.*)$/.exec(text); if (scheme && !/^(https?|wss?)$/i.test(scheme)) return null;
  try {
    const u = new URL(`http://${rest}`), name = u.hostname, port = /^[^/?#]*:(\d+)(?:[/?#]|$)/.exec(rest)?.[1]; if (!name) return null;
    const plain = /^[\d.]+$/.test(name) || name.startsWith('[') || !name.includes('.') || /\.(local|lan|localhost)$/.test(name) || (port && port !== '443');
    const safe = scheme ? /s$/i.test(scheme) : !plain;
    return `${safe ? 'wss' : 'ws'}://${name}${port && port !== (safe ? '443' : '80') ? `:${port}` : ''}${/\/ws\/?$/.test(u.pathname) ? u.pathname : '/crawler/ws'}`;
  } catch { return null; }
}

const SORRY = { full: 'That room is full.', version: 'This page and the server are not the same version. Reload the page.', bad: 'The server did not understand this page. Reload it.' };

/**
 * `url`: from serverFor, or a function that gives it. `onChange(net)`: the status, the players or something about them changed.
 * `onEvent(kind, data, player)`: someone else's event.
 */
export function createNet({ url, onChange = () => {}, onEvent = () => {}, WebSocketClass = globalThis.WebSocket, now = () => performance.now() } = {}) {
  const players = new Map(), tracks = new WeakMap(), secret = Array.from({ length: 4 }, () => Math.random().toString(36).slice(2, 10)).join('');
  let ws = null, status = 'off', problem = '', me = { id: 0, name: '', room: '' }, want = null, info = '{}', told = '', tries = 0, retry = 0, giveUp = 0, beat = 0, infoTimer = 0, infoAt = -Infinity, since = 0, heard = 0, trips = [];
  let sent = null, next = -Infinity, sentAt = 0, stillAt = 0;
  const changed = () => onChange(net), say = (m) => { if (ws?.readyState === 1) ws.send(JSON.stringify(m)); }, half = () => (trips.length ? Math.min(...trips) / 2 : 0);

  function add(p) { const q = { id: p.id, name: String(p.name), info: p.info ?? {} }; players.set(q.id, q); tracks.set(q, createTrack()); }
  function drop() {
    for (const t of [retry, giveUp, beat, infoTimer]) clearTimeout(t); infoTimer = 0; const old = ws; ws = null; players.clear(); sent = null; me.id = 0;
    if (old) { old.onopen = old.onmessage = old.onclose = null; old.onerror = () => {}; try { old.close(1000); } catch { /* never opened */ } }
  }
  function lost(why) {
    if (status === 'on' && now() - since > 10000) tries = 0; drop(); status = 'lost'; problem = why;
    retry = setTimeout(open, Math.min(500 * 2 ** tries++, 8000) * (0.8 + Math.random() * 0.4)); changed();
  }
  function stop(why) { want = null; drop(); status = 'off'; problem = why; changed(); }
  function open() {
    const to = typeof url === 'function' ? url() : url; if (!to) return stop('Type the address of the server first.');
    try { ws = new WebSocketClass(to); } catch { return stop(/^ws:/.test(to) && globalThis.location?.protocol === 'https:' ? 'A page opened with https can only reach a server with https.' : 'That address does not work.'); }
    const failed = () => lost(status === 'on' ? 'The connection was lost. Trying again.' : 'The server does not answer. Trying again.');
    ws.binaryType = 'arraybuffer'; ws.onclose = ws.onerror = failed; giveUp = setTimeout(failed, 8000);
    ws.onopen = () => { told = info; say({ t: 'hello', v: VERSION, name: want.name, room: want.room, info: JSON.parse(info), key: secret }); };
    ws.onmessage = (e) => {
      heard = now(); if (typeof e.data !== 'string') { state(e.data); return; }
      let m; try { m = JSON.parse(e.data); } catch { return; } hear(m);
    };
  }
  function state(data) {
    if (!data.byteLength) return; const p = players.get(new Uint8Array(data)[0]), m = p && decode(data, 1); if (m) tracks.get(p).push(m, heard);
  }
  function hear(m) {
    const p = players.get(m.id ?? m.from);
    if (m.t === 'welcome') {
      clearTimeout(giveUp); players.clear(); m.players.forEach(add); me = { id: m.id, name: m.name ?? want.name, room: m.room }; status = 'on'; problem = ''; since = now(); trips = []; pulse(); if (info !== told) tell();
    } else if (m.t === 'join') add(m.player);
    else if (m.t === 'leave') players.delete(m.id);
    else if (m.t === 'info' && p) p.info = m.info;
    else if (m.t === 'name') { if (m.id === me.id) me.name = m.name; else if (p) p.name = m.name; }
    else if (m.t === 'event') { if (p) onEvent(m.kind, m.data, p); return; }
    else if (m.t === 'pong') { trips.push(heard - m.n); if (trips.length > 10) trips.shift(); return; }
    else if (m.t === 'sorry') return stop(SORRY[m.why] ?? SORRY.bad);
    else return;
    changed();
  }
  // Tells how far away the server is, and notices when it is gone without a word.
  function pulse(quiet = 0) {
    if (quiet > 3) return lost('The connection was lost. Trying again.'); const t = now(); say({ t: 'ping', n: t });
    beat = setTimeout(() => pulse(heard < t ? quiet + 1 : 0), trips.length < 3 ? 500 : 2500);
  }
  function tell() {
    if (infoTimer || status !== 'on' || info === told) return; const wait = 200 - (now() - infoAt);
    if (wait > 0) { infoTimer = setTimeout(() => { infoTimer = 0; tell(); }, wait); return; } // a slider being dragged
    told = info; infoAt = now(); say({ t: 'info', info: JSON.parse(info) });
  }
  const same = (s) => LIST.every((f) => { for (let i = 0; i < f.n; i++) { const a = f.n > 1 ? s[f.name]?.[i] : s[f.name], d = (a || 0) - sent[f.name][i]; if (!(Math.abs(f.type === 'angle' ? wrap(d) : d) <= f.still)) return false; } return true; });

  const net = {
    get status() { return status; }, get problem() { return problem; }, get me() { return me; }, players,
    /** The way to the server and back in ms, 0 until known. */
    get ping() { return half() * 2; },
    join(name, room = '') { drop(); want = { name: String(name ?? ''), room: String(room ?? '') }; me = { id: 0, name: want.name, room: want.room }; tries = 0; status = 'connecting'; problem = ''; open(); if (status === 'connecting') changed(); },
    leave() { stop(''); },
    /** Whatever the others need to know to draw this vehicle; up to 4 kB as JSON. */
    setInfo(o) { const s = JSON.stringify(o ?? {}); if (s === info) return; if (s.length > 4000) { console.warn('net: info is too big to send'); return; } info = s; tell(); },
    rename(name) { if (!want || name === want.name) return; want.name = String(name); say({ t: 'name', name: want.name }); },
    event(kind, data = null) { if (status === 'on') say({ t: 'event', kind, data }); },
    /** Call every frame, also when paused. `time` in ms: when the state was true; the time given to requestAnimationFrame is steadier than the clock. */
    send(s, time = now()) {
      if (status !== 'on' || ws.readyState !== 1) return; const still = sent && same(s); if (still) stillAt = time;
      if (time < next - 4 && time > next - 1000) return; if (still && time - sentAt < IDLE - 4) return;
      if (ws.bufferedAmount > 1000) return; // the line is stuck: old positions are no use later
      ws.send(encode(s, time, sent && !still && stillAt > sentAt && time - sentAt > 1.5 * RATE ? time - stillAt : 0, half()));
      next = Math.abs(time - next) < RATE ? next + RATE : time + RATE; sent = {}; for (const f of LIST) sent[f.name] = f.n > 1 ? Array.from({ length: f.n }, (_, i) => +s[f.name]?.[i] || 0) : [+s[f.name] || 0]; sentAt = stillAt = time;
    },
    /** A player's state for this frame, smooth and a little in the past, or null. Call it once per frame with the seconds that passed. The object is used again next time. */
    sample: (player, dt) => tracks.get(player)?.sample(dt, now()) ?? null,
    /** Where a player is right now as well as can be guessed, as { pos, quat, vel, omega }, or null: for collisions, not to draw. */
    ahead: (player) => tracks.get(player)?.ahead(now(), half()) ?? null,
  };
  return net;
}
