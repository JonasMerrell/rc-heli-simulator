import * as THREE from 'three';
import { loadCore } from './core.js';
import { buildHeli } from './model.js';
import { buildPlane } from './plane.js';
import { buildFx } from './fx.js';
import { buildScenery, SITES, EYE, CREDIT } from './scenery.js';
import { createAudio } from './audio.js';
import { createInput } from './input.js';
import { $, el, getAsset, load, store, fullScreen, radioTab } from './page.js';

// The flight simulator. The rock crawler has a page of its own, drive.js.
const APP = 's1sim', DEG = Math.PI / 180;

// ---- Settings ------------------------------------------------------------------------------
const DEFAULTS = {
  craft: 'heli', rollRate: 600, pitchRate: 320, throwRud: 28, pexpo: 30,
  site: 'field', color: 'green', mode: '2', fly: 'attitude', curve: 'learn', rpm: '3800', angle: 35, rate: 300, yaw: 240,
  fpvHeli: 10, fpvPlane: 5, fpvWide: 80, expo: 25, wind: 0, windDir: 60, gust: 30, zoom: 'auto', cam: 'pilot', lens: 'soft', volume: 60, endless: 'no', data: 'yes', detail: 'high', shapes: 'no',
};
const cfg = load(`${APP}.settings`, DEFAULTS);
if (cfg.craft !== 'plane') cfg.craft = 'heli';
// Settings saved by an earlier version may name a site that no longer exists.
cfg.site = { suburban_garden: 'garden', small_hangar_01: 'hangar' }[cfg.site] ?? (SITES[cfg.site] ? cfg.site : 'field');
const record = load(`${APP}.lessons`, {});

const LESSONS = {
  1: { t: 'Height only', d: 'You fly the collective. The instructor holds position and heading.', task: 'Bring it to the ring and hold it there' },
  2: { t: 'Tail only', d: 'You fly the rudder: turn the nose and stop it where you want it.', task: 'Point the nose along the arrow and hold it' },
  3: { t: 'Cyclic only', d: 'You fly the right stick: stop the drift, then move and stop again.', task: 'Stay inside the ring' },
  4: { t: 'Tail-in hover', d: 'All four channels, 30 seconds inside the ring.', task: 'Hover inside the ring, tail towards you' },
  5: { t: 'Take off and land', d: 'Spool up, lift off cleanly, hover, set it back on the mat.', task: ['Lift off and hover in the ring', 'Land gently on the mat'] },
  6: { t: 'Tail-in box', d: 'Fly a square, stopping at each corner.', task: 'Fly to the ring and stop in it' },
  7: { t: 'Side-in, nose left', d: 'Forward and back now move it left and right.', task: 'Hover inside the ring, nose to the left' },
  8: { t: 'Side-in, nose right', d: 'The same from the other side.', task: 'Hover inside the ring, nose to the right' },
  9: { t: 'Nose-in hover', d: 'Left and right are reversed when it faces you.', task: 'Hover inside the ring, nose towards you' },
  10: { t: 'Oval circuit', d: 'Forward flight, turning with cyclic and rudder together.', task: 'Fly through the rings, nose first' },
  11: { t: 'Figure eight', d: 'Turns in both directions, always crossing in front of you.', task: 'Fly through the rings, nose first' },
  12: { t: 'Motor off, low hover', d: 'Throttle hold at half a metre, then cushion the landing.', task: 'Hit throttle hold, then use the last of the rotor speed to land softly' },
  13: { t: 'Upside down: height', d: 'Collective works backwards: stick down climbs. The instructor holds the rest.', task: 'Stick down to climb, up to sink. Bring it to the ring' },
  14: { t: 'Upside down: cyclic', d: 'Forward and back are swapped, left and right are not.', task: 'Pull back to go forward, push to come back. Stay inside the ring' },
  15: { t: 'Upside down: tail', d: 'The rudder turns the nose the other way.', task: 'Rudder left turns the nose right. Point it along the arrow' },
  16: { t: 'Inverted hover', d: 'All four channels, 20 seconds upside down.', task: 'Hover inside the ring, upside down, tail towards you' },
  17: { t: 'Flip over and back', d: 'Half a roll to inverted, hold it, half a roll back. Three times.', task: ['Climb a little, roll half way over, then stick down to hold it there', 'Roll half way back, then stick up to hold it there'] },
  18: { t: 'Inverted circuit', d: 'Fly the oval upside down.', task: 'Fly through the rings upside down' },
  // Tiny Twig lessons, numbered as in sim/lessons.blood.
  21: { t: 'Turns only', d: 'You steer with the ailerons. The instructor keeps height and speed.', task: 'Bank gently and fly through the circle' },
  22: { t: 'Turns and height', d: 'You add the elevator. A little up in every turn stops it sinking.', task: 'Fly through the circle' },
  23: { t: 'Left-hand circuits', d: 'All the controls, turning left around the field.', task: 'Fly the circuit through the circles' },
  24: { t: 'Right-hand circuits', d: 'The same the other way round.', task: 'Fly the circuit through the circles' },
  25: { t: 'Figure eight', d: 'Left and right turns, with the plane coming towards you half the time.', task: 'Fly the eight through the circles' },
  26: { t: 'Take off', d: 'Roll along the strip into the wind, climb out, fly half a circuit.', task: ['Full throttle, steer with the rudder, lift off gently and climb to 8 m', 'Turn through the circle', 'Turn through the circle', 'Turn through the circle'] },
  27: { t: 'Landing', d: 'Fly a circuit, come down along the strip and stop between the cones.', task: 'Land along the strip and stop between the cones' },
  28: { t: 'Motor-off landing', d: 'Cut the motor at 18 m and glide it in. It loses about 1 m for every 6 m it flies.', task: 'Cut the throttle, glide to the strip and stop between the cones' },
  29: { t: 'Upside down: elevator', d: 'It starts on its back. Push to hold it up. The instructor steers.', task: 'Push the stick to climb, ease off to sink. Fly through the circles' },
  30: { t: 'Upside down: turns', d: 'You add the ailerons. They still bank it the way you push them.', task: 'Bank gently, push a little more in the turn, fly through the circle' },
  31: { t: 'Roll over and back', d: 'Half a roll to inverted, hold it two seconds, roll back. Three times.', task: ['Nose up a little, roll half way over, then push to hold it level', 'Roll half way back and let go of the push'] },
  32: { t: 'Inverted circuit', d: 'All the controls, upside down, turning left around the field.', task: 'Fly the circuit upside down through the circles' },
};
const FLEET = {
  heli: { name: 'S1 Legend', groups: [['One stick at a time', [1, 2, 3]], ['Hovering', [4, 5, 6]], ['Orientation', [7, 8, 9]], ['Flying', [10, 11, 12]], ['Upside down', [13, 14, 15, 16, 17, 18], 'These switch to 3D mode and 3D collective by themselves, whatever Setup says. Learn them here before you try it on the real one.']] },
  plane: { name: 'Tiny Twig', groups: [['Learning to steer', [21, 22]], ['Circuits', [23, 24, 25]], ['Up and down', [26, 27, 28]], ['Upside down', [29, 30, 31, 32], 'Up elevator points at the ground when it is on its back. If you get lost, roll it upright first, then pull.']] },
};
const ORDER = { heli: FLEET.heli.groups.flatMap((g) => g[1]), plane: FLEET.plane.groups.flatMap((g) => g[1]) };
const isPlane = () => cfg.craft === 'plane';
// The S1 cannot fly upside down in attitude mode or on the learning curve.
const needs3D = () => lesson >= 13 && lesson <= 18;
// The Tiny Twig needs room, so it always flies at the field.
const siteKey = () => (isPlane() ? 'field' : cfg.site);
const CRASHES = {
  1: ['Blades hit the ground', 'If it starts to tip near the ground, hit throttle hold. Adding collective makes it worse.'],
  2: ['Hard landing', 'Add a little collective just before touchdown to stop the sink.'],
  3: ['It hit the ground body first', 'Hit throttle hold as soon as a crash is certain. It saves the gears and servos.'],
  4: ['Tail strike', 'The tail sits low on the S1. Level it before it touches, and don’t land moving backwards.'],
  5: ['It hit something solid', 'Keep it close, 3 to 6 metres away, so you can see which way it points and how much room it has.'],
  6: ['Too close to you', 'Keep at least 3 metres between you and it. Those blades turn at about 58 m/s at the tip.'],
  11: ['Into the leaves', 'From where you stand, distance is hard to judge. Stay well in front of anything green.'],
  12: ['Out of range', 'It flew too far away to control. Turn back while you can still see which way it points.'],
  13: ['The blades hit something', 'The rotor reaches 14 cm out on every side. Leave at least a metre to walls and beams.'],
  7: ['Nosed in', 'Close the throttle before anything touches, and hold a little up elevator as it settles.'],
  8: ['A wingtip hit the ground', 'Level the wings before you are low. Below 3 metres, keep turns very shallow.'],
  9: ['Landing gear torn off', 'Round out half a metre up: ease in up elevator so it sinks slowly.'],
  10: ['It hit the ground body first', 'Too slow and too steep. Keep some speed until you are just above the grass.'],
};
const PLANE_CRASHES = {
  5: ['It hit something solid', 'Look past the plane, at where it is going, and start each turn early.'],
  11: ['Flew into the trees', 'Start each turn early. The trees stand about 70 metres away on every side.'],
  6: ['Too close to you', 'Keep it on the far side of the strip. Never fly towards yourself or over your head.'],
};

