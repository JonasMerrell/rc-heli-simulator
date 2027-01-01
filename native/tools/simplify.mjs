// Thins out triangle meshes with meshoptimizer, as three.js ships it.   node simplify.mjs <jobs> <answers>
// Jobs: u32 count, then per job u32 corners, u32 indices, u32 levels, u32 more, f32 xyz and `more` numbers per corner,
// u32 indices, and per level f32 share of the triangles to keep at least, f32 largest error in the mesh's own unit, u32 1 = may
// cross seams, 2 = keeps small loose pieces. Answers: per level u32 count and the indices.
import { readFileSync, writeFileSync } from 'node:fs'; import { MeshoptSimplifier as M } from 'three/examples/jsm/libs/meshopt_simplifier.module.js'; await M.ready;
const b = readFileSync(process.argv[2]), d = b.buffer.slice(b.byteOffset, b.byteOffset + b.length), U = new Uint32Array(d), F = new Float32Array(d), out = []; let o = 1;
for (let j = 0; j < U[0]; j++) {
  const [n, m, k, w] = U.subarray(o, o + 4), W = 3 + w; o += 4; const A = F.slice(o, o + n * W), P = w ? new Float32Array(n * 3) : A, Q = new Float32Array(n * w); o += n * W;
  if (w) for (let c = 0; c < n; c++) for (let x = 0; x < W; x++) if (x < 3) P[c * 3 + x] = A[c * W + x]; else Q[c * w + x - 3] = A[c * W + x]; const I = U.slice(o, o + m); o += m;
  for (let i = 0; i < k; i++, o += 3) {
    const least = Math.floor(m * F[o] / 3) * 3, how = ['ErrorAbsolute', ...(U[o + 2] & 2 ? [] : ['Prune']), ...(U[o + 2] & 1 ? ['Permissive'] : [])];
    const [r] = !m ? [I] : w ? M.simplifyWithAttributes(I, P, 3, Q, w, Array(w).fill(1), null, least, F[o + 1], how) : M.simplify(I, P, 3, least, F[o + 1], how); out.push(new Uint32Array([r.length]), new Uint32Array(r));
  }
}
writeFileSync(process.argv[3], Buffer.concat(out.map((a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength))));
