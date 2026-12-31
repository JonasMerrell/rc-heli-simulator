// What all trucks of Rock Crawler are made of: materials, shapes that join into few draw calls, and the running
// gear (tyres, wheels, axles, links, shocks and chassis), sized to fit each truck.
// Millimetres: x right, y up from level ground, z to the rear, from under the balance point.
import * as THREE from 'three';

export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const mix = (a, b, t) => a + (b - a) * t, clamp = (v, a, b) => Math.max(a, Math.min(b, v));

export function canvas(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

/** A smooth line through [at, value] pairs that never overshoots them. */
export function curve(points) {
  const n = points.length, d = [], m = [];
  for (let i = 0; i + 1 < n; i++) d.push((points[i + 1][1] - points[i][1]) / (points[i + 1][0] - points[i][0]));
  for (let i = 0; i < n; i++) { const a = d[i - 1], b = d[i]; m.push(a === undefined || b === undefined || a * b <= 0 ? 0 : (2 * a * b) / (a + b)); }
  return (x) => {
    if (x <= points[0][0]) return points[0][1]; if (x >= points[n - 1][0]) return points[n - 1][1];
    let i = 0; while (x > points[i + 1][0]) i++;
    const h = points[i + 1][0] - points[i][0], t = (x - points[i][0]) / h, u = t * t, w = u * t;
    return (2 * w - 3 * u + 1) * points[i][1] + (w - 2 * u + t) * h * m[i] + (3 * u - 2 * w) * points[i + 1][1] + (w - u) * h * m[i + 1];
  };
}

/** Turns triangles the right way out again after a mirroring move. */
export function flip(g) {
  for (const k of ['position', 'normal']) { const p = g.attributes[k]; if (!p) continue; const s = k === 'normal' ? -1 : 1; for (let i = 0; i < p.count; i += 3) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); p.setXYZ(i, s * p.getX(i + 1), s * p.getY(i + 1), s * p.getZ(i + 1)); p.setXYZ(i + 1, s * x, s * y, s * z); if (s < 0) p.setXYZ(i + 2, -p.getX(i + 2), -p.getY(i + 2), -p.getZ(i + 2)); } }
  return g;
}

/** Points and triangles to a shape whose edges stay sharp where faces meet at more than about 40 degrees. */
export function creased(pos, idx, sharp = 0.77) {
  const nt = idx.length / 3, nv = pos.length / 3, fn = new Float32Array(nt * 3), fl = new Float32Array(nt), start = new Uint32Array(nv + 1);
  for (let t = 0; t < nt; t++) {
    const a = idx[t * 3] * 3, b = idx[t * 3 + 1] * 3, c = idx[t * 3 + 2] * 3, ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    fn[t * 3] = uy * vz - uz * vy; fn[t * 3 + 1] = uz * vx - ux * vz; fn[t * 3 + 2] = ux * vy - uy * vx; fl[t] = Math.hypot(fn[t * 3], fn[t * 3 + 1], fn[t * 3 + 2]);
    for (let k = 0; k < 3; k++) start[idx[t * 3 + k] + 1]++;
  }
  for (let i = 0; i < nv; i++) start[i + 1] += start[i];
  const list = new Uint32Array(idx.length), at = start.slice(); for (let i = 0; i < idx.length; i++) list[at[idx[i]]++] = (i / 3) | 0;
  let keep = 0; for (let t = 0; t < nt; t++) if (fl[t] > 1e-5) keep++;
  const P = new Float32Array(keep * 9), N = new Float32Array(keep * 9); let o = 0;
  for (let t = 0; t < nt; t++) {
    if (fl[t] <= 1e-5) continue;
    for (let k = 0; k < 3; k++, o += 3) {
      const v = idx[t * 3 + k]; let x = 0, y = 0, z = 0;
      for (let i = start[v]; i < start[v + 1]; i++) { const f = list[i]; if (fl[f] > 1e-5 && fn[f * 3] * fn[t * 3] + fn[f * 3 + 1] * fn[t * 3 + 1] + fn[f * 3 + 2] * fn[t * 3 + 2] > sharp * fl[f] * fl[t]) { x += fn[f * 3]; y += fn[f * 3 + 1]; z += fn[f * 3 + 2]; } }
      const l = Math.hypot(x, y, z) || 1; P.set([pos[v * 3], pos[v * 3 + 1], pos[v * 3 + 2]], o); N.set([x / l, y / l, z / l], o);
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); return g;
}

/** Positive when the triangles of a closed shape face outwards. */
const volume = (p, idx) => { let v = 0; for (let i = 0; i < idx.length; i += 3) { const a = idx[i] * 3, b = idx[i + 1] * 3, c = idx[i + 2] * 3; v += p[a] * (p[b + 1] * p[c + 2] - p[b + 2] * p[c + 1]) + p[a + 1] * (p[b + 2] * p[c] - p[b] * p[c + 2]) + p[a + 2] * (p[b] * p[c + 1] - p[b + 1] * p[c]); } return v; };
const solid = (p, idx, sharp) => { if (volume(p, idx) < 0) for (let i = 0; i < idx.length; i += 3) { const t = idx[i]; idx[i] = idx[i + 1]; idx[i + 1] = t; } return creased(p, idx, sharp); };

/** A sheet with thickness, from a grid of points f(i, j). It gets thicker on the side of `core` [x, y] (or [x, y, z]). */
export function sheet(nu, nv, f, { t = 0.9, core = [0, 50], sharp } = {}) {
  const W = nv + 1, n = (nu + 1) * W, p = new Float32Array(n * 6), idx = [], N = new Float32Array(n * 3); let facing = 0;
  for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) p.set(f(i, j), (i * W + j) * 3);
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) for (const [a, b, c] of [[i * W + j, (i + 1) * W + j, i * W + j + 1], [(i + 1) * W + j, (i + 1) * W + j + 1, i * W + j + 1]]) {
    const A = a * 3, B = b * 3, C = c * 3, ux = p[B] - p[A], uy = p[B + 1] - p[A + 1], uz = p[B + 2] - p[A + 2], vx = p[C] - p[A], vy = p[C + 1] - p[A + 1], vz = p[C + 2] - p[A + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
    for (const q of [A, B, C]) { N[q] += x; N[q + 1] += y; N[q + 2] += z; }
    facing += x * (p[A] - core[0]) + y * (p[A + 1] - core[1]) + (core.length > 2 ? z * (p[A + 2] - core[2]) : 0); idx.push(a, b, c, a + n, c + n, b + n);
  }
  const s = facing > 0 ? -t : t;
  for (let i = 0; i < n; i++) { let l = Math.hypot(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]); if (l < 1e-9) { const q = i % W ? i - 1 : i; N.copyWithin(i * 3, q * 3, q * 3 + 3); l = Math.hypot(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]) || 1; } for (let k = 0; k < 3; k++) p[(n + i) * 3 + k] = p[i * 3 + k] + (N[i * 3 + k] / l) * s; }
  const rim = (a, b) => idx.push(a, b, a + n, b, b + n, a + n);
  for (let i = 0; i < nu; i++) { rim((i + 1) * W, i * W); rim(i * W + nv, (i + 1) * W + nv); }
  for (let j = 0; j < nv; j++) { rim(j, j + 1); rim(nu * W + j + 1, nu * W + j); }
  return solid(p, idx, sharp);
}

