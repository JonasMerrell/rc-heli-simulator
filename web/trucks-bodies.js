// The bodies of the trucks. Each function fills `p` (a Part that sits on the springs) and returns where the lamps,
// the camera and the extras go. c: { arches: [front, rear], grow (how much bigger the tyres are), base }.
// The shapes of scout, racer and crew follow photos of clear bodies sold for trucks like these, without any badges.
import * as THREE from 'three';
import { V, mix, curve, canvas, sheet, plate, rounded, archAt, cuts, skin, flare, liner, dome, flip, soften, plain } from './trucks-kit.js';

const grown = (pts, d) => { const a = pts.reduce((s, q, i) => { const n = pts[(i + 1) % pts.length]; return s + q[0] * n[1] - n[0] * q[1]; }, 0) > 0 ? 1 : -1; return pts.map((q, i) => { const l = pts[(i + pts.length - 1) % pts.length], n = pts[(i + 1) % pts.length], u = [q[0] - l[0], q[1] - l[1]], v = [n[0] - q[0], n[1] - q[1]], m = Math.hypot(...u) || 1, w = Math.hypot(...v) || 1; let x = u[1] / m + v[1] / w, y = -u[0] / m - v[0] / w; const h = Math.hypot(x, y) || 1, k = d / Math.max(0.5, h / 2); x /= h; y /= h; return [q[0] + a * x * k, q[1] + a * y * k]; }); };
/** Glass in a rubber frame. at(u, v) puts the outline on the body. */
function pane(p, k, outline, at, { frame = k.black, w = 0.8, tint = k.glass, t = 0.7 } = {}) {
  p.add(plate(outline, [], at, 0.3), tint); if (frame) p.add(plate(grown(outline, w), [grown(outline, -0.35)], at, t), frame);
}
const line = (p, k, pts, r = 0.32) => { for (let i = 0; i + 1 < pts.length; i++) p.rod(pts[i], pts[i + 1], r, k.dark, r, 5); };
function lamp(p, k, x, y, z, r, ring = k.black) { p.add(new THREE.TorusGeometry(r * 1.06, r * 0.17, 8, 28), ring, x, y, z - 0.3).disc(r, 0.8, k.silver, x, y, z, 'z', 28).ball(r * 0.95, k.lens, x, y, z - 0.2, 1, 1, 0.42, 20); }
/** A body post with its clip. */
const clip = (p, k, x, y, z) => { p.rod([x, y - 2, z], [x, y + 3, z], 1.1, k.black).wire([[x, y + 1.4, z], [x + 2.4, y + 1.5, z + 0.8], [x + 4.4, y + 1.6, z + 1.8], [x + 4.6, y + 1.6, z + 0.2], [x + 2.4, y + 1.5, z - 0.6], [x - 1, y + 1.4, z - 0.4]], 0.35, k.steel, 16, 5); };
function seat(p, k, x, y, z, mat, s = 1) { p.block(15 * s, 4, 15, 1.4, mat, x, y, z).block(15 * s, 19 * s, 4, 1.6, mat, x, y + 10 * s, z + 8.5, -0.2).block(8 * s, 5, 3.4, 1.3, mat, x, y + 21.5 * s, z + 11).both((o) => p.block(2.6, 5, 13, 1, mat, x + o * 7 * s, y + 2.4, z).block(2.6, 15 * s, 4.4, 1, mat, x + o * 7 * s, y + 10 * s, z + 7.8, -0.2)); }
function wheelAndDash(p, k, x, y, z, w) { p.block(w * 2, 7, 6, 1.4, k.plastic, 0, y, z); for (const [q, r] of [[x - 3, 1.7], [x + 1.4, 1.7], [0, 1.2], [4, 1.2]]) p.disc(r, 0.5, k.white, q, y + 1, z + 3.1, 'z', 14).disc(r * 0.15, 0.7, k.red, q, y + 1, z + 3.2, 'z', 5); p.put(new THREE.TorusGeometry(5, 0.65, 8, 22), k.black, new THREE.Matrix4().makeRotationX(-0.45).setPosition(x, y + 2.5, z + 8)).rod([x, y, z + 2], [x, y + 2.5, z + 8], 0.8, k.black).box(9.4, 1, 0.8, k.black, x, y + 2.5, z + 8, -0.45); }
export function driver(p, k, x, y, z, suit = k.red) {
  p.block(13, 15, 8, 3, suit, x, y + 8, z, -0.16).ball(4, suit, x - 6.4, y + 12.6, z - 0.4).ball(4, suit, x + 6.4, y + 12.6, z - 0.4);
  for (const s of [-1, 1]) p.rod([x + s * 7, y + 12, z - 1], [x + s * 7.6, y + 6.4, z - 7], 2.2, suit, 1.9).ball(2, suit, x + s * 7.6, y + 6.4, z - 7).rod([x + s * 7.6, y + 6.4, z - 7], [x + s * 4, y + 9, z - 13], 1.9, suit, 1.5).ball(1.9, k.black, x + s * 4, y + 9, z - 13.4).rod([x + s * 3.4, y + 1.6, z - 1], [x + s * 4, y + 3, z - 14], 2.8, suit, 2.3).rod([x + s * 3, y + 14.5, z - 4.6], [x + s * 2, y + 2, z - 5.4], 0.8, k.black);
  p.rod([x, y + 14, z], [x, y + 18, z - 0.4], 2.4, k.black).ball(5.6, k.white, x, y + 21, z - 0.6, 0.92, 1.02, 1.08, 20).ball(4.9, k.dark, x, y + 21.2, z - 2, 0.93, 0.6, 1.05, 18).block(7, 3.4, 4, 1.4, k.white, x, y + 17.6, z - 4.4).box(7.6, 0.7, 4.6, k.white, x, y + 24.6, z - 5.4, 0.25).box(1.4, 0.5, 9, suit, x, y + 26.7, z - 0.6);
}
const mirror = (p, k, s, x, y, z, w = 6, h = 8, mat = k.black) => p.rod([s * x, y, z], [s * (x + 5), y + 2, z - 1], 0.8, mat).block(w, h, 2, 0.8, mat, s * (x + 6.5), y + h * 0.35, z - 1, 0, s * 0.2).box(w - 1.4, h - 1.6, 0.3, k.steel, s * (x + 6.5) , y + h * 0.35, z + 0.15, 0, s * 0.2);
const handle = (p, k, s, x, y, z, mat = k.black) => p.block(1.2, 1.5, 5.6, 0.5, mat, s * (x + 0.7), y, z).box(0.5, 2.2, 2.4, k.dark, s * x, y, z + 1);
/** A wall of cloth with soft folds. */
const curtain = (p, mat, at, w, h) => p.add(sheet(24, 1, (i, j) => at((i / 24) * w, j * h, Math.sin((i / 24) * w * 1.5) * 0.7), { t: 0.3 }), mat);

