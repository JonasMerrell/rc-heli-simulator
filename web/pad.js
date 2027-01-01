// The controller layouts, and a picture of a controller that says what everything on it does. input.js reads the
// sticks, PAD in drive.js the buttons.
const ALL = { a: 'Change view', b: 'Pick it up', x: 'Lights', y: 'Low or high gear', back: 'Restart', start: 'Menu', rs: 'Press: camera back' };
export const LAYOUTS = {
  sticks: { name: 'Stick or triggers', about: 'The left stick drives and steers. The triggers drive too.', does: { ...ALL, lt: 'Reverse', rt: 'Forward', lb: '', rb: 'Pick it up', left: ['Drive and steer', 'all'], right: ['Camera', 'all'], pad: 'Motor speed', padMore: 'Up and down' } },
  triggers: { name: 'Triggers only', about: 'The left stick only steers, so you cannot touch the throttle by accident.', does: { ...ALL, lt: 'Reverse', rt: 'Forward', lb: '', rb: 'Pick it up', left: ['Steer only', 'side'], right: ['Camera', 'all'], pad: 'Motor speed', padMore: 'Up and down' } },
  radio: { name: 'Like a radio', about: 'Throttle on the left stick, steering on the right one. The camera is on the D-pad.', does: { ...ALL, lt: 'Reverse', rt: 'Forward', lb: 'Slower motor', rb: 'Faster motor', left: ['Drive', 'up'], right: ['Steer', 'side'], pad: 'Camera' } },
};
/** The ready-made ones and the one you map yourself. */
export const CHOICES = { ...Object.fromEntries(Object.entries(LAYOUTS).map(([k, v]) => [k, v.name])), own: 'Your own' };
const ARROWS = { up: [0, 180], side: [90, 270], all: [0, 90, 180, 270] };

export function padPicture(layout) {
  const d = LAYOUTS[layout].does, out = [];
  // A line from the part to its words. `s` is the side the words stand on: -1 left, 1 right.
  const say = (x, y, s, ty, words, more) => { if (!words) return; const tx = s < 0 ? 128 : 432; out.push(`<path class="lead" d="M${x} ${y}L${tx - s * 14} ${ty}H${tx}"/><circle class="dot" cx="${x}" cy="${y}" r="2.6"/><text x="${tx + s * 6}" y="${ty + 5}" text-anchor="${s < 0 ? 'end' : 'start'}">${words}${more ? `<tspan class="more" x="${tx + s * 6}" dy="17">${more}</tspan>` : ''}</text>`); };
  const stick = (x, y, way) => `<circle class="well" cx="${x}" cy="${y}" r="25"/><circle class="cap" cx="${x}" cy="${y}" r="16"/>${ARROWS[way].map((a) => `<path class="arrow" transform="rotate(${a} ${x} ${y})" d="M${x} ${y - 24}l5 7h-10z"/>`).join('')}`;
  const key = (x, y, t, c) => `<circle class="key" cx="${x}" cy="${y}" r="10.5"/><text class="cap-text" x="${x}" y="${y + 4.5}" style="fill:${c}">${t}</text>`;
  // The lines end at the rim of each part, so that they never cover its letter.
  say(186, 38, -1, 22, d.lt); say(178, 62, -1, 58, d.lb); say(180, 118, -1, 104, d.left[0]); say(228, 172, -1, 218, d.pad, d.padMore); say(251, 119, -1, 160, d.back);
  say(374, 38, 1, 14, d.rt); say(382, 62, 1, 46, d.rb); say(373, 96, 1, 78, d.y); say(394, 118, 1, 110, d.b); say(372, 143, 1, 142, d.a); say(346, 128, 1, 174, d.x); say(347, 182, 1, 206, d.right[0], layout === 'radio' ? '' : d.rs); say(306, 121, 1, 254, d.start);
  return `<svg viewBox="0 0 560 280" role="img" aria-label="Controller: ${[`left stick ${d.left[0]}`, `right stick ${d.right[0]}`, `right trigger ${d.rt}`, `left trigger ${d.lt}`, `D-pad ${d.pad}`, `A ${d.a}`, `B ${d.b}`, `X ${d.x}`, `Y ${d.y}`, `left bumper ${d.lb || 'nothing'}`, `right bumper ${d.rb}`, `Back ${d.back}`, `Start ${d.start}`].join(', ')}">
    <path class="trigger" d="M184 50q0-28 20-30q20 0 22 30zM334 50q2-30 22-30q20 2 20 30z"/><path class="bumper" d="M172 72q4-18 26-18h38v16zM388 72q-4-18-26-18h-38v16z"/>
    <path class="body" d="M196 68h168c30 0 44 20 52 58c9 42 18 104-8 112c-22 6-34-20-52-34H204c-18 14-30 40-52 34c-26-8-17-70-8-112c8-38 22-58 52-58z"/>
    ${stick(205, 118, d.left[1])}${stick(322, 178, d.right[1])}
    <path class="cross" d="M231 160h14v11h11v14h-11v11h-14v-11h-11v-14h11z"/><rect class="key" x="250" y="111" width="16" height="10" rx="5"/><rect class="key" x="294" y="111" width="16" height="10" rx="5"/>
    ${key(362, 98, 'Y', '#ffd34d')}${key(383, 118, 'B', '#ff7b6b')}${key(362, 139, 'A', '#8fe36b')}${key(341, 118, 'X', '#7cb8ff')}
    <text class="mark" x="205" y="44">LT</text><text class="mark" x="355" y="44">RT</text><text class="mark" x="212" y="66">LB</text><text class="mark" x="348" y="66">RB</text>${out.join('')}</svg>`;
}