/** A flat outline [u, v] with holes, put in place by `at(u, v)` and given a thickness. */
export function plate(outline, holes, at, t = 1) {
  const c = outline.map(([x, y]) => new THREE.Vector2(x, y)), h = holes.map((q) => q.map(([x, y]) => new THREE.Vector2(x, y))); if (THREE.ShapeUtils.isClockWise(c)) c.reverse(); for (const q of h) if (!THREE.ShapeUtils.isClockWise(q)) q.reverse();
  const tri = THREE.ShapeUtils.triangulateShape(c, h), all = [c, ...h].flat(), n = all.length, p = new Float32Array(n * 6), idx = [];
  const A = V(...at(0, 0)), N = V(...at(1, 0)).sub(A).cross(V(...at(0, 1)).sub(A)).normalize().multiplyScalar(t);
  all.forEach((q, i) => { const w = at(q.x, q.y); p.set(w, i * 3); p.set([w[0] + N.x, w[1] + N.y, w[2] + N.z], (n + i) * 3); });
  for (const [a, b, d] of tri) idx.push(a + n, b + n, d + n, a, d, b);
  let o = 0; for (const q of [c, ...h]) { for (let i = 0; i < q.length; i++) { const a = o + i, b = o + ((i + 1) % q.length); idx.push(a, b, b + n, a, b + n, a + n); } o += q.length; }
  return solid(p, idx);
}

/** An outline with round corners; a third number at a point is its radius. */
export function rounded(points, r = 0, n = 4) {
  const out = [];
  points.forEach((p, i) => {
    const a = points[(i + points.length - 1) % points.length], b = points[(i + 1) % points.length], la = Math.hypot(a[0] - p[0], a[1] - p[1]), lb = Math.hypot(b[0] - p[0], b[1] - p[1]), k = Math.min(p[2] ?? r, la * 0.49, lb * 0.49);
    if (k < 0.01) { out.push([p[0], p[1]]); return; }
    const s = [p[0] + ((a[0] - p[0]) / la) * k, p[1] + ((a[1] - p[1]) / la) * k], e = [p[0] + ((b[0] - p[0]) / lb) * k, p[1] + ((b[1] - p[1]) / lb) * k];
    for (let j = 0; j <= n; j++) { const t = j / n, u = 1 - t; out.push([u * u * s[0] + 2 * u * t * p[0] + t * t * e[0], u * u * s[1] + 2 * u * t * p[1] + t * t * e[1]]); }
  });
  return out;
}

/** The height of a wheel opening above z. arch: { z, y, rz, ry, p }. */
export const archAt = (a, z) => { const q = Math.abs(z - a.z) / a.rz; return q >= 1 ? -Infinity : a.y + a.ry * (1 - q ** a.p) ** (1 / a.p); };

/** Places along the truck to cut a panel, closer together at the wheel openings. */
export function cuts(z0, z1, arches = [], step = 4) {
  const s = new Set([z0, z1]); for (let z = z0 + step; z < z1 - step / 3; z += step) if (!arches.some((a) => Math.abs(z - a.z) < a.rz + 1)) s.add(z);
  for (const a of arches) for (let i = 0; i <= 26; i++) { const z = a.z - Math.cos((i / 26) * Math.PI) * a.rz * 0.99999; if (z > z0 && z < z1) s.add(z); }
  return [...s].sort((a, b) => a - b);
}

/** Skin of a body. `line(z)` gives the half outline [x, y, radius] from the sill up; it is cut off at the wheel openings.
 *  across: goes over the middle to the other side. */
export function skin(zs, line, arches, { across = false, ...o } = {}) {
  const rows = zs.map((z) => {
    const raw = line(z), pts = [];
    raw.forEach((p, i) => { const r = p[2] ?? 0, a = raw[i - 1], b = raw[i + 1]; if (i && i + 1 < raw.length && r > 0) { const la = Math.hypot(a[0] - p[0], a[1] - p[1]), lb = Math.hypot(b[0] - p[0], b[1] - p[1]), k = Math.min(r, la * 0.48, lb * 0.48); for (let j = 0; j <= 4; j++) { const t = j / 4, u = 1 - t; pts.push([0, 1].map((c) => u * u * (p[c] + ((a[c] - p[c]) / la) * k) + 2 * u * t * p[c] + t * t * (p[c] + ((b[c] - p[c]) / lb) * k))); } } else pts.push([p[0], p[1]]); if (i + 1 < raw.length && i < 2) pts.push([(p[0] + b[0]) / 2, (p[1] + b[1]) / 2]); });
    const cut = Math.max(-Infinity, ...arches.map((a) => archAt(a, z)));
    if (cut > pts[0][1]) { let i = 0; while (i + 1 < pts.length && pts[i + 1][1] < cut) i++; const a = pts[i], b = pts[Math.min(i + 1, pts.length - 1)], t = b[1] > a[1] ? clamp((cut - a[1]) / (b[1] - a[1]), 0, 1) : 0, x = mix(a[0], b[0], t); for (let j = 0; j <= i; j++) pts[j] = [x, Math.min(cut, b[1])]; }
    return pts;
  }), n = rows[0].length;
  if (across) return [sheet(zs.length - 1, 2 * n - 2, (i, j) => (j < n ? [-rows[i][j][0], rows[i][j][1], zs[i]] : [rows[i][2 * n - 2 - j][0], rows[i][2 * n - 2 - j][1], zs[i]]), o)];
  return [-1, 1].map((s) => sheet(zs.length - 1, n - 1, (i, j) => [s * rows[i][j][0], rows[i][j][1], zs[i]], o));
}

