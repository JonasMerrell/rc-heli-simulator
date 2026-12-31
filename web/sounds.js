// Every sound of the crawler park, worked out from scratch when the page opens: no recordings.
// Loops repeat without a seam: what rings on past the end comes back in at the start.
export const SR = 44100;
const TAU = Math.PI * 2;
let seed = 1;
const rnd = (a = 1, b) => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; const v = ((t ^ (t >>> 14)) >>> 0) / 4294967296; return b === undefined ? v * a : a + (b - a) * v; };
/** Even over octaves, as pitches are heard. */
const pitch = (a, b) => a * (b / a) ** rnd();
const blank = (s) => new Float32Array(Math.round(s * SR)), hiss = (s) => blank(s).map(() => rnd(-1, 1));

/** Filters in place: 'lp', 'hp' or 'bp'. A loop runs through twice, so that its end leads into its start. */
function filt(x, type, f, q = 0.7, loop = false) {
  const w = TAU * Math.min(f, SR * 0.45) / SR, c = Math.cos(w), al = Math.sin(w) / 2 / q, n = 1 + al, b = type === 'lp' ? [(1 - c) / 2, 1 - c, (1 - c) / 2] : type === 'hp' ? [(1 + c) / 2, -1 - c, (1 + c) / 2] : [al, 0, -al];
  const b0 = b[0] / n, b1 = b[1] / n, b2 = b[2] / n, a1 = -2 * c / n, a2 = (1 - al) / n; let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  for (let pass = loop ? 0 : 1; pass < 2; pass++) for (let i = 0; i < x.length; i++) { const v = x[i], y = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = v; y2 = y1; y1 = y; if (pass) x[i] = y; }
  return x;
}
const mix = (...p) => { const o = new Float32Array(Math.max(...p.map(([x]) => x.length))); for (const [x, g] of p) for (let i = 0; i < x.length; i++) o[i] += x[i] * g; return o; };
/** Puts a short sound into a loop, around the end if need be. */
const drop = (to, x, at, g) => { for (let i = 0, k = Math.floor(at) % to.length; i < x.length; i++) { to[k] += x[i] * g; if (++k === to.length) k = 0; } };
const level = (x, rms) => { let s = 0, m = 0; for (const v of x) m += v; m /= x.length; for (const v of x) s += (v - m) ** 2; const g = rms / Math.sqrt(s / x.length || 1); return x.map((v) => (v - m) * g); };
const peak = (x, top) => { let m = 1e-9; for (const v of x) m = Math.max(m, Math.abs(v)); const n = Math.min(x.length >> 1, 200); return x.map((v, i) => v / m * top * Math.min(1, (x.length - i) / n)); };
/** Swells slowly, by a whole number of waves per loop. */
const swell = (x, deep, waves) => { const w = waves.map((k) => [k, rnd(TAU)]), n = x.length; return x.map((v, i) => v * (1 + deep * w.reduce((s, [k, p]) => s + Math.sin(TAU * k * i / n + p), 0) / w.length)); };

/** Something hard that is struck: it rings at its own pitches [Hz, loudness, seconds], after a click of `snap` seconds. */
function struck(s, modes, snap = 0.0015, click = 0.6, bright = 6000) {
  const o = blank(s), n = Math.round(snap * SR * 4), tick = filt(hiss(snap * 4), 'lp', bright); for (let i = 0; i < n && i < o.length; i++) o[i] += tick[i] * click * Math.exp(-i / snap / SR);
  for (const [f, g, d] of modes) { const p = rnd(TAU), w = TAU * f / SR; for (let i = 0, m = Math.min(o.length, d * SR * 7); i < m; i++) o[i] += g * Math.sin(w * i + p) * Math.exp(-i / d / SR) * Math.min(1, i / 12); }
  return o;
}
const pebble = (lo = 1700, hi = 5200) => { const f = pitch(lo, hi); return struck(0.05, [[f, 1, rnd(0.002, 0.006)], [f * rnd(1.4, 1.8), 0.6, rnd(0.0015, 0.004)], [f * rnd(2.2, 2.9), 0.35, 0.002]], 0.0007, 0.8, 9000); };
/** A bubble: its pitch climbs as it closes. */
function bubble(f, d, up = 0.35) { const n = Math.round(d * 6 * SR), o = new Float32Array(n); let p = 0; for (let i = 0; i < n; i++) { const t = i / SR; p += TAU * f * (1 + up * t / d) / SR; o[i] = Math.sin(p) * Math.exp(-t / d) * Math.min(1, i / 30); } return o; }
const many = (s, count, make, loud = 2) => { const o = blank(s); for (let i = 0; i < count; i++) drop(o, make(), rnd(o.length), rnd() ** loud + 0.05); return o; };
/** A puff of noise that swells and dies away. */
const puff = (s, f, q, attack = 0.2) => { const x = filt(hiss(s), 'bp', f, q), n = x.length; return x.map((v, i) => { const t = i / n; return v * Math.min(1, t / attack) * (1 - t) ** 2; }); };