// ---- World ---------------------------------------------------------------------------------
const layout = JSON.parse($('#layout').textContent);
const sim = await getAsset('heli.wasm').then((b) => b.arrayBuffer()).then((b) => loadCore(b, layout));
await Promise.all([document.fonts.load('600 20px "Barlow Semi Condensed"'), document.fonts.load('400 20px "Barlow Semi Condensed"')]).catch(() => {});

const renderer = new THREE.WebGLRenderer({ canvas: $('#view'), antialias: true, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.CustomToneMapping;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, 1, 0.05, 400);
camera.position.set(0, EYE, 0);
const fx = buildFx(renderer), scenery = await buildScenery(scene, renderer, getAsset, fx.shared);
const models = { heli: buildHeli(), plane: buildPlane() };
let heli = models[cfg.craft]; // the aircraft being flown
scene.add(...Object.values(models).map((m) => m.root));
for (const m of Object.values(models)) scenery.craftLayer(m.root);
const audio = createAudio(), input = createInput();

// The lesson marker: a ring to fly to, a pole that shows where it stands, and a heading arrow.
const marker = new THREE.Group(); scene.add(marker);
const line = (o = 0.95) => new THREE.MeshBasicMaterial({ color: '#fff', transparent: true, opacity: o, depthWrite: false, toneMapped: false });
const ringMat = line(), poleMat = line(0.4), nextMat = line(0.3);
const flat = new THREE.Quaternion(), V_UP = new THREE.Vector3(0, 1, 0);
const ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.005, 8, 96).rotateX(Math.PI / 2), ringMat);
const foot = new THREE.Mesh(new THREE.RingGeometry(0.985, 1, 96).rotateX(-Math.PI / 2), poleMat);
const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 1, 6), poleMat);
const arrow = new THREE.Mesh(new THREE.ConeGeometry(0.035, 0.14, 4).rotateX(-Math.PI / 2), ringMat);
const nextRing = new THREE.Mesh(ring.geometry, nextMat);
marker.add(ring, foot, pole, arrow, nextRing);

// ---- Flying --------------------------------------------------------------------------------
let lesson = 0, flying = false, paused = true, hold = true, seenCrash = 0, seenDone = 0, prevContacts = 4, stepShown = -1, airborneStart = false, resetAt = 0, arming = false;

