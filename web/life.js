// What the crawler does to the park and the park to the crawler: tread prints pressed into sand and mud,
// wet and muddy prints elsewhere, rings on the water, dust, grit and drops from the wheels, and dirt that
// builds up on the truck and washes off in the river.
import * as THREE from 'three';

const VERT = 'varying vec2 uv0; void main(){ uv0 = uv; gl_Position = vec4(position.xy, 0., 1.); }';
export const NOISE = 'float h1(vec2 p){ uvec2 q = uvec2(ivec2(floor(p + .5))); uint h = q.x * 374761393u + q.y * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; return float((h ^ (h >> 16)) & 65535u) / 65535.; } float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1., 0.)), f.x), mix(h1(i + vec2(0., 1.)), h1(i + 1.), f.x), f.y); }';
// The prints are kept in a square of 7 m that moves along with the truck. Its picture wraps around: a spot in
// the park always lands on the same dot, and what the square leaves behind is wiped for what comes into it.
const SPAN = 7, STAMPS = 64;
export const PRINTS = `uniform sampler2D prints; uniform vec3 printsAt; vec4 printAt(vec2 g){ vec2 o = abs(g - printsAt.xy); return texture2D(prints, g / ${SPAN}.) * (1. - smoothstep(printsAt.z - .3, printsAt.z, max(o.x, o.y))); }`;