// ---- The truck ----------------------------------------------------------------------------------------------------
/** A brushed motor with three poles at `rev` turns a second: six sparks a turn, its pinion, and a rotor that is not quite true. */
function motor(rev, s) {
  const o = blank(s), n = o.length, turns = Math.round(rev * s), pole = [1, 0.8, 1.12, 0.9, 1.05, 0.72], uneven = Array.from({ length: turns }, () => rnd(0.8, 1.2)), grit = filt(hiss(s), 'hp', 1800, 0.7, true);
  for (let i = 0; i < n; i++) { const p = i * turns / n, r = Math.floor(p), a = TAU * (p - r), k = (p - r) * 6, j = Math.floor(k), spark = Math.exp(-(k - j) * 5), g = pole[j] * uneven[r]; o[i] = 0.45 * Math.sin(a) + (spark - 0.2) * g + 0.28 * Math.sin(11 * a + 0.5 * Math.sin(a)) * (1 + 0.35 * Math.sin(a)) + 0.16 * Math.sin(22 * a) + 0.8 * grit[i] * (0.25 + spark); }
  return o;
}
/** Gears that mesh `teeth` times a turn, each tooth a little different. */
function gears(rev, teeth, s, rough = 0.5) {
  const o = blank(s), n = o.length, all = Math.round(rev * s) * teeth, each = Array.from({ length: teeth }, () => rnd(0.55, 1.3)), late = Array.from({ length: all }, () => rnd(0.7, 1.3)), dry = filt(hiss(s), 'bp', 2300, 0.6, true);
  for (let i = 0; i < n; i++) { const p = i * all / n, k = Math.floor(p), f = p - k, g = each[k % teeth] * late[k]; o[i] = g * (Math.sin(TAU * f) * 0.6 + 0.3 * Math.sin(TAU * 2 * f) + 0.2 * Math.sin(TAU * 3 * f)) + rough * dry[i] * g * Math.exp(-f * 4) * 2.4; }
  return o;
}
/** Tread blocks that slap down, 94 a metre, at 1 m/s. */
function tread(s) { const o = filt(filt(hiss(s), 'lp', 1500, 0.6, true), 'hp', 120, 0.6, true).map((v) => v * 0.7), m = Math.round(94 * s); for (let i = 0; i < m; i++) drop(o, peak(filt(hiss(0.012).map((v, k) => v * Math.exp(-k / 110)), 'lp', pitch(500, 1100)), 1), i * o.length / m + rnd(-40, 40) + o.length, rnd(0.5, 1)); return o; }
/** Rubber that slips: it grabs and lets go, many times a second. */
function scrub(s) { const x = filt(hiss(s), 'bp', 780, 2.2, true), y = filt(hiss(s), 'bp', 1900, 1.2, true), n = x.length, k = Math.round(61 * s), g = Array.from({ length: k }, () => rnd(0.4, 1.4)); return x.map((v, i) => { const p = i * k / n, j = Math.floor(p); return (v * 1.8 + y[i] * 0.6) * g[j] * (0.35 + Math.exp(-(p - j) * 3)); }); }
/** Hard plastic that is dragged over stone. */
function drag(s) { const k = Math.round(130 * s), x = blank(s); for (let i = 0; i < k; i++) drop(x, struck(0.05, [[pitch(500, 900), 0.8, 0.006], [pitch(1300, 2600), 0.7, 0.004], [pitch(3000, 5200), 0.4, 0.002]], 0.001, 1, 7000), rnd(x.length), rnd() ** 1.5); return mix([level(x, 0.1), 1], [level(filt(hiss(s), 'bp', 2600, 0.7, true), 0.1), 0.5]); }

