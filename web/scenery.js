// The flying sites: real 3D places built by tools/scenery from CC0 scans (Poly Haven), with bounced
// light baked in Blender. Near things are geometry you can fly around and into; what stands beyond
// the flying area is a path-traced picture on a wide cylinder. The sun is live, so the aircraft
// passes through the shade of trees and roofs.
import * as THREE from 'three';
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js';
import { buildPark } from './park.js';

export const SITES = CRAWLER ? {
  // Filled in by tools/build.mjs with the maps it finds.
  ...Object.fromEntries(JSON.parse(document.querySelector('#worlds').textContent).map((w) => [w.key, { name: w.title, note: w.about, pre: w.pre, ceiling: 40, limit: 40, park: true }])),
} : {
  field: { name: 'Flying field', note: 'Open grass with trees all round', ceiling: 120, limit: 118, shade: [0, -22, 98], pano: 'field', view: [-1.3, 16.2], pane: 130 },
  garden: { name: 'Backyard', note: 'A lawn with a fence, trees, a shed and a house', ceiling: 40, limit: 21, shade: [0, -3, 21], pano: 'garden', view: [-3, 42], pane: 24 },
  hangar: { name: 'Hangar', note: 'Indoors: no wind, a low roof with beams', ceiling: 40, limit: 60, shade: [-5, -6, 27], pano: 'field', view: [-1.3, 16.2], pane: 130, indoor: true },
};
export const EYE = 1.7;
const PARK_BRIGHT = 1.75;
export const CREDIT = CRAWLER ? 'Rocks, plants, surfaces, skies and props are scans and photos from Poly Haven (CC0).' : 'Trees, surfaces, props and sky are scans and photos from Poly Haven (CC0).';

// ---- Shader changes shared by everything ----------------------------------------------------
const chunk = THREE.ShaderChunk;
const swap = (name, from, to) => { if (!chunk[name].includes(from)) throw new Error(`three.js changed: ${name}`); chunk[name] = chunk[name].replace(from, to); };
// Brightness curve: untouched up to half, then a soft shoulder. The pictures were developed with it too.
swap('tonemapping_pars_fragment', 'vec3 CustomToneMapping( vec3 color ) { return color; }',
  `vec3 CustomToneMapping( vec3 c ) { c *= toneMappingExposure; float m = max(max(max(c.r, c.g), c.b), 1e-6);
    float t = m < .5 ? m : .5 + .5 * (1. - exp(-(m - .5) / .5)); return c * (t / m); }`);
// One sun, two shadow maps: a big one of the site, drawn once, and a sharp one that follows the aircraft.
swap('lights_fragment_begin', 'getDirectionalLightInfo( directionalLight, directLight );',
  `getDirectionalLightInfo( directionalLight, directLight );
    #if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX == 0 ) && ( NUM_DIR_LIGHT_SHADOWS > 1 )
      if ( receiveShadow ) directLight.color *= getShadow( directionalShadowMap[ 1 ], directionalLightShadows[ 1 ].shadowMapSize, 1., directionalLightShadows[ 1 ].shadowBias, directionalLightShadows[ 1 ].shadowRadius, vDirectionalShadowCoord[ 1 ] );
    #endif`);
// Light maps hold square roots, and replace the sky light instead of adding to it.
swap('lights_fragment_maps', 'lightMapTexel.rgb * lightMapIntensity', 'lightMapTexel.rgb * lightMapTexel.rgb * lightMapIntensity');
swap('lights_fragment_maps', 'irradiance += getIBLIrradiance( geometryNormal );', `
    #if defined( BAKED )
      irradiance += vBaked * vBaked * bakedPeak + ${CRAWLER ? 'bakedFill' : 'vec3(.46, .425, .385)'};
    #elif ! defined( USE_LIGHTMAP )
      irradiance += getIBLIrradiance( geometryNormal ) * skyShare;
    #endif`);
// Reflections of the last frame, for wet and smooth ground. Where the ray leaves the picture the surroundings stay.
swap('lights_fragment_maps', 'radiance += iblRadiance;', `
    #ifdef MIRROR
      if (mirror > 0. && material.roughness < .62) { vec4 m = mirrored(geometryPosition, geometryNormal, geometryViewDir, material.roughness); iblRadiance = mix(iblRadiance, m.rgb, m.a); }
    #endif
    radiance += iblRadiance;`);
// Thin leaves let light through from behind.
swap('lights_physical_pars_fragment', 'reflectedLight.directSpecular += irradiance * specularBRDF * material.multiScatteringCompensation;', `reflectedLight.directSpecular += irradiance * specularBRDF * material.multiScatteringCompensation;
  #ifdef LEAF
    reflectedLight.directDiffuse += saturate( -dot( geometryNormal, directLight.direction ) ) * directLight.color * material.diffuseColor * vec3(.30, .34, .12) * .9;
  #endif`);
