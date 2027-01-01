// Controls you map yourself, for controllers the browser does not know or that send something odd. Every action has a list
// of inputs. An input is one of:
//   { b }            a button, or a trigger that sends how far it is pulled
//   { a, from, to }  an axis on its way from where it rests to where it was pushed: half a stick, or a trigger sent as an axis
//   { a, hat }       one of the eight ways of a D-pad that is sent as a single axis: -1 is up, then clockwise in steps of 2/7
import { el } from './page.js';
import { icon } from './icons.js';

const STORE = 'crawler.buttons', clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const ACTIONS = {
  forward: { label: 'Forward', head: 'Driving', opposite: 'reverse' }, reverse: { label: 'Reverse', opposite: 'forward' }, left: { label: 'Steer left', opposite: 'right' }, right: { label: 'Steer right', opposite: 'left' },
  camLeft: { label: 'Camera left', head: 'Camera', opposite: 'camRight' }, camRight: { label: 'Camera right', opposite: 'camLeft' }, camUp: { label: 'Camera up', opposite: 'camDown' }, camDown: { label: 'Camera down', opposite: 'camUp' }, centre: { label: 'Camera back' }, view: { label: 'Change view' },
  gear: { label: 'Low or high gear', head: 'Truck' }, lights: { label: 'Lights' }, lift: { label: 'Pick it up' }, faster: { label: 'Faster motor' }, slower: { label: 'Slower motor' }, restart: { label: 'Restart' }, menu: { label: 'Menu' },
  choose: { label: 'Choose', head: 'In the menu', inMenu: true }, back: { label: 'Back', inMenu: true }, tabPrev: { label: 'Previous tab', inMenu: true }, tabNext: { label: 'Next tab', inMenu: true },
};
const NAMES = Object.keys(ACTIONS), PRESSED = ['centre', 'view', 'gear', 'lights', 'lift', 'faster', 'slower', 'restart', 'menu'], stick = (a, to) => ({ a, from: 0, to }), b = (n) => ({ b: n });
const COMMON = { left: [stick(0, -1)], right: [stick(0, 1)], camLeft: [stick(2, -1)], camRight: [stick(2, 1)], camUp: [stick(3, -1)], camDown: [stick(3, 1)], centre: [b(11)], view: [b(0)], gear: [b(3)], lights: [b(2)], lift: [b(1), b(5)], faster: [b(12)], slower: [b(13)], restart: [b(8)], menu: [b(9)], choose: [b(0)], back: [b(1)], tabPrev: [b(4)], tabNext: [b(5)] };
/** The ready-made layouts in the same form, to start from. */
export const PRESETS = {
  sticks: { ...COMMON, forward: [stick(1, -1), b(7)], reverse: [stick(1, 1), b(6)] },
  triggers: { ...COMMON, forward: [b(7)], reverse: [b(6)] },
  radio: { ...COMMON, forward: [stick(1, -1), b(7)], reverse: [stick(1, 1), b(6)], left: [stick(2, -1)], right: [stick(2, 1)], camLeft: [b(14)], camRight: [b(15)], camUp: [b(12)], camDown: [b(13)], lift: [b(1)], faster: [b(5)], slower: [b(4)] },
};

const centred = (i) => i.a !== undefined && i.hat === undefined && Math.abs(i.from) < 0.35;
/** How far an input is pushed, 0 to 1. */
export function valueOf(p, i) {
  if (i.b !== undefined) { const q = p.buttons[i.b]; return q ? clamp(q.value || (q.pressed ? 1 : 0), 0, 1) : 0; }
  const v = p.axes[i.a]; if (v === undefined) return 0;
  if (i.hat !== undefined) { if (Math.abs(v) > 1.05) return 0; const k = (v + 1) * 3.5, near = Math.round(k); return Math.abs(k - near) < 0.2 && [0, 1, 7].includes((near - i.hat + 8) % 8) ? 1 : 0; }
  const dead = centred(i) ? 0.1 : 0.05; return clamp(((v - i.from) / (i.to - i.from) - dead) / (1 - dead), 0, 1);
}
export const amount = (p, list) => (list ?? []).reduce((m, i) => Math.max(m, valueOf(p, i)), 0);
const same = (x, y) => (x.b !== undefined ? x.b === y.b : x.a === y.a && (x.hat !== undefined ? x.hat === y.hat : y.hat === undefined && Math.sign(x.to - x.from) === Math.sign(y.to - y.from)));
/** The other way of the same stick or D-pad. */
export const mirror = (i) => (i.hat !== undefined ? { a: i.a, hat: (i.hat + 4) % 8 } : centred(i) ? { a: i.a, from: i.from, to: clamp(2 * i.from - i.to, -1, 1) } : null);