function applySettings() {
  const full = cfg.curve === '3d' || needs3D(), site = SITES[siteKey()];
  Object.assign(sim, {
    cfg_attitude: cfg.fly === 'attitude' && !needs3D() ? 1 : 0, cfg_rpm: +cfg.rpm,
    cfg_pitch_lo: (full ? -11.5 : -3) * DEG, cfg_pitch_mid: (full ? 0 : 5.5) * DEG, cfg_pitch_hi: 11.5 * DEG,
    cfg_rate: cfg.rate * DEG, cfg_yaw_rate: cfg.yaw * DEG, cfg_angle: cfg.angle * DEG, cfg_expo: (isPlane() ? cfg.pexpo : cfg.expo) / 100,
    cfg_plane: isPlane() ? 1 : 0, cfg_roll_rate: cfg.rollRate * DEG, cfg_pitch_rate: cfg.pitchRate * DEG, cfg_throw: cfg.throwRud * DEG,
    cfg_wind: site.indoor ? 0 : +cfg.wind, cfg_wind_dir: -cfg.windDir * DEG, cfg_gust: cfg.gust / 100,
    cfg_ceiling: site.ceiling, cfg_limit: site.limit, cfg_endless: cfg.endless === 'yes' ? 1 : 0,
  });
  audio.volume = cfg.volume / 100;
}

function begin(id, airborne = false) {
  lesson = id; airborneStart = airborne; flying = true; paused = false; resetAt = 0;
  applySettings();
  const inAir = airborne || (id > 0 && id !== 5 && id !== 26);
  hold = !inAir;
  // Like a real speed controller, the plane's motor only arms once the throttle has been closed.
  arming = isPlane() && !inAir;
  sim.in_hold = hold ? 1 : 0;
  sim.start(id, airborne);
  input.resetCollective(inAir ? sim.hover_stick : -1);
  seenCrash = seenDone = 0; stepShown = -1; prevContacts = inAir ? 0 : 4;
  $('#menu').hidden = true; $('#result').hidden = true; $('#hud').hidden = false;
  $('#data').hidden = cfg.data !== 'yes';
  showTouch();
  audio.start();
  aim.copy(heliPos.fromArray(sim.pos)); camSet = false;
}
function openMenu() { paused = true; $('#menu').hidden = false; $('#result').hidden = true; $('#hud').hidden = true; showTouch(); drawFly(); }
function resume() { if (!flying) return; applySettings(); paused = false; $('#menu').hidden = true; $('#hud').hidden = false; $('#data').hidden = cfg.data !== 'yes'; showTouch(); if (sim.crash || sim.done) begin(lesson, airborneStart); }
function setHold(on) { if (hold && !on && sim.contacts > 1 && sim.in_coll > (isPlane() ? -0.85 : 0.1)) { note(isPlane() ? 'Close the throttle first' : 'Lower the collective before you release throttle hold'); return; } hold = on; arming = false; }
let noteText = '', noteUntil = 0;
function note(t) { noteText = t; noteUntil = performance.now() + 2500; }

function result(title, text, again, next) {
  const r = $('#result'); r.hidden = false;
  r.querySelector('h2').textContent = title; r.querySelector('p').textContent = text;
  $('#r-again').textContent = again; $('#r-next').textContent = next.label; $('#r-next').onclick = next.run;
}
$('#r-again').onclick = () => begin(lesson, airborneStart);
$('#b-hold').onclick = () => setHold(!hold);
$('#b-reset').onclick = () => begin(lesson, airborneStart);
$('#b-menu').onclick = openMenu;
/** Goes on to the next camera: standing still, behind it, on board. */
const VIEWS = ['pilot', 'chase', 'fpv'];
function nextView() {
  cfg.cam = VIEWS[(VIEWS.indexOf(cfg.cam) + 1) % 3]; store(`${APP}.settings`, cfg); camSet = false; drawSetup();
  note({ pilot: 'Pilot view', chase: 'Chase view', fpv: 'FPV: the camera on board' }[cfg.cam]);
}
$('#b-view').onclick = (e) => { nextView(); e.currentTarget.blur(); };

addEventListener('keydown', (e) => {
  if (e.repeat || e.target.closest?.('input,select')) return;
  if (e.code === 'Escape') { if (paused) resume(); else openMenu(); }
  if (paused) return;
  if (e.code === 'Space') { e.preventDefault(); setHold(!hold); }
  if (e.code === 'KeyR' || (e.code === 'Enter' && !$('#result').hidden && document.activeElement?.tagName !== 'BUTTON')) begin(lesson, airborneStart);
  if (e.code === 'KeyC') nextView();
  if (e.code === 'KeyM' && !isPlane() && needs3D()) note('This lesson needs 3D mode');
  else if (e.code === 'KeyM' && !isPlane()) { cfg.fly = cfg.fly === 'attitude' ? '3d' : 'attitude'; store(`${APP}.settings`, cfg); applySettings(); note(cfg.fly === 'attitude' ? 'Attitude mode: it levels itself' : '3D mode: it stays where you put it'); }
});
let zoomBy = 1;
addEventListener('wheel', (e) => { if (!paused) zoomBy = Math.max(0.4, Math.min(2.5, zoomBy * Math.exp(e.deltaY * 0.001))); }, { passive: true });
document.addEventListener('visibilitychange', () => { if (document.hidden && !paused) openMenu(); });

// ---- Touch sticks --------------------------------------------------------------------------
const isTouch = matchMedia('(pointer: coarse)').matches;
if (isTouch) input.source = 'touch';
function showTouch() {
  const on = input.source === 'touch' && !paused;
  document.body.classList.toggle('touch', input.source === 'touch');
  $('#g-left').hidden = $('#g-right').hidden = !on;
}
const GIMBALS = () => cfg.mode === '1' ? { left: ['yaw', 'pitch'], right: ['roll', 'coll'] } : { left: ['yaw', 'coll'], right: ['roll', 'pitch'] };
for (const side of ['left', 'right']) {
  const el = $(`#g-${side}`);
  const move = (e) => {
    const r = el.getBoundingClientRect(), [cx, cy] = GIMBALS()[side];
    input.touch[cx] = Math.max(-1, Math.min(1, ((e.clientX - r.left) / r.width * 2 - 1) * 1.25));
    input.touch[cy] = Math.max(-1, Math.min(1, -((e.clientY - r.top) / r.height * 2 - 1) * 1.25));
    input.touch.none = 0;
  };
  el.addEventListener('pointerdown', (e) => { input.source = 'touch'; el.setPointerCapture(e.pointerId); move(e); });
  el.addEventListener('pointermove', (e) => { if (el.hasPointerCapture(e.pointerId)) move(e); });
  const up = () => { for (const c of GIMBALS()[side]) if (c !== 'coll') input.touch[c] = 0; };
  el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
}

