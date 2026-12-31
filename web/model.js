// The GooSky Legend S1, built in millimetres from GooSky's dimension drawing.
// Model axes: x right, y up from the skid soles, z to the rear, z = 0 at the rotor hub.
import * as THREE from 'three';

export const COLORS = { green: '#b4f000', pink: '#ff2f86', white: '#f3f4f2' };
const MAST_TILT = 0.0785;
const CG = new THREE.Vector3(0, 35.5, 4.1);
const HUB_Y = 87;

const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
function curve(points) {
  return (z) => {
    if (z <= points[0][0]) return points[0][1];
    for (let i = 1; i < points.length; i++) {
      if (z <= points[i][0]) {
        const [p0, p1, p2, p3] = [points[Math.max(i - 2, 0)], points[i - 1], points[i], points[Math.min(i + 1, points.length - 1)]];
        const t = (z - p1[0]) / (p2[0] - p1[0]);
        const m1 = ((p2[1] - p0[1]) / (p2[0] - p0[0])) * (p2[0] - p1[0]);
        const m2 = ((p3[1] - p1[1]) / (p3[0] - p1[0])) * (p2[0] - p1[0]);
        const t2 = t * t, t3 = t2 * t;
        return (2 * t3 - 3 * t2 + 1) * p1[1] + (t3 - 2 * t2 + t) * m1 + (3 * t2 - 2 * t3) * p2[1] + (t3 - t2) * m2;
      }
    }
    return points[points.length - 1][1];
  };
}

// Canopy outline, traced from the side view.
const yTop = curve([[-81, 39], [-75, 45], [-68, 50], [-52, 59], [-37, 65.5], [-23, 69.5], [-15, 71.5], [0, 71], [19, 67], [40, 59]]);
const yBot = curve([[-81, 37.5], [-73, 30], [-62, 19.5], [-52, 14.5], [-41, 13], [-16, 13.5], [40, 13.5]]);
const halfW = curve([[-81, 11], [-70, 14], [-55, 17], [-35, 19.3], [-10, 20], [15, 18.5], [30, 14], [40, 9]]);
const Z0 = -81, Z1 = 40;

function canopyPoint(z, v, out) {
  const s = Math.abs(v), a = (s * Math.PI) / 2, n = 2 / 2.7;
  const top = yTop(z), h = top - yBot(z);
  const drop = 1 - Math.pow(Math.max(Math.cos(a), 0), n);
  const taper = 1 - 0.42 * THREE.MathUtils.smoothstep(drop, 0.25, 1);
  out.set(Math.sign(v) * halfW(z) * Math.pow(Math.sin(a), n) * taper, top - h * drop, z);
  return out;
}

