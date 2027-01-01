// Drives the three.js version by hand, one frame at a time, to compare with: pictures from fixed places, times, and the
// shaders three.js makes.   node native/tools/ref.mjs <page.html> <out folder> <spots.json> [shaders] [WxH]
import { createRequire } from 'node:module'; import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { createServer } from 'node:http';
const { chromium } = createRequire(import.meta.url)('playwright-core');
const [page0, out, spotsFile, ...more] = process.argv.slice(2), size = (more.find((m) => /^\d+x\d+$/.test(m)) ?? '1280x720').split('x').map(Number), spots = JSON.parse(readFileSync(spotsFile)); mkdirSync(out, { recursive: true });
const server = createServer((q, r) => { r.setHeader('content-type', 'text/html'); r.end(readFileSync(resolve(page0))); }).listen(0); await new Promise((r) => server.once('listening', r));
const browser = await chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-gpu-vsync', '--disable-frame-rate-limit', '--enable-precise-memory-info', '--js-flags=--expose-gc'] });
const page = await browser.newPage({ viewport: { width: size[0], height: size[1] } }); page.on('console', (m) => { if (m.type() === 'error') console.error('page:', m.text()); }); page.on('pageerror', (e) => console.error('page:', e.message));
await page.addInitScript((settings) => {
  localStorage.setItem('crawler.settings', JSON.stringify(settings));
  // The same numbers every time.
  let seed = 7; Math.random = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
  const real = performance.now.bind(performance); let clock = 0, next = null, hand = false, raf = window.requestAnimationFrame.bind(window); window.__real = real;
  performance.now = () => (hand ? clock : real()); window.requestAnimationFrame = (f) => { if (!hand) return raf(f); next = f; return 1; };
  window.__hand = () => { hand = true; clock = real(); return new Promise((r) => { const t = () => (next ? r() : setTimeout(t, 5)); raf(() => {}); t(); }); };
  window.__step = (ms) => { clock += ms; const f = next; next = null; f(clock); };
  window.__shaders = []; const get = WebGL2RenderingContext.prototype.shaderSource; WebGL2RenderingContext.prototype.shaderSource = function (s, t) { window.__shaders.push(t); return get.call(this, s, t); };
}, { map: more.find((m) => /^map=/.test(m))?.slice(4) ?? 'rocks', truck: 'pickup', data: 'no', cam: 'pilot', volume: 0, lamps: 'off', detail: 'high' });
const t0 = Date.now(); await page.goto(`http://127.0.0.1:${server.address().port}/`); await page.waitForFunction(() => window.s1, null, { timeout: 120000 }); await page.evaluate(() => s1.loading); console.log('loaded in', Date.now() - t0, 'ms');
await page.evaluate(async () => { await __hand(); document.querySelectorAll('#menu,#hud,.full,#g-left,#g-right').forEach((e) => { e.style.display = 'none'; }); const c = s1.camera, own = c.updateProjectionMatrix.bind(c); c.updateProjectionMatrix = () => { const v = window.__view; if (v) { c.view = null; c.position.fromArray(v.at); c.lookAt(...v.to); c.fov = v.fov; c.near = 0.05; } own(); }; await s1.begin(); });
await page.evaluate(() => { const c = { coll: 0, yaw: 0, roll: 0, pitch: 0, drive: 0, steer: 0 }; const was = s1.input.read.bind(s1.input); s1.input.read = (dt) => { was(dt); return c; }; window.__sticks = c; });
const fit = async (s) => page.evaluate((s) => { const v = s.vehicle ?? 'pickup'; if (window.__fit === JSON.stringify([v, s.build])) return; window.__fit = JSON.stringify([v, s.build]); s1.cfg.truck = v; s1.cfg.builds = { [v]: s.build ?? {} }; s1.refit(); }, s);
/** A drive: put down at `start` (x, z, heading), then the sticks as `script` says ([seconds, throttle, steering]); prints where it is as it goes. */
async function drive(s) {
  await fit(s);
  const r = await page.evaluate(async (s) => {
    window.__view = s.at ? { fov: 60, ...s } : null; s1.cfg.cam = s.cam ?? 'chase'; s1.cfg.lamps = s.lamps ?? 'off'; Object.assign(s1.sim, { tyre_dug: [0, 0, 0, 0], hold: new Array(864).fill(0), gear: 0.6, wheel_angle: 0, in_coll: 0, in_pitch: 0, in_roll: 0, in_yaw: 0 }); for (const w of s1.scenery.site.park.life.wheels) { w.wet = w.mud = w.run = 0; w.on = false; } Object.assign(s1.scenery.site.park.life.dirt.mud, { value: 0 }); s1.scenery.site.park.life.dirt.dust.value = 0.12; s1.scenery.site.park.life.dirt.wet.value = 0; s1.standAt(...s.start); const trace = []; let n = 0;
    for (const [t, coll, roll] of s.script) for (let i = 0; i < Math.round(t * 60); i++) { Object.assign(__sticks, { coll, pitch: coll, roll, yaw: roll, drive: coll, steer: roll }); __step(1000 / 60); if (++n % 30 === 0 || n < 12) trace.push([...s1.sim.pos, Math.hypot(...s1.sim.vel)].map((v) => +v.toFixed(4))); }
    return { trace, png: s1.renderer.domElement.toDataURL('image/png') };
  }, s);
  writeFileSync(`${out}/${s.name}.png`, Buffer.from(r.png.split(',')[1], 'base64')); for (const t of r.trace) console.log(s.name, t.join(' '));
}
if (more.includes('kinds')) console.log(await page.evaluate(() => { const p = s1.scenery.site.park, [x0, x1, z0, z1] = p.box, o = [`${p.box}`]; for (let z = z0; z < z1; z += 0.5) { let l = z.toFixed(1).padStart(6) + ' '; for (let x = x0; x < x1; x += 0.25) l += p.depth(x, z) > 0.004 ? (p.depth(x, z) > 0.07 ? 'W' : '~') : 'rsmgwRSIdG'[p.kindAt(x, z)]; o.push(l); } return o.join('\n'); }));
for (const s of spots) {
  if (s.script) { await drive(s); continue; }
  if (s.vehicle) await fit(s);
  const r = await page.evaluate(async (s) => {
    window.__view = s; if (s.lamps !== undefined) s1.cfg.lamps = s.lamps ? 'on' : 'off'; if (s.truck) s1.standAt(...s.truck); const gl = s1.renderer.getContext(), px = new Uint8Array(4); for (let i = 0; i < 90; i++) __step(1000 / 60);
    // How long the graphics chip and the page need for one frame, with the picture read back so that it is really done.
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const a = __real(); let js = 0; for (let i = 0; i < 60; i++) { const b = __real(); __step(1000 / 60); js += __real() - b; } gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const t = (__real() - a) / 60;
    __step(1000 / 60); return { ms: t, js: js / 60, truck: [...s1.sim.pos, ...s1.sim.quat], info: { ...s1.renderer.info.render }, png: s1.renderer.domElement.toDataURL('image/png'), mem: performance.memory?.usedJSHeapSize / 1e6 };
  }, s);
  writeFileSync(`${out}/${s.name}.png`, Buffer.from(r.png.split(',')[1], 'base64')); delete r.png; console.log(s.name, JSON.stringify(r)); s.pose = r.truck;
}
writeFileSync(`${out}/spots.json`, JSON.stringify(spots, null, 1));
if (more.includes('shaders')) { mkdirSync(`${out}/shaders`, { recursive: true }); (await page.evaluate(() => __shaders)).forEach((t, i) => writeFileSync(`${out}/shaders/${String(i).padStart(3, '0')}.glsl`, t)); }
await browser.close(); server.close();
