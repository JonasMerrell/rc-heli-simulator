// Rock Crawler: pick a map, build your truck in the garage, and drive. tools/build.mjs puts it all in one file.
import * as THREE from 'three';
import { loadCore } from './core.js';
import { $, el, getAsset, hasAsset, load, store, fullScreen, radioTab } from './page.js';
import { buildTruck } from './trucks.js';
import { VEHICLES, PARTS, DEFAULT_BUILD, specOf, partText } from './vehicles.js';
import { CHOICES, LAYOUTS, padPicture } from './pad.js';
import { createMapper } from './mapping.js';
import { icon, keyIcon, pair } from './icons.js';
import { createMenuPad } from './menu-pad.js';
import { looksFor, usualLooks } from './looks.js';
import { createNet, serverFor } from './net.js';
import { createOthers, LAMPS, AWAY } from './others.js';
import { playersTab } from './together.js';
import { buildFx } from './fx.js';
import { buildScenery, SITES, CREDIT } from './scenery.js';
import { KINDS } from './park.js';
import { createCrawlerAudio } from './crawler-audio.js';
import { createInput } from './input.js';

const DEG = Math.PI / 180, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), isTouch = matchMedia('(pointer: coarse)').matches;

// ---- Settings ------------------------------------------------------------------------------
const GEARS = { low: 0.6, high: 1.5 }; // wheel speed against the single gear it was first tuned with
const DEFAULTS = {
  map: 'rocks', truck: 'pickup', builds: {}, steerMax: 35, cexpo: 40, grip: '1.05', gear: 'low', speed: 100, drive: 'right', endless: 'no',
  name: '', room: '', server: '', online: 'no', cam: 'pilot', pad: 'sticks', flipX: 'no', flipY: 'no', fpvCrawler: -5, fpvWide: 80, zoom: 'auto', lamps: 'auto', data: 'yes', buttons: 'icons', detail: 'high', volume: 60, engine: 30, around: 60,
};
const SAVED = 'crawler.settings', cfg = load(SAVED, DEFAULTS), save = () => store(SAVED, cfg);
if (!CHOICES[cfg.pad]) cfg.pad = 'sticks';
if (!SITES[cfg.map]) cfg.map = Object.keys(SITES)[0];
if (!VEHICLES[cfg.truck]) cfg.truck = 'pickup';
if (!cfg.name) cfg.name = `Driver ${10 + Math.floor(Math.random() * 90)}`;
const buildOf = (id = cfg.truck) => ({ ...DEFAULT_BUILD(id), ...usualLooks(id), ...cfg.builds[id] });
/** The same for the model, which only wants to know what is there. */
const shapeOf = (build) => ({ ...Object.fromEntries(Object.entries(build).map(([k, v]) => [k, v === 'yes' ? true : v === 'no' ? false : v])), lift: build.lift === '5mm' ? '5' : 'none' });