// ---- The owner's pickup: sage green cab with a white roof and a caged bed with the battery in it -----------
export function pickup(p, k, c) {
  const { paint: green, inner: greenIn, roof, black, trim, print, plastic, silver, steel, glass, lens, wireBlack, red, orange, white, yellow } = k, g0 = c.trim;
  p.side([[-86, 64], [-86, 77], [-83, 79.5], [-34, 86.5], [-33, 64]], (y, z) => 29.5 + (z + 86) * 0.04, green, 2);
  p.side([[-84, 77], [-83, 80.6], [-37, 87.7], [-36, 80]], (y, z) => 17 + (z + 86) * 0.03, green, 1.2);
  // Wings: flat tops over the front wheels, falling back to the sill.
  for (const s of [-1, 1]) {
    const w = new THREE.Shape([[-84, 66.5], [-80, 70.5], [-55, 70], [-46 + g0 * 0.7, 65 + g0 * 0.5], [-33, 47 + g0 * 3], [-31, 44 + g0 * 3], [-34 + g0 * 0.3, 44 + g0 * 3], [-49 + g0 * 0.8, 62 + g0 * 0.7], [-57, 67], [-79, 67.4]].map(([z, y]) => new THREE.Vector2(z, y + g0 * 0.9)));
    const g = new THREE.ExtrudeGeometry(w, { depth: 10, bevelEnabled: true, bevelSize: 0.6, bevelThickness: 0.6, bevelSegments: 2 }), q = g.attributes.position;
    for (let i = 0; i < q.count; i++) { const z = q.getX(i), y = q.getY(i), t = q.getZ(i); q.setXYZ(i, s * (28.5 + t * (z < -76 ? Math.max(0.35, (z + 88) / 12) : z > -44 ? Math.max(0.42, 1 - (z + 44) / 20) : 1)), y, z); }
    if (s > 0) flip(g); p.add(soften(g), green);
    // Louvres on the hood and behind the wheel, hinges and catches.
    for (let i = 0; i < 11; i++) p.box(9, 0.5, 0.75, greenIn, s * 22.5, 84.6 - i * 0.18, -45 - i * 1.35, -0.14);
    for (let i = 0; i < 4; i++) p.box(0.6, 0.9, 6.5, greenIn, s * 32, 77 - i * 2.1, -43 + i * 0.4);
    p.box(2, 1.2, 7, black, s * 16.5, 87.6, -39, -0.14).box(1.6, 1.4, 4, black, s * 14, 86.2, -55, -0.14).box(1, 1, 6, black, s * 14, 85, -62, -0.14).box(3.6, 0.9, 1, black, s * 14, 84.6, -64.6, -0.14).box(3, 0.9, 1, black, s * 14, 85.4, -59.4, -0.14);
  }
  const pill = (w, h) => { const r = h / 2, q = new THREE.Shape(); q.moveTo(-w / 2 + r, -r); q.lineTo(w / 2 - r, -r); q.absarc(w / 2 - r, 0, r, -Math.PI / 2, Math.PI / 2); q.lineTo(-w / 2 + r, r); q.absarc(-w / 2 + r, 0, r, Math.PI / 2, Math.PI * 1.5); return q; };
  p.add(new THREE.ExtrudeGeometry(pill(51, 13), { depth: 1.2, bevelSize: 0.5, bevelThickness: 0.5, bevelSegments: 2 }), black, 0, 70.6, -87.6).add(new THREE.ExtrudeGeometry(new THREE.Shape([V(-13, -3.8, 0), V(13, -3.8, 0), V(13, 3.8, 0), V(-13, 3.8, 0)]), { depth: 0.5, bevelEnabled: false }), plastic, 0, 70.6, -88.6);
  for (const s of [-1, 1]) p.add(new THREE.TorusGeometry(4.9, 0.8, 8, 28), black, s * 19, 70.6, -88.4).add(new THREE.CylinderGeometry(4.6, 4.6, 0.8, 28).rotateX(Math.PI / 2), silver, s * 19, 70.6, -88).add(new THREE.SphereGeometry(4.4, 20, 12).scale(1, 1, 0.45), lens, s * 19, 70.6, -88.2);
  // Cab: tub with doors, pillars, glass and roof.
  p.side([[-34 + g0 * 0.9, 45 + g0], [-36 + g0 * 0.6, 60 + g0], [-34, 81], [16, 81], [16, 43], [-30 + g0, 43]], (y) => 33 + Math.min(0, (y - 78) * 0.02), green, 1.4);
  const seam = (a, b, s) => p.rod([s * 33.2, a[1], a[0]], [s * 33.2, b[1], b[0]], 0.32, greenIn, 0.32, 5);
  for (const s of [-1, 1]) {
    const door = [[-31, 80], [-31, 54], [-28, 50.5], [-3, 50.5], [0, 54], [0, 80]]; for (let i = 0; i + 1 < door.length; i++) seam(door[i], door[i + 1], s);
    seam([-31, 73], [-1, 73], s); seam([-31, 70.5], [-1, 70.5], s); seam([4, 80], [4, 68], s); seam([4, 68], [14, 68], s);
    p.box(1.2, 2.6, 5, green, s * 33.4, 71.8, -4.5); for (const y of [56, 74]) p.box(1.6, 3, 4, green, s * 33.4, y, -32.5);
    const P = (z, y) => [s * (32.4 - (y - 80) * 0.045), y, z]; // Pillars lean in towards the roof.
    p.rod(P(-34, 80), P(-29, 103.5), 1.5, green).rod(P(1.5, 80), P(1.5, 103.5), 1.7, green).rod(P(4.5, 80), P(4.5, 103.5), 1.7, green).rod(P(15, 80), P(14.5, 103.5), 1.7, green).rod(P(-30, 102.6), P(14, 102.6), 1.3, green);
    for (const [o, x] of [[[[-33, 81], [-28.6, 102], [0.5, 102], [0.5, 81]], 31.6], [[[6, 83], [6, 101], [13.4, 101], [13.4, 83]], 31.8]]) p.add(new THREE.ExtrudeGeometry(new THREE.Shape(o.map(([z, y]) => new THREE.Vector2(-z, y))), { depth: 0.4, bevelEnabled: false }).rotateY(Math.PI / 2), glass, s * x - 0.2, 0, 0);
    p.rod([s * 33, 79, -30], [s * 38.5, 80, -31], 0.9, black).rod([s * 38.5, 80, -31], [s * 39.5, 86, -31], 0.8, black).box(6, 9.5, 1.6, black, s * 40, 89, -31, 0, s * 0.2);
  }
  p.rod([-31.5, 81, -34], [31.5, 81, -34], 1.5, green).rod([-30.5, 102.6, -29], [30.5, 102.6, -29], 1.4, green).box(60, 21, 0.5, glass, 0, 91.7, -31.7, 0.22).box(63, 20, 1, green, 0, 71.5, 15.6).box(60, 20, 0.5, glass, 0, 92, 14.8);
  p.side([[-37.5, 103.6], [-36, 106.6], [-31, 108.4], [13, 108.4], [18.5, 106.8], [19.5, 103.6]], (y) => 34.6 - (y - 103.6) * (y - 103.6) * 0.09, roof, 1.4);
  electronics(p, k, -8);
  // Bed: panels with raised braces inside a round-tube cage.
  const wide = (z) => 32 - Math.max(0, z - 20) * 0.075, lift = g0 * 0.8;
  for (const s of [-1, 1]) {
    const X = (z, o = 0) => s * (wide(z) + o);
    p.tube([[X(18), 43, 18], [X(18), 101, 18], [s * 27, 106, 18.5]], 1.9, trim).tube([[X(19), 69, 19], [X(92), 69, 92]], 1.7, trim).tube([[X(19), 47, 19], [X(40 - lift), 47, 40 - lift], [X(54 - lift), 57 + lift * 0.4, 54 - lift], [X(91), 57 + lift * 0.4, 91], [X(92), 69, 92]], 1.6, trim);
    const panel = new THREE.Shape([[19, 47], [40 - lift, 47], [54 - lift, 57 + lift * 0.4], [91, 57 + lift * 0.4], [91, 69], [19, 69]].map(([z, y]) => new THREE.Vector2(-z, y)));
    const g = new THREE.ExtrudeGeometry(panel, { depth: 1, bevelEnabled: false }).rotateY(Math.PI / 2), q = g.attributes.position; for (let i = 0; i < q.count; i++) q.setX(i, X(q.getZ(i), -0.8) + q.getX(i) * 0.6); p.add(g, plastic);
    for (const [a, b] of [[22, 46], [50, 68], [68, 89]]) p.rod([X(a, 0.3), 58, a], [X(b, 0.3), 68, b], 0.7, trim).rod([X(a, 0.3), 68, a], [X(b, 0.3), 58, b], 0.7, trim).rod([X(b + 1, 0.3), 57, b + 1], [X(b + 1, 0.3), 69, b + 1], 0.7, trim);
    p.tube([[s * 17, 105.5, 19], [s * 16.5, 102, 31], [s * 14.5, 72, 88], [s * 14.5, 69, 91]], 1.7, trim);
    for (const [y, z] of [[69, 92], [57, 91]]) p.add(new THREE.SphereGeometry(1.2, 8, 6), steel, X(z, 1.4), y, z);
    p.box(9, 3.4, 1.2, trim, s * 14, 63, 93.4).disc(1.3, 1.6, steel, s * 14, 63, 94, 'z', 10);
  }
  p.tube([[-27, 106, 18.5], [27, 106, 18.5]], 1.9, trim).tube([[-26.6, 69, 92], [26.6, 69, 92]], 1.7, trim).tube([[-16.4, 100, 33], [16.4, 100, 33]], 1.5, trim).tube([[-15, 78, 77], [15, 78, 77]], 1.5, trim).rod([-16.2, 99, 35], [14.9, 76, 81], 1.5, trim).rod([16.2, 99, 35], [-14.9, 76, 81], 1.5, trim);
  p.box(53, 12, 1.4, plastic, 0, 63, 92).tube([[-26, 57, 92.5], [-15, 57, 93], [-12, 54.5, 93], [12, 54.5, 93], [15, 57, 93], [26, 57, 92.5]], 1.5, trim).box(44, 1.2, 66, print, 0, 53, 56);
  battery(p, k, 1, 63, 53, 0.06);
  p.wire([[8, 66, 82], [14, 74, 74], [15, 75, 50], [12, 73, 30], [8, 76, 20]], 1, red).wire([[-6, 66, 82], [-12, 73, 72], [-12, 74, 52], [-9, 72, 34], [-4, 74, 20]], 1, wireBlack);
  p.wire([[20, 60, 24], [25, 72, 27], [28, 80, 36], [32, 84, 44]], 1.4, red).wire([[18, 60, 25], [23, 70, 29], [26, 78, 38], [31, 81, 45]], 1.4, wireBlack).box(5, 8, 10, yellow, 34, 86, 50, -0.5, 0.4);
  return { lamp: [0, 70.6, -90], mount: [0, 97, -40], rack: { y: 108.4, z: -9, x: 30, l: 24 }, bar: { y: 107.6, z: -33.5, x: 26 }, spare: { at: [0, 98, 67], lean: 0.48, legs: [[14.8, 78, 78], [16, 95, 46]] }, snorkel: { from: [33, 78, -44], foot: [36, 82, -35.5], top: [34.4, 108, -29.5] }, bumper: { y: 52, z: -92 } };
}