/** Where a wheel opening runs from the front (0) to the back (1), kept inside z0..z1 of the body. */
function along(a, w, z0, z1) { const q = 2 / a.p, z = (t) => { const c = Math.cos(t * Math.PI); return a.z - Math.sign(c) * Math.abs(c) ** q * a.rz; }; let from = 0, to = 1; while (from < 0.5 && z(from) < z0) from += 0.005; while (to > 0.5 && z(to) > z1) to -= 0.005; return Math.min(to, Math.max(from, w)); }
/** A strip along a wheel opening. profile: [out of the opening, out of the body] pairs. X(y, z): half width of the body there. */
export function flare(a, X, profile, s, { from = 0, to = 1, floor = -Infinity, z0 = -999, z1 = 999, ...o } = {}) {
  const n = 30, q = 2 / a.p, A = along(a, from, z0, z1), B = along(a, to, z0, z1);
  return sheet(n, profile.length - 1, (i, j) => { const w = mix(A, B, i / n) * Math.PI, c = Math.cos(w), u = Math.sin(w), z = Math.min(z1, Math.max(z0, a.z - Math.sign(c) * Math.abs(c) ** q * (a.rz + profile[j][0]))), y = Math.max(floor, a.y + u ** q * (a.ry + profile[j][0])); return [s * (X(y, z) + profile[j][1]), y, z]; }, { t: 0.9, core: [0, a.y, a.z], ...o });
}
/** The dark inside of a wheel opening, from x0 out to the skin. */
export function liner(a, X, x0, s, { floor = 40, z0 = -999, z1 = 999 } = {}) {
  const n = 26, q = 2 / a.p, A = along(a, 0.02, z0, z1), B = along(a, 0.98, z0, z1);
  return sheet(n, 1, (i, j) => { const w = mix(A, B, i / n) * Math.PI, c = Math.cos(w), z = Math.min(z1, Math.max(z0, a.z - Math.sign(c) * Math.abs(c) ** q * (a.rz + 0.6))), y = Math.max(floor, a.y + Math.sin(w) ** q * (a.ry + 0.6)); return [s * (j ? Math.max(x0 + 1, X(y, z) - 1) : x0), y, z]; }, { t: 0.7, core: [0, 200, a.z] });
}

/** A roof: flat-topped, falling off at the rims. half(z): half width. */
export function dome(z0, z1, half, y, { drop = 4, edge = 0.16, crown = 1, tilt = 0, t = 0.9 } = {}) {
  const fall = (q) => { const k = Math.max(0, (Math.abs(q) - (1 - edge)) / edge); return 1 - Math.sqrt(Math.max(0, 1 - k * k)); }, at = [-1, -0.985, -0.96, -0.92, -0.86, -0.6, -0.3, 0, 0.3, 0.6, 0.86, 0.92, 0.96, 0.985, 1];
  return sheet(14, 14, (i, j) => { const u = at[j], w = at[i], z = mix(z0, z1, (w + 1) / 2), k = Math.min(1, Math.hypot(fall(u), fall(w))); return [u * half(z), y + crown * (1 - u * u) + tilt * w - drop * k, z]; }, { t, core: [0, y - 40] });
}

// Shapes of plain materials are joined into one mesh: colour, roughness and metal are kept at every corner.
const PLAIN = Symbol('plain');
export const plain = (color, roughness = 0.6, metalness = 0) => ({ [PLAIN]: true, rgb: new THREE.Color(color).toArray(), surf: [roughness, metalness] });

/** Collects shapes and joins those of one material, so a detailed part costs one draw call. */
export class Part {
  constructor(parent, kit) { this.group = new THREE.Group(); parent.add(this.group); this.bins = new Map(); this.kit = kit; }
  add(geo, mat, x = 0, y = 0, z = 0) {
    const g = geo.index ? geo.toNonIndexed() : geo; if (x || y || z) g.translate(x, y, z);
    const key = mat[PLAIN] ? this.kit.mix : mat; if (!this.bins.has(key)) this.bins.set(key, []); this.bins.get(key).push([g, mat]); return this;
  }
  put(geo, mat, m) { return this.add((geo.index ? geo.toNonIndexed() : geo).applyMatrix4(m), mat); }
  /** The same shape on both sides. */
  both(make) { make(-1); make(1); return this; }
  box(w, h, d, mat, x, y, z, rx = 0, ry = 0, rz = 0) { const g = new THREE.BoxGeometry(w, h, d); if (rx || ry || rz) g.applyMatrix4(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz))); return this.add(g, mat, x, y, z); }
  /** A box with soft edges. */
  block(w, h, d, r, mat, x, y, z, rx = 0, ry = 0, rz = 0) {
    const s = new THREE.Shape(rounded([[-w / 2 + r, -h / 2 + r], [w / 2 - r, -h / 2 + r], [w / 2 - r, h / 2 - r], [-w / 2 + r, h / 2 - r]], r, 2).map(([a, b]) => new THREE.Vector2(a, b)));
    const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * r, bevelSize: r, bevelThickness: r, bevelSegments: 2 }).translate(0, 0, -d / 2 + r).applyMatrix4(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz))); return this.add(g, mat, x, y, z);
  }
  rod(a, b, r, mat, r2 = r, n = 12) {
    const A = V(...a), d = V(...b).sub(A), g = new THREE.CylinderGeometry(r2, r, d.length(), n).translate(0, d.length() / 2, 0);
    return this.add(g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.normalize())), mat, A.x, A.y, A.z);
  }
  /** A round, flat thing facing along an axis. */
  disc(r, h, mat, x, y, z, axis = 'z', n = 16, r2 = r) { const g = new THREE.CylinderGeometry(r, r2, h, n); if (axis === 'z') g.rotateX(-Math.PI / 2); if (axis === 'x') g.rotateZ(-Math.PI / 2); return this.add(g, mat, x, y, z); }
  ball(r, mat, x, y, z, sx = 1, sy = 1, sz = 1, n = 14) { return this.add(new THREE.SphereGeometry(r, n, Math.round(n * 0.65)).scale(sx, sy, sz), mat, x, y, z); }
  /** A bent tube with round joints. */
  tube(points, r, mat, n = 12) { for (let i = 0; i + 1 < points.length; i++) { this.rod(points[i], points[i + 1], r, mat, r, n); this.add(new THREE.SphereGeometry(r, 10, 8), mat, ...points[i + 1]); } return this.add(new THREE.SphereGeometry(r, 10, 8), mat, ...points[0]); }
  wire(points, r, mat, n = 28, m = 6) { return this.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points.map((p) => V(...p))), n, r, m), mat); }
  /** A side outline [z, y] pushed out to a width, with rounded edges. `half(y, z)` sets the width there. */
  side(outline, half, mat, round = 1.6) {
    const s = new THREE.Shape(outline.map(([z, y]) => new THREE.Vector2(z, y)));
    const g = new THREE.ExtrudeGeometry(s, { depth: 2 - round / 20, bevelThickness: round / 40, bevelSize: round, bevelOffset: -round, bevelSegments: 3, steps: 1, curveSegments: 6 }), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const z = p.getX(i), y = p.getY(i), k = p.getZ(i) - 1 + round / 40; const h = half(y, z); p.setXYZ(i, clamp(k, -1, 1) * h, y, z); }
    return this.add(soften(flip(g)), mat);
  }
  /** Moves all that is in it so far. */
  raise(y) { for (const list of this.bins.values()) for (const [g] of list) g.translate(0, y, 0); }
  build() {
    for (const [mat, list] of this.bins) {
      const n = list.reduce((s, [g]) => s + g.attributes.position.count, 0), g = new THREE.BufferGeometry(), join = mat === this.kit.mix, uvs = !join && mat.map;
      const P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = join && new Float32Array(n * 3), S = join && new Float32Array(n * 2), U = uvs && new Float32Array(n * 2); let o = 0;
      for (const [q, m] of list) {
        const c = q.attributes.position.count; P.set(q.attributes.position.array, o * 3); N.set(q.attributes.normal.array, o * 3); if (uvs && q.attributes.uv) U.set(q.attributes.uv.array, o * 2);
        if (join) { if (q.attributes.color) C.set(q.attributes.color.array, o * 3); for (let i = o; i < o + c; i++) { if (!q.attributes.color) { C[i * 3] = m.rgb[0]; C[i * 3 + 1] = m.rgb[1]; C[i * 3 + 2] = m.rgb[2]; } S[i * 2] = m.surf[0]; S[i * 2 + 1] = m.surf[1]; } }
        o += c;
      }
      g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); if (join) { g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('surf', new THREE.BufferAttribute(S, 2)); } if (uvs) g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
      const mesh = new THREE.Mesh(g, mat); mesh.castShadow = !mat.transparent; mesh.receiveShadow = true; this.group.add(mesh);
    }
    this.bins.clear(); return this.group;
  }
}