fullScreen((t) => { if (!paused) note(t); });

// ---- HUD -----------------------------------------------------------------------------------
const sticks = $('#sticks').getContext('2d');
function drawSticks(ch) {
  const g = sticks; g.clearRect(0, 0, 440, 210);
  const map = GIMBALS(), waiting = sim.handover > 0.5;
  for (const [i, side] of ['left', 'right'].entries()) {
    const x0 = 10 + i * 220, S = 190, [cx, cy] = map[side], X = (v) => x0 + S / 2 + v * 80, Y = (v) => 10 + S / 2 - v * 80;
    g.fillStyle = 'rgba(18,23,20,.55)'; g.beginPath(); g.roundRect(x0, 10, S, S, 22); g.fill();
    g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 2; g.beginPath(); g.moveTo(X(-1), Y(0)); g.lineTo(X(1), Y(0)); g.moveTo(X(0), Y(-1)); g.lineTo(X(0), Y(1)); g.stroke();
    if (waiting) {
      const hy = cy === 'coll' && !sim.auto_coll ? sim.hover_stick : cy === 'pitch' && isPlane() && !sim.auto_pitch && lesson > 28 ? sim.hover_pitch : 0;
      g.strokeStyle = '#ffb020'; g.lineWidth = 5; g.beginPath(); g.arc(X(0), Y(hy), 22, 0, 7); g.stroke();
    }
    g.fillStyle = waiting ? '#ffb020' : '#f1f4ec'; g.beginPath(); g.arc(X(ch[cx] ?? 0), Y(ch[cy] ?? 0), 13, 0, 7); g.fill();
  }
}
let hudAt = 0;
const text = (el, t) => { if (el.textContent !== t) el.textContent = t; };
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
function drawHud(now, ch) {
  drawSticks(ch);
  if (now - hudAt < 80) return;
  hudAt = now;
  const L = LESSONS[lesson], step = sim.step, landing = sim.target_land > 0.5;
  let task = '', hint = '';
  if (sim.crash) { /* the result card speaks */ }
  else if (sim.handover > 0.5) {
    task = 'Match your sticks to the rings';
    hint = hold ? (isPlane() ? 'Switch throttle cut off first' : 'Release throttle hold first') : isPlane() ? 'The instructor has it. You get it when your sticks match and the wings are level.' : 'The instructor has it. You get it when your sticks match the hover.';
  } else if (L && !sim.done) {
    task = Array.isArray(L.task) ? L.task[step % L.task.length] : L.task;
    const left = sim.step_need - sim.step_t;
    hint = sim.steps > 1 ? `${step + 1} of ${sim.steps}` : '';
    if (!landing && sim.step_need > 1) hint += `${hint ? ', ' : ''}${Math.max(left, 0).toFixed(0)} s to go`;
    if (lesson === 5 && hold && step === 0) hint = 'Collective down, then release throttle hold';
    // Upside down, say which way the stick goes when it is clearly drifting off.
    const down = sim.quat[0] ** 2 + sim.quat[2] ** 2 > 0.85, off = sim.pos[1] - sim.target[1];
    if (sim.target_up < 0 && down && sim.inside < 0.5) {
      if (isPlane()) { if (off < -3 && sim.vel[1] < 0.3) hint = 'Too low: push the stick forward to climb'; else if (off > 4 && sim.vel[1] > -0.3) hint = 'Too high: ease off the push'; }
      else if (!sim.auto_coll) { if (off < -0.6 && sim.vel[1] < 0.1) hint = 'Too low: stick down to climb'; else if (off > 0.6 && sim.vel[1] > -0.1) hint = 'Too high: ease the stick up'; }
    }
  } else if (!L && !isPlane()) {
    if (hold && sim.contacts > 1) hint = 'Collective down, then release throttle hold to spool up';
    else if (sim.contacts > 1 && sim.rotor < sim.cfg_rpm * 0.1047 * 0.97) hint = 'Spooling up. Wait for full rotor speed.';
  }
  if (sim.vortex > 0.4 && !sim.crash) hint = 'Sinking into its own downwash: fly forward out of it';
  if (isPlane() && !sim.crash && sim.handover < 0.5) {
    const v = Math.hypot(...sim.vel), stopped = sim.time > 3 && v < 0.3 && sim.pos[1] < 0.4;
    if (sim.contacts > 1 && v < 1 && sim.air_time < 1) hint = hold ? 'Close the throttle to arm the motor' : 'Full throttle to go. Hold it straight with the rudder.';
    else if (stopped && sim.contacts < 2) hint = 'It is on its back. Press R to start again.';
    else if (stopped && landing && !sim.done && sim.inside < 0.5) hint = 'Stopped outside the cones. Press R to try again.';
    else if (sim.stall > 0.5 && sim.pos[1] > 0.8) hint = sim.quat[0] ** 2 + sim.quat[2] ** 2 > 0.5 ? 'Stalled: ease off the push, then add throttle' : 'Stalled: let go of up elevator, then add throttle';
    else if (lesson === 28 && !hold) hint = 'Cut the throttle (Space, or your cut switch)';
    else if (sim.pos[1] > 0.6 && scenery.ahead(sim, 1, 2.2) < 2.2) hint = 'Trees ahead: turn now';
    else if (Math.hypot(sim.pos[0], sim.pos[2]) > 75) hint = 'It is getting far away. Turn back towards you.';
  }
  const cell = sim.volts / 2;
  if (cell < 3.45 && !sim.crash) hint = 'Battery low: land now';
  if (now < noteUntil) hint = noteText;
  text($('#task'), task); text($('#hint'), hint);
  const bar = $('#bar'); bar.hidden = !(L && !sim.done && !sim.crash && sim.handover < 0.5 && sim.step_need > 0.9);
  bar.classList.toggle('in', sim.inside > 0.5); bar.firstChild.style.width = `${Math.min(sim.step_t / Math.max(sim.step_need, 0.01), 1) * 100}%`;
  $('#b-hold').classList.toggle('on', hold); text($('#b-hold'), isPlane() ? (hold ? 'Motor is cut' : 'Cut motor') : hold ? 'Hold is on' : 'Hold');
  if (cfg.data === 'yes') {
    const v = Math.hypot(...sim.vel);
    $('#data').innerHTML = `${isPlane() ? `<dt>Throttle</dt><dd>${Math.round(sim.throttle * 100)}%</dd>` : `<dt>Rotor</dt><dd>${Math.round(sim.rotor * 9.5493 / 10) * 10} rpm</dd>`}<dt>Battery</dt><dd class="${cell < 3.45 ? 'bad' : cell < 3.6 ? 'low' : ''}">${cell.toFixed(2)} V</dd><dt>In the air</dt><dd>${clock(sim.air_time)}</dd><dt>Height</dt><dd>${Math.max(sim.pos[1] - (isPlane() ? 0.1 : 0.035), 0).toFixed(1)} m</dd><dt>${isPlane() ? 'Airspeed' : 'Speed'}</dt><dd>${(isPlane() ? sim.airspeed : v).toFixed(1)} m/s</dd>`;
  }
}

