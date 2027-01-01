// Turns a USB transmitter, gamepad, keyboard or touch screen into the four stick channels.
export const CHANNELS = ['coll', 'yaw', 'pitch', 'roll'];
const STORE = CRAWLER ? 'crawler.radio' : 's1sim.radio';
const saved = () => { try { return JSON.parse(localStorage.getItem(STORE) ?? localStorage.getItem('s1sim.radio')) ?? {}; } catch { return {}; } };

export function createInput() {
  const keys = new Set(), pad = { coll: -1, yaw: 0, pitch: 0, roll: 0 }, touch = { coll: -1, yaw: 0, pitch: 0, roll: 0 };
  let maps = saved(), source = 'keyboard', holdSwitch = null, gearSwitch = null, gearWas = null, lampSwitch = null, lampWas = null, last = null, learned = null;
  const pads = () => [...(navigator.getGamepads?.() ?? [])].filter((p) => p && p.connected && (p.axes.length >= 2 || (own && p.buttons.length)));
  // Controls the player mapped, in Rock Crawler: web/mapping.js.
  let own = null; const mine = (p) => (p && own?.map(p, !!maps[p.id])) || null;
  const active = () => own?.choose(pads()) ?? pads().find((p) => maps[p.id]) ?? pads()[0] ?? null;

  function mapFor(p) {
    if (maps[p.id]) return maps[p.id];
    if (p.mapping === 'standard') return { yaw: { a: 0, d: 1 }, coll: { a: 1, d: -1 }, roll: { a: 2, d: 1 }, pitch: { a: 3, d: -1 }, dead: 0.06, hold: { b: 5, toggle: true }, gear: { b: 3, toggle: true } };
    return null;
  }
  function axis(p, m, dead = 0) {
    const raw = p.axes[m.a] ?? 0, lo = m.lo ?? -1, hi = m.hi ?? 1, mid = m.mid ?? (lo + hi) / 2;
    let v = raw >= mid ? (raw - mid) / Math.max(hi - mid, 0.05) : (raw - mid) / Math.max(mid - lo, 0.05);
    v = Math.max(-1, Math.min(1, v * m.d));
    return Math.abs(v) < dead ? 0 : dead ? (v - Math.sign(v) * dead) / (1 - dead) : v;
  }
  // The crawler's two controls. Holding a key drives slowly at first and then faster.
  let car = false, carStick = 'right', carPad = 'sticks', carDrive = 0, carSteer = 0;
  const larger = (a, b) => (Math.abs(a) > Math.abs(b) ? a : b), look = { x: 0, y: 0, centre: false, step: 0, pressed: [], actions: [] }, wasPressed = [], drive = { drive: 0, steer: 0, coll: 0, roll: 0, yaw: 0, pitch: 0 };
  function readCar(dt) {
    const s = read(dt), p = active(), stick = (i) => { const v = p?.axes[i] ?? 0; return Math.abs(v) < 0.1 ? 0 : (v - Math.sign(v) * 0.1) / 0.9; }; look.x = look.y = 0; look.centre = false; look.step = 0; look.pressed.length = look.actions.length = 0;
    const map = mine(p), o = map && own.read(p, map); if (o?.moved) source = 'radio'; if (source === 'radio' && !p) source = matchMedia('(pointer: coarse)').matches ? 'touch' : 'keyboard';
    if (source === 'keyboard') {
      const k = (...c) => (c.some((x) => keys.has(x)) ? 1 : 0), way = k('KeyW', 'ArrowUp') - k('KeyS', 'ArrowDown'), side = k('KeyD', 'ArrowRight') - k('KeyA', 'ArrowLeft'), fine = keys.has('ShiftLeft') || keys.has('ShiftRight');
      const most = way * (fine ? 0.32 : 1), step = (way === 0 || way * carDrive < 0 ? 6 : Math.abs(carDrive) < 0.4 ? 1.8 : 0.45) * dt;
      carDrive += Math.max(-step, Math.min(step, most - carDrive)); if (Math.abs(carDrive) > Math.abs(most) && way) carDrive = Math.max(-Math.abs(most), Math.min(Math.abs(most), carDrive));
      const turn = (side ? 3 : 5) * dt; carSteer += Math.max(-turn, Math.min(turn, side - carSteer)); drive.drive = carDrive; drive.steer = carSteer;
    } else if (source === 'touch') { drive.drive = touch.coll; drive.steer = touch.roll; }
    else if (o) { drive.drive = o.forward; drive.steer = o.steer; Object.assign(look, { x: o.x, y: o.y, centre: o.centre, step: o.step }); look.actions.push(...o.actions); }
    else {
      const pad = p && p.mapping === 'standard' && !maps[p.id];
      // A gamepad: the left stick or the triggers drive, the right stick looks around.
      if (pad) {
        // 'triggers' leaves the left stick to the steering alone; 'radio' steers with the right stick, as a radio does.
        const at = (i) => (p.buttons[i]?.pressed ? 1 : 0), pull = (p.buttons[7]?.value ?? 0) - (p.buttons[6]?.value ?? 0), split = carPad === 'radio';
        drive.drive = carPad === 'triggers' ? pull : larger(s.coll, pull); drive.steer = split ? s.roll : s.yaw; look.x = split ? at(15) - at(14) : stick(2); look.y = split ? at(12) - at(13) : -stick(3); look.centre = !!at(11);
        const step = split ? at(5) - at(4) : at(12) - at(13); if (step && !stepWas) look.step = step; stepWas = step;
        p.buttons.forEach((b, i) => { if (b.pressed && !wasPressed[i]) look.pressed.push(i); wasPressed[i] = b.pressed; });
      } else if (carStick === 'look') { drive.drive = s.coll; drive.steer = s.yaw; look.x = Math.abs(s.roll) < 0.06 ? 0 : s.roll; look.y = Math.abs(s.pitch) < 0.06 ? 0 : s.pitch; }
      else { drive.drive = carStick === 'left' ? s.coll : s.pitch; drive.steer = larger(s.roll, s.yaw); }
    }
    if (Math.abs(drive.drive) < 0.03) drive.drive = 0;
    drive.coll = drive.pitch = drive.drive; drive.roll = drive.yaw = drive.steer; return drive;
  }
  let wasDown = false, stepWas = 0;
  function read(dt) {
    const p = active(), m = p && !mine(p) && mapFor(p);
    holdSwitch = gearSwitch = null;
    if (m) {
      const v = Object.fromEntries(CHANNELS.map((c) => [c, axis(p, m[c], m.dead)]));
      const moved = last && CHANNELS.some((c) => Math.abs(v[c] - last[c]) > 0.03);
      if (maps[p.id] || (moved && source !== 'radio')) source = 'radio';
      last = v;
      if (source === 'radio') Object.assign(pad, v);
      if (m.hold) {
        const on = m.hold.b != null ? p.buttons[m.hold.b]?.pressed : Math.abs((p.axes[m.hold.a] ?? 0) - m.hold.on) < 0.5;
        if (m.hold.toggle) { if (on && !wasDown) holdSwitch = 'toggle'; wasDown = on; } else holdSwitch = !!on;
      }
    }
    if (m?.gear) {
      const on = m.gear.b != null ? !!p.buttons[m.gear.b]?.pressed : Math.abs((p.axes[m.gear.a] ?? 0) - m.gear.on) < 0.5;
      // A switch counts when it moves, so the G key and the button on screen keep working too.
      if (on !== gearWas) { if (m.gear.toggle) { if (on && gearWas === false) gearSwitch = 'toggle'; } else if (gearWas !== null) gearSwitch = on ? 'high' : 'low'; gearWas = on; }
    }
    lampSwitch = null;
    if (m?.lamps) { const on = m.lamps.b != null ? !!p.buttons[m.lamps.b]?.pressed : Math.abs((p.axes[m.lamps.a] ?? 0) - m.lamps.on) < 0.5; if (on !== lampWas) { if (lampWas !== null) lampSwitch = on ? 'on' : 'off'; lampWas = on; } }
    if (source === 'keyboard') {
      const k = (a, b) => (keys.has(a) ? 1 : 0) - (keys.has(b) ? 1 : 0);
      const ease = (c, want, rate) => { const d = want - pad[c]; pad[c] += Math.sign(d) * Math.min(Math.abs(d), rate * dt); };
      const fine = keys.has('ShiftLeft') || keys.has('ShiftRight') ? 0.35 : 1;
      pad.coll = Math.max(-1, Math.min(1, pad.coll + k('KeyW', 'KeyS') * 0.75 * fine * dt));
      ease('yaw', k('KeyD', 'KeyA') * 0.6 * fine, 5); ease('roll', k('ArrowRight', 'ArrowLeft') * 0.7 * fine, 4); ease('pitch', k('ArrowUp', 'ArrowDown') * 0.7 * fine, 4);
    }
    return source === 'touch' ? touch : pad;
  }

  addEventListener('keydown', (e) => {
    if (e.target.closest?.('input,select')) return;
    if (/^(Key[WASD]|Arrow)/.test(e.code)) { if (source !== 'keyboard' && !(active() && maps[active().id])) source = 'keyboard'; e.preventDefault(); }
    keys.add(e.code);
  });
  addEventListener('keyup', (e) => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());

  // Step-by-step transmitter setup, driven by the settings panel.
  function learn() {
    const p = active();
    if (!p) return null;
    const id = p.id, get = () => pads().find((x) => x.id === id);
    const lo = [...p.axes], hi = [...p.axes], map = { dead: 0 };
    let rest = null, base = null; const stillAt = { now: null, t: 0 };
    learned = {
      id,
      sweep() { const q = get(); q?.axes.forEach((v, i) => { lo[i] = Math.min(lo[i], v); hi[i] = Math.max(hi[i], v); }); return lo.filter((v, i) => hi[i] - v > 0.8).length; },
      centre() { rest = [...(get()?.axes ?? [])]; },
      baseline() { const q = get(); base = { axes: [...q.axes], buttons: q.buttons.map((b) => b.pressed) }; },
      /** Assigns the channel to the axis pushed furthest from the centre; true when one is found. */
      detect(ch) {
        const q = get(); if (!q) return false;
        const used = CHANNELS.filter((c) => map[c]).map((c) => map[c].a);
        let best = -1, move = 0.55;
        q.axes.forEach((v, i) => { const span = Math.max(hi[i] - lo[i], 0.8) / 2, d = Math.abs(v - rest[i]) / span; if (!used.includes(i) && d > move) { move = d; best = i; } });
        if (best < 0) return false;
        map[ch] = { a: best, d: q.axes[best] > rest[best] ? 1 : -1, lo: lo[best], hi: hi[best], mid: ch === 'coll' ? (lo[best] + hi[best]) / 2 : rest[best] };
        return true;
      },
      released(ch) { const q = get(); return !q || Math.abs(q.axes[map[ch].a] - rest[map[ch].a]) < 0.25; },
      detectHold() {
        const q = get(); if (!q) return false;
        const b = q.buttons.findIndex((x, i) => x.pressed !== base.buttons[i]);
        if (b >= 0) { map.hold = { b, toggle: false }; if (!q.buttons[b].pressed) map.hold = null; return !!map.hold; }
        const used = CHANNELS.map((c) => map[c].a), a = q.axes.findIndex((v, i) => !used.includes(i) && Math.abs(v - base.axes[i]) > 0.7);
        if (a >= 0) { map.hold = { a, on: q.axes[a] }; return true; }
        return false;
      },
      /** True when no button differs from how it was a moment ago, so a momentary one has been let go. */
      still() { const q = get(); if (!q) return true; const now = q.buttons.map((b) => b.pressed).join(), same = now === stillAt.now; if (!same) { stillAt.now = now; stillAt.t = performance.now(); } return same && performance.now() - stillAt.t > 500; },
      /** A switch for the gears, or for the lights. */
      detectSwitch(name = 'gear') {
        const q = get(); if (!q) return false;
        const b = q.buttons.findIndex((x, i) => x.pressed !== base.buttons[i] && ![map.hold?.b, map.gear?.b].includes(i));
        if (b >= 0) { map[name] = { b, toggle: false }; gearWas = lampWas = null; return true; }
        const used = [...CHANNELS.map((c) => map[c].a), map.hold?.a, map.gear?.a], a = q.axes.findIndex((v, i) => !used.includes(i) && Math.abs(v - base.axes[i]) > 0.7);
        if (a >= 0) { map[name] = { a, on: q.axes[a] }; gearWas = lampWas = null; return true; }
        return false;
      },
      save() { maps[id] = map; localStorage.setItem(STORE, JSON.stringify(maps)); source = 'radio'; },
    };
    return learned;
  }
  return {
    read: (dt) => (car ? readCar(dt) : read(dt)), learn, touch, active, look,
    setMapper(m) { own = m; m.active = active; m.pads = pads; },
    setCar(on, stick, layout = 'sticks') { carPad = layout; if (on !== car) { touch.coll = on ? 0 : -1; carDrive = carSteer = 0; } car = on; carStick = stick; },
    forget() { const p = active(); if (p) { delete maps[p.id]; localStorage.setItem(STORE, JSON.stringify(maps)); } },
    get calibrated() { const p = active(); return !!(p && maps[p.id]); },
    get source() { return source; }, set source(v) { source = v; },
    get hold() { return holdSwitch; },
    /** 'low' or 'high' when a gear switch has just moved, 'toggle' for a gamepad's button. */
    get gear() { return gearSwitch; },
    /** 'on' or 'off' when a switch for the lights has just moved. */
    get lamps() { return lampSwitch; },
    down: (code) => keys.has(code),
    resetCollective(v = -1) { carDrive = carSteer = 0; if (car) { touch.coll = touch.roll = 0; return; } if (source === 'keyboard') pad.coll = v; if (source === 'touch') touch.coll = v; },
  };
}
