// The Flite Test Mighty Mini Tiny Twig, in millimetres from its balance point. Span and length are
// Flite Test's; every other proportion and the colours come from their product photo.
// Model axes: x right, y up, z to the rear.
import * as THREE from 'three';
import { discMaterial } from './model.js';

const BLUE = '#1a3259', RED = '#b3141f', WHITE = '#f1f1ef';
const HALF = 371.5, LE = -44, TE = 116, HINGE = 78, ROOT = 149;

function canvas(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); g.fillStyle = WHITE; g.fillRect(0, 0, w, h); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;
}
/** Red and white bars behind a blue leading edge, as on the wing and the tailplane. */
function bars(g, w, h, n, band) {
  for (let i = 0; i < n; i += 2) { g.fillStyle = RED; g.fillRect((i * w) / n, 0, w / n + 0.5, h); }
  g.fillStyle = BLUE; g.fillRect(0, 0, w, h * band);
  g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(0, h * band, w, 2);
}
/** Brush lettering: each word on its own baseline, slanted and stretched by hand. */
function brush(g, words) {
  g.fillStyle = '#0c0c0e'; g.strokeStyle = '#0c0c0e'; g.lineCap = 'round'; g.lineJoin = 'round';
  for (const [text, x, y, size, tilt] of words) {
    g.save(); g.translate(x, y); g.rotate(tilt); g.transform(1, 0, -0.28, 1, 0, 0);
    g.font = `italic 700 ${size}px "Barlow Semi Condensed", sans-serif`; g.lineWidth = size * 0.085;
    let at = 0;
    for (const [i, ch] of [...text].entries()) {
      g.save(); g.translate(at, Math.sin(i * 2.3) * size * 0.05); g.rotate(Math.sin(i * 1.7 + 1) * 0.07); g.fillText(ch, 0, 0); g.strokeText(ch, 0, 0); g.restore();
      at += g.measureText(ch).width * 1.06;
    }
    g.restore();
  }
}

// Folded foam-board section: flat underneath, blunt nose, highest a third of the way back.
const T = 17;
const top = (z) => { const t = (z - LE) / (TE - LE); return 9 + 2.5 + T * 2.6 * (Math.sqrt(Math.max(t, 0)) * 0.62 * (1 - t) + t * (1 - t) * 0.34) ; };
const bottom = (z) => { const t = (z - LE) / (TE - LE); return t < 0.06 ? 9 + 2.5 * (1 - t / 0.06) ** 2 : 9; };

/** A slab between two curves of z, with the planform texture on top. */
function slab(x0, x1, z0, z1, up, low, u, v, N = 16) {
  const pos = [], uv = [], idx = [], quad = (a, b, c, d) => {
    const n = pos.length / 3;
    for (const p of [a, b, c, d]) { pos.push(...p); uv.push(u(p[0]), v(p[2])); }
    idx.push(n, n + 1, n + 2, n, n + 2, n + 3);
  };
  const Z = (i) => z0 + (z1 - z0) * (i / N) ** 1.5;
  for (let i = 0; i < N; i++) quad([x0, up(Z(i)), Z(i)], [x0, up(Z(i + 1)), Z(i + 1)], [x1, up(Z(i + 1)), Z(i + 1)], [x1, up(Z(i)), Z(i)]);
  const split = idx.length;
  for (let i = 0; i < N; i++) {
    const a = Z(i), b = Z(i + 1);
    quad([x0, low(a), a], [x1, low(a), a], [x1, low(b), b], [x0, low(b), b]);
    quad([x1, low(a), a], [x1, up(a), a], [x1, up(b), b], [x1, low(b), b]);
    quad([x0, low(a), a], [x0, low(b), b], [x0, up(b), b], [x0, up(a), a]);
  }
  quad([x0, low(z0), z0], [x0, up(z0), z0], [x1, up(z0), z0], [x1, low(z0), z0]);
  quad([x0, low(z1), z1], [x1, low(z1), z1], [x1, up(z1), z1], [x0, up(z1), z1]);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.addGroup(0, split, 0); g.addGroup(split, idx.length - split, 1);
  g.computeVertexNormals();
  // Smooth normals over the curved top.
  for (let i = 0; i < N * 4; i++) { const z = pos[i * 3 + 2], d = (up(z + 0.5) - up(Math.max(z - 0.5, z0))) / (z - 0.5 < z0 ? z - z0 + 0.5 : 1), l = Math.hypot(1, d); g.attributes.normal.setXYZ(i, 0, 1 / l, -d / l); }
  return g;
}