/** The speed controller, the receiver and a heap of wires. */
export function electronics(p, k, z, y = 0, w = 1) {
  const { print, black, wireBlack, red, orange, white, yellow } = k;
  p.box(46 * w, 24, 34, print, 0, 68 + y, z).box(30 * w, 7, 22, black, 2, 84 + y, z - 2, 0.1, 0.1).box(16 * w, 6, 12, wireBlack, -17 * w, 85 + y, z + 10, 0, 0.4);
  for (const [m, n] of [[red, 3], [wireBlack, 5], [orange, 7], [white, 11], [red, 13], [yellow, 17], [wireBlack, 19], [orange, 23]]) { const r = (i) => Math.sin(n * 12.9 + i * 78.2) * 0.5; p.wire([[-22 + r(1) * 8, 82, 2 + r(2) * 14], [-10 + r(3) * 14, 90 + r(4) * 7, -14 + r(5) * 8], [r(6) * 20, 93 + r(7) * 6, r(8) * 16], [14 + r(9) * 12, 89 + r(10) * 6, -12 + r(11) * 10], [22 + r(12) * 6, 82, 8 + r(13) * 12]].map(([a, b, q]) => [a * w, b + y, q + z]), 0.95, m); }
}

/** The battery in its printed wrap. */
export function battery(p, k, x, y, z, turn = 0) {
  const wrap = k.std('#fff', 0.35, { map: canvas(512, 160, (g, w, h) => {
    g.fillStyle = '#d9cf1c'; g.fillRect(0, 0, w, h); g.fillStyle = '#1b1b18'; g.fillRect(0, 0, w, 14); g.fillRect(0, h - 14, w, 14); g.fillStyle = '#b9b9b4'; g.fillRect(0, 14, 40, h - 28);
    g.font = 'italic 900 74px "Barlow Semi Condensed", sans-serif'; g.lineWidth = 9; g.strokeStyle = '#161613'; g.strokeText('R-LINE', 54, 104); g.fillStyle = '#f3f1e4'; g.fillText('R-LINE', 54, 104); g.fillStyle = '#161613'; g.font = '700 40px "Barlow Semi Condensed", sans-serif'; g.fillText('550mAh', 330, 74); g.fillText('95C  7.4V', 330, 118);
  }) }), M = new THREE.Matrix4().makeRotationY(turn).setPosition(x, y, z);
  const top = new THREE.PlaneGeometry(20, 58).rotateX(-Math.PI / 2).translate(0, 8.52, 0); top.attributes.uv.setXY(0, 0, 0); top.attributes.uv.setXY(1, 0, 1); top.attributes.uv.setXY(2, 1, 0); top.attributes.uv.setXY(3, 1, 1);
  p.put(top, wrap, M); p.put(new THREE.BoxGeometry(20, 17, 57.6), k.silver, M); for (const e of [-1, 1]) p.put(new THREE.BoxGeometry(19.8, 16.8, 0.4).translate(0, 0, e * 28.9), k.wireBlack, M);
}

