// The rock buggy. Its cage, plates and panels are a real design for 1/24 trucks, see trucks-buggy-mesh.js; the
// driver, the seats and everything that makes it go are added here.
import * as THREE from 'three';
import { creased, plain } from './trucks-kit.js';
import { battery, driver } from './trucks-bodies.js';
import { MESH } from './trucks-buggy-mesh.js';

const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer, UP = 43, ready = {};
/** A part of the design, `x` turned over for the other side. */
function part(name, x = 1) {
  const key = name + x;
  if (!ready[key]) { const [p, t] = MESH[name].map(bytes), pos = Float32Array.from(new Int16Array(p), (v) => v / 100), idx = Uint32Array.from(new Uint16Array(t)); for (let i = 0; i < pos.length; i += 3) { pos[i] *= x; pos[i + 1] += UP; } if (x < 0) for (let i = 0; i < idx.length; i += 3) { const q = idx[i]; idx[i] = idx[i + 1]; idx[i + 1] = q; } ready[key] = creased(pos, idx); }
  return ready[key].clone();
}

export function buggy(p, k) {
  const { paint, black, trim, steel, silver, print, purple, wireBlack } = k;
  p.add(part('cage'), trim).add(part('hood'), paint).add(part('roof-panel'), k.roof).add(part('esc-mount'), print).add(part('battery-mount'), print);
  for (const s of [-1, 1]) p.add(part('door-panel', s), paint).add(part('frame', s), print).add(part('saddle-mount', s), print);
  for (const s of [-1, 1]) { // Small round lamps on the nose, bolts in the panels.
    p.rod([s * 15, 74, -93], [s * 15, 78, -95], 1, black).disc(4.6, 4.4, black, s * 15, 81, -94.4, 'z', 20, 3.2).add(new THREE.TorusGeometry(4.6, 0.7, 8, 24), black, s * 15, 81, -96.8).disc(4.2, 0.6, silver, s * 15, 81, -96.6, 'z', 22).ball(4, k.lens, s * 15, 81, -96.8, 1, 1, 0.4, 18);
    for (const [x, z] of [[31, -42], [22, -88], [24, -64]]) p.disc(1, 0.7, steel, s * x, 76, z, 'y', 8); for (const z of [-17, 25]) p.disc(1, 0.7, steel, s * 23, 99.2, z, 'y', 8);
    for (const [y, z] of [[66, -30], [66, 20], [48, -6]]) p.disc(1, 0.8, steel, s * 40.9, y, z, 'x', 8);
  }
  // The driver sits low between the plates, strapped into a shell seat.
  const x = 0, shell = plain('#1d1e20', 0.7); p.block(18, 4, 18, 1.6, shell, x, 62.6, 6).block(18, 26, 4, 1.8, shell, x, 75, 17, -0.18).both((s) => p.block(3, 9, 18, 1.2, shell, x + s * 9, 65.6, 6).block(3, 12, 6, 1.2, shell, x + s * 9, 80, 14, -0.18)).block(10, 7, 4, 1.4, shell, x, 89, 19, -0.18);
  driver(p, k, x, 63.5, 11, k.red); p.put(new THREE.TorusGeometry(4.6, 0.65, 8, 22), black, new THREE.Matrix4().makeRotationX(-0.5).setPosition(x, 73, -4)).rod([x, 68, -16], [x, 73, -4], 0.8, black).box(8.6, 1, 0.8, black, x, 73, -4, -0.5).block(30, 6, 3, 1, k.plastic, x, 69.6, -19).disc(1.8, 0.5, k.white, x - 6, 70.4, -17.3, 'z', 14).disc(1.8, 0.5, k.white, x + 6, 70.4, -17.3, 'z', 14);
  // Battery across the back, speed controller with its fan, a finned motor, and the wires between them.
  battery(p, k, 0, 72.6, 56, 0); for (const z of [40, 70]) p.box(21, 0.8, 4, black, 0, 81.6, z).both((s) => p.box(0.8, 18, 4, black, s * 10.5, 72.8, z));
  p.block(20, 8, 16, 1, plain('#20242c', 0.4), 0, 68, -33).disc(5.4, 1.4, black, 0, 72.6, -33, 'y', 22); for (let i = 0; i < 5; i++) p.box(1.2, 0.5, 4.6, silver, Math.sin(i * 1.257) * 2.8, 73.5, -33 - Math.cos(i * 1.257) * 2.8, 0, -i * 1.257);
  p.rod([10, 52, 22], [10, 52, 46], 8, purple, 8, 26).disc(4, 5, black, 10, 52, 47, 'z', 16); for (let i = 0; i < 6; i++) p.disc(8.7, 0.8, silver, 10, 52, 26 + i * 3.2, 'z', 26);
  p.wire([[6, 79, 85], [16, 80, 78], [16, 74, 40], [15, 62, 8], [12, 68, -24]], 1.05, k.red).wire([[-6, 79, 85], [-16, 80, 78], [-16, 74, 40], [-15, 62, 8], [-12, 68, -24]], 1.05, wireBlack).wire([[8, 54, 47], [2, 62, 44], [-10, 62, 20], [-13, 60, -6], [-8, 66, -26]], 0.9, k.yellow).wire([[12, 54, 47], [4, 64, 45], [-9, 64, 20], [-12, 62, -8], [-6, 66, -26]], 0.9, k.orange).block(10, 5, 7, 0.8, k.yellow, 0, 77, 88);
  // A fire bottle and an aerial.
  p.rod([-23, 63, -4], [-23, 63, 13], 3, k.red, 3, 16).ball(3, k.red, -23, 63, 13).disc(1.4, 3, silver, -23, 63, -5, 'z', 10).box(6.8, 0.7, 2, black, -23, 66, 1).box(6.8, 0.7, 2, black, -23, 66, 9); p.rod([24, 78, 88], [26, 126, 99], 0.35, k.white, 0.25, 6).ball(0.8, k.red, 26, 126, 99);
  if (k.b.lightbar) { p.add(part('light-bar'), black); for (let i = 0; i < 10; i++) p.ball(1.9, k.lens, -24.7 + i * 5.5, 94.6, -31.6, 1, 1, 0.5, 12); }
  p.raise(5); // Room for the big tyres.
  return { lamp: [0, 85, -99], mount: [0, 97, -62], rack: { y: 102.8, z: 4, x: 24, l: 20 }, bar: null, spare: { at: [0, 98, 67], lean: 0.57, legs: [[27, 80, 61], [27, 90, 45]] }, snorkel: { from: [30, 80, -48], foot: [34.6, 82, -33], top: [30, 106, -21] }, bumper: { y: 66, z: -104 } };
}
