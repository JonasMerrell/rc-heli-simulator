// What you hear in Rock Crawler. The truck's sounds follow what the simulation says each part is doing, the
// park's come from where the water, fires and trees are. web/sounds.js makes the sounds themselves.
import * as THREE from 'three';
import { makeSounds, SR } from './sounds.js';

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const WOOD = 10;
// By number, as KINDS in park.js, and 10 for wooden decks: the loop, short sounds, how many per metre rolled and per metre slipped, and their loudness.
const SURFACES = [
  { bed: 'rock', bits: 'pat', roll: 5, slip: 7, loud: 0.12, bedGain: 0.3 }, { bed: 'sand', bits: 'grain', roll: 14, slip: 40, loud: 0.13, bedGain: 0.42 },
  { bed: 'mud', bits: 'squelch', roll: 11, slip: 16, loud: 0.26, bedGain: 0.5 }, { bed: 'gravel', bits: 'crunch', roll: 22, slip: 28, loud: 0.15, bedGain: 0.36 },
  { bed: 'water', bits: 'slosh', roll: 8, slip: 14, loud: 0.24, bedGain: 0.6 }, { bed: 'road', bits: null, roll: 0, slip: 0, loud: 0, bedGain: 0.13 },
  { bed: 'snow', bits: 'scrunch', roll: 15, slip: 18, loud: 0.17, bedGain: 0.5 }, { bed: 'ice', bits: null, roll: 0, slip: 0, loud: 0, bedGain: 0.26 },
  { bed: 'gravel', bits: 'grain', roll: 10, slip: 34, loud: 0.11, bedGain: 0.2 }, { bed: 'sand', bits: 'grain', roll: 6, slip: 18, loud: 0.07, bedGain: 0.3 },
  { bed: 'wood', bits: 'plank', roll: 13, slip: 6, loud: 0.2, bedGain: 0.55 },
];
const BEDS = [...new Set(SURFACES.map((s) => s.bed))];
export function createCrawlerAudio() {
  let ctx = null, n = null, bank = null, volume = 0.6, around = 0.6, engine = 0.4, beeped = false; const ready = makeSounds().then((b) => { bank = b; if (ctx) wire(); });
  const lastOf = {}, right = new THREE.Vector3(), tmp = new THREE.Vector3(), was = { on: [], y: [], fall: [0, 0, 0, 0], spill: [0, 0, 0, 0], turn: 0, gear: 0, throttle: 0, steer: 0, scrape: 0, front: 0, rear: 0, rescues: 0, lamps: null, low: false, hitAt: 0, metAt: 0, lashAt: 0, bumpAt: 0 };
  let caved = 0, lookAt = 0, birdAt = 4, frogAt = 2, dripAt = 1, beepAt = 0, quiet = 1, uneven = 0;

  function start() { if (!ctx) { ctx = new AudioContext({ latencyHint: 'interactive', sampleRate: SR }); if (bank) wire(); } if (ctx.state !== 'running' && !document.hidden) ctx.resume(); }
  function wire() {
    const gain = (v, ...to) => { const g = ctx.createGain(); g.gain.value = v; for (const t of to) g.connect(t); return g; }, filter = (type, f, q, to, db = 0) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; b.gain.value = db; b.connect(to); return b; };
    const limit = ctx.createDynamicsCompressor(); limit.threshold.value = -9; limit.knee.value = 6; limit.ratio.value = 14; limit.attack.value = 0.002; limit.release.value = 0.14; limit.connect(ctx.destination);
    const master = gain(0, limit), room = (b) => { const c = ctx.createConvolver(); c.normalize = false; c.buffer = b; c.connect(master); return c; }, hall = gain(0.1, room(bank.hall)), cave = gain(0, room(bank.cave));
    const pan = ctx.createStereoPanner(); pan.connect(master); pan.connect(hall); pan.connect(cave); const air = filter('lowpass', 14000, 0.5, pan), truck = gain(0, air);
    const world = gain(0, master, cave), ui = gain(1, limit);
    // The body rings along with the motor: that is what makes it sound like one thing.
    const shell = filter('peaking', 1150, 1.6, filter('peaking', 2900, 2, filter('highpass', 130, 0.6, truck), 5), 7), works = gain(0.4, shell), motor = filter('lowpass', 4000, 0.8, works);
    const loop = (name, to, rate = 1) => { const s = ctx.createBufferSource(), g = gain(0, to); s.buffer = bank.loops[name]; s.loop = true; s.playbackRate.value = rate; s.connect(g); s.start(0, Math.random() * s.buffer.duration); return { g: g.gain, r: s.playbackRate }; };
    const far = (name) => { const p = ctx.createStereoPanner(); p.connect(world); const f = filter('lowpass', 12000, 0.4, p); return Object.assign(loop(name, f), { p: p.pan, f: f.frequency }); };
    n = { limit, master, hall, cave, truck, air, pan, world, ui, works, motor, low: loop('motorLow', motor), high: loop('motorHigh', motor), gears: loop('gears', works), servo: loop('servo', works), hum: loop('hum', works), scrub: loop('scrub', truck), drag: loop('drag', shell) };
    n.beds = Object.fromEntries(BEDS.map((k) => [k, loop(k, truck)])); n.far = Object.fromEntries(['roar', 'splash', 'brook', 'lap', 'leaves', 'wind', 'crickets', 'room', 'fire', 'sea'].map((k) => [k, far(k)]));
  }
  /** Plays one of the short sounds, never the same one twice in a row. */
  function play(name, gain, { rate = 1, pan = 0, to = n?.truck, after = 0, soft = 0 } = {}) {
    if (!n || gain < 0.002) return; const all = bank.shots[name]; let i = Math.floor(Math.random() * all.length); if (all.length > 1 && i === lastOf[name]) i = (i + 1) % all.length; lastOf[name] = i;
    const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = all[i]; s.playbackRate.value = rate * (all.length > 1 ? 0.92 + Math.random() * 0.16 : 1); g.gain.value = Math.min(gain, 1.2); let end = g;
    if (soft) { const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = soft; end.connect(f); end = f; } if (pan) { const p = ctx.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); end.connect(p); end = p; } s.connect(g); end.connect(to); s.start(ctx.currentTime + after);
  }
  function tone(f, at, len, gain, to = n?.ui, type = 'sine') { if (!n) return; const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime + at; o.type = type; o.frequency.value = f; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + 0.006); g.gain.setTargetAtTime(0, t + 0.006, len / 4); o.connect(g); g.connect(to); o.start(t); o.stop(t + len * 2); }
  /** Adds up everything of one kind that lies around you: how loud, from which side, how near. */
  function field(list, eye, size) { let e = 0, side = 0, near = 99; for (const s of list) { const x = s.x - eye.x, y = s.y - eye.y, z = s.z - eye.z, d = Math.sqrt(x * x + y * y + z * z), g = (s.w * size / (d + size)) ** 2 / (1 + (d / 5) ** 4); e += g; side += g * (x * right.x + y * right.y + z * right.z) / (d + size * 0.5); near = Math.min(near, d); } return { gain: Math.sqrt(e), pan: e ? side / e : 0, near }; }
  const inside = (boxes, p) => Math.min(1, boxes.reduce((s, [a, b, c, d, w]) => s + w * (1 - smooth(0, 1.2, Math.hypot(Math.max(a - p.x, 0, p.x - b), Math.max(c - p.z, 0, p.z - d)))), 0));

  /** `o`: camera, onBoard, paused, park, ceiling, lamps (are they on), and of the truck: tyre (radius), free (speed of its wheels), travel, cells. */
  function update(s, dt, o) {
    if (!n) return; const t = ctx.currentTime, set = (p, v, k = 0.03) => p.setTargetAtTime(v, t, k), eye = o.camera.position, park = o.park; right.set(1, 0, 0).applyQuaternion(o.camera.quaternion); tmp.fromArray(s.pos).sub(eye); const dist = tmp.length(), run = !o.paused;
    quiet += ((run ? 1 : 0.35) - quiet) * (1 - Math.exp(-dt * 5)); set(n.master.gain, volume * 1.5, 0.05); set(n.works.gain, engine, 0.05); set(n.world.gain, around * 1.3 * quiet, 0.05);
    set(n.truck.gain, run ? (o.onBoard ? 1.5 : Math.min(1.1 / Math.max(dist, 0.45), 1.7)) : 0, 0.05); set(n.pan.pan, o.onBoard ? 0 : clamp(tmp.dot(right) / Math.max(dist, 0.3) * 0.8, -0.8, 0.8), 0.06); set(n.air.frequency, o.onBoard ? 9000 : 15000 / (1 + dist * 0.25), 0.1);

    // ---- The park ----
    if (park && (lookAt -= dt) <= 0) {
      lookAt = 0.1; const at = o.onBoard ? tmp.fromArray(s.pos) : eye, [px, py, pz] = s.pos; let roofs = 0; for (let i = 0; i < 9; i++) { const a = i * 0.785, r = i < 8 ? 0.2 : 0; if (o.ceiling(px + Math.cos(a) * r, pz + Math.sin(a) * r, py) - py < 0.7) roofs++; } caved = (roofs / 9) ** 2;
      const out = 1 - 0.7 * caved, F = n.far, water = field(park.sounds.falls, at, 0.5), brook = field(park.sounds.streams, at, 0.3), lake = field(park.sounds.pools, at, 0.4), fire = field(park.sounds.fires, at, 0.22), zones = park.world.sounds, green = inside(zones.green, at), open = inside(zones.open, at), sea = zones.sea;
      for (const [k, v, g] of [['roar', water, 1.5 * out ** 0.4], ['splash', water, 1.15 * out], ['brook', brook, 0.42], ['lap', lake, 0.13 * out], ['fire', fire, 0.75]]) { set(F[k].g, Math.min(v.gain, 1.3) * g, 0.15); set(F[k].p, clamp(v.pan, -1, 1) * 0.85, 0.15); set(F[k].f, clamp(16000 / (1 + v.near * 0.9), 1200, 14000) * (1 - 0.6 * caved), 0.15); }
      set(F.leaves.g, 0.075 * green * out, 0.5); set(F.crickets.g, (park.outdoor ? 0.004 : 0.02) * green * out, 0.5); set(F.wind.g, 0.12 * open * out + 0.1 * caved, 0.5); set(F.sea.g, 0.42 * sea * out, 0.5); set(F.room.g, (park.outdoor ? 0 : 0.1) + 0.08 * caved, 0.5); set(n.cave.gain, 0.6 * caved, 0.2); set(n.hall.gain, (park.outdoor ? 0.015 : 0.12) * out, 0.2);
      const away = (gain) => ({ pan: Math.random() * 1.8 - 0.9, to: n.world, soft: 2500 + Math.random() * 6000, gain });
      if ((birdAt -= 0.1) < 0) { birdAt = 2.5 + Math.random() * 8; const a = away(0.05 + 0.13 * Math.random()); play('bird', a.gain * green * out, { ...a, soft: 0 }); }
      const bog = zones.bog ? Math.hypot(at.x - zones.bog[0], at.z - zones.bog[1]) : 99; if ((frogAt -= 0.1) < 0) { frogAt = 1.2 + Math.random() * 4; const a = away(0.32 * Math.random() + 0.08); play('frog', a.gain * (1 - smooth(0.8, 3, bog)), a); }
      if ((dripAt -= 0.1) < 0) { dripAt = 0.4 + Math.random() * 2.2; const a = away(0.06 + 0.2 * Math.random()); play('drip', a.gain * caved, { ...a, to: n.world, soft: 0 }); }
    }
    if (o.lamps !== was.lamps) { if (was.lamps !== null && run) play('relay', 0.16); was.lamps = o.lamps; }
    if (!run) { for (const l of [n.low, n.high, n.gears, n.servo, n.hum, n.scrub, n.drag, ...Object.values(n.beds)]) set(l.g, 0, 0.03); was.steer = s.steer; was.on.length = 0; return; }

    // ---- Motor, gears and steering ----
    // A tank has a motor for each side, which run against each other when it turns on the spot.
    const turns = o.tracks ? (Math.abs(s.wheel_l) > Math.abs(s.wheel_r) ? s.wheel_l : s.wheel_r) : s.wheel;
    const gear = s.gear || 1, rpm = Math.abs(turns) / (o.free * gear), pull = clamp((s.amps - 0.15) / 7), push = Math.min(Math.abs(s.throttle), 1), go = smooth(0, 0.03, rpm), high = smooth(0.14, 0.42, rpm), shifting = s.shift_t > 0 ? 0.4 : 1, drive = (0.16 + 0.5 * pull ** 0.7 + 0.22 * rpm) * go * shifting;
    // Brushes and cheap gears never run quite evenly.
    uneven += (Math.random() * 2 - 1 - uneven) * Math.min(1, dt * 14); const spin = rpm * (1 + 0.035 * uneven);
    set(n.low.r, clamp(spin * 400 / 60, 0.02, 4), 0.02); set(n.high.r, clamp(spin, 0.05, 2.4), 0.02); set(n.low.g, drive * (1 - high) * 1.1); set(n.high.g, drive * high * 0.62); set(n.motor.frequency, clamp(1500 + 3800 * rpm + 5200 * pull, 800, 13000), 0.04);
    set(n.gears.r, clamp(Math.abs(turns) / 50, 0.03, 3), 0.02); set(n.gears.g, smooth(0.3, 6, Math.abs(turns)) * (0.1 + 0.16 * pull + 0.0012 * Math.abs(turns)));
    set(n.hum.g, push > 0.02 ? 0.012 * pull + 0.05 * pull * (1 - smooth(0.01, 0.12, rpm)) : 0); // a motor that is held still sings with its controller
    const turned = o.tracks ? 0 : Math.abs(s.steer - was.steer) / Math.max(dt, 0.004); was.steer = s.steer; set(n.servo.r, 0.7 + 0.12 * Math.min(turned, 6), 0.02); set(n.servo.g, smooth(0.05, 1.2, turned) * 0.1, 0.02);
    const way = Math.abs(turns) > 0.4 ? Math.sign(turns) : 0; if (way && way !== was.turn) { if (was.turn && t - was.lashAt > 0.6) { play('lash', (0.12 + 0.1 * pull) * engine); was.lashAt = t; } was.turn = way; }
    if (push < 0.02 && was.throttle >= 0.02 && Math.abs(turns) > 3 && t - was.lashAt > 0.6) { play('lash', Math.min(0.05 + Math.abs(turns) * 0.004, 0.2) * engine); was.lashAt = t; } was.throttle = push;
    if (gear !== was.gear) { if (was.gear) play('shift', 0.36, { rate: gear > was.gear ? 1.12 : 0.92 }); was.gear = gear; }

    // ---- Tyres ----
    const [qx, qy, qz, qw] = s.quat, fx = -2 * (qx * qz + qw * qy), fy = -2 * (qy * qz - qw * qx), fz = -(1 - 2 * (qx * qx + qy * qy)), along = s.vel[0] * fx + s.vel[1] * fy + s.vel[2] * fz, slip = o.tracks ? (Math.abs(s.wheel_l * o.tyre - along + s.omega[1] * 0.05) + Math.abs(s.wheel_r * o.tyre - along - s.omega[1] * 0.05)) / 2 : Math.abs(turns * o.tyre - along), speed = Math.hypot(...s.vel), rolled = Math.abs(along), wheels = park?.life.wheels, beds = {}; let hard = 0, touching = 0, puffs = 7;
    const fresh = s.rescues !== was.rescues; if (fresh) { if (s.rescues > was.rescues) play('lifted', 0.28); was.rescues = s.rescues; was.on.length = 0; }
    wheels?.forEach((w, i) => {
      const y = w.c.y, falling = was.y[i] === undefined || fresh ? 0 : (was.y[i] - y) / Math.max(dt, 0.004); was.y[i] = y; const k = w.under === 0 && park.thin(w.c.x, w.c.z, s.pos[1]) ? WOOD : w.under ?? 0, S = SURFACES[k], side = i % 2 ? -0.15 : 0.15;
      if (!w.on) { was.fall[i] = Math.max(was.fall[i] * Math.exp(-dt * 8), falling); was.on[i] = false; return; }
      // Comes down after it hung in the air.
      if (was.on[i] === false) { const v = Math.max(was.fall[i], falling); was.fall[i] = 0; if (v > 0.1) { const g = clamp((v - 0.05) * 0.75, 0, 0.9); play('thud', g * (k === 1 || k === 2 || k === 6 ? 0.7 : 1), { pan: side, soft: k === 1 || k === 2 || k === 6 ? 500 : 0 }); if (S.bits) play(S.bits, g * (k === 4 ? 1 : 0.6), { pan: side }); if (v > 0.5) play('shock', g * 0.5); } } was.on[i] = true;
      touching++; beds[S.bed] = (beds[S.bed] ?? 0) + S.bedGain / 4; if (k === 0 || k === 5 || k === WOOD) hard++;
      if (!S.bits) return; was.spill[i] += (rolled * S.roll + slip * S.slip) * dt; while (was.spill[i] > 1) { was.spill[i] -= 0.6 + Math.random() * 0.8; if (puffs-- > 0) play(S.bits, S.loud * (0.15 + 0.85 * Math.random() ** 2) * clamp(0.3 + rolled * 0.8 + slip * 0.5, 0, 1.3), { pan: side, rate: 0.9 + 0.25 * Math.min(speed, 1) }); else { was.spill[i] = 0; break; } }
    });
    const pace = rolled + slip * 0.55; for (const k of BEDS) { set(n.beds[k].g, (beds[k] ?? 0) * Math.min(pace ** 0.8, 1.5), 0.04); set(n.beds[k].r, k === 'road' ? clamp(rolled, 0.12, 2.5) : 0.6 + 0.35 * Math.min(pace, 2), 0.05); }
    set(n.scrub.g, hard / 4 * smooth(0.12, 0.9, slip) * 0.34, 0.03); set(n.scrub.r, 0.75 + 0.3 * Math.min(slip, 1.6), 0.05);

    // ---- Knocks and scrapes ----
    const ground = s.ground_kind, dull = ground === 1 || ground === 2 || ground === 6 ? 700 : 2600, hit = s.scrape; if (hit > 0.1 && hit > was.scrape * 1.4 + 0.02 && t - was.hitAt > 0.14) { was.hitAt = t; const g = clamp(hit * 0.7, 0.04, 0.95), tipped = 1 - 2 * (qx * qx + qz * qz) < 0.55; play(tipped || Math.random() < 0.8 ? 'shell' : 'metal', g * (tipped ? 1 : 0.6), { soft: dull }); if (hit > 0.5) play('thud', g * 0.6); }
    was.scrape = hit; set(n.drag.g, smooth(0.03, 0.5, hit) * (dull < 1000 ? 0.06 : 0.17), 0.02); set(n.drag.r, 0.7 + 0.4 * Math.min(hit, 1.4), 0.04);
    for (const k of ['front', 'rear']) { const y = Math.abs(s[`${k}_y`]), v = Math.abs(s[`${k}_vy`]); if (y > o.travel * 0.98 && was[k] <= o.travel * 0.98 && v > 0.05 && t - was.bumpAt > 0.08) { play('shock', clamp(v * 0.7, 0.05, 0.5)); was.bumpAt = t; } was[k] = y; }
    if (s.bump > 0.06 && t - was.metAt > 0.12) { was.metAt = t; const g = clamp(s.bump * 0.6, 0.05, 0.9); play('shell', g, { soft: 3200 }); if (s.bump > 0.6) play('thud', g * 0.5); } s.bump = 0;
    // The controller complains when the battery runs low.
    if (s.volts < 3.45 * o.cells && s.volts > 1) { if (t > beepAt) { beepAt = t + 9; for (const i of [0, 1, 2]) tone(2350, i * 0.17, 0.12, 0.05, n.truck, 'triangle'); } }
  }
  // The trucks of the others: a motor, its gears and the ground under it, each from where it is.
  const voices = new Map(), silent = (v) => { for (const l of [v.motor, v.gears, v.bed]) l.s.stop(); v.air.disconnect(); };
  /** `list`: who drives near you: id, pos, share of full motor speed, speed of the wheels, how fast it goes, and the kind of ground. */
  function others(list, camera, paused) {
    if (!n) return; const t = ctx.currentTime, eye = camera.position, seen = new Set(), set = (p, v) => p.setTargetAtTime(v, t, 0.05); right.set(1, 0, 0).applyQuaternion(camera.quaternion);
    for (const o of list) {
      tmp.fromArray(o.pos).sub(eye); const d = tmp.length(); if (d > 9) continue; seen.add(o.id); const bed = SURFACES[o.kind]?.bed ?? 'rock'; let v = voices.get(o.id);
      if (!v) {
        const air = ctx.createGain(), low = ctx.createBiquadFilter(), pan = ctx.createStereoPanner(); air.gain.value = 0; low.type = 'lowpass'; air.connect(low); low.connect(pan); pan.connect(n.master); pan.connect(n.cave);
        const loop = (name) => { const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = bank.loops[name]; s.loop = true; g.gain.value = 0; s.connect(g); g.connect(air); s.start(0, Math.random() * s.buffer.duration); return { s, g: g.gain, r: s.playbackRate }; };
        v = { air, low, pan, motor: loop('motorHigh'), gears: loop('gears'), bed: loop(bed), kind: bed, loop }; voices.set(o.id, v);
      }
      if (v.kind !== bed) { v.bed.s.stop(); v.bed = v.loop(bed); v.kind = bed; }
      set(v.air.gain, (paused ? 0.35 : 0.9) * Math.min(1 / Math.max(d, 0.4), 1.6) / (1 + (d / 5) ** 3)); set(v.low.frequency, 13000 / (1 + d * 0.5)); set(v.pan.pan, clamp(tmp.dot(right) / Math.max(d, 0.3) * 0.85, -0.85, 0.85));
      set(v.motor.r, clamp(o.motor, 0.05, 2.4)); set(v.motor.g, engine * 0.13 * smooth(0, 0.08, o.motor) * (0.5 + 0.5 * o.motor)); set(v.gears.r, clamp(o.wheel / 50, 0.03, 3)); set(v.gears.g, engine * smooth(0.3, 6, o.wheel) * 0.05);
      set(v.bed.g, (SURFACES[o.kind]?.bedGain ?? 0.2) * Math.min(o.speed ** 0.8, 1.5)); set(v.bed.r, 0.6 + 0.35 * Math.min(o.speed, 2));
    }
    for (const [id, v] of voices) if (!seen.has(id)) { silent(v); voices.delete(id); }
  }
  return {
    start, update, ready, others,
    /** Two short notes when someone comes, the other way round when they go. */
    greet(come) { tone(come ? 880 : 1175, 0, 0.12, 0.05 * volume); tone(come ? 1175 : 880, 0.11, 0.2, 0.05 * volume); },
    /** The speed controller says it is ready, the first time you drive. */
    arm() { if (!beeped && n) { beeped = true; tone(1480, 0.15, 0.12, 0.07, n.truck, 'triangle'); tone(1980, 0.34, 0.2, 0.07, n.truck, 'triangle'); } },
    drown() { play('drowned', 0.8); },
    click() { play('tick', 0.12 * volume / 0.6, { to: n?.ui }); },
    set volume(v) { volume = v; if (n && !v) n.master.gain.setTargetAtTime(0, ctx.currentTime, 0.02); }, set around(v) { around = v; }, set engine(v) { engine = v; },
    sleep(on) { if (ctx) on ? ctx.suspend() : ctx.resume(); },
    /** For tests: the last node before the speakers. */
    get out() { return n?.limit; },
  };
}
