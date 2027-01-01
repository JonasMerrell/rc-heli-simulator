// Water for the miniature landscape: lakes, brooks, rapids and falls, seen from a hand's width away.
//
// The surface is a mesh on the grid of the river map. Everything finer than the 2 cm of that grid comes from
// a few small tiles that are drawn once at the start: ripples, standing waves, foam and the net of light on the
// bed. Around the truck a small wave tank runs along. On 'high' the picture of the ground is copied just
// before the first piece of water is drawn, so the water can bend it, darken it by the way the light really
// went, and mirror it. Water never sees water, so nothing feeds back.
//
// Falls: walk along the lip from a to b, looking from above with x to the right and z towards you.
// The water leaves to your right: out = (-dz, dx). For a lip that runs along +x it falls towards +z.
import * as THREE from 'three';

const G = 9.81, POOL = 2.4, POOL_N = 512, STEP = 1 / 120, PUSH = 16, SKIP = 0.04;
const VERT = 'varying vec2 uv0; void main(){ uv0 = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

// ---- What the shaders share -------------------------------------------------------------------------
const READ = `
  uniform highp sampler2D wGrid, wRaw; uniform vec4 wBox, wPool; uniform float wBase, wTime;
  vec2 wAt(vec2 p){ return (p - wBox.xy) * wBox.zw; }
  // Waves of the open sea. The map holds where in its rise and fall the water is (r), worked out from how deep it is, so that
  // the crests turn towards the beach and run up it, and how much of the sea gets there (g).
  uniform highp sampler2D wTide; uniform float wSea;
  float wPhase(vec2 p, float r){ return wTime * 1.45 + r + .9 * sin(p.x * .9 + .11 * wTime) + .5 * sin(p.x * 2.3 - p.y * 1.1 + .17 * wTime); }
  float wSwell(vec2 p){ if (wSea <= 0.) return 0.; vec2 m = textureLod(wTide, wAt(p), 0.).rg; if (m.g <= 0.) return 0.; float s = .5 + .5 * sin(wPhase(p, m.r)), set = .75 + .25 * sin(wTime * .23 + p.x * .4); return wSea * m.g * set * (.0125 * s * s * (.35 + .65 * s) - .0035 + .0011 * sin(p.x * 13. + p.y * 7. - wTime * 3.1) + .0009 * sin(p.x * -6. + p.y * 15. - wTime * 3.7)); }
  float wIn(vec2 u){ vec2 e = smoothstep(vec2(0.), vec2(.07), u) * smoothstep(vec2(0.), vec2(.07), 1. - u); return e.x * e.y * wPool.w; }`;
// Waves that stand still in fast water, with their crests across the flow and as long as the speed asks for
// (a wave that runs upstream as fast as the water runs down: 2 pi v^2 / g). Four overlapping squares, each with
// one direction, so nothing gets sheared in the bends. The same squares carry the foam down in long streaks.
const STAND = `
  uniform sampler2D wRidge;
  float wHash(vec2 p){ uvec2 q = uvec2(ivec2(p)); uint h = q.x * 374761393u + q.y * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; return float((h ^ (h >> 16)) & 65535u) / 65535.; }
  const float SQ = .11;
  void wCell(vec2 p, vec2 o, out vec2 dir, out float v, out float part, out vec2 c){ vec2 q = p / SQ - .5, f = fract(q); c = floor(q) + o; vec4 g = textureLod(wGrid, wAt((c + .5) * SQ), 0.); v = length(g.zw); dir = v > 1e-4 ? g.zw / v : vec2(1., 0.); f = smoothstep(.1, .9, f); vec2 k = mix(1. - f, f, o); part = k.x * k.y; }
  float wSteep(float v){ return smoothstep(.24, .75, v) * .36; }
  float wLong(float v){ return clamp(.64 * v * v, .045, .2); }`;

const SURFACE_VERT = `
  attribute vec3 shade; attribute vec2 lean; attribute float cut; varying vec3 vBaked; varying vec3 vAt; varying vec2 vLean; varying float vCut;
  ${READ} ${STAND}
  float wLift(vec2 p){ float h = wSwell(p);
    #ifdef TANK
      // The mesh is coarser than the tank: only what it can follow lifts it, the slopes below show the rest.
      vec2 u = (p - wPool.xy) * wPool.z; float in1 = wIn(u); if (in1 > 0.) { float s = 0.; for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) s += textureLod(wRaw, u + vec2(i, j) * .0036, 0.).r * (3. - abs(float(i))) * (3. - abs(float(j))); h += s / 81. * in1; }
    #endif
    #ifdef FINE
      vec4 g = textureLod(wGrid, wAt(p), 0.); if (dot(g.zw, g.zw) > .05) for (int i = 0; i < 4; i++) { vec2 d, c; float v, k; wCell(p, vec2(i & 1, i >> 1), d, v, k, c); float L = wLong(v) * 4.; vec2 q = vec2(dot(p, d), dot(p, vec2(-d.y, d.x))) / L; q.x += .06 * sin(wTime * 1.7 + 6.28 * wHash(c)); h += textureLod(wRidge, q, 1.).b * L * wSteep(v) * k * smoothstep(.2, .6, L); }
      h *= smoothstep(0., .02, g.y);
    #endif
    return h; }`;

const SURFACE = `
  varying vec3 vAt; varying vec2 vLean; varying float vCut; ${READ} ${STAND}
  uniform sampler2D wTint, wMark, wRipple, wFoam, wWave, wSilt; uniform vec2 wPx; uniform highp sampler2D wColor, wDepth; uniform mat4 wProj, wUnproj; uniform vec3 wDeepTone, wMudTone;
  float wFoamy, wSoft, wBlur, wBusy = 0.; vec3 wT, wUnder, wUp, wScatter, wFoamTone; vec2 wLean2; float wFade;
  vec3 wWorld(vec2 u, float d){ vec4 q = wUnproj * vec4(vec3(u, d) * 2. - 1., 1.); return q.xyz / q.w; }
  // Metres from the camera, along its axis.
  float wFar(float d){ return wProj[3][2] / (d * 2. - 1. + wProj[2][2]); }
  // Two copies of a tile ride the flow in turns: one fades out and jumps back while the other is in full view.
  void wRide(sampler2D t, vec2 p, vec2 v, float scale, float turn, float off, out vec4 a, out vec4 b, out float k){
    float s = wTime / turn + off, f = fract(s), g = fract(s + .5); vec2 dx = dFdx(p) * scale, dy = dFdy(p) * scale;
    a = textureGrad(t, (p - v * (f - .5) * turn) * scale + floor(s) * vec2(.37, .61), dx, dy); b = textureGrad(t, (p - v * (g - .5) * turn) * scale + floor(s + .5) * vec2(.37, .61) + .5, dx, dy); k = abs(2. * f - 1.); }
  void wAdd(vec4 t, float a, inout vec2 s, inout float rest){ s += t.xy * a; rest += a * a * max(t.a - dot(t.xy, t.xy), 0.); }
  // Foam shows where there is more of it than the lace asks for: a little gives thin threads, a lot closes the holes.
  float wLace(float t, float much){ float w = .07 + fwidth(t) * .7; return smoothstep(t - w, t + w, much) * smoothstep(.0, .12, much); }
  #ifdef COPY
  // Follows a mirrored ray through this frame's picture of the ground.
  vec4 wMirror(vec3 p, vec3 r, out float at){ at = 0.;
    float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), s = .006 - .006 * p.z, was = 0., t = s * (.35 + .65 * n); vec4 P = wProj * vec4(p, 1.), R = wProj * vec4(r, 0.);
    for (int i = 0; i < 18; i++) { vec4 c = P + R * t; if (c.w <= 0.) break; vec2 u = c.xy / c.w * .5 + .5; if (u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1.) break;
      float gap = c.w - wFar(textureLod(wDepth, u, 0.).r);
      if (gap > 0. && gap < s * 1.2 + .03) { float a = was, b = t; for (int j = 0; j < 5; j++) { float m = .5 * (a + b); vec4 h = P + R * m; vec2 w = h.xy / h.w * .5 + .5; if (h.w > wFar(textureLod(wDepth, w, 0.).r)) b = m; else a = m; u = mix(u, w, .999); }
        vec2 e = smoothstep(vec2(0.), vec2(.1), u) * smoothstep(vec2(0.), vec2(.1), 1. - u); at = b; return vec4(min(textureLod(wColor, u, 0.).rgb, vec3(12.)), e.x * e.y); }
      was = t; s *= 1.31; t += s; }
    return vec4(0.); }
  // Is there something just as far along a ray right beside it?
  vec4 wBeside(vec3 p, vec3 r, float at, float edge){ vec3 q = p + r * at; vec4 c = wProj * vec4(q, 1.); vec2 u = c.xy / c.w * .5 + .5; float gap = -q.z - wFar(textureLod(wDepth, u, 0.).r); return abs(gap) < .025 + .08 * at ? vec4(min(textureLod(wColor, u, 0.).rgb, vec3(12.)), 1.) * edge : vec4(0.); }
  #endif`;