// ---- Desert racer: a long pickup with wide wings, cut high over the wheels ------------------------------------
export function racer(p, k, c) {
  const { paint, black, trim, steel, silver, print, plastic, dark } = k, [F, R] = c.arches, Z0 = -107, Z1 = 108;
  const wide = curve([[Z0, 39], [-98, 46], [-82, 50.5], [-60, 48.5], [-40, 42.5], [-28, 41.5], [22, 41.5], [38, 44], [62, 50], [84, 51.5], [Z1, 47.5]]), topY = curve([[Z0, 75], [-98, 79], [-80, 81.5], [-40, 83], [Z1, 84.5]]), hood = curve([[Z0, 77.5], [-96, 81.5], [-70, 84.5], [-34, 88]]);
  const sill = curve([[-60, 60], [-40, 42], [26, 42], [44, 46], [104, 60]]), X = (y, z) => wide(z) - Math.max(0, 62 - y) * 0.09 - Math.max(0, y - 74) * 0.12;
  const front = [F, { z: -108, y: 67, rz: 13, ry: 0.01, p: 40 }]; // The nose is cut off level.
  const zf = cuts(Z0, -34.4, [F], 3);
  for (const g of skin(zf, (z) => [[X(42, z), Math.min(sill(z), 67)], [X(58, z), 60], [X(70, z), 70], [X(topY(z), z) + 0.6, topY(z), 5], [wide(z) - 15, topY(z) + 1.2, 5], [16, hood(z), 6], [0, hood(z) + 0.4]], front, { across: true, core: [0, 40] })) p.add(g, paint);
  // Raised middle of the hood with a scoop.
  p.add(sheet(14, 10, (i, j) => { const z = mix(-88, -40, i / 14), u = (j / 10) * 2 - 1, e = Math.min(1, (1 - Math.abs(u)) * 5) * Math.min(1, (i / 14) * 6), w = mix(9, 13, i / 14); return [u * w, hood(z) + 0.2 + 1.9 * Math.sin(e * Math.PI / 2), z]; }, { t: 0.6, core: [0, 40] }), paint);
  p.add(plate(rounded([[-10, 0], [10, 0], [10, 2.6], [-10, 2.6]], 1), [], (u, v) => [u, hood(-60) + 2 + v, -60 - v * 0.2], 0.8), dark).side([[-60.5, hood(-60) + 1], [-60, hood(-60) + 5], [-46, hood(-46) + 2.6], [-46, hood(-46)]], () => 11.5, paint, 0.8);
  for (const s of [-1, 1]) clip(p, k, s * 26, hood(-88) - 1, -90);
  // Doors and bed sides.
  for (const g of skin(cuts(-33.8, 24, [F], 4), (z) => [[X(42, z), 42], [X(58, z), 58], [X(66, z) + 0.7, 66, 1.5], [X(83, z), 83, 2.5], [36, 85]], [F])) p.add(g, paint);
  for (const g of skin(cuts(24.6, Z1, [R], 4), (z) => [[X(44, z), sill(z)], [X(58, z), 60], [X(67, z) + 0.7, 68, 1.5], [X(84, z) + 0.6, topY(z), 3], [wide(z) - 11, topY(z) + 0.2]], [R])) p.add(g, paint);
  for (const s of [-1, 1]) {
    p.add(flare(F, X, [[-0.4, -0.8], [-0.4, 1.7], [2.2, 2], [4.2, -0.3]], s, { z0: Z0 + 0.5, to: 0.97, floor: 42 }), paint).add(flare(R, X, [[-0.4, -0.8], [-0.4, 1.7], [2.2, 2], [4.4, -0.3]], s, { from: 0.03, z1: Z1 - 0.5, floor: 44 }), paint).add(liner(F, X, 27, s, { floor: 44, z0: Z0 + 2 }), print).add(liner(R, X, 27, s, { floor: 46, z1: Z1 - 2 }), print);
    p.add(plate([[24.6, 72], [Z1, 72], [Z1, 84], [24.6, 84]], [], (z, y) => [s * (wide(z) - 11), y, z], 0.8), k.inner);
    line(p, k, [[s * X(80, -31), 82.6, -30], [s * (X(60, -31) + 0.1), 60, -30], [s * (X(47, -31) + 0.1), 46, -28], [s * (X(47, 15) + 0.1), 46, 14], [s * (X(66, 17) + 0.75), 66, 17], [s * X(80, 17), 82.6, 17]]);
    handle(p, k, s, X(75, 12) + 0.1, 75, 11); mirror(p, k, s, 40, 85, -22, 6, 7);
    p.box(0.6, 3, 10, k.amber, s * (X(75, -92) + 0.1), 75, -92, 0, s * 0.26);
  }
  // Cab with a chopped roof.
  const zA = -34, yb = 84.4, yt = 107, lean = (y) => 39.6 - (y - yb) * 0.25, foot = (y) => mix(zA, -12.5, (y - yb) / (yt - yb)), back = (y) => mix(25.5, 20.5, (y - yb) / (yt - yb));
  const win = rounded([[foot(86.4) + 4.4, 86.4], [foot(105) + 3.4, 105], [14, 105], [16.2, 86.4]], 1.6, 3);
  for (const s of [-1, 1]) {
    const at = (z, y) => [s * lean(y), y, z]; p.add(plate([[zA, yb - 1.5], [foot(yt), yt], [back(yt), yt], [25.5, yb - 1.5]], [win], at, 1), paint); pane(p, k, win, (z, y) => [s * (lean(y) + 0.1), y, z]); p.rod(at(foot(86.4) + 11.5, 86.4), at(foot(105) + 9, 105), 0.6, k.black);
  }
  const wind = rounded([[-35.4, 86.2], [35.4, 86.2], [31.4, 105.4], [-31.4, 105.4]], 2.4), rearWin = rounded([[-30, 88], [30, 88], [28, 104], [-28, 104]], 2.4);
  p.add(plate([[-lean(yb - 1), yb - 1], [lean(yb - 1), yb - 1], [lean(yt), yt], [-lean(yt), yt]], [wind], (x, y) => [x, y, foot(y)], 1), paint); pane(p, k, wind, (x, y) => [x, y, foot(y) - 0.25]);
  p.add(plate([[-lean(yb - 6), 72], [lean(yb - 6), 72], [lean(yb), yb], [lean(yt), yt], [-lean(yt), yt], [-lean(yb), yb]], [rearWin], (x, y) => [x, y, back(y)], 1), paint); pane(p, k, rearWin, (x, y) => [x, y, back(y) + 0.3]);
  p.add(dome(-15.5, 23, () => 35.2, 110.2, { drop: 4.6, edge: 0.14, crown: 0.9 }), k.roof);
  p.box(66, 0.8, 5, black, 0, 86.3, -37.6, -0.1); for (const s of [-1, 1]) p.rod([s * 8 - 6, 87.6, -36.4], [s * 8 + 9, 95, -25.6], 0.45, black);
  // Nose: a slim grille between square lamps, over a skid plate and tubes.
  p.add(plate(rounded([[-39, 67], [-26, 61], [26, 61], [39, 67], [38.6, 74], [30, 77.6], [-30, 77.6], [-38.6, 74]], 1.6, 3), [], (x, y) => [x, y, Z0 - 0.1 + Math.abs(x) * 0.02], 1.4), paint);
  p.add(plate(rounded([[-24, 63], [24, 63], [24, 74.6], [-24, 74.6]], 1.2, 3), [], (x, y) => [x, y, Z0 - 1.6], 0.8), dark); for (let i = 0; i < 6; i++) p.box(47, 0.7, 1.2, i % 5 ? black : silver, 0, 63.8 + i * 2.05, Z0 - 2);
  for (const s of [-1, 1]) { p.block(11.4, 9.6, 2, 0.8, black, s * 31, 71.6, Z0 - 0.8); lamp(p, k, s * 31, 71.8, Z0 - 1.6, 4.1, silver); }
  if (!k.b.bumper) {
    const z = Z0 - 5, y = 63; p.tube([[-26, y + 2, z + 5], [-21, y, z], [21, y, z], [26, y + 2, z + 5]], 1.4, trim).tube([[-21, y, z], [-14, 73.5, z - 0.5], [14, 73.5, z - 0.5], [21, y, z]], 1.3, trim);
    p.add(plate(rounded([[-19, 0], [19, 0], [10, -19], [-10, -19]], 1), [[-9, -7], [0, -7], [9, -7], [-4.5, -13], [4.5, -13]].map(([x, v]) => Array.from({ length: 12 }, (_, i) => [x + 2.1 * Math.cos(i * 0.5236), v + 2.1 * Math.sin(i * 0.5236)])), (u, v) => [u, y - 2 + v, z - v * 0.55], 0.9), silver);
    for (const s of [-1, 1]) p.rod([s * 12, y, z], [s * 13, 56, -92], 1.3, trim);
  }
  // Tail: gate, lamps, and the inside of the bed.
  p.add(plate(rounded([[-47, 61], [47, 61], [47.4, 80], [46, 84.6], [-46, 84.6], [-47.4, 80]], 1.4, 3), [], (x, y) => [x, y, Z1 - 0.8], 1.2), paint).add(plate(rounded([[-33, 65], [33, 65], [33, 80], [-33, 80]], 1.6, 3), [rounded([[-32, 66], [32, 66], [32, 79], [-32, 79]], 1.4, 3)], (x, y) => [x, y, Z1 + 0.4], 0.5), k.inner).block(12, 2.2, 1.4, 0.5, black, 0, 81, Z1 + 0.6);
  for (const s of [-1, 1]) p.block(5, 13, 1.6, 0.6, k.tail, s * 41, 72.5, Z1 + 0.7).box(4, 2.6, 0.5, k.white, s * 41, 69, Z1 + 1.6);
  p.add(plate([[-36, 25], [36, 25], [36, 106], [-36, 106]], [[[14, 60], [35.4, 60], [35.4, 105], [14, 105]], [[-35.4, 60], [-14, 60], [-14, 105], [-35.4, 105]]], (x, z) => [x, 71, z], 1), print); for (let i = 0; i < 9; i++) p.box(1.2, 0.8, 34, black, -28 + i * 7, 71.9, 42);
  p.block(24, 13, 16, 1.4, silver, 0, 78.6, 40).disc(3.4, 1.4, black, 5, 85.6, 40, 'y', 18).both((s) => p.box(2, 13.4, 16.6, black, s * 8, 78.6, 40)); battery(p, k, 0, 64, 74);
  // Bed cage: tall hoop behind the cab, legs running back beside the long shocks.
  for (const s of [-1, 1]) p.tube([[s * 31, 71, 28], [s * 30, 105, 28], [s * 24, 109, 28]], 1.7, trim).tube([[s * 29.6, 104, 28.5], [s * 27, 91, 66], [s * 26, 71, 103]], 1.6, trim).tube([[s * 27, 91, 66], [s * 28, 71, 62]], 1.5, trim).rod([s * 30, 88, 28], [s * 27, 91, 66], 1.3, trim);
  p.tube([[-24, 109, 28], [24, 109, 28]], 1.7, trim).tube([[-27, 91, 66], [27, 91, 66]], 1.6, trim).rod([-30, 72, 28], [29.6, 104, 28], 1.3, trim).rod([30, 72, 28], [-29.6, 104, 28], 1.3, trim).rod([-29.4, 103.4, 30], [26.8, 91.4, 65], 1.3, trim).rod([29.4, 103.4, 30], [-26.8, 91.4, 65], 1.3, trim);
  if (!k.b.lightbar) for (const x of [-15, 0, 15]) { p.rod([x, 109, -9], [x, 112, -11], 1, black).disc(4.4, 4, black, x, 115, -12, 'z', 20, 3); lamp(p, k, x, 115, -14.2, 3.9); }
  // Inside.
  p.box(70, 1.2, 52, print, 0, 62, -4).box(70, 24, 1, print, 0, 74, -33); wheelAndDash(p, k, -16, 84, -25, 34); for (const s of [-1, 1]) seat(p, k, s * 16, 70, -2, s < 0 ? k.red : k.cloth, 1); driver(p, k, -16, 72, 0, k.orange);
  for (const s of [-1, 1]) p.tube([[s * 33, 63, 14], [s * 31, 104, 14]], 1.2, trim); p.tube([[-31, 104, 14], [31, 104, 14]], 1.2, trim);
  return { lamp: [0, 70.4, -110], mount: [0, 97, -46], rack: { y: 110.8, z: 4, x: 29, l: 18 }, bar: { y: 109.6, z: -12, x: 27 }, spare: { at: [0, 97, 82], lean: 0.49, legs: [[26.4, 82.6, 81], [26.8, 88, 71]] }, snorkel: { from: [41, 81, -46], foot: [41.6, 85.4, -35], top: [36.4, 110, -13] }, bumper: { y: 55, z: -111 } };
}

// ---- Scout and crew: a narrow hood between separate wings, and a tub ---------------------------------------------
function hoodAndTub(p, k, c, o) {
  const { paint, black } = k, [F, R] = c.arches, { z0, cowl, tubEnd, hoodHalf, hoodTop, hoodLow, half, sill, belt } = o;
  for (const g of skin(cuts(z0, cowl, [], 3), (z) => { const w = hoodHalf(z), y = hoodTop(z); return [[w - 0.6, hoodLow], [w, y - 9], [w - 0.4, y - 3.4, 4], [w - 5, y - 0.4, 4], [0, y + 0.7]]; }, [], { across: true, core: [0, 40] })) p.add(g, paint);
  const X = (y) => half - Math.max(0, 58 - y) * 0.06 - Math.max(0, y - 70) * 0.05;
  for (const g of skin(cuts(cowl + 0.4, tubEnd, [F, R], 4), (z) => [[X(sill), sill], [X(58), 58], [X(70), 70], [X(belt), belt, 2.6], [half - 5, belt + 0.6]], [F, R])) p.add(g, paint);
  p.add(plate([[-half + 0.8, sill + 6 + c.trim * 2.4], [half - 0.8, sill + 6 + c.trim * 2.4], [half - 1.4, belt], [-half + 1.4, belt]], [], (x, y) => [x, y, cowl + 1], 1), paint);
  return X;
}
/** A wing standing out over a front wheel: path of its top [z, y], from x0 to x1, with the outer edge turned down. */
function wing(p, mat, s, path, x0, x1, down = 4) {
  const w = rounded(path, 5, 4), at = (i, j) => { const [z, y] = w[i], e = Math.min(1, 0.1 + 0.3 * Math.min(i, w.length - 1 - i)), q = [[x0, 0], [mix(x0, x1, 0.5), 0.4], [x1 - 2.2, 0.2], [x1 - 0.6, -0.6], [x1, -Math.min(2, down * e)], [x1 + 0.2, -down * e]][j]; return [s * q[0], y + q[1], z]; };
  p.add(sheet(w.length - 1, 5, at, { t: 1, core: [0, 30] }), mat);
}