// ---- World ---------------------------------------------------------------------------------
const sim = await getAsset('heli.wasm').then((b) => b.arrayBuffer()).then((b) => loadCore(b, JSON.parse($('#layout').textContent)));
await Promise.all([600, 400].map((w) => document.fonts.load(`${w} 20px "Barlow Semi Condensed"`))).catch(() => {});
const renderer = new THREE.WebGLRenderer({ canvas: $('#view'), antialias: true, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.CustomToneMapping;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 1, 0.05, 400);
const fx = buildFx(renderer), scenery = await buildScenery(scene, renderer, getAsset, fx.shared); scenery.setCraft('crawler');
// Dirt on the truck; the map changes it.
const dirt = { mud: { value: 0 }, dust: { value: 0.12 }, wet: { value: 0 }, place: { value: new THREE.Vector3(1, 1, 1) }, truckInverse: { value: new THREE.Matrix4() } };
const lights = new THREE.SpotLight('#ffe2b8', 0, 3.2, 0.72, 0.9, 1.6); Object.assign(lights.shadow, { bias: -0.002, normalBias: 0.002, radius: 2.5 }); lights.castShadow = true; lights.shadow.mapSize.set(1024, 1024); lights.shadow.camera.near = 0.012;
const audio = createCrawlerAudio(), input = createInput(); if (isTouch) input.source = 'touch';
const mapper = createMapper(() => cfg.pad === 'own', () => drawHelp(), () => menuPad.on); input.setMapper(mapper);
const menuPad = createMenuPad({ read: () => { const p = input.active(); return p && mapper.menu(p); }, busy: () => mapper.busy, steps: () => radio.busy, back: () => { if (!driving) return false; begin(); return true; }, click: () => audio.click() });
const land = () => scenery.site?.park;

// ---- The truck -------------------------------------------------------------------------------
let truck = null, spec = null, lamps = 0, sunk = 0; const V_DOWN = new THREE.Vector3();
/** Builds the chosen truck with its parts, and tells the simulation what it weighs and how it is sprung. */
function assemble() {
  const build = buildOf(); if (truck) { truck.root.remove(lights, lights.target); truck.root.removeFromParent(); truck.dispose(); }
  spec = specOf(cfg.truck, build); truck = buildTruck(cfg.truck, shapeOf(build), dirt); scene.add(truck.root); scenery.craftLayer(truck.root);
  lights.position.fromArray(truck.lamp); lights.target.position.set(0, truck.lamp[1] - 0.104, truck.lamp[2] - 0.5); truck.root.add(lights, lights.target);
  // The model hangs from the balance point of the bare truck; extra parts move the real one.
  sunk = (spec.rise - spec.cg) / 1000;
  if (scenery.site) lightUp(); Object.assign(sim, spec.sim); tellAll(); land()?.fit({ grips: spec.grips, depth: spec.depth, tyre: spec.tyre, half: spec.sim.v_row, base: spec.base, track: spec.track, tracked: !!spec.tracked, roll: spec.sim.v_belt });
}
function lightUp() { const c = new THREE.Color(...scenery.up); c.multiplyScalar(1 / Math.max(c.r, c.g, c.b)); truck.setLight(c); others.light(c); }

// ---- Together --------------------------------------------------------------------------------
const net = createNet({ url: () => serverFor(location, cfg.server), onChange: () => {}, onEvent: () => {} }), others = createOthers({ net, scene, scenery, shapeOf }); let met = null;
function join() { cfg.online = 'yes'; save(); tellAll(); others.ready(); net.join(cfg.name, cfg.room); }
function leave() { cfg.online = 'no'; save(); net.leave(); others.clear(); }
/** What the others have to know to draw your truck. */
function tellAll() { net.setInfo({ truck: cfg.truck, build: cfg.builds[cfg.truck] ?? {}, map: cfg.map }); }
/** Says who came and who left. */
function greet() {
  const now = new Map([...net.players.values()].map((p) => [p.id, p.name])); if (net.status !== 'on') { if (net.status === 'off') met = null; return; }
  if (met) { for (const [id, name] of now) if (!met.has(id)) { note(`${name} is here`); audio.greet(true); } for (const [id, name] of met) if (!now.has(id)) { note(`${name} left`); audio.greet(false); } } met = now;
}
const players = playersTab({ net, cfg, save, map: () => cfg.map, page: !/^http/.test(location.protocol), join, leave, follow: (map) => pickMap(map), async goTo(id) { const o = others.all.get(id); if (!o?.seen) return; const [x, y, z] = o.car.sim.pos, q = o.car.sim.quat; standNear(x, z, Math.atan2(2 * (q[0] * q[2] + q[3] * q[1]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)), y); driving = true; begin(); } });
/** Beside a spot, on ground as level as there, where nobody is in the way. */
function standNear(x, z, h, y = 9) {
  const h0 = scenery.height(x, z, y); if (others.room(x, z)) return standAt(x, z, h, y);
  for (const d of [0.34, 0.5, 0.7, 0.95]) for (const a of [Math.PI / 2, -Math.PI / 2, Math.PI, 0, 2.4, -2.4, 0.8, -0.8]) {
    const u = x + Math.sin(h + a) * d, v = z + Math.cos(h + a) * d, [x0, x1, z0, z1] = land().box; if (u < x0 + 0.2 || u > x1 - 0.2 || v < z0 + 0.2 || v > z1 - 0.2 || !others.room(u, v) || land().depth?.(u, v) > 0.01) continue;
    let flat = true; for (const [i, j] of [[0, 0], [0.09, 0.06], [-0.09, 0.06], [0.09, -0.06], [-0.09, -0.06]]) if (Math.abs(scenery.height(u + i, v + j, y) - h0) > 0.05) flat = false; if (flat) return standAt(u, v, h, y);
  }
  standAt(x, z, h, y);
}

// ---- Driving ---------------------------------------------------------------------------------
let driving = false, paused = true, hint = '', hintUntil = 0, loading = null;
function note(t) { hint = t; hintUntil = performance.now() + 2500; }
function applySettings() {
  Object.assign(sim, { cfg_plane: 2, cfg_expo: cfg.cexpo / 100, cfg_steer: cfg.steerMax * DEG, cfg_grip: +cfg.grip, cfg_gear: GEARS[cfg.gear], cfg_speed: cfg.speed / 100, cfg_wind: 0, cfg_ceiling: 40, cfg_limit: 1000, cfg_endless: cfg.endless === 'yes' ? 1 : 0 });
  audio.volume = cfg.volume / 100; audio.around = cfg.around / 100; audio.engine = cfg.engine / 100; input.setCar(true, cfg.drive, cfg.pad);
}
/** Sets the truck down on its wheels at a spot, facing `h`. */
function standAt(x, z, h, y = 9) {
  waiting = 0;
  sim.start(0, false); Object.assign(sim, spec.sim); sim.pos = [x, scenery.height(x, z, y) + 0.1, z]; sim.quat = [0, Math.sin(h / 2), 0, Math.cos(h / 2)]; sim.drop = 1; sim.in_hold = 0;
  for (let i = 0; i < 6; i++) { scenery.reach(sim); sim.advance(0.05); } sim.time = 0; truckPos.fromArray(sim.pos); camSet = false;
}
let waiting = 0; // seconds you still make room at the start, counted from when you see the others
function toStart() { if (land()) standNear(...land().world.start); waiting = 0.7; }
/** The same truck, or another one, where it stands now. */
function refit() {
  const [x, y, z] = sim.pos, q = sim.quat, h = Math.atan2(2 * (q[0] * q[2] + q[3] * q[1]), 1 - 2 * (q[0] * q[0] + q[1] * q[1])); assemble(); if (!land()) return; standAt(x, z, h, y);
  // Between rocks a bigger truck may not fit: then it starts over.
  for (let i = 0; i < 20; i++) { scenery.reach(sim); sim.advance(0.05); } if (1 - 2 * (sim.quat[0] ** 2 + sim.quat[2] ** 2) < 0.6) toStart(); truckPos.fromArray(sim.pos);
}
async function begin() {
  await loading; if (!land()) return;
  if (!driving) toStart(); driving = true; paused = false; applySettings(); input.resetCollective(0); camSet = false;
  $('#menu').hidden = true; $('#hud').hidden = false; $('#data').hidden = cfg.data !== 'yes'; showTouch(); showSpeed(); audio.start(); audio.arm();
}
function openMenu() { paused = true; players.draw(); $('#menu').hidden = false; $('#hud').hidden = true; showTouch(); drawDrive(); drawSetup(); }
function restart() { toStart(); sim.rescues = 0; input.resetCollective(0); }
function lift() { sim.in_right = 1; note('Picked up and set back'); }
function shift(to = cfg.gear === 'low' ? 'high' : 'low') { if (to === cfg.gear) return; cfg.gear = to; save(); applySettings(); note(to === 'low' ? 'Low gear: slow and strong' : 'High gear: fast'); }
function switchLamps(to = lamps > 0.5 ? 'off' : 'on') { cfg.lamps = to; save(); note(to === 'on' ? 'Lights on' : 'Lights off'); }
/** The motor's speed in percent, from the slider on screen, the D-pad or the bracket keys. */
function setSpeed(v) { cfg.speed = clamp(Math.round(v / 5) * 5, 20, 200); save(); sim.cfg_speed = cfg.speed / 100; showSpeed(); }
function showSpeed() { $('#speed input').value = cfg.speed; $('#speed output').textContent = `${cfg.speed}%`; }
const VIEWS = { pilot: 'Walking beside it', chase: 'Low behind it', fpv: 'On the bonnet' };
function nextView() { const all = Object.keys(VIEWS); cfg.cam = all[(all.indexOf(cfg.cam) + 1) % 3]; save(); camSet = false; turned = gazeX = gazeY = 0; note(cfg.cam === 'fpv' && spec.tracked ? 'On the tank' : VIEWS[cfg.cam]); }

$('#speed input').oninput = (e) => setSpeed(+e.target.value); $('#speed input').onchange = (e) => e.target.blur();
for (const [id, run] of [['gear', () => shift()], ['lamps', () => switchLamps()], ['view', nextView], ['lift', lift], ['reset', restart], ['menu', openMenu]]) $(`#b-${id}`).onclick = (e) => { run(); e.currentTarget.blur(); };
$('#go').onclick = begin;
addEventListener('keydown', (e) => {
  if (e.repeat || e.target.closest?.('input,select')) return;
  if (e.code === 'Escape') { if (!paused) openMenu(); else if (driving) begin(); return; }
  if (paused) return;
  const run = { Space: lift, KeyR: restart, KeyC: nextView, KeyG: () => shift(), KeyL: () => switchLamps(), BracketLeft: () => setSpeed(cfg.speed - 10), BracketRight: () => setSpeed(cfg.speed + 10) }[e.code];
  if (run) { e.preventDefault(); run(); }
});
// A browser only lets a page make sound once you have touched it.
for (const e of ['pointerdown', 'keydown']) addEventListener(e, () => audio.start());
addEventListener('click', (e) => { if (e.target.closest?.('button')) audio.click(); });
document.addEventListener('visibilitychange', () => { audio.sleep(document.hidden); if (document.hidden && !paused) openMenu(); });
/** What the buttons of a gamepad do, by number; web/pad.js draws them. In the radio layout the bumpers set the speed. */
const PAD = { 0: nextView, 1: lift, 2: () => switchLamps(), 3: () => shift(), 5: () => { if (cfg.pad !== 'radio') lift(); }, 8: restart, 9: openMenu };
/** The same for buttons you mapped yourself. */
const OWN = { view: nextView, lift, lights: () => switchLamps(), gear: () => shift(), restart, menu: openMenu };

// ---- Touch sticks --------------------------------------------------------------------------
function showTouch() { const touch = input.source === 'touch'; document.body.classList.toggle('touch', touch); $('#g-left').hidden = $('#g-right').hidden = !touch || paused; }
for (const [side, ch] of [['left', 'coll'], ['right', 'roll']]) {
  const e = $(`#g-${side}`), move = (p) => { const r = e.getBoundingClientRect(); input.touch[ch] = clamp((ch === 'roll' ? (p.clientX - r.left) / r.width * 2 - 1 : 1 - (p.clientY - r.top) / r.height * 2) * 1.25, -1, 1); }, up = () => { input.touch[ch] = 0; };
  e.addEventListener('pointerdown', (p) => { input.source = 'touch'; e.setPointerCapture(p.pointerId); move(p); }); e.addEventListener('pointermove', (p) => { if (e.hasPointerCapture(p.pointerId)) move(p); }); e.addEventListener('pointerup', up); e.addEventListener('pointercancel', up);
}

// ---- On screen while you drive -----------------------------------------------------------------
const sticks = $('#sticks').getContext('2d'), text = (e, t) => { if (e.textContent !== t) e.textContent = t; }; let hudAt = 0, spinning = 0;
function drawSticks(ch) {
  const g = sticks; g.clearRect(0, 0, 440, 210);
  for (const [i, x, y] of [[0, 0, ch.drive], [1, ch.steer, 0]]) {
    const x0 = 10 + i * 220, X = (v) => x0 + 95 + v * 80, Y = (v) => 105 - v * 80; g.fillStyle = 'rgba(18,23,20,.55)'; g.beginPath(); g.roundRect(x0, 10, 190, 190, 22); g.fill();
    g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 2; g.beginPath(); g.moveTo(X(-1), Y(0)); g.lineTo(X(1), Y(0)); g.moveTo(X(0), Y(-1)); g.lineTo(X(0), Y(1)); g.stroke(); g.fillStyle = '#f1f4ec'; g.beginPath(); g.arc(X(x), Y(y), 13, 0, 7); g.fill();
  }
}
const KEYS = { gear: 'G', lights: 'L', view: 'C', lift: 'Space', restart: 'R', menu: 'Esc' }, SPOTS = { gear: 'gear', lights: 'lamps', view: 'view', lift: 'lift', restart: 'reset', menu: 'menu' }; let bound = '';
/** Next to every button on screen: what does the same on the controller, or on the keyboard. */
function showBound() {
  const p = input.source === 'radio' ? input.active() : null, map = p && mapper.bound(p, cfg.pad, input.calibrated), sign = p ? p.id + p.mapping + JSON.stringify(map) : input.source; document.body.classList.toggle('no-buttons', cfg.buttons === 'no' && input.source !== 'touch'); document.body.classList.toggle('no-icons', cfg.buttons === 'plain'); if (sign === bound) return; bound = sign;
  const std = p?.mapping === 'standard', keys = input.source === 'keyboard';
  for (const [n, id] of Object.entries(SPOTS)) $(`#b-${id} .bound`).innerHTML = keys ? keyIcon(KEYS[n]) : map?.[n]?.length ? icon(map[n][0], std, p.id) : '';
  $('#speed .bound').innerHTML = keys ? keyIcon('[') + keyIcon(']') : map ? pair(map.slower?.[0], map.faster?.[0], std, p.id) : '';
}
function drawHud(now, ch) {
  if (!isTouch) drawSticks(ch); if (now - hudAt < 80) return; hudAt = now;
  const [x, y, z, w] = sim.quat, upright = 1 - 2 * (x * x + z * z), side = 2 * (x * y + w * z), nose = 2 * (w * x - y * z), v = Math.hypot(...sim.vel), cell = sim.volts / spec.cells; let say = '';
  spinning = Math.abs(sim.wheel) * (spec.sim.v_belt || spec.tyre) > (spec.tracked ? 0.05 : 0.18) && v < 0.04 ? spinning + 0.08 : 0;
  if (sim.pos[1] < -0.6 && !sim.in_right) { sim.in_right = 1; note('Off the edge: set back'); }
  if (sim.rolled > 0.6) say = isTouch ? 'It is on its side. Tap Pick up.' : 'It is on its side. Press Space to pick it up.';
  else if (Math.abs(side) > 0.85 * Math.sin(Math.atan(spec.track * 1000 / spec.cg)) && upright > 0.2) say = 'About to tip: steer downhill'; else if (spinning > 1) say = (spec.tracked ? 'The tracks are' : 'The wheels are') + ' just spinning. Back up and try another line.';
  if (cell < 3.45) say = 'Battery low'; if (now < hintUntil) say = hint; text($('#hint'), say);
  showBound(); text($('#b-gear span'), cfg.gear === 'low' ? 'Low gear' : 'High gear'); $('#b-gear').classList.toggle('high', cfg.gear === 'high'); $('#b-lamps').setAttribute('aria-pressed', String(lamps > 0.5));
  if (cfg.data === 'yes') { const deg = (s) => Math.round(Math.abs(Math.asin(clamp(s, -1, 1))) / DEG), ground = KINDS[sim.ground_kind] ?? 'rock'; $('#data').innerHTML = `<dt>Speed</dt><dd>${(Math.hypot(sim.vel[0], sim.vel[2]) * 3.6).toFixed(1)} km/h</dd><dt>Battery</dt><dd class="${cell < 3.45 ? 'bad' : cell < 3.6 ? 'low' : ''}">${sim.volts.toFixed(1)} V</dd><dt>${nose < 0 ? 'Nose down' : 'Nose up'}</dt><dd>${deg(nose)}°</dd><dt>Side lean</dt><dd>${deg(side)}°</dd><dt>Ground</dt><dd>${ground[0].toUpperCase()}${ground.slice(1)}</dd>`; }
}

// ---- Camera --------------------------------------------------------------------------------
const truckPos = new THREE.Vector3(), aim = new THREE.Vector3(), chase = new THREE.Vector3(), tmp = new THREE.Vector3(), spotAt = new THREE.Vector3(), roofOf = new THREE.Vector3(), V_UP = new THREE.Vector3(0, 1, 0), V_RIGHT = new THREE.Vector3(1, 0, 0), tilt = new THREE.Quaternion();
let camSet = false, fov = 30, zoomBy = 1, spin = 3.75, tiltUp = 0.3;
// How high you look from: -1 is just above the ground, 1 is straight from above. `turned` is how far you looked around it.
let high = 0, turned = 0, around = 0, idle = 9, gazeX = 0, gazeY = 0, bearing = 0, ducked = false, hidden = 0, raise = 0, glance = 0;
const walker = new THREE.Vector2(0, -0.6), level = (usual) => usual + (high > 0 ? high * (1.45 - usual) : high * (usual - 0.05));
/** With the garage open you walk around the truck, also in the middle of a drive. */
const showing = () => !driving || (paused && !$('#garage').hidden);
// Drag the picture: sideways goes around the truck, up and down raises and lowers the camera. Two fingers or the wheel zoom.
const fingers = new Map(); let pinch = 0;
const view = $('#view'), apart = () => { const [a, b] = [...fingers.values()]; return Math.hypot(a[0] - b[0], a[1] - b[1]); };
view.addEventListener('pointerdown', (e) => { view.setPointerCapture(e.pointerId); fingers.set(e.pointerId, [e.clientX, e.clientY]); if (fingers.size === 2) pinch = apart(); });
view.addEventListener('pointermove', (e) => {
  const was = fingers.get(e.pointerId); if (!was) return; const dx = e.clientX - was[0], dy = e.clientY - was[1]; fingers.set(e.pointerId, [e.clientX, e.clientY]);
  if (fingers.size === 2) { const d = apart(); zoomBy = clamp(zoomBy * pinch / Math.max(d, 1), 0.4, 2.5); pinch = d; return; }
  if (showing()) { spin -= dx * 0.008; tiltUp = clamp(tiltUp + dy * 0.006, 0.06, 1.45); return; }
  idle = 0; if (cfg.cam === 'fpv') { turned = clamp(turned - dx * 0.005, -2.6, 2.6); gazeAt = clamp(gazeAt + dy * 0.004, -1.2, 1.2); return; }
  high = clamp(high + dy * 0.005, -1, 1); if (cfg.cam === 'pilot' && !ducked) around -= dx * 0.006; else turned -= dx * 0.006;
});
for (const k of ['pointerup', 'pointercancel']) view.addEventListener(k, (e) => fingers.delete(e.pointerId));
addEventListener('wheel', (e) => { if (e.target === view) zoomBy = clamp(zoomBy * Math.exp(e.deltaY * 0.001), 0.4, 2.5); }, { passive: true });
let gazeAt = 0; // up and down on board, by dragging

/** The right stick, or Q, E, Z and X. As in most games you push it to where you want to look: right turns the view
    right, so the camera swings to the left of the truck; up looks up, so the camera sinks. Setup can turn both around. */
function lookAround(dt) {
  const l = input.look, k = 1 - Math.exp(-dt * 12), on = driving && !paused, key = (a, b) => (input.down(a) ? 1 : 0) - (input.down(b) ? 1 : 0), x = on ? clamp(l.x * (cfg.flipX === 'yes' ? -1 : 1) + key('KeyE', 'KeyQ'), -1, 1) : 0, y = on ? clamp(l.y * (cfg.flipY === 'yes' ? -1 : 1) + key('KeyZ', 'KeyX'), -1, 1) : 0;
  gazeX += (x - gazeX) * k; gazeY += (y - gazeY) * k; if (Math.abs(gazeX) + Math.abs(gazeY) < 0.001) gazeX = gazeY = 0;
  if (l.centre) { turned = high = gazeAt = 0; zoomBy = 1; idle = 9; } idle = x || y || fingers.size ? 0 : idle + dt;
  const back = idle > 1.5 && Math.hypot(sim.vel[0], sim.vel[2]) > 0.12 ? Math.exp(-dt * 1.6) : 1; // what you looked at swings back once you drive on
  if (cfg.cam === 'fpv') { turned *= back; gazeAt *= back; return; }
  high = clamp(high - gazeY * dt * 1.1, -1, 1);
  if (cfg.cam === 'pilot' && !ducked) { around -= gazeX * dt * 2.2; return; }
  const a = turned - gazeX * dt * 2.8; turned = Math.atan2(Math.sin(a), Math.cos(a)) * back;
}
const EASY = 0.54, near = () => Math.cos(level(EASY)) / Math.cos(EASY); // from the side you usually look down at 31 degrees
/** A place to watch the truck from: `a` around it, `d` away at the usual height, `up` higher than you asked for; never inside a rock or a wall. */
function spotFrom(a, d, up, to) {
  const [x0, x1, z0, z1] = land().walk, e = level(EASY), k = near() * d, x = clamp(truckPos.x + Math.sin(a) * k, x0 + 0.1, x1 - 0.1), z = clamp(truckPos.z + Math.cos(a) * k, z0 + 0.1, z1 - 0.1), roof = land().outdoor ? 9 : 3.1;
  return to.set(x, Math.min(roof, Math.max(truckPos.y + 0.02 + Math.sin(e) * d * 1.13 + up, scenery.height(x, z) + 0.07 + 0.15 * clamp(high + 1, 0, 1))), z);
}
const sees = (from, all = true, slack = 0) => land().clear(from, roofOf.copy(truckPos).setY(truckPos.y + 0.06), slack) && (!all || land().clear(from, roofOf.setY(truckPos.y - 0.015), slack));
/** Finds the nearest place around the truck that you can see it from, down to its wheels if there is one. */
const findSpot = () => seek(true) || seek(false), standing = () => [Math.atan2(walker.x - truckPos.x, walker.y - truckPos.z), Math.hypot(walker.x - truckPos.x, walker.y - truckPos.z)], stepTo = (a, d) => walker.set(truckPos.x + Math.sin(a) * d, truckPos.z + Math.cos(a) * d);
function seek(all) {
  const [a] = standing();
  for (const up of [0, 0.45, 0.9]) for (let i = 0; i < 15; i++) { const b = a + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * 0.42; for (const d of [1.35, 1.05, 0.8]) if (sees(spotFrom(b, d, up, spotAt), all, all ? 0 : 2)) { stepTo(b, d); raise = up; return true; } }
  return false;
}
function watchIt(dt) {
  if (!camSet && !ducked) { walker.set(truckPos.x, truckPos.z + 1.3); raise = hidden = 0; if (!sees(spotFrom(0, 1.3, 0, spotAt)) && !findSpot()) { ducked = true; hidden = 1; } return; }
  glance += dt; if (glance < 0.1) return; const step = glance; glance = 0;
  if (ducked) { const w = [walker.x, walker.y, raise]; stepTo(bearing, 1.3); hidden = findSpot() ? hidden - step : 1; if (hidden <= 0) { ducked = false; hidden = 0; chase.copy(spotFrom(standing()[0], 1.3, raise, spotAt)); camSet = true; aim.copy(truckPos); } else { walker.set(w[0], w[1]); raise = w[2]; } return; }
  const [a, d] = standing();
  if (sees(spotFrom(a, d, raise, spotAt), true, 2)) { hidden = 0; if (raise > 0 && sees(spotFrom(a, d, raise - 0.15, spotAt))) raise = Math.max(0, raise - 0.03); if (d < 1.1 && sees(spotFrom(a, d + 0.05, raise, spotAt))) stepTo(a, d + 0.05); return; }
  hidden += step; if (hidden > 0.3 && !seek(true) && !sees(spotFrom(a, d, raise, spotAt), false, 3) && !seek(false)) { ducked = true; hidden = 1; camSet = false; }
}
function moveCamera(dt) {
  if (!land()) return; lookAround(dt); const show = showing(), onBoard = !show && cfg.cam === 'fpv', q = truck.root.quaternion;
  if (show) {
    camera.position.set(Math.sin(spin) * Math.cos(tiltUp), Math.sin(tiltUp), Math.cos(spin) * Math.cos(tiltUp)).multiplyScalar(0.6).add(truckPos); aim.copy(truckPos); aim.y += 0.02; fov = 30; camSet = false;
    camera.position.y = Math.max(camera.position.y, scenery.height(camera.position.x, camera.position.z) + 0.04);
  } else if (onBoard) {
    // Bolted to the truck, so it leans and shakes along with it. It never looks out from under the ground.
    around = 0; ducked = false; fov = cfg.fpvWide; const p = camera.position.fromArray(truck.mount).applyQuaternion(q).add(truck.root.position); p.y = Math.max(p.y, scenery.height(p.x, p.z, truckPos.y) + 0.012); aim.set(0, 0, -1).applyQuaternion(q).add(p); camSet = true;
  } else {
    // When rock hides it, you step aside or stretch; where nothing helps, the view drops in behind it until it is out again.
    if (cfg.cam === 'chase') ducked = false; else watchIt(dt);
    if (cfg.cam === 'chase' || ducked) {
      tmp.set(0, 0, 1).applyQuaternion(q).setY(0).normalize(); const want = Math.atan2(tmp.x, tmp.z), [wx0, wx1, wz0, wz1] = land().walk; if (!camSet) bearing = want;
      bearing += Math.atan2(Math.sin(want - bearing), Math.cos(want - bearing)) * (1 - Math.exp(-dt * 2.2)); turned += around; around = 0;
      // Go back from the truck until rock is in the way, and keep between floor and roof.
      const s = Math.sin(bearing + turned), c = Math.cos(bearing + turned), e = level(0.4), flat = Math.cos(e), steep = Math.sin(e), size = Math.max(0.94, spec.base / 0.07); tmp.copy(truckPos);
      for (let d = 0.06; d <= 0.65 * size; d += 0.03) {
        const x = truckPos.x + s * d * flat, z = truckPos.z + c * d * flat; if (x < wx0 + 0.04 || x > wx1 - 0.04 || z < wz0 + 0.04 || z > wz1 - 0.04) break; const roof = scenery.ceiling(x, z, tmp.y), want = Math.min(truckPos.y + 0.03 + d * steep, roof - 0.035), y = Math.max(want, scenery.height(x, z, tmp.y) + 0.035);
        if (d > 0.24 && (y > roof - 0.02 || y - want > 0.09 || !land().clear(spotAt.set(x, y, z), roofOf.copy(truckPos).setY(truckPos.y + 0.05), 3))) break; tmp.set(x, y, z);
      }
      if (camSet) chase.lerp(tmp, 1 - Math.exp(-dt * 7)); else chase.copy(tmp);
      tmp.set(truckPos.x - s * 0.06 * flat, truckPos.y, truckPos.z - c * 0.06 * flat); fov = 46;
    } else {
      // You walk along with it, a good step away.
      const [a0, d0] = standing(), a = a0 + around, d = clamp(d0, 0.78, 1.5); around = 0; stepTo(a, d); spotFrom(a, d, raise, tmp);
      if (camSet) chase.lerp(tmp, 1 - Math.exp(-dt * 5)); else chase.copy(tmp);
      tmp.copy(truckPos); const span = cfg.zoom === 'wide' ? 1.5 : cfg.zoom === 'close' ? 0.5 : 0.85, see = clamp(2 * Math.atan(span / 2 / chase.distanceTo(truckPos)) / DEG, 9, 48); fov = camSet ? fov + (see - fov) * (1 - Math.exp(-dt * 2.5)) : see;
    }
    camera.position.copy(chase); if (camSet) aim.lerp(tmp, 1 - Math.exp(-dt * 8)); else aim.copy(tmp); camSet = true;
  }
  // With the menu open, shift the picture so the truck stays in the free part of the screen.
  const w = innerWidth, h = innerHeight; if (!$('#menu').hidden && w > 700) camera.setViewOffset(w, h, -205, 0, w, h); else camera.clearViewOffset();
  camera.fov = clamp(fov * (show ? 1 : zoomBy) * (camera.aspect < 1 ? 1.35 : 1), 6, onBoard ? 115 : 80); camera.near = onBoard ? 0.006 : 0.05;
  if (onBoard) camera.quaternion.copy(q).multiply(tilt.setFromAxisAngle(V_UP, turned - gazeX * 2.4)).multiply(tilt.setFromAxisAngle(V_RIGHT, clamp(cfg.fpvCrawler * DEG + gazeAt + gazeY * 1.2, -1.4, 1.4))); else camera.lookAt(aim);
  camera.updateProjectionMatrix(); camera.updateMatrixWorld();
}
function resize() { renderer.setPixelRatio(Math.min(devicePixelRatio, { high: 2, medium: 1.5 }[cfg.detail] ?? 1)); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; }
addEventListener('resize', resize); resize();

/** The turret of the tank looks where you look, as fast as its servo turns, and no further than it can. */
function aimTurret(dt) {
  if (!truck || !('turret' in truck)) return; const want = clamp(showing() || cfg.cam === 'pilot' ? 0 : turned, -Math.PI / 2, Math.PI / 2), step = 4.5 * dt; truck.turret = (truck.turret || 0) + clamp(want - (truck.turret || 0), -step, step);
}

// ---- Main loop -----------------------------------------------------------------------------
let last = performance.now();
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min((now - last) / 1000, 0.1); last = now; const ch = input.read(dt), park = land(); radio.watch(); mapper.watch(!$('#menu').hidden && !$('#help').hidden && cfg.pad === 'own', now); menuPad.update(now, dt);
  if (!paused) { if (input.gear) shift(input.gear === 'toggle' ? undefined : input.gear); if (input.lamps) switchLamps(input.lamps); if (input.look.step) setSpeed(cfg.speed + input.look.step * 10); for (const b of input.look.pressed) if (!(b === 3 && input.gear) && !paused) PAD[b]?.(); for (const a of input.look.actions) if (!paused) OWN[a]?.(); }
  else if (!mapper.busy && !$('#go').disabled && (input.look.pressed.includes(9) || input.look.actions.includes('menu'))) begin();
  greet(); if (paused) players.watch();
  if (!park || !truck) return; // the map is still loading
  others.update(dt, cfg.map, truckPos);
  // Where the others are is only known a moment after you set off: whoever came last makes room at the start.
  if (ch.drive && !paused) waiting = 0; else if (waiting > 0 && driving && net.status === 'on' && others.seen) { waiting -= dt; if (others.under(sim.pos[0], sim.pos[2], net.me.id)) { const w = waiting; toStart(); waiting = w; } }
  // With others around, the world goes on while you are in the menu: they can still push you.
  if (paused && driving && net.status === 'on') { Object.assign(sim, { in_coll: 0, in_yaw: 0, in_roll: 0, in_pitch: 0 }); scenery.reach(sim); others.meet(sim); sim.advance(dt); }
  if (!paused) {
    others.meet(sim); Object.assign(sim, { in_coll: ch.coll, in_yaw: ch.yaw, in_roll: ch.roll, in_pitch: ch.pitch }); scenery.reach(sim); sim.advance(dt); drawHud(now, ch); if (input.source === 'touch' && $('#g-left').hidden) showTouch();
    if (input.source === 'touch') { $('#g-left i').style.top = `${50 - ch.drive * 40}%`; $('#g-right i').style.left = `${50 + ch.steer * 40}%`; }
  }
  truckPos.fromArray(sim.pos); truck.root.quaternion.fromArray(sim.quat); truck.root.position.copy(truckPos).add(V_DOWN.set(0, sunk, 0).applyQuaternion(truck.root.quaternion)); aimTurret(dt); truck.update(sim, paused ? 0 : dt); truck.root.updateMatrixWorld();
  moveCamera(dt); others.names(camera, !showing()); others.leave(park.life.guests); scenery.update(camera, truckPos, 0, sim, dt);
  audio.update(sim, dt, { camera, onBoard: driving && !showing() && cfg.cam === 'fpv', paused, park, ceiling: scenery.ceiling, lamps: lights.intensity > 9, tyre: spec.sim.v_belt || spec.tyre, free: spec.sim.v_free, travel: spec.sim.v_travel, cells: spec.cells, tracks: !!spec.tracked }); audio.others(others.sounds(park.life), camera, paused);
  // The lights come on by themselves in the dark, until you switch them yourself.
  const dark = park.lightAt(truckPos.x, truckPos.z), under = scenery.ceiling(truckPos.x, truckPos.z, truckPos.y) < 9, on = cfg.lamps === 'on' || (cfg.lamps !== 'off' && dark < (under ? 0.5 : 0.22) * (lamps > 0.5 ? 1.35 : 1));
  lamps += ((on ? 1 : 0) - lamps) * (1 - Math.exp(-dt * 14)); if (lamps < 0.004) lamps = 0; lights.intensity = lamps * (park.outdoor ? 8 : 18) * (truck.bright ?? 1); lights.shadow.autoUpdate = lamps > 0; truck.lens.emissiveIntensity = lamps * 9; park.headlights(on);
  if (driving && net.status === 'on') net.send({ pos: sim.pos, quat: sim.quat, vel: sim.vel, omega: sim.omega, front_y: sim.front_y, rear_y: sim.rear_y, front_tilt: sim.front_tilt, rear_tilt: sim.rear_tilt, steer: sim.steer, wheel: sim.wheel, wheel_angle: sim.wheel_angle, wheel_l: sim.wheel_l ?? 0, wheel_r: sim.wheel_r ?? 0, angle_l: sim.angle_l ?? 0, angle_r: sim.angle_r ?? 0, throttle: sim.throttle, turret: truck.turret ?? 0, flags: (on ? LAMPS : 0) | (paused ? AWAY : 0) }, now);
  if (park.life.dirt.mud !== dirt.mud) Object.assign(park.life.dirt, dirt);
  park.nudge(truckPos); park.water.update(sim, truck.wheels, dt, !paused, spec.tyre); if (park.drowned && !paused) { sim.in_right = 1; audio.drown(); note('Too deep: the electronics got wet. Set back.'); }
  park.life.update(sim, truck.root, truck.wheels, dt, !paused, scenery.height); park.splash.update(sim, truck.root, dt, !paused, park.height, dirt.wet.value);
  if (park.splash.rained) { const wash = Math.exp(-dt / 0.7); dirt.wet.value = 1; dirt.mud.value *= wash; dirt.dust.value *= wash; }
  fx.render(scene, camera, { sun: scenery.sun, film: true, haze: park.outdoor ? 0.006 : 0.05, reach: 0.075, focus: camera.position.distanceTo(truckPos), room: 0.13, lens: 0 }, dt);
}

