// Water that leaves the water: the sheets a wheel pushes aside, which tear into drops, what a spinning tyre
// throws up, the splash when it drops in, spray, and what drips off the truck afterwards. Drops that land make
// rings on the water or a dark spot on the ground.
import * as THREE from 'three';

const N = 2600, DROP = 0, MIST = 2, G = 9.81, UP = new THREE.Vector3(0, 1, 0);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, rnd = (a, b) => a + Math.random() * (b - a);

export function buildSplash({ renderer, scene, land, water, wheels, falls = [], open, spot, guests = [] }) {
  const P = new Float32Array(N * 3), V = new Float32Array(N * 3), D = new Float32Array(N * 4), life = new Float32Array(N), span = new Float32Array(N), strong = new Float32Array(N), U = water.uniforms;
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 2, 1, 3]);
  // data: radius in metres, strength, kind and age (kind + 0..0.99), light
  const live = [['at', P, 3], ['vel', V, 3], ['data', D, 4]].map(([n, a, k]) => { const b = new THREE.InstancedBufferAttribute(a, k).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); return b; }), seed = new Float32Array(N).map(() => Math.random()); g.setAttribute('seed', new THREE.InstancedBufferAttribute(seed, 1)); g.instanceCount = N;
  const own = { tall: { value: 800 }, air: { value: open ? new THREE.Vector3(0.95, 1.02, 1.12) : new THREE.Vector3(0.62, 0.58, 0.52) }, see: { value: 0 } };
  const mat = new THREE.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...own, wColor: U.wColor, wFoam: U.wFoam, wPx: U.wPx },
    vertexShader: `attribute vec3 at, vel; attribute vec4 data; attribute float seed; varying vec2 q, turn; varying vec4 vData; varying float vSeed, vFine, vNear; uniform float tall;
      void main(){ vData = data; vSeed = seed; q = position.xy; vec4 m = viewMatrix * vec4(at, 1.); float px = -m.z * 2. / (projectionMatrix[1][1] * tall); vec3 v = mat3(viewMatrix) * vel; float s = length(v.xy); vec2 d = s > .02 ? v.xy / s : vec2(0., 1.); turn = d;
        // Drops blur into streaks, as long as they fly in a 90th of a second.
        float wide = max(data.x, px * .75), far = min(s * .0032, data.x * 5. + .0008); vFine = min(1., data.x / wide); vFine *= vFine; vNear = smoothstep(.03, .13, -m.z); if (data.z >= 2.) far = 0.;
        m.xy += d * position.y * (wide + far) + vec2(d.y, -d.x) * position.x * wide; gl_Position = data.y > 0. && m.z < -.01 ? projectionMatrix * m : vec4(2., 2., 2., 1.); }`,
    fragmentShader: `varying vec2 q, turn; varying vec4 vData; varying float vSeed, vFine, vNear; uniform sampler2D wColor, wFoam; uniform vec2 wPx; uniform vec3 air; uniform float see;
      void main(){ float r = dot(q, q), age = fract(vData.z), kind = floor(vData.z); if (r > 1.) discard; vec3 sky = air * vData.w; vec2 here = gl_FragCoord.xy * wPx, on = turn * q.y + vec2(turn.y, -turn.x) * q.x;
        if (kind > 1.5) { float puff = texture2D(wFoam, q * .11 + vSeed * 7. + age * .05).b; float a = (1. - r) * (1. - r) * smoothstep(.2, .85, puff) * vData.y * vNear; gl_FragColor = vec4(sky * .8 * a, a); }
        else {
          // A drop is a lens that turns the picture behind it upside down.
          float z = sqrt(1. - r), F = .04 + .4 * pow(1. - z, 3.); vec3 back = mix(sky * .4, texture2D(wColor, here - on * z * .05).rgb, see); vec3 c = mix(back, sky * (.35 + .65 * smoothstep(-.6, .7, on.y)), F) + sky * 3.2 * smoothstep(.20, .06, length(on - vec2(-.32, .42))) + sky * .35 * smoothstep(-.35, -.8, on.y) * z;
          c = mix(sky * .95, c, vFine); float a = vData.y * mix(.75, .95, F) * smoothstep(1., .8, r) * vNear * mix(.3, 1., vFine); gl_FragColor = vec4(c * a, a); } }` });
  // The sheet that peels off each side of a wheel. A row of water leaves the waterline every moment, the outer part of it
  // faster; rows that left one after the other hang together. Where each bit is follows from when and how it left.
  const ROWS = 26, COLS = 8, LAST = 0.19, STRIPS = 8, M = STRIPS * ROWS * COLS, S0 = new Float32Array(M * 3), S1 = new Float32Array(M * 3), S2 = new Float32Array(M * 4), film = new THREE.BufferGeometry(), born = new Float32Array(STRIPS * ROWS).fill(-9), full = new Uint8Array(STRIPS * ROWS), index = new Uint16Array(STRIPS * ROWS * (COLS - 1) * 6), rowOf = new Uint8Array(STRIPS), ran = new Float32Array(STRIPS), force = new Float32Array(STRIPS), now = { value: 0 };
  const flat = [['position', S0, 3], ['left', S1, 3], ['bit', S2, 4]].map(([n, a, k]) => { const b = new THREE.BufferAttribute(a, k).setUsage(THREE.DynamicDrawUsage); film.setAttribute(n, b); return b; }); film.setIndex(new THREE.BufferAttribute(index, 1).setUsage(THREE.DynamicDrawUsage));
  const filmMat = new THREE.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...own, now, wColor: U.wColor, wFoam: U.wFoam, wPx: U.wPx },
    vertexShader: 'attribute vec3 left; attribute vec4 bit; varying vec4 vBit; varying float vAge, vHigh; varying vec3 vView; uniform float now; void main(){ float t = max(now - bit.x, 0.); vBit = bit; vAge = t / ' + LAST.toFixed(2) + '; vec3 p = position + left * t * (1. - .7 * t); p.y -= 4.9 * t * t; vHigh = p.y - position.y; vec4 m = viewMatrix * vec4(p, 1.); vView = m.xyz; gl_Position = projectionMatrix * m; }',
    fragmentShader: `varying vec4 vBit; varying float vAge, vHigh; varying vec3 vView; uniform sampler2D wColor, wFoam; uniform vec2 wPx; uniform vec3 air; uniform float see;
      void main(){ if (vAge > 1.) discard; float s = vBit.y, light = fract(vBit.w) * 1.5, power = floor(vBit.w) / 100.; vec3 v = normalize(-vView), n = normalize(cross(dFdx(vView), dFdy(vView))); if (dot(n, v) < 0.) n = -n;
        vec2 u = vec2(vBit.z * 7., s * .34 - vAge * .06); vec3 t = texture2D(wFoam, u).rgb, big = texture2D(wFoam, u * .37 + .4).rgb; vec2 bumps = vec2(texture2D(wFoam, u * 1.3 + .1).b, texture2D(wFoam, u.yx * 1.6 + .6).b) - .5; n = normalize(n + vec3(bumps * .9, 0.)); float torn = t.r * .55 + big.r * .6;
        // It tears from the lip down and as it gets older; fingers of water stand out where it lasts longest.
        float finger = texture2D(wFoam, vec2(vBit.z * 2.6, vBit.z * .7 + .2)).b; float much = 1.02 - 1.15 * vAge - (.35 + 1.1 * finger) * s * s - .35 * (1. - power) + .7 * (big.b - .5), w = .05 + fwidth(torn) * .8, whole = smoothstep(torn - w, torn + w, much) * smoothstep(0., .12, much), rim = 1. - smoothstep(.0, .2, much - torn);
        float F = .03 + .97 * pow(1. - clamp(dot(n, v), 0., 1.), 5.); vec3 sky = air * light, back = mix(sky * .35, texture2D(wColor, gl_FragCoord.xy * wPx - n.xy * .035).rgb, see); float milk = clamp(.03 + .3 * rim + .22 * vAge + .16 * s * s, 0., .8);
        vec3 h = normalize(v + normalize((viewMatrix * vec4(.35, .8, .3, 0.)).xyz)); vec3 c = mix(back * .93, sky * .9, milk) * (1. - F) + sky * F + sky * 2.2 * pow(max(dot(n, h), 0.), 60.); float a = whole * smoothstep(0., .25, power) * smoothstep(-.001, .004, vHigh) * smoothstep(1., .75, vAge) * smoothstep(0., .12, vAge) * mix(.8, 1., rim); gl_FragColor = vec4(c * a, a); }` });
  const films = new THREE.Mesh(film, filmMat); films.frustumCulled = false; films.renderOrder = 4; scene.add(films);
  function peel(q, x, y, z, fx, fz, ox, oz, up, power, light, moved) {
    const row = rowOf[q] = (rowOf[q] + 1) % ROWS, o = (q * ROWS + row) * COLS; ran[q] += moved; born[q * ROWS + row] = now.value; full[q * ROWS + row] = power > 0.02 ? 1 : 0;
    const a1 = now.value * 23 + q * 5, wob = 1 + 0.16 * Math.sin(a1) + 0.12 * Math.sin(a1 * 2.7 + 1) + 0.12 * Math.sin(a1 * 5.3 + 4), wob2 = 1 + 0.14 * Math.sin(a1 * 1.6 + 2) + 0.1 * Math.sin(a1 * 4.1);
    for (let c = 0; c < COLS; c++) { const s = c / (COLS - 1), i = o + c; S0.set([x, y, z], i * 3); const e = s ** 0.8 * wob, r = s * wob2; S1.set([fx * (0.25 + 0.75 * s) + ox * r, up * e, fz * (0.25 + 0.75 * s) + oz * r], i * 3); S2.set([now.value, s, ran[q], Math.floor(clamp(power) * 100) + clamp(light / 1.5, 0, 0.98)], i * 4); }
  }
  function sew() { let n = 0; for (let q = 0; q < STRIPS; q++) for (let k = 0; k < ROWS - 1; k++) { const r1 = (rowOf[q] - k + ROWS) % ROWS, r0 = (r1 - 1 + ROWS) % ROWS, a = q * ROWS + r1, b = q * ROWS + r0; if (now.value - born[b] > LAST) break; if (!full[a] || !full[b]) continue; for (let c = 0; c < COLS - 1; c++) { const i = a * COLS + c, j = b * COLS + c; index[n++] = i; index[n++] = j; index[n++] = i + 1; index[n++] = i + 1; index[n++] = j; index[n++] = j + 1; } } film.setDrawRange(0, n); film.index.needsUpdate = true; for (const f of flat) f.needsUpdate = true; films.visible = n > 0; }
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.renderOrder = 4; scene.add(mesh);

  let next = 0, few = 1, drip = 0, soak = 0, landed = 0;
  function put(kind, x, y, z, u, v, w, size, alpha, last, light) { const i = next; next = (next + 1) % N; P[i * 3] = x; P[i * 3 + 1] = y; P[i * 3 + 2] = z; V[i * 3] = u; V[i * 3 + 1] = v; V[i * 3 + 2] = w; D[i * 4] = size; D[i * 4 + 1] = strong[i] = alpha; D[i * 4 + 2] = kind; D[i * 4 + 3] = light; life[i] = span[i] = last; }
  /** Few big drops, many small ones. */
  const bead = () => 0.0003 + 0.0013 * Math.random() ** 3;
  const newFour = () => Array.from({ length: 4 }, () => ({ deep: 0, sheet: 0, throw: 0, mist: 0, shed: 0 })), own4 = newFour(), guestFours = new WeakMap(), ahead = new THREE.Vector3(), side = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), size = new THREE.Vector2();
  let tyre = 0.032, half = 0.0125, rise = 0.04, tracks = false;

  /** The wheels of one truck in the water, your own or another one; only your own pushes up whole sheets. Returns how many are in it. */
  function wade(sim, root, wheels, four, tyre, half, tracks, deck, height, dt, own) {
    ahead.set(0, 0, -1).applyQuaternion(root.quaternion); side.set(1, 0, 0).applyQuaternion(root.quaternion); const vx = sim.vel[0], vz = sim.vel[2], going = vx * ahead.x + sim.vel[1] * ahead.y + vz * ahead.z, speed = Math.hypot(vx, vz), light = clamp(land.light(sim.pos[0], sim.pos[2]), 0.12, 1.3); let inWater = 0;
    wheels.forEach((w, i) => {
      const o = four[i], turning = (tracks ? (i % 2 ? sim.wheel_l : sim.wheel_r) : sim.wheel) * tyre, spin = Math.abs(turning), level = deck ? -9 : land.waterAt(w.c.x, w.c.z), low = w.c.y - tyre, deep = clamp((level - low) / tyre, 0, 1.6) * (level > height(w.c.x, w.c.z, w.c.y) + 0.002 ? 1 : 0), was = o.deep, sink = (deep - was) / dt * tyre; o.deep = deep; const go = Math.sign(going) || 1, many = (k, rate) => { o[k] += rate * few * dt; const n = Math.floor(o[k]); o[k] -= n; return Math.min(n, 45); };
      if (deep > 0.03) {
        inWater++; const reach = tyre * Math.sqrt(Math.max(0, 1 - (1 - Math.min(deep, 1)) ** 2)), wade = smooth(0.03, 0.45, deep), push = speed * wade;
        // What the tread pushes aside in front: up and out to both sides, the faster the higher.
        const strongly = smooth(0.22, 0.8, speed) * smooth(0.08, 0.4, deep); if (own) for (let s = -1; s <= 1; s += 2) peel(i * 2 + (s > 0 ? 1 : 0), w.c.x + ahead.x * go * reach * 0.8 + side.x * s * half * 0.8, level - 0.001, w.c.z + ahead.z * go * reach * 0.8 + side.z * s * half * 0.8, ahead.x * go * push * 0.75, ahead.z * go * push * 0.75, side.x * s * (0.62 * push + 0.05), side.z * s * (0.62 * push + 0.05), 0.72 * push + 0.12, strongly, light, speed * dt);
        for (let n = many('mist', (900 * smooth(0.25, 1.2, speed) + 60 * smooth(0.05, 0.3, speed)) * wade); n > 0; n--) { const s = Math.random() < 0.5 ? -1 : 1, fast = Math.random(), out = (0.15 + 0.6 * fast) * push * rnd(0.8, 1.2) + rnd(0, 0.08), up = (0.1 + 0.75 * fast) * push * rnd(0.8, 1.35) + 0.1, k = go * rnd(-0.2, 1) * reach, f = go * rnd(-0.1, 0.8) * push;
          put(DROP, w.c.x + ahead.x * k + side.x * s * rnd(0.6, 1.1) * half, level + 0.003, w.c.z + ahead.z * k + side.z * s * rnd(0.6, 1.1) * half, ahead.x * f + side.x * s * out, up, ahead.z * f + side.z * s * out, bead(), 1, 1.2, light); }
        // Drops in from above, or hits the water at speed: a crown all around.
        if (sink > 0.12 && deep - was > 0.02) { const hit = clamp((sink - 0.08) * 1.6 + speed * 0.25, 0, 1.4); for (let n = Math.round(150 * hit * few); n > 0; n--) { const t = rnd(0, 6.283), c = Math.cos(t), e = Math.sin(t), out = rnd(0.15, 0.6) * (0.4 + hit), up = rnd(0.3, 1) * (0.35 + hit * 0.8); put(DROP, w.c.x + c * reach * 0.9, level + 0.002, w.c.z + e * half * 1.2, c * out + vx * 0.4, up, e * out + vz * 0.4, bead() * 1.2, 1, 1.3, light); } water.ring(w.c.x, w.c.z, 0.02, -0.006 * hit, hit); }
      }
      else if (own) for (const q of [i * 2, i * 2 + 1]) full[q * ROWS + rowOf[q]] = 0;
      // What the tread carries up out of the water and lets go: straight off the tyre, so a spinning one throws high.
      const load = Math.max(smooth(0.03, 0.4, deep), 0.35 * (w.shed ?? 0)); w.shed = deep > 0.03 ? 1 : Math.max(0, (w.shed ?? 0) - dt * (0.25 + spin * 1.6)); const turn = Math.sign(turning) || 1;
      for (let n = many('throw', load * (560 * smooth(0.25, 1.8, spin) + (deep > 0.03 ? 260 * smooth(0.15, 1.2, Math.abs(spin - Math.abs(going))) : 0))); n > 0; n--) {
        const start = deep > 0.03 ? Math.acos(clamp(1 - deep, -1, 1)) : 0.3, t = start + rnd(0, 1) ** 1.6 * 1.5, c = Math.cos(t), e = Math.sin(t), s = rnd(-1, 1), v = turning * rnd(0.75, 1.02);
        a.copy(ahead).multiplyScalar(-e * turn * tyre).addScaledVector(UP, -c * tyre).addScaledVector(side, s * half); b.copy(ahead).multiplyScalar(-c * v + going).addScaledVector(UP, e * Math.abs(v)).addScaledVector(side, s * rnd(0.02, 0.14) * spin);
        put(DROP, w.c.x + a.x, w.c.y + a.y, w.c.z + a.z, b.x, b.y, b.z, bead(), 1, 1.4, light);
      }
      if (deep > 0.1 && speed + spin > 1.3) for (let n = many('shed', 9 * smooth(1.3, 3, speed + spin)); n > 0; n--) put(MIST, w.c.x - ahead.x * go * tyre + rnd(-0.02, 0.02), level + 0.015, w.c.z - ahead.z * go * tyre + rnd(-0.02, 0.02), vx * 0.3, rnd(0.08, 0.2), vz * 0.3, rnd(0.02, 0.04), 0.22, rnd(0.35, 0.8), light);
    });
    return inWater;
  }

  /** After the wheels of life.js have found out what they stand on. `soaked` is how wet the truck is. */
  function update(sim, root, dt, running, height, soaked) {
    renderer.getDrawingBufferSize(size); own.tall.value = size.y; own.see.value = U.wColor.value ? 1 : 0; if (!running) return; dt = Math.min(dt, 0.05);
    now.value += dt; const inWater = wade(sim, root, wheels, own4, tyre, half, tracks, land.deck, height, dt, true);
    for (const g of guests) { if (!guestFours.has(g)) guestFours.set(g, newFour()); wade(g.sim, g.root, g.at, guestFours.get(g), g.tyre, g.half * 1.25, g.tracks, land.high(g.sim.pos[0], g.sim.pos[2], g.sim.pos[1]), height, dt, false); }
    const vx = sim.vel[0], vz = sim.vel[2], light = clamp(land.light(sim.pos[0], sim.pos[2]), 0.12, 1.3);
    // Out of the water it runs off the frame and the axles for a while.
    soak = inWater ? Math.min(1, soak + dt * 2) : soak * Math.exp(-dt / 3.5); if (soaked < 0.03) soak = 0;
    for (drip += (inWater ? 0 : 75 * soak * soak + 2.5 * smooth(0.05, 0.4, soak)) * few * dt; drip > 1; drip--) { a.set(rnd(-1, 1) * 0.036, rnd(-0.022, -0.004), rnd(-0.085, 0.085)).applyMatrix4(root.matrixWorld); put(DROP, a.x, a.y, a.z, vx + rnd(-0.02, 0.02), Math.min(sim.vel[1], 0), vz + rnd(-0.02, 0.02), rnd(0.0006, 0.0014), 1, 1.2, light); }
    // Under a fall it drums on the roof and shoots off to all sides.
    for (const f of falls) { const L = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]) || 1, dx = (f.b[0] - f.a[0]) / L, dz = (f.b[1] - f.a[1]) / L, px = sim.pos[0] - f.a[0], pz = sim.pos[2] - f.a[1], u = px * dx + pz * dz, top = sim.pos[1] + rise, v = -px * dz + pz * dx, amount = Math.min(f.amount ?? 1, 1.5), land2 = (0.24 + 0.2 * amount) * Math.sqrt(2 * Math.max(f.top - top, 0) / G); if (u < -0.05 || u > L + 0.05 || Math.abs(v - land2) > 0.11 || top > f.top || top < f.bottom - 0.02) continue;
      const hard = Math.sqrt(2 * G * (f.top - top)); under = 1; soak = 1; for (let n = Math.round(rnd(0, 1) + 1000 * amount * few * dt); n > 0; n--) { const s = clamp(u + rnd(-0.05, 0.05), 0, L), t = rnd(0, 6.283), out = hard * rnd(0.08, 0.42); put(DROP, f.a[0] + dx * s - dz * land2 + rnd(-0.03, 0.03), top - rnd(0, 0.012), f.a[1] + dz * s + dx * land2 + rnd(-0.03, 0.03), Math.cos(t) * out, hard * rnd(0.05, 0.3), Math.sin(t) * out, bead(), 1, 1, Math.max(light, 0.75)); }
      if (Math.random() < 26 * dt * few) put(MIST, f.a[0] + dx * u - dz * land2 + rnd(-0.04, 0.04), top + 0.006, f.a[1] + dz * u + dx * land2 + rnd(-0.04, 0.04), rnd(-0.25, 0.25), rnd(0.15, 0.35), rnd(-0.25, 0.25), rnd(0.015, 0.03), 0.4, rnd(0.25, 0.5), Math.max(light, 0.6)); }
    // Everything flies, slows down in the air and lands.
    landed = 0;
    for (let i = 0; i < N; i++) {
      if (life[i] <= 0) { D[i * 4 + 1] = 0; continue; } const k = i * 3, q = i * 4, kind = Math.floor(D[q + 2]); life[i] -= dt; const t = clamp(1 - life[i] / span[i], 0, 0.99); D[q + 2] = kind + t;
      const drag = Math.exp(-dt * (kind === MIST ? 3 : 0.0011 / D[q])); V[k] *= drag; V[k + 2] *= drag; V[k + 1] = kind === MIST ? V[k + 1] * drag - 0.05 * dt : V[k + 1] * drag - G * dt; for (let n = 0; n < 3; n++) P[k + n] += V[k + n] * dt;
      if (kind === MIST) { D[q] += dt * 0.07; D[q + 1] = strong[i] * smooth(0, 0.15, t) * (1 - t); continue; }
      if (V[k + 1] < 0) { const wet = land.waterAt(P[k], P[k + 2]), floor = height(P[k], P[k + 2], P[k + 1] + 0.03); if (P[k + 1] < Math.max(wet, floor)) { life[i] = 0; if (kind === DROP && landed++ < 14) { if (wet > floor + 0.002) { if (D[q] > 0.0007) water.ring(P[k], P[k + 2], 0.0065, -Math.min(0.0024, D[q] * 1.1), 0.05); } else spot(P[k], P[k + 2], D[q] * rnd(2, 3.4)); } } }
    }
    for (const x of live) x.needsUpdate = true; sew();
  }
  let under = 0;
  return { update, fit(f) { tyre = f.tyre; half = f.half * 1.25; rise = f.rise ?? 0.045; tracks = !!f.tracked; }, setLevel(l) { few = { high: 1, medium: 0.5 }[l] ?? 0.2; mesh.visible = true; }, /** True once after water fell on the truck. */ get rained() { const u = under; under = 0; return u; }, dispose() { mesh.removeFromParent(); g.dispose(); mat.dispose(); films.removeFromParent(); film.dispose(); filmMat.dispose(); } };
}