export function scout(p, k, c) {
  const { paint, black, trim, steel, silver, dark, print, plastic, cloth } = k, [F, R] = c.arches, g = c.trim;
  const hoodTop = curve([[-74, 77], [-68, 79], [-27, 82]]), half = 38, belt = 77, cowl = -26;
  const X = hoodAndTub(p, k, c, { z0: -73, cowl, tubEnd: 73, hoodHalf: (z) => mix(24.6, 28.6, (z + 73) / 47), hoodTop, hoodLow: 64, half, sill: 41, belt });
  for (const s of [-1, 1]) {
    wing(p, paint, s, [[-76.5, 68.4 + g * 0.3], [-74.5, 71 + g * 0.3], [-36, 71.4 + g * 0.3], [-26, 60 + g]], 24, 46.5, 4.2);
    p.add(plate([[-73, 65], [-73, 70.6], [-26, 71], [-26, 63]], [], (z, y) => [s * (24.2 + (z + 73) * 0.02), y, z], 0.8), k.inner);
    p.add(flare(R, X, [[-0.3, -0.8], [-0.3, 7.6], [1.4, 8.4], [3.4, 8.2], [5.4, -0.3]], s, { from: 0.02, z1: 74, floor: 41 }), paint).add(liner(R, X, 26, s, { floor: 44, z1: 71 }), print);
    line(p, k, [[s * (X(74) + 0.1), 76, -20], [s * (X(58) + 0.15), 52, -20], [s * (X(47) + 0.15), 46, -17], [s * (X(47) + 0.15), 46, 9 - g], [s * (X(58) + 0.15), 52, 13 - g], [s * (X(74) + 0.1), 76, 13]]);
    for (const y of [52, 70]) p.block(1.6, 3, 5, 0.5, paint, s * (X(y) + 0.6), y, -20.6).rod([s * (X(y) + 1.6), y - 2, -20.4], [s * (X(y) + 1.6), y + 2, -20.4], 0.6, steel, 0.6, 6);
    handle(p, k, s, X(70), 70, 8.5); mirror(p, k, s, 36, 79, -23, 6, 6);
    p.block(1.6, 1.4, 10, 0.5, black, s * 28.4, 76, -40).rod([s * 28.6, 74, -58], [s * 27, 80, -58], 0.9, black).box(2.4, 1.8, 3.4, black, s * 26.6, 80.6, -58); // Hood catches.
    for (let i = 0; i < 5; i++) p.box(0.8, 5, 1.2, k.inner, s * (hoodSide(-46 + i * 3.4)), 71.5, -46 + i * 3.4, 0, s * 0.3);
    p.disc(2.4, 1, k.tail, s * 30, 66, 74.4, 'z', 18).disc(1.7, 1, k.amber, s * 30, 60.4, 74.4, 'z', 16).disc(2.8, 0.6, black, s * 30, 66, 74, 'z', 18);
    p.disc(1.7, 1.2, k.amber, s * 38, 71.8 + g * 0.3, -70, 'y', 14);
  }
  function hoodSide(z) { return mix(24.6, 28.6, (z + 73) / 47) + 0.3; }
  // Face: a white panel round the lamps, with the radiator behind its slot.
  p.add(plate(rounded([[-20, 56], [20, 56], [22, 62], [25, 65], [25, 76], [20, 79], [-20, 79], [-25, 76], [-25, 65], [-22, 62]], 2), [], (x, y) => [x, y, -73.4], 1.6), paint);
  p.add(plate(rounded([[-23, 61.6], [23, 61.6], [23, 75], [-23, 75]], 5.2, 6), [], (x, y) => [x, y, -75], 1), k.white).add(plate(rounded([[-9.6, 63.6], [9.6, 63.6], [9.6, 73], [-9.6, 73]], 1), [], (x, y) => [x, y, -76], 0.5), dark);
  for (let i = 0; i < 7; i++) p.box(0.7, 9, 0.8, black, -8.4 + i * 2.8, 68.3, -76.8); for (const s of [-1, 1]) { lamp(p, k, s * 16.2, 68.3, -76.4, 4.5, silver); p.block(9, 1.6, 0.8, 0.4, dark, s * 7, 58.8, -75.2); clip(p, k, s * 17, 79, -62); }
  if (!k.b.bumper) { p.block(34, 6, 5, 1.2, black, 0, 53.5, -80); for (const x of [-12, -4, 4, 12]) p.disc(1.4, 0.8, dark, x, 53.5, -82.6, 'z', 12); for (const s of [-1, 1]) p.box(3, 5, 12, black, s * 11, 53, -73); }
  // Folding windscreen on its hinges.
  const wx = (y) => 34 - (y - belt) * 0.06, wz = (y) => mix(-25, -19.4, (y - belt) / 24), glassHole = rounded([[-31, 80.6], [31, 80.6], [30, 98.4], [-30, 98.4]], 1.6, 3);
  p.add(plate(rounded([[-wx(belt), belt], [wx(belt), belt], [wx(101), 101], [-wx(101), 101]], 2, 3), [glassHole], (x, y) => [x, y, wz(y)], 1.8), paint); pane(p, k, glassHole, (x, y) => [x, y, wz(y) - 0.6]); p.rod([0, 80, wz(80) - 0.6], [0, 99, wz(99) - 0.6], 0.6, black);
  for (const s of [-1, 1]) p.block(4, 3.4, 3.4, 0.6, black, s * 27, 78, -27).rod([s * 14 - 7, 82, wz(82) - 1.6], [s * 14 + 4, 92, wz(92) - 1.6], 0.4, black).rod([s * 33.4, 90, wz(90)], [s * 35, 79, -12], 0.7, steel);
  // Roll cage, and a cloth top strapped over the seats.
  const hz = 13; for (const s of [-1, 1]) p.tube([[s * 33.6, 76, -16], [s * 31, 99, -12], [s * 30.4, 102.4, -8], [s * 30, 103, hz]], 1.6, trim).tube([[s * 33.8, 45, hz + 1], [s * 33.4, 78, hz + 1], [s * 30, 103, hz]], 1.7, trim).tube([[s * 30, 103, hz], [s * 28.6, 99, 36], [s * 32.6, 76, 63]], 1.6, trim).rod([s * 33.4, 79, hz + 1], [s * 30.4, 90, 47], 1.2, trim);
  p.tube([[-30.4, 102.4, -8], [30.4, 102.4, -8]], 1.6, trim).tube([[-30, 103, hz], [30, 103, hz]], 1.7, trim).tube([[-28.6, 99, 36], [28.6, 99, 36]], 1.6, trim).rod([-29, 99, 36], [29.6, 102.6, 14], 1.2, trim).rod([-33, 80, hz + 1], [30, 101, hz + 1], 1.2, trim);
  p.add(sheet(16, 14, (i, j) => { const u = (j / 14) * 2 - 1, z = mix(-20, hz + 2, i / 16), e = Math.max(0, Math.abs(u) - 0.86) / 0.14; return [u * 32.6, 105 + 0.6 * (1 - u * u) - 3.4 * e * e - 0.5 * Math.cos((i / 16) * Math.PI * 4) - (i === 16 || i === 0 ? 1 : 0), z]; }, { t: 0.7, core: [0, 60] }), k.roof);
  for (const s of [-1, 1]) for (const z of [-7, 11]) p.box(0.7, 4.4, 1.6, black, s * 32.6, 101.4, z);
  // Inside: floor, two seats, dash, levers, a bench of boxes behind.
  p.box(68, 1.4, 84, print, 0, 55, 28).box(66, 22, 1, print, 0, 66, 72); wheelAndDash(p, k, -15, 78, -19, 34); for (const s of [-1, 1]) { seat(p, k, s * 15, 63, 1, plain('#5b4632', 0.85)); p.box(6, 12, 4, print, s * 14, 58, 4).block(12, 14, 34, 1.4, k.inner, s * 29, 62, 54); }
  p.rod([1, 60, -8], [3, 74, -5], 0.7, steel).ball(1.6, black, 3, 74.6, -5).rod([-3, 60, -6], [-4, 71, -4], 0.6, steel).ball(1.3, k.red, -4, 71.6, -4); battery(p, k, 0, 64.6, 40);
  p.block(20, 10, 11, 0.9, k.red, -12, 78, 62).box(20.4, 0.8, 11.4, k.dark, -12, 80, 62).block(6, 1.4, 1.4, 0.5, steel, -12, 84, 62).block(12, 13, 5.4, 1.4, plain('#5a6340', 0.6), 12, 79, 60).block(12, 13, 5.4, 1.4, plain('#5a6340', 0.6), 12, 79, 66.4).disc(1.5, 2, black, 15, 86.4, 60, 'y', 10).disc(1.5, 2, black, 15, 86.4, 66.4, 'y', 10).box(25, 0.7, 2, black, 12, 81, 53.6);
  p.box(66, 1.2, 24, k.inner, 0, 72.4, 60);
  // Tail gate.
  p.add(plate(rounded([[-33, 46], [33, 46], [33, 66], [37, 69], [37, 75.6], [-37, 75.6], [-37, 69], [-33, 66]], 1, 3), [], (x, y) => [x, y, 72.6], 1.2), paint); for (const y of [52, 71]) p.rod([-25, y, 74], [25, y, 74], 0.5, k.dark, 0.5, 5); for (const s of [-1, 1]) p.rod([s * 25, 52, 74], [s * 25, 71, 74], 0.5, k.dark, 0.5, 5).block(5, 2.4, 1.6, 0.5, black, s * 24, 74, 74); p.block(15, 5, 0.8, 0.3, k.white, -17, 56, 74.6).block(50, 4, 4, 1, black, 0, 47, 75);
  return { lamp: [0, 68.3, -79], mount: [0, 91, -36], rack: { y: 106.4, z: -2, x: 29, l: 17 }, bar: { y: 103.6, z: -19.5, x: 27 }, spare: { at: [6, 66, 74.5 + 14], lean: Math.PI / 2, carrier: true }, snorkel: { from: [29, 74, -44], foot: [37, 80, -27], top: [36, 105, -19] }, bumper: { y: 53, z: -79 } };
}