/** Smooth shading except over sharp edges, for shapes made by three.js. */
export function soften(g) {
  const p = g.attributes.position, ids = new Map(), pos = [], idx = new Uint32Array(p.count);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = `${Math.round(x * 500)},${Math.round(y * 500)},${Math.round(z * 500)}`; let v = ids.get(k); if (v === undefined) { v = pos.length / 3; ids.set(k, v); pos.push(x, y, z); } idx[i] = v; }
  return creased(pos, idx);
}

// ---- Materials -----------------------------------------------------------------------------------
const RIMS = { black: ['#17181a', 0.38, 0.4], silver: ['#c3c7cb', 0.26, 0.9], gold: ['#b58a35', 0.3, 0.9], white: ['#e9e6dd', 0.4, 0], yellow: ['#d08f1f', 0.55, 0] };
export function makeKit(b, { printed = false } = {}) {
  const std = (color, roughness = 0.6, more = {}) => new THREE.MeshStandardMaterial({ color, roughness, ...more });
  const coat = (color, satin) => (b.finish === 'gloss' ? new THREE.MeshPhysicalMaterial({ color, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.05 }) : std(color, b.finish === 'worn' ? 0.62 : satin));
  const paint = coat(b.paint, 0.42), roof = coat(b.roof, 0.35), dim = `#${new THREE.Color(b.paint).multiplyScalar(0.5).getHexString()}`;
  if (b.finish === 'worn') paint.userData.worn = roof.userData.worn = true; if (printed) paint.userData.printed = roof.userData.printed = true;
  const mixed = std('#fff', 1, { vertexColors: true, metalness: 1 }); mixed.userData.mixed = true;
  return {
    b, mix: mixed, paint, roof, inner: plain(dim, 0.7), std,
    glass: std('#1a2022', 0.08, { transparent: true, opacity: 0.38 }), lens: std('#f4f3ea', 0.08, { metalness: 0.1, emissive: '#ffd9a0', emissiveIntensity: 0 }),
    trim: plain(b.trim, 0.5), black: plain('#17181a', 0.5), print: plain('#1c1b1a', 0.9), plastic: plain('#26231f', 0.75), dark: plain('#0c0c0d', 0.95),
    steel: plain('#c9c9c6', 0.22, 0.95), silver: plain('#a9b0b8', 0.35, 0.75), brass: plain('#a98b47', 0.4, 0.8), purple: plain('#5b2a9a', 0.3, 0.6), heavy: plain('#c79b45', 0.28, 0.95),
    red: plain('#c2211b', 0.45), yellow: plain('#f0b400', 0.45), wireBlack: plain('#101010', 0.5), orange: plain('#d8691c', 0.5), white: plain('#e6e4dd', 0.55), cloth: plain('#3a3a38', 0.95), tan: plain('#8a7452', 0.95), amber: plain('#e07a12', 0.25), tail: plain('#a80f12', 0.2),
    rubber: plain('#4b443a', 0.96), lug: plain('#3b372f', 0.94), rim: b.rims === 'heat' ? null : plain(...(RIMS[b.rims] ?? RIMS.black)),
  };
}

/** Joined materials, chipped paint: added after the dirt, and drawn under it. */
export function finishMaterials(root) {
  const seen = new Set(); root.traverse((o) => { for (const m of [o.material].flat()) if (m) seen.add(m); });
  for (const m of seen) {
    const dirty = m.onBeforeCompile, { mixed, worn, printed } = m.userData; if (!mixed && !worn && !printed) continue;
    m.customProgramCacheKey = () => (mixed ? 'truck-mixed' : `truck${worn ? '-worn' : ''}${printed ? '-printed' : ''}`);
    m.onBeforeCompile = (s, r) => {
      dirty.call(m, s, r);
      if (mixed) {
        s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec2 surf; varying vec2 vSurf;\nvoid main() { vSurf = surf;');
        s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying vec2 vSurf;\nvoid main() {').replace('#include <color_fragment>', '').replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb *= vColor.rgb;')
          .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = vSurf.x;').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = vSurf.y;');
      }
      // Fine lines of a 3D print, laid down along the truck; they blur away with distance.
      if (printed) s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        { float z = vPart.z, near = 1. - smoothstep(.12, .45, fwidth(z)); diffuseColor.rgb *= 1. + .06 * (vn(vec2(z * .5, 2.)) - .5) + .07 * (vn(vec2(z * 3.2, 4.)) - .5) * near + .07 * sin(z * 18.) * near; roughnessFactor += .16 * (vn(vec2(z * 1.7, 7.)) - .5); }`);
      if (worn) s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
        { vec3 p = vPart; float low = smoothstep(95., 45., p.y), wide = vn(p.xz * .09 + p.y * .07 + 3.), chip = .62 * vn(p.zy * .2 + p.x * .13) + .26 * vn(p.zx * .7 + p.y * .5) + .12 * vn(p.zy * 2.1 + p.x);
          float at = .81 - .07 * low - .05 * wide, bare = smoothstep(at, at + .012, chip), lip = smoothstep(at - .02, at - .008, chip);
          float line = smoothstep(.9, .97, vn(vec2(p.z * .06 + p.y * .02, p.y * 3.1 + p.x * 2.3 + p.z * .22))) * smoothstep(.5, .7, vn(vec2(p.z * .05 + 9., p.y * .13 + p.x * .1)));
          diffuseColor.rgb *= .86 + .22 * wide; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62), max(lip * .4, line * .55)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.075, .06, .05), bare); }`);
    };
  }
}