const SURFACE_MAIN = `
  if (vCut > 0.) discard;
  vec2 wp = vAt.xz, wg = wAt(wp); vec3 wV = cameraPosition - vAt; float wAway = length(wV); wV /= wAway;
  vec4 wq = texture2D(wGrid, wg), wt = texture2D(wTint, wg), wm = texture2D(wMark, wg); vec2 wf = wq.zw; float wSpeed = length(wf), wd = max(wq.y, 0.), wild = wm.g, wn = wm.r;
  vec2 ws = vec2(0.); float wRest = 0., wBrim = 0., wStreak = 0., wQuick = smoothstep(.25, .45, wSpeed);
  // Slow swell, ripples on their way, and small chop where the water is in a hurry.
  float wCalm = .35 + .65 * smoothstep(0., .02, wd);
  vec4 ta, tb; float tk;
  #ifdef FINE
    wAdd(texture2D(wRipple, wp * 2.1 + vec2(.021, .013) * wTime), (.022 + .05 * wild + .03 * wm.b) * wCalm, ws, wRest);
    wAdd(texture2D(wRipple, mat2(.8, .6, -.6, .8) * wp * 3.3 - vec2(.034, -.019) * wTime), (.02 + .05 * wild + .05 * wm.b) * wCalm, ws, wRest);
    wRide(wRipple, wp, wf, 5.7, .9, wn, ta, tb, tk); { float a = .012 + .11 * smoothstep(.03, .45, wSpeed) + .16 * wild + .10 * wm.b, k = inversesqrt(tk * tk + (1. - tk) * (1. - tk)); wAdd(ta, a * (1. - tk) * k * wCalm, ws, wRest); wAdd(tb, a * tk * k * wCalm, ws, wRest); }
    wRide(wRipple, wp.yx + 3.1, wf.yx * .9, 14.3, .5, wn * 1.7, ta, tb, tk); { float a = .004 + .07 * smoothstep(.08, .6, wSpeed) + .20 * wild + .10 * wm.b, k = inversesqrt(tk * tk + (1. - tk) * (1. - tk)); wAdd(ta.yxzw, a * (1. - tk) * k * wCalm, ws, wRest); wAdd(tb.yxzw, a * tk * k * wCalm, ws, wRest); }
  #else
    wRide(wRipple, wp, wf, 5., .9, 0., ta, tb, tk); { float a = .03 + .13 * smoothstep(.03, .45, wSpeed) + .22 * wild + .12 * wm.b; wAdd(ta, a * (1. - tk) * wCalm, ws, wRest); wAdd(tb, a * tk * wCalm, ws, wRest); }
  #endif
  float wMuch = wt.a;
  #ifndef PLAIN
  if (wQuick > 0.) { vec2 dx = dFdx(wp), dy = dFdy(wp), sum = vec2(0.); float high = 0., var = 0.;
    for (int i = 0; i < 4; i++) { vec2 d, c; float v, k; wCell(wp, vec2(i & 1, i >> 1), d, v, k, c); if (k < .002) continue; vec2 e = vec2(-d.y, d.x); float L = wLong(v) * 4., st = wSteep(v), r = wHash(c); mat2 R = mat2(d.x, e.x, d.y, e.y);
      vec2 q = R * wp / L; q.x += .06 * sin(wTime * 1.7 + 6.28 * r); vec4 t = textureGrad(wRidge, q, R * dx / L, R * dy / L); t.xy *= st; sum += k * (d * t.x + e * t.y); var += k * st * st * max(t.a - dot(t.xy, t.xy) / max(st * st, 1e-4), 0.); high += k * t.b * smoothstep(.3, .8, v);
      vec2 S = vec2(2.6, 6.2); q = R * wp * S - vec2(wTime * v * S.x, r); wStreak += k * textureGrad(wFoam, q, R * dx * S, R * dy * S).r; }
    ws += sum * smoothstep(0., .02, wd); wRest += var; wBrim = high; wMuch *= .75 + .9 * clamp(high * 14., -.5, 1.); wMuch += .8 * wQuick * smoothstep(.035, .09, high) * smoothstep(.4, .75, wSpeed + .4 * wild); }
  #endif
  #ifdef TANK
    vec2 wu = (wp - wPool.xy) * wPool.z; vec4 tank = texture2D(wWave, wu) * wIn(wu); tank.xy /= 1. + 1.3 * length(tank.xy);
    // A wave that a wheel makes is never as smooth as glass: small ripples ride on it and break up what it mirrors.
    float wRough = min(length(tank.xy), .6) + .3 * min(tank.a, 1.); if (wRough > .01) { wAdd(texture2D(wRipple, wp * 8.7 + vec2(.05, -.07) * wTime), .3 * wRough, ws, wRest); wAdd(texture2D(wRipple, wp.yx * 23.1 - vec2(.09, .06) * wTime).yxzw, .42 * wRough, ws, wRest); }
    ws += tank.xy; wMuch += tank.a; wRest += .02 * tank.a; wBusy = smoothstep(0., .3, wRough);
    float wCloud = texture2D(wSilt, wu).r * wIn(wu);
  #else
    float wCloud = 0.;
  #endif
  if (wSea > 0.) { vec2 m = texture2D(wTide, wg).rg; if (m.g > 0.) { const float e = .012; float h0 = wSwell(wp); ws += vec2(wSwell(wp + vec2(e, 0.)) - h0, wSwell(wp + vec2(0., e)) - h0) / e;
    // The crest breaks where it gets shallow and leaves a net of foam behind it.
    float since = fract(wPhase(wp, m.r) / 6.2831853 - .25), thin = smoothstep(.034, .004, wd) * m.g; wMuch += thin * (1.05 * smoothstep(.91, 1., since) + .62 * exp(-since * 3.8)); } }
  // How deep it is here: from the picture of the ground where there is one, else from the map.
  float wDeepHere = wd; vec2 wSuv = gl_FragCoord.xy * wPx; wSoft = 1.;
  #ifdef COPY
    vec3 wb0 = wWorld(wSuv, texture2D(wDepth, wSuv).r); wDeepHere = max(vAt.y - wb0.y, 0.); float wPixel = wAway * wPx.y * .6;
    wSoft = smoothstep(0., .0012 + wPixel * .8, wDeepHere);
  #else
    wSoft = smoothstep(-.0005, .004, wq.y + wSwell(wp));
  #endif
  // The skin of the water climbs a millimetre or two where it touches something.
  float wSkin = exp(-wDeepHere / .0011); if (wSkin > .02) { vec2 wShore = vec2(textureLod(wGrid, wg + vec2(wBox.z * .02, 0.), 0.).y - textureLod(wGrid, wg - vec2(wBox.z * .02, 0.), 0.).y, textureLod(wGrid, wg + vec2(0., wBox.w * .02), 0.).y - textureLod(wGrid, wg - vec2(0., wBox.w * .02), 0.).y); wShore /= length(wShore) + .002;
  ws -= wShore * wSkin * .45; }
  // Foam: carried by the flow, held up along the shore and around stones.
  float wEdge = exp(-pow(max(wDeepHere - .0015, 0.) / .0045, 1.5)) * smoothstep(.015, .25, wSpeed + .5 * wm.b); wMuch += wEdge * .36;
  vec4 wPatch = texture2D(wFoam, wp * 1.7 + vec2(.004, .007) * wTime); wMuch *= .5 + 1. * wPatch.b; wMuch = .92 * (1. - exp(-wMuch * 1.25));
  float wLook = 1.;
  #ifdef PLAIN
    wRide(wFoam, wp, wf, 7.6, .45, 0., ta, tb, tk); wMuch *= .8;
  #else
    wRide(wFoam, wp, wf, 7.6, 1.3, wn, ta, tb, tk);
  #endif
  { float fine = mix(ta.g, tb.g, tk), l = wLace(ta.r, wMuch) * (1. - tk) + wLace(tb.r, wMuch) * tk;
    #ifndef PLAIN
      l = mix(l, wLace(wStreak, wMuch), wQuick * .8);
    #endif
    wFoamy = clamp(l, 0., 1.) * wSoft; wLook = .62 + .42 * fine; }
  float wThick = wFoamy * mix(.42, .96, smoothstep(.15, .9, wMuch));
  wLean2 = vLean + ws; vec2 wdx = dFdx(ws), wdy = dFdy(ws); wRest += min(.18 * (dot(wdx, wdx) + dot(wdy, wdy)), .08);
  wUp = normalize(vec3(-wLean2.x, 1., -wLean2.y)); { float c = dot(wUp, wV); if (c < .03) wUp = normalize(wUp + wV * (.04 - c)); }
  // Light that goes in, and what is left of it when it comes back out.
  float wMurk = clamp(wm.r + wCloud * 1.6, 0., 1.); vec3 wSigma = mix(vec3(12.5, 6.6, 8.), vec3(12., 14.5, 25.), wMurk) + wCloud * vec3(48., 58., 76.); vec3 wBend = refract(-wV, normalize(vec3(-wLean2.x * .7, 1., -wLean2.y * .7)), .7502);
  #ifdef COPY
    // Looking along the water, the straight line of sight ends much farther out than the bent one, so how far the
    // bent one goes comes from the map: the depth right here, corrected by the depth where it would end.
    { float by = max(-wBend.y, .25), len = min(wDeepHere, wd + .003) / by; len = clamp(min(mix(len, max(textureLod(wGrid, wAt(vAt.xz + wBend.xz * len), 0.).y, 0.) / by, .6), wDeepHere / by), 0., .5);
      vec4 c = wProj * viewMatrix * vec4(vAt + wBend * len, 1.); vec2 u = c.xy / c.w * .5 + .5; u = mix(wSuv, u, smoothstep(vec2(0.), vec2(.03), u) * smoothstep(vec2(0.), vec2(.03), 1. - u));
      // Something that stands in front of the water, or out of it, is not what the bent ray sees.
      float d = texture2D(wDepth, u).r, path = len; vec3 b = wWorld(u, d); if (b.y > vAt.y || wFar(d) < vViewPosition.z - .001) u = wSuv; else path = min(len, length(b - vAt));
      wT = exp(-wSigma * path * (1. + .8 * by)); wUnder = texture2D(wColor, u).rgb; }
  #else
    wT = exp(-wSigma * wDeepHere * (1. / max(-wBend.y, .3) + .8)); wUnder = vec3(0.);
  #endif
  wScatter = mix(wDeepTone, wMudTone, wMurk); wFoamTone = vec3(.80, .81, .79) * wLook; wBlur = sqrt(sqrt(.00035 + min(wRest * 2., .25))); wFoamy = wThick;
  diffuseColor = vec4(1.);`;

