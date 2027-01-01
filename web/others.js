// The other players in Rock Crawler: their trucks, driven by what web/net.js hears from them, the names above
// them, and their shapes for the simulation, so that you can bump into each other.
import * as THREE from 'three';
import { $, el } from './page.js';
import { buildTruck } from './trucks.js';
import { VEHICLES, PARTS, DEFAULT_BUILD, specOf } from './vehicles.js';
import { looksFor, usualLooks } from './looks.js';
import { newCar } from './life.js';

export const COLOURS = ['#ffd23f', '#5ec8ff', '#ff7a59', '#b4f000', '#e59bff', '#4de3b0', '#ff9ec4', '#d9c9a3'], colourOf = (id) => COLOURS[id % COLOURS.length];
export const LAMPS = 1, AWAY = 2;
const own = (o, k) => typeof k === 'string' && Object.hasOwn(o, k), clamp = (v, a, b) => Math.max(a, Math.min(b, v));
/** What someone says they drive, cut down to what the garage really has. */
export function known(info) {
  const truck = own(VEHICLES, info?.truck) ? info.truck : 'pickup', build = { ...DEFAULT_BUILD(truck), ...usualLooks(truck) }, given = info?.build ?? {}, looks = looksFor(truck);
  for (const k of new Set([...Object.keys(build), ...Object.keys(looks)])) { const list = (own(looks, k) ? looks[k] : own(PARTS, k) ? PARTS[k] : null)?.options; if (list && own(given, k) && own(list, given[k])) build[k] = given[k]; }
  return { truck, build };
}