function watch() {
  if (sim.contacts > 0 && prevContacts === 0 && !sim.crash) audio.touch(sim.touch_speed);
  prevContacts = sim.contacts;
  if (sim.step !== stepShown) { if (stepShown >= 0 && lesson) audio.chime(false); stepShown = sim.step; }
  if (sim.crash && !seenCrash) {
    seenCrash = 1; audio.crash();
    const [title, tip] = (isPlane() && PLANE_CRASHES[sim.crash]) || CRASHES[sim.crash];
    const sp = [2, 4, 9].includes(sim.crash) ? ` You touched down at ${sim.crash_speed.toFixed(1)} m/s.` : '';
    resetAt = performance.now() + 900;
    pending = () => result(title, tip + sp, 'Try again (R)', { label: 'Menu', run: openMenu });
  }
  if (sim.done && !seenDone && !sim.crash) {
    seenDone = 1; audio.chime(true);
    const best = record[lesson]; const t = sim.lesson_time;
    record[lesson] = best ? Math.min(best, t) : t; store(`${APP}.lessons`, record);
    const list = ORDER[cfg.craft], after = list[list.indexOf(lesson) + 1];
    result(`${LESSONS[lesson].t}: done`, `It took ${t.toFixed(0)} seconds.${best && t < best ? ` Your best so far, down from ${best.toFixed(0)}.` : ''} Keep flying, or go on.`, 'Again (R)',
      after ? { label: `Next: ${LESSONS[after].t}`, run: () => begin(after) } : { label: 'Menu', run: openMenu });
  }
  if (resetAt && performance.now() > resetAt) { resetAt = 0; pending?.(); pending = null; }
}
let pending = null;

function drawMarker() {
  marker.visible = flying && lesson > 0 && !sim.done && !sim.crash && sim.handover < 0.5;
  if (!marker.visible) return;
  const [x, y, z] = sim.target, land = sim.target_land > 0.5, r = lesson === 2 || lesson === 15 ? 0.45 : sim.target_r;
  const h = land ? 0.02 : y;
  ring.position.set(x, h, z); ring.scale.set(r, 1, r); foot.position.set(x, 0.01, z); foot.scale.set(r, 1, r); foot.visible = !land;
  pole.position.set(x, h / 2, z); pole.scale.y = Math.max(h, 0.01); pole.visible = !land;
  arrow.visible = sim.target_tol < 3; arrow.scale.setScalar(1);
  arrow.position.set(x - Math.sin(sim.target_hdg) * (r + 0.2), h, z - Math.cos(sim.target_hdg) * (r + 0.2)); arrow.rotation.y = sim.target_hdg;
  ringMat.color.set(sim.inside > 0.5 ? '#b4f000' : '#ffffff');
  nextRing.visible = sim.steps > 1 && sim.step + 1 < sim.steps && ![1, 2, 5, 13, 15, 17].includes(lesson);
  nextRing.position.fromArray(sim.next); nextRing.scale.set(r, 1, r);
  // The plane's gates are balls of air. The circle always faces you, so it shows the real outline.
  flat.identity();
  if (isPlane()) {
    flat.setFromUnitVectors(tmp.set(0, 1, 0), aim.clone().set(x, y, z).sub(camera.position).normalize());
    ring.visible = !land; pole.visible = !land; foot.scale.set(0.5, 1, 0.5); pole.scale.x = pole.scale.z = 5;
    if ((lesson === 26 && sim.step === 0) || lesson === 31) ring.visible = pole.visible = foot.visible = nextRing.visible = false;
  } else { ring.visible = true; pole.scale.x = pole.scale.z = 1; }
  ring.quaternion.copy(flat); nextRing.quaternion.copy(flat);
}

