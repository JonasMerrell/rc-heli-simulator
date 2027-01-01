// The Players page of the menu: your name, the room you drive in, and who else is there.
import { $, el } from './page.js';
import { VEHICLES } from './vehicles.js';
import { SITES } from './scenery.js';
import { colourOf } from './others.js';

/**
 * `cfg`: name, room, server and online are kept there; `goTo(player)`: drives next to someone; `follow(map)`: changes
 * to their map; `join()` and `leave()` do what they say. `page`: was this page opened from a file, not from a server?
 */
export function playersTab({ net, cfg, save, map, page, join, leave, goTo, follow }) {
  const s = $('#players'); let sign = '';
  const line = (label, input, small) => el('div', { className: 'row wide' }, el('label', { htmlFor: input.id, textContent: label }), input, small ? el('small', { textContent: small }) : null);
  const field = (id, key, max, ph) => { const i = el('input', { type: 'text', id, value: cfg[key], maxLength: max, placeholder: ph, autocomplete: 'off', spellcheck: false }); i.onchange = () => { cfg[key] = i.value.trim(); save(); if (key === 'name' && net.status !== 'off') net.rename(cfg.name); }; i.onkeydown = (e) => { if (e.key === 'Enter') i.blur(); e.stopPropagation(); }; return i; };
  const word = { connecting: 'Connecting…', lost: 'The connection is gone. Trying again…' };
  function draw() {
    const at = s.scrollTop, on = net.status !== 'off', here = map(), all = [...net.players.values()], kids = [];
    if (!on) {
      kids.push(el('p', { textContent: 'Drive together with everyone who opens this page: you see each other, and you can bump, push and block each other.' }), line('Your name', field('p-name', 'name', 16, 'Driver')), line('Room', field('p-room', 'room', 24, 'Everyone'), 'Leave it empty to meet everyone. Type the same word as your friends to be on your own.'));
      if (page) kids.push(line('Server', field('p-server', 'server', 120, 'the address of the game'), 'This page was opened from a file. Type the web address where the game is hosted.'));
      kids.push(el('button', { id: 'p-join', className: 'go', textContent: 'Join', onclick: join }));
    } else {
      const me = net.me ?? {}; kids.push(el('p', { className: net.status === 'on' ? 'state on' : 'state', role: 'status', textContent: word[net.status] ?? `You are in ${me.room && me.room !== 'everyone' ? `the room “${me.room}”` : 'the room for everyone'}.` }));
      const row = (id, name, info, mine) => el('div', { className: 'player' }, el('i', { style: `background:${mine ? '#fff' : colourOf(id)}` }), el('span', {}, el('b', { textContent: name + (mine ? ' (you)' : '') }), el('small', { textContent: `${VEHICLES[info?.truck]?.name ?? 'Truck'}, ${SITES[info?.map]?.name ?? 'choosing a map'}` })),
        mine ? null : info?.map === here ? el('button', { textContent: 'Go there', ariaLabel: `Go to ${name}`, onclick: () => goTo(id) }) : SITES[info?.map] ? el('button', { textContent: 'Same map', ariaLabel: `Go to the map of ${name}`, onclick: () => follow(info.map) }) : null);
      kids.push(row(-1, me.name ?? cfg.name, { truck: cfg.truck, map: here }, true), ...all.map((p) => row(p.id, p.name, p.info)));
      if (net.status === 'on' && !all.length) kids.push(el('p', { textContent: 'Nobody else is here yet. They only have to open this page and join.', style: 'margin-top:12px' }));
      kids.push(el('button', { id: 'p-leave', textContent: 'Leave', onclick: leave, style: 'width:100%;margin-top:16px' }));
    }
    if (net.problem) kids.push(el('p', { className: 'state bad', role: 'alert', textContent: net.problem }));
    s.replaceChildren(...kids); s.scrollTop = at;
  }
  return {
    draw,
    /** Draws the page again when something on it changed, but not while you type. */
    watch() { const now = JSON.stringify([net.status, net.problem, net.me?.name, net.me?.room, map(), cfg.truck, [...net.players.values()].map((p) => [p.id, p.name, p.info?.truck, p.info?.map])]); if (now === sign || s.contains(document.activeElement) && document.activeElement.type === 'text') return; sign = now; draw(); const t = $('nav [data-tab=players] sup'); t.textContent = net.status === 'on' ? net.players.size + 1 : ''; },
  };
}