const LOOPS = {
  motorLow: () => motor(60, 4), motorHigh: () => motor(400, 3), gears: () => gears(8, 31, 4), servo: () => mix([gears(26, 12, 2, 0.8), 1], [filt(gears(150, 9, 2, 0.2), 'hp', 900, 0.7, true), 0.5]),
  hum: () => blank(1).map((_, i) => Math.sin(TAU * 1000 * i / SR) + 0.35 * Math.sin(TAU * 2000 * i / SR) + 0.25 * Math.sin(TAU * 100 * i / SR)),
  road: () => tread(4), // Rubber on rock: a soft rumble, with a little grit under it. No ringing.
  rock: () => mix([level(swell(filt(filt(hiss(5), 'lp', 420, 0.6, true), 'hp', 90, 0.6, true), 0.5, [7, 12, 19, 31]), 0.1), 1], [level(swell(filt(hiss(5), 'bp', 1300, 0.5, true), 0.6, [9, 17, 26]), 0.1), 0.22]),
  snow: () => mix([level(swell(filt(hiss(5), 'bp', 1500, 0.6, true), 0.6, [11, 23, 37, 53]), 0.1), 0.7], [level(filt(hiss(5), 'bp', 420, 0.7, true), 0.1), 0.7]), ice: () => swell(filt(hiss(4), 'bp', 2400, 0.6, true), 0.4, [5, 11, 19]),
  sand: () => swell(mix([filt(hiss(4), 'bp', 2700, 0.5, true), 1], [filt(hiss(4), 'bp', 600, 0.6, true), 0.6]), 0.4, [7, 11, 19, 31]),
  gravel: () => mix([level(many(4, 1500, () => pebble(800, 2600), 3), 0.1), 0.8], [level(filt(hiss(4), 'bp', 1100, 0.5, true), 0.1), 0.7]),
  mud: () => mix([level(many(4, 150, () => bubble(pitch(140, 620), rnd(0.008, 0.025), -0.3)), 0.1), 0.8], [level(swell(filt(hiss(4), 'bp', 520, 0.8, true), 0.7, [13, 17, 29, 41]), 0.1), 0.8]),
  water: () => mix([level(many(4, 260, () => bubble(pitch(350, 2400), rnd(0.004, 0.018))), 0.1), 0.8], [level(swell(filt(hiss(4), 'bp', 1500, 0.5, true), 0.6, [5, 9, 14, 23]), 0.1), 0.7]),
  wood: () => { const x = filt(hiss(4), 'lp', 900, 0.7, true); return mix([level(x, 0.1), 0.5], [level(mix([filt(x.slice(), 'bp', 210, 5, true), 1], [filt(x.slice(), 'bp', 430, 6, true), 0.8]), 0.1), 1]); },
  scrub: () => scrub(3), drag: () => drag(3),
  // The park.
  roar: () => swell(mix([level(filt(hiss(7), 'lp', 420, 0.5, true), 0.1), 1], [level(filt(hiss(7), 'bp', 1100, 0.4, true), 0.1), 0.75]), 0.12, [5, 8, 13, 21]),
  splash: () => mix([level(many(6, 2600, () => bubble(pitch(500, 4200), rnd(0.002, 0.012)), 3), 0.1), 0.9], [level(swell(filt(hiss(6), 'hp', 2400, 0.5, true), 0.3, [7, 19, 33]), 0.1), 0.55]),
  brook: () => mix([level(many(8, 620, () => bubble(pitch(330, 1900), rnd(0.006, 0.03)), 2.5), 0.1), 1], [level(filt(hiss(8), 'bp', 850, 0.5, true), 0.1), 0.35]),
  lap: () => mix([level(many(9, 34, () => bubble(pitch(190, 620), rnd(0.02, 0.05), 0.2)), 0.1), 0.6], [level(many(9, 14, () => puff(rnd(0.5, 1.1), pitch(350, 800), 0.8, 0.4)), 0.1), 0.8]),
  leaves: () => swell(filt(filt(hiss(9), 'bp', 3400, 0.5, true), 'hp', 900, 0.7, true), 0.75, [2, 3, 5]),
  wind: () => swell(filt(hiss(9), 'bp', 330, 1.1, true), 0.6, [1, 2, 5]),
  // Waves that roll in and draw back over the stones.
  sea: () => mix([level(swell(filt(hiss(16), 'lp', 520, 0.5, true), 0.95, [2, 3]), 0.1), 1], [level(swell(filt(hiss(16), 'bp', 2100, 0.4, true), 1.1, [2, 3, 5]), 0.1), 0.5]),
  crickets: () => { const o = blank(8); for (const [f, every, n] of [[4150, 0.8, 5], [4620, 1.143, 4], [3900, 1.6, 7]]) for (let t = rnd(every); t < 8; t += every) for (let k = 0; k < n; k++) { const len = Math.round(0.016 * SR), c = new Float32Array(len).map((_, i) => Math.sin(TAU * f * i / SR) * Math.sin(Math.PI * i / len) ** 2); drop(o, c, (t + k * 0.031) * SR, 0.4 + 0.12 * k); } return o; },
  room: () => { const x = level(filt(hiss(7), 'lp', 170, 0.6, true), 0.1); return x.map((v, i) => v + 0.03 * Math.sin(TAU * 100 * i / SR) + 0.012 * Math.sin(TAU * 300 * i / SR)); },
  fire: () => mix([level(swell(filt(hiss(6), 'lp', 260, 0.6, true), 0.5, [7, 11, 17]), 0.1), 0.7], [level(many(6, 95, () => struck(0.03, [[pitch(900, 3800), 0.6, 0.002]], 0.0012, 1, 7000), 3).map((v) => Math.tanh(v * 2.5)), 0.1), 0.6]),
};
const SHOTS = {
  // A tyre lug that lets go of rock and lands on the next bit.
  pat: [8, () => { const n = 2600, f = pitch(130, 260), x = filt(hiss(n / SR), 'lp', pitch(380, 800)); let p = 0; return x.map((v, i) => { p += TAU * f * (1 + 0.5 * Math.exp(-i / 300)) / SR; return (v * 1.6 + 0.5 * Math.sin(p)) * Math.exp(-i / 420) * Math.min(1, i / 60); }); }],
  // Snow that packs under a tyre: many tiny grains giving way.
  scrunch: [8, () => { const s = rnd(0.07, 0.14), x = filt(filt(hiss(s), 'bp', pitch(900, 1700), 0.8), 'lp', 4000), n = x.length; let g = 0; return x.map((v, i) => { if (i % 90 === 0) g = rnd() ** 2; return v * (0.25 + g) * Math.sin(Math.PI * i / n) ** 0.8; }); }],
  crunch: [10, () => { const o = blank(0.13), n = Math.floor(rnd(6, 16)); for (let i = 0; i < n; i++) { const x = pebble(700, 2400), at = Math.floor(rnd() ** 1.6 * 0.07 * SR); for (let k = 0; k < x.length && at + k < o.length; k++) o[at + k] += x[k] * rnd(0.98, 1) * (1 - at / SR / 0.09); } return o; }],
  grain: [6, () => puff(rnd(0.05, 0.1), pitch(1700, 3600), 0.6, 0.15)],
  squelch: [8, () => { const s = rnd(0.09, 0.2), n = Math.round(s * SR), x = hiss(s), f0 = pitch(260, 520), f1 = f0 * rnd(1.6, 2.8); let l = 0, b = 0; const o = x.map((v, i) => { const t = i / n, f = 2 * Math.sin(Math.PI * (f0 + (f1 - f0) * t * t) / SR); l += f * b; b += f * (v - l - 0.16 * b); return b * Math.sin(Math.PI * t ** 0.6) ** 2; }); return mix([peak(o, 1), 1], [bubble(pitch(170, 420), 0.02, 0.8), 0.6]); }],
  plip: [10, () => bubble(pitch(420, 2100), rnd(0.006, 0.02), 0.5)],
  slosh: [6, () => { const s = rnd(0.16, 0.34), o = mix([peak(puff(s, pitch(900, 2200), 0.5, 0.12), 1), 0.8]); for (let i = 0; i < 7; i++) { const b = bubble(pitch(400, 1800), rnd(0.005, 0.015)), at = Math.floor(rnd(0.02, s * 0.6) * SR); for (let k = 0; k < b.length && at + k < o.length; k++) o[at + k] += b[k] * rnd(0.29, 0.31); } return o; }],
  plank: [7, () => { const f = pitch(170, 290); return struck(0.3, [[f, 1, 0.035], [f * 2.3, 0.6, 0.022], [f * 3.9, 0.35, 0.012], [f * 6.1, 0.2, 0.007]], 0.002, 0.4, 2500); }],
  shell: [7, () => { const f = pitch(300, 460); return struck(0.25, [[f, 1, 0.022], [f * 2.05, 0.8, 0.017], [f * 3.4, 0.6, 0.011], [f * 5.7, 0.35, 0.007], [f * 9, 0.2, 0.004]], 0.0016, 0.9, 7000); }],
  metal: [5, () => { const f = pitch(700, 1100); return struck(0.2, [[f, 0.7, 0.012], [f * 1.83, 0.4, 0.009], [f * 2.9, 0.2, 0.006], [260, 1, 0.012]], 0.0015, 0.7, 4000); }],
  thud: [6, () => { const s = 0.22, f = rnd(95, 140), o = peak(filt(hiss(s).map((v, i) => v * Math.exp(-i / 700)), 'lp', 650), 0.55); let p = 0; return o.map((v, i) => { p += TAU * f * (1 + 1.1 * Math.exp(-i / 500)) / SR; return v + Math.sin(p) * Math.exp(-i / 1700); }); }],
  lash: [5, () => struck(0.08, [[pitch(700, 1000), 0.7, 0.006], [pitch(1900, 2700), 0.8, 0.004], [pitch(3600, 4600), 0.4, 0.003]], 0.0008, 0.7, 8000)],
  shock: [4, () => struck(0.12, [[pitch(230, 330), 1, 0.012], [pitch(900, 1300), 0.4, 0.006]], 0.0015, 0.5, 3500)],
  shift: [1, () => { const o = blank(0.2), z = gears(90, 11, 0.09, 0.8); for (let i = 0; i < z.length; i++) o[i] += z[i] * 0.22 * Math.sin(Math.PI * i / z.length); const c = struck(0.1, [[820, 0.8, 0.008], [2300, 0.7, 0.005], [410, 0.9, 0.012]]); for (let i = 0; i < c.length; i++) o[i + 3900] += c[i]; return o; }],
  tick: [1, () => struck(0.03, [[2600, 0.6, 0.002], [1400, 0.6, 0.003]], 0.0006, 0.6, 7000)],
  relay: [1, () => { const a = struck(0.09, [[3100, 0.6, 0.002], [1500, 0.8, 0.003]], 0.0006, 0.7, 9000); for (let i = 0, k = 1500; k < a.length; i++, k++) a[k] += a[i] * 0.45; return a; }],
  lifted: [1, () => { const s = 0.32, x = hiss(s), n = x.length; let l = 0, b = 0; return x.map((v, i) => { const t = i / n, f = 2 * Math.sin(Math.PI * (500 + 1500 * t) / SR); l += f * b; b += f * (v - l - 0.8 * b); return b * Math.sin(Math.PI * t) ** 2; }); }],
  drowned: [1, () => { const o = blank(1.5); for (let i = 0; i < 46; i++) { const t = rnd() ** 1.5 * 1.2, b = bubble(pitch(150, 700) * (1 - 0.3 * t), rnd(0.015, 0.045)), at = Math.floor(t * SR), g = rnd(0.3, 1); for (let k = 0; k < b.length && at + k < o.length; k++) o[at + k] += b[k] * g; } const f = filt(hiss(1.5), 'hp', 3000); return o.map((v, i) => v + f[i] * 0.5 * Math.exp(-(((i / SR - 0.12) / 0.12) ** 2))); }],
  drip: [6, () => { const f = pitch(900, 2300), o = blank(0.16), a = bubble(f, 0.011, 0.5), b = bubble(f * 1.35, 0.008, 0.6); for (let i = 0; i < a.length && i < o.length; i++) o[i] += a[i]; for (let i = 0; i < b.length && i + 2600 < o.length; i++) o[i + 2600] += b[i] * 0.35; return o; }],
  // Small songbirds: a few notes that glide, with breaks between them.
  bird: [9, () => { const n = Math.floor(rnd(2, 7)), base = pitch(2500, 4600), kind = rnd(), o = blank(0.2 + n * 0.17); let at = 0; for (let k = 0; k < n; k++) { const len = kind < 0.4 ? rnd(0.04, 0.07) : rnd(0.07, 0.14), m = Math.round(len * SR), f0 = base * (kind < 0.4 ? 1 : rnd(0.85, 1.2)), glide = kind < 0.4 ? -0.18 : rnd(-0.3, 0.3), wob = kind > 0.75 ? 0.05 : 0; let p = 0; for (let i = 0; i < m && at + i < o.length; i++) { const t = i / m; p += TAU * f0 * (1 + glide * t + wob * Math.sin(TAU * 38 * i / SR)) / SR; o[at + i] += (Math.sin(p) + 0.12 * Math.sin(2 * p)) * Math.sin(Math.PI * t) ** 1.3 * (0.7 + 0.3 * Math.sin(k + 1)); } at += m + Math.round((kind < 0.4 ? 0.05 : rnd(0.03, 0.09)) * SR); } return o; }],
  frog: [5, () => { const f = rnd(190, 330), n = Math.floor(rnd(8, 17)), o = blank(n * 0.028 + 0.1); for (let k = 0; k < n; k++) drop(o, struck(0.05, [[f * 2, 0.6, 0.008], [f * 4.1, 1, 0.006], [f * 6.3, 0.4, 0.004]], 0.001, 0.2, 2500), k * 0.028 * SR, Math.sin(Math.PI * (k + 1) / (n + 1))); return o; }],
};
const WIDE = ['sea', 'roar', 'splash', 'brook', 'lap', 'leaves', 'wind', 'crickets', 'room', 'fire'], shape = (chans) => { const b = new AudioBuffer({ length: chans[0].length, numberOfChannels: chans.length, sampleRate: SR }); chans.forEach((c, i) => b.copyToChannel(c, i)); return b; };

