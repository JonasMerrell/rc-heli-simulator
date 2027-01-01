// Maps made-up odd controllers the way a player would.   node tools/mapping.test.mjs
import assert from 'node:assert/strict';
import { PRESETS, amount, assign, capture, nameOf, valueOf } from '../web/mapping.js';

const pad = (axes, buttons = 4) => ({ axes: [...axes], buttons: Array.from({ length: buttons }, () => ({ pressed: false, value: 0 })), mapping: '' });
/** Plays frames of [what to change, ms] and gives what was found. */
function play(p, moves) { const c = capture(p); let t = 0; for (const [change, ms] of moves) { change(p); for (let k = 0; k < ms / 16; k++) { const got = c.step(p, (t += 16)); if (got) return got; } } return null; }
const axis = (i, v) => (p) => { p.axes[i] = v; }, press = (i, v = 1) => (p) => { p.buttons[i] = { pressed: v > 0, value: v }; };
const at = (p, x, i, v) => { p.axes[i] = v; return valueOf(p, x); };

{ const p = pad([0.04, 0]), x = play(p, [[axis(0, 0.6), 30], [axis(0, 1), 200], [axis(0, 0.04), 300]]); assert.equal(x.a, 0); assert.equal(at(p, x, 0, 1), 1); assert.equal(at(p, x, 0, 0.04), 0); assert.equal(at(p, x, 0, -1), 0); const m = {}; assign(m, 'right', x); assert.equal(at(p, m.left[0], 0, -1), 1); console.log('stick that rests off centre'); }
{ const p = pad([0, 0, -1]), x = play(p, [[axis(2, 0), 50], [axis(2, 1), 200], [axis(2, -1), 300]]); assert.equal(at(p, x, 2, -1), 0); assert.equal(at(p, x, 2, 1), 1); assert.ok(Math.abs(at(p, x, 2, 0) - 0.5) < 0.05); const m = {}; assert.equal(assign(m, 'forward', x).paired, false); assert.equal(m.reverse, undefined); console.log('trigger sent as an axis'); }
{ const p = pad([0, 0, 0]), x = play(p, [[axis(2, -0.9), 16], [axis(2, 0), 50], [axis(2, 1), 900], [axis(2, -1), 300]]); assert.equal(at(p, x, 2, -1), 0); assert.equal(at(p, x, 2, 1), 1); console.log('trigger that says 0 until touched'); }
{ const p = pad([0, 0, 1]), x = play(p, [[axis(2, -1), 200], [axis(2, 1), 300]]); assert.equal(at(p, x, 2, 1), 0); assert.equal(at(p, x, 2, -1), 1); console.log('trigger that runs backwards'); }
for (const rest of [3.2857, 0]) { const p = pad([0, 0, rest]), x = play(p, [[axis(2, 1 / 7), 150], [axis(2, 3.2857), 300]]); assert.deepEqual(x, { a: 2, hat: 4 }); assert.equal(at(p, x, 2, 3.2857), 0); assert.equal(at(p, x, 2, 3 / 7), 1); assert.equal(at(p, x, 2, -1), 0); const m = {}; assign(m, 'camDown', x); assert.equal(at(p, m.camUp[0], 2, -1), 1); assert.equal(at(p, m.camUp[0], 2, 1), 1); console.log(`D-pad on one axis, resting at ${rest}`); }
{ const p = pad([0, 0]); p.buttons[1] = { pressed: true, value: 1 }; assert.deepEqual(play(p, [[() => {}, 100], [press(3), 100], [press(3, 0), 50]]), { b: 3 }); console.log('button stuck down'); }
{ const p = pad([0, 0, -1]), x = play(p, [[(q) => { axis(2, 1)(q); press(2)(q); }, 200], [(q) => { axis(2, -1)(q); press(2, 0)(q); }, 300]]); assert.equal(x.a, 2); console.log('trigger that is an axis and a button at once'); }
{ const p = pad([0, 0]), x = play(p, [[press(0, 0.4), 50], [press(0, 1), 100], [press(0, 0), 50]]); assert.deepEqual(x, { b: 0 }); press(0, 0.5)(p); assert.equal(valueOf(p, x), 0.5); console.log('trigger as a button with a value'); }
{ const p = pad([-1, 0]), x = play(p, [[axis(0, 0.9), 6000]]); assert.equal(x.a, 0); assert.equal(at(p, x, 0, 0.9), 1); console.log('lever without a spring'); }
{ const p = pad([0, 0]); assert.equal(play(p, [[axis(0, 0.2), 500], [axis(0, -0.2), 500]]), null); console.log('drifting stick is ignored'); }
{ const m = structuredClone(PRESETS.sticks), r = assign(m, 'gear', { b: 2 }, 0); assert.equal(r.from, 'lights'); assert.deepEqual([m.gear, m.lights], [[{ b: 2 }], []]); assign(m, 'lift', { b: 5 }, 0); assert.deepEqual(m.lift, [{ b: 5 }]); assign(m, 'lift', { b: 5 }, 0); assert.deepEqual(m.lift, [{ b: 5 }]); assert.equal(nameOf({ b: 5 }, true), 'RB'); assert.equal(nameOf({ b: 5 }, false), 'Button 6'); console.log('an input does one thing'); }
{ const m = structuredClone(PRESETS.sticks); assign(m, 'forward', { a: 1, from: 0, to: 1 }, 0); assert.equal(m.reverse.length, 2); const p = pad([0, 1]); assert.equal(amount(p, m.forward), 1); assert.equal(amount(p, m.reverse), 0); p.axes[1] = -1; assert.equal(amount(p, m.reverse), 1); assert.equal(amount(p, m.forward), 0); console.log('turning a stick around'); }
