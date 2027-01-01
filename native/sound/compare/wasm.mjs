// Plays scenes with the WebAssembly build in Node: how long that takes, and whether it gives the same.   node wasm.mjs <hear.wasm> <folder> [scene ...]
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
const [wasm, dir, ...only] = process.argv.slice(2), RATE = 44100, STEPS = 6;
for (const f of readdirSync(`${dir}/scenes`).sort()) {
  const name = f.slice(0, -6); if (only.length && !only.includes(name)) continue; const { instance } = await WebAssembly.instantiate(readFileSync(wasm), {}), x = instance.exports; x.__wasm_call_ctors?.();
  const scene = readFileSync(`${dir}/scenes/${f}`), at = x.blood_alloc(scene.length, 16) >>> 0; new Uint8Array(x.memory.buffer, at, scene.length).set(scene); const p = x.h_new(at, scene.length, RATE, 12345), n = 256 * STEPS, out = x.blood_alloc(n * 4, 16) >>> 0;
  let t = performance.now(), start = t, longest = 0; while (x.h_prepare(p)) { const u = performance.now(); longest = Math.max(longest, u - t); t = u; } const made = performance.now() - start;
  const twin = readFileSync(`${dir}/blood/${name}.f32`), want = new Float32Array(twin.buffer.slice(twin.byteOffset, twin.byteOffset + twin.length)), frames = want.length / n; let spent = 0, most = 0, off = 0;
  for (let i = 0; i < frames; i++) { x.h_frame(p); const a = performance.now(); x.h_mix(p, out, n); const d = performance.now() - a; spent += d; most = Math.max(most, d); const v = new Float32Array(x.memory.buffer, out, n); for (let k = 0; k < n; k++) off = Math.max(off, Math.abs(v[k] - want[i * n + k])); }
  console.log(name.padEnd(16), `${(spent / (frames * STEPS * 128 / RATE)).toFixed(1)} ms for a second, at most ${most.toFixed(2)} ms for ${STEPS * 128} samples, differs from native by ${off.toExponential(1)}; made in ${made.toFixed(0)} ms, the longest ${longest.toFixed(0)}; ${(x.memory.buffer.byteLength / 1e6).toFixed(0)} MB`);
}
