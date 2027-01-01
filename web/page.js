// Small things both pages use: files inside the page, settings, building the menu, full screen, and setting up a radio.
export const $ = (q) => document.querySelector(q);
export const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids.filter((k) => k !== null && k !== undefined)); return e; };

// Files are inlined into the page as base64, so it runs from a double-click with no server.
export const hasAsset = (name) => !!document.getElementById(`a:${name}`);
export function getAsset(name) {
  const e = document.getElementById(`a:${name}`);
  if (!e) return Promise.reject(new Error(`${name} is missing`));
  return fetch(`data:${e.dataset.type};base64,${e.textContent.trim()}`).then((r) => r.blob());
}

export const load = (k, d) => { try { return { ...d, ...JSON.parse(localStorage.getItem(k)) }; } catch { return { ...d }; } };
export const store = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private window */ } };

/** The full screen buttons; `say` tells what went wrong. */
export function fullScreen(say) {
  const page = document.documentElement, go = page.requestFullscreen ?? page.webkitRequestFullscreen, isFull = () => !!(document.fullscreenElement ?? document.webkitFullscreenElement);
  function draw() {
    const on = isFull(), text = on ? 'Exit full screen' : 'Full screen';
    for (const b of document.querySelectorAll('.full')) {
      // Opened from the home screen it already fills the display.
      b.hidden = !matchMedia('(any-pointer: coarse)').matches || navigator.standalone === true;
      b.querySelector('path').setAttribute('d', on ? 'M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5' : 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5');
      const s = b.querySelector('span'); if (s) s.textContent = text; else b.ariaLabel = b.title = text;
    }
  }
  async function toggle() {
    if (isFull()) { (document.exitFullscreen ?? document.webkitExitFullscreen).call(document); return; }
    try { if (!go) throw new Error('unsupported'); await go.call(page, { navigationUI: 'hide' }); $('#full-help').hidden = true; } catch {
      const t = 'This browser can’t go full screen.';
      $('#full-help').textContent = `${t} On an iPhone, open this page from a web address, tap Share, then Add to Home Screen, and start it from there.`; $('#full-help').hidden = false; say(t); return;
    }
    // Two thumbs need the wide way round. Not every phone allows this.
    try { await screen.orientation.lock('landscape'); } catch { /* stays as it is held */ }
  }
  for (const b of document.querySelectorAll('.full')) b.onclick = toggle;
  for (const e of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(e, draw);
  draw();
}

/**
 * The Radio tab. `sticks`: what to push for each channel; `switches`: what else to set up, with a way to find it;
 * `middle`: how to ask for the sticks to be centred; `top`: what stands above it; `ready`: what to say about a
 * controller that is not set up here.
 */
export function radioTab(input, { sticks, switches, middle, top = () => [], ready = () => null, none = 'No radio found, using the keyboard' }) {
  const s = $('#radio-tab'), touch = matchMedia('(pointer: coarse)').matches; let wizard = false, state = '';
  function draw() {
    s.replaceChildren(...top(), el('h2', { textContent: 'Your transmitter' })); const p = input.active();
    if (!p) { s.append(el('p', { textContent: 'Plug in a transmitter that has a USB joystick mode, or a USB simulator dongle, then move a stick. The browser only shows it after you move something.' })); return; }
    s.append(el('p', { textContent: `Found ${p.id}.` }), el('div', { style: 'margin-top:12px;display:flex;gap:10px' },
      el('button', { className: 'go', textContent: input.calibrated ? 'Set up again' : 'Set up the sticks', onclick: run }),
      input.calibrated ? el('button', { textContent: 'Forget', onclick: () => { input.forget(); draw(); } }) : null));
  }
  async function run() {
    const w = input.learn(); if (!w) return;
    wizard = true; let stop = false;
    const say = el('p', { style: 'font-size:21px;color:var(--ink);min-height:4em' }), next = el('button', { className: 'go', textContent: 'Next' });
    s.replaceChildren(say, el('div', { style: 'display:flex;gap:10px' }, next, el('button', { textContent: 'Cancel', onclick: () => { stop = true; next.click(); } })));
    const click = () => new Promise((r) => { next.onclick = r; }), until = (f) => new Promise((r) => { const t = () => (stop || f() ? r() : requestAnimationFrame(t)); t(); }), finish = () => { wizard = false; draw(); };
    say.textContent = 'Move both sticks all the way around their edges a few times. Then press Next.';
    let going = true; const sweep = () => { if (going) { w.sweep(); requestAnimationFrame(sweep); } }; sweep();
    await click(); going = false; if (stop) return finish();
    say.textContent = middle; await click(); if (stop) return finish(); w.centre();
    next.hidden = true;
    for (const [ch, t] of sticks) {
      say.textContent = `${t} and hold it.`; await until(() => w.detect(ch)); if (stop) return finish();
      say.textContent = 'Got it. Back to the middle.'; await until(() => w.released(ch)); if (stop) return finish();
    }
    for (const [t, found] of switches) {
      // Leave the last switch where it is before looking for the next.
      await until(() => w.still()); if (stop) return finish();
      w.baseline(); next.hidden = false; next.textContent = 'Skip'; let skip = false; next.onclick = () => { skip = true; };
      say.textContent = t; await until(() => skip || found(w)); if (stop) return finish();
    }
    w.save(); finish();
  }
  return {
    draw, get busy() { return wizard; },
    /** Shows what is plugged in while the menu is open. */
    watch() {
      if ($('#menu').hidden) return; const p = input.active(), name = p ? p.id.replace(/\s*\(.*$/, '').slice(0, 30) : '';
      const now = p ? (input.calibrated ? `${name} is set up` : ready(p, name) ?? (p.mapping === 'standard' ? `${name} connected` : `${name} needs setup: open Radio`)) : touch ? 'Touch sticks' : none;
      if (now !== state) { state = now; $('#radio').textContent = now; if (!wizard) draw(); }
    },
  };
}