// ---- Tyres and wheels ------------------------------------------------------------------------------
const PRINT = {
  mud: ['SWAMP KING M/T', 'LGRP', 'rgba(25,23,20,.8)'], sticky: ['ROCK GRIP SOFT', 'KLT', 'rgba(150,40,30,.85)'], trail: ['TRAIL RANGER A/T', 'ALL TERRAIN', 'rgba(228,224,212,.94)'],
  paddle: ['DUNE', 'SAND ONLY', 'rgba(205,160,70,.9)'], studs: ['ICE STUD', 'WINTER', 'rgba(150,190,215,.9)'], slick: ['STREET', 'SOFT', 'rgba(232,190,40,.95)'],
};
const HEAT = ['#8a4fc0', '#c25fb4', '#c9a24a', '#7fb0a0', '#4f7fd0'].map((c) => new THREE.Color(c)), tint = (t, k) => { const f = (((t % 1) + 1) % 1) * HEAT.length, i = Math.floor(f); return k.copy(HEAT[i]).lerp(HEAT[(i + 1) % HEAT.length], f - i); };

/** Makes wheels of one kind: the first of each side is built, the rest share its shapes. */
export function wheelMaker(k, size) {
  const { R, W, rimR, spokes = false, dusty = false } = size, type = PRINT[k.b.tyres] ? k.b.tyres : 'mud', f = rimR / 16.8, w = W / 24.5, rc = R - (type === 'slick' ? 0.3 : type === 'paddle' ? 4.4 : 2.1), made = {};
  const [title, sub] = PRINT[type], ink = dusty && type === 'trail' ? 'rgba(104,94,78,.75)' : PRINT[type][2], RR = (r) => mix(15.5 * f, rc, (r - 15.5) / 14.4);
  const letters = k.std('#fff', 0.95, { transparent: true, polygonOffset: true, polygonOffsetFactor: -1, map: canvas(512, 512, (g, s) => {
    g.translate(s / 2, s / 2); g.fillStyle = g.strokeStyle = ink; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; const outer = 26, px = 256 / 27.5, at = type === 'mud' ? 178 : 20 * px * 0.97;
    if (type === 'slick') { g.lineWidth = 11; g.beginPath(); g.arc(0, 0, 18.1 * px, 0, 7); g.stroke(); }
    if (type === 'studs' || type === 'sticky') { g.lineWidth = 4; g.beginPath(); g.arc(0, 0, 17.9 * px, 0, 7); g.stroke(); }
    g.font = `700 ${type === 'mud' ? 46 : 52}px "Barlow Semi Condensed", sans-serif`;
    for (const [t, a, gap] of [[title, 0, 0.135], [sub, Math.PI, type === 'mud' ? 0.15 : 0.135]]) [...t].forEach((c, i) => { g.save(); g.rotate(a + (i - (t.length - 1) / 2) * gap); g.fillText(c, 0, -at); g.restore(); });
  }) });
  const ring = (pts, n = 44) => new THREE.LatheGeometry(pts.map(([r, x]) => new THREE.Vector2(r, x)), n).rotateZ(-Math.PI / 2);
  function make(s) {
    const p = new Part(new THREE.Group(), k), body = dusty && type === 'trail' ? plain('#51483a', 0.97) : type === 'slick' ? plain('#1b1b1c', 0.62) : type === 'sticky' ? plain('#2f2c29', 0.98) : type === 'studs' || type === 'trail' ? plain('#2b2a28', 0.93) : k.rubber, block = type === 'mud' || type === 'paddle' ? k.lug : dusty && type === 'trail' ? plain('#302d29', 0.93) : body;
    const prof = type === 'slick' ? [[15.5, -9.5], [19, -11.6], [24.5, -12.1], [28.2, -11.6], [29.5, -10.6], [29.9, -8.4], [29.9, 0], [29.9, 8.4], [29.5, 10.6], [28.2, 11.6], [24.5, 12.1], [19, 11.6], [15.5, 9.5]]
      : type === 'paddle' ? [[15.5, -9.5], [18.5, -11.4], [23.5, -12.2], [27.6, -11], [29.4, -7], [29.9, 0], [29.4, 7], [27.6, 11], [23.5, 12.2], [18.5, 11.4], [15.5, 9.5]]
      : [[15.5, -9.5], [19, -11.2], [25, -11.8], [28.3, -10], [29.6, -5], [29.9, 0], [29.6, 5], [28.3, 10], [25, 11.8], [19, 11.2], [15.5, 9.5]];
    if (type === 'slick') { // Grooves run all the way round.
      const at = [-6.2, 0, 6.2], pts = prof.map(([r, x]) => [RR(r), x * w]), top = []; for (const x of [-8.4 * w, ...at.flatMap((g) => [g * w - 0.55, g * w - 0.4, g * w + 0.4, g * w + 0.55]), 8.4 * w]) top.push([rc, x]);
      for (const g of at) for (const t of top) if (Math.abs(t[1] - g * w) < 0.45) t[0] = rc - 1;
      p.add(soften(ring([...pts.slice(0, 5), ...top, ...pts.slice(8)], 64).toNonIndexed()), body);
    } else p.add(ring(prof.map(([r, x]) => [RR(r), x * w])), body);
    const M = new THREE.Matrix4(), T = new THREE.Matrix4(), put = (g, a, r, x, tw = 0, m = block, lean = 0) => p.put(g, m, new THREE.Matrix4().makeRotationX(a).multiply(T.makeTranslation(x, r, 0)).multiply(M.makeRotationY(tw)).multiply(new THREE.Matrix4().makeRotationZ(lean))), B = (a, b, c) => new THREE.BoxGeometry(a, b, c), full = Math.PI * 2, grow = R / 32;
    if (type === 'mud') {
      // Two rows of chevron lugs that meet near the middle, long and short in turn, wrapping onto the shoulder.
      const N = Math.round(19 * grow);
      for (let i = 0; i < N; i++) for (const o of [-1, 1]) {
        const a = ((i + (o > 0 ? 0.5 : 0)) / N) * full, long = i % 2 === 0;
        put(B((long ? 9 : 6) * w, 3, 3.6), a, R - 1.5, o * (long ? 5.2 : 6.8) * w, o * 0.42); if (long) put(B(3.4 * w, 3, 4.6), a, R - 1.5, o * 1.6 * w, -o * 0.5);
        put(B(2.6, 5.4, 4.2), a, R - 3.9, o * (12.4 * w - 1.3));
      }
    } else if (type === 'sticky') {
      // Many small square blocks with a cut through each, and knobs down the sidewall.
      const N = Math.round(30 * grow), rows = [-8.1, -4.05, 0, 4.05, 8.1];
      for (let i = 0; i < N; i++) { rows.forEach((x, j) => { const a = ((i + (j % 2) * 0.5) / N) * full; for (const o of [-1, 1]) put(B(3.1 * w, 2.9, 1.95), a + (o * 1.2) / R, R - 1.45 - Math.abs(x) * 0.05, x * w, 0.12 * Math.sign(x)); }); for (const o of [-1, 1]) { const a = ((i + 0.5) / N) * full; put(B(2.4, 3.6, 4.2), a, R - 2.9, o * (12.3 * w - 1.2), 0, block, o * 0.25); put(B(1, 2, 2.4), a + full / N / 2, RR(25.6), o * 11.9 * w); } }
    } else if (type === 'trail') {
      // Interlocking blocks around a closed rib, each cut by fine sipes, and shoulder blocks that reach over in turn.
      const N = Math.round(26 * grow), sipe = k.dark;
      for (let i = 0; i < N; i++) {
        const a = (i / N) * full; put(B(3.6 * w, 2.3, 5.6), a, R - 1.15, (i % 2 ? 0.6 : -0.6) * w, 0.5); put(B(3.2 * w, 2.32, 0.45), a, R - 1.14, (i % 2 ? 0.6 : -0.6) * w, 0.5, sipe);
        for (const o of [-1, 1]) { const c = a + (o > 0 ? 0.5 : 0) * full / N; put(B(4.3 * w, 2.3, 5), c, R - 1.2, o * 5.1 * w, -o * 0.38); put(B(4 * w, 2.32, 0.4), c, R - 1.19, o * 5.1 * w, -o * 0.38 + 0.5, sipe); put(B(3.4 * w, 2.6, i % 2 ? 5.4 : 4.2), c + full / N / 2, R - 1.6, o * 9.4 * w, o * 0.1); put(B(1.6, i % 2 ? 5.6 : 3.2, 4.4), c + full / N / 2, R - (i % 2 ? 4.2 : 3), o * (12.2 * w - 0.8)); }
      }
    } else if (type === 'studs') {
      const N = Math.round(24 * grow);
      for (let i = 0; i < N; i++) for (const [j, x] of [-8.6, -3, 3, 8.6].entries()) {
        const a = ((i + (j % 2) * 0.5) / N) * full, o = Math.sign(x); put(B(4.1 * w, 2.8, 4.6), a, R - 1.45 - (Math.abs(x) > 5 ? 0.3 : 0), x * w, -o * 0.3);
        if ((i + j) % 2 === 0) { put(new THREE.CylinderGeometry(0.95, 0.95, 0.8, 8), a, R, x * w, 0, k.silver); put(new THREE.CylinderGeometry(0.28, 0.5, 1.3, 6), a, R + 0.55, x * w, 0, k.steel); }
        if (Math.abs(x) > 5) put(B(2, 4, 3.8), a, R - 3.4, o * (12.1 * w - 1));
      }
    } else if (type === 'paddle') {
      // Tall scoops, cupped towards the middle, and nothing between them.
      const N = Math.round(13 * grow);
      for (let i = 0; i < N; i++) { const a = (i / N) * full, n = 10, g = sheet(n, 2, (u, v) => { const x = (u / n) * 2 - 1, h = R - 5.5 + (v / 2) * (5.5 - 0.5 * x * x), c = -2.6 * (1 - x * x) + (v / 2) * 0.6; return [x * 12 * w, h, c]; }, { t: 1.7, core: [0, R, 9] }); p.put(g, block, M.makeRotationX(a)); }
      for (const o of [-1, 1]) for (let i = 0; i < N * 2; i++) put(B(0.8, 3.4, 1.1), (i / N / 2) * full, RR(27), o * 11.5 * w);
    }
    // Rim: a beadlock ring, a deep dish, and the barrel behind it.
    const metal = (pts) => { const g = ring(pts.map(([r, x]) => [r * f, x])).toNonIndexed(); if (k.rim) return g; const q = g.attributes.position, c = new Float32Array(q.count * 3), t = new THREE.Color(); for (let i = 0; i < q.count; i++) { const r = Math.hypot(q.getY(i), q.getZ(i)) / f; tint((r * 0.16 + q.getX(i) * 0.035 + Math.atan2(q.getY(i), q.getZ(i)) * 0.03) % 1, t).toArray(c, i * 3); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g; };
    const e = (x) => s * (x + 11.8 * (w - 1)), deep = [[16.6, e(9.6)], [16.8, e(11.4)], [14.6, e(11.8)], [13.4, e(10.6)], [12.8, s * 6], [11, s * 3.4], [6.5, s * 2.6], [5.6, s * 4.4], [0, s * 4.4]], barrel = [[16.6, e(9.6)], [15.8, s * 4], [15.8, e(-9) - 2 * s * 11.8 * (w - 1)], [17, e(-11) - 2 * s * 11.8 * (w - 1)]], oil = k.rim ?? plain('#fff', 0.16, 1);
    if (spokes) {
      // Six split spokes in one piece with the ring, open between them.
      const at = e(8.2), m = k.rim ?? plain('#a9824a', 0.2, 1), lip = [[16.6, e(9.6)], [16.8, e(11.6)], [16.2, e(12)], [13.2, e(12)], [12.9, e(11.6)], [12.9, at - s * 2]], P = (r, a) => [Math.cos(a) * r * f, Math.sin(a) * r * f], holes = [];
      for (let i = 0; i < 6; i++) {
        const c = ((i + 0.5) / 6) * full, w = (r, h) => full / 12 - Math.asin(h / r), u = (i / 6) * full, bar = (r, h) => P(Math.hypot(r, h), u + Math.atan2(h, r));
        holes.push(rounded([P(6.6, c - w(6.6, 2.9)), P(9.6, c - w(9.6, 2.7)), P(12.5, c - w(12.5, 3.1)), P(12.7, c), P(12.5, c + w(12.5, 3.1)), P(9.6, c + w(9.6, 2.7)), P(6.6, c + w(6.6, 2.9))], 0.5, 2), [bar(7.6, -0.75), bar(11.6, -0.75), bar(11.6, 0.75), bar(7.6, 0.75)]);
      }
      p.add(plate(Array.from({ length: 48 }, (_, i) => P(13.2, (i / 48) * full)), holes, (y, z) => [at - s * 1.6 * (1 - Math.min(1, Math.hypot(y, z) / f / 13)), y, z], 1.7), m);
      for (const l of [lip, barrel]) p.add(metal(l), oil).add(flip(metal(l)), oil);
      p.disc(5.4 * f, 1.6, m, at - s * 0.9, 0, 0, 'x', 24).disc(3.4 * f, 1.2, m, at, 0, 0, 'x', 20); for (let i = 0; i < 6; i++) p.disc(0.7 * f, 0.4, k.dark, at, ...P(4.4, ((i + 0.5) / 6) * full), 'x', 8);
      for (let i = 0; i < 12; i++) { const a = (i / 12) * full; if (i % 2) p.put(new THREE.BoxGeometry(0.3, 1.1 * f, 3 * f), k.dark, new THREE.Matrix4().makeRotationX(a).multiply(new THREE.Matrix4().makeTranslation(e(12), 14.7 * f, 0))); else p.disc(0.85 * f, 0.5, k.dark, e(12), ...P(14.7, a + full / 4), 'x', 10).disc(0.5 * f, 0.8, m, e(12), ...P(14.7, a + full / 4), 'x', 6); }
      p.disc(5, 5, k.plastic, e(-2), 0, 0, 'x', 16).rod([at, 0, 0], [at + s * 3, 0, 0], 2.1, k.wireBlack, 1.9, 6).disc(0.9, 0.5, k.steel, at + s * 3.1, 0, 0, 'x', 8);
    } else for (const line of [deep, barrel]) { p.add(metal(line), oil); p.add(flip(metal(line)), oil); }
    if (!spokes) for (let i = 0; i < 10; i++) { const a = (i / 10) * full; p.disc(1.35 * f, 0.5, k.dark, s * 3.45, Math.cos(a) * 8.8 * f, Math.sin(a) * 8.8 * f, 'x', 10); }
    if (!spokes) for (let i = 0; i < 12; i++) { const a = (i / 12) * full; p.disc(0.5, 0.6, k.rim === null || k.b.rims !== 'black' ? k.wireBlack : k.steel, e(11.8), Math.cos(a) * 15.6 * f, Math.sin(a) * 15.6 * f, 'x', 6); }
    if (!spokes) p.rod([s * 4, 0, 0], [s * 6.6, 0, 0], 2.6, k.wireBlack, 2.6, 6); p.build();
    const text = new THREE.RingGeometry(RR(16.9), RR(26), 48).rotateY((s * Math.PI) / 2), uv = text.attributes.uv, q = text.attributes.position, span = type === 'mud' ? 30 : 27.5; for (let i = 0; i < uv.count; i++) { const r = Math.hypot(q.getY(i), q.getZ(i)), n = mix(16.9, 26, (r - RR(16.9)) / (RR(26) - RR(16.9))); uv.setXY(i, 0.5 - (s * q.getZ(i) * n) / r / span / 2, 0.5 + (q.getY(i) * n) / r / span / 2); }
    const meshes = [...p.group.children, new THREE.Mesh(text, letters)]; meshes.at(-1).position.x = s * (type === 'slick' ? 12.25 : 11.95) * w; meshes.at(-1).receiveShadow = true; return meshes;
  }
  return (parent, s) => { made[s] ??= make(s); const g = new THREE.Group(); for (const m of made[s]) { const c = m.clone(); g.add(c); } parent.add(g); return g; };
}

// ---- Axles, links and shocks --------------------------------------------------------------------------
/** The parts that move. o: { size, up (how far the body sits above its usual place), base, track, axle, top (shock tops), rails } */
export function runningGear(mm, k, o) {
  const { base, axle, sprung } = o, A0 = o.axle0, pin = o.pin, track = o.track, wheelAt = wheelMaker(k, o.wheel), wheels = [], knuckles = [[], []], { plastic, black, steel, brass, heavy, wireBlack } = k, loaded = k.b.weights === 'brass';
  const make = (z, front, steers) => {
    const g = new THREE.Group(); g.position.set(0, axle, z); mm.add(g); const a = new Part(g, k), f = front ? -1 : 1, i = front ? 0 : 1;
    a.rod([-pin, 0, 0], [pin, 0, 0], 4, plastic, 4, 16).rod([-20, 0, 0], [20, 0, 0], 4.8, plastic, 4.8, 16);
    a.box(15, 17, 15, plastic, 0, -0.5, f * 1.5).add(new THREE.CylinderGeometry(9, 9, 13, 8).rotateZ(Math.PI / 2), plastic, 0, -1, 0).rod([0, 1, -f * 6], [0, 3, -f * 15], 4, plastic, 3).box(14, 16, 1.6, loaded ? heavy : black, 0, 0, f * 9.2);
    if (loaded) a.disc(7.6, 4, heavy, 0, 0, f * 11, 'z', 20).box(17, 5, 13, heavy, 0, -10.2, f * 1).both((s) => a.disc(5.8, 9, heavy, s * 20, 0, 0, 'x', 18));
    else for (let n = 0; n < 6; n++) a.box(9 - n * 0.6, 0.55, 0.5, brass, 0, 5.5 - n * 2, f * 10.1, 0, 0, n > 2 ? 0.6 : 0);
    for (const s of [-1, 1]) { for (const y of [-6.5, 0.5, 6.5]) a.disc(1, 1, steel, s * 5.6, y, f * (loaded ? 10.6 : 10.2), 'z', 8); a.box(3, 8, 7, plastic, s * 24, 4, 0).box(3, 7, 7, plastic, s * 15, -4, -f * 3); }
    for (const s of [-1, 1]) {
      const q = new THREE.Group(); q.position.x = s * pin; g.add(q);
      if (steers || loaded) { const p = new Part(q, k); if (steers) { knuckles[i].push(q); p.box(6, 14, 9, plastic, 0, 0, 0).box(5, 3, 13, plastic, -s, -3, f * 8).add(new THREE.CylinderGeometry(1.3, 1.3, 8, 10), brass, -s, -3, f * 14); } if (loaded) { p.block(7.4, 15.5, 10.6, 1, heavy, s * 0.4, 0, 0); for (const y of [-5.4, 5.4]) p.disc(0.9, 0.6, wireBlack, -s * 1, y, -f * 5.4, 'z', 8); } p.build(); }
      const hub = new THREE.Group(); hub.position.x = s * (track - pin); q.add(hub); wheelAt(hub, s); wheels.push(hub);
    }
    a.build(); return g;
  };
  const front = make(-base, true, true), rear = make(base, false, o.rearSteer), L = sprung, dy = A0 - 31, z0 = base - 70;
  const struts = [], up = V(0, 1, 0), A = V(), B = V(), D = V();
  // `chassis` is a point of the body, `mount` one of the axle.
  const strut = (mount, chassis, at, draw, turned) => { const g = new THREE.Group(); mm.add(g); const p = new Part(g, k); draw(p); p.build(); struts.push({ g, mount: V(...mount), chassis: V(chassis[0], chassis[1] + L, chassis[2]), at, turned }); };
  const link = (p) => { p.rod([0, 0.12, 0], [0, 0.88, 0], 1.9, steel).rod([0, 0, 0], [0, 0.14, 0], 2.2, black).rod([0, 0.86, 0], [0, 1, 0], 2.2, black); };
  const coil = new THREE.TubeGeometry(new (class extends THREE.Curve { getPoint(t) { const a = t * Math.PI * 2 * 8; return V(Math.cos(a) * 4.2, (0.12 + t * 0.55) * 32, Math.sin(a) * 4.2); } })(), 120, 0.5, 5).scale(1, 1 / 32, 1), spring = o.spring ?? wireBlack;
  const shock = (p) => { p.add(coil.clone(), spring).rod([0, 0.45, 0], [0, 0.95, 0], 3.2, o.can ?? black, 3.2, 14).rod([0, 0.05, 0], [0, 0.5, 0], 1, steel).rod([0, 0.09, 0], [0, 0.12, 0], 4.8, black, 4.8, 14).rod([0, 0.66, 0], [0, 0.7, 0], 4.8, black, 4.8, 14); };
  const shaft = (p) => p.rod([0, 0.1, 0], [0, 0.55, 0], 2.4, black).rod([0, 0.5, 0], [0, 0.9, 0], 3.1, plastic).rod([0, 0, 0], [0, 0.12, 0], 3.4, black).rod([0, 0.88, 0], [0, 1, 0], 3.4, black);
  for (const s of [-1, 1]) {
    strut([s * 15, -5, 4], [s * 10, 33 + dy, -20], front, link, true); strut([s * 13, 7, 3], [s * 13, 45 + dy, -24], front, link, true);
    strut([s * 15, -5, -4], [s * 11, 33 + dy, 12], rear, link, true); strut([s * 10, 8, -3], [s * 13, 45 + dy, 16], rear, link, true);
    strut([s * 24, 3, 0], [s * (o.shocks?.x ?? 22), o.shocks?.front[0] ?? 63 + dy, o.shocks?.front[1] ?? -56 - z0], front, shock); strut([s * 24, 3, 0], [s * (o.shocks?.x ?? 22), o.shocks?.rear[0] ?? 60 + dy, o.shocks?.rear[1] ?? 53 + z0], rear, shock);
  }
  strut([0, 3, 15], [-1, 41 + dy, -24], front, shaft, true); strut([0, 3, -15], [-1, 41 + dy, 6], rear, shaft, true);
  const rods = (g) => { const p = new Part(g, k); p.rod([0, 0.1, 0], [0, 0.9, 0], 1.9, steel).rod([0, 0, 0], [0, 0.13, 0], 2.4, black).rod([0, 0.87, 0], [0, 1, 0], 2.4, black); p.build(); };
  const stretch = (g, a, b) => { g.position.copy(a); D.copy(b).sub(a); g.scale.set(1, D.length(), 1); g.quaternion.setFromUnitVectors(up, D.normalize()); };
  // One steering servo for each axle that steers, with its horn, drag link and tie rod.
  const steering = [[front, knuckles[0], -1]]; if (o.rearSteer) steering.push([rear, knuckles[1], 1]);
  const gears = steering.map(([at, ks, f]) => {
    const horn = new THREE.Group(); horn.position.set(-f * 6, 53 + dy + L, f * (base + 18)); mm.add(horn);
    const h = new Part(horn, k); h.box(4.6, 15, 1.8, k.white, 0, -8, 0).disc(2.3, 1.8, k.white, 0, -15.5, 0, 'z', 14).disc(1.7, 1.2, steel, 0, 0, f * 1.4, 'z', 12).disc(1, 1.6, steel, 0, -13, f * 1.4, 'z', 10); h.build();
    const tie = new THREE.Group(), drag = new THREE.Group(); mm.add(tie, drag); rods(tie); rods(drag); return { at, ks, f, horn, tie, drag };
  });
  return {
    wheels, wheelAt,
    update(s) {
      front.position.y = axle + s.front_y * 1000; front.rotation.z = s.front_tilt; rear.position.y = axle + s.rear_y * 1000; rear.rotation.z = s.rear_tilt;
      const turn = [s.steer, s.steer * (s.v_rear_steer || 0)]; for (const i of [0, 1]) for (const q of knuckles[i]) q.rotation.y = -turn[i];
      for (const w of wheels) w.rotation.x = -s.wheel_angle;
      front.updateMatrix(); rear.updateMatrix();
      for (const { g, mount, chassis, at, turned } of struts) { A.copy(mount).applyMatrix4(at.matrix); if (turned) stretch(g, chassis, A); else stretch(g, A, chassis); }
      gears.forEach(({ at, ks, f, horn, tie, drag }, i) => {
        horn.rotation.z = -turn[i] * 0.9 * -f; const end = (q, y) => { q.updateMatrix(); return V(-Math.sign(q.position.x), y, f * 14).applyMatrix4(q.matrix).applyMatrix4(at.matrix); };
        stretch(tie, end(ks[0], -3), end(ks[1], -3)); horn.updateMatrix(); stretch(drag, V(0, -13, f).applyMatrix4(horn.matrix), end(ks[f < 0 ? 0 : 1], 2));
      });
    },
  };
}

/** Rails, skid plate, gearbox, motor and steering servo. */
export function chassis(p, k, { base, axle0, rails = true, rear = false, sliders = true, front = -34 }) {
  const { print, black, steel, silver, purple, white, wireBlack } = k, d = axle0 - 31, a = -(base + 9), b = base + 1;
  for (const s of [-1, 1]) { if (rails) p.box(2, 9, b - a, print, s * 14, 51 + d, (a + b) / 2); if (sliders) p.box(13, 3.4, 6 - front, print, s * 32, 40.5 + d, (6 + front) / 2, 0, 0, s * 0.12); const f = Math.max(front, -25); p.box(10, 3, 1 - f, print, s * 21, 37.5 + d, (1 + f) / 2, 0, 0, s * 0.5); }
  p.box(26, 6, 40, print, 0, 35 + d, -4).box(25, 1.6, 30, print, 0, 31.4 + d, -4).box(18, 13, 26, black, 0, 47 + d, -10); for (const z of [-9, 1]) p.add(new THREE.CylinderGeometry(1.6, 1.6, 1, 10), steel, 0, 30.4 + d, z);
  p.rod([9, 47 + d, -2], [9, 47 + d, 26], 7.6, purple, 7.6, 24).rod([9, 47 + d, 26], [9, 47 + d, 30], 3, silver).disc(4, 6, black, 9, 47 + d, 27);
  for (const f of rear ? [-1, 1] : [-1]) { // The servo lies across the nose, its horn pointing down.
    const y = d, z = (q) => f * (base + q), x = (q) => -f * q; p.box(29, 15, 12, black, x(-2), 54 + y, z(6)).box(29, 15, 3, silver, x(-2), 54 + y, z(13)).box(39, 5, 2, silver, x(-2), 55 + y, z(12)).rod([x(6), 53 + y, z(14)], [x(6), 53 + y, z(18.5)], 4.2, white, 3.6, 20);
    for (const q of [-20, 16]) for (const h of [53, 57]) p.disc(0.9, 1, wireBlack, x(q), h + y, z(13.4), 'z', 8);
  }
}
