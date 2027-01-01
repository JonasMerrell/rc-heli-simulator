// What the browser does for the game: a place to draw, files, keys, mouse, fingers, controllers, sound, a line to the
// server, and things to keep. Everything else is in game.wasm.
import { glHost } from './gl.js';
const $ = (i) => document.getElementById(i), canvas = $('view'), field = $('field'), utf = new TextEncoder(), read = new TextDecoder(), say = (t) => { $('say').textContent = t; };
const bytes = async (name) => { const e = $(`a:${name}`); return e ? new Uint8Array(await (await fetch(`data:application/octet-stream;base64,${e.textContent}`)).arrayBuffer()) : null; };
const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' });
if (!gl) { say('This browser can’t show the game: it has no WebGL 2.'); throw new Error('no WebGL 2'); }

let x, game, told = '', news = ''; const words = (p, n) => read.decode(new Uint8Array(x.memory.buffer, p >>> 0, n >>> 0)), kept = { get: (k) => { try { return localStorage.getItem(k) ?? ''; } catch { return ''; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* it is not kept, then */ } } };
/** Calls `f` with texts, bytes and lists of numbers, each lent to the game as a place and a length. */
function call(f, ...a) {
  const lent = [], args = a.flatMap((v) => {
    if (typeof v === 'number' || typeof v === 'bigint') return [v]; const b = typeof v === 'string' ? utf.encode(v) : v, p = x.blood_alloc(b.byteLength || 1, 16) >>> 0;
    new Uint8Array(x.memory.buffer, p, b.byteLength).set(new Uint8Array(b.buffer, b.byteOffset, b.byteLength)); lent.push([p, b.byteLength || 1]); return [p, b.length];
  });
  const r = x[f](...args); for (const [p, n] of lent) x.blood_free(p, n); return r;
}

// ---- Things the game asks for; none of them may call it back at once ------------------------------------------------------
const lines = new Map(), later = [];
const env = {
  ...glHost(gl, () => x.memory.buffer), c_tell: (p, n) => { told = words(p, n); }, c_read: (p, n) => { news = words(p, n); }, c_keep: (p, n, q, m) => kept.set(words(p, n), words(q, m)),
  c_want: (p, n) => { const name = words(p, n); bytes(name).then((b) => (b ? call('c_file', game, name, b) : call('c_missing', game, name))); },
  c_ask: (what) => { if (what === 0) fill(); else wake(); },
  c_dial: (line, p, n) => {
    const tell = (what, data = new Uint8Array(0)) => { if (lines.has(line)) call('c_wire', game, performance.now(), line, what, data); };
    let w; try { w = new WebSocket(words(p, n)); } catch (e) { lines.set(line, null); later.push(() => tell(e.name === 'SecurityError' ? 3 : 2)); return; }
    lines.set(line, w); w.binaryType = 'arraybuffer'; w.onopen = () => tell(0); w.onclose = () => { tell(1); lines.delete(line); };
    w.onmessage = (e) => (typeof e.data === 'string' ? tell(4, utf.encode(e.data)) : tell(5, new Uint8Array(e.data)));
  },
  c_hang_up: (line) => { const w = lines.get(line); lines.delete(line); w?.close(); },
  c_send: (line, text, p, n) => { const w = lines.get(line); if (w?.readyState === 1) w.send(text ? words(p, n) : new Uint8Array(x.memory.buffer, p >>> 0, n >>> 0).slice()); },
};

// ---- Sound: bits of it are laid one behind the other, a little ahead of time ------------------------------------------------
const RATE = 48000, BIT = 512; let sound = null, next = 0, room = 0; try { sound = new AudioContext({ latencyHint: 'interactive', sampleRate: RATE }); } catch { /* without sound, then */ }
const wake = () => { if (sound && sound.state !== 'running' && !document.hidden) sound.resume().catch(() => {}); };
function play() {
  if (!sound || sound.state !== 'running') return; const now = Math.ceil(sound.currentTime * RATE), ahead = Math.round(RATE * 0.07);
  if (next < now + 128) next = now + Math.round(RATE * 0.03); room ||= x.blood_alloc(BIT * 8, 16) >>> 0;
  while (next < now + ahead) {
    x.c_hear(game, room, BIT * 2); const all = new Float32Array(x.memory.buffer, room, BIT * 2), b = sound.createBuffer(2, BIT, RATE), l = b.getChannelData(0), r = b.getChannelData(1); for (let i = 0; i < BIT; i++) { l[i] = all[i * 2]; r[i] = all[i * 2 + 1]; }
    const s = sound.createBufferSource(); s.buffer = b; s.connect(sound.destination); s.start(next / RATE); next += BIT;
  }
}