const PARTS = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'Back', 'Start', 'Left stick press', 'Right stick press', 'D-pad up', 'D-pad down', 'D-pad left', 'D-pad right', 'Home'], WAYS = ['up', 'up right', 'right', 'down right', 'down', 'down left', 'left', 'up left'];
export function nameOf(i, standard) {
  if (i.b !== undefined) return (standard && PARTS[i.b]) || `Button ${i.b + 1}`;
  if (i.hat !== undefined) return `D-pad ${WAYS[i.hat]}`; const plus = i.to > i.from;
  return standard && i.a < 4 ? `${i.a < 2 ? 'Left' : 'Right'} stick ${i.a % 2 ? (plus ? 'down' : 'up') : plus ? 'right' : 'left'}` : `Axis ${i.a + 1} ${plus ? '+' : '−'}`;
}

/**
 * Puts an input on an action, in place of number `at` of its list. It is taken off whatever else it did,
 * except that the same button may do one thing in the menu and another while you drive. If nothing does the
 * opposite yet, the other way of the same stick does; with `both` even if something did. Returns { from, paired }.
 */
export function assign(map, action, input, at = Infinity, both = false) {
  let from = null; const group = NAMES.filter((k) => !ACTIONS[k].inMenu === !ACTIONS[action].inMenu), old = map[action]?.[at];
  for (const k of group) if (map[k]?.some((x) => same(x, input))) { if (k !== action) from = k; if (k !== action || !(old && same(old, input))) map[k] = map[k].filter((x) => x === old || !same(x, input)); }
  const list = (map[action] ??= []), k = old ? list.indexOf(old) : -1; if (k >= 0) list[k] = input; else list.push(input);
  const other = ACTIONS[action].opposite, back = other && mirror(input); let paired = false;
  if (back && (both || !map[other]?.length)) { for (const n of NAMES) map[n] = map[n]?.filter((x) => !same(x, back)); map[other] = [back]; paired = true; }
  // Turned around: the stick's other way takes the place of the one that was taken.
  else if (back && from === other && old && same(old, back)) { map[other].unshift(back); paired = true; }
  return { from: paired && from === other ? null : from, paired };
}

/**
 * Finds out what you push. Call it every frame with the controller and the time in ms; it gives the input once you let go,
 * because only then is it known where the thing rests. `touched` is true from the moment something moves.
 */
export function capture(first) {
  const base = [...first.axes], low = [...base], high = [...base], start = base.map(() => null), hatAt = base.map(() => null), isHat = base.map((v) => Math.abs(v) > 1.05), still = base.map((v) => ({ v, t: null })), down = first.buttons.map((q) => q.pressed);
  let button = -1, analog = false, since = 0, axis = -1, moved = 0;
  const step = (p, now) => {
    p.buttons.forEach((q, i) => { if (!q.pressed) down[i] = false; else if (!down[i] && button < 0) { button = i; since = now; } }); const q = p.buttons[button]; if (q && q.value > 0.02 && q.value < 0.98) analog = true;
    p.axes.forEach((v, i) => {
      if (Math.abs(v) > 1.05) isHat[i] = true; else if (isHat[i] || base[i] !== v) hatAt[i] = v;
      low[i] = Math.min(low[i], v); high[i] = Math.max(high[i], v); if (start[i] === null && Math.abs(v - base[i]) > 0.5) start[i] = Math.sign(v - base[i]);
      // Before it is first touched a trigger often says 0. Then it jumps to where it really rests and runs to the other end.
      if (!isHat[i] && base[i] === 0 && start[i] && high[i] - low[i] > 1.3) base[i] = start[i] > 0 ? high[i] : low[i];
      if (Math.abs(v - still[i].v) > 0.03 || still[i].t === null) still[i] = { v, t: now };
      if (axis < 0 && Math.abs(v - base[i]) > 0.5) { axis = i; moved = now; }
    });
    const way = hatAt[axis] === null ? NaN : (hatAt[axis] + 1) * 3.5;
    if (axis >= 0 && !(button >= 0 && analog)) {
      const v = p.axes[axis] ?? 0, rest = now - still[axis].t > 120, home = isHat[axis] ? Math.abs(v) > 1.05 : Math.abs(v - base[axis]) < 0.25;
      // Something without a spring, like a lever, stays where you put it.
      if (isHat[axis]) { if (!home || !rest) return null; const k = Math.round(way); if (k % 2 === 0 && Math.abs(way - k) < 0.2) return { a: axis, hat: k }; axis = -1; return null; }
      if (!(rest && home) && now - Math.max(still[axis].t, moved) < 4000) return null;
      const from = home ? v : base[axis], to = high[axis] - from > from - low[axis] ? high[axis] : low[axis]; return { a: axis, from: +from.toFixed(3), to: +(from + (to - from) * 0.97).toFixed(3) };
    }
    return button >= 0 && (!q?.pressed || now - since > 1500) ? { b: button } : null;
  };
  return { step, get touched() { return button >= 0 || axis >= 0; } };
}

