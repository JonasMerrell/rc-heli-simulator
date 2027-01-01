// Plays a script (see shot/src/act.blood) in a page in the browser, the three.js version or the Blood one, frame by frame.
//   node native/tools/act.mjs <page.html | address> <script.json> <out folder>
import { createRequire } from 'node:module'; import { mkdirSync, readFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { createServer } from 'node:http';
const { chromium } = createRequire(import.meta.url)('playwright-core'), [page0, file, out] = process.argv.slice(2), script = JSON.parse(readFileSync(file)), [width, height] = script.size; mkdirSync(out, { recursive: true });
const server = createServer((q, r) => { r.setHeader('content-type', 'text/html'); r.end(q.url === '/' ? readFileSync(resolve(page0)) : ''); }).listen(0); await new Promise((r) => server.once('listening', r));
const browser = await chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu', '--enable-precise-memory-info', '--disable-gpu-vsync', '--disable-frame-rate-limit', '--autoplay-policy=no-user-gesture-required'] });
const ratio = script.ratio ?? 1, page = await browser.newPage({ viewport: { width: width / ratio, height: height / ratio }, deviceScaleFactor: ratio, hasTouch: !!script.touch, isMobile: !!script.touch });
page.on('console', (m) => { if (m.type() === 'error') console.log('page:', m.text().slice(0, 600)); }); page.on('pageerror', (e) => console.log('page:', e.message));
await page.addInitScript(([settings, buttons]) => {
  if (settings) localStorage.setItem('crawler.settings', settings); if (buttons) localStorage.setItem('crawler.buttons', buttons);
  let seed = 7; Math.random = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
  const real = performance.now.bind(performance), raf = window.requestAnimationFrame.bind(window); let clock = 0, next = null, hand = false;
  performance.now = () => (hand ? clock : real()); window.requestAnimationFrame = (f) => { if (!hand) return raf(f); next = f; return 1; };
  window.__real = real; window.__hand = () => { hand = true; clock = real(); return new Promise((r) => { const t = () => (next ? r() : setTimeout(t, 5)); raf(() => {}); t(); }); };
  window.__step = (n) => { for (let i = 0; i < n; i++) { clock += 1000 / 60; const f = next; next = null; f(clock); } };
  window.__pad = null; navigator.getGamepads = () => [window.__pad];
}, [script.settings, script.buttons]);
const t00 = Date.now(); await page.goto(/^https?:/.test(page0) ? page0 : `http://127.0.0.1:${server.address().port}/`);
const ready = async () => { for (let i = 0; i < 9000; i++) { if (held) await go(1); if (await page.evaluate(() => (window.s1 ? s1.loading.then(() => true) : !!window.game?.ready()))) return; await page.waitForTimeout(20); } throw new Error('not ready'); }, go = (n) => page.evaluate((n) => __step(n), n), touches = new Map(); let held = false;
const cdp = script.touch ? await page.context().newCDPSession(page) : null;
for (const [what, ...a] of script.steps) {
  if (what === 'ready') { const t = Date.now(); await ready(); console.log('ready after', Date.now() - t, 'ms'); if (!held) { await page.evaluate(() => __hand()); held = true; } } else if (what === 'go') { if (held) await go(a[0]); }
  else if (what === 'key') { await page.keyboard.down(a[0]); await go(1); await page.keyboard.up(a[0]); await go(1); } else if (what === 'down') await page.keyboard.down(a[0]); else if (what === 'up') await page.keyboard.up(a[0]);
  else if (what === 'text') await page.keyboard.insertText(a[0]); else if (what === 'click') { await page.mouse.move(a[0], a[1]); await page.mouse.down(); await go(1); await page.mouse.up(); await go(1); } else if (what === 'wheel') { await page.mouse.move(a[0], a[1]); await page.mouse.wheel(0, a[2]); await page.waitForTimeout(400); }
  else if (what === 'finger') { const [id, when, x, y] = a; if (when === 'up') touches.delete(id); else touches.set(id, { x, y, id }); await cdp.send('Input.dispatchTouchEvent', { type: { down: 'touchStart', move: 'touchMove', up: 'touchEnd' }[when], touchPoints: [...touches.values()] }); }
  else if (what === 'pad') await page.evaluate(([axes, on]) => { const fresh = !window.__pad; window.__pad = { index: 0, id: 'Xbox Wireless Controller (STANDARD GAMEPAD Vendor: 045e Product: 02fd)', connected: true, mapping: 'standard', timestamp: performance.now(), axes, buttons: Array.from({ length: 17 }, (_, i) => ({ pressed: on.includes(i), touched: on.includes(i), value: on.includes(i) ? 1 : 0 })) }; if (fresh) { const e = new Event('gamepadconnected'); e.gamepad = window.__pad; window.dispatchEvent(e); } }, a);
  else if (what === 'time') console.log(await page.evaluate((n) => {
    const gl = window.game?.gl ?? s1.renderer.getContext(), px = new Uint8Array(4), done = () => { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); };
    __step(1); done(); const t = __real(); let js = 0; for (let i = 0; i < n; i++) { const a = __real(); __step(1); js += __real() - a; } done(); const all = __real() - t;
    return `${(all / n).toFixed(2)} ms a frame with its picture, ${(js / n).toFixed(2)} ms of it in the page; memory ${(performance.memory.usedJSHeapSize / 1e6).toFixed(0)} MB of the page${window.game ? `, ${(game.memory() / 1e6).toFixed(0)} MB of the game` : ''}`;
  }, a[0]));
  else if (what === 'shot') await page.screenshot({ path: `${out}/${a[0]}.png` }); else if (what === 'tell') console.log(await page.evaluate(() => (window.s1 ? `at ${[...s1.sim.pos].map((x) => x.toFixed(4))} v ${Math.hypot(...s1.sim.vel).toFixed(4)} cam ${s1.camera.position.toArray().map((x) => x.toFixed(3))}` : JSON.stringify(window.game.tell()))));
}
await browser.close(); server.close();
