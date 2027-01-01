// The letters that the pictures of the vehicles use, as outlines, read from the font file (WOFF 2). Barlow Semi Condensed, semi-bold,
// SIL Open Font License 1.1, The Barlow Project Authors.
import { readFileSync } from 'node:fs';
import { brotliDecompressSync } from 'node:zlib';
const TEXT = 'SWAMP KING M/T LGRP ROCK GRIP SOFT KLT TRAIL RANGER A/T ALL TERRAIN DUNE SAND ONLY ICE STUD WINTER STREET R-LINE 550mAh 95C  7.4V TRAIL 24';
const KNOWN = ['cmap', 'head', 'hhea', 'hmtx', 'maxp', 'name', 'OS/2', 'post', 'cvt ', 'fpgm', 'glyf', 'loca', 'prep', 'CFF ', 'VORG', 'EBDT', 'EBLC', 'gasp', 'hdmx', 'kern', 'LTSH', 'PCLT', 'VDMX', 'vhea', 'vmtx', 'BASE', 'GDEF', 'GPOS', 'GSUB'];
function tables(file) {
  const b = readFileSync(file), n = b.readUInt16BE(12), list = []; let at = 48;
  const varint = () => { let v = 0, c; do { c = b[at++]; v = v * 128 + (c & 127); } while (c & 128); return v; };
  for (let i = 0; i < n; i++) { const f = b[at++]; let tag = KNOWN[f & 63]; if ((f & 63) === 63) { tag = b.toString('latin1', at, at + 4); at += 4; } const way = f >> 6, size = varint(), packed = (tag === 'glyf' || tag === 'loca') ? way === 0 : way !== 0; list.push([tag, packed ? varint() : size, packed]); }
  const all = brotliDecompressSync(b.subarray(at, at + b.readUInt32BE(20))), out = {}; let o = 0; for (const [tag, size, packed] of list) { out[tag] = all.subarray(o, o + size); out[`${tag}!`] = packed; o += size; } return out;
}
/** All simple glyphs of the packed `glyf` table: lists of points [x, y, on the line]. */
function outlines(g) {
  const count = g.readUInt16BE(4), sizes = [0, 1, 2, 3, 4, 5, 6].map((i) => g.readUInt32BE(8 + i * 4)), part = []; let at = 36; for (const s of sizes) { part.push(g.subarray(at, at + s)); at += s; }
  const [contours, points, flags, coords, made] = part, out = []; let p = 0, f = 0, c = 0, q = 0; const short = () => { const v = coords[c++]; if (v === 253) { c += 2; return coords.readUInt16BE(c - 2); } if (v === 255) return coords[c++] + 253; if (v === 254) return coords[c++] + 506; return v; };
  const count255 = () => { const v = points[p++]; if (v === 253) { p += 2; return points.readUInt16BE(p - 2); } if (v === 255) return points[p++] + 253; if (v === 254) return points[p++] + 506; return v; };
  for (let i = 0; i < count; i++) {
    const n = contours.readInt16BE(i * 2); if (n < 0) { let v, told = false; const from = []; do { v = made.readUInt16BE(q); from.push([made.readUInt16BE(q + 2), v & 1 ? made.readInt16BE(q + 4) : made.readInt8(q + 4), v & 1 ? made.readInt16BE(q + 6) : made.readInt8(q + 5), !(v & 200) && !!(v & 2)]); q += 4 + (v & 1 ? 4 : 2) + (v & 8 ? 2 : v & 64 ? 4 : v & 128 ? 8 : 0); told ||= !!(v & 256); } while (v & 32); if (told) short(); out.push({ from }); continue; } // Made of others, moved.
    const glyph = []; let x = 0, y = 0; const ends = []; for (let k = 0; k < n; k++) ends.push(count255());
    for (const m of ends) { const line = []; for (let k = 0; k < m; k++) {
      const v = flags[f++], on = !(v & 128), t = v & 127, sign = (bit, d) => (bit & 1 ? d : -d); let dx = 0, dy = 0;
      if (t < 10) dy = sign(t, ((t & 14) << 7) + coords[c++]); else if (t < 20) dx = sign(t, (((t - 10) & 14) << 7) + coords[c++]);
      else if (t < 84) { const q = t - 20, d = coords[c++]; dx = sign(t, 1 + (q & 48) + (d >> 4)); dy = sign(t >> 1, 1 + ((q & 12) << 2) + (d & 15)); }
      else if (t < 120) { const q = t - 84; dx = sign(t, 1 + (Math.floor(q / 12) << 8) + coords[c]); dy = sign(t >> 1, 1 + (((q % 12) >> 2) << 8) + coords[c + 1]); c += 2; }
      else if (t < 124) { const d = coords[c + 1]; dx = sign(t, (coords[c] << 4) + (d >> 4)); dy = sign(t >> 1, ((d & 15) << 8) + coords[c + 2]); c += 3; }
      else { dx = sign(t, (coords[c] << 8) + coords[c + 1]); dy = sign(t >> 1, (coords[c + 2] << 8) + coords[c + 3]); c += 4; }
      x += dx; y += dy; line.push([x, y, on]);
    } glyph.push(line); } if (n) short(); out.push(glyph);
  } return out;
}
function glyphOf(cmap, code) {
  for (let i = 0; i < cmap.readUInt16BE(2); i++) { const o = cmap.readUInt32BE(8 + i * 8); if (cmap.readUInt16BE(o) !== 4) continue; const n = cmap.readUInt16BE(o + 6) / 2; for (let k = 0; k < n; k++) { const end = cmap.readUInt16BE(o + 14 + k * 2); if (code > end) continue; const start = cmap.readUInt16BE(o + 16 + n * 2 + k * 2); if (code < start) return 0; const delta = cmap.readInt16BE(o + 16 + n * 4 + k * 2), at = o + 16 + n * 6 + k * 2, off = cmap.readUInt16BE(at); return off ? (cmap.readUInt16BE(at + off + (code - start) * 2) + delta) & 65535 : (code + delta) & 65535; } } throw new Error('no table of letters');
}
/** Pairs that stand closer or wider, from the `kern` feature. */
function kerning(gpos, a, b) {
  const u = (o) => gpos.readUInt16BE(o), covered = (o, g) => { if (u(o) === 1) { for (let i = 0; i < u(o + 2); i++) if (u(o + 4 + i * 2) === g) return i; } else for (let i = 0; i < u(o + 2); i++) { const r = o + 4 + i * 6; if (g >= u(r) && g <= u(r + 2)) return u(r + 4) + g - u(r); } return -1; };
  const kind = (o, g) => { if (u(o) === 1) { const i = g - u(o + 2); return i >= 0 && i < u(o + 4) ? u(o + 6 + i * 2) : 0; } for (let i = 0; i < u(o + 2); i++) { const r = o + 4 + i * 6; if (g >= u(r) && g <= u(r + 2)) return u(r + 4); } return 0; };
  const features = u(6), lookups = u(8), wanted = new Set(); for (let i = 0; i < u(features); i++) { const r = features + 2 + i * 6; if (gpos.toString('latin1', r, r + 4) === 'kern') { const f = features + u(r + 4); for (let k = 0; k < u(f + 2); k++) wanted.add(u(f + 4 + k * 2)); } }
  let sum = 0; for (const l of [...wanted].sort((x, y) => x - y)) { const o = lookups + u(lookups + 2 + l * 2); for (let i = 0; i < u(o + 4); i++) {
    let s = o + u(o + 6 + i * 2), type = u(o); if (type === 9) { type = u(s + 2); s += gpos.readUInt32BE(s + 4); } if (type !== 2) continue; const first = covered(s + u(s + 2), a); if (first < 0) continue; const f1 = u(s + 4), f2 = u(s + 6), bits = (v) => v.toString(2).replace(/0/g, '').length * 2, n1 = bits(f1), wide = f1 & 4 ? bits(f1 & 3) : -1;
    if (u(s) === 1) { const set = s + u(s + 10 + first * 2), step = 2 + n1 + bits(f2); let hit = false; for (let k = 0; k < u(set); k++) { const r = set + 2 + k * step; if (u(r) === b) { if (wide >= 0) sum += gpos.readInt16BE(r + 2 + wide); hit = true; break; } } if (hit) break; }
    else { const r = s + 16 + (kind(s + u(s + 8), a) * u(s + 14) + kind(s + u(s + 10), b)) * (n1 + bits(f2)); if (wide >= 0) sum += gpos.readInt16BE(r + wide); break; }
  } } return sum;
}
/** units to the em, letters, pairs; then for each letter its code, width and outline: every point as x * 2 + (1 on the line), y. */
export function letters() {
  const t = tables(new URL('../../../node_modules/@fontsource/barlow-semi-condensed/files/barlow-semi-condensed-latin-600-normal.woff2', import.meta.url)), shapes = outlines(t.glyf), many = t.hhea.readUInt16BE(34), codes = [...new Set(TEXT)].sort().map((c) => c.charCodeAt(0)), pairs = [], o = [];
  if (t['hmtx!']) throw new Error('packed widths are not read');
  const ids = Object.fromEntries(codes.map((c) => [c, glyphOf(t.cmap, c)])), seen = new Set(); for (const word of ['R-LINE', '550mAh', '95C  7.4V', 'TRAIL 24']) for (let i = 0; i + 1 < word.length; i++) { const p = word.slice(i, i + 2); if (seen.has(p)) continue; seen.add(p); const [a, b] = [p.charCodeAt(0), p.charCodeAt(1)], k = kerning(t.GPOS, ids[a], ids[b]); if (k) pairs.push([a, b, k]); }
  o.push(t.head.readUInt16BE(18), codes.length, pairs.length); for (const p of pairs) o.push(...p);
  const whole = (id) => { const g = shapes[id]; if (!g.from) return g; if (g.from.some((q) => !q[3])) return null; return g.from.flatMap(([i, dx, dy]) => whole(i).map((l) => l.map(([x, y, on]) => [x + dx, y + dy, on]))); };
  for (const c of codes) { const g = whole(ids[c]); if (!g) throw new Error(`${String.fromCharCode(c)} (${ids[c]} of ${shapes.length}) is made of others`); o.push(c, t.hmtx.readUInt16BE(Math.min(ids[c], many - 1) * 4), g.length); for (const l of g) { o.push(l.length); for (const [x, y, on] of l) o.push(x * 2 + (on ? 1 : 0), y); } }
  return Buffer.from(Int16Array.from(o).buffer);
}
if (process.argv[2] === 'show') { const l = new Int16Array(letters().buffer.slice(0)); console.log(l.length, [...l.slice(0, 60)].join(' ')); }