const SURFACE_END = `
  float wNV = clamp(dot(wUp, wV), 0., 1.), wF = .02 + .98 * pow(1. - wNV, 5.) * (1. - .6 * wBlur);
  vec3 wAll = totalDiffuse, wShine = reflectedLight.directSpecular; wShine *= 1. / (1. + max(wShine.r, max(wShine.g, wShine.b)) / 9.); wShine *= 1. - .72 * wBusy;
  #ifdef PLAIN
    wShine = min(wShine, vec3(1.5)); wFoamTone *= .7;
  #endif
  // In a cave there is little to mirror.
  float wOpen = clamp(dot(vBaked * vBaked, vec3(.3, .6, .1)) * bakedPeak * .7 + .04, .08, 1.); vec3 wSky = radiance * wOpen;
  #ifdef COPY
    // One ray, and four looks right beside where it ended, so that the edges of what is mirrored don't crawl.
    // Seen from above there is next to nothing to mirror.
    if (wF > .03) { vec2 o1 = dFdx(wLean2), o2 = dFdy(wLean2); mat3 M = mat3(viewMatrix); vec3 r = reflect(-wV, wUp); r.y = max(abs(r.y), .02); float at; vec4 m = wMirror(-vViewPosition, normalize(M * r), at);
      if (at > 0.) { float e = m.a; m = vec4(m.rgb, 1.) * e * .2; for (int i = 0; i < 4; i++) { vec2 o = (i < 2 ? o1 : o2) * (float(i & 1) - .5) * 1.5; r = reflect(-wV, normalize(wUp - vec3(o.x, 0., o.y))); r.y = max(abs(r.y), .02); m += .2 * wBeside(-vViewPosition, normalize(M * r), at, e); } } wSky = wSky * (1. - m.a) + m.rgb; wSky = mix(radiance * wOpen, wSky, smoothstep(.03, .04, wF)); }
  #endif
  vec3 wOver = wSky * wF + wShine + wAll * (1. - wF) * wScatter * (1. - wT); wOver += (wSky * .12 + wAll * .05) * wSkin * wSoft * smoothstep(0., .0012, wDeepHere);
  #ifdef COPY
    vec3 wOut = mix(wUnder * wT * (1. - wF) + wOver, wAll * wFoamTone + wShine * .15, wFoamy); gl_FragColor = vec4(mix(texture2D(wColor, wSuv).rgb, wOut, wSoft), 1.);
  #else
    float wA = 1. - dot(wT, vec3(.3, .5, .2)) * (1. - wF); gl_FragColor = vec4(mix(wOver, wAll * wFoamTone, wFoamy), mix(wA, 1., wFoamy)) * wSoft;
  #endif`;

// Shadows on water fall on something that moves and shines: a few looks at the map do.
const QUICK = '\n#define getShadow(a, b, c, d, e, f) getShadow(a, b, c, d, 3.5, f)\n';
// All of the light on a drop or a sheet of water, whichever side it comes from.
const THROUGH = `
  void RE_Direct_Through(const in IncidentLight l, const in vec3 p, const in vec3 n, const in vec3 v, const in vec3 cn, const in PhysicalMaterial m, inout ReflectedLight o){ float c = dot(n, l.direction); o.directDiffuse += l.color * (.38 + .3 * abs(c)) * RECIPROCAL_PI; o.directSpecular += max(c, 0.) * l.color * BRDF_GGX(l.direction, v, n, m); }
  #undef RE_Direct
  #define RE_Direct RE_Direct_Through
`;

// ---- Light on the ground ---------------------------------------------------------------------------------
const GROUND = `
  ${READ} uniform sampler2D wCaustic;
  float wDrowned = 0.; // set by the function: 1 where the ground is under water and so has no shine of its own
  /** rgb: the net of light on the bed, to multiply onto direct light. a: how wet the ground is. */
  vec4 underwater(vec3 p){
    vec2 dx = dFdx(p.xz) * 4.3, dy = dFdy(p.xz) * 4.3, g = wAt(p.xz); if (g.x < 0. || g.y < 0. || g.x > 1. || g.y > 1.) return vec4(1., 1., 1., 0.);
    vec4 l = textureLod(wGrid, g, 0.); float near = smoothstep(-.24, -.07, l.y), h = l.x + wBase - p.y; if (near <= 0. || h < -.06 || h > max(l.y, 0.) + .075) return vec4(1., 1., 1., 0.);
    vec2 u = (p.xz - wPool.xy) * wPool.z; float in1 = wIn(u), wet = 0., ring = 0.; if (in1 > 0.) { vec4 r = textureLod(wRaw, u, 0.); wet = r.a * in1; h += r.r * in1; float e = 1.5 / ${POOL_N}.; ring = (textureLod(wRaw, u + vec2(e, 0.), 0.).r + textureLod(wRaw, u - vec2(e, 0.), 0.).r + textureLod(wRaw, u + vec2(0., e), 0.).r + textureLod(wRaw, u - vec2(0., e), 0.).r - 4. * r.r) * in1; }
    float tide = wSwell(p.xz); h += tide;
    h += .0009 * sin(wTime * 2.1 + p.x * 31. + p.z * 17.) + .0006 * sin(wTime * 3.3 - p.x * 47. + p.z * 53.);
    // Beyond the map of the water only what is about as high as the water is wet, not the foot of a bank.
    float a = near * smoothstep(-.026, -.001, h) * mix(smoothstep(.07, .03, h), 1., smoothstep(-.09, -.062, l.y)); a = max(a, wet * near * smoothstep(-.05, -.03, h));
    // Sand that a wave has washed over stays dark until the next one.
    if (wSea > 0.) { float reach = wSea * textureLod(wTide, g, 0.).g; a = max(a, reach * near * smoothstep(-.014, -.004, h - tide)); }
    if (h <= 0.) return vec4(1., 1., 1., a); wDrowned = near * smoothstep(0., .002, h);
    vec2 q = p.xz * 4.3, f = l.zw * wTime * 1.2; float v = length(l.zw), blur = 1.2 * exp(-h * 45.);
    float c1 = textureGrad(wCaustic, q + vec2(.031, .017) * wTime, dx * (1. + blur), dy * (1. + blur)).r, c2 = textureGrad(wCaustic, vec2(-q.y, q.x) * .83 + vec2(-.023, .029) * wTime + .4, dx * (1. + blur), dy * (1. + blur)).r;
    float c = min(c1, c2) * 1.55 + .12, much = smoothstep(.0, .025, h) * (1. - .5 * smoothstep(.1, .25, h)) * (1. - .45 * smoothstep(.2, .6, v)); c = mix(1., c, much); c = max(c - ring * 420. * min(h, .04) * 10., .25);
    return vec4(mix(vec3(1.), pow(vec3(max(c, .02)), vec3(1.04, 1., .95)), near), a); }`;