// ---- The whole screen --------------------------------------------------------------------------------------------------------
const page = document.documentElement, isFull = () => !!(document.fullscreenElement ?? document.webkitFullscreenElement), coarse = matchMedia('(any-pointer: coarse)').matches;
const tellFull = (failed = 0) => { if (game) call('c_full', game, coarse && navigator.standalone !== true ? 1 : 0, isFull() ? 1 : 0, failed); };
async function fill() {
  if (isFull()) { (document.exitFullscreen ?? document.webkitExitFullscreen).call(document); return; }
  try { const go = page.requestFullscreen ?? page.webkitRequestFullscreen; if (!go) throw new Error('unsupported'); await go.call(page, { navigationUI: 'hide' }); screen.orientation?.lock?.('landscape').catch(() => {}); } catch { tellFull(1); }
}
for (const e of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(e, () => tellFull());

// ---- Keys, mouse and fingers -------------------------------------------------------------------------------------------------
/** The keyboard of a phone comes up for an input field, so one that nobody sees stands in for the game's own. */
let typed = ''; const typing = () => (x.c_look(game) & 4) !== 0;
function lookAgain() {
  const n = x.c_look(game); canvas.style.cursor = ['default', 'pointer', 'text', 'none'][n & 3]; if (!coarse) return;
  if (n & 4 && document.activeElement !== field && !ownText(document.activeElement)) { x.c_field(game, 0); field.value = typed = told; field.focus({ preventScroll: true }); } else if (!(n & 4) && document.activeElement === field) field.blur();
}
field.addEventListener('input', () => {
  let i = 0; const now = field.value; while (i < typed.length && i < now.length && typed[i] === now[i]) i++;
  for (let n = [...typed.slice(i)].length; n > 0; n--) call('c_key', game, 'Backspace', 1); if (now.length > i) call('c_text', game, now.slice(i)); typed = now;
});
const inField = (e) => (e.target === field || (coarse && ownText(e.target))) && e.key !== 'Enter' && e.key !== 'Escape' && e.key !== 'Tab';
addEventListener('keydown', (e) => {
  if (!game || inField(e) || e.isComposing || e.key === 'Dead' || e.key === 'Process') return; wake(); const command = e.ctrlKey || e.metaKey; if (e.altKey || (command && !typing())) return;
  const used = call('c_key', game, e.code || e.key, 1 | (e.repeat ? 2 : 0) | (e.shiftKey ? 4 : 0) | (command ? 8 : 0));
  if (!command && [...e.key].length === 1 && typing()) { call('c_text', game, e.key); e.preventDefault(); } else if (used) e.preventDefault(); lookAgain();
});
addEventListener('keyup', (e) => { if (e.code === 'Space' && reader.contains(e.target)) e.preventDefault(); if (game) call('c_key', game, e.code || e.key, 0); });
for (const k of ['copy', 'cut']) document.addEventListener(k, (e) => { if (!game || !typing() || e.target === field) return; x.c_field(game, 1); if (!told) return; e.clipboardData.setData('text/plain', told); e.preventDefault(); if (k === 'cut') call('c_key', game, 'Backspace', 1); });
document.addEventListener('paste', (e) => { if (!game || !typing() || e.target === field) return; call('c_text', game, e.clipboardData.getData('text/plain')); e.preventDefault(); });
const point = (when) => (e) => {
  if (!game || (e.pointerType === 'mouse' && when !== 1 && e.button !== 0)) return; if (when === 0) { wake(); try { canvas.setPointerCapture(e.pointerId); } catch { /* it is gone already */ } }
  for (const p of when === 1 ? [e.getCoalescedEvents?.().at(-1) ?? e] : [e]) x.c_pointer(game, e.pointerId >>> 0, when, p.clientX, p.clientY, e.pointerType === 'mouse' ? 0 : 1); lookAgain();
};
canvas.addEventListener('pointerdown', point(0)); canvas.addEventListener('pointermove', point(1)); canvas.addEventListener('pointerup', point(2)); canvas.addEventListener('pointercancel', point(3));
canvas.addEventListener('wheel', (e) => { if (game) x.c_wheel(game, e.clientX, e.clientY, e.deltaY * [1, 24, 400][e.deltaMode]); e.preventDefault(); }, { passive: false });
for (const k of ['contextmenu', 'touchstart', 'touchmove', 'gesturestart']) canvas.addEventListener(k, (e) => e.preventDefault(), { passive: false });
document.addEventListener('visibilitychange', () => { if (!game) return; x.c_away(game, document.hidden ? 1 : 0); if (document.hidden) sound?.suspend(); else sound?.resume().catch(() => {}); });
addEventListener('blur', () => { for (const k of ['ShiftLeft', 'ShiftRight']) if (game) call('c_key', game, k, 0); });

// ---- For screen readers: what the canvas shows, as real elements (see menu/src/mirror.blood) ------------------------------------
const reader = $('read'), live = $('live'), things = new Map(), ownText = (e) => e?.type === 'text' && reader.contains(e), TAGS = { check: 'input', range: 'input', text: 'input', select: 'select', h1: 'h1', h2: 'h2', p: 'p' };
let quiet = false, focused = '';
const put = (e, name, v) => { if (v === undefined || v === null) e.removeAttribute(name); else if (e.getAttribute(name) !== `${v}`) e.setAttribute(name, v); }, write = (e, t) => { if (e.textContent !== t) e.textContent = t; };
function make(key, kind) {
  let e = things.get(key); if (e?.kind === kind) return e; e?.remove(); e = document.createElement(TAGS[kind] ?? (kind.startsWith('group') ? 'div' : 'button')); e.kind = kind; things.set(key, e);
  if (e.tagName === 'INPUT') { e.type = kind === 'check' ? 'checkbox' : kind; e.autocomplete = 'off'; } else if (e.tagName === 'BUTTON') e.type = 'button'; if (kind === 'tab' || kind === 'radio') e.setAttribute('role', kind); return e;
}
function fit(e, t) {
  put(e, 'id', `t:${t.i}`); const [l, top, w, h] = t.b, style = `left:${l}px;top:${top}px;width:${w}px;height:${h}px`; if (e.at !== style) { e.at = style; e.style.cssText = style; }
  if (e.tagName === 'BUTTON') write(e, t.n); else put(e, 'aria-label', t.n); put(e, 'aria-disabled', t.off ? 'true' : null); put(e, 'aria-describedby', t.d ? `d:${t.i}` : null);
  const on = t.on === undefined ? null : t.on === 1; if (t.k === 'check') e.checked = on; else put(e, { tab: 'aria-selected', radio: 'aria-checked' }[t.k] ?? 'aria-pressed', on);
  if (t.k === 'select') { if (e.options.length !== t.o.length || t.o.some((o, i) => e.options[i].text !== o)) e.replaceChildren(...t.o.map((o) => new Option(o))); if (e.selectedIndex !== t.v) e.selectedIndex = t.v; }
  if (t.k === 'range') { put(e, 'min', t.lo); put(e, 'max', t.hi); put(e, 'step', t.by); if (+e.value !== t.v) e.value = t.v; put(e, 'aria-valuetext', t.t); }
  if (t.k === 'text') { put(e, 'placeholder', t.h); if (e.value !== t.v) e.value = t.v; if (t.c && !coarse && document.activeElement === e) { const [a, b] = t.c; if (e.selectionStart !== Math.min(a, b) || e.selectionEnd !== Math.max(a, b)) e.setSelectionRange(Math.min(a, b), Math.max(a, b)); } }
}
function show(s) {
  const seen = new Set(), rows = [], had = reader.contains(document.activeElement); let n = 0, group = null; quiet = true;
  const use = (key, kind) => { seen.add(key); return make(key, kind); };
  for (const t of s.all) {
    if (!t.g) group = null; else if (group?.name !== t.g) { group = { name: t.g, e: use(`g:${n++}`, 'group'), rows: [] }; put(group.e, 'role', { tab: 'tablist', radio: 'radiogroup' }[t.k] ?? 'group'); put(group.e, 'aria-label', t.g); rows.push(group.e); }
    const to = group?.rows ?? rows; if (group) group.e.rows = to; if (!t.i) { const e = use(`${t.k}:${n++}`, t.k); write(e, t.n); to.push(e); continue; }
    const e = use(t.i, t.k); put(e, 'name', t.i); fit(e, t); to.push(e); if (t.d) { const d = use(`d:${t.i}`, 'p'); put(d, 'id', `d:${t.i}`); write(d, t.d); to.push(d); }
  }
  for (const [key, e] of things) if (!seen.has(key)) { e.remove(); things.delete(key); }
  const lay = (into, list) => list.forEach((e, i) => { if (into.childNodes[i] !== e) into.insertBefore(e, into.childNodes[i] ?? null); if (e.rows) { lay(e, e.rows); e.rows = null; } }); lay(reader, rows);
  put(reader, 'aria-label', s.open ? `Menu, ${s.tab}` : 'Driving'); write(live, s.say);
  // The keyboard is where the menu has it. A phone types into the field of its own.
  const e = things.get(s.focus), now = document.activeElement; if (e && e !== now && now !== field && (s.focus !== focused || had) && !(coarse && e.kind === 'text')) e.focus({ preventScroll: true }); else if (!e && focused && had) now?.blur?.();
  focused = s.focus; quiet = false;
}
const useIt = (e, v) => { if (!game || !e?.name || !things.has(e.name) || quiet) return; wake(); call('c_use', game, e.name, v); lookAgain(); };
reader.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b && b.getAttribute('aria-disabled') !== 'true') useIt(b, ''); });
reader.addEventListener('change', (e) => { const t = e.target; if (t.kind === 'check') useIt(t, ''); else if (t.kind === 'select') useIt(t, `${t.selectedIndex}`); });
reader.addEventListener('input', (e) => { const t = e.target; if (t.kind === 'range' || t.kind === 'text') useIt(t, t.value); });
reader.addEventListener('focusin', (e) => { if (game && !quiet && e.target.name && e.target.name !== focused) { focused = e.target.name; call('c_go', game, focused); } });