/** `own()`: has the player chosen their own layout? `changed()`: the panel wants to be drawn again. `byPad()`: is the menu used with the controller? */
export function createMapper(own, changed, byPad = () => false) {
  let all = {}, chosen = null, listen = null, note = '', was = null, drawn = null, sign = '', edge = {}, held = true, told = {}, idle = 0; try { all = JSON.parse(localStorage.getItem(STORE)) ?? {}; } catch { /* private window */ }
  const keep = () => { try { localStorage.setItem(STORE, JSON.stringify(all)); } catch { /* private window */ } }, standard = (p) => p.mapping === 'standard';
  const out = { forward: 0, steer: 0, x: 0, y: 0, centre: false, step: 0, actions: [], moved: false };
  const mapper = {
    /** Which of several controllers to use, if the player said so. */
    choose: (pads) => (chosen && (pads.find((p) => p.index === chosen.index && p.id === chosen.id) ?? pads.find((p) => p.id === chosen.id))) || null,
    pads: () => [], active: () => null,
    has: (p) => !!all[p.id],
    /** What this controller does, or null if it is not up to this file. `radio`: it was set up under Radio. */
    map(p, radio = false) { return own() ? all[p.id] ?? (standard(p) ? PRESETS.sticks : null) : standard(p) || radio ? null : all[p.id] ?? null; },
    /** Starts your own layout from one of the others. */
    begin(layout) { const p = mapper.active(); if (p && standard(p) && !all[p.id]) { all[p.id] = structuredClone(PRESETS[layout] ?? PRESETS.sticks); keep(); } },
    /** For menu-pad.js: how far each thing the menu knows is pushed, and what the buttons are called. */
    menu(p) {
      const std = standard(p), map = own() || !std ? mapper.map(p) ?? (std ? PRESETS.sticks : null) : PRESETS.sticks; if (!map) return null;
      // Nothing set for the menu: then the buttons that do the usual things there while driving.
      const pick = (n, or) => (map[n]?.length ? map[n] : std ? PRESETS.sticks[n] : map[or] ?? []), lists = { choose: pick('choose', 'view'), back: pick('back', 'lift'), prev: pick('tabPrev'), next: pick('tabNext') }, key = (i) => (p.buttons[i]?.pressed ? 1 : 0), axis = (i) => (Math.abs(p.axes[i] ?? 0) > 1.05 ? 0 : p.axes[i] ?? 0);
      const ways = std ? { up: Math.max(key(12), -axis(1)), down: Math.max(key(13), axis(1)), left: Math.max(key(14), -axis(0)), right: Math.max(key(15), axis(0)), scroll: axis(3) } : { up: Math.max(amount(p, map.forward), amount(p, map.camUp)), down: Math.max(amount(p, map.reverse), amount(p, map.camDown)), left: Math.max(amount(p, map.left), amount(p, map.camLeft)), right: Math.max(amount(p, map.right), amount(p, map.camRight)), scroll: 0 };
      const name = (l) => l.slice(0, 1).map((i) => icon(i, std, p.id)).join(''), sig = JSON.stringify([p.id, lists, map.menu]); if (sig !== told.sig) told = { sig, words: [[name(lists.choose), 'Choose'], [name(lists.back), 'Back'], [[name(lists.prev), name(lists.next)].filter(Boolean).join(' '), 'Tabs'], [name(map.menu ?? []), 'Drive']].filter(([k]) => k) };
      return { ...Object.fromEntries(Object.entries(lists).map(([k, l]) => [k, amount(p, l)])), ...ways, words: told.words };
    },
    /** What does each thing in the layout that is in use, or null for a radio, whose switches are set up elsewhere. */
    bound(p, layout, radio) { return mapper.map(p, radio) ?? (standard(p) && !radio ? PRESETS[layout] ?? PRESETS.sticks : null); },
    get busy() { return !!listen; },
    read(p, map) {
      const at = Object.fromEntries(NAMES.map((n) => [n, amount(p, map[n])])); out.actions.length = 0; out.step = 0;
      Object.assign(out, { forward: at.forward - at.reverse, steer: at.right - at.left, x: at.camRight - at.camLeft, y: at.camUp - at.camDown, centre: at.centre > 0.5 });
      // Whatever is held down while you map it, or as you plug it in, only counts once it has been let go.
      for (const n of PRESSED) { const on = at[n] > (edge[n] ? 0.35 : 0.5); if (on && !edge[n] && !held) { if (n === 'faster') out.step = 1; else if (n === 'slower') out.step = -1; else if (n !== 'centre') out.actions.push(n); } edge[n] = on; }
      held = false; const sum = NAMES.map((n) => at[n]); out.moved = !!was && sum.some((v, i) => Math.abs(v - was[i]) > 0.05); was = sum;
      if (listen) { held = true; Object.assign(out, { forward: 0, steer: 0, x: 0, y: 0, centre: false, step: 0 }); out.actions.length = 0; } return out;
    },
    draw() {
      const p = mapper.active(), pads = mapper.pads(), box = el('div', { className: 'mapping' }); drawn = null; sign = signature();
      if (!p) { box.append(el('p', { textContent: 'Connect your controller and press any button on it. The browser only shows it after that.' })); return box; }
      const map = mapper.map(p) ?? {}, empty = !NAMES.some((n) => map[n]?.length);
      if (pads.length > 1) { const s = el('select', { id: 'which-pad', ariaLabel: 'Controller' }, ...pads.map((q, i) => el('option', { value: i, textContent: `${i + 1}: ${q.id.replace(/\s*\(.*$/, '')}`, selected: q === p || q.index === p.index }))); s.onchange = () => { const q = pads[s.value]; chosen = { index: q.index, id: q.id }; stop(); }; box.append(el('div', { className: 'row' }, el('label', { htmlFor: 'which-pad', textContent: 'Controller' }), s)); }
      const say = el('p', { className: 'say', role: 'status' }), bar = el('div', { className: 'tabs' }); let wait = null; box.append(el('div', { className: `top${listen ? ' ask' : ''}` }, say, bar));
      if (listen) {
        say.classList.add('ask'); say.append(el('b', { textContent: ACTIONS[listen.action].label }), ' ', el('span', { textContent: ask(listen.action) }));
        if (listen.queue) bar.append(el('button', { textContent: 'Skip', onclick: () => next() })); bar.append(el('button', { textContent: listen.queue ? 'Stop' : 'Cancel', onclick: () => stop() })); if (listen.pad) bar.append(wait = el('span', { className: 'wait-for' }));
      } else {
        say.textContent = note || (empty ? 'Nothing is mapped yet. Go through everything once, or set single lines below.' : 'Press something on the controller and its line lights up.');
        bar.append(el('button', { className: empty ? 'go' : '', textContent: 'Set all, one by one', onclick: () => { note = ''; idle = 0; hear(NAMES[0], undefined, NAMES.slice(1)); } }), empty ? '' : el('button', { textContent: 'Clear all', onclick: () => { all[p.id] = {}; keep(); note = ''; changed(); } }), standard(p) ? el('button', { textContent: 'Back to standard', onclick: () => { all[p.id] = structuredClone(PRESETS.sticks); keep(); note = ''; changed(); } }) : '');
      }
      drawn = { rows: {}, say, wait };
      for (const n of NAMES) {
        if (ACTIONS[n].head) box.append(el('h2', { textContent: ACTIONS[n].head })); const chips = el('span', { className: 'chips' }), waits = listen?.action === n, line = el('div', { className: `line${waits ? ' wait' : ''}` }, el('span', { textContent: ACTIONS[n].label }), chips, el('i'));
        (map[n] ?? []).forEach((x, i) => { const t = nameOf(x, standard(p)); chips.append(el('span', { className: 'chip' }, el('button', { textContent: waits && listen.at === i ? 'Press it' : t, title: 'Change', ariaLabel: `${ACTIONS[n].label}: ${t}, change`, onclick: () => hear(n, i) }), el('button', { textContent: '×', title: 'Remove', ariaLabel: `Remove ${t} from ${ACTIONS[n].label}`, onclick: () => { const m = edit(p); m[n].splice(i, 1); keep(); note = ''; changed(); } }))); });
        const more = map[n]?.length; if (waits && listen.at === undefined) chips.append(el('span', { className: 'chip' }, el('button', { textContent: 'Press it', disabled: true }))); else if (!listen) chips.append(el('button', { className: 'add', textContent: more ? '+' : 'Set', title: more ? 'Add another' : '', ariaLabel: more ? `Add another for ${ACTIONS[n].label}` : `Set ${ACTIONS[n].label}`, onclick: () => hear(n) }));
        drawn.rows[n] = line; box.append(line);
      }
      return box;
    },
    /** Every frame while the menu is open: listens, and lights up what you press. `seen`: is the panel on screen? */
    watch(seen, now = performance.now()) {
      if (!seen) { if (listen) stop(); return; }
      if (signature() !== sign) { listen = null; held = true; changed(); return; } const p = mapper.active(); if (!p) return;
      if (listen) {
        const l = listen; l.since ??= now;
        // The button that started this has to be let go first.
        if (!l.ear) { if (now - l.since < 1500 && (p.buttons.some((q) => q.pressed) || amount(p, map1(p).choose) > 0.3)) return; l.ear = capture(p); l.since = now; }
        // No button is free to say "skip" with, so with the controller waiting does it; three times in a row ends the round.
        if (l.pad && !l.ear.touched) { const left = Math.ceil((WAIT - now + l.since) / 1000); if (left <= 0) { if (l.queue && ++idle < 3) next(); else stop(); return; } if (left !== l.left) { l.left = left; drawn?.wait?.replaceChildren(`${l.queue && idle < 2 ? 'Skips' : l.queue ? 'Stops' : 'Cancels'} in ${left}`); } } const got = l.ear.step(p, now); if (l.ear.touched && !l.told) { l.told = true; drawn?.say.querySelector('span')?.replaceChildren('Got it. Let go.'); } if (!got) return;
        idle = 0; const { from, paired } = assign(edit(p), l.action, got, l.queue ? 0 : l.at, !!l.queue); keep();
        note = `${ACTIONS[l.action].label} is ${nameOf(got, standard(p))}.${from ? ` It no longer does ${ACTIONS[from].label.toLowerCase()}.` : ''}${paired ? ` The other way does ${ACTIONS[ACTIONS[l.action].opposite].label.toLowerCase()}.` : ''}`;
        if (l.queue) next(paired ? ACTIONS[l.action].opposite : null); else stop(); return;
      }
      if (drawn) { const map = mapper.map(p) ?? {}; for (const n of NAMES) { const v = amount(p, map[n]), e = drawn.rows[n]; e.style.setProperty('--v', v.toFixed(2)); e.classList.toggle('on', v > 0.05); } }
    },
  };
  const WAIT = 8000, map1 = (p) => mapper.map(p) ?? {};
  const signature = () => { const p = mapper.active(); return mapper.pads().map((q) => q.index + q.id).join('|') + (p ? `>${p.index}` : ''); };
  const ask = (n) => (ACTIONS[n].opposite ? 'Push the stick all the way, or press the button. Then let go.' : 'Press the button, then let go.');
  const edit = (p) => { if (!all[p.id]) all[p.id] = structuredClone(mapper.map(p) ?? {}); return all[p.id]; };
  function hear(action, at, queue = null) { listen = { action, at, queue, ear: null, told: false, pad: byPad() }; changed(); }
  function stop() { listen = null; held = true; changed(); }
  /** On to the next action of the round. */
  function next(skip = null) { const q = listen.queue.filter((n) => n !== skip); if (q.length) hear(q[0], undefined, q.slice(1)); else { note = 'All done. Try it: what you press lights up.'; stop(); } }
  // Esc stops listening instead of closing the menu.
  globalThis.addEventListener?.('keydown', (e) => { if (listen && e.code === 'Escape') { e.stopImmediatePropagation(); e.preventDefault(); stop(); } }, true);
  return mapper;
}