/** Lets dirt, water and the light of the place reach a material of the truck. */
export function soil(root, dirt) {
  const seen = new Set();
  root.traverse((o) => {
    for (const m of [o.material].flat()) {
      if (!m?.isMeshStandardMaterial || seen.has(m)) continue; seen.add(m);
      m.onBeforeCompile = (s) => {
        Object.assign(s.uniforms, dirt);
        s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vOnTruck, vPart, vFacing; uniform mat4 truckInverse;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvOnTruck = (truckInverse * modelMatrix * vec4(transformed, 1.)).xyz * 1000.; vPart = position; vFacing = mat3(modelMatrix) * objectNormal;');
        s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vOnTruck, vPart, vFacing; uniform float mud, dust, wet; uniform vec3 place; float grime = 0., soaked = 0.; ${NOISE}\nvoid main() {`)
          .replace('#include <map_fragment>', `#include <map_fragment>
            { float low = smoothstep(62., -26., vOnTruck.y), blot = .55 * vn(vPart.xy * .21 + vPart.z * .13) + .3 * vn(vPart.yz * .55 + 7.) + .15 * vn(vPart.xz * 1.7 + vPart.y), specks = smoothstep(.8, .86, vn(vPart.yz * 1.3 + vPart.x * .9 + 31.));
              float up = clamp(normalize(vFacing).y, 0., 1.), a = clamp(smoothstep(1.05 - mud * (.35 + .75 * low), 1.3 - mud * .8 * low, blot + .45) + specks * mud * .8 * low, 0., 1.) * step(.01, mud), b = clamp(dust * (.25 + .4 * low + .35 * up) * (.45 + .9 * blot), 0., .85);
              diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.40, .29, .17), b); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.085, .058, .036), a * .94); grime = max(a, b); soaked = wet * smoothstep(40., -20., vOnTruck.y - 30. * wet); diffuseColor.rgb *= 1. - .35 * soaked;
              diffuseColor.a = max(diffuseColor.a, grime * .8 * step(diffuseColor.a, .99)); }`)
          .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor + .12 * (vn(vPart.xy * .9 + vPart.z) - .4), .93, grime); roughnessFactor = clamp(mix(roughnessFactor, .16, soaked * .8), .04, 1.);')
          .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor *= 1. - grime;')
          .replace('#include <lights_fragment_begin>', 'skyShare = place.g * 1.5;\n#include <lights_fragment_begin>');
      };
    }
  });
}

/** What a truck carries along: dirt, and what each wheel stands on. */
export const newCar = () => ({
  tyre: 0.032, roll: 0, half: 0.0125, tracks: false, // roll: metres driven per radian, where that is not the tyre
  dirt: { mud: { value: 0 }, dust: { value: 0.12 }, wet: { value: 0 }, place: { value: new THREE.Vector3(1, 1, 1) }, truckInverse: { value: new THREE.Matrix4() } },
  at: Array.from({ length: 4 }, () => ({ p: new THREE.Vector3(), c: new THREE.Vector3(), l: new THREE.Vector3(), r: new THREE.Vector3(), run: 0, on: false, wet: 0, mud: 0, spill: 0 })),
});

export function buildLife(renderer, scene, land, motes = true) {
  const quad = new THREE.Mesh(new THREE.BufferGeometry()), cam = new THREE.OrthographicCamera();
  quad.geometry.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); quad.geometry.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); quad.frustumCulled = false;
  const plain = { depthTest: false, depthWrite: false, toneMapped: false };
  function run(mesh, to) { const t = renderer.getRenderTarget(), a = renderer.autoClear, s = renderer.shadowMap.autoUpdate; renderer.autoClear = false; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(to); renderer.render(mesh, cam); renderer.setRenderTarget(t); renderer.autoClear = a; renderer.shadowMap.autoUpdate = s; }

  // ---- Prints: red is how deep, green how wet, blue how muddy ---------------------------------------
  const W = Math.min(matchMedia('(pointer: coarse)').matches ? 2048 : 4096, renderer.capabilities.maxTextureSize), here = { value: new THREE.Vector3(0, 0, SPAN / 2 - 0.3) }, prints = new THREE.WebGLRenderTarget(W, W, { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: 4 });
  const strip = new THREE.BufferGeometry(), P = new Float32Array(STAMPS * 6 * 3), Q = new Float32Array(STAMPS * 6 * 4), K = new Float32Array(STAMPS * 6 * 3);
  strip.setAttribute('position', new THREE.BufferAttribute(P, 3).setUsage(THREE.DynamicDrawUsage)); strip.setAttribute('tread', new THREE.BufferAttribute(Q, 4).setUsage(THREE.DynamicDrawUsage)); strip.setAttribute('load', new THREE.BufferAttribute(K, 3).setUsage(THREE.DynamicDrawUsage));
  const stamp = new THREE.Mesh(strip, new THREE.ShaderMaterial({ ...plain, side: THREE.DoubleSide, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    vertexShader: 'attribute vec4 tread; attribute vec3 load; varying vec4 vTread; varying vec3 vLoad; void main(){ vTread = tread; vLoad = load; gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: `varying vec4 vTread; varying vec3 vLoad; ${NOISE}
#define BAR .0079
void main(){ float x = vTread.x, a = abs(x), side = step(0., x), band = step(vLoad.r, 0.), k = fract(vTread.y / mix(.0106, BAR, band) + (a * .55 + side * .5) * (1. - band)), lug = smoothstep(.12, .24, k) * (1. - smoothstep(.62, .74, k)) * max(band, smoothstep(.02, .1, a)), edge = 1. - smoothstep(.82, 1., a); float patchy = .6 + .4 * vn(vTread.zw * 90.);
      gl_FragColor = vec4(abs(vLoad.r) * edge * (.34 + .66 * lug), vLoad.g * edge * patchy * (.45 + .55 * lug), vLoad.b * edge * patchy * lug, 1.); }` })); stamp.frustumCulled = false;
  // Wet spots where drops fell.
  const SPOTS = 64, spotAt = new Float32Array(SPOTS * 3), spots = new THREE.Points(new THREE.BufferGeometry(), new THREE.ShaderMaterial({ ...plain, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0., 1.); gl_PointSize = position.z; }', fragmentShader: 'void main(){ float r = length(gl_PointCoord * 2. - 1.); gl_FragColor = vec4(0., .75 * smoothstep(1., .6, r), 0., 1.); }' })); spots.geometry.setAttribute('position', new THREE.BufferAttribute(spotAt, 3).setUsage(THREE.DynamicDrawUsage)); spots.frustumCulled = false; let spotted = 0;
  function spot(x, z, wide) { if (spotted >= SPOTS || Math.max(Math.abs(x - here.value.x), Math.abs(z - here.value.y)) > SPAN / 2 - 0.3) return; const f = (v) => ((v / SPAN) % 1 + 1) % 1 * 2 - 1; spotAt.set([f(x), f(z), Math.max(2, wide * 2 / SPAN * W)], spotted++ * 3); }
  const dry = new THREE.Mesh(quad.geometry, new THREE.ShaderMaterial({ ...plain, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.ReverseSubtractEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: VERT, fragmentShader: 'void main(){ gl_FragColor = vec4(0., 3. / 255., 0., 0.); }' })); dry.frustumCulled = false;
  /** Wipes the prints between two spots along one axis, or all of them. */
  function wipe(axis, from, to) {
    const c = new THREE.Color(), a = renderer.getClearAlpha(), t = renderer.getRenderTarget(); renderer.getClearColor(c); renderer.setClearColor(0, 1);
    const cut = (u, v) => { if (v <= u) return; prints.scissorTest = true; if (axis) prints.scissor.set(0, u, W, v - u); else prints.scissor.set(u, 0, v - u, W); renderer.setRenderTarget(prints); renderer.clear(); };
    if (axis === undefined) { prints.scissorTest = false; renderer.setRenderTarget(prints); renderer.clear(); } else { const u = Math.round((((from / SPAN) % 1 + 1) % 1) * W), n = Math.round((to - from) / SPAN * W); cut(u, Math.min(W, u + n)); if (u + n > W) cut(0, u + n - W); }
    prints.scissorTest = false; renderer.setRenderTarget(t); renderer.setClearColor(c, a);
  }
  wipe();
  function follow(x, z) {
    const o = here.value, half = SPAN / 2, X = Math.round(x * 4) / 4, Z = Math.round(z * 4) / 4; if (Math.abs(X - o.x) >= SPAN || Math.abs(Z - o.y) >= SPAN) { o.x = X; o.y = Z; wipe(); return; }
    for (const [k, was, now] of [[0, o.x, X], [1, o.y, Z]]) { if (now > was) wipe(k, was + half, now + half); else if (now < was) wipe(k, now - half, was - half); } o.x = X; o.y = Z;
  }

  // ---- Dust, grit and drops -------------------------------------------------------------------------------------
  const N = 900, pos = new Float32Array(N * 3), info = new Float32Array(N * 4), tone = new Float32Array(N * 3), move = new Float32Array(N * 3), life = new Float32Array(N * 3); let nextOne = 0;
  const cloud = new THREE.BufferGeometry(); cloud.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage)); cloud.setAttribute('info', new THREE.BufferAttribute(info, 4).setUsage(THREE.DynamicDrawUsage)); cloud.setAttribute('tone', new THREE.BufferAttribute(tone, 3).setUsage(THREE.DynamicDrawUsage));
  const tall = { value: 800 };
  const flying = new THREE.Points(cloud, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, uniforms: { tall }, vertexShader: 'attribute vec4 info; attribute vec3 tone; varying vec4 vInfo; varying vec3 vTone; uniform float tall; void main(){ vInfo = info; vTone = tone; vec4 p = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; gl_PointSize = info.y > 0. ? clamp(info.x * projectionMatrix[1][1] * tall / -p.z, 1.2, 400.) : 0.; }',
    fragmentShader: `varying vec4 vInfo; varying vec3 vTone; ${NOISE} void main(){ vec2 q = gl_PointCoord * 2. - 1.; float r = length(q); if (r > 1.) discard; float a = vInfo.y; vec3 c = vTone;
      if (vInfo.z < .5) { float n = vn(gl_PointCoord * 4. + vInfo.w * 40.) * .6 + vn(gl_PointCoord * 9. + vInfo.w * 70.) * .4; a *= pow(1. - r, 1.4) * (.35 + n); } else if (vInfo.z < 1.5) { c *= .55 + .6 * clamp(.5 - q.y * .5 + q.x * .2, 0., 1.); a *= smoothstep(1., .75, r); } else { c = c * (.35 + 2.4 * smoothstep(.45, .1, length(q + vec2(.25, .3)))); a *= .3 + .6 * smoothstep(.4, .95, r); }
      gl_FragColor = vec4(c * a, a); }` })); flying.frustumCulled = false; flying.renderOrder = 4; scene.add(flying);
  const rnd = (a, b) => a + Math.random() * (b - a);
  function throwOne(kind, x, y, z, u, v, w, size, alpha, last, c) { const i = nextOne; nextOne = (nextOne + 1) % (N - 160); pos.set([x, y, z], i * 3); move.set([u, v, w], i * 3); info.set([size, alpha, kind, Math.random()], i * 4); life.set([last, last, alpha], i * 3); tone.set(c, i * 3); }
  // Specks that always hang in the air of the hall and catch the light.
  for (let i = N - 160; i < N; i++) { pos.set([rnd(-3, 3), rnd(-0.6, 1.4), rnd(-3, 3)], i * 3); info.set([rnd(0.0008, 0.002), motes ? rnd(0.12, 0.4) : 0, 1, Math.random()], i * 4); tone.set([2.2, 1.8, 1.3], i * 3); }

  // The truck you drive, and those of the others who drive along: each with its own dirt and its own wet tyres.
  const own = newCar(), { dirt, at } = own, guests = [], a = new THREE.Vector3(), axis = new THREE.Vector3(), ahead = new THREE.Vector3();
  let wait = 0, beat = 0, sweep = 0, clock = 0;
  const TONES = [[0.3, 0.28, 0.25], [0.62, 0.45, 0.25], [0.09, 0.06, 0.04], [0.34, 0.29, 0.23], [0.5, 0.46, 0.4], [0.12, 0.12, 0.12], [0.85, 0.9, 1], [0.7, 0.8, 0.9], [0.42, 0.31, 0.19], [0.24, 0.22, 0.12]];
  let stamps = 0;

  /** One truck: what its wheels press into the ground and throw up, and how dirty that makes it. */
  function tread(car, sim, root, wheels, dt, height, light, onDeck) {
    const { at, dirt, tyre, half, tracks } = car, roll = car.roll || tyre;
    ahead.set(0, 0, -1).applyQuaternion(root.quaternion); const going = sim.vel[0] * ahead.x + sim.vel[1] * ahead.y + sim.vel[2] * ahead.z, fast = Math.abs(going), rough = Math.abs(sim.wheel * roll - going), kind = onDeck ? 0 : car === own ? sim.ground_kind : land.waterAt(sim.pos[0], sim.pos[2]) > height(sim.pos[0], sim.pos[2], sim.pos[1]) + 0.004 ? 4 : land.kind(sim.pos[0], sim.pos[2]);
    wheels.forEach((hub, n) => {
      const w = at[tracks ? n : n ^ 1], turning = (tracks ? (n % 2 ? sim.wheel_l : sim.wheel_r) : sim.wheel) * roll, slip = turning - going - (tracks ? sim.omega[1] * (n % 2 ? -0.05 : 0.05) : 0), rough = Math.abs(slip); hub.getWorldPosition(w.c); axis.set(1, 0, 0).transformDirection(hub.parent.matrixWorld).setY(0).normalize(); const h = height(w.c.x, w.c.z, sim.pos[1]), touch = w.c.y - tyre < h + 0.006 && w.c.y > h;
      const level = land.waterAt(w.c.x, w.c.z), under = onDeck ? 0 : level > h + 0.003 ? 4 : land.kind(w.c.x, w.c.z), soft = [0.12, 1, 1, 0.55, 0, 0.1, 1, 0.06, 0.4, 0.2][under]; a.copy(w.c); a.y = h;
      if (under === 4) { w.wet = 1; w.mud = Math.max(0, w.mud - dt * 0.8); } else if (under === 2) { w.mud = Math.min(1, w.mud + dt * fast * 2); w.wet = Math.max(w.wet, 0.5); } else { const go = fast * dt; w.wet = Math.max(0, w.wet - go * 0.7); w.mud = Math.max(0, w.mud - go * 0.45); }
      const l = a.clone().addScaledVector(axis, -half), r = a.clone().addScaledVector(axis, half);
      // A track leaves one print, where it lets go of the ground.
      if (touch && w.on && !onDeck && under !== 4 && !(tracks && (n < 2) === going > 0)) {
        const step = Math.hypot(a.x - w.p.x, a.z - w.p.z);
        if (step > 0.0015 && step < 0.12) {
          const put = (v, q, side, y, i) => { const k = (stamps * 6 + i); P.set([(v.x / SPAN - bx) * 2 - 1, (v.z / SPAN - bz) * 2 - 1, 0], k * 3); Q.set([side, y, v.x, v.z], k * 4); K.set([tracks ? -soft : soft, w.wet, w.mud], k * 3); };
          const y0 = w.run, y1 = w.run + step; let bx = 0, bz = 0; const X = [w.l, w.r, l, r].map((v) => Math.floor(v.x / SPAN)), Z = [w.l, w.r, l, r].map((v) => Math.floor(v.z / SPAN));
          for (bx of new Set(X)) for (bz of new Set(Z)) { if (stamps >= STAMPS) break; put(w.l, 0, -1, y0, 0); put(w.r, 0, 1, y0, 1); put(r, 0, 1, y1, 2); put(w.l, 0, -1, y0, 3); put(r, 0, 1, y1, 4); put(l, 0, -1, y1, 5); stamps++; } w.run = y1; w.p.copy(a); w.l.copy(l); w.r.copy(r);
        } else if (step >= 0.12) { w.p.copy(a); w.l.copy(l); w.r.copy(r); }
      } else { w.p.copy(a); w.l.copy(l); w.r.copy(r); }
      w.on = touch; w.under = under;
      if (!touch) return;
      const c = TONES[under].map((x) => x * (0.25 + light * 1.5)), s = Math.sign(slip) || 1, throwAt = (k) => [-ahead.x * s * rough * k + rnd(-0.06, 0.06), rnd(0.15, 0.75) * Math.min(rough + fast * 0.3, 1.6), -ahead.z * s * rough * k + rnd(-0.06, 0.06)];
      const base = [a.x - ahead.x * s * 0.018, h + 0.004, a.z - ahead.z * s * 0.018], many = (rate) => { w.spill += rate * dt; const k = Math.floor(w.spill); w.spill -= k; return Math.min(k, 12); };
      if ((under > 0 && under < 4) || under >= 6) for (let i = many((fast * 6 + rough * 60) * (under === 2 ? 0.9 : under === 7 ? 0.25 : 1.2)); i > 0; i--) { const t = throwAt(0.55), dusty = under !== 2 && Math.random() < (under === 1 || under === 6 || under === 8 ? 0.45 : 0.3); if (dusty) throwOne(0, ...base, t[0] * 0.35, 0.05 + t[1] * 0.15, t[2] * 0.35, rnd(0.012, 0.03), rnd(0.07, 0.2) * Math.min(1, 0.3 + rough + fast * 0.4), rnd(0.7, 1.7), c); else throwOne(1, ...base, ...t, rnd(0.0007, under === 2 ? 0.0034 : 0.0019), 1, 0.9, c); }
    });
    const m = dirt.mud, d = dirt.dust, t = dirt.wet; if (kind === 2) { m.value = Math.min(1, m.value + dt * (fast * 0.12 + rough * 0.1)); t.value = Math.max(t.value, 0.35); } else if (kind === 4) { t.value = Math.min(1, t.value + dt * 1.5); m.value = Math.max(0.12 * m.value, m.value - dt * 0.12); d.value = Math.max(0, d.value - dt * 0.2); } else { t.value = Math.max(0, t.value - dt / 40); if (kind === 1 || kind === 3 || kind === 8) d.value = Math.min(0.85, d.value + dt * (fast + rough) * (1 - t.value) * 0.05); }
  }

  /** `wheels`: the hubs of the truck, front left first, or front right first for a tank; `at` always starts front right, as the simulation does; `running` is false while paused. */
  function update(sim, root, wheels, dt, running, height) {
    clock += dt; dirt.truckInverse.value.copy(root.matrixWorld).invert(); const light = land.light(sim.pos[0], sim.pos[2]); dirt.place.value.lerp(a.set(light, light, light), 1 - Math.exp(-dt * 6));
    for (let i = N - 160; i < N; i++) { const k = i * 3; pos[k] += Math.sin(clock * 0.13 + i) * 0.012 * dt; pos[k + 1] += Math.sin(clock * 0.21 + i * 1.7) * 0.01 * dt; pos[k + 2] += Math.cos(clock * 0.17 + i * 2.3) * 0.012 * dt; for (let q = 0; q < 3; q++) { const d = pos[k + q] - sim.pos[q] - (q === 1 ? 0.4 : 0), wide = q === 1 ? 1 : 3; if (d > wide) pos[k + q] -= wide * 2 * Math.ceil((d - wide) / wide / 2); else if (d < -wide) pos[k + q] += wide * 2 * Math.ceil((-d - wide) / wide / 2); } }
    follow(sim.pos[0], sim.pos[2]);
    for (const g of guests) { g.dirt.truckInverse.value.copy(g.root.matrixWorld).invert(); const l = land.light(g.sim.pos[0], g.sim.pos[2]); g.dirt.place.value.set(l, l, l); }
    if (running) {
      stamps = 0; tread(own, sim, root, wheels, dt, height, light, land.deck);
      for (const g of guests) tread(g, g.sim, g.root, g.wheels, dt, height, land.light(g.sim.pos[0], g.sim.pos[2]), land.high(g.sim.pos[0], g.sim.pos[2], g.sim.pos[1]));
      if (stamps) { for (const x of Object.values(strip.attributes)) x.needsUpdate = true; strip.setDrawRange(0, stamps * 6); run(stamp, prints); }
      if (spotted) { spots.geometry.attributes.position.needsUpdate = true; spots.geometry.setDrawRange(0, spotted); run(spots, prints); spotted = 0; }
      sweep += dt; if (sweep > 1.5) { sweep = 0; run(dry, prints); }
      // What flies falls, slows down and fades.
      for (let i = 0; i < N - 160; i++) { const k = i * 3, puff = info[i * 4 + 2] < 0.5; if (life[k] <= 0) { info[i * 4 + 1] = 0; continue; } life[k] -= dt; if (puff) { const f = Math.exp(-dt * 2.4); move[k] *= f; move[k + 1] = move[k + 1] * f + 0.012 * dt; move[k + 2] *= f; info[i * 4] += dt * 0.045; info[i * 4 + 1] = life[k + 2] * Math.max(0, life[k] / life[k + 1]) ** 1.3; } else move[k + 1] -= 9.81 * dt; for (let q = 0; q < 3; q++) pos[k + q] += move[k + q] * dt; if (!puff && move[k + 1] < 0 && pos[k + 1] < Math.max(height(pos[k], pos[k + 2], pos[k + 1] + 0.05), info[i * 4 + 2] > 1.5 ? land.waterAt(pos[k], pos[k + 2]) : -9)) life[k] = 0; }
    }
    for (const n of ['position', 'info', 'tone']) cloud.attributes[n].needsUpdate = true; renderer.getDrawingBufferSize(size); tall.value = size.y;
  }
  const size = new THREE.Vector2();
  return { update, dirt, spot, guests, fit(f) { own.tyre = f.tyre; own.half = f.half; own.tracks = !!f.tracked; own.roll = f.roll; }, dispose() { flying.removeFromParent(); for (const x of [prints, strip, spots.geometry, spots.material, stamp.material, dry.material, cloud, flying.material, quad.geometry]) x.dispose(); }, wheels: at, prints: prints.texture, at: here, show(on) { flying.visible = on; } };
}
