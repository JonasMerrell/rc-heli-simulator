// Loads the Blood flight model and exposes `heli.Sim` as properties backed by wasm memory.
export async function loadCore(bytes, layout) {
  const { instance } = await WebAssembly.instantiate(bytes, {});
  const x = instance.exports;
  if (x.__wasm_call_ctors) x.__wasm_call_ctors();
  if (x.heli_size() !== layout.words * 8) {
    throw new Error(`Sim layout mismatch: wasm ${x.heli_size()} bytes, page ${layout.words * 8}`);
  }
  const ptr = x.blood_alloc(layout.words * 8, 16) >>> 0;
  if (!ptr) throw new Error('out of wasm memory');
  let mem = null;
  const view = () => {
    if (!mem || mem.buffer !== x.memory.buffer) mem = new Float64Array(x.memory.buffer, ptr, layout.words);
    return mem;
  };
  view().fill(0);
  const s = {
    start: (lesson, airborne) => x.heli_start(ptr, lesson, airborne ? 1 : 0),
    advance: (dt) => x.heli_step(ptr, dt),
  };
  for (const [name, [at, n]] of Object.entries(layout.fields)) {
    Object.defineProperty(s, name, n === 1
      ? { get: () => view()[at], set: (v) => { view()[at] = v; } }
      : { get: () => view().subarray(at, at + n), set: (v) => { view().set(v, at); } });
  }
  return s;
}