// Shadows are sharp where something touches the ground and soften with distance: first look how far off the
// thing is that casts it, then blur by that much. A negative radius asks for this, in dots per metre.
swap('shadowmap_pars_fragment', 'shadow = (\n', `if ( shadowRadius < 0. ) {
          float off = 0., found = 0.; vec2 wide = texelSize * clamp( -shadowRadius * .8, 1.5, 9. );
          for ( int i = 0; i < 5; i ++ ) { vec2 q = shadowCoord.xy + vogelDiskSample( i, 5, phi ) * wide; float a = 1. - texture( shadowMap, vec3( q, shadowCoord.z ) ); if ( a > 0. ) { found += a; off += a * ( .03 + .09 * ( 1. - texture( shadowMap, vec3( q, shadowCoord.z - .06 / 280. ) ) ) + .25 * ( 1. - texture( shadowMap, vec3( q, shadowCoord.z - .2 / 280. ) ) ) + .7 * ( 1. - texture( shadowMap, vec3( q, shadowCoord.z - .6 / 280. ) ) ) ); } }
          if ( found <= 0. ) return 1.;
          radius = texelSize * clamp( -shadowRadius * off / found, 1.1, 12. ); shadow = 0.;
          for ( int i = 0; i < 14; i ++ ) shadow += texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( i, 14, phi ) * radius, shadowCoord.z ) );
          return mix( 1., shadow / 14., shadowIntensity );
        }

				shadow = (
`);
swap('lights_pars_begin', 'uniform bool receiveShadow;', `uniform bool receiveShadow;\nfloat skyShare = 1.;\n#ifdef BAKED_HERE\nvec3 vBaked = vec3(0.); uniform float bakedPeak; uniform vec3 bakedFill;\n#elif defined( BAKED )\nvarying vec3 vBaked; uniform float bakedPeak; uniform vec3 bakedFill;\n#endif
#ifdef MIRROR
uniform sampler2D lastFrame; uniform mat4 lastView, lastProj; uniform float mirror;
vec4 mirrored(vec3 p, vec3 n, vec3 v, float rough){
  mat3 back = transpose(mat3(viewMatrix)); vec3 a = (lastView * vec4(back * p + cameraPosition, 1.)).xyz, r = mat3(lastView) * (back * reflect(-v, n)); if (r.z > .5) return vec4(0.);
  float jitter = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), s = .004 * -a.z + .004, grow = 1.32; a += n * .002;
  for (int i = 0; i < 20; i++) { vec3 q = a + r * s * (.8 + .4 * jitter); vec4 c = lastProj * vec4(q, 1.); if (c.w <= 0.) break; vec2 u = c.xy / c.w * .5 + .5; if (u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1.) break;
    float gap = -q.z - textureLod(lastFrame, u, 0.).a; if (gap > 0. && gap < s * .5 + .015) { vec2 e = smoothstep(vec2(0.), vec2(.12), u) * smoothstep(vec2(0.), vec2(.12), 1. - u); return vec4(min(textureLod(lastFrame, u, rough * 6.5).rgb, vec3(12.)), e.x * e.y * (1. - smoothstep(.36, .62, rough)) * mirror); } s *= grow; }
  return vec4(0.); }
#endif`.replaceAll('\\n', '\n'));

const NOISE = `
  float hash1(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash1(i), hash1(i + vec2(1., 0.)), f.x), mix(hash1(i + vec2(0., 1.)), hash1(i + 1.), f.x), f.y); }`;
// How the lawn changes over metres: lush and dry patches, and the shorter grass of the strip.
const TURF = `${NOISE}
  uniform vec4 strip; uniform float mown;
  float onStrip(vec2 p){ vec2 a = smoothstep(strip.xy - .12, strip.xy + .12, p) * (1. - smoothstep(strip.zw - .12, strip.zw + .12, p)); return a.x * a.y * mown; }
  vec3 turf(vec2 p){
    float a = vnoise(p * .11 + 3.7), b = vnoise(p * .43 + 11.), c = vnoise(p * 1.7);
    vec3 t = mix(vec3(.62, .76, .62), vec3(1.36, 1.2, 1.08), .55 * a + .3 * b + .15 * c);
    t = mix(t, t * vec3(1.3, 1.06, .95), .7 * smoothstep(.6, 1., .5 * vnoise(p * .21 + 40.) + .5 * b));
    float s = onStrip(p); return mix(t, t * vec3(1.16, 1.15, 1.05) * (mod(floor((p.y - strip.y) / 1.25), 2.) > .5 ? 1.07 : .95), s); }`;

/** Splits a packed file into typed arrays. */
async function unpack(blob) {
  const buf = await new Response(blob.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const n = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), base = 4 + n;
  const take = ([at, len], T) => new T(buf, base + at, len);
  head.numbers = take;
  head.geometry = (m) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(take(m.p, Float32Array), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(take(m.n, Int8Array), 4, true));
    g.setAttribute('uv', new THREE.BufferAttribute(take(m.u, Float32Array), 2));
    if (m.l) g.setAttribute('uv1', new THREE.BufferAttribute(take(m.l, Uint16Array), 2, true));
    if (m.c) g.setAttribute('shade', new THREE.BufferAttribute(take(m.c, Uint8Array), 4, true));
    g.setIndex(new THREE.BufferAttribute(take(m.i, Uint32Array), 1));
    return g;
  };
  return head;
}