export function crew(p, k, c) {
  const { paint, black, trim, steel, silver, dark, print, plastic } = k, [F, R] = c.arches, g = c.trim, cowl = -36, belt = 86, half = 38.5, end = 106;
  const hoodTop = curve([[-96, 81], [-88, 84.5], [cowl, 89.5]]), hoodHalf = (z) => mix(24.6, 34, ((z + 95) / 59) ** 1.15);
  const X = hoodAndTub(p, k, c, { z0: -94, cowl, tubEnd: 41, hoodHalf, hoodTop, hoodLow: 66.5, half, sill: 42, belt });
  // Raised middle of the hood, two vents in it, and a washer strip.
  p.add(sheet(14, 12, (i, j) => { const z = mix(-84, -42, i / 14), u = (j / 12) * 2 - 1, e = Math.min(1, (1 - Math.abs(u)) * 4.5) * Math.min(1, (i / 14) * 5), w = mix(12, 19, i / 14); return [u * w, hoodTop(z) + 0.4 + 2.1 * Math.sin((e * Math.PI) / 2), z]; }, { t: 0.6, core: [0, 40] }), paint);
  p.box(44, 1, 4.4, black, 0, 90, -39.4, -0.1); for (let i = 0; i < 12; i++) p.box(0.8, 0.8, 3.6, dark, -19 + i * 3.4, 90.5, -39.4, -0.1);
  // Bed: its own sides behind a gap, with wider wings.
  const BX = (y) => half - Math.max(0, 58 - y) * 0.06;
  for (const q of skin(cuts(42, end, [R], 4), (z) => [[BX(46), 48 + Math.max(0, z - 90) * 0.4], [BX(60), 60], [BX(74), 74], [half - 0.3, 85.4, 2.4], [half - 6, 86]], [R])) p.add(q, paint);
  for (const s of [-1, 1]) {
    // Wings: flat on top, standing well out, with a dark lip and lining.
    const d = g * 0.4; wing(p, paint, s, [[-97, 73 + d], [-94, 77.4 + d], [-50, 78 + d], [-37, 63 + g]], 24, 53, 4.4); wing(p, trim, s, [[-96, 71.8 + d], [-93, 75.9 + d], [-50.6, 76.5 + d], [-38.2, 62 + g]], 25, 53.4, 5);
    p.block(11, 3.6, 1.6, 0.6, k.white, s * 43.5, 74 + d, -97.4).block(4.6, 3.6, 1.8, 0.6, k.amber, s * 50.4, 74 + d, -96.8);
    p.add(flare(R, BX, [[-0.4, -0.8], [-0.4, 12], [1.6, 13.4], [4.4, 13], [7.4, -0.3]], s, { from: 0.05, z1: end, floor: 47 }), paint).add(flare(R, BX, [[-1.6, 0], [-1.6, 12.4], [-0.3, 13.2]], s, { from: 0.05, z1: end - 0.4, floor: 47 }), trim).add(liner(R, BX, 27, s, { floor: 49, z1: end - 2 }), print);
    p.add(plate([[-94, 66.5], [-94, 76], [cowl, 77], [cowl, 66]], [], (z, y) => [s * (hoodHalf(z) - 0.8), y, z], 0.8), k.inner);
    // Four doors: seams, hinges, handles, a step below.
    for (const [a, b] of [[-31, 2], [4, 33]]) { line(p, k, [[s * (X(80) + 0.2), 85.6, a], [s * (X(60) + 0.15), 60, a], [s * (X(50) + 0.15), 50, a + 1.6], [s * (X(50) + 0.15), 50, (b > 20 ? b - 8 - g : b) - 1.6], [s * (X(60) + 0.15), 60, b - (b > 20 ? 3 : 0)], [s * (X(80) + 0.2), 85.6, b]]); handle(p, k, s, X(80), 79.5, b - 5); for (const y of [57, 75]) p.block(1.5, 3.4, 5.4, 0.5, paint, s * (X(y) + 0.6), y, a + 0.4).rod([s * (X(y) + 1.6), y - 2, a - 0.6], [s * (X(y) + 1.6), y + 2, a - 0.6], 0.6, steel, 0.6, 6); }
    p.tube([[s * 38, 43, -26], [s * 41, 41.5, -22], [s * 41, 41.5, 22 - g], [s * 38, 43, 26 - g]], 1.7, trim); mirror(p, k, s, 37, 86, -25, 7, 8);
    const v = s * 11; p.block(8.6, 1, 13, 0.4, black, v, hoodTop(-62) + 2.6, -62, -0.1, s * 0.12); for (let i = 0; i < 5; i++) p.box(6.6, 0.6, 1, plastic, v, hoodTop(-62) + 3.2 + i * 0.22 - 0.5, -66.4 + i * 2.2, -0.1, s * 0.12); clip(p, k, s * 11, hoodTop(-62) + 2.4, -62);
    p.block(1.8, 3.4, 5, 0.6, black, s * (hoodHalf(-76) + 0.6), 77.4, -78);
  }
  // Face: tall slots between round lamps.
  const face = [[-21, 62], [21, 62], [25.4, 67], [26.4, 74], [22, 82.6], [-22, 82.6], [-26.4, 74], [-25.4, 67]], slot = (x) => rounded([[x - 1.3, 65], [x + 1.3, 65], [x + 1.3, 79.4], [x - 1.3, 79.4]], 1.2, 3), slots = [-10, -6, -2, 2, 6, 10];
  p.add(plate(rounded(face, 2.4), slots.map(slot), (x, y) => [x, y, -95 + (y - 62) * 0.05], 2), paint).add(plate(rounded(face, 2.4), [], (x, y) => [x, y, -94 + (y - 62) * 0.05], 0.6), dark);
  for (const s of [-1, 1]) lamp(p, k, s * 18.4, 74, -96, 4.9, black);
  if (!k.b.bumper) { p.block(32, 8, 7, 1.4, black, 0, 58, -101).both((s) => p.box(4, 6, 16, black, s * 11, 56, -92).add(new THREE.TorusGeometry(2, 0.7, 7, 16), k.red, s * 12, 53, -105)).tube([[-13, 61, -103], [-10, 70.6, -104.4], [10, 70.6, -104.4], [13, 61, -103]], 1.5, black); p.block(16, 2.6, 1.4, 0.5, dark, 0, 58.4, -104.8); }
  // Cab.
  const yt = 110, lean = (y) => 37.6 - (y - belt) * 0.17, foot = (y) => mix(cowl + 1, -20, (y - belt) / (yt - belt)), back = (y) => mix(41, 38, (y - belt) / (yt - belt));
  const w1 = rounded([[foot(88.4) + 4.6, 88.4], [foot(107.6) + 4, 107.6], [0.4, 107.6], [0.4, 88.4]], 2, 3), w2 = rounded([[5.4, 88.4], [5.4, 107.6], [31, 107.6], [31, 88.4]], 2, 3);
  for (const s of [-1, 1]) { p.add(plate([[cowl + 1, belt - 0.8], [foot(yt), yt], [35, yt], [35, belt - 0.8]], [w1, w2], (z, y) => [s * lean(y), y, z], 1.2), paint).add(plate([[35, belt - 0.8], [35, yt], [back(yt), yt], [41, belt - 0.8]], [], (z, y) => [s * lean(y), y, z], 1.2), k.roof); for (const w of [w1, w2]) pane(p, k, w, (z, y) => [s * (lean(y) + 0.15), y, z]); p.rod([s * lean(88), 88, 25], [s * lean(108), 108, 25], 0.5, black).rod([s * 36, 87, 43], [s * 31, 104, 39], 1.6, trim); }
  const wind = rounded([[-33.6, 89], [33.6, 89], [31, 107.6], [-31, 107.6]], 2.4), rw = rounded([[-28, 90], [28, 90], [27, 106], [-27, 106]], 2.4);
  p.add(plate([[-lean(belt), belt], [lean(belt), belt], [lean(yt), yt], [-lean(yt), yt]], [wind], (x, y) => [x, y, foot(y)], 1.2), paint); pane(p, k, wind, (x, y) => [x, y, foot(y) - 0.25]); for (const s of [-1, 1]) p.rod([s * 10 - 8, 89.6, foot(89.6) - 0.9], [s * 10 + 8, 96, foot(96) - 0.9], 0.45, black);
  p.add(plate([[-37, 60], [37, 60], [lean(belt), belt], [lean(yt), yt], [-lean(yt), yt], [-lean(belt), belt]], [rw], (x, y) => [x, y, back(y)], 1.2), k.roof); pane(p, k, rw, (x, y) => [x, y, back(y) + 0.3]);
  p.add(dome(-23.4, 41, () => 35.2, 113.4, { drop: 4.8, edge: 0.13, crown: 0.7 }), k.roof); for (let i = 0; i < 7; i++) p.add(new THREE.CapsuleGeometry(0.75, 48, 3, 6).rotateX(Math.PI / 2).scale(1, 0.6, 1), k.roof, -24 + i * 8, 114 - Math.abs(i - 3) * 0.12, 9);
  // Bed floor, wheel tubs, tail gate.
  p.box(64, 1.2, 62, print, 0, 71.4, 74); for (let i = 0; i < 8; i++) p.box(2, 0.7, 58, black, -24.5 + i * 7, 72.3, 74); for (const s of [-1, 1]) p.box(1, 15, 63, print, s * 32.4, 78.6, 73.6).block(7, 7, 30, 1.6, print, s * 29, 75.4, 74).rod([s * 32.6, 86.6, 43], [s * 32.6, 86.6, 105], 1.1, trim);
  p.add(plate(rounded([[-38, 52], [38, 52], [38.2, 85.6], [-38.2, 85.6]], 1.8, 3), [], (x, y) => [x, y, end - 0.6], 1.3), paint).block(66, 2, 3, 0.7, trim, 0, 86.2, end - 0.6).block(9, 3.4, 1.4, 0.5, black, 0, 82, end + 1); line(p, k, [[-27, 85, end + 0.8], [-27, 60, end + 0.8], [27, 60, end + 0.8], [27, 85, end + 0.8]]);
  for (const s of [-1, 1]) p.block(7, 11, 2, 0.8, black, s * 33, 73.6, end + 0.9).block(5.4, 3.6, 1.2, 0.5, k.tail, s * 33, 76.4, end + 1.9).block(5.4, 1.8, 1.2, 0.4, k.white, s * 33, 73, end + 1.9).block(5.4, 2.2, 1.2, 0.4, k.tail, s * 33, 70.2, end + 1.9);
  p.block(58, 6, 6, 1.4, black, 0, 52, end + 2).block(14, 4.4, 0.8, 0.3, k.white, 0, 57.6, end + 1.2);
  // Inside, and the battery in the bed.
  p.box(70, 1.2, 74, print, 0, 62, 2); wheelAndDash(p, k, -16, 86, -27, 34); for (const s of [-1, 1]) for (const z of [-6, 22]) seat(p, k, s * 16, 73, z, k.cloth); battery(p, k, -8, 81, 74);
  p.wire([[-4, 84, 46], [2, 88, 44], [8, 82, 46], [12, 74, 44]], 1.1, k.red).wire([[-8, 84, 46], [-6, 90, 43], [4, 85, 44], [10, 74, 43]], 1.1, k.wireBlack);
  return { lamp: [0, 74, -99], mount: [0, 100, -46], rack: { y: 113.4, z: 9, x: 30, l: 24 }, bar: { y: 112.4, z: -20, x: 28 }, spare: { at: [0, 100, 74], lean: 0, legs: [[32.6, 86.6, 58], [32.6, 86.6, 90]] }, snorkel: { from: [32, 82, -50], foot: [39.4, 88, -36], top: [36.6, 113, -20.5] }, bumper: { y: 57, z: -99 } };
}

