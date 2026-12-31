// The trail truggy: a 3D-printed pickup shell with a narrow open bed on a 1/24 crawler chassis, drawn after five
// photos of a real one. Wheelbase, tyres and width are those of the maker's 134 mm chassis, whose proportions match
// the photos; the shell itself is read off the photos. The real one has no lamps: the two small ones are ours.
import * as THREE from 'three';
import { mix, curve, sheet, plate, rounded, plain, canvas } from './trucks-kit.js';
import { electronics } from './trucks-bodies.js';

export function truggy(p, k, c) {
  const { paint, roof, black, print, plastic, dark, steel, silver, wireBlack, red } = k, cowl = -39, back = 26, nose = -106, end = 100, sill = 40, belt = 84, top = 110.4;
  const line = (pts, r = 0.3) => { for (let i = 0; i + 1 < pts.length; i++) p.rod(pts[i], pts[i + 1], r, k.inner, r, 5); };
  const band = plain('#b98d58', 0.7), foam = plain('#1b1b1d', 1), cork = plain('#7d5f42', 0.95), grey = plain('#8f9194', 0.55);

  // Doors, in one with the cab: nearly upright, a fold along the middle.
  const side = curve([[sill, 34.4], [46, 35.5], [60, 36], [72, 35.8], [belt, 34.8]]), rows = [sill, 43, 47, 53, 59.4, 60, 60.8, 61.4, 67, 73, 79, belt], dent = (y) => (y > 59.6 && y < 61.2 ? 0.55 : 0);
  // Bigger tyres need the lower front corner cut back.
  const g = c.trim, front = (y) => cowl + 0.9 * g * Math.min(1, Math.max(0, (58 - y) / 14));
  for (const s of [-1, 1]) {
    p.add(sheet(8, rows.length - 1, (i, j) => [s * (side(rows[j]) - dent(rows[j])), rows[j], mix(front(rows[j]), back, i / 8)], { t: 1.3 }), paint);
    const X = (y, o = 0.1) => s * (side(y) + o);
    // Seams and the raised strip at the front edge follow the curve of the door.
    const seam = (at) => line(rows.slice(1).map((y) => [X(Math.min(y, 83.4), 0.05 - dent(y)), Math.min(y, 83.4), at(y)])), rim = (y) => mix(-35.6 + g * 0.9, -30.8, ((y - sill) / (belt - sill)) ** 1.4);
    seam(() => 21.6); seam((y) => rim(y) + 0.5);
    p.add(sheet(2, rows.length - 1, (i, j) => [X(rows[j], 0.7), rows[j], mix(front(rows[j]) - 0.5, rim(rows[j]), i / 2)], { t: 1.2 }), paint);
    p.block(1.7, 2, 9, 0.6, paint, X(77.4, 0.7), 77.4, 14.6).block(1.3, 3.4, 3, 0.5, paint, X(76, 0.4), 76.4, 17.4).disc(0.75, 0.6, dark, X(73, 0.1), 73, 17.6, 'x', 10);
    p.rod([X(belt, -0.5), belt, -36], [X(belt, -0.5), belt, back], 0.8, paint, 0.8, 8);

    // Window frame with a raised inner edge, and the thin bar of the vent window. No glass.
    const lean = (y) => 34.9 - (y - belt) * 0.185, F = (o) => (z, y) => [s * (lean(y) + o), y, z];
    const hole = (d) => rounded([[-32.4 + d, 86 - d * 0.6], [-14.2 + d * 0.4, 107.4 - d], [20.6 - d, 107.4 - d], [21.4 - d, 86 - d * 0.6]], 1.6, 3), open = hole(0);
    p.add(plate([[cowl, belt - 0.6], [-14.6, top], [back - 0.6, top], [back, belt - 0.6]], [open], F(0), 1.5), paint);
    p.add(plate(rounded([[-35.6, 84.7], [-15, 108.9], [22, 108.9], [22.8, 84.7]], 2, 3), [rounded([[-33.2, 85.6], [-14.6, 107.9], [21, 107.9], [21.8, 85.6]], 1.6, 3)], F(0.35), 0.8), paint);
    p.rod([s * (lean(86) - 0.6), 85.6, -23.6], [s * (lean(97) - 0.6), 97.4, -22.8], 0.6, paint, 0.6, 8);

    // Bed side: as wide as the cab, then straight in to the narrow tail, cut away over the wheel.
    const wide = (z) => (z < 31 ? 36 - Math.max(0, z - 27) * 0.1 : mix(35.6, 19.6, (z - 31) / (end - 31))), low = curve([[back, 41], [29, 48], [34, 56.6], [40, 61.8], [48, 65.8], [61, 70], [75, 72.6], [end, 73.6]]), high = curve([[back, 84.4], [40, 84.6], [end, 86.8]]);
    const zs = [back, 27, 29, 31, 34, 37, 40, 44, 48, 54, 61, 68, 75, 84, 92, end];
    p.add(sheet(zs.length - 1, 5, (i, j) => { const z = zs[i], y = mix(low(z), high(z), j / 5); return [s * (wide(z) - Math.max(0, 58 - y) * 0.06), y, z]; }, { t: 1.6 }), paint);
    line([[s * 36.1, 83.6, 26], [s * 36.05, 62, 26], [s * 35, 43, 26]], 0.34);

    // Top of the wing: a green strip from the door to over the wheel, and the black inner wing under it.
    const out = (z) => mix(35.6, 25.4, Math.max(0, (cowl - z) / 67) ** 1.1), under = curve([[-98, 68.2], [-91, 67.8], [-77, 66.6], [-63, 62.6], [-54, 59 + g * 0.3], [-48, 56 + g * 0.4], [-43, 51.6 + g * 0.5], [cowl - 0.4, 45 + g]]), brim = (z) => mix(84, 71.4, (cowl - z) / 67);
    p.add(plate([[cowl, 85], [cowl, 79.4], [-60, 77.4], [-76, 75], [-76, 77.6]], [], (z, y) => [s * (out(z) + 0.7), y, z], 1.4), paint);
    const q = [-97, -91, -84, -77, -70, -63, -58, -54, -51, -48, -45.4, -43, -41, cowl + 0.8];
    p.add(sheet(q.length - 1, 4, (i, j) => { const z = q[i]; return [s * (out(z) - 0.9 + (1 - j / 4) * 0.8), mix(under(z), brim(z), j / 4), z]; }, { t: 1.2 }), black);
    p.wire(q.map((z) => [s * (out(z) - 0.3), under(z), z]), 0.85, black, 34, 7);
  }

  // Hood: low and wide, falling to a thin lip, with two folds that run forward and fade before the front.
  const half = (z) => mix(35.8, 26, Math.max(0, (cowl - z) / (cowl - nose)) ** 1.1), mid = curve([[nose, 75.2], [-90, 78.4], [-60, 84.6], [cowl, 87.6]]), edge = (z) => mix(84.6, 72, (cowl - z) / (cowl - nose)), fold = (z) => mix(0.8, 0.76, (cowl - z) / (cowl - nose));
  const over = [-1, -0.97, -0.9, -0.835, -0.8, -0.765, -0.73, -0.5, -0.25, 0, 0.25, 0.5, 0.73, 0.765, 0.8, 0.835, 0.9, 0.97, 1];
  const hood = (z, u) => { const a = Math.abs(u), f = fold(z), t = Math.min(1, Math.max(0, (z + 101) / 5)) * Math.min(1, Math.max(0, (-50 - z) / 12)), w = Math.min(1, (1 - a) / (1 - f)), rise = 0.82 * w + 0.18 * (1 - (a / f) ** 2 * (a < f ? 1 : 0)) * (a < f ? 1 : 0); return mix(edge(z), mid(z), Math.min(1, rise)) + 1.1 * t * Math.max(0, 1 - Math.abs(a - f) / 0.045) + (a < f ? 0.45 * t : 0); };
  const along = [cowl + 1, -43, -47, -51, -56, -62, -70, -78, -86, -93, -97, -99, -101, -103.4, nose + 0.6, nose, nose - 0.7, nose - 0.9];
  p.add(sheet(along.length - 1, over.length - 1, (i, j) => { const z = along[i], u = over[j], r = Math.max(0, Math.abs(u) - 0.86) / 0.14, tip = i > along.length - 5 ? r * r * 2.4 * ((i - along.length + 5) / 4) : 0, drop = [0, 0.7, 1.9, 3.4][Math.max(0, i - along.length + 4)]; return [u * half(Math.max(nose, z)), hood(Math.max(nose, z), u) - drop, z + tip]; }, { t: 1.2, core: [0, 40] }), paint);
  // The seam of the scuttle, bowed forward, with a few slots at each end.
  const seam = (u) => -43.5 - 6.5 * (1 - u * u), n = 14; line(Array.from({ length: n + 1 }, (_, i) => { const u = (i / n) * 2 - 1; return [u * half(seam(u)) * 0.985, hood(seam(u), u * 0.985) + 0.02, seam(u)]; }), 0.36);
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) { const u = 0.62 + i * 0.045, z = seam(u) + 3.4; p.box(0.6, 0.5, 3.4, k.inner, s * u * half(z), hood(z, u) + 0.05, z, -0.07); }

  // Windscreen frame, rear wall with its window and the opening under it, and the roof.
  const lean = (y) => 34.9 - (y - belt) * 0.185, rake = (y) => mix(cowl, -14.6, (y - belt) / (top - belt));
  p.add(plate([[-34.8, belt], [34.8, belt], [lean(top), top], [-lean(top), top]], [rounded([[-31, 87.8], [31, 87.8], [27.6, 107.2], [-27.6, 107.2]], 1.6, 3)], (x, y) => [x, y, rake(y)], 1.7), paint);
  p.add(plate([[-34.6, 52], [34.6, 52], [34.8, belt], [lean(top), top], [-lean(top), top], [-34.8, belt]], [rounded([[-30, 86.6], [30, 86.6], [26.6, 107], [-26.6, 107]], 0.8, 2), [[-21, 58], [21, 58], [21, 75], [-21, 75]]], (x, y) => [x, y, back - 1.6], 1.7), paint);
  p.add(sheet(8, 12, (i, j) => { const u = (j / 12) * 2 - 1, bow = 2.6 * (1 - u * u); return [u * 30.7, top - 0.2 + 1.7 * (1 - u ** 4) * (0.75 + 0.25 * Math.sin((i / 8) * Math.PI)), mix(-15.6 - bow, back + 0.5, i / 8)]; }, { t: 1.5, core: [0, 60] }), roof);

  // Bed: tail panel, one brace across, the foam block in a rubber band.
  p.add(plate([[-19.8, 73.4], [19.8, 73.4], [19.8, 86.9], [-19.8, 86.9]], [], (x, y) => [x, y, end - 0.8], 1.6), paint);
  p.box(54.6, 7.6, 2.4, paint, 0, 81.4, 60).box(54, 1.6, 4.6, paint, 0, 84.6, 60);
  p.block(27, 12, 31, 3.4, foam, 0, 76.4, 80, 0.06, 0.05).box(25, 2, 52, print, 0, 56.2, 70).block(20, 14, 24, 1, black, 0, 63.4, 80).disc(12, 2.6, cork, 3, 58.6, 92, 'y', 22);
  p.block(11, 8, 7, 0.8, black, 0, 72, 36).box(8, 16, 4, black, 0, 63, 36);
  for (const s of [-1, 1]) p.tube([[s * 27.6, 86, 60], [s * 21, 87.7, 98.6], [s * 12, 87.8, 100.2], [s * 3.4, 74.6, 105]], 0.62, band, 8);
  p.rod([-27.6, 86, 60], [27.6, 86, 60], 0.62, band, 0.62, 8).tube([[-3.4, 74.6, 105], [0, 73, 105], [3.4, 74.6, 105]], 0.62, band, 8);

  // Tail of the chassis: an arched plate with a post sticking out, over a bar with an eye at each end.
  const arc = (r, y, a, b, m = 10) => Array.from({ length: m + 1 }, (_, i) => { const w = mix(a, b, i / m); return [Math.cos(w) * r, y + Math.sin(w) * r * 0.62]; });
  p.add(plate([[-16.4, 44], [-16.4, 61], [-11, 69.6], [-5.4, 71], [-5.4, 79.4], [5.4, 79.4], [5.4, 71], [11, 69.6], [16.4, 61], [16.4, 44], ], [[...arc(12.6, 56.6, 0.25, Math.PI - 0.25), ...arc(9.4, 55, Math.PI - 0.35, 0.35)], [[-12.6, 48.6], [-12.6, 53], ...arc(11, 50.6, Math.PI - 0.5, 0.5, 8), [12.6, 53], [12.6, 48.6]]], (x, y) => [x, y, 102], 2.4), black);
  p.add(plate(rounded([[-29.4, 42.6], [-24, 42.2], [24, 42.2], [29.4, 42.6], [29.4, 49], [22, 49.4], [-22, 49.4], [-29.4, 49]], 2.4, 3), [-1, 1].map((s) => Array.from({ length: 12 }, (_, i) => [s * 26.4 + Math.cos((i / 6) * Math.PI) * 1.7, 45.8 + Math.sin((i / 6) * Math.PI) * 1.7])), (x, y) => [x, y, 104], 3), black);
  p.rod([0, 75.6, 101], [0, 75.6, 118], 3.2, print, 3.2, 20).disc(1.5, 0.3, dark, 0, 75.6, 118.1, 'z', 14);
  for (const s of [-1, 1]) { p.box(2, 9, 36, print, s * 14, 49, 85).box(3.4, 5, 20, black, s * 14, 47.6, 94); for (const [y, z] of [[51, 74], [47, 74], [48, 90], [48, 98]]) p.disc(1, 0.9, steel, s * (z > 80 ? 16 : 15.3), y, z, 'x', 8); for (const y of [56, 64]) p.disc(1, 0.8, steel, s * 14.2, y - 2, 104.6, 'z', 8); }
  const word = k.std('#fff', 0.7, { transparent: true, map: canvas(256, 64, (g) => { g.fillStyle = '#e8e8e4'; g.font = '800 50px "Barlow Semi Condensed", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('TRAIL 24', 128, 34); }) });
  for (const s of [-1, 1]) p.add(new THREE.PlaneGeometry(15, 3.75).rotateY(s * Math.PI / 2), word, s * 15.12, 49, 57);

  // Nose under the hood: a ribbed black box, the front plate, a post with its clip and ring.
  p.block(36, 10, 25, 1, black, 0, 65.6, -84).block(27, 6, 5, 0.8, black, 0, 65, -98); for (let i = 0; i < 9; i++) p.box(0.7, 8.4, 0.6, plastic, 9 + i * 0.95, 65.6, -96.7);
  p.box(24, 4, 30, print, 0, 59.4, -80).disc(3.2, 6, black, 12.4, 62, -99, 'y', 14).box(6, 3, 8, black, 12, 62, -96).add(new THREE.TorusGeometry(2.5, 0.35, 6, 18), steel, 12.4, 54.4, -102).wire([[12.4, 60, -102.4], [13.2, 58.4, -103], [12.4, 56.8, -102]], 0.35, steel, 10, 5);
  p.block(4.6, 3, 1, 0.4, plain('#c4441c', 0.5), -20, 70.4, -92);
  for (const s of [-1, 1]) p.disc(2.5, 1.4, black, s * 8.4, 65.2, -100.8, 'z', 18).disc(2, 0.5, silver, s * 8.4, 65.2, -101.5, 'z', 18).ball(1.8, k.lens, s * 8.4, 65.2, -101.6, 1, 1, 0.5, 14);

  // In the cab: the speed control and its wires, the motor, a servo with a label.
  electronics(p, { ...k, orange: grey, white: grey, yellow: wireBlack }, -14, -12, 0.72); p.block(30, 13, 15, 1, black, 0, 65, 14).box(22, 9.4, 0.4, silver, 0, 65.4, 21.7).box(24, 0.6, 9, silver, 0, 71.8, 14);
  p.rod([-10, 78, -8], [6, 78, -8], 6, red, 6, 20).disc(4, 1, k.orange, 6.6, 78, -8, 'x', 18).disc(1.6, 1.4, steel, 6.8, 78, -8, 'x', 10).box(14, 6, 12, black, -2, 73, -8);
  for (const [m, o] of [[grey, 0], [wireBlack, 2.4], [grey, 4.6], [wireBlack, 6.6], [red, 8.4]]) p.wire([[-13 + o, 70, 18], [-15 + o * 1.4, 77 + o * 0.3, 12], [-6 + o, 83 + o * 0.35, 2], [9 + o * 0.7, 82 - o * 0.3, -14], [17, 74, -24]], 0.85, m);
  p.wire([[14, 70, 16], [20, 78, 8], [22, 80, -6], [16, 70, -20]], 0.9, red);

  // The wide bar on its tube frame, as in the last photo, with a small winch in it.
  const guard = (g) => {
    const z = -117 - g * 0.8, y = 60, bar = (o) => [[-44, y - 5, z + 9], [-30, y - 1, z + 3], [-14, y, z], [14, y, z], [30, y - 1, z + 3], [44, y - 5, z + 9]].map(([a, b, e]) => [a, b, e + o]);
    for (let i = 0, a = bar(0); i + 1 < a.length; i++) { const [A, B] = [a[i], a[i + 1]], d = Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]); p.put(new THREE.BoxGeometry(d + 1.6, 5, 3.6), black, new THREE.Matrix4().makeBasis(new THREE.Vector3((B[0] - A[0]) / d, (B[1] - A[1]) / d, (B[2] - A[2]) / d), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1)).setPosition((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, (A[2] + B[2]) / 2)); }
    p.tube([[-17, y - 12, z + 4], [-17, y + 8, z + 3], [17, y + 8, z + 3], [17, y - 12, z + 4], [-17, y - 12, z + 4]], 1.3, black); for (const s of [-1, 1]) p.tube([[s * 9, y + 8, z + 3], [s * 9, y - 12, z + 4]], 1.1, black).tube([[s * 17, y - 12, z + 4], [s * 14, 49, -86]], 1.5, black).tube([[s * 17, y + 8, z + 3], [s * 13, 62, -94]], 1.3, black).disc(3.6, 1.4, black, s * 7.4, y - 7, z + 8, 'x', 16);
    p.block(30, 1.8, 13, 0.6, black, 0, y - 12.6, z + 9).rod([-7, y - 7, z + 8], [7, y - 7, z + 8], 2.8, plain('#b9a67a', 0.8), 2.8, 18).block(6, 6, 6, 0.8, black, 11.4, y - 7.6, z + 8).block(10, 3.4, 1.6, 0.6, silver, 0, y - 7, z + 3).add(new THREE.TorusGeometry(1.8, 0.65, 7, 14, 4.6).rotateZ(1.2), red, 0, y - 10.4, z + 1.8);
  };
  if (k.b.bumper) guard(c.grow > 0 ? c.grow : 0);
  return { lamp: [0, 65.2, -102], mount: [0, 97, -46], rack: { y: 112, z: 5, x: 26, l: 18 }, bar: { y: 111.4, z: -14, x: 24 }, spare: { at: [0, 100, 76], lean: 0, legs: [[24.6, 86.6, 72], [21.6, 87.2, 88]] }, snorkel: { from: [33, 80, -52], foot: [36, 86, -37], top: [31, 112, -13.6] }, bumper: null };
}