// ---- Camera --------------------------------------------------------------------------------
const heliPos = new THREE.Vector3(), aim = new THREE.Vector3(0, 0.1, -3.6), chase = new THREE.Vector3(), tmp = new THREE.Vector3();
const V_RIGHT = new THREE.Vector3(1, 0, 0), mountTilt = new THREE.Quaternion(), ears = new THREE.Vector3();
let camSet = false, fov = 30, lower = 0;
// Where the FPV camera sits, in metres from the balance point: on the nose, on the wing.
const MOUNT = { heli: [0, 0.008, -0.088], plane: [0, 0.05, -0.05] }, TILT = { heli: 'fpvHeli', plane: 'fpvPlane' };
const onBoard = () => flying && cfg.cam === 'fpv';
let spin = 2.5, tiltUp = 0.3;
addEventListener('pointermove', (e) => { if (!flying && e.buttons && e.target.id === 'view') { spin -= e.movementX * 0.008; tiltUp = Math.max(0.06, Math.min(1.3, tiltUp + e.movementY * 0.006)); } });
function moveCamera(dt) {
  if (!flying) {
    // Before the first flight: a walk around the model. Drag to turn it.
    camera.position.set(Math.sin(spin) * Math.cos(tiltUp), Math.sin(tiltUp), Math.cos(spin) * Math.cos(tiltUp)).multiplyScalar(isPlane() ? 1.95 : 0.72).add(heliPos);
    aim.copy(heliPos); aim.y += 0.02; fov = 30;
  } else if (onBoard()) {
    // Bolted to the model, so it banks, pitches and shakes along with it. It never looks out from under the ground.
    fov = cfg.fpvWide;
    camera.position.fromArray(MOUNT[cfg.craft]).applyQuaternion(heli.root.quaternion).add(heliPos);
    const p = camera.position; p.y = Math.max(p.y, 0.012);
    aim.set(0, 0, -1).applyQuaternion(heli.root.quaternion).add(p);
  } else if (cfg.cam === 'chase') {
    tmp.set(0, 0, 1).applyQuaternion(heli.root.quaternion).setY(0).normalize().multiplyScalar(isPlane() ? 2.6 : 1.15).add(heliPos); tmp.y = Math.max(heliPos.y + (isPlane() ? 0.75 : 0.34), 0.15);
    if (camSet) chase.lerp(tmp, 1 - Math.exp(-dt * (isPlane() ? 9 : 3.5))); else chase.copy(tmp);
    camera.position.copy(chase); aim.copy(heliPos); fov = 42;
  } else {
    camera.position.set(0, EYE, 0);
    const k = camSet ? 1 - Math.exp(-dt * 9) : 1;
    aim.lerp(heliPos, k);
    const dist = Math.max(aim.distanceTo(camera.position), 1);
    // Auto zoom keeps the heli about as readable as it is in real life on a small screen.
    const span = isPlane() ? 2.8 : [10, 11, 18].includes(lesson) ? 1.5 : [3, 6, 14, 17].includes(lesson) ? 1.1 : 0.74;
    const want = cfg.zoom === 'auto' ? Math.max(isPlane() ? 11 : 13, Math.min(46, 2 * Math.atan(span / dist) / DEG)) : cfg.zoom === 'wide' ? 42 : 24;
    let see = want, drop = 0;
    if (isPlane() && cfg.zoom !== 'close') {
      // Standing at a field you always see the horizon too, so widen the view to keep it in frame.
      const up = Math.asin(Math.max(-0.2, Math.min(1, (aim.y - EYE) / dist))) / DEG;
      see = Math.min(Math.max(want, (up + 3) / 0.8), 52);
      drop = Math.max(0, up - Math.max(see / 2 - 3, up - see * 0.32));
    }
    fov += (see - fov) * (camSet ? 1 - Math.exp(-dt * 2) : 1); lower += (drop - lower) * (camSet ? 1 - Math.exp(-dt * 3) : 1);
  }
  camSet = true;
  camera.fov = Math.max(6, Math.min(onBoard() ? 115 : 80, fov * zoomBy * (camera.aspect < 1 ? 1.35 : 1)));
  // With the menu open, shift the picture so the heli stays in the free part of the screen.
  const w = innerWidth, menu = !$('#menu').hidden && w > 700 ? 205 : 0;
  if (menu) camera.setViewOffset(w, innerHeight, -menu, 0, w, innerHeight); else camera.clearViewOffset();
  camera.near = onBoard() ? 0.006 : 0.05;
  if (onBoard()) { camera.quaternion.copy(heli.root.quaternion); camera.quaternion.multiply(mountTilt.setFromAxisAngle(V_RIGHT, cfg[TILT[cfg.craft]] * DEG)); } else camera.lookAt(aim);
  if (flying && cfg.cam === 'pilot' && isPlane()) camera.rotateX(-lower * DEG * Math.min(zoomBy, 1));
  camera.updateProjectionMatrix(); camera.updateMatrixWorld();
}
function resize() { renderer.setPixelRatio(Math.min(devicePixelRatio, cfg.detail === 'high' ? 2 : cfg.detail === 'medium' ? 1.5 : 1)); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; }
addEventListener('resize', resize); resize();

// ---- Main loop -----------------------------------------------------------------------------
let last = performance.now();
function frame(now) {
  const dt = Math.min((now - last) / 1000, 0.1); last = now;
  const ch = input.read(dt);
  if (arming && ch.coll < -0.85 && input.hold !== true) { hold = false; arming = false; }
  if (arming) { /* a cut switch left off does not arm the motor by itself */ }
  else if (input.hold === 'toggle' && !paused) setHold(!hold); else if (typeof input.hold === 'boolean') { if (!input.hold && hold) setHold(false); else hold = input.hold; }
  if (!paused) {
    sim.in_coll = ch.coll; sim.in_yaw = ch.yaw; sim.in_roll = ch.roll; sim.in_pitch = ch.pitch; sim.in_hold = hold ? 1 : 0;
    scenery.reach(sim); sim.advance(dt); watch(); drawHud(now, ch);
    if (input.source === 'touch') for (const side of ['left', 'right']) { const [a, b] = GIMBALS()[side], i = $(`#g-${side} i`); i.style.left = `${50 + ch[a] * 40}%`; i.style.top = `${50 - ch[b] * 40}%`; }
  }
  heliPos.fromArray(sim.pos);
  if (!flying && isPlane()) { heliPos.x = 0; heliPos.z = -4; } // shown close by
  heli.root.position.copy(heliPos); heli.root.quaternion.fromArray(sim.quat);
  heli.update(sim, paused ? 0 : dt);
  moveCamera(dt);
  scenery.update(camera, heliPos, !isPlane() && heli.disc.visible ? heli.disc.material.uniforms.fade.value : 0, sim, dt);
  drawMarker();
  const dist = camera.position.distanceTo(heliPos);
  // With the camera on board you still hear it from where you stand.
  if (onBoard()) ears.set(0, EYE, 0); else ears.copy(camera.position);
  const closing = -tmp.fromArray(sim.vel).dot((onBoard() ? heliPos : aim).clone().sub(ears).normalize());
  audio.update(sim, onBoard() ? ears.distanceTo(heliPos) : dist, closing, paused);
  fx.render(scene, camera, { sun: scenery.sun, film: false, haze: 0, reach: 0.05, focus: dist, room: 0.6, lens: cfg.lens === 'sharp' || flying ? 0 : 0.01 }, dt);
  radio.watch();
  requestAnimationFrame(frame);
}

