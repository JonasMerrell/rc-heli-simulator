// What the tyres of the crawler stand on. Plain numbers, so that the page and tools/scenery/park/drive.mjs drive on
// the same ground. All values are estimates for soft 1/24 tyres, not measurements.
//
// grip: against clean dry rock, before the tyre slips. lose: the part of it that is gone once the tyre spins or
// slides. dig: metres a spinning tyre digs itself in. drag: how hard the ground holds the truck back, N per m/s, all
// four tyres. patchy: how much the grip changes from one spot to the next.
export const GROUND = {
  rock: { grip: 1, lose: 0.14, dig: 0, drag: 0, patchy: 0.07 },
  sand: { grip: 0.7, lose: 0.14, dig: 0.006, drag: 0.9, patchy: 0.07 },
  mud: { grip: 0.62, lose: 0.3, dig: 0.007, drag: 1.5, patchy: 0.16 },
  gravel: { grip: 0.74, lose: 0.24, dig: 0.005, drag: 0.35, patchy: 0.12 },
  water: { grip: 0.68, lose: 0.22, dig: 0, drag: 1.3, patchy: 0.12 },
  road: { grip: 0.97, lose: 0.15, dig: 0, drag: 0, patchy: 0.03 },
  snow: { grip: 0.5, lose: 0.22, dig: 0.006, drag: 1.1, patchy: 0.12 },
  ice: { grip: 0.26, lose: 0.4, dig: 0, drag: 0, patchy: 0.15 },
  dirt: { grip: 0.7, lose: 0.3, dig: 0.0035, drag: 0.2, patchy: 0.2 },
  grass: { grip: 0.66, lose: 0.28, dig: 0.0015, drag: 0.35, patchy: 0.14 },
};
/** By the numbers that the maps and the simulation use. */
export const KINDS = Object.keys(GROUND);
/** The numbers in a map, as names; a map may say that its sand is snow. */
export const natureOf = (kinds) => ['rock', 'sand', 'mud', 'gravel', 'water', 'road', 'grass', 'dirt'].map((n, i) => kinds?.[i] ?? n);

const hash = (x, y) => { let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263)) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), s = (t) => t * t * (3 - 2 * t), u = s(x - i), v = s(y - j); return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v; };
/** -1 to 1: loose and packed spots, a hand wide, with smaller ones in them. */
export const patch = (x, z) => 1.3 * (noise(x * 4.2, z * 4.2) + 0.6 * noise(x * 15 + 9, z * 15 + 4) - 0.8);

/** Sets what tyre `i` stands on: 0 front right, 1 front left, 2 and 3 behind. `wet` and `mud`, 0 to 1, is what sticks to it. */
export function putTyre(sim, i, name, x, z, { fits = 1, wet = 0, mud = 0 } = {}) {
  const g = GROUND[name], hard = g.dig === 0 && name !== 'water' && name !== 'ice';
  sim.tyre_grip[i] = g.grip * fits * (1 + g.patchy * patch(x, z)) * (hard ? 1 - 0.12 * wet - 0.14 * mud : name === 'mud' ? 1 : 1 - 0.1 * mud);
  sim.tyre_lose[i] = g.lose; sim.tyre_dig[i] = g.dig;
  return g.drag / 4;
}