// ---- Camper van -----------------------------------------------------------------------------------------------------
export function van(p, k, c) {
  const { paint, roof, black, trim, steel, silver, dark, print } = k, [F, R] = c.arches, Z0 = -95, Z1 = 96, belt = 84, cloth = plain('#b9553a', 0.95), wood = plain('#8d6238', 0.6);
  const round = (z) => { const a = Math.min(1, Math.max(0, (Z0 + 9 - z) / 9)), b = Math.min(1, Math.max(0, (z - Z1 + 7) / 7)); return 5 * (1 - Math.sqrt(1 - a * a)) + 3.5 * (1 - Math.sqrt(1 - b * b)); };
  const X = (y, z = 0) => 40.4 - Math.max(0, 62 - y) * 0.07 - round(z), front = [F, { z: Z0 - 3, y: 66.5, rz: 10, ry: 0.01, p: 40 }];
  const slope = (y) => (y < belt ? Z0 : mix(Z0, Z0 + 11, (y - belt) / 34)), ends = [Z0, Z0 + 1, Z0 + 2.4, Z0 + 4.4, Z0 + 7], zs = [...new Set([...ends, ...cuts(Z0 + 9, Z1 - 7, [F, R], 5), Z1 - 5, Z1 - 3, Z1 - 1.5, Z1 - 0.5, Z1])].sort((a, b) => a - b);
  for (const g of skin(zs, (z) => [[X(41, z), 41], [X(56, z), 56], [X(66, z), 66], [X(72, z) + 0.6, 73.4, 1], [X(74, z), 75, 0.8], [X(belt, z), belt]], [...front, R])) p.add(g, paint);
  // A light band along the waist.
  for (const g of skin(zs, (z) => [[X(74, z) + 0.45, 76], [X(74, z) + 0.45, 78], [X(74, z) + 0.45, 80], [X(74, z) + 0.45, 82]], [], { t: 0.4 })) p.add(g, roof);
  for (const s of [-1, 1]) for (const a of [F, R]) p.add(flare(a, (y, z) => X(y, z), [[-0.4, -0.8], [-0.4, 2], [1.6, 2.6], [3.2, -0.2]], s, { z0: Z0 + 2, z1: Z1 - 2, floor: 41 }), trim).add(liner(a, X, 26, s, { floor: 44, z0: Z0 + 3, z1: Z1 - 3 }), print);
  // Upper walls with their windows, rubber seals, and curtains behind them.
  const lean = (y) => 40.4 - (y - belt) * 0.1, yt = 116, holes = [[-79, -46], [-40, -8], [-2, 34], [40, 74]].map(([a, b], i) => rounded(i ? [[a, 88], [a, 110], [b, 110], [b, 88]] : [[slope(88) + 9, 88], [slope(110) + 7, 110], [b, 110], [b, 88]], 3));
  for (const s of [-1, 1]) {
    const at = (z, y) => [s * lean(y), y, z]; p.add(plate([[slope(belt) + 4, belt - 0.6], [slope(yt) + 4, yt], [Z1 - 3, yt], [Z1 - 3, belt - 0.6]], holes, at, 1.2), paint); for (const h of holes) pane(p, k, h, (z, y) => [s * (lean(y) + 0.2), y, z], { w: 1.2 });
    p.rod([s * lean(88), 88, -73], [s * lean(110), 110, -71], 0.6, black).rod([s * (lean(99) + 0.1), 99, 0], [s * (lean(99) + 0.1), 99, 32], 0.4, silver);
    for (const [a, b] of [[-41, -31], [-17, -7], [-3, 6], [26, 35], [39, 49], [65, 75]]) curtain(p, cloth, (u, v, w) => [s * (lean(87 + v) - 3.6 + w), 87 + v, a + u], b - a, 24); p.rod([s * 34.6, 111.4, -42], [s * 34.6, 111.4, 76], 0.6, silver);
    line(p, k, [[s * (lean(112) + 0.15), 113, -44], [s * (X(66) + 0.2), 66, -44], [s * (X(56) + 0.2), 56, -42 + c.trim]]); line(p, k, [[s * (lean(112) + 0.15), 113, slope(112) + 5.4], [s * (lean(88) + 0.15), 87, slope(88) + 7]]); handle(p, k, s, X(70) + 0.5, 71, -48); mirror(p, k, s, 39, 87, -83, 6.4, 10);
    p.box(1, 2.6, 5, k.amber, s * (X(68, -84) + 0.4), 68, -84, 0, s * 0.1); p.rod([s * 37, 43.4, -28 + c.grow], [s * 37, 43.4, 28 - c.grow], 1.6, trim);
  }
  // Sliding door on the right with its rail, a flap and a hook-up on the left.
  line(p, k, [[lean(112) + 0.15, 113, -4], [X(66) + 0.2, 66, -4], [X(47) + 0.2, 46, -4]]); line(p, k, [[lean(112) + 0.15, 113, 37], [X(66) + 0.2, 66, 37], [X(47) + 0.2, 46, 31 - c.grow]]); p.block(1.2, 1.8, 44, 0.4, dark, X(82) + 0.5, 85.4, 60).block(1.2, 1.5, 5.6, 0.5, black, X(70) + 1.2, 71, 1);
  p.block(0.8, 9, 12, 0.35, k.inner, -(X(64) + 0.1), 64, 12).disc(1.2, 1, black, -(X(64) + 0.6), 64, 16.4, 'x', 10).block(0.8, 5, 5, 0.35, black, -(X(56) + 0.2), 56, -10);
  // Front: leaning windscreen, flat face with a slim grille.
  const wind = rounded([[-34.6, 87.4], [34.6, 87.4], [32.6, 112.4], [-32.6, 112.4]], 4), fx = (y) => lean(y) - 3.4;
  p.add(plate(rounded([[-37.4, belt - 0.8, 0.1], [37.4, belt - 0.8, 0.1], [fx(yt), yt, 0.1], [-fx(yt), yt, 0.1]], 0.1), [wind], (x, y) => [x, y, slope(y)], 1.2), paint); pane(p, k, wind, (x, y) => [x, y, slope(y) - 0.3], { w: 1.4 });
  for (const s of [-1, 1]) { p.add(sheet(6, 8, (i, j) => { const y = mix(belt - 0.8, yt, j / 8), a = (i / 6) * Math.PI / 2; return [s * mix(fx(y), lean(y), Math.sin(a)), y, slope(y) + 4.2 * (1 - Math.cos(a))]; }, { t: 1, core: [0, 90] }), paint); p.rod([s * 13 - 10, 87.6, slope(88) - 1.2], [s * 13 + 8, 97, slope(97) - 1.2], 0.5, black); }
  p.add(plate(rounded([[-35.6, 66], [-23, 61.6], [-17, 51], [17, 51], [23, 61.6], [35.6, 66], [35.6, belt], [-35.6, belt]], 1, 3), [], (x, y) => [x, y, Z0 - 0.1], 1.2), paint).add(plate([[-35.4, 76], [35.4, 76], [35.4, 82], [-35.4, 82]], [], (x, y) => [x, y, Z0 - 0.7], 0.6), roof);
  p.add(plate(rounded([[-32, 65.6], [-24, 63.6], [24, 63.6], [32, 65.6], [33, 74.6], [-33, 74.6]], 2, 3), [], (x, y) => [x, y, Z0 - 1.6], 0.9), black); for (let i = 0; i < 5; i++) p.box(39, 0.6, 1, i === 2 ? silver : dark, 0, 65.2 + i * 1.95, Z0 - 2.2); for (const s of [-1, 1]) { lamp(p, k, s * 26, 69.1, Z0 - 2.4, 4.8, silver); p.block(8, 2, 0.9, 0.4, k.amber, s * 15, 60.6, Z0 - 0.8); }
  if (!k.b.bumper) p.block(34, 5.4, 4, 1.2, trim, 0, 55, Z0 - 3).both((s) => p.box(3, 4, 14, black, s * 12, 54, Z0 + 4).disc(1.8, 1, k.lens, s * 13, 55, Z0 - 5.1, 'z', 14));
  // Back: a big gate with its window, lamps, and a ladder.
  const rw = rounded([[-29, 89], [29, 89], [28, 110], [-28, 110]], 3);
  p.add(plate(rounded([[-33.4, 47], [33.4, 47], [33.4, 63], [37, 66], [37, belt], [lean(yt) - 3, yt], [-lean(yt) + 3, yt], [-37, belt], [-37, 66], [-33.4, 63]], 0.6, 2), [rw], (x, y) => [x, y, Z1 - 1], 1.3), paint); pane(p, k, rw, (x, y) => [x, y, Z1 + 0.5], { w: 1.2 }); line(p, k, [[-33, 112, Z1 + 0.5], [-34, 86, Z1 + 0.5], [-30, 66, Z1 + 0.5], [-29, 52, Z1 + 0.5], [29, 52, Z1 + 0.5], [30, 66, Z1 + 0.5], [34, 86, Z1 + 0.5], [33, 112, Z1 + 0.5], [-33, 112, Z1 + 0.5]]);
  for (const s of [-1, 1]) { p.add(sheet(6, 8, (i, j) => { const y = mix(belt - 0.8, yt, j / 8), a = (i / 6) * Math.PI / 2; return [s * mix(lean(y) - 3.4, lean(y), Math.sin(a)), y, Z1 + 0.2 - 3.4 * (1 - Math.cos(a))]; }, { t: 1, core: [0, 90] }), paint).block(4.4, 14, 1.6, 0.6, k.tail, s * 34, 74, Z1 + 0.6).box(3.6, 2.6, 0.5, k.white, s * 34, 70, Z1 + 1.5).box(3.6, 2.6, 0.5, k.amber, s * 34, 78.4, Z1 + 1.5); }
  curtain(p, cloth, (u, v, w) => [-28 + u, 88 + v, Z1 - 4 + w], 14, 23); curtain(p, cloth, (u, v, w) => [14 + u, 88 + v, Z1 - 4 + w], 14, 23);
  p.block(18, 5, 0.8, 0.3, k.white, -4, 60, Z1 + 0.8).block(9, 2.4, 1.6, 0.6, black, -4, 66.4, Z1 + 1).block(62, 5, 5, 1.3, trim, 0, 48, Z1 + 2);
  for (const x of [15, 27]) p.tube([[x, 54, Z1 + 1], [x, 56, Z1 + 4.6], [x, 117, Z1 + 4.6], [x, 124, Z1 - 1], [x, 124.6, Z1 - 9]], 0.9, silver, 8); for (let i = 0; i < 7; i++) p.rod([15, 60 + i * 9, Z1 + 4.6], [27, 60 + i * 9, Z1 + 4.6], 0.8, silver, 0.8, 8);
  // Roof with a raised hatch, a vent and an awning.
  p.add(dome(slope(yt) - 1.6, Z1 + 0.6, () => 37.8, 122.4, { drop: 7.4, edge: 0.17, crown: 1.4 }), roof).box(74.4, 1, 1.4, k.inner, 0, 115.4, Z1 + 0.2);
  p.add(dome(6, 62, () => 24, 128, { drop: 5.6, edge: 0.16, crown: 0.6 }), roof).box(45, 1.2, 53, black, 0, 123.4, 34).block(6, 1.6, 2.4, 0.5, black, 0, 124.6, 5.4).both((s) => p.block(3, 1.6, 3, 0.5, silver, s * 18, 124.6, 62.4)); p.disc(6, 2.4, k.white, 0, 124.8, 78, 'y', 24).disc(4.4, 1, k.black, 0, 126.2, 78, 'y', 24);
  p.rod([-41.4, 114, -40], [-41.4, 114, 62], 3, k.white, 3, 16).rod([-41.4, 114, -41.6], [-41.4, 114, -40], 3.2, black, 3.2, 16).rod([-41.4, 114, 62], [-41.4, 114, 63.6], 3.2, black, 3.2, 16); for (const z of [-34, 10, 56]) p.box(3, 4, 2.4, black, -39, 114, z);
  // Inside: seats, dash, a kitchen, a bed.
  p.box(50, 1.4, 180, print, 0, 62, 1).box(76, 1.4, 54, print, 0, 61.4, 0); wheelAndDash(p, k, -17, 86, -76, 35); for (const s of [-1, 1]) seat(p, k, s * 17, 74, -56, k.tan); driver(p, k, -17, 76, -54, plain('#3f5f86', 0.9));
  p.block(16, 24, 62, 0.8, wood, -27, 75, -2).box(17, 1, 63, k.white, -27, 87.4, -2).disc(4, 1, steel, -27, 88, -16, 'y', 18).disc(3, 1.2, dark, -27, 88, 6, 'y', 16).rod([-31, 88, -16], [-31, 94, -16], 0.6, steel).block(66, 12, 44, 2.4, k.tan, 0, 76, 68).block(28, 5, 12, 2, k.white, -16, 85, 82).block(28, 5, 12, 2, cloth, 16, 85, 82).box(1, 40, 2, wood, -20, 88, 31);
  return { lamp: [0, 69, -99], mount: [0, 100, -104], rack: { y: 123, z: -44, x: 32, l: 30 }, bar: { y: 121.6, z: -80, x: 29 }, spare: { at: [-14, 80, Z1 + 14], lean: Math.PI / 2, carrier: true }, snorkel: { from: [40.6, 80, -66], foot: [42.8, 87, -72], top: [40.4, 124, -76] }, bumper: { y: 54, z: Z0 - 4 } };
}
