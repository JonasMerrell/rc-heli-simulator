// The extras that fit every truck: roof rack with luggage, light bar, spare wheel, snorkel and winch bumper.
// `at` is what the body returned: where each of them goes.
import * as THREE from 'three';
import { mix, plain } from './trucks-kit.js';

export function extras(p, k, at, { wheelAt, holder, R, W, grow }) {
  const { b, black, trim, steel, silver, red, dark } = k, orange = plain('#c65a17', 0.6), olive = plain('#5b6242', 0.65), tan = plain('#9b8257', 0.95), roll = plain('#3b5a6b', 0.95);
  if (b.rack) {
    const { y, z, x, l } = at.rack, f = y + 3.4, r = 0.95, a = z - l, e = z + l;
    for (const h of [f, f + 6]) p.tube([[-x, h, a], [x, h, a], [x, h, e], [-x, h, e], [-x, h, a]], r, trim, 8);
    for (const s of [-1, 1]) { for (const t of [0.08, 0.5, 0.92]) p.rod([s * x, f, mix(a, e, t)], [s * x, f + 6, mix(a, e, t)], r * 0.85, trim, r * 0.85, 8); for (const t of [0.15, 0.85]) p.rod([s * (x - 1), y - 2.6, mix(a, e, t)], [s * (x - 1), f, mix(a, e, t)], 1.2, black, 1.2, 8).box(4, 1.2, 4, black, s * (x - 1), y - 1.8, mix(a, e, t)); }
    for (const s of [-0.5, 0, 0.5]) p.rod([s * x, f, a], [s * x, f + 6, a], r * 0.85, trim, r * 0.85, 8).rod([s * x, f, e], [s * x, f + 6, e], r * 0.85, trim, r * 0.85, 8);
    const n = Math.round(l / 2.6); for (let i = 1; i < n; i++) p.box(2 * x, 0.8, 1.7, trim, 0, f, mix(a, e, i / n));
    // A rolled mat, a box, two cans, and straps over them.
    const g = f + 0.6; p.rod([-x + 4, g + 4, a + 5], [x * 0.35, g + 4, a + 5], 4, roll, 4, 18); for (const q of [-x + 9, x * 0.15]) p.disc(4.15, 1.4, black, q, g + 4, a + 5, 'x', 18); p.disc(1.4, 0.4, dark, x * 0.35 + 0.1, g + 4, a + 5, 'x', 12);
    p.block(x * 0.95, 9, l * 0.85, 1, plain('#33373a', 0.7), -x * 0.45, g + 4.5, z + l * 0.42).box(x * 0.97, 0.8, l * 0.87, dark, -x * 0.45, g + 6.4, z + l * 0.42); for (const s of [-1, 1]) p.box(1.4, 9.5, l * 0.88, orange, -x * 0.45 + s * x * 0.26, g + 4.6, z + l * 0.42).block(3, 2, 1, 0.3, steel, -x * 0.45 + s * x * 0.26, g + 6, z - l * 0.02);
    for (const [i, m] of [[0, red], [1, olive]]) { const q = z + l * (0.12 + i * 0.5); p.block(12, 10, l * 0.36, 1.2, m, x * 0.5, g + 5, q).disc(1.4, 1.6, black, x * 0.5 + 3.6, g + 10.6, q, 'y', 10).block(5, 1.2, 1.4, 0.4, m, x * 0.5 - 2, g + 11, q); } p.box(1.6, 0.6, l * 0.95, black, x * 0.5, g + 10.4, z + l * 0.37);
    p.block(9, 5, 9, 1.6, tan, x * 0.68, g + 2.5, a + 6);
  }
  if (b.lightbar && at.bar) {
    const { y, z, x } = at.bar, h = y + 4.6; p.block(2 * x, 6.4, 4.4, 1, black, 0, h, z).both((s) => p.box(1.4, 7, 5, silver, s * (x + 0.4), h, z).rod([s * (x - 6), y - 1.6, z + 3], [s * (x - 6), h - 1, z + 1], 1.1, black)); for (let i = 0; i < 6; i++) p.box(2 * x - 3, 0.5, 1.2, black, 0, h - 2.4 + i, z + 2.4);
    const n = Math.floor((2 * x - 3) / 5.4); for (let i = 0; i < n; i++) { const q = (i - (n - 1) / 2) * 5.4; p.disc(2.35, 0.4, silver, q, h, z - 2.2, 'z', 14).ball(2.1, k.lens, q, h, z - 2.3, 1, 1, 0.45, 12); }
  }
  if (b.spare) {
    // The wheel lies in its holder: `lean` turns it from flat (0) towards standing across the truck (90 degrees).
    const { at: [x, y, z], lean, legs, carrier } = at.spare, g = new THREE.Group(), out = W / 2 - (carrier ? 12 : 11), tall = carrier ? Math.max(0, R - y + 22) + grow * 0.4 : 0; holder.add(g);
    const down = carrier ? 0 : grow; // A bigger wheel lies lower down the slope.
    g.position.set(x, y + (carrier ? tall : out * Math.cos(lean) - down * Math.sin(lean)), z + (carrier ? out : out * Math.sin(lean) + down * Math.cos(lean))); g.rotation.set(lean, 0, 0); const t = new THREE.Group(); t.rotation.z = Math.PI / 2; g.add(t); wheelAt(t, 1);
    const c = g.position; if (carrier) { const back = z - 14; p.tube([[x - 14, 50, back], [x - 14, 50, back + 3], [x - 4, c.y - 2, back + 5], [x + 4, c.y - 2, back + 5], [x + 14, 50, back + 3], [x + 14, 50, back]], 1.5, trim).disc(6, 3, trim, x, c.y, back + 5.5, 'z', 18).rod([x, c.y, back + 5], [x, c.y, c.z + 5], 1.6, steel); }
    else { for (const [lx, ly, lz] of legs) p.tube([[-lx, ly, lz], [lx, ly, lz]], 1.4, trim); const n = [0, Math.cos(lean), Math.sin(lean)]; p.rod([x, c.y - n[1] * 14, c.z - n[2] * 14], [x, c.y + n[1] * 7, c.z + n[2] * 7], 1.5, steel).disc(3.4, 1.4, red, x, c.y + n[1] * 6.4, c.z + n[2] * 6.4, 'y', 14); }
  }
  if (b.snorkel) {
    const { from: [ax, ay, az], foot: [bx, by, bz], top: [cx, cy, cz] } = at.snorkel, r = 1.9;
    p.block(5, 5.4, 8, 1.3, black, ax + 0.6, ay, az).wire([[ax + 1.6, ay + 0.6, az], [ax + 2.6, ay + 1.6, az + (bz - az) * 0.35], [bx + 1.8, by - 1, bz - 3], [bx + 1.7, by + 4, bz + 0.4]], r + 0.2, black, 22, 10).tube([[bx + 1.7, by + 4, bz + 0.4], [cx + 1.6, cy, cz]], r, black).rod([cx + 1.6, cy - 1, cz], [cx + 1.6, cy + 3, cz], r + 0.7, black).block(6.4, 7, 6, 1.4, black, cx + 1.6, cy + 6, cz - 0.6);
    for (let i = 0; i < 4; i++) p.box(5, 0.8, 0.5, dark, cx + 1.6, cy + 3.8 + i * 1.5, cz - 3.7); for (const t of [0.35, 0.8]) p.block(3, 1.6, 4.8, 0.4, silver, mix(bx + 0.5, cx + 0.4, t), mix(by + 4, cy, t), mix(bz, cz, t));
  }
  if (b.bumper && at.bumper) {
    // Short, so that the turned front wheels pass beside it.
    const { y, z: z0 } = at.bumper, z = z0 - grow * 0.75, h = 12.5;
    p.block(2 * h, 8, 3, 0.9, trim, 0, y, z - 9).block(2 * h, 2, 14, 0.7, trim, 0, y - 4.4, z - 3).both((s) => p.block(2.2, 9, 15, 0.7, trim, s * (h - 1), y, z - 3).box(3, 5, z0 - z + 24, black, s * 9.4, y - 1.4, z + (z0 - z) / 2 + 12));
    p.rod([-8, y + 1.4, z - 2], [8, y + 1.4, z - 2], 3.2, plain('#8d8f90', 0.45, 0.6), 3.2, 18).both((s) => p.disc(4.6, 1.8, black, s * 8.4, y + 1.4, z - 2, 'x', 18)).block(9, 7, 9, 1, black, 0, y + 7.6, z - 0.4); for (let i = 0; i < 9; i++) p.add(new THREE.TorusGeometry(3.3, 0.45, 5, 18).rotateY(Math.PI / 2), plain('#b9a67a', 0.8), -6 + i * 1.5, y + 1.4, z - 2);
    p.block(12, 4.6, 1.8, 0.8, silver, 0, y + 0.6, z - 11).block(7.4, 1.8, 0.8, 0.4, dark, 0, y + 0.6, z - 12).wire([[0, y + 0.6, z - 11], [0.6, y - 1, z - 13.6], [3.4, y - 3.4, z - 13]], 0.55, plain('#b9a67a', 0.8), 14).add(new THREE.TorusGeometry(2, 0.75, 7, 14, 4.6).rotateZ(1.2), red, 4.6, y - 5, z - 12.6);
    for (const s of [-1, 1]) p.add(new THREE.TorusGeometry(2, 0.7, 7, 16, Math.PI * 1.5).rotateZ(Math.PI * 0.75), red, s * 9.4, y - 5.6, z - 10.6).disc(1, 1, steel, s * 9.4, y + 2, z - 10.6, 'z', 8);
    p.tube([[-h + 1.4, y + 3, z - 9], [-h + 3.4, y + 14, z - 10], [h - 3.4, y + 14, z - 10], [h - 1.4, y + 3, z - 9]], 1.4, trim);
  }
}