/** `shapeOf`: the parts as the model wants them. */
export function createOthers({ net, scene, scenery, shapeOf }) {
  const all = new Map(), box = el('div', { id: 'tags' }), here = new THREE.Vector3(), ndc = new THREE.Vector3(), down = new THREE.Vector3(), heard = []; $('#view').after(box);
  // The lamps of whoever drives with them on and is nearest to you. It is only there once you join, as every light costs time.
  let lamp = null, tint = null;
  const drop = (o) => { o.tag.remove(); if (o.truck) { o.truck.root.removeFromParent(); o.truck.dispose(); o.truck = null; } };
  function build(o, info) {
    const { truck, build } = known(info); if (o.truck) { o.truck.root.removeFromParent(); o.truck.dispose(); }
    o.spec = specOf(truck, build); o.truck = buildTruck(truck, shapeOf(build), o.car.dirt); o.truck.root.visible = false; scene.add(o.truck.root); scenery.craftLayer(o.truck.root); if (tint) o.truck.setLight(tint);
    o.sunk = (o.spec.rise - o.spec.cg) / 1000; Object.assign(o.car, { root: o.truck.root, wheels: o.truck.wheels, tyre: o.spec.tyre, half: o.spec.sim.v_row, tracks: !!o.spec.tracked, roll: o.spec.sim.v_belt });
  }
  return {
    all, get seen() { for (const o of all.values()) if (o.seen) return true; return false; },
    /** A new light makes the graphics chip prepare every surface again, about a second: better when you join than when someone comes. */
    ready() { if (!lamp) { lamp = new THREE.SpotLight('#ffe2b8', 0, 2.6, 0.72, 0.9, 1.6); scene.add(lamp, lamp.target); } },
    light(c) { tint = c; for (const o of all.values()) o.truck?.setLight(c); },
    /** Moves everyone to where they are now. `mine`: your own balance point. */
    update(dt, map, mine) {
      for (const [id, o] of all) if (!net.players.has(id)) { drop(o); all.delete(id); }
      let built = false;
      for (const p of net.players.values()) {
        let o = all.get(p.id); if (!o) { o = { id: p.id, car: Object.assign(newCar(), { sim: { pos: [0, -99, 0], quat: [0, 0, 0, 1], vel: [0, 0, 0], omega: [0, 0, 0] } }), tag: el('div', { className: 'tag', hidden: true }, el('b'), el('small')), sign: '', truck: null, seen: false, lamps: 0 }; o.tag.style.setProperty('--own', colourOf(p.id)); box.append(o.tag); all.set(p.id, o); }
        // One a frame: building a truck takes a moment.
        const sign = JSON.stringify([p.info?.truck, p.info?.build]); if (sign !== o.sign && !built && p.info?.map === map) { o.sign = sign; built = true; build(o, p.info); }
        const s = o.truck && p.info?.map === map ? net.sample(p, dt) : null; o.seen = !!s; if (o.truck) o.truck.root.visible = o.seen; if (!s) { o.tag.hidden = true; continue; }
        const { sim } = o.car, root = o.truck.root; Object.assign(sim, s); o.away = !!(s.flags & AWAY); root.quaternion.fromArray(s.quat); root.position.fromArray(s.pos).add(down.set(0, o.sunk, 0).applyQuaternion(root.quaternion));
        if ('turret' in o.truck) o.truck.turret = s.turret; o.truck.update(sim, dt); root.updateMatrixWorld(); o.far = here.fromArray(s.pos).distanceTo(mine); o.player = p;
        o.lamps += ((s.flags & LAMPS ? 1 : 0) - o.lamps) * (1 - Math.exp(-dt * 14)); o.truck.lens.emissiveIntensity = o.lamps * 9;
      }
      if (lamp) { const o = [...all.values()].filter((o) => o.seen && o.lamps > 0.02 && o.far < 7).sort((a, b) => a.far - b.far)[0]; lamp.intensity = 0; if (o) { const [x, y, z] = o.truck.lamp; lamp.position.set(x, y, z).applyMatrix4(o.truck.root.matrixWorld); lamp.target.position.set(x, y - 0.104, z - 0.5).applyMatrix4(o.truck.root.matrixWorld); lamp.intensity = o.lamps * (scenery.site?.park?.outdoor ? 8 : 18) * (o.truck.bright ?? 1); } }
    },
    /** Their prints, dust and splashes, as far as you can see them. */
    leave(guests) { guests.length = 0; for (const o of all.values()) if (o.seen && o.far < 5) guests.push(o.car); },
    /** Tells the simulation where the ones close by are right now. */
    meet(sim) {
      if (!sim.foe) return; let n = 0; const f = sim.foe;
      for (const o of all.values()) { if (!o.seen || o.far > 1.2 || n > 6) continue; const a = net.ahead(o.player), b = o.spec.box; if (!a || !b) continue; f.set([...a.pos, ...a.quat, ...a.vel, ...a.omega, ...b], n++ * 17); }
      sim.foe_n = n;
    },
    sounds(land) { heard.length = 0; for (const o of all.values()) if (o.seen && !o.away) { const s = o.car.sim, w = o.spec.tracked ? Math.max(Math.abs(s.wheel_l), Math.abs(s.wheel_r)) : Math.abs(s.wheel), [x, , z] = s.pos; heard.push({ id: o.id, pos: s.pos, wheel: w, motor: w / (o.spec.sim.v_free * 0.6), speed: Math.hypot(...s.vel), kind: o.car.at[2].under ?? land.kind?.(x, z) ?? 0 }); } return heard; },
    /** Names above the trucks. */
    names(camera, show) {
      camera.matrixWorldInverse.copy(camera.matrixWorld).invert();
      const w = innerWidth, h = innerHeight;
      for (const o of all.values()) {
        const t = o.tag; t.hidden = !o.seen || !show; if (t.hidden) continue; const top = o.car.sim.pos; here.set(top[0], top[1] + 0.085, top[2]).applyMatrix4(camera.matrixWorldInverse); const behind = here.z > -camera.near; ndc.copy(here).applyMatrix4(camera.projectionMatrix);
        // Out of the picture: the name stays at the edge, on the side they are.
        let x = ndc.x, y = ndc.y; if (behind) { const k = 9 / Math.max(Math.abs(here.x), Math.abs(here.y), 1e-3); x = here.x * k; y = Math.min(here.y * k, 0); } const off = behind || Math.abs(x) > 1 || Math.abs(y) > 1; t.classList.toggle('off', off);
        if (off) { const k = Math.max(Math.abs(x) / (1 - 130 / w), Math.abs(y) / 0.55, 1e-3); x /= k; y /= k; }
        const [name, more] = t.children, far = o.far > 3 ? `${Math.round(o.far)} m` : o.away ? 'in the menu' : ''; if (name.textContent !== o.player.name) name.textContent = o.player.name; if (more.textContent !== far) more.textContent = far;
        t.style.transform = `translate(${((x + 1) / 2 * w).toFixed(1)}px, ${((1 - y) / 2 * h).toFixed(1)}px) translate(-50%, -100%)`; t.style.opacity = clamp(1.25 - o.far / 40, 0.55, 1);
      }
    },
    /** Is someone who came before you standing where you are? */
    under(x, z, id) { for (const o of all.values()) if (o.seen && o.id < id && Math.hypot(o.car.sim.pos[0] - x, o.car.sim.pos[2] - z) < 0.2) return true; return false; },
    /** Is there room for you here? */
    room(x, z) { for (const o of all.values()) if (o.seen && Math.hypot(o.car.sim.pos[0] - x, o.car.sim.pos[2] - z) < 0.3) return false; return true; },
    clear() { for (const o of all.values()) drop(o); all.clear(); if (lamp) lamp.intensity = 0; },
  };
}
