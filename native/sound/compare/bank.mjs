// Holds every single sound of the Blood version against that of web/sounds.js.   node bank.mjs <folder from `hear bank`>
import { readFileSync } from 'node:fs';
globalThis.AudioBuffer = class { constructor({ numberOfChannels }) { this.c = Array(numberOfChannels); } copyToChannel(x, i) { this.c[i] = x; } };
const { makeSounds } = await import('../../../web/sounds.js'), t0 = performance.now(), b = await makeSounds(); console.log('the browser version takes', Math.round(performance.now() - t0), 'ms in Node');
const order = ['motorLow', 'motorHigh', 'gears', 'servo', 'hum', 'scrub', 'drag', 'rock', 'sand', 'mud', 'gravel', 'water', 'road', 'snow', 'ice', 'wood', 'roar', 'splash', 'brook', 'lap', 'leaves', 'wind', 'crickets', 'room', 'fire', 'sea'];
if (Object.keys(b.loops).length !== order.length) throw new Error('web/sounds.js has other loops now');
const all = [...order.map((k) => [k, b.loops[k].c[0]]), ...Object.entries(b.shots).flatMap(([k, v]) => v.map((x, i) => [k + i, x.c[0]]))]; let worst = 0;
all.forEach(([name, x], i) => { const f = readFileSync(`${process.argv[2]}/${i}.f32`), y = new Float32Array(f.buffer, f.byteOffset, f.length / 4); let m = 0; for (let k = 0; k < x.length; k++) m = Math.max(m, Math.abs(x[k] - y[k])); if (y.length !== x.length + 1 || !(m < 1e-4)) console.log(name, 'differs by', m, 'lengths', x.length, y.length - 1); worst = Math.max(worst, m); });
console.log(all.length, 'sounds, largest difference of a sample', worst);
