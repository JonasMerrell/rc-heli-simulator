// Small pictures of the buttons on a controller and the keys on a keyboard, to stand next to what they do.
const COLOR = { A: '#8fe36b', B: '#ff7b6b', X: '#7cb8ff', Y: '#ffd34d' }, PLAIN = '#f1f4ec', DARK = '#1c211e', EDGE = '#8b968d';
const svg = (w, inside, name) => `<svg class="glyph" viewBox="0 0 ${w} 24" style="width:${w / 24}em" role="img" aria-label="${name}">${inside}</svg>`;
const words = (x, t, size, fill = PLAIN) => `<text x="${x}" y="12.5" text-anchor="middle" dominant-baseline="central" font-size="${size}" fill="${fill}">${t}</text>`;
const round = (inside) => `<circle cx="12" cy="12" r="10.8" fill="${DARK}" stroke="${EDGE}" stroke-width="1.4"/>${inside}`;
const wide = (t, name, r = 5) => { const w = Math.max(24, 12 + t.length * 8.4); return svg(w, `<rect x="1" y="2.5" width="${w - 2}" height="19" rx="${r}" fill="${DARK}" stroke="${EDGE}" stroke-width="1.4"/>${words(w / 2, t, 14)}`, name); };
const ARM = ['M9 9V2.5h6V9l-3 3z', 'M15 9h6.5v6H15l-3-3z', 'M15 15v6.5H9V15l3-3z', 'M9 15H2.5V9H9l3 3z'];
/** A D-pad with some of its arms lit: 0 is up, then clockwise. */
const cross = (lit, name) => svg(24, `<path d="M8 1.5h8V8h6.5v8H16v6.5H8V16H1.5V8H8z" fill="${DARK}" stroke="${EDGE}" stroke-width="1.4" stroke-linejoin="round"/>${lit.map((k) => `<path d="${ARM[k]}" fill="${PLAIN}"/>`).join('')}`, name);
const thumb = (letter, inside, name) => svg(24, round(`${inside}${words(12, letter, 11)}`), name), point = (deg) => `<path d="M12 2.2l3 3.6H9z" fill="${PLAIN}" transform="rotate(${deg} 12 12)"/>`;
const SONY = { 0: ['Cross', '#9db8ff', '<path d="M7.5 7.5l9 9M16.5 7.5l-9 9"/>'], 1: ['Circle', '#ff8d85', '<circle cx="12" cy="12" r="5"/>'], 2: ['Square', '#f0a3d6', '<path d="M7.5 7.5h9v9h-9z"/>'], 3: ['Triangle', '#7fdcc0', '<path d="M12 6.4l5.4 9.4H6.6z"/>'] };

/** An input of mapping.js as a picture. `standard`: does the browser know what is where on this controller? `id`: its name. */
export function icon(i, standard, id = '') {
  if (i.hat !== undefined) { const lit = i.hat % 2 ? [(i.hat - 1) / 2, ((i.hat + 1) / 2) % 4] : [i.hat / 2]; return cross(lit, 'D-pad'); }
  if (i.b === undefined) { const plus = i.to > i.from; if (!standard || i.a > 3) return wide(`${i.a + 1}${plus ? '+' : '−'}`, `Axis ${i.a + 1}`, 9); return thumb(i.a < 2 ? 'L' : 'R', point(i.a % 2 ? (plus ? 180 : 0) : plus ? 90 : 270), `${i.a < 2 ? 'Left' : 'Right'} stick`); }
  if (!standard || i.b > 16) return i.b < 99 ? svg(24, round(words(12, i.b + 1, 13)), `Button ${i.b + 1}`) : wide(String(i.b + 1), `Button ${i.b + 1}`);
  const sony = /054c|playstation|dualshock|dualsense|sony/i.test(id);
  if (i.b < 4) { if (sony) { const [name, c, d] = SONY[i.b]; return svg(24, round(`<g fill="none" stroke="${c}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round">${d}</g>`), name); } const t = 'ABXY'[i.b]; return svg(24, round(words(12, t, 15, COLOR[t])), t); }
  if (i.b < 8) { const t = (sony ? ['L1', 'R1', 'L2', 'R2'] : ['LB', 'RB', 'LT', 'RT'])[i.b - 4]; return wide(t, t); }
  if (i.b === 8) return svg(24, round(sony ? `<path d="M12 6.5v4M8 7.5l1.5 3.4M16 7.5l-1.5 3.4" stroke="${PLAIN}" stroke-width="1.8" stroke-linecap="round"/><rect x="8" y="12.6" width="8" height="4" rx="1" fill="${PLAIN}"/>` : `<g fill="${DARK}" stroke="${PLAIN}" stroke-width="1.7"><path d="M6.8 7h7v6h-7z"/><path d="M10.2 10.6h7v6h-7z"/></g>`), sony ? 'Share' : 'Back');
  if (i.b === 9) return svg(24, round(`<path d="M7.2 8.2h9.6M7.2 12h9.6M7.2 15.8h9.6" stroke="${PLAIN}" stroke-width="1.9" stroke-linecap="round"/>`), sony ? 'Options' : 'Start');
  if (i.b < 12) return thumb(i.b === 10 ? 'L' : 'R', `<circle cx="12" cy="12" r="7.6" fill="none" stroke="${EDGE}"/>`, `Press the ${i.b === 10 ? 'left' : 'right'} stick`);
  if (i.b < 16) return cross([[0], [2], [3], [1]][i.b - 12], ['D-pad up', 'D-pad down', 'D-pad left', 'D-pad right'][i.b - 12]);
  return svg(24, round('<path d="M6.5 12.5L12 7.5l5.5 5M8.5 11.5V16.500h7V11.5" fill="none" stroke="#f1f4ec" stroke-width="1.7"/>'), 'Home');
}
/** Two that belong together, like slower and faster: both ways of one D-pad become one picture. */
export function pair(one, two, standard, id) {
  const arm = (i) => (!i ? -1 : i.hat !== undefined ? (i.hat % 2 ? -1 : i.hat / 2) : standard && i.b > 11 && i.b < 16 ? [0, 2, 3, 1][i.b - 12] : -1), x = arm(one), y = arm(two);
  return x >= 0 && y >= 0 && x !== y ? cross([x, y], 'D-pad') : [one, two].filter(Boolean).map((i) => icon(i, standard, id)).join('');
}
export const keyIcon = (t) => wide(t, `Key ${t}`, 3.5);