export async function buildScenery(scene, renderer, getAsset, shared) {
  const world = JSON.parse(await (await getAsset('world.json')).text());
  renderer.toneMappingExposure = 1.22;
  const pmrem = new THREE.PMREMGenerator(renderer), aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const outside = new THREE.Vector3().fromArray(world.dir).normalize(), toSun = outside.clone();
  const textures = {};
  /** A picture as a texture. Colour pictures are sRGB, the rest are plain numbers. */
  function tex(name, color = true, wrap = THREE.RepeatWrapping) {
    return (textures[name] ??= getAsset(`${name}.webp`).then((b) => createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' })).then((bmp) => {
      const t = new THREE.Texture(bmp); t.flipY = false; t.wrapS = t.wrapT = wrap; t.anisotropy = aniso; if (color) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true;
      t.onUpdate = () => { bmp.close(); t.onUpdate = null; }; return t;
    }));
  }

  // ---- Sky and what lies beyond the flying area ---------------------------------------------
  const none = new THREE.DataTexture(new Uint8Array(4), 1, 1); none.needsUpdate = true;
  const back = { sky: { value: none }, f0: { value: none }, f1: { value: none }, f2: { value: none }, f3: { value: none }, inv: { value: new THREE.Matrix4() }, cam: { value: new THREE.Vector3() }, hdr: { value: 0 }, bright: { value: 1 }, pane: { value: 130 }, view: { value: new THREE.Vector2() }, below: { value: new THREE.Color(0.1, 0.13, 0.05) } };
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    uniforms: back, depthTest: false, depthWrite: false, toneMapped: false,
    vertexShader: 'uniform mat4 inv; varying vec3 dir; void main(){ vec4 a = inv * vec4(position.xy, -1., 1.), b = inv * vec4(position.xy, 1., 1.); dir = b.xyz / b.w - a.xyz / a.w; gl_Position = vec4(position.xy, 1., 1.); }',
    fragmentShader: `uniform sampler2D sky, f0, f1, f2, f3; uniform float hdr, bright; uniform vec3 cam, below; uniform float pane; uniform vec2 view; varying vec3 dir;
      void main(){
        vec3 d = normalize(dir);
        vec2 uv = vec2(.25 + atan(d.x, -d.z) / 6.2831853, (degrees(asin(clamp(d.y, -1., 1.))) + 5.) / 95.);
        vec2 dx = dFdx(uv), dy = dFdy(uv); dx.x -= floor(dx.x + .5); dy.x -= floor(dy.x + .5);
        vec3 c = textureGrad(sky, vec2(uv.x, max(uv.y, .002)), dx, dy).rgb;
        // Where this line of sight meets the cylinder, and how that spot looked from the pilot's place.
        float a = dot(d.xz, d.xz), b = dot(cam.xz, d.xz), k = dot(cam.xz, cam.xz) - pane * pane, q = b * b - a * k;
        if (q > 0. && a > 1e-6) {
          float t = (-b + sqrt(q)) / a; vec3 g = cam + d * t - vec3(0., ${EYE}, 0.);
          float lat = degrees(atan(g.y, length(g.xz))), u = fract(atan(g.x, -g.z) / 6.2831853 + .5) * 4.; vec2 p = vec2(u, (lat - view.x) / (view.y - view.x));
          vec2 ex = dFdx(p), ey = dFdy(p); ex.x -= 4. * floor(ex.x / 4. + .5); ey.x -= 4. * floor(ey.x / 4. + .5);
          vec2 w = vec2(clamp(fract(u), .0002, .9998), clamp(p.y, .002, .998)); vec4 f = vec4(0.);
          if (p.y < 1.) { if (u < 1.) f = textureGrad(f0, w, ex, ey); else if (u < 2.) f = textureGrad(f1, w, ex, ey); else if (u < 3.) f = textureGrad(f2, w, ex, ey); else f = textureGrad(f3, w, ex, ey); }
          c = mix(c, f.rgb, f.a);
        }
        // The pictures already went through the film curve. In the HDR picture they have to go back through it.
        if (hdr > 0.) { float m = max(max(max(c.r, c.g), c.b), 1e-6), t = min(m, .985); c *= (t < .5 ? t : .5 - .5 * log(1. - (t - .5) / .5)) / m / bright; }
        gl_FragColor = vec4(c, 1.);
        #include <colorspace_fragment>
      }`,
  }));
  sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);

  // ---- Sun ------------------------------------------------------------------------------------
  const peak = Math.max(...world.sun), SITE = 2, CRAFT = 1;
  const lamp = (size, layer) => { const l = new THREE.DirectionalLight('#fff', 1); l.castShadow = true; l.shadow.mapSize.set(size, size); l.shadow.camera.layers.set(layer); scene.add(l, l.target); return l; };
  const sun = lamp(Math.min(4096, renderer.capabilities.maxTextureSize), SITE), spot = lamp(2048, CRAFT);
  sun.color.setRGB(...world.sun.map((x) => x / peak)); sun.intensity = peak; sun.shadow.autoUpdate = false;
  spot.intensity = 0; spot.shadow.radius = 2.5; spot.shadow.bias = -0.0002; spot.shadow.normalBias = 0.0006; Object.assign(spot.shadow.camera, { near: 0.1, far: 60 });

  // ---- Lawn -------------------------------------------------------------------------------------
  const turf = { strip: { value: new THREE.Vector4(-22, -14, 22, -4) }, mown: { value: 0 }, lawnLight: { value: none }, lawnPeak: { value: 0 }, time: { value: 0 }, windAt: { value: new THREE.Vector2() }, craft: { value: new THREE.Vector4(0, 9, 0, 0) }, holes: { value: Array.from({ length: 6 }, () => new THREE.Vector4(1, 1, -1, -1)) } };
  // Sky light on the garden lawn, baked: darker by the fence and under the trees.
  const SHADED = 'uniform sampler2D lawnLight; uniform float lawnPeak; float skyOn(vec2 p){ vec2 u = vec2((p.x + 12.) / 24., (4. - p.y) / 19.); if (lawnPeak <= 0.) return 1.; vec3 t = texture2D(lawnLight, clamp(u, .002, .998)).rgb; return dot(t * t, vec3(.3, .5, .2)) * lawnPeak / .47; }';
  const lawnMat = new THREE.MeshStandardMaterial({ roughness: 1, envMapIntensity: 1 });
  lawnMat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, turf);
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 spotAt;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nspotAt = position;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 spotAt;\n${TURF}\n${SHADED}\nvoid main() {`)
      .replace('#include <map_fragment>', `
        vec2 g = spotAt.xz; vec3 near1 = texture2D(map, vMapUv).rgb, near2 = texture2D(map, vMapUv.yx * .77 + .31).rgb;
        diffuseColor.rgb = mix(near1, near2, smoothstep(.35, .65, vnoise(g * .9))) * turf(g) * 1.45;`)
      .replace('#include <lights_fragment_begin>', 'skyShare = skyOn(spotAt.xz);\n#include <lights_fragment_begin>');
  };
  const land = new THREE.Mesh(new THREE.CircleGeometry(1, 96).rotateX(-Math.PI / 2), lawnMat); land.receiveShadow = true; land.position.y = -0.006; scene.add(land);
  if (!CRAWLER) [lawnMat.map, lawnMat.normalMap] = await Promise.all([tex('lawn'), tex('lawn_n', false)]); lawnMat.normalScale.set(0.7, 0.7);
  function layLand(r) {
    land.geometry.dispose(); const g = land.geometry = new THREE.CircleGeometry(r, 128).rotateX(-Math.PI / 2), p = g.attributes.position, u = g.attributes.uv;
    for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / 1.6, -p.getZ(i) / 1.6);
  }

  // Blades of grass around the camera, in one-metre squares that thin out with distance.
  const grassMat = new THREE.MeshStandardMaterial({ roughness: 0.75, side: THREE.DoubleSide, envMapIntensity: 1 });
  grassMat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, turf);
    s.vertexShader = s.vertexShader.replace('void main() {', `attribute vec4 blade; uniform float time; uniform vec2 windAt; uniform vec4 craft, holes[6]; varying vec3 tint; varying vec2 spotAt; varying float tall;\n${TURF}\nvoid main() {`)
      .replace('#include <begin_vertex>', `
        // blade: root x and z in the square, how far up this corner is, a random number.
        vec2 root = (instanceMatrix * vec4(blade.x, 0., blade.y, 1.)).xz; float up = blade.z, far = length(root - cameraPosition.xz);
        float grow = (1. - onStrip(root) * .5) * (1. - smoothstep(23., 31., far)) * (.75 + .5 * vnoise(root * 1.3));
        for (int i = 0; i < 6; i++) if (root.x > holes[i].x && root.y > holes[i].y && root.x < holes[i].z && root.y < holes[i].w) grow = 0.;
        vec3 transformed = vec3(blade.x, 0., blade.y) + (position - vec3(blade.x, 0., blade.y)) * max(grow, .0001); if (grow <= 0.) transformed.y = -.05;
        float gust = vnoise(root * .35 - windAt * time * .35) - .3; vec2 push = windAt * (.012 * gust + .004 * sin(time * 9. + blade.w * 40.));
        // The rotor's downwash presses the grass outwards.
        vec2 away = root - craft.xz; float r = length(away), wash = craft.w * exp(-r * r * 2.2) * smoothstep(1.4, .1, craft.y); push += away / max(r, .05) * wash * (.7 + .5 * sin(time * 31. + blade.w * 60.));
        push = vec2(dot(instanceMatrix[0].xz, push), dot(instanceMatrix[2].xz, push)); transformed.xz += clamp(push, -.05, .05) * up * up; transformed.y -= dot(push, push) * 6. * up;
        spotAt = root; tall = up; float dry = step(.93, blade.w); tint = mix(vec3(.062, .118, .022) * (.75 + .6 * fract(blade.w * 13.)), vec3(.21, .17, .075), dry) * turf(root) * 1.45;`)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(vec3(normal.x, 1.6, normal.z));');
    s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 tint; varying vec2 spotAt; varying float tall;\n${SHADED}\nvoid main() {`)
      .replace('#include <map_fragment>', 'diffuseColor.rgb = tint * mix(.45, 1.5, tall);')
      .replace('normal *= faceDirection;', '').replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal *= faceDirection;')
      .replace('#include <lights_fragment_begin>', 'skyShare = skyOn(spotAt) * mix(.5, 1., tall);\n#include <lights_fragment_begin>');
  };
  const rand = (() => { let a = 7; return () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; }; })();
  function tuft(count, wide, high) {
    const P = [], N = [], B = [], I = [];
    for (let i = 0; i < count; i++) {
      const x = rand(), z = rand(), a = rand() * 6.283, lean = 0.2 + rand() * 0.9, h = high * (0.55 + rand() * 0.75), w = wide * (0.7 + rand() * 0.6), k = rand(), b = P.length / 3, dx = Math.cos(a), dz = Math.sin(a);
      for (const [f, s] of [[0, -1], [0, 1], [0.55, -0.8], [0.55, 0.8], [1, 0]]) {
        const out = h * f * Math.sin(lean * f), y = h * f * Math.cos(lean * f);
        P.push(x + dx * out - dz * w * s, y, z + dz * out + dx * w * s); N.push(-dx * 0.6 - dz * s * 0.5, 0.7, -dz * 0.6 + dx * s * 0.5); B.push(x, z, f, k);
      }
      I.push(b, b + 1, b + 3, b, b + 3, b + 2, b + 2, b + 3, b + 4);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('blade', new THREE.Float32BufferAttribute(B, 4)); g.setIndex(I); return g;
  }
  const RINGS = [[7, 2600, 0.0016, 0.044, 180], [16, 900, 0.0032, 0.046, 800], [31, 300, 0.0065, 0.048, 2600]];
  const grass = (CRAWLER ? [] : RINGS).map(([, n, w, h, max]) => { const m = new THREE.InstancedMesh(tuft(n, w, h), grassMat, max); m.frustumCulled = false; m.receiveShadow = true; m.count = 0; scene.add(m); return m; });
  const seen = new THREE.Frustum(), look = new THREE.Matrix4(), cube = new THREE.Box3(), one = new THREE.Matrix4();
  let lushness = 1, detail = 'high';
  function growGrass(camera) {
    const at = camera.position, counts = [0, 0, 0], R = 31 * (lushness > 0.6 ? 1 : 0.5);
    if (at.y < 20 && lushness > 0) {
      seen.setFromProjectionMatrix(look.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
      const cx = Math.floor(at.x), cz = Math.floor(at.z);
      for (let i = -R; i <= R; i++) for (let j = -R; j <= R; j++) {
        const x = cx + i, z = cz + j, d = Math.hypot(x + 0.5 - at.x, z + 0.5 - at.z); if (d > R) continue;
        cube.min.set(x - 0.05, 0, z - 0.05); cube.max.set(x + 1.05, 0.07, z + 1.05); if (!seen.intersectsBox(cube)) continue;
        const k = d < RINGS[0][0] ? 0 : d < RINGS[1][0] ? 1 : 2; if (counts[k] >= RINGS[k][4]) continue;
        // Each square is turned its own way, so the pattern does not show.
        const q = ((x * 7 + z * 13) % 4 + 4) % 4, c = [1, 0, -1, 0][q], s = [0, 1, 0, -1][q];
one.set(c, 0, s, x + 0.5 - (c + s) / 2, 0, 1, 0, 0, -s, 0, c, z + 0.5 - (c - s) / 2, 0, 0, 0, 1);
        grass[k].setMatrixAt(counts[k]++, one);
      }
    }
    grass.forEach((m, k) => { m.count = counts[k]; m.visible = counts[k] > 0; m.instanceMatrix.needsUpdate = true; });
  }

  // ---- Trees -------------------------------------------------------------------------------------
  let forest = null;
  const leafMat = (map) => {
    const m = new THREE.MeshStandardMaterial({ map, alphaTest: 0.42, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.75, envMapIntensity: 1 });
    m.onBeforeCompile = (s) => {
      s.uniforms.toSun = { value: toSun }; s.uniforms.time = turf.time; s.uniforms.windAt = turf.windAt;
      s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec4 shade; varying float open; uniform float time; uniform vec2 windAt;\nvoid main() {')
        .replace('#include <begin_vertex>', `#include <begin_vertex>
          open = shade.r; vec4 stand = instanceMatrix[3]; transformed.xz += windAt * .012 * open * (sin(time * 1.7 + stand.x + position.y * .5) + .5 * sin(time * 4.3 + position.x * 1.7));`);
      s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float open; uniform vec3 toSun;\nvoid main() {')
        .replace('#include <map_fragment>', `
          vec4 leaf = texture2D(map, vMapUv); vec2 px = vMapUv * 1024.; float lod = max(0., .5 * log2(max(dot(dFdx(px), dFdx(px)), dot(dFdy(px), dFdy(px)))));
          diffuseColor.rgb *= leaf.rgb * 1.1; float a = leaf.a * (1. + lod * .3); diffuseColor.a = clamp((a - .45) / max(fwidth(a), .02) + .5, 0., 1.);`)
        .replace('#include <alphatest_fragment>', 'if (diffuseColor.a < .04) discard;')
        // The crown is lit as one round shape, and leaves let some sun through from behind.
        .replace('#include <normal_fragment_begin>', 'vec3 sunV = normalize((viewMatrix * vec4(toSun, 0.)).xyz); vec3 normal = normalize(normalize(vNormal) + sunV * .22); vec3 nonPerturbedNormal = normal; float faceDirection = 1.;')
        .replace('#include <lights_fragment_begin>', 'skyShare = open;\n#include <lights_fragment_begin>')
        .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directDiffuse *= mix(.45, 1., open);');
    };
    return m;
  };
  async function plantTrees(group, plants) {
    forest ??= await unpack(await getAsset('trees.bin'));
    const kinds = {}; for (const p of plants) (kinds[p[0]] ??= []).push(p);
    for (const [kind, list] of Object.entries(kinds)) for (const [i, part] of forest[kind].entries()) {
      part.geometry ??= forest.geometry(part);
      part.material ??= i === 0 ? leafMat(await tex(part.m)) : new THREE.MeshStandardMaterial({ map: await tex(part.m), normalMap: await tex(`${part.m}_n`, false), roughness: 0.9 });
      const m = new THREE.InstancedMesh(part.geometry, part.material, list.length), t = new THREE.Object3D(), c = new THREE.Color();
      list.forEach(([, x, z, rot, s], n) => {
        t.position.set(x, 0, z); t.rotation.y = rot; t.scale.set(s, s, s); t.updateMatrix(); m.setMatrixAt(n, t.matrix);
        const r = Math.abs(Math.sin(x * 12.9 + z * 78.2) * 43758.5) % 1; if (i === 0) m.setColorAt(n, c.setRGB(0.86 + 0.32 * r, 0.92 + 0.16 * r, 0.84 + 0.2 * (1 - r)));
      });
      m.computeBoundingSphere(); m.castShadow = m.receiveShadow = true; m.layers.enable(SITE); m.userData.leaves = i === 0; group.add(m);
    }
  }

  // ---- Buildings and props ------------------------------------------------------------------------
  async function surface(name, light) {
    const d = world.mats[name], m = new THREE.MeshStandardMaterial({ roughness: d.rough ?? 0.85, metalness: d.metal ?? 0, lightMap: light.map, lightMapIntensity: light.peak * Math.PI, envMapIntensity: 1 });
    if (d.tex) {
      [m.map, m.normalMap, m.roughnessMap] = await Promise.all([tex(name), tex(`${name}_n`, false), tex(`${name}_r`, false)]); m.roughness = 1;
      m.color.setRGB(...(d.tint ?? [1, 1, 1]).map((x) => x * (d.grey ? 4.5 : 1)));
    } else m.color.setRGB(...d.color);
    if (d.emit) { m.emissive.setRGB(...d.emit); m.lightMap = null; m.color.set('#000'); }
    return m;
  }
  async function ware(name, bright, rough = 0.62) {
    const [map, normalMap] = await Promise.all([tex(name), tex(`${name}_n`, false)]);
    const m = new THREE.MeshStandardMaterial({ map, normalMap, roughness: rough, side: THREE.DoubleSide }); m.defines.BAKED = 1;
    m.onBeforeCompile = (s) => {
      s.uniforms.bakedPeak = { value: bright * Math.PI };
      s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec4 shade; varying vec3 vBaked;\nvoid main() {\nvBaked = shade.rgb;');
    };
    return m;
  }

  // Rotor disc and contact shadows, which the shadow map cannot do for a blurred rotor.
  const blob = (inner) => new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { k: { value: 0 }, soft: { value: 0.1 } }, toneMapped: false,
    vertexShader: 'varying vec2 p; void main(){ p = position.xz * 2.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec2 p; uniform float k, soft; void main(){ float r = length(p); gl_FragColor = vec4(0., 0., 0., k * smoothstep(1., 1. - soft, r) * ${inner}); }`,
  }));
  const rotorShade = blob('1.'), contact = blob('(1. - r * r * .6)');
  rotorShade.renderOrder = -4; contact.renderOrder = -4; rotorShade.position.y = 0.003; contact.position.y = 0.002;
  scene.add(rotorShade, contact);

  // Take-off mat.
  const c = document.createElement('canvas'); c.width = c.height = 1024;
  const g = c.getContext('2d');
  g.fillStyle = '#3a3d3f'; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 26000; i++) { g.fillStyle = `rgba(${Math.random() < 0.5 ? '0,0,0' : '255,255,255'},${Math.random() * 0.07})`; g.fillRect(Math.random() * 1024, Math.random() * 1024, 3, 3); }
  g.strokeStyle = '#d9dbd6'; g.lineWidth = 20; g.beginPath(); g.arc(512, 512, 380, 0, 7); g.stroke();
  g.lineWidth = 56; g.beginPath(); g.moveTo(390, 330); g.lineTo(390, 694); g.moveTo(634, 330); g.lineTo(634, 694); g.moveTo(390, 512); g.lineTo(634, 512); g.stroke();
  g.globalAlpha = 0.25; for (let i = 0; i < 300; i++) { g.fillStyle = i % 2 ? '#6b7a45' : '#8b8060'; g.fillRect(Math.random() * 1024, Math.random() * 1024, 4 + Math.random() * 16, 3); }
  const mt = new THREE.CanvasTexture(c); mt.colorSpace = THREE.SRGBColorSpace; mt.anisotropy = 8;
  const mat = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.006, 0.62), new THREE.MeshStandardMaterial({ map: mt, roughness: 0.92 }));
  mat.position.set(0, -0.001, -3.6); mat.receiveShadow = true; scene.add(mat);

  // Cones along the airplane's strip, 40 m long and 10 m wide.
  const strip = new THREE.Group(); strip.visible = false; scene.add(strip);
  const orange = new THREE.MeshStandardMaterial({ color: '#ff5a12', roughness: 0.6 }), pale = new THREE.MeshStandardMaterial({ color: '#f4f4f0', roughness: 0.6 });
  for (const x of [-20, -10, 0, 10, 20]) for (const z of [-4, -14]) {
    if (x === 0 && z === -4) continue;
    const cone = new THREE.Mesh(new THREE.ConeGeometry(0.085, 0.26, 20).translate(0, 0.13, 0), orange); cone.position.set(x, 0, z);
    const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.056, 0.05, 20, 1, true).translate(0, 0.115, 0), pale); cone.add(collar);
    const shade = new THREE.Mesh(new THREE.CircleGeometry(0.17, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#000', transparent: true, opacity: 0.28, depthWrite: false })); shade.position.y = 0.002; cone.add(shade);
    strip.add(cone);
  }
  // A windsock that shows the wind you set.
  const sock = new THREE.Group(); sock.position.set(-25, 0, -3); scene.add(sock);
  { const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 5, 12).translate(0, 2.5, 0), new THREE.MeshStandardMaterial({ color: '#d8dad6', roughness: 0.5 })); pole.castShadow = pole.receiveShadow = true; pole.layers.enable(SITE); sock.add(pole); }
  const cloth = []; { let up = new THREE.Group(); up.position.y = 4.92; sock.add(up);
    for (let i = 0; i < 6; i++) { const r0 = 0.2 - i * 0.021, r1 = r0 - 0.021, g = new THREE.CylinderGeometry(r1, r0, 0.27, 20, 1, true).translate(0, 0.135, 0).rotateX(-Math.PI / 2); const s = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: i % 2 ? '#f2f1ec' : '#ff5a12', side: THREE.DoubleSide, roughness: 0.85 })); up.add(s); cloth.push(up); const n = new THREE.Group(); n.position.z = -0.27; up.add(n); up = n; } }

  let size = 1, site = null, siteKey = '', loadId = 0, craft = 'heli';
  /** Lays out the mat or the strip for the model in use, and fits the shadow to its size. */
  function setCraft(kind) {
    craft = kind; const on = kind === 'plane'; mat.visible = kind === 'heli'; strip.visible = on; turf.mown.value = on ? 1 : 0; size = on ? 3 : 1; contact.visible = rotorShade.visible = kind !== 'crawler';
    const r = on ? 0.62 : kind === 'crawler' ? 0.17 : 0.3; Object.assign(spot.shadow.camera, { left: -r, right: r, top: r, bottom: -r }); spot.shadow.camera.updateProjectionMatrix();
    cutHoles();
  }
  function cutHoles() {
    const list = [...(site?.data.holes ?? [])]; if (craft === 'heli') list.unshift([-0.31, -3.91, 0.31, -3.29]);
    turf.holes.value.forEach((v, i) => v.fromArray(list[i] ?? [1, 1, -1, -1]));
  }

  // ---- Loading a site --------------------------------------------------------------------------------
  const built = {};
  const surroundings = (key) => getAsset(`${key}.hdr`).then((b) => b.arrayBuffer()).then((buf) => {
    const d = new HDRLoader().parse(buf), t = new THREE.DataTexture(d.data, d.width, d.height, THREE.RGBAFormat, d.type);
    t.mapping = THREE.EquirectangularReflectionMapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.flipY = true; t.needsUpdate = true; return pmrem.fromEquirectangular(t).texture;
  });
  async function build(key) {
    const S = SITES[key], group = new THREE.Group(), data = await unpack(await getAsset(`${key}.bin`));
    const env = await surroundings(key);
    if (CRAWLER) { const park = await buildPark({ data, tex, getAsset, site: SITE, renderer, scene, shared }); scene.add(park.group); const [x0, x1, z0, z1] = park.box; return { ...S, indoor: !park.outdoor, shade: [(x0 + x1) / 2, (z0 + z1) / 2, Math.hypot(x1 - x0, z1 - z0) / 2 + 0.1], group: park.group, env, park, land: true, data, dir: new THREE.Vector3().fromArray(data.dir), sun: data.sun, lawn: none, solid: new Float64Array(0), count: 0 }; }
    const light = { map: await tex(`${key}_light`, false, THREE.ClampToEdgeWrapping), peak: data.light }; light.map.channel = 1;
    const add = (g, m, cast = true) => { const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; o.layers.enable(SITE); group.add(o); };
    await Promise.all([...(data.arch ?? []).map(async (m) => { const s = await surface(m.m, light); if (S.indoor && m.m === 'skylight') s.side = THREE.DoubleSide; s.shadowSide = THREE.DoubleSide; add(data.geometry(m), s, m.m !== 'floor' && m.m !== 'pavers' && m.m !== 'yellow' && m.m !== 'asphalt'); }),
      ...(data.props ?? []).map(async (m) => add(data.geometry(m), await ware(m.m, data.props_light)))]);
    await plantTrees(group, data.plants);
    const lawn = data.lawnPeak ? await tex(`${key}_lawn`, false, THREE.ClampToEdgeWrapping) : none;
    const far = await Promise.all([0, 1, 2, 3].map((k) => tex(`${S.pano}_far${k}`, true, THREE.ClampToEdgeWrapping)));
    // Shapes to hit, with the ball around each worked out once.
    const n = data.solids.length, solid = new Float64Array(n * 12);
    data.solids.forEach(([kind, x, y, z, hx, hy, hz, yaw, pitch], i) => solid.set([kind, x, y, z, hx, hy, hz, Math.cos(yaw), Math.sin(yaw), Math.cos(pitch), Math.sin(pitch), kind > 1.5 ? hx : kind > 0.5 ? Math.hypot(hx, hy) : Math.hypot(hx, hy, hz)], i * 12));
    scene.add(group);
    return { ...S, group, data, env, far, lawn, solid, count: n };
  }
  async function load(key) {
    // One map at a time: the last one makes room for the next.
    if (CRAWLER && siteKey !== key) { const old = site; site = null; siteKey = ''; if (old) { old.park.dispose(); old.env.dispose(); for (const k of Object.keys(built)) delete built[k]; for (const [k, t] of Object.entries(textures)) { t.then((x) => x.dispose()); delete textures[k]; } } }
    const id = ++loadId, [s] = await Promise.all([built[key] ??= build(key), CRAWLER ? none : tex('sky')]);
    if (id !== loadId) return null;
    for (const o of await Promise.all(Object.values(built))) o.group.visible = o === s;
    if (s.park) s.park.setLevel(detail); renderer.toneMappingExposure = s.park ? PARK_BRIGHT : s.indoor ? 1.95 : 1.22; site = s; siteKey = key; scene.environment = s.env; sock.visible = key === 'field';
    // The park has a roof and its own main light; everywhere else it is the sun.
    const l = s.sun ?? world.sun, most = Math.max(...l); toSun.copy(s.dir ?? outside); sun.color.setRGB(...l.map((x) => x / most)); sun.intensity = most; land.visible = sky.visible = !s.park; for (const g of grass) g.visible = !s.park;
    if (!CRAWLER) { back.sky.value = await tex('sky'); [back.f0.value, back.f1.value, back.f2.value, back.f3.value] = s.far; back.pane.value = s.pane; back.view.value.fromArray(s.view); layLand(s.pane); }
    turf.lawnLight.value = s.lawn; turf.lawnPeak.value = s.data.lawnPeak ?? 0; cutHoles();
    const [cx, cz, r] = s.shade; sun.target.position.set(cx, 0, cz); sun.position.copy(sun.target.position).addScaledVector(toSun, 160);
    Object.assign(sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 20, far: 300 }); sun.shadow.camera.updateProjectionMatrix();
    sun.shadow.radius = s.park ? -26 : Math.max(1.2, 60 / r); spot.shadow.radius = s.park ? -40 : 2.5; back.bright.value = renderer.toneMappingExposure; sun.shadow.bias = -0.0003; sun.shadow.normalBias = s.park ? 0.004 : r / 1400; sun.shadow.needsUpdate = true;
    sun.target.updateMatrixWorld(); sun.updateMatrixWorld();
    return s;
  }

  // ---- What can be hit ---------------------------------------------------------------------------------
  const order = [];
  /** Hands the flight model every shape the aircraft could touch in the next tenth of a second. */
  function reach(sim) {
    if (site?.land) { site.park.footing(sim); sim.near_n = 0; return; }
    if (!site) { sim.near_n = 0; return; }
    const [x, y, z] = sim.pos, r = 0.75 + Math.hypot(...sim.vel) * 0.12, q = site.solid; order.length = 0;
    for (let i = 0, k = 0; i < site.count; i++, k += 12) {
      const R = q[k + 11] + r, a = q[k + 1] - x, b = q[k + 2] - y, c = q[k + 3] - z; if (a > R || a < -R || c > R || c < -R || b > R || b < -R) continue;
      const d = gap(q, k, x, y, z); if (d < r) order.push([d, k]);
    }
    if (order.length > 40) order.sort((a, b) => a[0] - b[0]);
    const n = Math.min(order.length, 40), near = sim.near; for (let i = 0; i < n; i++) near.set(q.subarray(order[i][1], order[i][1] + 12), i * 12);
    sim.near_n = n;
  }
  /** Height of the ground at a spot, for something at height `y`. */
  const ceiling = (x, z, y) => (site?.park ? site.park.ceiling(x, z, y) : 9);
  const height = (x, z, y) => (site?.park ? site.park.height(x, z, y) : 0);
  /** Distance from a point to a shape's surface, zero or less inside. */
  function gap(q, k, x, y, z) {
    const a = x - q[k + 1], b = y - q[k + 2], c = z - q[k + 3]; if (q[k] > 1.5) return Math.hypot(a, b, c) - q[k + 4];
    const u = q[k + 7] * a - q[k + 8] * c, w = q[k + 8] * a + q[k + 7] * c, v = q[k + 9] * b + q[k + 10] * w, t = -q[k + 10] * b + q[k + 9] * w;
    if (q[k] > 0.5) return Math.hypot(Math.max(Math.hypot(u, t) - q[k + 4], 0), Math.max(Math.abs(v) - q[k + 5], 0));
    return Math.hypot(Math.max(Math.abs(u) - q[k + 4], 0), Math.max(Math.abs(v) - q[k + 5], 0), Math.max(Math.abs(t) - q[k + 6], 0));
  }
  /** Seconds until the aircraft would hit something on a straight line, up to `most`. */
  function ahead(sim, margin, most) {
    if (!site) return most; const [x, y, z] = sim.pos, [u, v, w] = sim.vel, q = site.solid;
    for (let t = 0; t <= most; t += 0.2) for (let k = 0; k < q.length; k += 12) {
      const R = q[k + 11] + margin, a = x + u * t - q[k + 1], c = z + w * t - q[k + 3]; if (a > R || a < -R || c > R || c < -R) continue;
      if (gap(q, k, x + u * t, y + v * t, z + w * t) < margin) return t;
    }
    return most;
  }
  // Setup can outline the shapes, to see exactly what is solid.
  const shapes = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: '#ffb020', toneMapped: false, transparent: true, opacity: 0.8 })); shapes.frustumCulled = false; shapes.visible = false; scene.add(shapes);
  const wires = [new THREE.EdgesGeometry(new THREE.BoxGeometry(2, 2, 2)), new THREE.EdgesGeometry(new THREE.CylinderGeometry(1, 1, 2, 10)), new THREE.WireframeGeometry(new THREE.IcosahedronGeometry(1, 1))].map((g) => g.attributes.position.array);
  let shownFor = '';
  function outline(on) {
    shapes.visible = on; if (!on || !site || shownFor === siteKey) return; shownFor = siteKey; const P = [], q = site.solid;
    for (let k = 0; k < q.length; k += 12) {
      const g = wires[q[k]], hx = q[k + 4], hy = q[k] > 1.5 ? hx : q[k + 5], hz = q[k] > 0.5 ? hx : q[k + 6], cy = q[k + 7], sy = q[k + 8], cp = q[k + 9], sp = q[k + 10];
      for (let i = 0; i < g.length; i += 3) { const x = g[i] * hx, b = g[i + 1] * hy, c = g[i + 2] * hz, y = cp * b - sp * c, z = sp * b + cp * c; P.push(q[k + 1] + cy * x + sy * z, q[k + 2] + y, q[k + 3] - sy * x + cy * z); }
    }
    shapes.geometry.dispose(); shapes.geometry = new THREE.BufferGeometry(); shapes.geometry.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  }

  /** 1 is everything; lower thins the grass and trees for slow graphics chips. */
  function setDetail(d, name) {
    detail = name; if (site?.park) site.park.setLevel(name);
    lushness = d; scene.traverse((o) => { if (o.userData.leaves) { const n = o.geometry.index.count; o.geometry.setDrawRange(0, Math.floor(n / 6 * (d > 0.6 ? 1 : 0.6)) * 6); } });
  }
  const down = toSun; let clock = 0;
  function update(camera, pos, disc, sim, dt) {
    clock += dt; turf.time.value = clock; const breeze = site?.indoor ? 0 : 0.8; turf.windAt.value.set(sim.wind[0] || breeze, sim.wind[2] || breeze * 0.4);
    turf.craft.value.set(pos.x, pos.y, pos.z, craft === 'heli' ? disc * 0.05 : 0);
    back.inv.value.multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse); back.cam.value.copy(camera.position);
    if (site?.park) { site.park.time.value = clock; site.park.choose(camera, sun.shadow.needsUpdate); } else if (!CRAWLER) growGrass(camera);
    spot.position.copy(pos).addScaledVector(down, 12); spot.target.position.copy(pos);
    const wx = sim.wind[0], wz = sim.wind[2], w = Math.hypot(wx, wz), droop = Math.max(0.02, 1.35 * Math.exp(-w / 2.6)); cloth[0].rotation.set(0, w > 0.05 ? Math.atan2(-wx, -wz) + Math.sin(clock * 2.1) * 0.08 : 0.6, 0); cloth.forEach((c, i) => { if (i) c.rotation.x = -droop / 5 + Math.sin(clock * 5 - i) * 0.03 * Math.min(w, 3); });
    const dark = site?.indoor ? 0 : 0.7, t = Math.max(pos.y, 0) / down.y;
    rotorShade.position.x = pos.x - down.x * t; rotorShade.position.z = pos.z - down.z * t;
    const wide = 0.29 + 0.0095 * t * 2;
    rotorShade.scale.set(wide, 1, wide); rotorShade.material.uniforms.soft.value = Math.min(0.06 + (wide - 0.29) / wide * 2, 1);
    rotorShade.material.uniforms.k.value = disc * dark * 0.3 * (0.29 / wide) ** 2;
    const c = (0.13 + Math.max(pos.y - (size > 1 ? 0.06 : 0), 0) * 0.7) * size;
    contact.position.x = pos.x; contact.position.z = pos.z; contact.scale.set(c, 1, c * 1.5);
    contact.material.uniforms.soft.value = 1; contact.material.uniforms.k.value = 0.5 * Math.exp(-Math.max(pos.y - 0.035, 0) * (site?.indoor ? 2 : 5));
  }
  const craftLayer = (root) => root.traverse((o) => o.layers.enable(CRAFT));
  return { load, update, setCraft, height, ceiling, reach, ahead, outline, setDetail, craftLayer, sun, back, up: world.up, get site() { return site; } };
}