export function buildPlane() {
  const root = new THREE.Group(), mm = new THREE.Group(); mm.scale.setScalar(0.001); root.add(mm);
  const std = (color, roughness = 0.6, more = {}) => new THREE.MeshStandardMaterial({ color, roughness, ...more });
  const foam = std(WHITE, 0.62, { emissive: WHITE, emissiveIntensity: 0.16 }), black = std('#101112', 0.5), rubber = std('#151515', 0.92), wire = std('#a9adb0', 0.3, { metalness: 0.9 });
  const add = (geo, mat, x = 0, y = 0, z = 0, parent = mm) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m; };
  const box = (w, h, d, mat, x, y, z, parent) => add(new THREE.BoxGeometry(w, h, d), mat, x, y, z, parent);
  const rod = (a, b, r, mat, parent = mm) => {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A);
    const m = add(new THREE.CylinderGeometry(r, r, d.length(), 12), mat, 0, 0, 0, parent);
    m.position.copy(A).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return m;
  };

  // Wing: 13 bars tip to tip, lettering that reads from behind.
  const wingTop = canvas(4096, 882, (g, w, h) => {
    bars(g, w, h, 13, 0.37);
    brush(g, [['FLITE', w * 0.115, h * 0.66, 250, 0.06], ['TEST', w * 0.2, h * 0.93, 250, 0.06], ['Tiny', w * 0.605, h * 0.6, 150, 0.04], ['TWIG', w * 0.67, h * 0.86, 290, 0.05]]);
    // The scored hinge line of the ailerons.
    g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 3; const y = h * ((HINGE - LE) / (TE - LE));
    for (const [a, b] of [[0, HALF - ROOT], [HALF + ROOT, 2 * HALF]]) { g.beginPath(); g.moveTo((a / (2 * HALF)) * w, y); g.lineTo((b / (2 * HALF)) * w, y); g.stroke(); }
  });
  const skin = std('#fff', 0.42, { map: wingTop });
  const underMap = canvas(2048, 256, (g, w, h) => { for (const i of [0, 12]) { g.fillStyle = RED; g.fillRect((i * w) / 13, 0, w / 13, h); } });
  // Sun shines through white foam, so its shaded underside is never really dark.
  const under = std('#fff', 0.55, { map: underMap, emissive: '#fff', emissiveMap: underMap, emissiveIntensity: 0.3 });
  const u = (x) => (x + HALF) / (2 * HALF), v = (z) => 1 - (z - LE) / (TE - LE), wing = [skin, under];
  add(slab(-ROOT, ROOT, LE, TE, top, bottom, u, v), wing);
  const ailerons = [];
  for (const s of [-1, 1]) {
    const [a, b] = s < 0 ? [-HALF, -ROOT] : [ROOT, HALF];
    add(slab(a, b, LE, HINGE, top, bottom, u, v), wing);
    const hinge = new THREE.Group(); hinge.position.set(0, top(HINGE), HINGE); mm.add(hinge); ailerons.push(hinge);
    add(slab(a + s * 0 + (s > 0 ? 1.5 : 0), b - (s < 0 ? 1.5 : 0), HINGE, TE, top, (z) => Math.min(bottom(z), top(z) - 2) + (z - HINGE < 3 ? 2.5 : 0), u, v, 4).translate(0, -top(HINGE), -HINGE), wing, 0, 0, 0, hinge);
    rod([s * 215, 6, 52], [s * 215, 2, 92], 0.7, wire); box(9, 5, 20, black, s * 215, 7, 44);
  }

  // Fuselage: a tapered box, striped on the sides.
  const STATIONS = [[-228, 25, 8, -46], [-60, 26, 11, -48], [30, 26, 11, -48], [120, 24, 11, -40], [225, 11, 2, -27], [304, 4, -2, -20]];
  const side = std('#fff', 0.6, { map: canvas(1024, 256, (g, w, h) => { g.fillStyle = BLUE; g.fillRect(0, h * 0.4, w, h * 0.06); g.fillStyle = RED; g.fillRect(0, h * 0.5, w, h * 0.055); }) });
  {
    const pos = [], uv = [], idx = [[], []];
    const quad = (k, ps, uvs) => { const n = pos.length / 3; ps.forEach((p, i) => { pos.push(...p); uv.push(...uvs[i]); }); idx[k].push(n, n + 1, n + 2, n, n + 2, n + 3); };
    const U = [[0, 0], [1, 0], [1, 1], [0, 1]];
    for (let i = 0; i < STATIONS.length - 1; i++) {
      const [z0, w0, t0, b0] = STATIONS[i], [z1, w1, t1, b1] = STATIONS[i + 1];
      quad(0, [[w0, b0, z0], [w1, b1, z1], [w1, t1, z1], [w0, t0, z0]].reverse(), [...U].reverse());
      quad(0, [[-w0, b0, z0], [-w1, b1, z1], [-w1, t1, z1], [-w0, t0, z0]], U);
      quad(1, [[-w0, t0, z0], [-w1, t1, z1], [w1, t1, z1], [w0, t0, z0]], U);
      quad(1, [[-w0, b0, z0], [w0, b0, z0], [w1, b1, z1], [-w1, b1, z1]], U);
    }
    const [zb, wb, tb, bb] = STATIONS.at(-1); quad(1, [[-wb, bb, zb], [wb, bb, zb], [wb, tb, zb], [-wb, tb, zb]], U);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex([...idx[0], ...idx[1]]); g.addGroup(0, idx[0].length, 0); g.addGroup(idx[0].length, idx[1].length, 1); g.computeVertexNormals();
    add(g, [side, foam]);
  }
  // Battery hatch with its finger hole, firewall, motor.
  box(43, 2.4, 160, foam, 0, 10.4, -142); box(14, 0.6, 20, black, 0, 11.7, -112);
  box(47, 50, 1, black, 0, -19, -228.4);
  const motor = add(new THREE.CylinderGeometry(11.5, 11.5, 16, 28).rotateX(Math.PI / 2), black, 0, -18, -238); motor.castShadow = false;
  box(3, 46, 8, foam, -23.5, -19, -232); box(3, 46, 8, foam, 23.5, -19, -232);

  // Propeller and spinner.
  const prop = new THREE.Group(); prop.position.set(0, -18, -250); mm.add(prop);
  const spinner = new THREE.LatheGeometry([[0, -26], [5, -24.5], [10, -19], [14, -10], [15.5, -1], [15.5, 4], [0, 4]].map(([r, y]) => new THREE.Vector2(r, -y)), 32).rotateX(-Math.PI / 2);
  add(spinner, std(WHITE, 0.4, { side: THREE.DoubleSide }), 0, 0, 0, prop);
  const bladeMat = std('#0d0d0e', 0.35, { transparent: true, side: THREE.DoubleSide }), blades = [];
  for (const s of [0, Math.PI]) {
    const N = 14, pos = [], idx = [];
    for (let i = 0; i <= N; i++) {
      const r = 9 + (67.2 * i) / N, t = i / N, c = 5.2 + 5 * Math.sin(Math.PI * Math.min(t * 1.25, 1) ** 0.8) * (t < 0.8 ? 1 : 1) - 3.6 * t ** 4, th = Math.atan(76.2 / (2 * Math.PI * r));
      for (const k of [-1, 1]) pos.push(k * c * Math.cos(th), r, k * c * Math.sin(th));
      if (i < N) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const b = add(g, bladeMat, 0, 0, 0, prop); b.rotation.z = s; blades.push(b);
  }
  const disc = new THREE.Mesh(new THREE.CircleGeometry(77, 64).rotateX(-Math.PI / 2), discMaterial(76.2, 'float chord(float r){ return 17.; }', '', 1.4));
  disc.rotation.x = Math.PI / 2; disc.position.set(0, -18, -251); disc.renderOrder = 3; mm.add(disc);

  // Rubber bands crossed over the wing, on dowels through the fuselage.
  const band = std('#d8b98c', 0.8);
  for (const z of [-58, 126]) rod([-33, 2, z], [33, 2, z], 1.8, std('#c79a62', 0.7));
  for (const s of [-1, 1]) for (const o of [-1.6, 1.6]) {
    const path = [[s * 30, 1, -58], [s * 29, 12, -52], [s * 25, 21, -36], [s * 14, 27.6, 0], [0, 27.4 + (s > 0 ? 2 : 0), 35], [-s * 14, 23.5, 72], [-s * 27, 14, 118], [-s * 30, 2, 126]];
    add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(path.map(([x, y, z]) => new THREE.Vector3(x + o, y, z))), 48, 1.9, 6).scale(1, 1, 1), band);
  }

  // Wire gear and foam wheels.
  const wheels = [];
  for (const s of [-1, 1]) {
    rod([s * 20, -46, -52], [s * 78, -90, -54], 1.1, wire); rod([s * 78, -90, -54], [s * 101, -90, -54], 1.1, wire);
    const w = new THREE.Group(); w.position.set(s * 88, -90, -54); mm.add(w); wheels.push(w);
    const tyre = new THREE.LatheGeometry([[11, -8], [19, -8.5], [23.5, -6], [25, 0], [23.5, 6], [19, 8.5], [11, 8]].map(([r, y]) => new THREE.Vector2(r, y)), 36).rotateZ(Math.PI / 2);
    add(tyre, std('#151515', 0.92, { side: THREE.DoubleSide }), 0, 0, 0, w);
    add(new THREE.CylinderGeometry(11.5, 11.5, 14, 28).rotateZ(Math.PI / 2), std('#dcdcda', 0.5), 0, 0, 0, w);
    for (let i = 0; i < 4; i++) { const a = (i * Math.PI) / 2; add(new THREE.CylinderGeometry(1.8, 1.8, 14.4, 10).rotateZ(Math.PI / 2), black, 0, Math.cos(a) * 7, Math.sin(a) * 7, w); }
    add(new THREE.CylinderGeometry(3, 3, 19, 12).rotateZ(Math.PI / 2), wire, 0, 0, 0, w);
  }
  rod([0, -20, 284], [0, -35, 300], 1, wire);

  // Tailplane and elevator.
  const S = 115, tz0 = 238, tz1 = 310, eh = 284, flat = (y) => () => y;
  const tailTop = std('#fff', 0.45, { map: canvas(1200, 376, (g, w, h) => { bars(g, w, h, 11, 0.4); g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, h * 0.64); g.lineTo(w, h * 0.64); g.stroke(); }) });
  const tu = (x) => (x + S) / (2 * S), tv = (z) => 1 - (z - tz0) / (tz1 - tz0);
  add(slab(-S, S, tz0, eh, flat(0), flat(-5), tu, tv, 2), [tailTop, foam]);
  const elevator = new THREE.Group(); elevator.position.set(0, 0, eh); mm.add(elevator);
  add(slab(-S, S, eh + 0.6, tz1, flat(0), flat(-5), tu, tv, 2).translate(0, 0, -eh), [tailTop, foam], 0, 0, 0, elevator);

  // Fin and rudder, with the blue and red edge and the little stick bird.
  const finMap = canvas(660, 780, (g, w, h) => {
    const X = (z) => ((z - 215) / 110) * w, Y = (y) => h - (y / 130) * h;
    const edge = (off, width, color) => { g.strokeStyle = color; g.lineWidth = (width / 110) * w; g.lineJoin = 'miter'; g.beginPath(); g.moveTo(X(222 + off * 1.15 - 6), Y(-10)); g.lineTo(X(290 + off * 0.75), Y(124 - off)); g.lineTo(X(330), Y(128.5 - off)); g.stroke(); };
    edge(8, 9, BLUE); edge(16.5, 2.6, RED);
    g.strokeStyle = g.fillStyle = '#0c0c0e'; g.lineWidth = 7; g.lineCap = 'round'; g.save(); g.translate(X(293), Y(64)); g.rotate(-0.95);
    g.beginPath(); g.ellipse(0, 0, 44, 13, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(40, 0); g.lineTo(66, -8); g.moveTo(-20, 8); g.quadraticCurveTo(-52, 36, -74, 8); g.moveTo(-40, 24); g.lineTo(-52, 58); g.stroke(); g.beginPath(); g.arc(-58, 66, 15, 0, 7); g.stroke(); g.restore();
  });
  const finSkin = std('#fff', 0.5, { map: finMap });
  const plate = (pts, parent, dz) => {
    const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(([z, y]) => new THREE.Vector2(z, y))), { depth: 5, bevelEnabled: false });
    const p = g.attributes.position, q = g.attributes.uv; for (let i = 0; i < p.count; i++) q.setXY(i, (p.getX(i) - 215) / 110, p.getY(i) / 130);
    g.translate(-dz, 0, -2.5).rotateY(-Math.PI / 2); add(g, [finSkin, foam], 0, 0, 0, parent);
  };
  const H = 281;
  plate([[222, 0], [H, 0], [H, 103]], mm, 0);
  const rudder = new THREE.Group(); rudder.position.z = H; mm.add(rudder);
  plate([[H + 0.8, 6], [305, 6], [322, 126], [290, 122], [H + 0.8, 104.5]], rudder, H);
  box(8, 9, 1.4, black, 4, 12, 285); rod([12, -10, 150], [7, 12, 284], 0.7, wire);

  let turn = 0;
  return {
    root, disc,
    setColor() {},
    setLight(c) { disc.material.uniforms.light.value.copy(c); },
    update(s, dt) {
      prop.rotation.z = -s.rotor_angle;
      const blur = THREE.MathUtils.smoothstep(s.rotor, 60, 260);
      bladeMat.opacity = 1 - blur; for (const b of blades) { b.visible = blur < 0.99; b.castShadow = blur < 0.5; }
      disc.visible = blur > 0.01; const n = disc.material.uniforms;
      n.fade.value = blur; n.phase.value = -s.rotor_angle; n.chop.value = 1 - THREE.MathUtils.smoothstep(s.rotor, 200, 700);
      ailerons[0].rotation.x = s.ail; ailerons[1].rotation.x = -s.ail;
      elevator.rotation.x = -s.ele; rudder.rotation.y = s.rud;
      if (s.contacts > 0) turn += (Math.hypot(s.vel[0], s.vel[2]) / 0.025) * dt;
      for (const w of wheels) w.rotation.x = -turn;
    },
  };
}
