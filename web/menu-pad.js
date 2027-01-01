// Using the menu with a controller: the D-pad or left stick goes from thing to thing, one button chooses, one goes back,
// two change tabs. mapping.js knows which buttons those are.
import { $, el } from './page.js';

const FIRST = 420, AGAIN = 120, SLOW = 280, FAST = 50, WAYS = ['up', 'down', 'left', 'right'];

/**
 * `read()`: what the controller does right now, or null; see `menu` in mapping.js. `busy()`: is something else listening to it?
 * `steps()`: is the radio being set up? Then its sticks move for that, and the buttons only answer its questions.
 * `back()`: leaves the menu, if there is something to go back to; true if it did. `click`: the sound of it.
 */
export function createMenuPad({ read, busy, steps, back, click }) {
  const menu = $('#menu'), body = document.body, hint = el('p', { id: 'pad-hint', hidden: true }); $('#menu footer').append(hint);
  let on = false, way = null, again = 0, was = {}, armed = {}, lost = null, words = '', open = false;
  const tabs = () => [...menu.querySelectorAll('nav button')], tab = () => menu.querySelector('nav [aria-selected=true]'), page = () => menu.querySelector('section:not([hidden])');
  const items = (box) => [...box.querySelectorAll('button, select, input')].filter((e) => !e.disabled && e.getClientRects().length), here = () => (menu.contains(document.activeElement) ? document.activeElement : null);
  const place = (e) => e.getBoundingClientRect(), nameOf = (e) => e.id || e.ariaLabel || e.textContent;

  function go(e) {
    if (!e) return; e.focus({ preventScroll: true, focusVisible: true }); lost = { name: nameOf(e), at: items(page()).indexOf(e), tab: tab(), page: page().contains(e) };
    if (!lost.page) return; const s = page(), list = items(s);
    // The first and last thing bring what stands above and below them into view.
    if (e === list[0]) s.scrollTop = 0; else { const r = place(e.closest('.row, .line') ?? e), b = place(s), top = menu.querySelector('.top.ask')?.offsetHeight ?? 0; if (r.top < b.top + top + 44) s.scrollTop -= b.top + top + 44 - r.top; else if (r.bottom > b.bottom - 44) s.scrollTop += r.bottom - b.bottom + 44; }
  }
  /** What is chosen on this page, or the first thing on it. */
  const start = () => { const s = page(), list = items(s); return list.find((e) => e.matches('.map[aria-pressed=true], .truck[aria-pressed=true]')) ?? list[0] ?? $('#go'); };
  /** Choosing often draws the page again: finds the same thing on the new one. */
  function regain() { if (!lost) return start(); if (!lost.page || lost.tab !== tab()) return lost.page ? start() : [...menu.querySelectorAll('header button, nav button, footer button')].find((e) => nameOf(e) === lost.name) ?? (lost.name === 'go' ? null : start()); const list = items(page()); return (list[lost.at] && nameOf(list[lost.at]) === lost.name ? list[lost.at] : list.find((e) => nameOf(e) === lost.name)) ?? list[Math.max(0, Math.min(list.length - 1, lost.at))] ?? $('#go'); }
  function show(t) { t.click(); go(start()); }
  const turn = (by) => { const all = tabs(), t = all[(all.indexOf(tab()) + by + all.length) % all.length]; t.click(); return t; };

  /** The nearest thing above, below or beside `e` in a list. */
  function nearest(e, list, dir) {
    const a = place(e), mid = (a.left + a.right) / 2, high = (a.top + a.bottom) / 2; let best = null, least = 1e9;
    for (const q of list) {
      if (q === e) continue; const r = place(q), x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2; let d;
      if (dir === 'left' || dir === 'right') { if (Math.min(a.bottom, r.bottom) - Math.max(a.top, r.top) < 4) continue; d = (x - mid) * (dir === 'right' ? 1 : -1); if (d <= 1) continue; }
      else { const off = (y - high) * (dir === 'down' ? 1 : -1), clear = dir === 'down' ? r.top - a.bottom : a.top - r.bottom; if (off < 8 || clear < -8) continue; d = clear * 20 + Math.abs(x - mid); }
      if (d < least) { least = d; best = q; }
    } return best;
  }
  function move(dir) {
    const e = here(); if (!e) return go(regain()); const s = page(), side = dir === 'left' ? -1 : dir === 'right' ? 1 : 0;
    if (side && e.tagName === 'SELECT') { const n = e.selectedIndex + side; if (n >= 0 && n < e.options.length) { e.selectedIndex = n; e.dispatchEvent(new Event('change', { bubbles: true })); click(); } return; }
    if (side && e.type === 'range') { if (side > 0) e.stepUp(); else e.stepDown(); e.dispatchEvent(new Event('input', { bubbles: true })); return; }
    if (e.closest('nav')) { if (side) { const t = turn(side); t.focus({ focusVisible: true }); lost = { name: nameOf(t), page: false }; return; } if (dir === 'down') return go(items(s)[0] ?? $('#go')); return go(items(menu.querySelector('header'))[0]); }
    if (e.closest('header')) { if (dir === 'down') go(tab()); return; }
    if (e.closest('footer')) { if (dir !== 'up') return; const b = place(s), seen = items(s).filter((q) => place(q).bottom <= b.bottom + 2 && place(q).top >= b.top - 2), low = Math.max(...seen.map((q) => place(q).bottom)), last = seen.filter((q) => place(q).bottom > low - 12); return go(last.at(-1) ?? tab()); }
    const to = nearest(e, items(s), dir);
    // A page may go on in words after its last button: that scrolls by before the focus moves on.
    if (!to && dir === 'down' && s.scrollTop + s.clientHeight < s.scrollHeight - 4) { s.scrollTop += 110; return; } if (!to && dir === 'up' && s.scrollTop > 4 && items(s)[0] !== e) { s.scrollTop -= 110; return; }
    go(to ?? (dir === 'down' ? $('#go') : dir === 'up' ? tab() : null));
  }
  function choose() {
    const e = here(); if (!e) return go(regain());
    if (e.tagName === 'SELECT') { e.selectedIndex = (e.selectedIndex + 1) % e.options.length; e.dispatchEvent(new Event('change', { bubbles: true })); click(); return; }
    if (e.type === 'range' || e.disabled) return; if (e.closest('nav')) return show(e); e.click();
  }
  const leave = () => { if (!on) return; on = false; body.classList.remove('by-pad'); hint.hidden = true; };
  // A mouse, a finger or the keyboard takes over again.
  for (const t of ['pointerdown', 'pointermove', 'keydown']) addEventListener(t, (e) => { if (t !== 'pointermove' || Math.hypot(e.movementX, e.movementY) > 3) leave(); }, true);

  return {
    get on() { return on; },
    update(now, dt) {
      const r = read(), is = !menu.hidden; if (is !== open) { open = is; way = null; armed = {}; } if (!r) { leave(); was = {}; armed = {}; return; }
      // Only what was let go since the menu opened counts, so a stick you still hold does nothing, nor does a throttle that rests at one end.
      const press = {}; for (const k of ['choose', 'back', 'prev', 'next']) { const v = r[k] > (was[k] ? 0.35 : 0.5); press[k] = v && !was[k]; was[k] = v; }
      for (const k of WAYS) if (r[k] < 0.35) armed[k] = true; if (!is || busy()) { way = null; armed = {}; return; }
      if (steps()) { way = null; armed = {}; const all = items(page()), b = press.choose ? all.find((e) => e.matches('.go')) : press.back ? all.at(-1) : null; if (on) b?.click(); return; }
      const strong = WAYS.filter((k) => armed[k] && r[k] > (k === way ? 0.4 : 0.6)).sort((a, b) => r[b] - r[a])[0] ?? null, any = strong || press.choose || press.back || press.prev || press.next;
      if (any && !on) { on = true; body.classList.add('by-pad'); hint.hidden = false; if (!here()) { lost = null; go(start()); way = strong; again = now + FIRST; if (!press.prev && !press.next) return; } else go(here()); }
      if (!on) return; if (r.words !== words) { words = r.words; hint.replaceChildren(...words.map(([k, t]) => el('span', {}, el('b', { innerHTML: k }), ` ${t}`))); }
      if (!here()) { const e = regain(); if (e && !e.disabled) go(e); }
      if (press.prev || press.next) { turn(press.next ? 1 : -1); go(start()); } else if (press.choose) choose(); else if (press.back) { if (!back()) go($('#go')); }
      const e = here(), side = strong === 'left' || strong === 'right', pace = side && e?.tagName === 'SELECT' ? SLOW : side && e?.type === 'range' ? FAST : AGAIN;
      if (strong !== way) { way = strong; again = now + FIRST; if (strong) move(strong); } else if (strong && now > again) { again = now + pace; move(strong); }
      if (Math.abs(r.scroll) > 0.15) page().scrollTop += r.scroll * 900 * dt;
    },
  };
}
