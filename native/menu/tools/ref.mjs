// Pictures of the browser version's menu to compare with, and where every line of text and every control stands.
//   node native/menu/tools/ref.mjs <page.html> <out folder> [part of a scene's name]
import { createRequire } from 'node:module'; import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { createServer } from 'node:http';
const { chromium } = createRequire(import.meta.url)('playwright-core');
const [page0, out, only = ''] = process.argv.slice(2); mkdirSync(out, { recursive: true });
const SCREENS = { d720: [1280, 720, 1, false], d1080: [1920, 1080, 1, false], tall: [390, 844, 3, true], wide: [844, 390, 3, true] };
const tab = (t, at = 0) => `document.querySelector('nav [data-tab=${t}]').click(); { const s = document.querySelector('#${t}'); s.scrollTop = ${at} < 0 ? 1e6 : ${at}; }`;
const XBOX = 'Xbox Wireless Controller (STANDARD GAMEPAD Vendor: 045e Product: 0b12)', ODD = 'Odd Stick (Vendor: 0001 Product: 0002)', SONY = 'DualSense Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 0ce6)';
const plug = (id, std, axes = 4, buttons = 17) => `window.__pads = [{ id: ${JSON.stringify(id)}, index: 0, connected: true, mapping: '${std ? 'standard' : ''}', axes: Array(${axes}).fill(0), buttons: Array.from({ length: ${buttons} }, () => ({ pressed: false, value: 0 })) }];`;
const push = (i, v = 1) => `__pads[0].buttons[${i}] = { pressed: ${v} > 0, value: ${v} };`, wait = (ms) => `await new Promise((r) => setTimeout(r, ${ms}));`;
const NET = `const n = s1.net; Object.defineProperty(n, 'status', { get: () => window.__net, configurable: true }); Object.defineProperty(n, 'me', { get: () => ({ id: 3, name: 'Robin', room: window.__room }), configurable: true });`;
const SCENES = {
  drive: tab('drive'), drive_end: tab('drive', -1), garage: tab('garage'), garage_mid: tab('garage', 620), garage_end: tab('garage', -1),
  tank: `s1.cfg.truck = 'tank'; s1.refit(); s1.drawGarage(); ${tab('garage', 420)}`,
  setup: tab('setup'), setup_mid: tab('setup', 640), setup_more: tab('setup', 1250), setup_end: tab('setup', -1),
  help: tab('help'), help_end: tab('help', -1), help_pad: tab('help', 150), help_triggers: `document.querySelectorAll('#help .tabs button')[1].click(); ${tab('help')}`, help_radio: `document.querySelectorAll('#help .tabs button')[2].click(); ${tab('help')}`,
  own_none: `${tab('help')} document.querySelectorAll('#help .tabs button')[3].click();`,
  own_xbox: `${plug(XBOX, true)} ${wait(300)} ${tab('help')} document.querySelectorAll('#help .tabs button')[3].click(); ${wait(200)}`, own_xbox_mid: `${plug(XBOX, true)} ${wait(300)} ${tab('help')} document.querySelectorAll('#help .tabs button')[3].click(); ${wait(200)} __pads[0].axes[1] = -1; __pads[0].axes[0] = 0.5; ${wait(200)} document.querySelector('#help').scrollTop = 420; ${wait(100)}`,
  own_odd: `${plug(ODD, false, 3, 8)} ${wait(300)} ${tab('help')} document.querySelectorAll('#help .tabs button')[3].click(); ${wait(200)}`,
  own_hear: `${plug(ODD, false, 3, 8)} ${wait(300)} ${tab('help')} document.querySelectorAll('#help .tabs button')[3].click(); ${wait(200)} document.querySelector('#help .mapping .go').click(); ${wait(200)}`,
  own_change: `${plug(XBOX, true)} ${wait(300)} ${tab('help')} document.querySelectorAll('#help .tabs button')[3].click(); ${wait(200)} document.querySelector('#help .chip button').click(); ${wait(200)}`,
  pad_drive: `${plug(XBOX, true)} ${wait(300)} ${push(13)} ${wait(100)} ${push(13, 0)} ${wait(100)}`, pad_setup: `${tab('setup')} ${plug(SONY, true)} ${wait(300)} ${push(13)} ${wait(100)} ${push(13, 0)} ${wait(100)} ${push(13)} ${wait(100)} ${push(13, 0)} ${wait(100)}`,
  pad_garage: `${tab('garage')} ${plug(XBOX, true)} ${wait(300)} ${push(13)} ${wait(100)} ${push(13, 0)} ${wait(100)}`,
  players: tab('players'), players_wait: `${NET} window.__net = 'connecting'; window.__room = 'everyone'; ${tab('players')} ${wait(100)}`,
  players_on: `${NET} window.__net = 'on'; window.__room = 'garden'; for (const [id, name, truck, map] of [[1, 'Alex', 'van', 'rocks'], [2, 'Someone Long Na', 'tank', 'winter'], [4, 'Kim', 'buggy', 'none']]) n.players.set(id, { id, name, info: { truck, map, build: {} } }); ${tab('players')} ${wait(200)}`,
  radio_none: tab('radio-tab'), radio_xbox: `${plug(XBOX, true)} ${wait(300)} ${tab('radio-tab')} ${wait(100)}`, radio_wizard: `${plug(ODD, false, 4, 8)} ${wait(300)} ${tab('radio-tab')} document.querySelector('#radio-tab .go').click(); ${wait(100)}`,
  loading: `document.querySelector('#load').hidden = false; document.querySelector('#load').textContent = 'Loading Crawler park…'; document.querySelector('#go').disabled = true;`,
  hud: `await s1.begin(); ${wait(3000)}`, hud_note: `await s1.begin(); document.querySelector('#b-gear').click(); ${wait(200)}`,
  hud_radio: `${plug(XBOX, true)} ${wait(300)} __pads[0].axes[0] = 0.2; ${wait(200)} await s1.begin(); ${wait(3000)}`, hud_plain: `s1.cfg.buttons = 'plain'; await s1.begin(); ${wait(3000)}`,
  hud_tags: `await s1.begin(); { const b = document.createElement('div'); b.id = 'tags'; document.body.append(b); for (const [x, y, n, m, c, o] of [[300, 200, 'Alex', '12 m', '#5ec8ff', 1], [200, 300, 'Robin', '', '#ff7a59', 0.8]]) { b.insertAdjacentHTML('beforeend', '<div class="tag" style="--own:' + c + ';opacity:' + o + ';transform:translate(' + x + 'px,' + y + 'px) translate(-50%,-100%)"><b>' + n + '</b><small>' + m + '</small></div>'); } } ${wait(3000)}`,
};
const server = createServer((q, r) => { r.setHeader('content-type', 'text/html'); r.end(readFileSync(resolve(page0))); }).listen(0); await new Promise((r) => server.once('listening', r));
// A phone's own scale, not the emulated one: only then does the browser round to dots of the screen, as a phone does.
const launch = (ratio) => chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox', `--force-device-scale-factor=${ratio}`, ...(ratio > 1 ? ['--blink-settings=primaryPointerType=2,availablePointerTypes=2,primaryHoverType=1,availableHoverTypes=1'] : []), '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'] });
for (const [sname, [w, h, ratio, touch]] of Object.entries(SCREENS)) {
  const names = Object.keys(SCENES).filter((n) => `${sname}_${n}`.includes(only)); if (!names.length) continue;
  const browser = await launch(ratio), ctx = await browser.newContext({ viewport: null, hasTouch: touch }), page = await ctx.newPage(), cdp = await ctx.newCDPSession(page);
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 0, mobile: false }); page.on('pageerror', (e) => console.error('page:', e.message));
  await page.addInitScript(() => { if (window !== top) return; localStorage.clear(); localStorage.setItem('crawler.settings', JSON.stringify({ map: 'rocks', truck: 'pickup', volume: 0, lamps: 'off', detail: 'low', name: 'Robin' })); window.__pads = []; navigator.getGamepads = () => window.__pads; });
  for (const n of names) {
    await page.goto(`http://127.0.0.1:${server.address().port}/`); await page.waitForFunction(() => window.s1, null, { timeout: 120000 }); await page.evaluate(() => s1.loading); await page.addStyleTag({ content: '#view { visibility: hidden; }' }); await page.waitForTimeout(150);
    await page.evaluate(`(async () => { ${SCENES[n]} })()`).catch((e) => console.error(sname, n, e.message)); await page.waitForTimeout(120);
    const spots = await page.evaluate(() => {
      const list = [], seen = (e) => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden', r2 = (v) => +v.toFixed(2), walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let t = walk.nextNode(); t; t = walk.nextNode()) { if (!t.data.trim() || !t.parentElement || t.parentElement.closest('script,style,select') || !seen(t.parentElement)) continue; const r = document.createRange(); r.selectNodeContents(t); const lines = []; for (const q of r.getClientRects()) lines.push([r2(q.left), r2(q.top), r2(q.width), r2(q.height)]); list.push({ text: t.data.trim(), lines }); }
      for (const e of document.querySelectorAll('button, select, input, svg, i, .row, .line, #data, #hint, #sticks, .gimbal')) if (seen(e)) { const q = e.getBoundingClientRect(); list.push({ box: e.id || e.className?.baseVal || e.className || e.tagName.toLowerCase(), at: [r2(q.left), r2(q.top), r2(q.width), r2(q.height)] }); } return list;
    });
    writeFileSync(`${out}/${sname}_${n}.png`, Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'png' })).data, 'base64')); writeFileSync(`${out}/${sname}_${n}.json`, JSON.stringify(spots)); console.log(sname, n);
  }
  await browser.close();
}
server.close();