// ---- Menu ----------------------------------------------------------------------------------
for (const b of document.querySelectorAll('nav button')) b.onclick = () => { for (const o of document.querySelectorAll('nav button')) o.setAttribute('aria-selected', String(o === b)); for (const s of document.querySelectorAll('#menu section')) s.hidden = s.id !== b.dataset.tab; };
const cards = {}, card = (pre) => (cards[pre] ??= hasAsset(`${pre}_card.webp`) ? getAsset(`${pre}_card.webp`).then((b) => `url(${URL.createObjectURL(b)})`) : Promise.resolve(''));
function drawDrive() {
  $('#drive').replaceChildren(...Object.entries(SITES).map(([key, s]) => { const b = el('button', { className: 'map', onclick: () => pickMap(key) }, el('span', {}, el('b', { textContent: s.name }), el('small', { textContent: s.note }))); b.setAttribute('aria-pressed', String(key === cfg.map)); card(s.pre).then((u) => { b.style.backgroundImage = u; }); return b; }));
  $('#go').textContent = driving ? 'Continue' : 'Drive';
}
function pickMap(key) { if (key === cfg.map && land()) return; cfg.map = key; save(); tellAll(); driving = false; drawDrive(); loading = loadMap(); }
const DETAIL = { high: 1, medium: 0.6, low: 0 };
function setDetail() { fx.setLevel(cfg.detail); scenery.back.hdr.value = cfg.detail === 'low' ? 0 : 1; scenery.setDetail(DETAIL[cfg.detail] ?? 1, cfg.detail); }
async function loadMap() {
  const key = cfg.map; $('#load').hidden = false; $('#load').textContent = `Loading ${SITES[key].name}…`; $('#go').disabled = true;
  try { if (!(await scenery.load(key)) || key !== cfg.map) return; setDetail(); lightUp(); land().fit({ grips: spec.grips, depth: spec.depth, tyre: spec.tyre, half: spec.sim.v_row, base: spec.base, track: spec.track, tracked: !!spec.tracked, roll: spec.sim.v_belt }); dirt.wet.value = dirt.mud.value = 0; dirt.dust.value = 0.12; toStart(); $('#load').hidden = true; $('#go').disabled = false; }
  catch (e) { if (key === cfg.map) $('#load').textContent = `The map did not load: ${e.message}`; console.error(e); }
}