// ---- Menu ----------------------------------------------------------------------------------
for (const b of document.querySelectorAll('nav button')) b.onclick = () => {
  for (const o of document.querySelectorAll('nav button')) o.setAttribute('aria-selected', String(o === b));
  for (const s of document.querySelectorAll('#menu section')) s.hidden = s.id !== b.dataset.tab;
};
function drawFly() {
  const s = $('#fly'); s.replaceChildren();
  if (flying) s.append(el('h2', { textContent: 'Paused' }), el('button', { className: 'go', textContent: 'Continue flying', onclick: resume, style: 'width:100%' }));
  s.append(el('h2', { textContent: 'Free flight' }), el('div', { className: 'pair' },
    el('button', { className: flying ? '' : 'go', textContent: isPlane() ? 'From the strip' : 'From the mat', onclick: () => begin(0) }),
    el('button', { textContent: isPlane() ? 'In the air' : 'From a hover', onclick: () => begin(0, true) })));
  for (const [name, ids, about] of FLEET[cfg.craft].groups) {
    s.append(el('h2', { textContent: name }), ...(about ? [el('p', { textContent: about, style: 'margin-bottom:8px' })] : []));
    for (const id of ids) {
      const done = record[id];
      const b = el('button', { className: `lesson${done ? ' done' : ''}`, onclick: () => begin(id) },
        el('span', { textContent: done ? '✓' : ORDER[cfg.craft].indexOf(id) + 1 }), el('b', { textContent: LESSONS[id].t }), el('span', { textContent: done ? `${done.toFixed(0)} s` : '' }), el('small', { textContent: LESSONS[id].d }));
      s.append(b);
    }
  }
}
function drawSetup() {
  const s = $('#setup'); s.replaceChildren();
  const save = () => { store(`${APP}.settings`, cfg); applySettings(); };
  const pick = (key, label, options, small, then) => {
    const sel = el('select', { id: `c-${key}` }, ...Object.entries(options).map(([v, t]) => el('option', { value: v, textContent: t, selected: String(cfg[key]) === v })));
    sel.onchange = () => { cfg[key] = sel.value; save(); then?.(); };
    s.append(el('div', { className: 'row' }, el('label', { htmlFor: `c-${key}`, textContent: label }), sel, ...(small ? [el('small', { textContent: small })] : [])));
  };
  const slide = (key, label, min, max, step, unit) => {
    const out = el('output', { textContent: `${cfg[key]}${unit}` }), lab = el('label', { htmlFor: `c-${key}`, textContent: label }, out);
    const r = el('input', { type: 'range', id: `c-${key}`, min, max, step, value: cfg[key] });
    r.oninput = () => { cfg[key] = +r.value; out.textContent = `${cfg[key]}${unit}`; save(); };
    s.append(el('div', { className: 'row' }, lab, r));
  };
  s.append(el('h2', { textContent: 'Where' }));
  if (isPlane()) s.append(el('p', { textContent: 'The Tiny Twig flies at the field. The other sites are too small for it.', style: 'margin-bottom:10px' }));
  else pick('site', 'Flying site', Object.fromEntries(Object.entries(SITES).filter(([, v]) => !v.base).map(([k, v]) => [k, v.name])), null, () => changeSite());
  slide('wind', 'Wind', 0, 8, 0.5, ' m/s'); slide('windDir', 'Wind from', -180, 180, 15, '°'); slide('gust', 'Gusts', 0, 60, 5, '%');
  if (isPlane()) {
    s.append(el('h2', { textContent: 'Airplane' }));
    slide('rollRate', 'Roll rate', 100, 900, 10, '°/s'); slide('pitchRate', 'Pitch rate', 100, 450, 10, '°/s'); slide('throwRud', 'Rudder throw', 8, 40, 1, '°'); slide('pexpo', 'Expo', 0, 60, 5, '%');
    s.append(el('p', { textContent: 'Roll and pitch rates are for full stick at full throttle. It has no gyro, so it turns slower when it flies slower. Flite Test’s 12° throws come to about 380 and 260°/s. A high pitch rate stalls the wing if you pull hard.' }));
    pick('endless', 'Battery', { no: 'Runs down, 850 mAh', yes: 'Never empty' });
  } else {
  s.append(el('h2', { textContent: 'Helicopter' }));
  pick('fly', 'Flight mode', { attitude: 'Attitude', '3d': '3D' }, 'Attitude levels itself when you let go of the stick. 3D holds whatever angle you leave it at.');
  pick('curve', 'Collective', { learn: 'Learning, −3° to 11.5°', '3d': '3D, ±11.5°' }, 'In 3D the middle of the stick is zero pitch, so it can hover upside down.');
  pick('rpm', 'Rotor speed', { 3400: 'Low, 3400 rpm', 3800: 'Medium, 3800 rpm', 4400: 'High, 4400 rpm' });
  slide('angle', 'Attitude max lean', 15, 60, 5, '°'); slide('rate', '3D roll and flip rate', 120, 600, 20, '°/s'); slide('yaw', 'Rudder rate', 90, 500, 10, '°/s'); slide('expo', 'Expo', 0, 60, 5, '%');
  pick('endless', 'Battery', { no: 'Runs down, about 8 min', yes: 'Never empty' });
  pick('color', 'Canopy', { green: 'Green', pink: 'Pink', white: 'White' }, null, () => heli.setColor(cfg.color));
  }
  s.append(el('h2', { textContent: 'View and sound' }));
  pick('cam', 'Camera', { pilot: 'Pilot, standing still', chase: 'Chase', fpv: isPlane() ? 'FPV, on the wing' : 'FPV, on the nose' }, 'Learn with the pilot view: it is what you see at the field unless you fly with goggles.');
  slide(TILT[cfg.craft], 'FPV camera tilt', -20, 40, 1, '°'); slide('fpvWide', 'FPV field of view', 50, 110, 5, '°');
  pick('zoom', 'Pilot zoom', { auto: 'Automatic', wide: 'Wide', close: 'Close' });
  pick('data', 'Flight data', { yes: 'Shown', no: 'Hidden' });
  pick('detail', 'Detail', { high: 'High', medium: 'Medium', low: 'Low, no grass blades' }, 'Lower this if the picture stutters.', () => { resize(); fx.setLevel(cfg.detail); scenery.back.hdr.value = cfg.detail === 'low' ? 0 : 1; scenery.setDetail(DETAIL[cfg.detail]); });
  if (cfg.detail === 'high') pick('lens', 'Lens', { soft: 'Like a real camera', sharp: 'Everything sharp' }, 'A real camera close to a small model blurs what is behind it.');
  pick('shapes', 'Collision shapes', { no: 'Hidden', yes: 'Outlined' }, 'Outlines everything you can hit.', () => scenery.outline(cfg.shapes === 'yes'));
  slide('volume', 'Volume', 0, 100, 5, '%');
  s.append(el('h2', { textContent: 'Scenery' }), el('p', { textContent: CREDIT }));
}
const DETAIL = { high: 1, medium: 0.6, low: 0 };
async function changeSite() {
  $('#load').hidden = false;
  try { await scenery.load(siteKey()); const c = new THREE.Color(...scenery.up); fx.setLevel(cfg.detail); scenery.back.hdr.value = cfg.detail === 'low' ? 0 : 1; scenery.setDetail(DETAIL[cfg.detail] ?? 1, cfg.detail); scenery.outline(cfg.shapes === 'yes'); const m = Math.max(c.r, c.g, c.b); c.multiplyScalar(1 / m); for (const a of Object.values(models)) a.setLight(c); $('#load').hidden = true; drawSetup(); }
  catch (e) { $('#load').textContent = `The flying site did not load: ${e.message}`; }
}