/** How a room answers: the first few walls one by one, then a tail that loses its brightness. */
function echo(s, dark, walls) {
  return shape([0, 1].map(() => { const o = blank(s), n = o.length; let y = 0; for (let i = 0; i < n; i++) { const t = i / n, k = 1 - (1 - dark) * (0.25 + 0.75 * t); y += (rnd(-1, 1) - y) * k; o[i] = y * Math.exp(-6.9 * t) * Math.min(1, i / (walls[0] * SR)); } for (const w of walls) o[Math.floor(w * rnd(0.9, 1.1) * SR)] += rnd(0.5, 1) * (rnd() < 0.5 ? -1 : 1); filt(o, 'hp', 140); let e = 0; for (const v of o) e += v * v; const g = 1 / Math.sqrt(e); return o.map((v) => v * g); }));
}

/** Makes them all, a few at a time so that the page keeps running. */
export async function makeSounds() {
  const loops = {}, shots = {}; let t = performance.now(); const rest = async () => { if (performance.now() - t > 12) { await new Promise((r) => setTimeout(r)); t = performance.now(); } };
  for (const [k, make] of Object.entries(LOOPS)) { seed = k.length * 7919 + k.charCodeAt(0); const x = level(make(), 0.1); if (WIDE.includes(k)) { const h = x.length * 0.41 | 0, y = new Float32Array(x.length); y.set(x.subarray(h)); y.set(x.subarray(0, h), x.length - h); loops[k] = shape([x, y]); } else loops[k] = shape([x]); await rest(); }
  for (const [k, [n, make]] of Object.entries(SHOTS)) { seed = k.length * 104729 + k.charCodeAt(0); shots[k] = []; for (let i = 0; i < n; i++) shots[k].push(shape([peak(make(), 0.7)])); await rest(); }
  return { loops, shots, hall: echo(1.3, 0.55, [0.011, 0.019, 0.027, 0.034, 0.047]), cave: echo(0.85, 0.4, [0.0015, 0.0027, 0.004, 0.0061, 0.009]) };
}