// ---- Every picture -----------------------------------------------------------------------------------------------------------
const edges = getComputedStyle($('edges')), side = (k) => parseFloat(edges[`padding${k}`]) || 0;
let took = 0;
function frame(now) {
  const t = performance.now();
  requestAnimationFrame(frame); for (const f of later.splice(0)) f();
  const ratio = devicePixelRatio || 1, w = Math.max(1, Math.round(innerWidth * ratio)), h = Math.max(1, Math.round(innerHeight * ratio)); if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
  for (const p of navigator.getGamepads?.() ?? []) if (p?.connected) call('c_pad', game, p.id, Float64Array.from([p.index, p.mapping === 'standard' ? 1 : 0, p.axes.length, ...p.axes, ...p.buttons.flatMap((b) => [b.pressed ? 1 : 0, b.value])]));
  let waiting = 0; for (const s of lines.values()) waiting += s?.bufferedAmount ?? 0;
  const drawn = call('c_frame', game, Float64Array.from([now, w, h, ratio, side('Top'), side('Right'), side('Bottom'), side('Left'), waiting, took])); if (news) { const s = JSON.parse(news); news = ''; show(s); } play(); if (drawn) took = performance.now() - t;
}
const t0 = performance.now(); x = (await WebAssembly.instantiate(await bytes('game.wasm'), { env })).instance.exports; x.__wasm_call_ctors?.();
game = call('c_new', kept.get('crawler.settings'), kept.get('crawler.buttons'), kept.get('crawler.radio') || kept.get('s1sim.radio'), location.href, Float64Array.from(crypto.getRandomValues(new Uint32Array(4))), coarse && !matchMedia('(any-pointer: fine)').matches ? 1 : 0, RATE);
tellFull(); say(''); requestAnimationFrame(frame);
// For the tools that compare and measure.
window.game = { gl, ready: () => (x.c_look(game) & 8) !== 0, tell: () => { x.c_field(game, 2); return JSON.parse(told); }, hear: (n) => { const p = x.blood_alloc(n * 8, 16) >>> 0; x.c_hear(game, p, n * 2); const r = new Float32Array(x.memory.buffer, p, n * 2).slice(); x.blood_free(p, n * 8); return r; }, memory: () => x.memory.buffer.byteLength, began: t0 };