const radio = radioTab(input, {
  top: () => { const sel = el('select', { id: 'c-mode' }, ...['1', '2'].map((m) => el('option', { value: m, textContent: `Mode ${m}`, selected: cfg.mode === m }))); sel.onchange = () => { cfg.mode = sel.value; store(`${APP}.settings`, cfg); };
    return [el('div', { className: 'row' }, el('label', { htmlFor: 'c-mode', textContent: 'Stick mode' }), sel, el('small', { textContent: 'Mode 2 has collective or throttle on the left stick, mode 1 on the right. Pick the one your own radio uses.' }))]; },
  sticks: [['coll', 'Push the collective/throttle all the way up'], ['yaw', 'Push the rudder all the way right'], ['pitch', 'Push the cyclic/elevator all the way forward'], ['roll', 'Push the cyclic/ailerons all the way right']], middle: 'Put all sticks in the middle, collective/throttle too. Then press Next.',
  switches: [['Flip your throttle hold switch on. Skip this to use the Space key instead.', (w) => w.detectHold()]],
});
function drawHelp() {
  const rows = isPlane()
    ? [['W, S', 'Throttle up, down (stays put)'], ['A, D', 'Rudder left, right'], ['Left, right', 'Ailerons: bank'], ['Down, up', 'Elevator: nose up, nose down'], ['Shift', 'Finer movements'], ['Space', 'Cut the motor'], ['R', 'Start again'], ['C', 'Change view: pilot, chase, FPV'], ['Mouse wheel', 'Zoom'], ['Esc', 'Menu']]
    : [['W, S', 'Collective up, down (stays put)'], ['A, D', 'Rudder left, right'], ['Arrow keys', 'Cyclic'], ['Shift', 'Finer movements'], ['Space', 'Throttle hold'], ['R', 'Start again'], ['M', 'Attitude or 3D mode'], ['C', 'Change view: pilot, chase, FPV'], ['Mouse wheel', 'Zoom'], ['Esc', 'Menu']];
  $('#help').innerHTML = `<h2>Keyboard</h2><table>${rows.map(([k, v]) => `<tr><td>${k}</td><td>${v}</td></tr>`).join('')}</table>
<h2>Use your real radio if you can</h2><p>Keys are fine for a look around. To build reflexes you can use at the field, fly with a transmitter, or at least a gamepad.</p>`;
}

models.heli.setColor(cfg.color);
/** Shows the chosen aircraft standing at its start, before a flight begins. */
function showCraft() {
  heli = models[cfg.craft]; for (const [k, m] of Object.entries(models)) m.root.visible = k === cfg.craft;
  scenery.setCraft(cfg.craft); flying = false; paused = true; lesson = 0; hold = true; zoomBy = 1; spin = isPlane() ? 0.75 : 2.5; tiltUp = isPlane() ? 0.42 : 0.3;
  applySettings(); sim.in_hold = 1; sim.start(0, false);
  for (const b of document.querySelectorAll('#craft button')) b.setAttribute('aria-pressed', String(b.dataset.craft === cfg.craft));
  drawFly(); drawSetup(); drawHelp();
}
for (const b of document.querySelectorAll('#craft button')) b.onclick = async () => {
  if (cfg.craft === b.dataset.craft) return;
  const before = siteKey(); cfg.craft = b.dataset.craft; store(`${APP}.settings`, cfg); showCraft();
  if (siteKey() !== before) await changeSite();
};
showCraft(); radio.draw();
await changeSite();
requestAnimationFrame(frame);
window.s1 = { sim, scenery, renderer, scene, begin, cfg, camera, audio, get heli() { return heli; }, input, showCraft, look(a, t, z) { flying = false; spin = a; tiltUp = t; zoomBy = z ?? 1; }, changeSite, applySettings, setHold };
