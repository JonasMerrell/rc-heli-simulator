// The maps of the crawler: the park, a hall of 18 by 14 m on up to four levels, and places outdoors, all built
// by tools/scenery/park. All light but that of the main spots or the sun is baked; that one is live, so the
// truck casts and catches real shadows. Only what is in view is drawn, and with less detail the further away it is.
import * as THREE from 'three';
import { buildLife, NOISE, PRINTS } from './life.js';
import { buildWater } from './water.js';
import { buildSplash } from './splash.js';
import { KINDS, natureOf, putTyre } from './ground.js';

const CHUNK = 50, RATES = [1, 2, 5, 10], ROADS = /^(road|curb|plain)$|pad|oval|track/;
// What the wheels can stand on, by number: grip against rock, and how hard it holds the truck back (N per m/s).
export { KINDS };

export async function buildPark({ data, tex, getAsset, site, renderer, scene, shared }) {
  const group = new THREE.Group(), time = { value: 0 }, bakedPeak = { value: data.peak * Math.PI }, W = data.world, open = W.outdoor, pre = W.pre, box = W.box, baked = { bakedPeak, bakedFill: { value: new THREE.Color(...(open ? [0.1, 0.115, 0.14] : [0.46, 0.425, 0.385])) } }, take = data.numbers, L = data.land, U = L.unit;
  let fit = { grips: {}, depth: 0.075, tyre: 0.032, half: 0.0125, base: 0.07, track: 0.0485 }; const wheel = new THREE.Vector3(), turned = new THREE.Quaternion();
  const pause = () => new Promise((r) => setTimeout(r));
  /** Undoes the steps of pack.py: `k` columns of `n` numbers each. */
  const columns = (at, T, k, pad = k) => { const a = take(at, T), n = a.length / k, o = new T(n * pad); for (let c = 0; c < k; c++) { let v = 0; for (let i = 0, q = c * n; i < n; i++, q++) o[i * pad + c] = v += a[q]; } return o; };
  const rows = (at, w) => { const o = new Int16Array(take(at, Int16Array)); for (let i = w; i < o.length; i++) o[i] += o[i - w]; return o; };
  const loose = (a, k, unit) => { const o = new Float32Array(a.length); for (let i = 0; i < a.length; i++) o[i] = a[i] * unit; return new THREE.BufferAttribute(o, k); };

  // ---- Heights ------------------------------------------------------------------------------------------------
  const { w, h, w2, h2 } = L, n = w * h, ground = rows(L.ground, w2), top = rows(L.rest, w), kind = take(L.kind, Uint8Array), rooms = L.room.map((a) => rows(a, w)), decks = L.deck.map((a) => rows(a, w));
  for (let b = 0; b < h; b++) { const q = (b >> 1) * w2, q1 = b & 1 ? q + w2 : q; for (let a = 0; a < w; a++) { const i = a >> 1, j = a & 1 ? i + 1 : i; top[b * w + a] += Math.floor((ground[q + i] + ground[q + j] + ground[q1 + i] + ground[q1 + j]) / 4 + 0.5); } }
  const cell = (x, z) => { const a = Math.round((x - L.x) / L.cell), b = Math.round((z - L.z) / L.cell); return a < 0 || b < 0 || a >= w || b >= h ? -1 : b * w + a; };
  // Cubes of the air that buildings, rocks and leaves fill.
  const V = data.veil, bits = take(V.bits, Uint8Array), veiled = (x, y, z) => { const i = Math.floor((x - V.at[0]) / V.cell), j = Math.floor((y - V.at[1]) / V.cell), k = Math.floor((z - V.at[2]) / V.cell); if (i < 0 || j < 0 || k < 0 || i >= V.n[0] || j >= V.n[1] || k >= V.n[2]) return false; const q = (j * V.n[2] + k) * V.n[0] + i; return (bits[q >> 3] >> (q & 7)) & 1; };
  const levelAt = (k, y) => { let l = 0; while (l < rooms.length && rooms[l][k] && y > rooms[l][k] * U - 0.02) l++; return l; };
  const floorAt = (k, l) => (l ? decks[l - 1][k] : top[k]) * U, nature = natureOf(W.kinds).map((n, k) => (k === 4 ? 3 : KINDS.indexOf(n))), small = (k) => nature[kind[(Math.floor(k / w) >> 2) * L.kw + ((k % w) >> 2)]] ?? 0;
  const water2 = take(L.level, Int16Array), waterAt = (x, z) => { const a = Math.round((x - L.x) / 0.02), b = Math.round((z - L.z) / 0.02); if (a < 0 || b < 0 || a >= w2 || b >= h2) return -9; const v = water2[b * w2 + a]; return v === -32768 ? -9 : v * U; };

  // ---- Light near the ground, for the truck, plants and water ---------------------------------------------------------
  const lightMap = await tex(`${pre}_light`, false, THREE.ClampToEdgeWrapping), glow = await (async () => { const b = await createImageBitmap(await getAsset(`${pre}_light.webp`), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = document.createElement('canvas'); c.width = b.width; c.height = b.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(b, 0, 0); return g.getImageData(0, 0, b.width, b.height).data; })();
  const usual = (() => { const s = []; for (let i = 0; i < glow.length; i += 4 * 97) s.push((glow[i + 1] / 255) ** 2); return s.sort((a, b) => a - b)[s.length >> 1]; })();
  const lightAt = (x, z) => { const a = Math.round((x - L.x) / 0.02), b = Math.round((z - L.z) / 0.02); let s = 0, m = 0; for (let j = -6; j <= 6; j += 3) for (let i = -6; i <= 6; i += 3) { if (a + i < 0 || b + j < 0 || a + i >= w2 || b + j >= h2) continue; s += (glow[((b + j) * w2 + a + i) * 4 + 1] / 255) ** 2; m++; } return m ? s / m / usual : 1; };
  const place = { deck: false, waterAt, kind: (x, z) => { const k = cell(x, z); return k < 0 ? 0 : small(k); }, high: (x, z, y) => { const k = cell(x, z); return k >= 0 && levelAt(k, y) > 0; }, light: (x, z) => Math.min(1.3, Math.max(0.5, lightAt(x, z))) };
  const life = buildLife(renderer, scene, place, !open), mirrors = { ...shared, prints: { value: life.prints }, printsAt: life.at }, push = { value: new THREE.Vector4(0, -9, 0, 0) };

  // ---- Water ------------------------------------------------------------------------------------------------------------
  const wet = (() => { const m = w2 * h2, level = new Float32Array(m), bed = new Float32Array(m), flow = new Float32Array(m * 2), light = new Uint8Array(m * 3), f = take(L.flow, Int8Array); for (let i = 0; i < m; i++) { level[i] = water2[i] === -32768 ? NaN : water2[i] * U; bed[i] = ground[i] * U; flow[i * 2] = f[i] / 60; flow[i * 2 + 1] = f[m + i] / 60; light[i * 3] = glow[i * 4]; light[i * 3 + 1] = glow[i * 4 + 1]; light[i * 3 + 2] = glow[i * 4 + 2]; } return { w: w2, h: h2, x: L.x, z: L.z, cell: 0.02, level, bed, flow, light }; })();
  // Where water is heard: running water and still water, in squares of 30 cm.
  const heard = (() => { const run = new Map(), still = new Map(), put = (m, a, b, y, v) => { const k = Math.floor(b / 15) * 1000 + Math.floor(a / 15), c = m.get(k) ?? { x: 0, y: 0, z: 0, w: 0, n: 0 }; c.x += L.x + a * 0.02; c.z += L.z + b * 0.02; c.y += y; c.w += v; c.n++; m.set(k, c); }, list = (m, f) => [...m.values()].map((c) => ({ x: c.x / c.n, y: c.y / c.n, z: c.z / c.n, w: f(c) })).filter((c) => c.w > 0.03);
    for (let b = 0; b < h2; b += 3) for (let a = 0; a < w2; a += 3) { const i = b * w2 + a, y = wet.level[i]; if (!(y > wet.bed[i])) continue; const v = Math.hypot(wet.flow[i * 2], wet.flow[i * 2 + 1]); put(v > 0.08 ? run : still, a, b, y, v > 0.08 ? v : 1); }
    return { streams: list(run, (c) => Math.min(1, c.w / 6)), pools: list(still, (c) => c.n / 25), falls: data.falls.map((f) => ({ x: (f.a[0] + f.b[0]) / 2, y: f.bottom + 0.05, z: (f.a[1] + f.b[1]) / 2, w: Math.min(1, 0.35 + f.amount * (f.top - f.bottom)) })), fires: data.shapes.filter((s) => s.k === 'fire').flatMap((s) => s.tiles.map((t) => ({ x: t.ball[0], y: t.ball[1], z: t.ball[2], w: t.ball[3] < 0.2 ? 1 : 0.3 }))) }; })();
  const water = buildWater({ renderer, scene, shared, baked, time, layer: site, grid: wet, falls: data.falls, NOISE, tide: { sea: W.sounds?.sea ?? 0 } }); group.add(water.group); const splash = buildSplash({ renderer, scene: group, land: place, water, wheels: life.wheels, falls: data.falls, open, spot: life.spot, guests: life.guests }); await pause();

  // ---- The ground's own shader ---------------------------------------------------------------------------------------------
  // Rock and earth blend five surfaces by how high each one's grain stands. The ground reads what covers it from
  // pictures of the whole hall; roofs of caves and arches carry it in their corners (ROOF).
  const normals = new THREE.DataTexture((() => { const o = new Uint16Array(w2 * h2 * 2), H = THREE.DataUtils.toHalfFloat; for (let b = 0; b < h2; b++) for (let a = 0; a < w2; a++) { const q = b * w2, g = (i, j) => ground[Math.min(h2 - 1, Math.max(0, b + j)) * w2 + Math.min(w2 - 1, Math.max(0, a + i))], x = (g(-1, 0) - g(1, 0)) * U / 0.04, z = (g(0, -1) - g(0, 1)) * U / 0.04, l = 1 / Math.hypot(x, 1, z); o[(q + a) * 2] = H(x * l); o[(q + a) * 2 + 1] = H(z * l); } return o; })(), w2, h2, THREE.RGFormat, THREE.HalfFloatType); normals.minFilter = normals.magFilter = THREE.LinearFilter; normals.needsUpdate = true;
  // Phones allow 16 pictures per surface, so those of one size share one, in layers.
  async function layered(names, wide, high, color) {
    const d = new Uint8Array(wide * high * 4 * names.length), c = document.createElement('canvas'); c.width = wide; c.height = high; const g = c.getContext('2d', { willReadFrequently: true });
    for (const [i, n] of names.entries()) { const b = await createImageBitmap(await getAsset(`${n}.webp`), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); g.drawImage(b, 0, 0, wide, high); b.close(); d.set(g.getImageData(0, 0, wide, high).data, wide * high * 4 * i); }
    const t = new THREE.DataArrayTexture(d, wide, high, names.length); t.format = THREE.RGBAFormat; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); t.wrapS = t.wrapT = color ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; if (color) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; t.onUpdate = null; }; return t;
  }
  const maps = { lightMap2: { value: lightMap }, hallMaps: { value: await layered(['cover', 'tone', 'moss'].map((k) => `${pre}_${k}`), w, h, false) }, normals: { value: normals }, soils: { value: await layered(W.soils.map((q) => q.tex), 1024, 1024, true) }, gains: { value: W.gains.map((g) => new THREE.Vector3(...g)) } };
  const snowy = W.kinds?.[1] === 'snow', icy = W.kinds?.[2] === 'ice';
  const LIT = `uniform sampler2D lightMap2; vec2 on2(vec2 g){ vec2 u = ((g - vec2(${L.x.toFixed(1)}, ${L.z.toFixed(1)})) / .02 + .5) / vec2(${w2}., ${h2}.); return vec2(u.x, 1. - u.y); }`;
  function landMaterial(roof) {
    const mat = new THREE.MeshStandardMaterial({ roughness: 0.9, envMapIntensity: 0.7, color: '#fff' }); Object.assign(mat.defines, { BAKED: 1, MIRROR: 1, ...(roof ? { ROOF: 1 } : { BAKED_HERE: 1 }) }); mat.customProgramCacheKey = () => pre + (roof ? 'park roof' : 'park land');
    mat.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, mirrors, maps, water.ground.uniforms, baked);
      s.vertexShader = s.vertexShader.replace('void main() {', roof ? 'attribute vec4 shade, tone, weigh; varying vec3 vBaked, vTone, vAt, vUp; varying vec4 vWeigh;\nvoid main() { vBaked = shade.rgb; vTone = tone.rgb * 2.; vWeigh = weigh; vAt = (modelMatrix * vec4(position, 1.)).xyz; vUp = normal;' : 'varying vec3 vAt;\nvoid main() { vAt = position;');
      s.fragmentShader = s.fragmentShader.replace('void main() {', `${roof ? 'varying vec3 vTone, vUp; varying vec4 vWeigh;' : 'uniform highp sampler2DArray hallMaps; uniform sampler2D normals;'} varying vec3 vAt; ${LIT} uniform mediump sampler2DArray soils; uniform vec3 gains[5]; float grain = 0., damp = 0.; vec3 up = vec3(0., 1., 0.); vec4 under = vec4(1., 1., 1., 0.); ${NOISE} ${PRINTS} ${water.ground.glsl}\nvoid main() {`)
        .replace('#include <map_fragment>', `
          vec2 g = vAt.xz;
          #ifdef ROOF
            up = normalize(vUp); vec3 stain = vTone; vec4 w = vWeigh;
          #else
            { vec2 u = on2(g); vBaked = texture2D(lightMap2, u).rgb; vec2 q = texture2D(normals, vec2(u.x, 1. - u.y)).rg; up = vec3(q.x, sqrt(max(1. - dot(q, q), 0.)), q.y); }
            vec2 fine = ((g - vec2(${L.x.toFixed(1)}, ${L.z.toFixed(1)})) / .01 + .5) / vec2(${w}., ${h}.); vec3 stain = texture(hallMaps, vec3(fine, 1.)).rgb * 2., m2 = texture(hallMaps, vec3(fine, 2.)).rgb; vec4 w = vec4(texture(hallMaps, vec3(fine, 0.)).rgb, m2.g); damp = m2.r;
          #endif
          vec3 side = pow(abs(up), vec3(4.)); side /= side.x + side.y + side.z; vec3 q = vAt * 1.5;
          vec3 rock = texture(soils, vec3(q.zy, 0.)).rgb * side.x + texture(soils, vec3(q.xz, 0.)).rgb * side.y + texture(soils, vec3(q.xy, 0.)).rgb * side.z;
          const vec3 L = vec3(.3, .55, .15); float hr = dot(rock, L) * 1.5; float wander = vn(g * 2.3); vec4 pr = printAt(g);
          // Close by, pebbles and ruts have depth: step along the line of sight until it goes under the surface.
          { vec3 eye = cameraPosition - vAt; float away = length(eye), fade = smoothstep(1.7, .7, away) * smoothstep(.6, .9, side.y) * smoothstep(.15, .5, w.y + w.z); if (fade > 0.) { vec2 dx = dFdx(g), dy = dFdy(g), run = eye.xz / max(eye.y, .3 * away) * .007 * fade / 9., o = vec2(0.); float ray = 1., mostly = step(w.y, w.z);
            for (int i = 0; i < 9; i++) { vec2 q = g + o; float h = mostly > .5 ? dot(textureGrad(soils, vec3(q * 2.6, 3.), dx * 2.6, dy * 2.6).rgb, L) * 2.4 : dot(textureGrad(soils, vec3(q * 1.9, 2.), dx * 1.9, dy * 1.9).rgb, L) * 3.4; h = clamp(h, 0., 1.) - pr.r * .5; if (h > ray) break; ray -= 1. / 9.; o -= run; } g += o; pr = printAt(g); } }
          vec3 cs = texture(soils, vec3(g * 1.6, 1.)).rgb, cm = texture(soils, vec3(g * 1.9, 2.)).rgb, cg = texture(soils, vec3(g * 2.6, 3.)).rgb, cv = texture(soils, vec3(g * 3., 4.)).rgb;
          w *= smoothstep(.08, .4, side.y); float base = clamp(1. - w.x - w.y - w.z - w.w, 0., 1.);
          vec4 hs = vec4(dot(cs, L) * 1.6, dot(cm, L) * 3., dot(cg, L) * 2.2, dot(cv, L) * 4.);
          float r = base + hr * .35 * step(.01, base); vec4 k = w + hs * .35 * step(.01, w); float top = max(r, max(max(k.x, k.y), max(k.z, k.w))) - .16;
          r = max(r - top, 0.); k = max(k - top, 0.); float sum = r + dot(k, vec4(1.));
          rock *= gains[0]; cs *= gains[1]; cm *= gains[2]; cg *= gains[3]; cv *= gains[4];
          diffuseColor.rgb = (rock * stain * r + cs * mix(vec3(1.), stain * 1.15, .55) * k.x * 1.25 + cm * k.y * 1.25 + cg * mix(vec3(1.), stain * 1.6, .5) * k.z + cv * vec3(1.5, 1.25, .8) * k.w) / sum;
          diffuseColor.rgb *= ${snowy ? 'mix(.84 + .32 * wander, .96 + .06 * wander, k.x / sum)' : '.84 + .32 * wander'}; float hb = dot(texture(soils, vec3(q.zy, 0.), 1.6).rgb * side.x + texture(soils, vec3(q.xz, 0.), 1.6).rgb * side.y + texture(soils, vec3(q.xy, 0.), 1.6).rgb * side.z, L) * 1.5; grain = (hb * r * .8 + dot(hs, k * vec4(.6, .8, 1.2, 1.))) / sum; damp *= 1. - k.w / sum;
          #ifndef ROOF
            under = underwater(vAt); damp = max(damp, under.a);
          #endif
          // Tread prints: pressed in where it is soft, wet or muddy marks where it is hard.
          float soft = clamp((k.x + k.y + .45 * k.z + .3 * k.w) / sum, 0., 1.), press = pr.r * soft; vec3 smear = mix(vec3(.10, .068, .042), cm * 1.1, .5); diffuseColor.rgb = mix(diffuseColor.rgb, smear, pr.b * .8 * (1. - k.y / sum)); diffuseColor.rgb *= 1. - ${snowy ? 'vec3(.2, .15, .1)' : '.34'} * press; damp = max(damp, pr.g * (1. - .7 * k.x / sum)); ${icy ? 'damp = max(damp, k.y / sum * (1.15 - .5 * pr.r * step(.02, pr.r)));' : 'damp = mix(damp, 1., press * k.y / sum);'} grain -= press * .55 + pr.r * .05;
          diffuseColor.rgb *= 1. - ${icy ? '.3 * damp * (1. - k.y / sum)' : '.3 * damp'};`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(roughness, .2, smoothstep(.35, 1.05, damp + .5 * (.35 - grain)));\n#ifndef ROOF\nroughnessFactor = mix(roughnessFactor, 1., wDrowned);\n#endif')
        .replace('#include <normal_fragment_maps>', `
          { normal = normalize((viewMatrix * vec4(up, 0.)).xyz); vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, normal), r2 = cross(normal, px); float det = dot(px, r1); vec2 dh = vec2(dFdx(grain), dFdy(grain)) * .007, most = vec2(length(px), length(py)) * .5; dh = clamp(dh, -most, most);
            normal = normalize(abs(det) * normal - sign(det) * (dh.x * r1 + dh.y * r2)); }`)
        .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directDiffuse *= under.rgb;');
    };
    return mat;
  }

  // ---- The ground: squares of 1 m that share their triangles, coarser with distance -------------------------------------------
  const chunks = [];
  {
    const S = CHUNK + 1, N = S * S, mat = landMaterial(false), rim = [...Array(S).keys()].flatMap((i) => [i, (S - 1) * S + i, i * S, i * S + S - 1]), low = new Int32Array(N).fill(-1); let extra = N; for (const i of rim) if (low[i] < 0) low[i] = extra++;
    const index = RATES.map((r) => { const I = []; for (let b = 0; b < CHUNK; b += r) for (let a = 0; a < CHUNK; a += r) { const p = b * S + a, q = p + r, u = p + r * S, v = u + r; (a / r + b / r) % 2 ? I.push(p, u, q, q, u, v) : I.push(p, u, v, p, v, q); }
      // A skirt hides the cracks between squares of different detail.
      for (let a = 0; a < CHUNK; a += r) for (const [p, q] of [[a + r, a], [(S - 1) * S + a, (S - 1) * S + a + r], [a * S, (a + r) * S], [(a + r) * S + S - 1, a * S + S - 1]]) I.push(p, low[p], q, q, low[p], low[q]); return new Uint16Array(I); }), rest = index.map((I) => new THREE.BufferAttribute(I, 1));
    for (let cz = 0; cz < h2 - 1; cz += CHUNK) for (let cx = 0; cx < w2 - 1; cx += CHUNK) {
      const P = new Float32Array(extra * 3), M = new Int8Array(extra * 4); let lo = 99, hi = -99;
      for (let b = 0; b < S; b++) for (let a = 0; a < S; a++) { const i = b * S + a, x = cx + a, z = cz + b, y = ground[z * w2 + x] * U; lo = Math.min(lo, y); hi = Math.max(hi, y); const e = ground[z * w2 + Math.min(w2 - 1, x + 1)] - ground[z * w2 + Math.max(0, x - 1)], f = ground[Math.min(h2 - 1, z + 1) * w2 + x] - ground[Math.max(0, z - 1) * w2 + x], u = -e * U / 0.04, v = -f * U / 0.04, l = 127 / Math.hypot(u, 1, v);
        for (const j of low[i] < 0 ? [i] : [i, low[i]]) { P[j * 3] = L.x + x * 0.02; P[j * 3 + 1] = j === i ? y : y - 0.05; P[j * 3 + 2] = L.z + z * 0.02; M[j * 4] = u * l; M[j * 4 + 1] = l; M[j * 4 + 2] = v * l; } }
      // Each square folds along the diagonal whose ends are level with each other, so that cliffs get no teeth.
      const own = index.slice(0, 2).map((I, e) => { const J = I.slice(), r = RATES[e]; for (let i = 0, b = 0; b < CHUNK; b += r) for (let a = 0; a < CHUNK; a += r, i += 6) { const p = b * S + a, q = p + r, u = p + r * S, v = u + r, y = (k) => P[k * 3 + 1]; J.set(Math.abs(y(p) - y(v)) <= Math.abs(y(q) - y(u)) ? [p, u, v, p, v, q] : [p, u, q, q, u, v], i); } return new THREE.BufferAttribute(J, 1); });
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(M, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint8Array(extra * 2), 2)); g.setIndex(own[0]); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(L.x + (cx + 25) * 0.02, (lo + hi) / 2, L.z + (cz + 25) * 0.02), Math.hypot(0.72, (hi - lo) / 2 + 0.05));
      const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; m.layers.enable(site); m.userData.index = [...own, rest[2], rest[3]]; m.userData.rate = 0; group.add(m); chunks.push(m);
    }
    await pause();
  }

  // ---- Buildings --------------------------------------------------------------------------------------------------------------------
  const tiles = [], ROUGH = { white: 0.5, steel: 0.35, black: 0.8, iron: 0.6, red: 0.5, yellow: 0.5, green: 0.5, blue: 0.5 };
  async function material(s) {
    if (s.glow) return new THREE.MeshBasicMaterial({ color: new THREE.Color(...s.glow).multiplyScalar({ lamp: 14, bulb: 9, fire: 8 }[s.k] ?? 5), toneMapped: false });
    if (s.k === 'roof') return landMaterial(true);
    if (s.k === 'paint:stream') return chute(s);
    const road = ROADS.test(s.k), mat = new THREE.MeshStandardMaterial({ roughness: ROUGH[s.k] ?? 0.9, metalness: s.k === 'steel' ? 0.7 : 0, envMapIntensity: road ? 1 : 0.7, side: road || ['banner', 'mural', 'cloth', 'black'].includes(s.k) ? THREE.FrontSide : THREE.DoubleSide }); mat.defines.BAKED = 1; if (road) mat.defines.MIRROR = 1; mat.customProgramCacheKey = () => pre + (road ? 'park road' : 'park thing');
    if (s.tex) mat.map = await tex(s.tex); if (s.n && !['rockrod', 'cloth'].includes(s.k)) mat.normalMap = await tex(`${s.tex}_n`, false); if (s.color) mat.color.setRGB(...s.color); if (s.k === 'cloth') mat.color.set('#77726c');
    mat.onBeforeCompile = (q) => {
      Object.assign(q.uniforms, road ? mirrors : {}, { ...baked, uvUnit: { value: s.uu } });
      q.vertexShader = q.vertexShader.replace('void main() {', 'attribute vec4 shade, tone; varying vec3 vBaked, vTone, vAt; uniform float uvUnit;\nvoid main() { vBaked = shade.rgb; vTone = tone.rgb * 2.; vAt = (modelMatrix * vec4(position, 1.)).xyz;').replace('#include <uv_vertex>', '#include <uv_vertex>\n#ifdef USE_MAP\nvMapUv *= uvUnit;\n#endif\n#ifdef USE_NORMALMAP\nvNormalMapUv *= uvUnit;\n#endif');
      q.fragmentShader = q.fragmentShader.replace('void main() {', `varying vec3 vTone, vAt; ${road ? `${NOISE} ${PRINTS}` : ''}\nvoid main() {`).replace('#include <map_fragment>', road ? `#include <map_fragment>
        vec2 gr = vAt.xz; vec4 pr = printAt(gr); float worn = vn(gr * 5.) * .6 + vn(gr * 23.) * .4; diffuseColor.rgb = mix(diffuseColor.rgb * (.8 + .4 * worn), vec3(.11, .078, .05), pr.b * .75); diffuseColor.rgb *= 1. - .45 * pr.g;` : '#include <map_fragment>\ndiffuseColor.rgb *= vTone;');
      if (road) q.fragmentShader = q.fragmentShader.replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(.34 + .4 * worn, .12, clamp(pr.g * 1.4, 0., 1.)); roughnessFactor = mix(roughnessFactor, .9, pr.b * (1. - .6 * pr.g));');
    };
    return mat;
  }
  /** A thin sheet of water that rushes down over rock: dark and clear where it is smooth, white where it tears. */
  function chute(s) {
    const mat = new THREE.MeshStandardMaterial({ roughness: 0.08, envMapIntensity: 1.2, transparent: true, depthWrite: false, side: THREE.DoubleSide }); mat.defines.BAKED = 1; mat.defines.USE_UV = ''; mat.customProgramCacheKey = () => pre + 'park chute';
    mat.onBeforeCompile = (q) => {
      Object.assign(q.uniforms, { ...baked, uvUnit: { value: s.uu }, wTime: time });
      q.vertexShader = q.vertexShader.replace('void main() {', 'attribute vec4 shade; varying vec3 vBaked; varying vec2 vRun; uniform float uvUnit;\nvoid main() { vBaked = shade.rgb; vRun = uv * uvUnit;');
      q.fragmentShader = q.fragmentShader.replace('void main() {', `varying vec2 vRun; uniform float wTime; ${NOISE}
        float torn(vec2 p){ return vn(vec2(p.x * 5. + wTime * 2.6, p.y * 34.)) * .5 + vn(vec2(p.x * 11. + wTime * 4.1, p.y * 71. + 7.)) * .3 + vn(vec2(p.x * 26. + wTime * 7.3, p.y * 120. + 3.)) * .2; }
        void main() {`)
        .replace('#include <map_fragment>', `vec2 run = vRun + vec2(0., .012 * sin(vRun.x * 14. + wTime * .8)); float t0 = torn(run), rim = smoothstep(.0, .07, vRun.y) * smoothstep(.8, .73, vRun.y), foam = smoothstep(.47, .72, t0 + .16 * (1. - rim) + .1 * smoothstep(.25, 0., vRun.x));
          diffuseColor = vec4(mix(vec3(.035, .06, .05), vec3(.82, .87, .86), foam), mix(.42, .93, foam) * smoothstep(0., .03, vRun.y) * smoothstep(.8, .77, vRun.y));`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(.07, .75, foam);')
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize(normal + .3 * vec3(torn(run + vec2(0., .006)) - t0, torn(run + vec2(.03, 0.)) - t0, 0.) * 3.);');
    };
    return mat;
  }
  // The hall's own roof, beams and walls must not shade the floor: the spots hang below them.
  const inside = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }); inside.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vAt;\nvoid main() { vAt = (modelMatrix * vec4(position, 1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying vec3 vAt;\nvoid main() { if (vAt.y > 2.85 || vAt.z > .1 || abs(vAt.x) > 9.02 || vAt.z < -14.02) discard;'); };
  for (const s of data.shapes) {
    if (s.k === 'paint:coast_foam') continue; // painted foam: the waves make their own now
    const mat = await material(s);
    for (const t of s.tiles) {
      const g = new THREE.BufferGeometry(), u8 = (at, k) => new THREE.BufferAttribute(columns(at, Uint8Array, k, 4), 4, true), I = take(t.i, t.wide ? Int32Array : Int16Array), J = new (t.n > 65535 ? Uint32Array : Uint16Array)(I.length); for (let i = 0, v = 0; i < I.length; i++) J[i] = v += I[i];
      g.setAttribute('position', new THREE.BufferAttribute(columns(t.p, Int16Array, 3, 4), 4, true)); g.setAttribute('normal', new THREE.BufferAttribute(columns(t.d, Int8Array, 3, 4), 4, true)); if (!s.glow) { g.setAttribute('uv', new THREE.BufferAttribute(columns(t.u, Int16Array, 2), 2)); g.setAttribute('shade', u8(t.c, 3)); g.setAttribute('tone', u8(t.h, 3)); if (t.m) g.setAttribute('weigh', u8(t.m, 4)); }
      g.setIndex(new THREE.BufferAttribute(J, 1)); const m = new THREE.Mesh(g, mat); m.position.fromArray(t.at); m.scale.setScalar(data.span); m.updateMatrix(); m.matrixAutoUpdate = false; g.boundingSphere = new THREE.Sphere(new THREE.Vector3().fromArray(t.ball).sub(m.position).divideScalar(data.span), t.ball[3] / data.span); g.boundingBox = new THREE.Box3();
      m.receiveShadow = true; m.castShadow = !s.glow && !['iron', 'mural', 'banner', 'cloth'].includes(s.k); if (m.castShadow) m.layers.enable(site); if (!open && ['black', 'plank'].includes(s.k)) m.customDepthMaterial = inside; m.userData.tile = t; m.userData.ball = t.ball; group.add(m); tiles.push(m);
    }
    await pause();
  }

  // ---- Copies: rocks, props and plants ------------------------------------------------------------------------------------------------
  const herds = [], CELL = 1.5, ACROSS = Math.ceil(w * L.cell / CELL) + 1, DEEP = Math.ceil(h * L.cell / CELL);
  for (const f of data.flock) {
    const at = take(f.at, Float32Array), tint = take(f.tone, Uint8Array), N = f.count, size = new Float32Array(N), home = new Int32Array(N); for (let i = 0; i < N; i++) { const q = i * 12; size[i] = f.size * Math.hypot(at[q], at[q + 3], at[q + 6]); home[i] = Math.min(DEEP, Math.max(0, Math.floor((at[q + 11] - L.z) / CELL))) * ACROSS + Math.min(ACROSS - 1, Math.max(0, Math.floor((at[q + 9] - L.x) / CELL))); }
    // Copies are kept by the square they stand in, the biggest first.
    const order = [...Array(N).keys()].sort((a, b) => home[a] - home[b] || size[b] - size[a]), M = new Float32Array(N * 16), C = new Uint8Array(N * 4), W = new Float32Array(N), big = new Float32Array(N), cells = [], O = new THREE.Vector3();
    order.forEach((i, j) => { const q = i * 12, s = f.size; M.set([at[q] * s, at[q + 3] * s, at[q + 6] * s, 0, at[q + 1] * s, at[q + 4] * s, at[q + 7] * s, 0, at[q + 2] * s, at[q + 5] * s, at[q + 8] * s, 0, at[q + 9], at[q + 10], at[q + 11], 1], j * 16); C.set([tint[i * 3], tint[i * 3 + 1], tint[i * 3 + 2], 255], j * 4); W[j] = i; big[j] = size[i]; const c = cells.at(-1); if (c && c.home === home[i]) { c.n++; c.ball.expandByPoint(O.fromArray(at, q + 9)); c.most = Math.max(c.most, size[i]); } else cells.push({ home: home[i], from: j, n: 1, most: size[i], ball: new THREE.Sphere(new THREE.Vector3().fromArray(at, q + 9), 0) }); });
    for (const c of cells) c.ball.radius += c.most * 1.2;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(columns(f.p, Int16Array, 3, 4), 4, true)); g.setAttribute('normal', new THREE.BufferAttribute(columns(f.d, Int8Array, 3, 4), 4, true)); g.setAttribute('uv', loose(columns(f.u, Int16Array, 2), 2, f.uu)); let herdLight = null;
    if (f.big) { const src = take(f.light, Uint8Array), k = f.lw * N, d = new Uint8Array(k * 4); for (let i = 0; i < k; i++) { d[i * 4] = src[i]; d[i * 4 + 1] = src[k + i]; d[i * 4 + 2] = src[2 * k + i]; } herdLight = new THREE.DataTexture(d, f.lw, N); herdLight.needsUpdate = true; g.setAttribute('corner', new THREE.BufferAttribute(Float32Array.from(take(f.who, Uint16Array)), 1)); }
    const sets = [0, 1].map(() => ({ m: new THREE.InstancedBufferAttribute(new Float32Array(N * 16), 16).setUsage(THREE.DynamicDrawUsage), c: new THREE.InstancedBufferAttribute(new Uint8Array(N * 4), 4, true).setUsage(THREE.DynamicDrawUsage), w: new THREE.InstancedBufferAttribute(new Float32Array(N), 1).setUsage(THREE.DynamicDrawUsage), meshes: [], n: 0 })), hasFar = f.green || f.groups.some((q) => q.far[0][1]);
    for (const q of f.groups) {
      const mat = f.green ? await leafMaterial(q) : await stoneMaterial(q, f.big ? herdLight : null);
      for (const [k, set] of sets.entries()) {
        if (k && !hasFar) continue; const e = g.clone(); for (const a of Object.keys(g.attributes)) e.setAttribute(a, g.attributes[a]); const src = k && !f.green ? q.far : q.near; if (!src[0][1]) continue; e.setIndex(new THREE.BufferAttribute(take(src[0], src[1] ? Uint32Array : Uint16Array), 1)); if (k && f.green) e.setDrawRange(0, Math.floor(e.index.count / 6 * 0.55) * 6);
        e.setAttribute('tint', set.c); if (f.big) e.setAttribute('who', set.w); const m = new THREE.InstancedMesh(e, mat, 1); m.instanceMatrix = set.m; m.count = 0; m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; m.layers.enable(site); group.add(m); set.meshes.push(m);
      }
    }
    herds.push({ light: herdLight, f, M, C, W, big, cells, sets, hasFar });
  }
  async function stoneMaterial(q, light) {
    const mat = new THREE.MeshStandardMaterial({ roughness: 0.88, envMapIntensity: 0.7, side: THREE.DoubleSide }); mat.defines.BAKED = 1; if (light) mat.defines.OWN = 1; mat.customProgramCacheKey = () => pre + (light ? 'park rock' : 'park stone'); if (q.tex) mat.map = await tex(q.tex); if (q.n) mat.normalMap = await tex(`${q.tex}_n`, false); if (q.color) mat.color.setRGB(...q.color);
    mat.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { ...baked, lightMap2: maps.lightMap2, herdLight: { value: light } }, water.ground.uniforms);
      s.vertexShader = s.vertexShader.replace('void main() {', `attribute vec4 tint; varying vec3 vBaked, vTone, vAt; ${LIT}
        #ifdef OWN
          attribute float corner, who; uniform sampler2D herdLight;
        #endif
        void main() { vTone = tint.rgb * 2.; vAt = (instanceMatrix * vec4(position, 1.)).xyz;
        #ifdef OWN
          vBaked = texelFetch(herdLight, ivec2(corner + .5, who + .5), 0).rgb;
        #else
          vBaked = textureLod(lightMap2, on2(instanceMatrix[3].xz), 0.).rgb * sqrt(.8 + .3 * normalize(mat3(instanceMatrix) * normal).y);
        #endif`);
      s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vTone, vAt; vec4 under; ${water.ground.glsl}\nvoid main() {`).replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb *= vTone; under = underwater(vAt); diffuseColor.rgb *= 1. - .35 * under.a;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(mix(roughness, .25, under.a), 1., wDrowned);').replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directDiffuse *= under.rgb;');
    };
    return mat;
  }
  async function leafMaterial(q) {
    const mat = new THREE.MeshStandardMaterial({ map: await tex(q.tex), alphaTest: 0.4, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.8, envMapIntensity: 0.6 }); mat.defines.BAKED = mat.defines.LEAF = 1; mat.customProgramCacheKey = () => pre + 'park leaf';
    mat.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { ...baked, time, push, lightMap2: maps.lightMap2 }); s.vertexShader = s.vertexShader.replace('void main() {', `attribute vec4 tint; varying vec3 vBaked, vTone; varying float vHigh; uniform float time; uniform vec4 push; ${LIT}\nvoid main() { vBaked = textureLod(lightMap2, on2(instanceMatrix[3].xz), 0.).rgb; vTone = tint.rgb * 2.; vHigh = position.y;`)
        // A breath of air, and stems that give way to the truck.
        .replace('#include <project_vertex>', `vec4 mvPosition = instanceMatrix * vec4(transformed, 1.); { vec3 foot = instanceMatrix[3].xyz; float up = max(mvPosition.y - foot.y, 0.), lean = min(up * up * 9., up); mvPosition.xz += lean * .05 * vec2(sin(time * 1.3 + foot.x * 9.), cos(time * 1.1 + foot.z * 7.)); vec2 from = mvPosition.xz - push.xy; float near = 1. - smoothstep(.045, .15, length(from)); near *= step(abs(foot.y - push.z), .16); mvPosition.xz += normalize(from + 1e-4) * near * min(up * 1.1, .06); mvPosition.y -= near * up * .35; } mvPosition = modelViewMatrix * mvPosition; gl_Position = projectionMatrix * mvPosition;`);
      s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float vHigh; varying vec3 vTone;\nvoid main() {').replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb *= vTone * 1.35 * (.62 + .5 * clamp(vHigh, 0., 1.));').replace('normal *= faceDirection;', '');
    };
    return mat;
  }

  // ---- What to draw this frame ------------------------------------------------------------------------------------------------------------
  const seen = new THREE.Frustum(), look = new THREE.Matrix4(), last = new THREE.Matrix4(), truck = new THREE.Vector3(); let count = 0, level = 'high', whole = false;
  /** Picks what is in view, or everything for the one time the big shadow map is drawn. */
  function choose(camera, all) {
    look.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); if (!all && !whole && (look.equals(last) || ++count % 2)) return; last.copy(look); whole = all; seen.setFromProjectionMatrix(look); for (const p of seen.planes) p.constant += 0.15; seen.planes[5].constant += 1e6;
    // A zoomed view brings things closer.
    const zoom = Math.tan(camera.fov * Math.PI / 360) / 0.42 * (level === 'high' ? 1 : level === 'medium' ? 1.35 : 1.9), eye = camera.position, near = (b) => b.center.distanceTo(truck) - b.radius < 3.2;
    for (const m of chunks) { const d = all ? 0 : Math.max(0, m.geometry.boundingSphere.center.distanceTo(eye) - 0.7) * zoom, r = d < 3 ? 0 : d < 7 ? 1 : d < 13 ? 2 : 3; if (m.userData.rate !== r) { m.userData.rate = r; m.geometry.setIndex(m.userData.index[r]); } }
    for (const m of tiles) { const b = m.userData.ball, t = m.userData.tile, d = all ? 0 : Math.max(0, Math.hypot(b[0] - eye.x, b[1] - eye.y, b[2] - eye.z) - b[3]) * zoom, k = d < 4 ? t.t : t.keep[d < 7 ? 0 : d < 12 ? 1 : 2]; m.geometry.setDrawRange(0, k * 3); m.visible = k > 0; }
    for (const q of herds) {
      const [A, B] = q.sets; A.n = B.n = 0;
      for (const c of q.cells) {
        if (!all && !seen.intersectsSphere(c.ball) && !(lit && near(c.ball))) continue; const d = all ? 0 : Math.max(0, c.ball.center.distanceTo(eye) - c.ball.radius) * zoom, s = q.hasFar && d > (q.f.big ? 2.6 : q.f.green ? 2.2 : 1.6) ? B : A, least = d * 0.006; let k = c.n; if (c.most < least) continue; while (k > 0 && q.big[c.from + k - 1] < least) k--;
        if (!k) continue; s.m.array.set(q.M.subarray(c.from * 16, (c.from + k) * 16), s.n * 16); s.c.array.set(q.C.subarray(c.from * 4, (c.from + k) * 4), s.n * 4); if (q.f.big) s.w.array.set(q.W.subarray(c.from, c.from + k), s.n); s.n += k;
      }
      for (const s of q.sets) { for (const m of s.meshes) { m.count = s.n; m.visible = s.n > 0; } if (!s.n) continue; for (const [a, k] of [[s.m, 16], [s.c, 4], [s.w, 1]]) { a.clearUpdateRanges(); a.addUpdateRange(0, s.n * k); a.needsUpdate = true; } }
    }
  }
  let lit = false, sunk = 0;

  // ---- The sky, for places outdoors -----------------------------------------------------------------------------------------------------
  let sky = null;
  if (open) {
    // The picture runs from straight up to 20 degrees under the horizon, and holds square roots.
    const picture = await tex(`${pre}_sky`, false); picture.wrapT = THREE.ClampToEdgeWrapping;
    sky = new THREE.Mesh(new THREE.SphereGeometry(150, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { picture: { value: picture }, peak: { value: W.sky } },
      vertexShader: 'varying vec3 dir; void main(){ dir = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww; }',
      fragmentShader: `uniform sampler2D picture; uniform float peak; varying vec3 dir; void main(){ vec3 d = normalize(dir); vec2 u = vec2(atan(d.z, d.x) / 6.2831853 + .5, 1. - acos(clamp(d.y, -1., 1.)) / 3.14159265 * 180. / 110.), dx = dFdx(u), dy = dFdy(u); dx.x -= floor(dx.x + .5); dy.x -= floor(dy.x + .5); vec3 c = textureGrad(picture, vec2(u.x, clamp(u.y, .002, .998)), dx, dy).rgb; gl_FragColor = vec4(c * c * peak, 1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` })); sky.frustumCulled = false; sky.renderOrder = -10; group.add(sky);
  }
  // Beyond the edge of a place outdoors the land goes on, but only to look at: there the ground rises like a wall.
  const inX = (x) => Math.max(L.x, Math.min(L.x + (w - 1) * L.cell, x)), inZ = (z) => Math.max(L.z, Math.min(L.z + (h - 1) * L.cell, z));
  return {
    group, time, life, water, splash, kindAt: place.kind, lightAt, falls: data.falls,
    choose, setLevel(l) { level = l; water.setLevel(l); splash.setLevel(l); last.identity(); }, headlights(on) { lit = on; },
    /** Height at a spot for something at height `y`: the highest floor that is under it. */
    height(x, z, y = 9) { const k = open ? cell(inX(x), inZ(z)) : cell(x, z); return k < 0 ? -0.8 : floorAt(k, levelAt(k, y)); },
    /** Underside of what hangs over that spot, for something below it. */
    ceiling(x, z, y) { const k = cell(x, z); if (k < 0) return 9; const l = levelAt(k, y); return l < rooms.length && rooms[l][k] ? rooms[l][k] * U : 9; },
    /** Can you see from a to b, or is there rock, a deck or a waterfall in between? slack: how many cubes of leaves or walls it may graze. */
    clear(a, b, slack = 0) {
      for (let d = a.distanceTo(b), i = 0, seen = 0; i * 0.04 < d - 0.16; i++) { const f = (i * 0.04) / d, x = a.x + (b.x - a.x) * f, y = a.y + (b.y - a.y) * f, z = a.z + (b.z - a.z) * f, r = i < 9 ? 0.05 : 0; if ((veiled(x, y, z) || (r && (veiled(x + r, y, z) || veiled(x - r, y, z) || veiled(x, y - r, z) || veiled(x, y, z + r) || veiled(x, y, z - r)))) && ++seen > slack) return false; }
      for (const f of data.falls) { const ux = f.b[0] - f.a[0], uz = f.b[1] - f.a[1], vx = b.x - a.x, vz = b.z - a.z, q = ux * vz - uz * vx, wx = a.x - f.a[0], wz = a.z - f.a[1], along = (wx * vz - wz * vx) / q, t = (wx * uz - wz * ux) / q, y = a.y + (b.y - a.y) * t; if (along > 0 && along < 1 && t > 0 && t < 1 && y > f.bottom && y < f.top) return false; }
      const d = a.distanceTo(b), m = Math.ceil(d / 0.03); for (let i = 1; i < m; i++) { const f = i / m, y = a.y + (b.y - a.y) * f, k = cell(a.x + (b.x - a.x) * f, a.z + (b.z - a.z) * f); if (k < 0) continue; if (y < top[k] * U) return false; for (let l = 0; l < rooms.length && rooms[l][k]; l++) if (y > rooms[l][k] * U && y < decks[l][k] * U) return false; } return true;
    },
    box, outdoor: open, world: W, sounds: heard,
    /** Where you can stand to look at the truck: x from, to and z from, to. */
    walk: open ? [box[0] - 1, box[1] + 1, box[2] - 1, box[3] + 1] : [box[0], box[1], box[2], 1.6],
    /** Takes over what the tyres and the truck can do: grips by name of the ground, depth of water, radius and half width. */
    fit(f) { fit = { ...fit, ...f }; life.fit(fit); splash.fit(fit); },
    dispose() {
      group.removeFromParent(); life.dispose(); splash.dispose(); water.dispose(); const seen = new Set(), drop = (x) => { if (x?.dispose && !seen.has(x)) { seen.add(x); x.dispose(); } };
      group.traverse((o) => { if (o.isInstancedMesh) o.dispose(); drop(o.geometry); for (const m of [o.material].flat()) drop(m); }); for (const m of [maps.hallMaps, maps.normals, maps.soils]) drop(m.value); for (const q of herds) drop(q.light); drop(inside);
    },
    /** How deep the water is over the ground. */
    depth(x, z) { const k = cell(x, z); return k < 0 ? 0 : Math.max(0, waterAt(x, z) - top[k] * U); },
    /** Is the floor there a plank or a plate with air under it? */
    thin(x, z, y) { const k = cell(x, z), l = k < 0 ? 0 : levelAt(k, y); return l > 0 && (decks[l - 1][k] - rooms[l - 1][k]) * U < 0.045; },
    footing(sim) {
      const beyond = (a, b, y) => { if (!open) return -0.8; const u = Math.max(0, Math.min(w - 1, a)), v = Math.max(0, Math.min(h - 1, b)), k = v * w + u; return floorAt(k, levelAt(k, y)) + Math.hypot(a - u, b - v) * L.cell * 2.5; };
      const P = 64, i0 = Math.floor((sim.pos[0] - L.x) / L.cell) - P / 2, j0 = Math.floor((sim.pos[2] - L.z) / L.cell) - P / 2, patch = sim.patch, y = sim.pos[1]; sim.patch_x = L.x + i0 * L.cell; sim.patch_z = L.z + j0 * L.cell; truck.fromArray(sim.pos);
      for (let j = 0; j < P; j++) for (let i = 0; i < P; i++) { const a = i0 + i, b = j0 + j, k = b * w + a; patch[j * P + i] = a < 0 || b < 0 || a >= w || b >= h ? beyond(a, b, y) : floorAt(k, levelAt(k, y)); }
      const k = cell(sim.pos[0], sim.pos[2]), l = k < 0 ? 0 : levelAt(k, y), deep = k < 0 || l ? 0 : Math.max(0, waterAt(sim.pos[0], sim.pos[2]) - top[k] * U), on = k < 0 || l ? 0 : deep > 0.004 ? 4 : small(k); place.deck = l > 0; sim.ground_grip = 1; sim.ground_drag = 20 * deep; sim.ground_kind = on;
      // Every tyre stands on its own ground.
      for (let i = 0; i < 4; i++) { const x = wheel.set(i % 2 ? -fit.track : fit.track, 0, i < 2 ? -fit.base : fit.base).applyQuaternion(turned.fromArray(sim.quat)).add(truck).x, z = wheel.z, q = cell(x, z), up = q >= 0 && levelAt(q, y) > 0, at = q < 0 || up ? 0 : waterAt(x, z) - top[q] * U > 0.004 ? 4 : small(q), name = KINDS[at], w = life.wheels[i]; sim.ground_drag += putTyre(sim, i, name, x, z, { fits: fit.grips[name] ?? 1, wet: at === 4 ? 0 : w.wet, mud: w.mud }); }
      place.deep = deep; sunk = deep > fit.depth && y < waterAt(sim.pos[0], sim.pos[2]) + 0.01 ? sunk + 1 : 0;
    },
    /** True once when the water has got into the electronics. */
    get drowned() { if (sunk < 18) return false; sunk = 0; return true; },
    nudge(p) { push.value.set(p.x, p.z, p.y - 0.04, 0); },
  };
}