export function buildWater({ renderer, scene, shared = {}, baked, time, layer, grid, falls = [], NOISE, tide }) {
  const group = new THREE.Group(), { w, h, cell } = grid, n = w * h, gl = renderer.getContext(), trash = [];
  group.name = 'water';
  const keep = (x) => { trash.push(x); return x; };
  let level = 'high', copyWorks = true;

  // ---- The map, once more, with what can be worked out ahead ----------------------------------------------
  const wet = new Uint8Array(n), list = []; let low = Infinity, high = -Infinity;
  for (let i = 0; i < n; i++) if (Number.isFinite(grid.level[i])) { wet[i] = 1; list.push(i); low = Math.min(low, grid.level[i]); high = Math.max(high, grid.level[i]); }
  const base = list.length ? (low + high) / 2 : 0, L = Float32Array.from(grid.level, (v) => (Number.isFinite(v) ? v : base)), D = new Float32Array(n).fill(-0.5), F = grid.flow;
  for (const i of list) D[i] = Math.max(L[i] - grid.bed[i], -0.06);
  // The level goes on a little way beyond the edge, so that the ground there knows how high the water is.
  { let front = list, done = wet.slice(); for (let ring = 1; ring <= 8; ring++) { const next = []; for (const i of front) { const x = i % w; for (const [j, ok] of [[i - 1, x > 0], [i + 1, x < w - 1], [i - w, i >= w], [i + w, i < n - w]]) if (ok && !done[j]) { done[j] = 1; next.push(j); } }
    const put = next.map((j) => { let s = 0, k = 0, e = 0; const x = j % w; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const q = j + b * w + a; if (x + a < 0 || x + a >= w || q < 0 || q >= n || done[q] !== 2 && !wet[q]) continue; s += L[q]; e += D[q]; k++; } return k ? [s / k, Math.min(e / k, -0.05) - 0.03] : [base, -0.5]; });
    next.forEach((j, k) => { [L[j], D[j]] = put[k]; }); for (const j of next) done[j] = 2; front = next; } }

  const lips = falls.map((f) => { const dx = f.b[0] - f.a[0], dz = f.b[1] - f.a[1], long = Math.hypot(dx, dz) || 1e-3, amount = f.amount ?? 1, drop = Math.max(f.top - f.bottom, 0.01), v0 = 0.24 + 0.2 * clamp(amount, 0, 1.5), T = Math.sqrt(2 * drop / G); return { ...f, amount, long, drop, v0, T, dx: dx / long, dz: dz / long, ox: -dz / long, oz: dx / long }; });
  /** How far a spot is beyond the lip, and whether it is near it at all. */
  const past = (x, z) => { let best = null; for (const f of lips) { const u = (x - f.a[0]) * f.dx + (z - f.a[1]) * f.dz, v = (x - f.a[0]) * f.ox + (z - f.a[1]) * f.oz; if (u > -0.06 && u < f.long + 0.06 && Math.abs(v) < 0.09 && (!best || Math.abs(v) < Math.abs(best.v))) best = { v, f }; } return best; };

  const lean = new Float32Array(n * 2), wild = new Float32Array(n), foot = new Float32Array(n), foam = new Float32Array(n), murk = new Float32Array(n);
  const step = (i, j) => { const d = L[j] - L[i]; return wet[j] && Math.abs(d) < SKIP ? d : null; };
  for (const i of list) { const x = i % w, y = (i / w) | 0; for (const [k, a, b] of [[0, x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1], [1, y > 0 ? i - w : -1, y < h - 1 ? i + w : -1]]) { const p = a < 0 ? null : step(i, a), q = b < 0 ? null : step(i, b); lean[i * 2 + k] = p !== null && q !== null ? (q - p) / 2 / cell : p !== null ? -p / cell : q !== null ? q / cell : 0; } }
  for (const f of lips) { const land = f.v0 * f.T, r = 0.026 + 0.018 * Math.min(f.amount, 1.5), R = 0.3; const x0 = Math.min(f.a[0], f.b[0]) - R, x1 = Math.max(f.a[0], f.b[0]) + R, z0 = Math.min(f.a[1], f.b[1]) - R, z1 = Math.max(f.a[1], f.b[1]) + R;
    for (let y = Math.max(0, Math.floor((z0 - grid.z) / cell)); y <= Math.min(h - 1, (z1 - grid.z) / cell); y++) for (let x = Math.max(0, Math.floor((x0 - grid.x) / cell)); x <= Math.min(w - 1, (x1 - grid.x) / cell); x++) { const i = y * w + x; if (!wet[i] || Math.abs(L[i] - f.bottom) > 0.05) continue; const px = grid.x + x * cell - f.a[0], pz = grid.z + y * cell - f.a[1], u = px * f.dx + pz * f.dz, v = px * f.ox + pz * f.oz - land, side = Math.max(0, -u, u - f.long), d2 = side * side + v * v; foot[i] = Math.max(foot[i], Math.exp(-d2 / (r * r) / 2)); wild[i] = Math.max(wild[i], 0.8 * Math.exp(-d2 / (r * r) / 1.2)); } }
  const source = new Float32Array(n);
  for (const i of list) {
    const v = Math.hypot(F[i * 2], F[i * 2 + 1]), grade = Math.hypot(lean[i * 2], lean[i * 2 + 1]), d = D[i]; wild[i] = clamp(Math.max(wild[i], 0.55 * smooth(0.35, 0.9, v) + 0.7 * smooth(0.07, 0.32, grade)));
    const stony = v > 0.12 && d < 0.012 && d > -0.012 ? smooth(0.12, 0.45, v) * 0.8 : 0; source[i] = 2.2 * smooth(0.55, 0.95, v) + 3.2 * smooth(0.1, 0.32, grade) * smooth(0.1, 0.4, v) + stony + 3.6 * foot[i];
    const nearFall = past(grid.x + (i % w) * cell, grid.z + ((i / w) | 0) * cell); if (nearFall && Math.abs(nearFall.v) < 0.05 && L[i] > (nearFall.f.top + nearFall.f.bottom) / 2) { source[i] *= 0.2; wild[i] *= 0.5; }
    murk[i] = grid.mud ? grid.mud[i] / 255 : 0.16 + 0.42 * (1 - smooth(0.02, 0.16, v)) * (1 - smooth(0.03, 0.09, d));
  }
  // Foam drifts downstream while it dies away; run that until it no longer changes.
  { const dt = 0.05, fade = Math.exp(-dt / 0.9); let was = new Float32Array(n), now = new Float32Array(n);
    for (let k = 0; k < 64; k++) { for (const i of list) { const x = i % w - F[i * 2] * dt / cell, y = ((i / w) | 0) - F[i * 2 + 1] * dt / cell, a = clamp(Math.floor(x), 0, w - 2), b = clamp(Math.floor(y), 0, h - 2), u = clamp(x - a), v = clamp(y - b), q = b * w + a; now[i] = (was[q] * (1 - u) * (1 - v) + was[q + 1] * u * (1 - v) + was[q + w] * (1 - u) * v + was[q + w + 1] * u * v) * fade + source[i] * dt; } [was, now] = [now, was]; }
    for (const i of list) foam[i] = 1 - Math.exp(-was[i] * 0.85); }
  const soften = (A, times) => { for (let k = 0; k < times; k++) { const B = A.slice(); for (const i of list) { let s = 0, m = 0; const x = i % w; for (const [j, ok] of [[i, true], [i - 1, x > 0], [i + 1, x < w - 1], [i - w, i >= w], [i + w, i < n - w]]) if (ok && wet[j] && Math.abs(L[j] - L[i]) < SKIP) { s += B[j]; m++; } A[i] = s / m; } } };
  soften(foam, 2); soften(wild, 3); soften(murk, 12);

  const data = (d, type) => { const t = keep(new THREE.DataTexture(d, w, h, THREE.RGBAFormat, type)); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
  const half = new Uint16Array(n * 4), tint = new Uint8Array(n * 4), mark = new Uint8Array(n * 4), H = THREE.DataUtils.toHalfFloat;
  for (let i = 0; i < n; i++) { half.set([H(L[i] - base), H(D[i]), H(wet[i] ? F[i * 2] : 0), H(wet[i] ? F[i * 2 + 1] : 0)], i * 4); tint.set([grid.light[i * 3], grid.light[i * 3 + 1], grid.light[i * 3 + 2], foam[i] * 255], i * 4); mark.set([murk[i] * 255, wild[i] * 255, foot[i] * 255, 255], i * 4); }

  // ---- Small tiles, drawn once -----------------------------------------------------------------------------
  const quad = new THREE.Mesh(keep(new THREE.BufferGeometry())), cam = new THREE.OrthographicCamera(); quad.geometry.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); quad.geometry.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); quad.frustumCulled = false;
  const pass = (fragmentShader, uniforms = {}, more = {}) => keep(new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...more }));
  function run(mesh, to, clear = false) { const t = renderer.getRenderTarget(), a = renderer.autoClear, s = renderer.shadowMap.autoUpdate; renderer.autoClear = false; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(to); if (clear) renderer.clear(); renderer.render(mesh, cam); renderer.setRenderTarget(t); renderer.autoClear = a; renderer.shadowMap.autoUpdate = s; }
  const draw = (m, to, clear) => { quad.material = m; run(quad, to, clear); };
  const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const tile = (size, o = {}) => keep(new THREE.WebGLRenderTarget(size, size, { type: THREE.HalfFloatType, depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, magFilter: THREE.LinearFilter, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true, anisotropy: aniso, ...o }));
  let seed = 7; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  /** Waves that fit the tile: red and green the slope, blue the height, alpha the slope squared, for what gets lost with distance. */
  function waves(size, from, to, tilt, spread, crest) {
    const W = []; let s = 0; while (W.length < 56) { const k = from * (to / from) ** rnd(), a = (tilt ? (rnd() + rnd() + rnd() - 1.5) * spread : rnd() * 6.2832), x = Math.round(k * Math.cos(a)), y = Math.round(k * Math.sin(a)); if (!x && !y) continue; const r = Math.hypot(x, y), e = (r / from) ** -0.35; W.push(new THREE.Vector4(x, y, rnd() * 6.2832, e)); s += e * e / 2; }
    for (const v of W) v.w /= Math.sqrt(s) * 6.2832 * Math.hypot(v.x, v.y);
    const t = tile(size, { anisotropy: Math.min(3, aniso) }); draw(pass(`varying vec2 uv0; uniform vec4 W[56]; void main(){ vec3 o = vec3(0.); for (int i = 0; i < 56; i++) { float a = 6.2831853 * dot(W[i].xy, uv0) + W[i].z; o += W[i].w * vec3(-6.2831853 * W[i].xy * sin(a), cos(a)); } ${crest ? 'float s = 1. + 9. * o.z; o.xy *= clamp(s, .35, 2.2);' : ''} gl_FragColor = vec4(o, dot(o.xy, o.xy)); }`, { W: { value: W } }), t); return t;
  }
  const ripple = waves(512, 3, 22, false, 0, false), ridge = waves(256, 3, 9, true, 0.9, true), lens = waves(256, 2, 7, false, 0, false);
  const lace = tile(512, { type: THREE.UnsignedByteType, anisotropy: Math.min(4, aniso) }); draw(pass(`varying vec2 uv0; ${NOISE}
    float hw(vec2 p, float n){ return h1(mod(p, n) + n * 7.); } float tn(vec2 p, float n){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hw(i, n), hw(i + vec2(1., 0.), n), f.x), mix(hw(i + vec2(0., 1.), n), hw(i + 1., n), f.x), f.y); }
    // Distance to the walls between bubbles.
    float wall(vec2 p, float n){ vec2 c = floor(p), f = fract(p); float a = 9., b = 9.; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 o = vec2(i, j), q = c + o; vec2 r = o + .1 + .8 * vec2(hw(q, n), hw(q + 31., n)) - f; float d = length(r); if (d < a) { b = a; a = d; } else b = min(b, d); } return b - a; }
    void main(){ vec2 p = uv0, m = vec2(tn(p * 9., 9.), tn(p * 9. + 4.5, 9.)) - .5, k = vec2(tn(p * 27., 27.), tn(p * 27. + 13.5, 27.)) - .5; p += m * .055 + k * .014;
      float a = wall(p * 6., 6.), b = wall(p * 14., 14.), c = wall(p * 33., 33.), s = tn(uv0 * 5., 5.) * .5 + tn(uv0 * 11., 11.) * .3 + tn(uv0 * 23., 23.) * .2;
      float t = a * .62 + b * .52 + c * .36 + (s - .5) * .75; float web = min(min(a * 1.15, .16 + b * .95 + .35 * a), .34 + c * .9 + .45 * a) * .95 + (s - .5) * .55 + .04; t = mix(t * .78 + .02, web, .55); gl_FragColor = vec4(clamp(t, 0., 1.), 1. - clamp(c * 1.3, 0., 1.), clamp((s - .5) * 1.7 + .5, 0., 1.), 1.); }`), lace);
  // The net of light on the bed: rays through a wavy surface, gathered where they land.
  const net = tile(512); { const m = 700, P = new Float32Array(m * m * 3); for (let i = 0; i < m * m; i++) { P[i * 3] = (i % m + 0.5) / m; P[i * 3 + 1] = (Math.floor(i / m) + 0.5) / m; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3));
    const mat = new THREE.ShaderMaterial({ uniforms: { lens: { value: lens.texture } }, depthTest: false, depthWrite: false, toneMapped: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: 'uniform sampler2D lens; void main(){ vec2 p = position.xy - textureLod(lens, position.xy, 0.).xy * .038; gl_Position = vec4(fract(p) * 2. - 1., 0., 1.); gl_PointSize = 3.; }', fragmentShader: `void main(){ gl_FragColor = vec4(${(512 * 512 / (m * m) / 9).toFixed(5)}); }` });
    const dots = new THREE.Points(g, mat), c = new THREE.Color(), a = renderer.getClearAlpha(); dots.frustumCulled = false; renderer.getClearColor(c); renderer.setClearColor(0, 0); run(dots, net, true); renderer.setClearColor(c, a); g.dispose(); mat.dispose(); }

  // ---- The wave tank around the truck ------------------------------------------------------------------------
  const tank = (o = {}) => keep(new THREE.WebGLRenderTarget(POOL_N, POOL_N, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o })); let tankA = tank(), tankB = tank(); const slopes = tank();
  const U = {
    wGrid: { value: data(half, THREE.HalfFloatType) }, wTint: { value: data(tint, THREE.UnsignedByteType) }, wMark: { value: data(mark, THREE.UnsignedByteType) }, wBox: { value: new THREE.Vector4(grid.x - cell / 2, grid.z - cell / 2, 1 / (w * cell), 1 / (h * cell)) }, wBase: { value: base }, wTime: time,
    wPool: { value: new THREE.Vector4(-POOL / 2, -POOL / 2, 1 / POOL, 0) }, wRaw: { value: tankA.texture }, wWave: { value: slopes.texture }, wRipple: { value: ripple.texture }, wRidge: { value: ridge.texture }, wFoam: { value: lace.texture }, wCaustic: { value: net.texture },
    wColor: { value: null }, wDepth: { value: null }, wPx: { value: new THREE.Vector2(1, 1) }, wProj: { value: new THREE.Matrix4() }, wUnproj: { value: new THREE.Matrix4() }, wDeepTone: { value: new THREE.Color(0.012, 0.031, 0.024) }, wMudTone: { value: new THREE.Color(0.095, 0.076, 0.044) },
  };
  // How far each spot is into a wave, and how much of the sea reaches it.
  { const sea = tide?.sea ?? 0, T = new Uint16Array((sea ? n : 1) * 4); U.wSea = { value: sea }; if (sea) {
      const far = Uint8Array.from(wet), R = Float32Array.from(D, (v, i) => (wet[i] ? clamp(v, -0.05, 0.4) : -0.05)); let line = [], deepest = -1; for (const i of list) { const x = i % w, y = (i / w) | 0; if ((x < 3 || y < 3 || x > w - 4 || y > h - 4) && D[i] > 0.04 && (deepest < 0 || D[i] > D[deepest])) deepest = i; }
      if (deepest >= 0) { const at = L[deepest], reach = new Uint8Array(n); line.push(deepest); reach[deepest] = 1; while (line.length) { const i = line.pop(), x = i % w; for (const [j, ok] of [[i - 1, x > 0], [i + 1, x < w - 1], [i - w, i >= w], [i + w, i < n - w]]) if (ok && !reach[j] && wet[j] && Math.abs(L[j] - at) < 0.004 && D[j] > -0.03) { reach[j] = 1; line.push(j); } }
        const M = Float32Array.from(reach), smear = (A, r) => { for (const [s, len, count] of [[1, w, h], [w, h, w]]) for (let c = 0; c < count; c++) { const o = s === 1 ? c * w : c, B = new Float32Array(len); let sum = 0; for (let k = -r; k <= r; k++) sum += A[o + clamp(k, 0, len - 1) * s]; for (let k = 0; k < len; k++) { B[k] = sum / (2 * r + 1); sum += A[o + Math.min(len - 1, k + r + 1) * s] - A[o + Math.max(0, k - r) * s]; } for (let k = 0; k < len; k++) A[o + k * s] = B[k]; } };
        for (let k = 0; k < 3; k++) smear(R, 5); smear(M, 2); for (let i = 0; i < n; i++) { const x = i % w, y = (i / w) | 0, rim = smooth(0, 22, Math.min(x, y, w - 1 - x, h - 1 - y)); T[i * 4] = H(42 * Math.sqrt(Math.max(R[i] + 0.05, 0))); T[i * 4 + 1] = H(Math.max(M[i], reach[i]) * rim); } } }
    const t = keep(new THREE.DataTexture(T, sea ? w : 1, sea ? h : 1, THREE.RGBAFormat, THREE.HalfFloatType)); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.wTide = { value: t }; }
  // Silt that the wheels stir up. It drifts with the water and settles slowly.
  const SILT = 256, cloud = (o = {}) => keep(new THREE.WebGLRenderTarget(SILT, SILT, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o })); let siltA = cloud(), siltB = cloud(); U.wSilt = { value: siltA.texture }; const stir = Array.from({ length: 4 }, () => new THREE.Vector4());
  const push = Array.from({ length: PUSH }, () => new THREE.Vector4()), from = Array.from({ length: PUSH }, () => new THREE.Vector4());
  const swing = pass(`varying vec2 uv0; uniform sampler2D src; uniform vec2 shift; uniform vec4 push[${PUSH}], from[${PUSH}]; ${READ}
    void main(){ const float e = 1. / ${POOL_N}., dx = ${(POOL / POOL_N).toFixed(7)}, dt = ${STEP.toFixed(7)}; vec2 p = wPool.xy + uv0 * ${POOL.toFixed(1)}, g = wAt(p), s = uv0 + shift; vec4 m = textureLod(wGrid, g, 0.); float d = m.y, sea = step(0., g.x) * step(0., g.y) * step(g.x, 1.) * step(g.y, 1.) * step(-.4, d);
      vec2 a = s - m.zw * smoothstep(.02, .06, length(m.zw)) * dt / ${POOL.toFixed(1)}; vec4 c = textureLod(src, a, 0.); float wet = textureLod(src, s, 0.).a; if (s.x < 0. || s.y < 0. || s.x > 1. || s.y > 1.) { c = vec4(0.); wet = 0.; }
      vec2 n = (textureLod(src, a + vec2(e, 0.), 0.).rg + textureLod(src, a - vec2(e, 0.), 0.).rg + textureLod(src, a + vec2(0., e), 0.).rg + textureLod(src, a - vec2(0., e), 0.).rg) * 4. + textureLod(src, a + e, 0.).rg + textureLod(src, a - e, 0.).rg + textureLod(src, a + vec2(e, -e), 0.).rg + textureLod(src, a + vec2(-e, e), 0.).rg; vec2 lap = (n - 20. * c.rg) / 6. / (dx * dx);
      vec2 r = min(uv0, 1. - uv0); float rim = 1. - smoothstep(0., .08, min(r.x, r.y)), shoal = 1. - smoothstep(0., .008, d);
      float v = c.g + (min(9.81 * max(d, 0.), .1) * lap.x + 3e-5 * lap.y) * dt; v *= exp(-dt * (.55 + 26. * shoal + 18. * rim)); float h = (c.r + v * dt) * exp(-dt * (.2 + 22. * shoal)), foam = c.b * exp(-dt * .9);
      for (int i = 0; i < ${PUSH}; i++) { if (push[i].w == 0.) continue; vec2 q = p - push[i].xy, o = p - from[i].xy; float R = push[i].z * push[i].z, k = exp(-dot(q, q) / R); h += push[i].w * (k - from[i].z * exp(-dot(o, o) / R)); foam += from[i].w * exp(-dot(q, q) / R * .8) * step(0., d); }
      if (sea < .5) { h = v = 0.; } h = clamp(h, -.02, .02); foam = min(foam, 1.2) * step(-.03, d); wet = max(wet * exp(-dt / 9.), smoothstep(-.001, .001, d + h) * step(-.05, d)); gl_FragColor = vec4(h, clamp(v, -3., 3.), foam, wet); }`, { src: { value: null }, shift: { value: new THREE.Vector2() }, push: { value: push }, from: { value: from }, wGrid: U.wGrid, wRaw: { value: null }, wBox: U.wBox, wPool: { value: new THREE.Vector4() }, wBase: U.wBase, wTime: time, wTide: U.wTide, wSea: U.wSea });
  const drift = pass(`varying vec2 uv0; uniform sampler2D src; uniform vec2 shift; uniform vec4 stir[4]; uniform float dt; ${READ} float at(vec2 u){ return u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1. ? 0. : textureLod(src, u, 0.).r; }
    void main(){ const float e = .7 / ${SILT}.; vec2 p = wPool.xy + uv0 * ${POOL.toFixed(1)}; vec4 m = textureLod(wGrid, wAt(p), 0.); vec2 a = uv0 + shift - m.zw * dt / ${POOL.toFixed(1)}; float s = at(a), n = (at(a + vec2(e, e)) + at(a + vec2(-e, e)) + at(a + vec2(e, -e)) + at(a - e)) * .25; s = mix(s, n, min(dt * 5., .5)) * exp(-dt / 9.);
      for (int i = 0; i < 4; i++) { vec2 q = p - stir[i].xy; s += stir[i].w * exp(-dot(q, q) / (stir[i].z * stir[i].z)); } gl_FragColor = vec4(min(s, 1.) * step(-.01, m.y), 0., 0., 1.); }`, { src: { value: null }, shift: { value: new THREE.Vector2() }, stir: { value: stir }, dt: { value: 0 }, wGrid: U.wGrid, wBox: U.wBox, wPool: { value: new THREE.Vector4() }, wBase: U.wBase, wTime: time, wTide: U.wTide, wSea: U.wSea });
  const slope = pass(`varying vec2 uv0; uniform sampler2D src; vec4 at(float x, float y){ return textureLod(src, uv0 + vec2(x, y) / ${POOL_N}., 0.); }
    void main(){ vec4 a = at(-1., -1.), b = at(0., -1.), c = at(1., -1.), d = at(-1., 0.), e = at(1., 0.), f = at(-1., 1.), g = at(0., 1.), h = at(1., 1.), o = at(0., 0.); const float k = ${(1 / (8 * POOL / POOL_N)).toFixed(5)};
      gl_FragColor = vec4((c.r + 2. * e.r + h.r - a.r - 2. * d.r - f.r) * k, (f.r + 2. * g.r + h.r - a.r - 2. * b.r - c.r) * k, o.r, o.b); }`, { src: { value: null } });
  { const c = new THREE.Color(), a = renderer.getClearAlpha(), t = renderer.getRenderTarget(); renderer.getClearColor(c); renderer.setClearColor(0, 0); for (const q of [tankA, tankB, slopes, siltA, siltB]) { renderer.setRenderTarget(q); renderer.clear(); } renderer.setRenderTarget(t); renderer.setClearColor(c, a); }

  // ---- The surface -------------------------------------------------------------------------------------------
  const DEFINES = { high: { FINE: 1, TANK: 1, COPY: 1 }, medium: { TANK: 1 }, low: { PLAIN: 1 } };
  const water = keep(new THREE.MeshStandardMaterial({ roughness: 0.1, transparent: true, premultipliedAlpha: true }));
  water.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, U, baked);
    s.vertexShader = s.vertexShader.replace('void main() {', `${SURFACE_VERT}\nvoid main() { vBaked = shade; vLean = lean; vCut = cut;`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(0., 1., 0.);').replace('#include <begin_vertex>', 'vec3 transformed = position; transformed.y += wLift(position.xz); vAt = transformed;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', `${QUICK}${SURFACE}\nvoid main() {`).replace('#include <map_fragment>', SURFACE_MAIN)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = wBlur;').replace('#include <normal_fragment_maps>', 'normal = normalize(mat3(viewMatrix) * wUp);')
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.roughness = max(wBlur, .06); material.specularColor = material.specularColorBlended = vec3(.02);')
      .replace('#include <opaque_fragment>', SURFACE_END).replace('#include <premultiplied_alpha_fragment>', '').replace('#include <lights_fragment_end>', 'RE_IndirectDiffuse(irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);');
  };
  water.customProgramCacheKey = () => `water ${level} ${copyWorks}`;

  // The picture of the ground under the water, taken when the first piece of water of a frame is about to be drawn.
  // The scene is still being drawn at that point, so this goes around three.js: resolve the samples into a copy.
  let copy = null, copiedAt = -1; const size = new THREE.Vector2(), view = new THREE.Matrix4();
  function grab(r, _, camera) {
    if (level !== 'high' || !copyWorks || copiedAt === r.info.render.frame) return; copiedAt = r.info.render.frame;
    const t = r.getRenderTarget(); if (!t) return; const p = r.properties.get(t), src = p.__webglMultisampledFramebuffer ?? p.__webglFramebuffer; if (!src) return;
    if (!copy || copy.width !== t.width || copy.height !== t.height) { if (copy) { copy.depthTexture.dispose(); copy.dispose(); } copy = new THREE.WebGLRenderTarget(t.width, t.height, { type: t.texture.type, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthTexture: new THREE.DepthTexture(t.width, t.height, t.depthTexture?.type ?? THREE.UnsignedIntType) }); r.initRenderTarget(copy); }
    const to = r.properties.get(copy).__webglFramebuffer; r.state.bindFramebuffer(gl.FRAMEBUFFER, src); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, src); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, to);
    gl.blitFramebuffer(0, 0, t.width, t.height, 0, 0, t.width, t.height, gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT, gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER, src);
    U.wColor.value = copy.texture; U.wDepth.value = copy.depthTexture; U.wPx.value.set(1 / t.width, 1 / t.height); U.wProj.value.copy(camera.projectionMatrix); U.wUnproj.value.copy(camera.matrixWorld).multiply(camera.projectionMatrixInverse);
  }

  const place = (o, order) => { o.renderOrder = order; o.receiveShadow = true; o.castShadow = false; o.matrixAutoUpdate = false; if (layer !== undefined) o.layers.enable(layer); o.onBeforeRender = grab; group.add(o); return o; };
  const CH = 64; for (let cy = 0; cy < h - 1; cy += CH) for (let cx = 0; cx < w - 1; cx += CH) {
    const P = [], S = [], C = [], K = [], I = [], seen = new Map();
    const corner = (i, y, cut, own) => { if (!own && seen.has(i)) return seen.get(i); const k = K.length; P.push(grid.x + (i % w) * cell, y, grid.z + ((i / w) | 0) * cell); S.push(lean[i * 2], lean[i * 2 + 1]); C.push(grid.light[i * 3], grid.light[i * 3 + 1], grid.light[i * 3 + 2]); K.push(cut); if (!own) seen.set(i, k); return k; };
    const four = (v) => I.push(v[0], v[2], v[1], v[1], v[2], v[3]);
    for (let y = cy; y < Math.min(h - 1, cy + CH); y++) for (let x = cx; x < Math.min(w - 1, cx + CH); x++) {
      const i = y * w + x, q = [i, i + 1, i + w, i + w + 1]; if (!q.every((j) => wet[j]) || q.every((j) => D[j] < -0.03)) continue;
      const l = q.map((j) => L[j]), top = Math.max(...l), bottom = Math.min(...l);
      if (top - bottom < SKIP) { four(q.map((j) => corner(j, L[j], -1))); continue; }
      // Over the lip: the upper water goes on level and is cut off along the lip, the lower water goes on under it.
      const at = past(grid.x + (x + 0.5) * cell, grid.z + (y + 0.5) * cell), mid = (top + bottom) / 2; if (!at) { if (top - bottom < 0.12) four(q.map((j) => corner(j, L[j], -1))); continue; }
      four(q.map((j) => { const f = at.f; return corner(j, L[j] > mid ? L[j] : top, (grid.x + (j % w) * cell - f.a[0]) * f.ox + (grid.z + ((j / w) | 0) * cell - f.a[1]) * f.oz, true); })); four(q.map((j) => corner(j, L[j] > mid ? bottom : L[j], -1, true)));
    }
    if (!I.length) continue; const g = keep(new THREE.BufferGeometry()); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('lean', new THREE.Float32BufferAttribute(S, 2)); g.setAttribute('shade', new THREE.BufferAttribute(new Uint8Array(C), 3, true)); g.setAttribute('cut', new THREE.Float32BufferAttribute(K, 1)); g.setIndex(I); g.computeBoundingSphere(); g.boundingSphere.radius += 0.03;
    place(new THREE.Mesh(g, water), 2);
  }

  // ---- Falls ----------------------------------------------------------------------------------------------------
  const lightAt = (x, z, y) => { const a = clamp(Math.round((x - grid.x) / cell), 0, w - 1), b = clamp(Math.round((z - grid.z) / cell), 0, h - 1); let best = null, near = 1e9; for (let j = -4; j <= 4; j++) for (let i = -4; i <= 4; i++) { const q = clamp(b + j, 0, h - 1) * w + clamp(a + i, 0, w - 1), d = i * i + j * j + (wet[q] ? 0 : 200) + Math.abs(L[q] - y) * 300; if (d < near) { near = d; best = q; } } return [0, 1, 2].map((k) => grid.light[best * 3 + k] / 255); };
  const lit = (s, name, head, main, end, more = '') => { Object.assign(s.uniforms, U, baked); s.vertexShader = s.vertexShader.replace('void main() {', `attribute vec3 shade; varying vec3 vBaked; uniform float wTime; ${head}\nvoid main() { vBaked = shade;`); s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', `#include <lights_physical_pars_fragment>\n${THROUGH}`).replace('void main() {', `${QUICK}uniform float wTime; ${more}\nvoid main() {`).replace('#include <map_fragment>', main).replace('#include <lights_fragment_end>', 'RE_IndirectDiffuse(irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);').replace('#include <opaque_fragment>', end).replace('#include <premultiplied_alpha_fragment>', ''); };
  const sheet = keep(new THREE.MeshStandardMaterial({ roughness: 0.15, transparent: true, premultipliedAlpha: true, depthWrite: false, side: THREE.DoubleSide })), spray = keep(new THREE.MeshStandardMaterial({ roughness: 0.25, transparent: true, premultipliedAlpha: true, depthWrite: false, side: THREE.DoubleSide })), mist = keep(new THREE.MeshStandardMaterial({ roughness: 1, transparent: true, premultipliedAlpha: true, depthWrite: false, side: THREE.DoubleSide }));
  sheet.onBeforeCompile = (s) => {
    // run: metres along the lip, seconds since it left the lip, how far down (0 to 1), which layer. The pattern is
    // fixed to the moment the water left, so it stretches and speeds up just as the water does.
    lit(s, 'sheet', 'attribute vec4 run; attribute vec3 away; attribute float strong; varying float vWide; varying vec4 vRun; varying vec3 vSide; varying float vStrong; uniform sampler2D wRipple;', `
      float fs = vRun.x, down = clamp(vRun.z, 0., 1.), born = vRun.y - wTime, ly = vRun.w * .37; vec2 fx = vec2(dFdx(fs), dFdy(fs)), fy = vec2(dFdx(vRun.y), dFdy(vRun.y));
      #define FALL(kx, ky, o) textureGrad(wRipple, vec2(fs * kx, born * ky) + o, vec2(fx.x * kx, fy.x * ky), vec2(fx.y * kx, fy.y * ky))
      vec4 a = FALL(6.1, .6, ly), b = FALL(17., 1.3, ly * 1.7 + .3), c = FALL(43., 2.9, ly * 2.3 + .7); float rope = texture2D(wRipple, vec2(fs * 2.3 + ly, wTime * .013)).b * 34. + texture2D(wRipple, vec2(fs * 5.9 - ly, .4 - wTime * .021)).b * 26., strands = a.b * 24. + b.b * 24. * (.4 + down) + rope * (.35 + .5 * down), threads = c.b * 40., edge = smoothstep(0., .012, fs) * smoothstep(0., .012, vWide - fs);
      float fine = b.x * .5 + a.x * .3 + c.x * .3, gone = mix(-1.6, .62, pow(down, .5)) - (vStrong - .6) * .8 THIN, cover = smoothstep(gone - .1, gone + .7 + .5 * down, strands * (1. - .2 * down) + threads * (.15 + .5 * down) + (edge - 1.) * 2.5) * smoothstep(0., .35, edge);
      float lace = smoothstep(-.6, 1.6, strands * .5 + threads * .8 + down * .4); float milk = clamp(.05 + .46 * down, 0., 1.) * (.10 + 1.1 * lace); float start = smoothstep(-.09, .01, vRun.y), last = 1. - smoothstep(.97, 1.02, vRun.z); cover *= start * last; diffuseColor = vec4(1.);`, `
      { vec3 v = normalize(vViewPosition); float nv = abs(dot(normal, v)), F = .02 + .98 * pow(1. - nv, 5.); float open = clamp(dot(vBaked * vBaked, vec3(.3, .6, .1)) * bakedPeak * .7 + .04, .08, 1.);
        vec3 white = totalDiffuse * vec3(.80, .84, .86) * milk, over = (radiance * open * (F + .05) + min(reflectedLight.directSpecular, vec3(14.))) * (1. - .5 * milk); float al = clamp(milk * .85 + F * .6 + .06, 0., 1.);
        #ifdef PLAIN
          white *= .7; over = min(over, vec3(.5));
        #endif
        gl_FragColor = vec4(white + over, al) * cover; }`, `varying float vWide; varying vec4 vRun; varying vec3 vSide; varying float vStrong; uniform sampler2D wRipple;
      #ifdef PLAIN
        #define THIN - 1.1
      #else
        #define THIN
      #endif
    `);
    s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `vRun = run; vSide = vec3(away.z, 0., -away.y); vWide = away.x; vStrong = strong; vec3 transformed = position; { float d = clamp(run.z, 0., 1.); vec4 t = textureLod(wRipple, vec2(run.x * 3.1, (run.y - wTime) * 1.2) + run.w * .37, 2.); vec3 o = vec3(away.y, 0., away.z); transformed += o * (t.b * 42. * .009 * d + .0015 * sin(run.x * 90. + run.w)); transformed += vec3(-o.z, 0., o.x) * t.x * .003 * d; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', '{ vec3 t = normalize(mat3(viewMatrix) * vSide); normal = normalize(normal + t * clamp(fine * (.5 + .4 * down), -1.2, 1.2)); }').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = .22 + .2 * down;');
  };
  // Drops that tear off the sheet, drops that jump up from the foot, and mist. All of it follows from a number
  // per drop and the time, so nothing has to be kept or sent to the graphics chip.
  const PATH = `attribute vec4 lip; attribute vec4 fall; attribute vec4 dice; attribute vec4 more; varying vec2 vSpot; varying float vFade; varying float vDice;
    float r1(float a){ return fract(sin(a * 91.17 + dice.w * 47.3) * 4375.85); }`; // lip: a, direction. fall: long, v0, time to fall, amount. more: top, bottom, kind, size
  spray.onBeforeCompile = (s) => {
    lit(s, 'spray', PATH, 'float dd = dot(vSpot, vSpot); if (dd > 1.) discard; diffuseColor = vec4(1.);', `{ float a = (1. - dd) * vFade; vec3 c = totalDiffuse * .62 + min(reflectedLight.directSpecular, vec3(10.)) * .8 + totalDiffuse * .5 * smoothstep(.45, .0, length(vSpot - vec2(-.25, .35))); gl_FragColor = vec4(c, .75) * a; }`, 'varying vec2 vSpot; varying float vFade; varying float vDice;');
    s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = vec3(0.); vec3 vel; vSpot = position.xy; vDice = dice.w; vec3 along = vec3(lip.z, 0., lip.w), out1 = vec3(-lip.w, 0., lip.z), p; float g = 9.81;
      if (more.z < .5) { float T = fall.z, s = wTime / T / 1.02 + dice.x, k = floor(s), t = fract(s) * T * 1.02; float u = r1(k), q = r1(k + .37) - .5; vel = out1 * fall.y * (1. + q * .7) + along * (r1(k + .7) - .5) * .1; p = vec3(lip.x, more.x, lip.y) + along * u * fall.x + vel * t; p.y -= .5 * g * t * t; vel.y = -g * t; vFade = smoothstep(.3, .75, t / T) * step(p.y, more.x); }
      else { float up = (.35 + .95 * dice.y * dice.y) * (.6 + .5 * fall.w), T = 2. * up / g, s = wTime / (T + .05) + dice.x, k = floor(s), t = fract(s) * (T + .05); float a = 6.2832 * r1(k), q = .06 + .26 * r1(k + .21); vel = vec3(cos(a) * q, up, sin(a) * q) + out1 * .06; p = vec3(lip.x, more.y, lip.y) + along * r1(k + .5) * fall.x + out1 * (fall.y * fall.z + (r1(k + .83) - .5) * .04) + vel * t; p.y -= .5 * g * t * t; vel.y -= g * t; vFade = step(t, T); }
      { vec3 v = mat3(viewMatrix) * vel; vec4 m = viewMatrix * vec4(p, 1.); float px = 1.1 * -m.z / (projectionMatrix[1][1] * wHigh), wide = max(more.w, px), len = length(v.xy) * .007 + wide; vFade *= min(1., more.w / px) * min(1., more.w / px + .3); vec2 d = length(v.xy) > .01 ? normalize(v.xy) : vec2(0., 1.); vec2 o = d * position.y * len + vec2(d.y, -d.x) * position.x * wide; transformed = p + (vec4(o, 0., 0.) * viewMatrix).xyz; }`).replace('void main() {', 'uniform float wHigh;\nvoid main() {');
    s.uniforms.wHigh = tall; s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', 'normal = normalize(vec3(vSpot, sqrt(max(1. - dd, .02))));');
  };
  mist.onBeforeCompile = (s) => {
    lit(s, 'mist', PATH, `float dd = dot(vSpot, vSpot); if (dd > 1.) discard; float puff = textureLod(wFoam, vSpot * .09 + vDice * 7. + vec2(0., -wTime * .02), 3.).b * .6 + textureLod(wFoam, vSpot * .19 + vDice * 3., 2.).b * .4; float thick = (1. - dd) * (1. - dd) * smoothstep(.15, .8, puff) * vFade; diffuseColor = vec4(1.);`, `
      #ifdef COPY
        thick *= smoothstep(0., .05, wFar(texture2D(wDepth, gl_FragCoord.xy * wPx).r) - vViewPosition.z);
      #endif
      gl_FragColor = vec4(totalDiffuse * .9, 1.) * thick;`, 'varying vec2 vSpot; varying float vFade; varying float vDice; uniform sampler2D wFoam; uniform highp sampler2D wDepth; uniform vec2 wPx; uniform mat4 wProj; float wFar(float d){ return wProj[3][2] / (d * 2. - 1. + wProj[2][2]); }');
    s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed; vSpot = position.xy; { vec3 along = vec3(lip.z, 0., lip.w), out1 = vec3(-lip.w, 0., lip.z); float T = 1.6 + 1.6 * dice.y, s = wTime / T + dice.x, k = floor(s), t = fract(s); vDice = fract(dice.w + k * .37); float wide = more.w * (.45 + 1.3 * t); vec3 p = vec3(lip.x, more.y, lip.y) + along * r1(k + .5) * fall.x + out1 * (fall.y * fall.z + (r1(k + .2) - .35) * .07 + .10 * t) + along * (r1(k + .9) - .5) * .12 * t; p.y += .012 + .10 * t * (.5 + dice.z); vFade = smoothstep(0., .18, t) * (1. - t) * .30 * fall.w; transformed = p + (vec4(position.xy * wide, 0., 0.) * viewMatrix).xyz; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', 'normal = vec3(0., 0., 1.);');
  };
  for (const [m, k] of [[sheet, 'sheet'], [spray, 'spray'], [mist, 'mist']]) { m.defines.BAKED = 1; m.customProgramCacheKey = () => `water ${k} ${level} ${copyWorks}`; } water.defines.BAKED = 1;
  const tall = { value: 800 };
  const sheets = [], drops = [], clouds = [];
  for (const f of lips) {
    const ns = Math.max(3, Math.ceil(f.long / 0.012)), nt = 26, P = [], N = [], R = [], A = [], Q = [], C = [], I = [], lead = 0.09, up = lightAt(f.a[0] + f.dx * f.long / 2 - f.ox * 0.05, f.a[1] + f.dz * f.long / 2 - f.oz * 0.05, f.top), dn = lightAt(f.a[0] + f.dx * f.long / 2 + f.ox * (f.v0 * f.T + 0.05), f.a[1] + f.dz * f.long / 2 + f.oz * (f.v0 * f.T + 0.05), f.bottom);
    const bump = (s, k) => 0.5 + 0.25 * Math.sin(s * 41 + k * 2.1 + f.a[0] * 9) + 0.25 * Math.sin(s * 87 + k * 4.3 + f.a[1] * 7);
    for (let layerNo = 0; layerNo < 3; layerNo++) { const b0 = P.length / 3; for (let i = 0; i <= ns; i++) { const s = f.long * i / ns, thick = bump(s, layerNo), v = f.v0 * (0.82 + 0.16 * layerNo + 0.22 * (thick - 0.5)); for (let j = 0; j <= nt; j++) { const q = j / nt, t = q < 0.12 ? -lead * (1 - q / 0.12) : f.T * Math.sqrt((q - 0.12) / 0.88) * 1.01, pinch = t > 0 ? 1 - 0.10 * (t / f.T) ** 1.5 : 1, along = f.long / 2 + (s - f.long / 2) * pinch, out = (t > 0 ? v : f.v0) * t, y = f.top + 0.002 - (t > 0 ? G * t * t / 2 : 0) + layerNo * 0.0006, k = clamp(t / f.T);
      P.push(f.a[0] + f.dx * along + f.ox * out, y, f.a[1] + f.dz * along + f.oz * out); const vy = G * Math.max(t, 0), l = Math.hypot(v, vy); N.push(f.ox * vy / l, v / l, f.oz * vy / l); R.push(s, t, t / f.T, layerNo); A.push(f.long, f.ox, f.oz); Q.push(f.amount * (0.55 + 0.5 * thick)); C.push(...[0, 1, 2].map((m) => 255 * (up[m] + (dn[m] - up[m]) * k)));
      if (i < ns && j < nt) { const o = b0 + i * (nt + 1) + j; I.push(o, o + 1, o + nt + 2, o, o + nt + 2, o + nt + 1); } } } }
    const g = keep(new THREE.BufferGeometry()); for (const [name, a, k] of [['position', P, 3], ['normal', N, 3], ['run', R, 4], ['away', A, 3], ['strong', Q, 1]]) g.setAttribute(name, new THREE.Float32BufferAttribute(a, k)); g.setAttribute('shade', new THREE.BufferAttribute(new Uint8Array(C), 3, true)); g.setIndex(I); g.computeBoundingSphere(); g.boundingSphere.radius += 0.03; sheets.push(place(new THREE.Mesh(g, sheet), 3));
    const square = (count, kind) => { const q = keep(new THREE.InstancedBufferGeometry()), lip = [], fall = [], dice = [], more = [], shade = []; q.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0], 3)); q.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3)); q.setIndex([0, 1, 2, 2, 1, 3]);
      for (let i = 0; i < count; i++) { const k = kind === 2 ? 2 : i % 5 < 3 ? 0 : 1; lip.push(f.a[0], f.a[1], f.dx, f.dz); fall.push(f.long, f.v0, f.T, Math.min(f.amount, 1.4)); dice.push(rnd(), rnd(), rnd(), rnd()); more.push(f.top, f.bottom, k, kind === 2 ? 0.05 + 0.05 * rnd() : 0.0006 + 0.0011 * rnd() ** 2); shade.push(...dn.map((x) => x * 255)); }
      for (const [name, a] of [['lip', lip], ['fall', fall], ['dice', dice], ['more', more]]) q.setAttribute(name, new THREE.InstancedBufferAttribute(new Float32Array(a), 4)); q.setAttribute('shade', new THREE.InstancedBufferAttribute(new Uint8Array(shade), 3, true)); q.instanceCount = count; q.boundingSphere = new THREE.Sphere(new THREE.Vector3(f.a[0] + f.dx * f.long / 2 + f.ox * f.v0 * f.T, (f.top + f.bottom) / 2, f.a[1] + f.dz * f.long / 2 + f.oz * f.v0 * f.T), f.long / 2 + f.drop / 2 + 0.3); return q; };
    const many = clamp(Math.round(f.long * (0.4 + f.drop) * 1500 * (0.4 + 0.6 * f.amount)), 60, 700); drops.push(place(new THREE.Mesh(square(many, 0), spray), 4)); drops.at(-1).userData.many = many; clouds.push(place(new THREE.Mesh(square(clamp(Math.round(f.long * 55), 10, 40), 2), mist), 5));
  }

  // ---- Every frame ------------------------------------------------------------------------------------------------
  const cellAt = (x, z) => { const a = Math.round((x - grid.x) / cell), b = Math.round((z - grid.z) / cell); return a < 0 || b < 0 || a >= w || b >= h ? -1 : b * w + a; };
  const DX = POOL / POOL_N, hubs = Array.from({ length: 4 }, () => ({ was: new THREE.Vector3(), now: new THREE.Vector3(), deep: 0, had: 0, amp: 0 })), pool = swing.uniforms.wPool.value, rings = []; let ox = null, oz = null, beat = 0, turn = 0, still = 0;
  const wadeIn = (p) => { const k = cellAt(p.x, p.z); return k < 0 || !wet[k] || D[k] < 0.001 ? 0 : clamp((L[k] - (p.y - radius)) / 0.03) * smooth(0, 0.01, D[k]); };
  let radius = 0.032;
  function update(sim, wheels, dt, running, tyre = 0.032) {
    radius = tyre;
    renderer.getDrawingBufferSize(size); tall.value = size.y; if (level === 'low') { U.wPool.value.w = 0; return; }
    const X = sim?.pos?.[0] ?? 0, Z = sim?.pos?.[2] ?? 0, gx = Math.round((X - POOL / 2) / DX), gz = Math.round((Z - POOL / 2) / DX); if (ox === null) { ox = gx; oz = gz; }
    let any = false; for (let j = -8; j <= 8 && !any; j++) for (let i = -8; i <= 8; i++) { const k = cellAt(X + i * 0.15, Z + j * 0.15); if (k >= 0 && wet[k] && D[k] > 0) { any = true; break; } }
    if (!any && still > 3) { U.wPool.value.w = 0; ox = gx; oz = gz; hubs.forEach((q) => (q.had = 0)); return; } still = any ? 0 : still + dt;
    if (!running) return;
    const near = lips.filter((f) => Math.abs(f.a[0] - X) < POOL && Math.abs(f.a[1] - Z) < POOL && f.bottom > -9);
    const steps = Math.floor((beat = Math.min(beat + dt, STEP * 5)) / STEP); if (!steps) return;
    hubs.forEach((q, i) => { q.was.copy(q.now); const o = wheels?.[i]; if (!o) { q.deep = 0; return; } o.getWorldPosition(q.now); q.deep = wadeIn(q.now); if (!q.had || q.was.distanceTo(q.now) > 0.3) q.was.copy(q.now), q.amp = 0; q.had = 1; });
    const v = Math.hypot(sim?.vel?.[0] ?? 0, sim?.vel?.[2] ?? 0);
    const slideX = (gx - ox) / POOL_N, slideZ = (gz - oz) / POOL_N;
    for (let k = 0; k < steps; k++) {
      beat -= STEP; const a = k / steps, b = (k + 1) / steps, first = k === 0; swing.uniforms.shift.value.set(first ? (gx - ox) / POOL_N : 0, first ? (gz - oz) / POOL_N : 0); if (first) { ox = gx; oz = gz; pool.set(ox * DX, oz * DX, 1 / POOL, 1); }
      for (let i = 0; i < PUSH; i++) push[i].w = 0;
      hubs.forEach((q, i) => { const dx = q.now.x - q.was.x, dz = q.now.z - q.was.z, amp = 0.017 * q.deep * smooth(0, 0.25, v), old = q.amp; q.amp += (amp - q.amp) * 0.12; if (q.amp < 1e-5 && old < 1e-5) return; push[i].set(q.was.x + dx * b, q.was.z + dz * b, 0.017, q.amp); from[i].set(q.was.x + dx * a, q.was.z + dz * a, q.amp > 1e-6 ? old / q.amp : 0, q.deep * smooth(0.15, 0.9, v) * STEP * 5); });
      if (near.length) for (let i = 4; i < 10; i++) { const f = near[turn++ % near.length], u = Math.random(), r = 0.008 + 0.012 * Math.random(), x = f.a[0] + f.dx * f.long * u + f.ox * (f.v0 * f.T + (Math.random() - 0.5) * 0.05), z = f.a[1] + f.dz * f.long * u + f.oz * (f.v0 * f.T + (Math.random() - 0.5) * 0.05); push[i].set(x, z, r, (Math.random() - 0.55) * 0.004 * Math.min(1.3, f.amount)); from[i].set(x, z, 0, 0); }
      // Drops that fell in. Each is a short knock.
      for (let i = 10; i < PUSH && rings.length; i++) { const r = rings.pop(); push[i].set(r[0], r[1], r[2], r[3]); from[i].set(r[0], r[1], 0, r[4]); }
      swing.uniforms.src.value = tankA.texture; draw(swing, tankB); [tankA, tankB] = [tankB, tankA];
    }
    if (steps) { slope.uniforms.src.value = tankA.texture; draw(slope, slopes); U.wRaw.value = tankA.texture; U.wPool.value.copy(pool); }
    const slipping = Math.abs((sim?.wheel ?? 0) * radius) - v; hubs.forEach((q, i) => { const k = cellAt(q.now.x, q.now.z), soft = k < 0 || !q.deep ? 0 : 0.35 + 0.65 * murk[k]; stir[i].set(q.now.x, q.now.z, 0.024, Math.min(0.6, soft * smooth(0, 0.3, q.deep) * (0.9 * v * smooth(0.02, 0.2, v) + 2.4 * Math.max(0, slipping)) * dt * 14)); });
    drift.uniforms.wPool.value.copy(pool); drift.uniforms.shift.value.set(slideX, slideZ); drift.uniforms.dt.value = steps * STEP; drift.uniforms.src.value = siltA.texture; draw(drift, siltB); [siltA, siltB] = [siltB, siltA]; U.wSilt.value = siltA.texture;
  }
  /** A knock on the water: metres wide, metres high, and how much foam it makes. */
  function ring(x, z, wide, high, foam = 0) { if (rings.length < 40) rings.push([x, z, wide, high, foam]); }
  function setLevel(l) {
    level = l; copyWorks = l !== 'high' || !!renderer.properties?.get && !!gl.blitFramebuffer; for (const m of [water, sheet, spray, mist]) { m.defines = { STANDARD: '', BAKED: 1, ...DEFINES[l] }; if (!copyWorks) { delete m.defines.COPY; if (m === water) m.defines.MIRROR = 1; } m.needsUpdate = true; }
    for (const s of sheets) s.geometry.setDrawRange(0, l === 'high' ? Infinity : s.geometry.index.count / 3 * (l === 'medium' ? 2 : 1)); for (const d of drops) d.geometry.instanceCount = Math.round(d.userData.many * (l === 'high' ? 1 : l === 'medium' ? 0.5 : 0.25)); for (const c of clouds) c.visible = l !== 'low'; if (l === 'low') U.wPool.value.w = 0;
  }
  setLevel('high');
  const { wGrid, wRaw, wBox, wPool, wBase, wTime, wCaustic, wTide, wSea } = U;
  return { group, update, setLevel, ring, ground: { uniforms: { wGrid, wRaw, wBox, wPool, wBase, wTime, wCaustic, wTide, wSea }, glsl: GROUND }, uniforms: U, dispose() { group.removeFromParent(); for (const x of trash) x.dispose(); if (copy) { copy.depthTexture.dispose(); copy.dispose(); } } };
}