const PX = 8; // side artwork pixels per millimetre
function sideArt(color, mirrored) {
  const c = document.createElement('canvas');
  c.width = 128 * PX; c.height = 72 * PX;
  const g = c.getContext('2d');
  // Map millimetres to the canvas; the mirrored copy keeps lettering readable on the right side.
  const X = (z) => (z + 84) * PX, Y = (y) => (74 - y) * PX;
  const poly = (pts, close = true) => { g.beginPath(); pts.forEach(([z, y], i) => g[i ? 'lineTo' : 'moveTo'](X(z), Y(y))); if (close) g.closePath(); };
  g.fillStyle = color; g.fillRect(0, 0, c.width, c.height);
  const hexes = (pts, bg) => {
    g.save(); poly(pts); g.clip(); g.fillStyle = bg; g.fill();
    g.strokeStyle = 'rgba(120,125,120,.55)'; g.lineWidth = 2.4;
    const r = 15;
    for (let j = 0; j < 45; j++) for (let i = 0; i < 50; i++) {
      const cx = i * r * 1.732 + (j % 2) * r * 0.866, cy = j * r * 1.5;
      g.beginPath();
      for (let k = 0; k < 6; k++) { const q = (k * Math.PI) / 3 + Math.PI / 6; g[k ? 'lineTo' : 'moveTo'](cx + r * 0.92 * Math.cos(q), cy + r * 0.92 * Math.sin(q)); }
      g.closePath(); g.stroke();
    }
    g.restore();
  };
  // Hexagon panel ahead of the opening, and the fading one along the chin.
  hexes([[-63, 47], [-50, 55.5], [-41.5, 58.5], [-43, 52], [-52, 47.8]], '#15181a');
  hexes([[-46, 24], [-33, 19.5], [-14, 14], [-14, 10], [-52, 10]], 'rgba(30,34,34,.8)');
  // The black pinstripe that follows the roof line.
  g.strokeStyle = '#111'; g.lineWidth = 5; g.lineJoin = 'round';
  g.beginPath();
  for (let z = -80; z <= 38; z += 2) { const y = yTop(z) - 4.2 * THREE.MathUtils.smoothstep(z, -81, -50) - 0.6; g[z > -80 ? 'lineTo' : 'moveTo'](X(z), Y(y)); }
  g.stroke();
  // Blue slashes on the chin.
  g.fillStyle = '#2aa3dc';
  for (let i = 0; i < 4; i++) {
    const a = i * 4.4;
    poly([[-70 + a, 31 - a * 0.75], [-62 + a, 32 - a * 0.7], [-50 + a * 0.6, 33.5 - a * 1.1], [-51.5 + a * 0.6, 31 - a * 1.1], [-62 + a, 28.6 - a * 0.7]]);
    g.fill();
  }
  poly([[10, 70], [17, 68.6], [14, 60], [5, 60]]); g.fill();
  poly([[19, 67], [24, 65.6], [21, 59], [16, 59]]); g.fill();
  const text = (t, z, y, size, fill, stroke, skew = -0.18) => {
    g.save(); g.translate(X(z), Y(y));
    if (mirrored) g.scale(-1, 1);
    g.transform(1, 0, skew, 1, 0, 0);
    g.font = `700 ${size * PX}px "Barlow Semi Condensed", "Arial Narrow", sans-serif`;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = size * 1.6; g.strokeText(t, 0, 0); }
    g.fillStyle = fill; g.fillText(t, 0, 0); g.restore();
  };
  text('S1', -20, 60.8, 9, '#2aa3dc', '#0c2430');
  text("GOOSKY", 13, 63.6, 4.2, '#fff', '#111');
  text('PERFORMANCE 3D', -64, 35.8, 2.8, '#111', null);
  return { c, X, Y };
}