const row = (label, control, small, more = '') => el('div', { className: `row ${more}` }, el('label', { htmlFor: control.id, textContent: label }), control, small ? el('small', { textContent: small }) : null);
function chooser(id, label, options, value, small, change) { const s = el('select', { id }, ...Object.entries(options).map(([v, t]) => el('option', { value: v, textContent: t, selected: String(value) === v }))); s.onchange = () => change(s.value); return row(label, s, small); }
function drawGarage() {
  const g = $('#garage'), at = g.scrollTop, build = buildOf(), usual = DEFAULT_BUILD(cfg.truck), v = VEHICLES[cfg.truck], full = specOf(cfg.truck, build);
  const put = (key, value) => { cfg.builds[cfg.truck] = { ...cfg.builds[cfg.truck], [key]: value }; save(); refit(); drawGarage(); };
  const looks = [], parts = [], extras = [];
  for (const [key, p] of Object.entries(looksFor(cfg.truck))) looks.push(p.list ? chooser(`g-${key}`, p.label, Object.fromEntries(Object.entries(p.options).map(([id, o]) => [id, o.label])), build[key], null, (x) => put(key, x)) : el('div', { className: 'row' }, el('span', { textContent: p.label }), el('div', { className: 'swatches', role: 'group', ariaLabel: p.label }, ...Object.entries(p.options).map(([id, o]) => { const b = el('button', { title: o.label, ariaLabel: o.label, onclick: () => put(key, id) }); b.style.background = o.color; b.setAttribute('aria-pressed', String(build[key] === id)); return b; }))));
  for (const [key, p] of Object.entries(PARTS)) {
    if (!(key in usual)) continue; const words = (id) => partText(key, id, cfg.truck);
    if ('yes' in p.options) { const c = el('input', { type: 'checkbox', id: `g-${key}`, checked: build[key] === 'yes' || build[key] === true, onchange: () => put(key, c.checked ? 'yes' : 'no') }); extras.push(row(p.label, c, words('yes').about, 'check')); }
    else parts.push(chooser(`g-${key}`, p.label, Object.fromEntries(Object.keys(p.options).map((id) => [id, words(id).label])), build[key], words(build[key])?.about, (x) => put(key, x)));
  }
  g.replaceChildren(...Object.entries(VEHICLES).map(([id, q]) => { const b = el('button', { className: 'truck', onclick: () => { if (id === cfg.truck) return; cfg.truck = id; save(); refit(); drawGarage(); } }, el('b', { textContent: q.name }), el('small', { textContent: q.about })); b.setAttribute('aria-pressed', String(id === cfg.truck)); return b; }),
    el('dl', { id: 'facts' }, ...[['Top speed', `${(full.topSpeed * 3.6 * GEARS.high).toFixed(1)} km/h`], ['Weight', `${Math.round(full.mass)} g`], ['Tips over at', `${Math.round(Math.atan(full.track * 1000 / full.cg) / DEG)}°`]].flatMap(([k, x]) => [el('dt', { textContent: k }), el('dd', { textContent: x })])),
    el('h2', { textContent: 'Colours' }), ...looks, el('h2', { textContent: 'Parts' }), ...parts, ...(extras.length ? [el('h2', { textContent: 'Extras' }), ...extras] : []),
    el('button', { textContent: `Back to the standard ${v.name.toLowerCase()}`, style: 'width:100%;margin-top:18px', onclick: () => { delete cfg.builds[cfg.truck]; save(); refit(); drawGarage(); } }));
  g.scrollTop = at;
}
function drawSetup() {
  const s = $('#setup'), at = s.scrollTop, all = [], put = (k, v, then) => { cfg[k] = v; save(); applySettings(); then?.(); };
  const pick = (key, label, options, small, then) => all.push(chooser(`c-${key}`, label, options, cfg[key], small, (v) => put(key, v, then)));
  const slide = (key, label, min, max, step, unit, small) => { const out = el('output', { textContent: `${cfg[key]}${unit}` }), r = el('input', { type: 'range', id: `c-${key}`, min, max, step, value: cfg[key] }); r.oninput = () => { put(key, +r.value); out.textContent = `${cfg[key]}${unit}`; }; const line = row(label, r, small); line.firstChild.append(out); all.push(line); };
  const tick = (key, label) => { const c = el('input', { type: 'checkbox', id: `c-${key}`, checked: cfg[key] === 'yes', onchange: () => put(key, c.checked ? 'yes' : 'no') }); all.push(row(label, c, null, 'check')); };
  const head = (t) => all.push(el('h2', { textContent: t }));
  head('Driving');
  pick('gear', 'Gear', { low: 'Low: slow and strong', high: 'High: fast' });
  slide('speed', 'Speed', 20, 200, 5, '%', 'How fast the motor turns; it pulls as hard either way.');
  slide('steerMax', 'Steering angle', 20, 45, 1, '°'); slide('cexpo', 'Throttle expo', 0, 80, 5, '%', 'More makes the middle of the stick gentler.');
  pick('grip', 'Ground', { 1.05: 'Dry', 0.8: 'Dusty', 0.6: 'Wet' }, 'Dusty and wet ground need gentler throttle and better lines.');
  pick('endless', 'Battery', { no: 'Runs down', yes: 'Never empty' });
  pick('drive', 'Throttle on your radio', { right: 'Right stick, up and down', left: 'Left stick, up and down', look: 'Left stick drives, right looks' }, 'For a radio you set up under Radio. A gamepad has its own layouts, below.');
  head('Controller');
  { const was = cfg.pad; pick('pad', 'Layout', CHOICES, 'Controls shows what every button does, and lets you map them yourself.', () => { if (cfg.pad === 'own') mapper.begin(was); drawHelp(); drawSetup(); }); }
  tick('flipX', 'Invert camera left and right'); tick('flipY', 'Invert camera up and down');
  head('View');
  pick('cam', 'Camera', VIEWS, null, () => { camSet = false; });
  pick('lamps', 'Lights', { auto: 'On by themselves in the dark', on: 'On', off: 'Off' });
  slide('fpvCrawler', 'Bonnet camera tilt', -20, 40, 1, '°'); slide('fpvWide', 'Bonnet field of view', 50, 110, 5, '°');
  pick('zoom', 'Zoom beside it', { auto: 'Automatic', wide: 'Wide', close: 'Close' }); pick('data', 'Truck data', { yes: 'Shown', no: 'Hidden' });
  pick('buttons', 'Buttons on screen', { icons: 'With icons', plain: 'Without icons', no: 'Hidden' }, 'The icons show which button or key does the same. Hidden also hides the speed slider; on a touch screen the buttons always stay.');
  pick('detail', 'Detail', { high: 'High', medium: 'Medium', low: 'Low' }, 'Lower this if the picture stutters.', () => { resize(); setDetail(); });
  head('Sound'); slide('volume', 'Volume', 0, 100, 5, '%'); slide('engine', 'Motor and steering', 0, 100, 5, '%'); slide('around', 'Surroundings', 0, 100, 5, '%');
  head('Credits'); all.push(el('p', { textContent: CREDIT }), el('p', { textContent: 'The cage and panels of the rock buggy are “SCX24 Buggy” by 1_24Buddy on Printables (printables.com/model/1156782), CC BY 4.0, simplified and scaled.', style: 'margin-top:8px' })); s.replaceChildren(...all); s.scrollTop = at;
}
function drawHelp() {
  const table = (rows) => el('table', {}, el('tbody', {}, ...rows.map(([k, v]) => el('tr', {}, el('td', { textContent: k }), el('td', { textContent: v })))));
  const help = $('#help'), at = help.scrollTop; help.replaceChildren(
    el('h2', { textContent: 'Controller' }), el('div', { className: 'tabs', role: 'group', ariaLabel: 'Controller layout' }, ...Object.entries(CHOICES).map(([k, v]) => { const b = el('button', { textContent: v, onclick: () => { if (k === 'own' && cfg.pad !== 'own') mapper.begin(cfg.pad); cfg.pad = k; save(); applySettings(); drawHelp(); drawSetup(); } }); b.setAttribute('aria-pressed', String(cfg.pad === k)); return b; })),
    ...(cfg.pad === 'own' ? [mapper.draw()] : [el('p', { textContent: LAYOUTS[cfg.pad].about }), el('div', { className: 'pad', innerHTML: padPicture(cfg.pad) }), el('p', { textContent: 'Is a button in the wrong place, or does the controller do nothing? Choose Your own and map it yourself.' })]),
    el('h2', { textContent: 'Keyboard and mouse' }), table([['W, S or up, down', 'Forward, back'], ['A, D or left, right', 'Steering'], ['Shift', 'Slower'], ['G', 'Low or high gear'], ['L', 'Lights'], ['C', 'Change view'], ['Space', 'Pick it up'], ['[ and ]', 'Slower or faster motor'], ['Drag the picture', 'Camera: around, up and down'], ['Q, E', 'Camera around'], ['Z, X', 'Camera down, up'], ['Mouse wheel', 'Zoom'], ['R', 'Restart'], ['Esc', 'Menu']]),
    el('h2', { textContent: 'Touch' }), el('p', { textContent: 'Left pad drives, right pad steers. Drag the picture to move the camera around, up and down; pinch to zoom.' })); help.scrollTop = at;
}
const radio = radioTab(input, {
  sticks: [['coll', 'Push the left stick all the way up'], ['yaw', 'Push the left stick all the way right'], ['pitch', 'Push the right stick all the way up'], ['roll', 'Push the right stick all the way right']], middle: 'Put both sticks in the middle. Then press Next.',
  ready: (p, name) => (mapper.map(p) ? `${name}: your own buttons` : p.mapping === 'standard' ? null : `${name}: map it under Controls, Your own`),
  switches: [['Flip the switch you want for high gear. Skip this to use the G key.', (w) => w.detectSwitch('gear')], ['Flip the switch you want for the lights. Skip this to use the L key.', (w) => w.detectSwitch('lamps')]],
});

applySettings(); fullScreen((t) => { if (!paused) note(t); }); assemble(); showSpeed(); drawDrive(); drawGarage(); drawSetup(); drawHelp(); radio.draw(); players.draw(); showTouch(); if (cfg.online === 'yes') join();
loading = loadMap(); requestAnimationFrame(frame);
window.s1 = { sim, scenery, renderer, scene, cfg, camera, audio, input, begin, standAt, refit, pickMap, applySettings, setHigh(v) { high = v; }, look(a, t, z = 0) { spin = a; tiltUp = t; zoomBy = z || 1; }, drawGarage, net, others, join, leave, standNear, get truck() { return truck; }, get spec() { return spec; }, get loading() { return loading; } };
