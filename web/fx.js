// The camera and the air in front of it. The scene is drawn in high dynamic range and then goes through
// what a modern game does before it reaches the screen: ambient occlusion, contact shadows, light in dusty
// air, reflections from the last frame, depth of field, bloom, a film curve, sharpening and grain. When
// the graphics chip can't keep up, the picture is drawn a little smaller and sharpened back up.
import * as THREE from 'three';

const VERT = 'varying vec2 uv0; void main(){ uv0 = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const HEAD = `varying vec2 uv0; uniform highp sampler2D depth; uniform mat4 unproject; uniform vec2 px;
  vec3 at(vec2 uv){ float d = texture2D(depth, uv).r; vec4 q = unproject * vec4(vec3(uv, d) * 2. - 1., 1.); return q.xyz / q.w; }
  float ign(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }`;

export function buildFx(renderer) {
  const size = new THREE.Vector2(), quad = new THREE.Mesh(new THREE.BufferGeometry()), cam = new THREE.OrthographicCamera();
  quad.geometry.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); quad.geometry.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); quad.frustumCulled = false;
  const pass = (frag, uniforms, more = {}) => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...more });
  const U = { depth: { value: null }, unproject: { value: new THREE.Matrix4() }, px: { value: new THREE.Vector2() } };
  // What the scene's own materials may use: last frame's picture and depth, for reflections.
  const shared = { lastFrame: { value: null }, lastView: { value: new THREE.Matrix4() }, lastProj: { value: new THREE.Matrix4() }, mirror: { value: 0 } };

  const shade = pass(`${HEAD}
    uniform mat4 project, toShadow; uniform vec3 toSun; uniform highp sampler2DShadow shadowMap; uniform float haze, frame, reach;
    void main(){
      float d = texture2D(depth, uv0).r; vec3 p = at(uv0); float z = -p.z, n1 = ign(gl_FragCoord.xy + 5.588238 * mod(frame, 8.)); float ao = 1., contact = 1.;
      if (d < 1.) {
        vec3 l = p - at(uv0 - vec2(px.x, 0.)), r = at(uv0 + vec2(px.x, 0.)) - p, b = p - at(uv0 - vec2(0., px.y)), t = at(uv0 + vec2(0., px.y)) - p;
        vec3 n = normalize(cross(abs(l.z) < abs(r.z) ? l : r, abs(b.z) < abs(t.z) ? b : t)), v = normalize(-p); if (dot(n, v) < 0.) n = -n;
        // Horizon-based occlusion: how much of the sky each pair of directions still sees.
        float R = reach * z, sum = 0.; vec2 step1 = R * vec2(project[0][0], project[1][1]) * .5 / z / 5.;
        for (int i = 0; i < 3; i++) {
          float a = (float(i) + n1) * 1.0471976; vec2 o = vec2(cos(a), sin(a)); vec3 dir = vec3(o, 0.), ortho = dir - dot(dir, v) * v, axis = normalize(cross(ortho, v)), pn = n - axis * dot(n, axis); float len = max(length(pn), 1e-4);
          float g = sign(dot(ortho, pn)) * acos(clamp(dot(pn, v) / len, -1., 1.)); vec2 h = vec2(-1.);
          for (int k = 0; k < 5; k++) { float s = (float(k) + fract(n1 * 7.3 + float(i) * .37)) ; s = s * (.35 + .13 * s) + .4; vec2 off = o * step1 * s * 1.4;
            vec3 e = at(uv0 + off) - p, f = at(uv0 - off) - p; float le = length(e), lf = length(f);
            h.x = max(h.x, mix(dot(e, v) / le, -1., smoothstep(R * .5, R * 1.3, le))); h.y = max(h.y, mix(dot(f, v) / lf, -1., smoothstep(R * .5, R * 1.3, lf))); }
          float h1 = g + max(-acos(h.y) - g, -1.5708), h2 = g + min(acos(h.x) - g, 1.5708), sg = sin(g), cg = cos(g);
          sum += len * .25 * (cg + 2. * h1 * sg - cos(2. * h1 - g) + cg + 2. * h2 * sg - cos(2. * h2 - g));
        }
        ao = clamp(sum / 3., 0., 1.);
        // Short march towards the light, for the shadows under small things that a shadow map misses.
        if (dot(n, toSun) > .02) { float L = .022 * z, hit = 0.; vec3 q = p + n * .0012 * z;
          for (int i = 0; i < 9; i++) { vec3 s = q + toSun * L * (float(i) + n1) / 9.; vec4 c = project * vec4(s, 1.); vec2 w = c.xy / c.w * .5 + .5; if (w.x < 0. || w.y < 0. || w.x > 1. || w.y > 1.) break; float gap = -s.z + at(w).z; if (gap > .0006 * z && gap < .02 * z) { hit = 1. - float(i) / 12.; break; } }
          contact = 1. - hit; }
      }
      // Dust in the air, where the light gets through.
      float shaft = 0.; if (haze > 0.) { float far = min(length(p), 9.); vec3 dir = normalize(p); for (int i = 0; i < 14; i++) { float s = far * (float(i) + n1) / 14.; vec4 c = toShadow * vec4(dir * s, 1.); shaft += texture(shadowMap, c.xyz / c.w - vec3(0., 0., .0004)); } shaft *= far / 14. / 9.; }
      gl_FragColor = vec4(ao, contact, shaft, 1.);
    }`, { ...U, project: { value: new THREE.Matrix4() }, toShadow: { value: new THREE.Matrix4() }, toSun: { value: new THREE.Vector3() }, shadowMap: { value: null }, haze: { value: 0 }, frame: { value: 0 }, reach: { value: 0.05 } });
  const blur = pass(`${HEAD} uniform sampler2D src; uniform vec2 dir; void main(){ float z = at(uv0).z, w = 1.; vec4 c = texture2D(src, uv0); for (int i = -3; i <= 3; i++) { if (i == 0) continue; vec2 q = uv0 + dir * float(i); float k = exp(-abs(at(q).z - z) / (.012 * -z) - float(i * i) * .12); c += texture2D(src, q) * k; w += k; } gl_FragColor = c / w; }`, { ...U, src: { value: null }, dir: { value: new THREE.Vector2() } });
  const join = pass(`${HEAD} uniform sampler2D src, shades; uniform vec3 dust; uniform float haze, direct;
    void main(){ vec4 c = texture2D(src, uv0); vec3 s = texture2D(shades, uv0).rgb; float l = dot(c.rgb, vec3(.3, .6, .1)), keep = smoothstep(2., 5., l);
      // Light that bounces around in a corner takes on the colour of the corner.
      vec3 alb = clamp(c.rgb / (l + .15) * .5, 0., .9), ao = max(vec3(s.r), ((s.r * (2.04 * alb - .33) + (.59 * -4.8 * alb + .64)) * s.r + 2.76 * alb + .69) * s.r * step(0., s.r));
      ao = mix(vec3(s.r), clamp(ao, 0., 1.), .6); c.rgb *= mix(ao * mix(1. - direct, 1., s.g), vec3(1.), keep); c.rgb += dust * haze * s.b;
      gl_FragColor = vec4(min(c.rgb, vec3(60.)), -at(uv0).z); }`, { ...U, src: { value: null }, shades: { value: null }, dust: { value: new THREE.Color() }, haze: { value: 0 }, direct: { value: 0.5 } });
  // Lens blur. Alpha carries how far out of focus a spot is: negative in front, positive behind.
  const LENS = 'uniform float focus, room, lens, most; float coc(float z){ float d = z - focus; return clamp(lens * sign(d) * max(abs(d) - room, 0.) / z, -most, most); }';
  const halve = pass(`varying vec2 uv0; uniform sampler2D src; uniform vec2 px; ${LENS} void main(){ vec4 s = vec4(0.); float w = 0., c = 0.; for (int i = 0; i < 4; i++) { vec4 t = texture2D(src, uv0 + px * (vec2(i & 1, i >> 1) - .5)); float k = 1. / (1. + max(t.r, max(t.g, t.b))), o = coc(t.a); s += vec4(t.rgb, 0.) * k; w += k; if (abs(o) > abs(c)) c = o; } gl_FragColor = vec4(s.rgb / w, c); }`, { src: { value: null }, px: { value: new THREE.Vector2() }, focus: { value: 1 }, room: { value: 0.1 }, lens: { value: 0 }, most: { value: 10 } });
  const bokeh = pass(`varying vec2 uv0; uniform sampler2D src; uniform vec2 px; uniform float most;
    float ign(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
    void main(){ vec4 c = texture2D(src, uv0); vec3 back = c.rgb * .2, front = vec3(0.); float bw = .2, fw = 0., phi = 0.;
      for (int i = 0; i < 48; i++) { float r = sqrt((float(i) + .5) / 48.) * most, a = float(i) * 2.399963 + phi; vec4 s = texture2D(src, uv0 + vec2(cos(a), sin(a)) * r * px);
        // Things behind never smear over what is sharp in front of them.
        float b = clamp(min(s.a, max(c.a, 0.)) - r + 1.5, 0., 1.5), f = clamp(-s.a - r + 1.5, 0., 1.5); back += s.rgb * b; bw += b; front += s.rgb * f; fw += f; }
      float near = clamp(fw / 35., 0., 1.); gl_FragColor = vec4(mix(back / bw, front / max(fw, 1e-3), near), near); }`, { src: { value: null }, px: { value: new THREE.Vector2() }, most: halve.uniforms.most });
  // Fills the gaps between the dots of the blur, only where there is blur.
  const fill = pass(`varying vec2 uv0; uniform sampler2D src, sharp; uniform vec2 px; uniform float most; void main(){ vec4 c = texture2D(src, uv0); float o = max(abs(texture2D(sharp, uv0).a), c.a * most), r = o * .24; vec4 s = c; if (o > .5) { for (int i = 0; i < 8; i++) { float a = float(i) * .7854; s += texture2D(src, uv0 + vec2(cos(a), sin(a)) * r * px); } s /= 9.; } gl_FragColor = s; }`, { src: { value: null }, sharp: { value: null }, px: { value: new THREE.Vector2() }, most: halve.uniforms.most });
  const down = pass(`varying vec2 uv0; uniform sampler2D src; uniform vec2 px; uniform float first; vec3 t(float x, float y){ vec3 c = texture2D(src, uv0 + px * vec2(x, y)).rgb; if (first > 0.) { c = min(c, vec3(30.)); float l = max(c.r, max(c.g, c.b)); c *= max(l - first, 0.) / max(l, 1e-4); c /= 1. + l * .1; } return c; }
    void main(){ gl_FragColor = vec4(t(0., 0.) * .125 + (t(-2., -2.) + t(2., -2.) + t(-2., 2.) + t(2., 2.)) * .03125 + (t(0., -2.) + t(0., 2.) + t(-2., 0.) + t(2., 0.)) * .0625 + (t(-1., -1.) + t(1., -1.) + t(-1., 1.) + t(1., 1.)) * .125, 1.); }`, { src: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } });
  const rise = pass(`varying vec2 uv0; uniform sampler2D src; uniform vec2 px; vec3 t(float x, float y){ return texture2D(src, uv0 + px * vec2(x, y)).rgb; } void main(){ gl_FragColor = vec4((t(0., 0.) * 4. + (t(-1., 0.) + t(1., 0.) + t(0., -1.) + t(0., 1.)) * 2. + t(-1., -1.) + t(1., -1.) + t(-1., 1.) + t(1., 1.)) / 16., 1.); }`, { src: { value: null }, px: { value: new THREE.Vector2() } }, { blending: THREE.AdditiveBlending, transparent: true });
  const film = pass(`varying vec2 uv0; uniform sampler2D src, glow, soft, seen; uniform vec2 px; uniform float exposure, adapt, shine, film, blurred, frame, sharp, grain; ${LENS}
    float h(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
    // Film: ACES as fitted by Stephen Hill. Outdoors a gentler curve that the backdrop pictures were made with.
    vec3 curve(vec3 c){ if (film < .5) { float m = max(max(max(c.r, c.g), c.b), 1e-6), t = m < .5 ? m : .5 + .5 * (1. - exp(-(m - .5) / .5)); return c * (t / m); }
      c = mat3(.59719, .076, .0284, .35458, .90834, .13383, .04823, .01566, .83777) * c; c = (c * (c + .0245786) - .000090537) / (c * (.983729 * c + .432951) + .238081); return clamp(mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602) * c, 0., 1.); }
    vec3 look(vec2 uv){ return texture2D(src, uv).rgb; }
    void main(){ vec2 r = uv0 - .5; float edge = dot(r, r); vec4 s = texture2D(src, uv0); vec3 c = s.rgb;
      if (film > .5) { c.r = look(uv0 - r * edge * .002).r; c.b = look(uv0 + r * edge * .002).b; }
      if (sharp > 0.) { vec3 n = look(uv0 + vec2(0., px.y)), o = look(uv0 - vec2(0., px.y)), e = look(uv0 + vec2(px.x, 0.)), w = look(uv0 - vec2(px.x, 0.)); vec3 lo = min(c, min(min(n, o), min(e, w))), hi = max(c, max(max(n, o), max(e, w))); c = clamp(c + (c * 4. - n - o - e - w) * sharp, lo, hi); }
      if (blurred > 0.) { vec4 b = texture2D(soft, uv0); c = mix(c, b.rgb, max(smoothstep(.4, 1.6, abs(coc(s.a))), b.a)); }
      c += texture2D(glow, uv0).rgb * shine; if (adapt > 0.) c *= clamp(pow(.16 / max(texture2D(seen, vec2(.5)).r, .002), .42), .8, 2.1); c = curve(c * exposure * (1. - edge * (film > .5 ? .55 : .22)));
      c = mix(c * 12.92, 1.055 * pow(max(c, vec3(0.)), vec3(1. / 2.4)) - .055, step(.0031308, c));
      if (film > .5) { float l = dot(c, vec3(.3, .59, .11)); c = mix(vec3(l), c, 1.06); c += (1. - l) * (1. - l) * vec3(-.004, .001, .008) + l * vec3(.012, .004, -.014) * l; }
      c += (h(gl_FragCoord.xy + frame * 17.3) - .5) * (grain * (1.2 - dot(c, vec3(.33))) + 1. / 255.); gl_FragColor = vec4(c, 1.); }`,
    { src: { value: null }, glow: { value: null }, soft: { value: null }, seen: { value: null }, adapt: { value: 0 }, px: { value: new THREE.Vector2() }, exposure: { value: 1 }, shine: { value: 0.05 }, film: { value: 0 }, blurred: { value: 0 }, frame: { value: 0 }, sharp: { value: 0.12 }, grain: { value: 0 }, focus: halve.uniforms.focus, room: halve.uniforms.room, lens: halve.uniforms.lens, most: { value: 10 } });

  let T = null, W = 0, H = 0, scale = 1, slow = 0, fast = 0, count = 0, level = 'high';
  const target = (w, h, o = {}) => new THREE.WebGLRenderTarget(Math.max(1, w), Math.max(1, h), { type: THREE.HalfFloatType, depthBuffer: false, magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter, ...o });
  function resize() {
    renderer.getDrawingBufferSize(size); const w = Math.round(size.x * scale), h = Math.round(size.y * scale); if (T && w === W && h === H) return; if (T) for (const t of Object.values(T).flat()) { t.depthTexture?.dispose(); t.dispose(); }
    W = w; H = h; const a = w >> 1, b = h >> 1, depth = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
    T = { scene: target(w, h, { samples: 4, depthBuffer: true, depthTexture: depth }), full: target(w, h), shadeA: target(a, b, { type: THREE.UnsignedByteType }), shadeB: target(a, b, { type: THREE.UnsignedByteType }), soft: target(a, b), bokeh: target(a, b), dots: target(a, b), last: target(a, b, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), glow: [1, 2, 3, 4, 5, 6].map((k) => target(w >> k, h >> k)) };
  }
  const run = (m, to) => { quad.material = m; renderer.setRenderTarget(to); renderer.render(quad, cam); };
  // The eye gets used to the dark in a cave, and to the light again outside.
  const eye = pass(`uniform sampler2D src, was; uniform float rate; void main(){ float l = 0.; for (int i = 0; i < 9; i++) l += log(dot(min(textureLod(src, vec2(.3 + .2 * float(i % 3), .3 + .2 * float(i / 3)), 7.).rgb, vec3(4.)), vec3(.3, .6, .1)) + .004); gl_FragColor = vec4(mix(texture2D(was, vec2(.5)).r, exp(l / 9.), rate), 0., 0., 1.); }`, { src: { value: null }, was: { value: null }, rate: { value: 1 } });
  let eyeA = null, eyeB = null;
  const copy = pass('varying vec2 uv0; uniform sampler2D src; void main(){ gl_FragColor = texture2D(src, uv0); }', { src: { value: null } });

  return {
    shared,
    setLevel(l) { level = l; if (l === 'low') { shared.mirror.value = 0; } scale = 1; slow = fast = 0; },
    /** Draws a frame. `o`: sun (light with its shadow), film, haze, dust, focus, lens (0 is all sharp), reach. */
    render(scene, camera, o, dt) {
      if (level === 'low') { renderer.setRenderTarget(null); renderer.render(scene, camera); return; }
      const rich = level === 'high';
      // Keep it smooth: give up resolution first, take it back when there is time to spare.
      if (dt > 0 && dt < 0.1) { if (dt > 1 / 42) { slow += dt; fast = 0; } else { slow = Math.max(0, slow - dt * 0.5); fast = dt < 1 / 57 ? fast + dt : Math.max(0, fast - dt * 4); } if (slow > 1 && scale > 0.6) { scale = Math.max(0.6, scale - 0.1); slow = 0; } if (fast > 12 && scale < 1) { scale = Math.min(1, scale + 0.1); fast = 0; } }
      resize(); count++;
      const auto = renderer.info.autoReset; renderer.setRenderTarget(T.scene); renderer.render(scene, camera); const clear = renderer.autoClear, shadows = renderer.shadowMap.autoUpdate; renderer.autoClear = false; renderer.shadowMap.autoUpdate = false;
      U.depth.value = T.scene.depthTexture; U.unproject.value.copy(camera.projectionMatrixInverse); U.px.value.set(2 / W, 2 / H);
      const s = shade.uniforms, map = o.sun?.shadow.map; s.project.value.copy(camera.projectionMatrix); s.frame.value = 0; s.reach.value = o.reach; s.toSun.value.copy(o.sun.position).sub(o.sun.target.position).normalize().transformDirection(camera.matrixWorldInverse);
      s.haze.value = rich && map?.depthTexture ? o.haze : 0; s.shadowMap.value = map?.depthTexture ?? null; s.toShadow.value.multiplyMatrices(o.sun.shadow.matrix, camera.matrixWorld);
      run(shade, T.shadeA); blur.uniforms.src.value = T.shadeA.texture; blur.uniforms.dir.value.set(2 / W, 0); run(blur, T.shadeB); blur.uniforms.src.value = T.shadeB.texture; blur.uniforms.dir.value.set(0, 2 / H); run(blur, T.shadeA);
      const j = join.uniforms; j.src.value = T.scene.texture; j.shades.value = T.shadeA.texture; j.haze.value = s.haze.value; j.dust.value.copy(o.sun.color).multiplyScalar(o.sun.intensity * 0.1); j.direct.value = o.film ? 0.6 : 0.42; run(join, T.full);
      const full = T.full.texture; if (rich) { copy.uniforms.src.value = full; run(copy, T.last); shared.lastFrame.value = T.last.texture; shared.lastView.value.copy(camera.matrixWorldInverse); shared.lastProj.value.copy(camera.projectionMatrix); shared.mirror.value = 1; const first = !eyeA; eyeA ??= target(1, 1); eyeB ??= target(1, 1); eye.uniforms.src.value = T.last.texture; eye.uniforms.was.value = eyeA.texture; eye.uniforms.rate.value = first ? 1 : 1 - Math.exp(-dt * 1.6); run(eye, eyeB); [eyeA, eyeB] = [eyeB, eyeA]; film.uniforms.seen.value = eyeA.texture; } else shared.mirror.value = 0;
      const lens = rich ? o.lens * H / 2 : 0, h = halve.uniforms; h.focus.value = o.focus; h.room.value = o.room; h.lens.value = lens; h.most.value = Math.min(H * 0.011, 14); film.uniforms.most.value = h.most.value; film.uniforms.blurred.value = lens > 0 ? 1 : 0;
      if (lens > 0) { h.src.value = full; h.px.value.set(1 / W, 1 / H); run(halve, T.soft); bokeh.uniforms.src.value = T.soft.texture; bokeh.uniforms.px.value.set(2 / W, 2 / H); run(bokeh, T.bokeh); fill.uniforms.src.value = T.bokeh.texture; fill.uniforms.sharp.value = T.soft.texture; fill.uniforms.px.value.set(2 / W, 2 / H); run(fill, T.dots); film.uniforms.soft.value = T.dots.texture; }
      let from = full, fw = W, fh = H; T.glow.forEach((t, i) => { down.uniforms.src.value = from; down.uniforms.px.value.set(1 / fw, 1 / fh); down.uniforms.first.value = i ? 0 : 0.7; run(down, t); from = t.texture; fw = t.width; fh = t.height; });
      for (let i = T.glow.length - 1; i > 0; i--) { rise.uniforms.src.value = T.glow[i].texture; rise.uniforms.px.value.set(1 / T.glow[i].width, 1 / T.glow[i].height); run(rise, T.glow[i - 1]); }
      const f = film.uniforms; f.src.value = full; f.glow.value = T.glow[0].texture; f.px.value.set(1 / W, 1 / H); f.exposure.value = renderer.toneMappingExposure; f.film.value = o.film ? 1 : 0; f.adapt.value = rich && o.film ? 1 : 0; f.shine.value = o.film ? 0.07 : 0.045; f.frame.value = count % 64; f.grain.value = o.film ? 0.02 : 0.01; f.sharp.value = 0.1 + (1 - scale) * 0.5; run(film, null);
      renderer.autoClear = clear; renderer.shadowMap.autoUpdate = shadows; renderer.info.autoReset = auto;
    },
    get scale() { return scale; },
  };
}