function topArt(color) {
  const c = document.createElement('canvas');
  c.width = 128 * PX; c.height = 44 * PX;
  const g = c.getContext('2d');
  const X = (z) => (z + 84) * PX, Y = (x) => (x + 22) * PX;
  g.fillStyle = color; g.fillRect(0, 0, c.width, c.height);
  const chevron = (z, w, fill) => {
    g.fillStyle = fill; g.beginPath();
    g.moveTo(X(z), Y(0)); g.lineTo(X(z + 9), Y(-w)); g.lineTo(X(z + 14), Y(-w)); g.lineTo(X(z + 5), Y(0));
    g.lineTo(X(z + 14), Y(w)); g.lineTo(X(z + 9), Y(w)); g.closePath(); g.fill();
  };
  chevron(-35, 8.5, '#1c2f8c'); chevron(-33, 7.2, '#36b3e6');
  g.save(); g.translate(X(-64), Y(0)); g.rotate(-Math.PI / 2 + 0.45);
  g.font = `italic 700 ${5 * PX}px "Barlow Semi Condensed", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.strokeStyle = '#1a3a66'; g.lineWidth = 5; g.strokeText('LEGEND', 0, 0); g.fillStyle = '#36b3e6'; g.fillText('LEGEND', 0, 0); g.restore();
  return { c, X, Y };
}

function inside(pts, x, y) {
  let r = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [xi, yi] = pts[i], [xj, yj] = pts[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) r = !r;
  }
  return r;
}

// Everything the canopy leaves open at the side, from the drawing.
const MOUTH = [[-51.5, 38], [-46, 44.5], [-33.5, 51], [-15.5, 56.6], [4, 58.4], [21, 57], [31.5, 55.6], [41, 58], [41, 0], [-16, 0], [-16.4, 14.6], [-28, 19], [-41, 25.5], [-50.6, 34.6]];
const VENT = [[-55, 3.4], [-42, 2.6], [-31, 7.5], [-36, 11.5], [-48, 9.5]];

function canopyTexture(color) {
  const W = 1536, H = 1536;
  const left = sideArt(color, false), right = sideArt(color, true), top = topArt(color);
  const px = (a) => a.c.getContext('2d').getImageData(0, 0, a.c.width, a.c.height);
  const L = px(left), R = px(right), T = px(top);
  const out = new ImageData(W, H), p = new THREE.Vector3();
  for (let j = 0; j < H; j++) {
    const v = (j + 0.5) / H * 2 - 1;
    for (let i = 0; i < W; i++) {
      const z = lerp(Z0, Z1, (i + 0.5) / W);
      canopyPoint(z, v, p);
      const ax = Math.abs(p.x), roof = Math.abs(v) < 0.27;
      const art = roof ? T : p.x < 0 ? L : R, map = roof ? top : left;
      const sx = clamp(Math.round(map.X(z)), 0, art.width - 1);
      const sy = clamp(Math.round(map.Y(roof ? -p.x : p.y)), 0, art.height - 1);
      const s = (sy * art.width + sx) * 4, o = (j * W + i) * 4;
      out.data[o] = art.data[s]; out.data[o + 1] = art.data[s + 1]; out.data[o + 2] = art.data[s + 2];
      const mast = (z - 0.5) ** 2 / 190 + (p.x * p.x) / 95 < 1 && p.y > 64;
      const cut = (!roof && inside(MOUTH, z, p.y)) || inside(VENT, z, ax) || (p.y < 36 && ax < 9.2) || mast;
      out.data[o + 3] = cut ? 0 : 255;
    }
  }
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  c.getContext('2d').putImageData(out, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.flipY = false;
  return t;
}

function canopyGeometry() {
  const NZ = 90, NV = 72, pos = [], uv = [], idx = [], p = new THREE.Vector3();
  for (let i = 0; i <= NZ; i++) for (let j = 0; j <= NV; j++) {
    canopyPoint(lerp(Z0, Z1, i / NZ), (j / NV) * 2 - 1, p);
    pos.push(p.x, p.y, p.z); uv.push(i / NZ, j / NV);
    if (i < NZ && j < NV) { const a = i * (NV + 1) + j, b = a + NV + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}

function carbonTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d');
  for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) {
    const warp = (x + y) % 4 < 2;
    const s = g.createLinearGradient(x * 16, y * 16, x * 16 + (warp ? 16 : 0), y * 16 + (warp ? 0 : 16));
    s.addColorStop(0, warp ? '#1b1d1f' : '#101113'); s.addColorStop(0.5, warp ? '#33373a' : '#1d1f22'); s.addColorStop(1, warp ? '#191b1d' : '#0e0f10');
    g.fillStyle = s; g.fillRect(x * 16, y * 16, 16, 16);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(0.16, 0.16); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

export function label(text, w, h, { bg = '#0000', fg = '#fff', size = 0.7, extra } = {}) {
  const c = document.createElement('canvas'); c.width = Math.round(w * 16); c.height = Math.round(h * 16);
  const g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, c.width, c.height);
  g.font = `italic 700 ${c.height * size}px "Barlow Semi Condensed", sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = fg;
  g.fillText(text, c.width / 2, c.height / 2);
  if (extra) extra(g, c.width, c.height);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

// Main blade chord in millimetres by radius, from the photos: narrow root, wide shoulder, slim tip.
const chordAt = curve([[18, 9], [28, 11], [36, 19], [44, 24.5], [60, 24], [110, 20.5], [145, 17]]);

function bladeGeometry() {
  const N = 26, pos = [], uv = [], idx = [];
  const section = [[-0.32, 0], [-0.24, 0.55], [0, 0.75], [0.35, 0.4], [0.68, 0], [0.35, -0.35], [0, -0.55], [-0.24, -0.45]];
  for (let i = 0; i <= N; i++) {
    const r = lerp(18, 145, i / N), c = chordAt(r), th = lerp(2.0, 0.9, i / N);
    for (const [u, t] of [...section, section[0]]) { pos.push(r, t * th, u * c); uv.push(i / N, 0.68 - u); }
  }
  const M = section.length + 1;
  for (let i = 0; i < N; i++) for (let j = 0; j < M - 1; j++) { const a = i * M + j, b = a + M; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}

function bladeTexture() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 192;
  const g = c.getContext('2d');
  g.fillStyle = '#1a1b1d'; g.fillRect(0, 0, 1024, 192);
  const bar = (x, y, w, h, f) => { g.fillStyle = f; g.beginPath(); g.moveTo(x + h * 0.6, y); g.lineTo(x + w, y); g.lineTo(x + w - h * 0.6, y + h); g.lineTo(x, y + h); g.fill(); };
  bar(330, 92, 420, 8, '#e8eaec'); bar(520, 62, 250, 14, '#a3202c'); bar(470, 120, 90, 20, '#a3202c'); bar(640, 86, 60, 22, '#f2f3f4'); bar(780, 92, 200, 6, '#a3202c');
  g.fillStyle = '#f2f3f4'; g.font = 'italic 700 46px "Barlow Semi Condensed", sans-serif';
  g.fillText('S1', 390, 70); g.fillText('GOOSKY', 800, 76);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

// A spinning rotor, as the eye sees it: each radius covered in proportion to its blade chord.
export function discMaterial(radius, chord, tint, boost) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
    uniforms: { fade: { value: 0 }, light: { value: new THREE.Color(1, 1, 1) }, phase: { value: 0 }, chop: { value: 0 } },
    vertexShader: `varying vec2 p; varying vec3 vN, vV;
      void main(){ p = position.xz; vec4 m = modelViewMatrix * vec4(position,1.); vN = normalMatrix * vec3(0.,1.,0.); vV = -m.xyz; gl_Position = projectionMatrix * m; }`,
    fragmentShader: `varying vec2 p; varying vec3 vN, vV; uniform float fade, phase, chop; uniform vec3 light;
      ${chord}
      void main(){
        float r = length(p); if (r > ${radius.toFixed(1)}) discard;
        float a = ${boost.toFixed(2)} * chord(r) / (3.1416 * max(r, 1.));
        float an = atan(p.y, p.x) + phase;
        a *= 1. + chop * .55 * cos(2. * an);
        float edge = max(abs(dot(normalize(vN), normalize(vV))), .1);
        a = 1. - pow(1. - clamp(a, 0., .92), 1. / edge);
        vec3 c = vec3(.012); ${tint}
        a *= smoothstep(${radius.toFixed(1)}, ${(radius * 0.985).toFixed(1)}, r);
        gl_FragColor = vec4(c * light * 6., clamp(a, 0., .85) * fade);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
}

export function buildHeli() {
  const root = new THREE.Group(); // body axes, metres, origin at the centre of gravity
  const mm = new THREE.Group();
  mm.scale.setScalar(0.001);
  mm.rotation.x = MAST_TILT;
  mm.position.copy(CG).multiplyScalar(-0.001).applyAxisAngle(new THREE.Vector3(1, 0, 0), MAST_TILT);
  root.add(mm);

  const carbon = new THREE.MeshPhysicalMaterial({ map: carbonTexture(), roughness: 0.42, metalness: 0.1, clearcoat: 0.5, clearcoatRoughness: 0.25 });
  const nylon = new THREE.MeshStandardMaterial({ color: '#17181a', roughness: 0.55 });
  const black = new THREE.MeshStandardMaterial({ color: '#0f1011', roughness: 0.38 });
  const alu = new THREE.MeshStandardMaterial({ color: '#d5d8db', roughness: 0.24, metalness: 1 });
  const steel = new THREE.MeshStandardMaterial({ color: '#8d8f92', roughness: 0.3, metalness: 1 });
  const red = new THREE.MeshStandardMaterial({ color: '#b30f1a', roughness: 0.3, metalness: 0.75 });
  const copper = new THREE.MeshStandardMaterial({ color: '#8a3a1a', roughness: 0.45, metalness: 0.8 });
  const brass = new THREE.MeshStandardMaterial({ color: '#d2a03c', roughness: 0.28, metalness: 1 });
  const ivory = new THREE.MeshStandardMaterial({ color: '#d9d4c4', roughness: 0.6 });
  const paint = new THREE.MeshPhysicalMaterial({ roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.06, side: THREE.DoubleSide, alphaTest: 0.5 });
  const fin = new THREE.MeshPhysicalMaterial({ roughness: 0.35, clearcoat: 0.8, clearcoatRoughness: 0.1 });

  const add = (geo, mat, x = 0, y = 0, z = 0, parent = mm) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z, parent) => add(new THREE.BoxGeometry(w, h, d), mat, x, y, z, parent);
  const cyl = (r, h, mat, x, y, z, parent, r2 = r, seg = 28) => add(new THREE.CylinderGeometry(r, r2, h, seg), mat, x, y, z, parent);
  const rod = (a, b, r, mat, parent) => {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A);
    const m = cyl(r, d.length(), mat, 0, 0, 0, parent, r, 12);
    m.position.copy(A).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return m;
  };
  // A plate drawn in side view (z, y) and extruded across x.
  const plate = (pts, holes, thick, mat, x) => {
    const s = new THREE.Shape(pts.map(([z, y]) => new THREE.Vector2(z, y)));
    for (const h of holes) s.holes.push(new THREE.Path(h.map(([z, y]) => new THREE.Vector2(z, y))));
    const g = new THREE.ExtrudeGeometry(s, { depth: thick, bevelEnabled: true, bevelThickness: 0.15, bevelSize: 0.15, bevelSegments: 1 });
    g.translate(0, 0, -thick / 2); g.rotateY(-Math.PI / 2); // shape x -> z, extrusion -> -x
    return add(g, mat, x, 0, 0);
  };

  // Canopy.
  const canopy = add(canopyGeometry(), paint);
  canopy.name = 'canopy';

  // Carbon side frames, battery, electronics.
  const FRAME = [[-51, 37], [-22, 39.5], [-11, 36.5], [30, 40.5], [32, 38], [24, 15.5], [22, 12], [16, 12], [15, 19], [-10, 19.5], [-15, 13], [-24, 13], [-31, 19.5]];
  const HOLES = [[[-46, 34.5], [-22, 35.5], [-35.5, 23.5]], [[-33, 22.5], [-19, 34], [-14.5, 34], [-14.5, 21]], [[-10.5, 33.5], [26.5, 37], [20, 22], [-10.5, 22]]];
  plate(FRAME, HOLES, 1.2, carbon, 9.6); plate(FRAME, HOLES, 1.2, carbon, -9.6);
  box(17, 15, 36, new THREE.MeshStandardMaterial({ color: '#8f1018', roughness: 0.4 }), 0, 25.5, -36);
  const cell = label('300mAh', 34, 13, { bg: '#a5121b', extra: (g, w, h) => { g.fillStyle = '#46b14a'; g.fillRect(w * 0.76, h * 0.1, w * 0.2, h * 0.3); } });
  for (const s of [-1, 1]) {
    const m = add(new THREE.PlaneGeometry(34, 13), new THREE.MeshStandardMaterial({ map: cell, roughness: 0.4 }), s * 8.65, 25.5, -36);
    m.rotation.y = s * Math.PI / 2;
  }
  box(17.4, 15.4, 5, black, 0, 25.5, -55.5);
  for (const [i, col] of ['#151515', '#2f55c8', '#d92b1f'].entries()) {
    const mat = new THREE.MeshStandardMaterial({ color: col, roughness: 0.5 });
    const path = new THREE.CatmullRomCurve3([[i * 3 - 3, 30, -58], [i * 3 - 3, 25, -63], [i * 3 - 3, 17, -60], [i * 2 - 2, 13, -46], [i * 2 - 2, 12, -30]].map((p) => new THREE.Vector3(...p)));
    add(new THREE.TubeGeometry(path, 20, 0.9, 8), mat);
  }
  box(17, 1.2, 40, new THREE.MeshStandardMaterial({ color: '#1c2420', roughness: 0.5 }), 0, 41, -32);
  box(20, 1, 26, new THREE.MeshStandardMaterial({ color: '#14191a', roughness: 0.5 }), 0, 47, -36);
  box(6.5, 1.2, 6.5, black, 0, 48.1, -38); box(14, 5.5, 8, ivory, 0, 50.2, -26); box(5, 3, 4, alu, 6, 48.8, -44);
  for (const x of [-6, 6]) for (const z of [-46, -28]) cyl(1, 6, alu, x, 44, z);
  for (let i = 0; i < 3; i++) for (const s of [-1]) { cyl(1.6, 7, brass, s * 10.5, 43, -31 + i * 5.6); cyl(1.2, 2, alu, s * 10.5, 47.4, -31 + i * 5.6); }
  // Servos around the mast and their aluminium mounts.
  box(9, 20, 14, black, -13.5, 47, 14); box(9, 20, 14, black, 14, 47, 14); box(16, 13, 9, black, 0, 49, -12);
  box(1, 13, 10, red, -18.2, 47, 14); box(1, 13, 10, red, 18.7, 47, 14);
  box(24, 2, 26, alu, 0, 38.2, 6); box(18, 2.4, 22, alu, 0, 60, 4);
  box(15, 22, 11, nylon, 0, 50, 30.5);
  // Main motor.
  const motor = new THREE.Group(); motor.position.set(0, 26, 4.6); motor.rotation.x = -MAST_TILT; mm.add(motor);
  cyl(14.6, 6.4, black, 0, 0, 0, motor); cyl(14.7, 0.9, red, 0, 3.5, 0, motor); cyl(14.7, 0.7, red, 0, -3.3, 0, motor);
  cyl(5, 3, red, 0, 5, 0, motor); cyl(13, 0.6, copper, 0, 3.9, 0, motor, 13, 24);
  const wrap = label('GOOSKY', 45, 6, { bg: '#111213' }); wrap.wrapS = THREE.RepeatWrapping; wrap.repeat.set(2, 1);
  add(new THREE.CylinderGeometry(14.68, 14.68, 5.4, 40, 1, true), new THREE.MeshStandardMaterial({ map: wrap, roughness: 0.4 }), 0, 0, 0, motor);
  box(20, 1.6, 30, carbon, 0, 20.4, 4);

  // One-piece nylon landing gear.
  for (const s of [-1, 1]) {
    plate([[-34, 3], [-28, 0], [27, 0], [27, 1], [22, 2.8], [-27, 2.8], [-33.5, 3.4]], [], 3.4, nylon, s * 25.2);
    for (const z of [-20, 19]) {
      const leg = box(16, 2.4, 7, nylon, s * 17.2, 7.6, z); leg.rotation.z = s * -0.62; leg.rotation.y = 0;
      box(11, 2.6, 7, nylon, s * 6, 12.4, z);
    }
    const skid = add(new THREE.PlaneGeometry(26, 2.2), new THREE.MeshStandardMaterial({ map: label('GOOSKY', 26, 2.2, { size: 0.95 }), transparent: true, roughness: 0.5 }), s * 27.1, 1.4, -4);
    skid.rotation.y = s * Math.PI / 2;
  }

  // Boom and tail.
  const boom = new THREE.Group(); boom.position.set(0, 45.4, 34); boom.rotation.x = -0.074; mm.add(boom);
  box(5, 6.4, 142, black, 0, 0, 71, boom);
  const web = label('GOO-SKY.COM', 60, 5.6, { size: 0.86 });
  const stripe = new THREE.MeshStandardMaterial({ roughness: 0.5 });
  for (const s of [-1, 1]) {
    const m = add(new THREE.PlaneGeometry(60, 5.6), new THREE.MeshStandardMaterial({ map: web, transparent: true, roughness: 0.5 }), s * 2.56, 0, 56, boom);
    m.rotation.y = s * Math.PI / 2;
    box(0.1, 3, 5, stripe, s * 2.55, 0, 91, boom); box(0.1, 3, 1.4, stripe, s * 2.55, 0, 96, boom); box(0.1, 0.8, 16, stripe, s * 2.55, 1.1, 107, boom);
  }
  const FIN = [[155.7, 56.2], [169.2, 65.2], [172, 67], [171, 62.5], [175.5, 63.4], [183, 62.5], [184, 57], [180, 53.6], [169.2, 51.8], [172, 47.5], [194.8, 18.4], [190.8, 18], [160, 52]];
  plate(FIN, [], 1.3, fin, -3.4); plate([[160, 55.6], [162, 60], [182, 62], [183, 56], [168, 54]], [], 0.8, carbon, -4.4);
  plate([[158, 55], [162, 60.4], [183, 62], [184, 55.4], [168, 53.6]], [], 1.2, carbon, 3.4);
  for (const z of [162, 167.5, 178]) { const b = cyl(1.3, 9.4, steel, -0.4, 57.4 + (z - 162) * 0.06, z); b.rotation.z = Math.PI / 2; }
  const TAIL = new THREE.Vector3(9.4, 58.5, 180);
  const bell = cyl(6.6, 4.6, black, 6.2, TAIL.y, TAIL.z); bell.rotation.z = Math.PI / 2;
  const ring = cyl(6.7, 1, red, 4.2, TAIL.y, TAIL.z); ring.rotation.z = Math.PI / 2;
  const tail = new THREE.Group(); tail.position.copy(TAIL); mm.add(tail);
  const tailBlade = new THREE.MeshStandardMaterial({ color: '#111214', roughness: 0.4, transparent: true });
  const hubT = cyl(2.2, 3, red, 0.4, 0, 0, tail); hubT.rotation.z = Math.PI / 2;
  for (const s of [0, Math.PI]) {
    const arm = new THREE.Group(); arm.rotation.x = s; tail.add(arm);
    const shape = new THREE.Shape([[-1.4, 1.5], [-3.4, 9], [-3.1, 26.5], [2.4, 26.5], [3, 9], [1.4, 1.5]].map((p) => new THREE.Vector2(...p)));
    const g = new THREE.ExtrudeGeometry(shape, { depth: 0.7, bevelEnabled: false }); g.rotateY(Math.PI / 2 - 0.32);
    add(g, tailBlade, 0, 0, 0, arm);
  }
  const tailDisc = new THREE.Mesh(new THREE.CircleGeometry(27, 48).rotateX(-Math.PI / 2),
    discMaterial(26.5, 'float chord(float r){ return 6.; }', '', 1.7));
  tailDisc.rotation.z = Math.PI / 2; tailDisc.position.copy(TAIL).setX(TAIL.x + 0.6); mm.add(tailDisc);

  // Mast, swashplate and anti-rotation post, along the leaning mast.
  const mast = new THREE.Group(); mast.position.set(0, HUB_Y, 0); mast.rotation.x = -MAST_TILT; mm.add(mast);
  cyl(1.6, 58, steel, 0, -29, 0, mast);
  const swash = new THREE.Group(); swash.position.y = -20; mast.add(swash);
  cyl(6, 2, alu, 0, 1.4, 0, swash); cyl(8.4, 2.2, alu, 0, -1, 0, swash); cyl(5, 3, black, 0, 0.2, 0, swash);
  for (const a of [0.52, 2.62, 4.71]) { const s = cyl(1.3, 6, alu, Math.cos(a) * 10, -1, Math.sin(a) * 10, swash); s.rotation.set(0, -a, Math.PI / 2); }
  box(3, 22, 2.4, nylon, 0, -12, 15.5, mast);

  // Rotor head: turns with the blades.
  const tilt = new THREE.Group(); mast.add(tilt);
  const head = new THREE.Group(); tilt.add(head);
  const hubBlock = box(12, 6.4, 7, alu, 0, 0, 0, head); hubBlock.castShadow = true;
  cyl(3, 5, alu, 0, -4.6, 0, head); cyl(1.6, 1.4, black, 0, 3.8, 0, head);
  for (const s of [1, -1]) rod([s * 4, -19, -7 * s], [s * 7, -2, -8 * s], 0.9, nylon, head);
  const bladeMat = new THREE.MeshPhysicalMaterial({ map: bladeTexture(), roughness: 0.36, clearcoat: 0.4, clearcoatRoughness: 0.2, transparent: true });
  const blades = [];
  const bg = bladeGeometry();
  for (const s of [0, Math.PI]) {
    const arm = new THREE.Group(); arm.rotation.y = s; head.add(arm);
    const pitch = new THREE.Group(); arm.add(pitch);
    const grip = cyl(3.5, 15, alu, 13, 0, 0, pitch, 3.9); grip.rotation.z = Math.PI / 2;
    box(8, 1.8, 9, alu, 20.5, 2, 0, pitch); box(8, 1.8, 9, alu, 20.5, -2, 0, pitch);
    cyl(1.5, 8, black, 21.5, 0, 0, pitch); box(4, 2, 9, alu, 8, 0, -6, pitch);
    const b = add(bg, bladeMat, 0, 0, 0, pitch);
    blades.push({ pitch, b, arm });
  }
  const disc = new THREE.Mesh(new THREE.CircleGeometry(146, 96).rotateX(-Math.PI / 2), discMaterial(145,
    'float chord(float r){ return r < 26. ? 9. : r < 44. ? mix(9., 24.5, (r - 26.) / 18.) : mix(24.5, 17., (r - 44.) / 101.); }',
    'if (r > 86. && r < 89.) c += vec3(.05); if (r > 98. && r < 118.) c += vec3(.022, .002, .003); if (r > 122. && r < 128.) c += vec3(.03);', 1.55));
  tilt.add(disc);

  mm.traverse((o) => { if (o.isMesh && o.material.transparent && !o.material.isShaderMaterial && o.material !== bladeMat && o.material !== tailBlade) o.castShadow = false; });
  disc.renderOrder = 3; tailDisc.renderOrder = 2;

  // Soft stand-in for the shadow of the turning blades.
  const discShadow = new THREE.Mesh(new THREE.CircleGeometry(145, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial());
  let textures = {};
  return {
    root, disc, tailDisc, canopy, discShadow,
    setColor(name) {
      textures[name] ??= canopyTexture(COLORS[name]);
      paint.map = textures[name]; paint.needsUpdate = true;
      fin.color.set(COLORS[name]); stripe.color.set(COLORS[name]);
    },
    setLight(c) { disc.material.uniforms.light.value.copy(c); tailDisc.material.uniforms.light.value.copy(c); },
    update(s, dt) {
      const up = s.thrust * 0.022;
      tilt.rotation.set(s.flap_z * 0.8, 0, -s.flap_x * 0.8);
      head.rotation.y = -s.rotor_angle;
      swash.rotation.set(s.servo_z, 0, -s.servo_x); swash.position.y = -20 + s.servo_coll * 9;
      const blur = THREE.MathUtils.smoothstep(s.rotor, 45, 130);
      for (const { pitch, b, arm } of blades) {
        const az = -s.rotor_angle + arm.rotation.y;
        pitch.rotation.x = s.servo_coll * (1 - blur) + 0 * az;
        b.rotation.z = s.crash === 1 ? (arm.rotation.y ? -0.2 : 0.35) : up;
        b.visible = blur < 0.99;
        b.castShadow = blur < 0.5;
      }
      bladeMat.opacity = 1 - blur;
      disc.visible = blur > 0.01; disc.material.uniforms.fade.value = blur;
      disc.material.uniforms.phase.value = -s.rotor_angle; disc.material.uniforms.chop.value = 1 - THREE.MathUtils.smoothstep(s.rotor, 120, 330);
      disc.position.y = up * 80;
      const tb = THREE.MathUtils.smoothstep(s.tail, 60, 250);
      tail.rotation.x += s.tail * dt; tailBlade.opacity = 1 - tb;
      tailDisc.visible = tb > 0.01; tailDisc.material.uniforms.fade.value = tb;
    },
  };
}
