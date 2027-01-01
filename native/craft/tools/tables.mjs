// Writes src/tables.blood from web/vehicles.js and web/looks.js.   node native/craft/tools/tables.mjs
import { writeFileSync } from 'node:fs';
const { VEHICLES, PARTS } = await import('../../../web/vehicles.js'), { LOOKS, usualLooks } = await import('../../../web/looks.js');
const s = JSON.stringify, n = (x) => { const t = String(x); return /[.e]/.test(t) ? t : t + '.0'; }, a = (l) => `[${l.map((v) => (Array.isArray(v) ? a(v) : n(v))).join(', ')}]`, names = (l) => `[${(l ?? []).map(s).join(', ')}]`;
let o = `/// The vehicles, the parts that fit them and the colours they come in: numbers and words, no drawing.
///
/// Only the pickup's tyres and outside sizes come from photos of a real truck. Every other size, all weights, springs, motors
/// and grips are estimates for a truck of this size, not measurements. The truggy's wheelbase, track and tyres are the maker's for
/// its chassis. The tank's sizes are those of its drawings.
namespace craft

/// Millimetres. base: half the wheelbase, track: middle of the truck to the middle of a tyre, tyre: radius, width: of a tyre,
/// cg: height of the balance point above level ground, axle: height of the axles at rest. belt: only the tank's, from the axle to
/// the line in the track that keeps its length, which sets the speed; its \`tyre\` reaches to the tip of a bar.
@derive(Copy)
pub struct Size { base: f64, track: f64, tyre: f64, width: f64, cg: f64, axle: f64, length: f64, belt: f64 = 0.0 }
/// Where the extras sit: rack: roof height, z, half width, half length; lightbar: height, z; spare: middle height, z, top, rear end;
/// snorkel: top, x, z; bumper: underside, front end.
@derive(Copy)
pub struct Mounts { rack: [f64; 4] = [0.0; 4], lightbar: [f64; 2] = [0.0; 2], spare: [f64; 4] = [0.0; 4], snorkel: [f64; 3] = [0.0; 3], bumper: [f64; 2] = [0.0; 2] }
/// mass and axle (one axle with its wheels) in grams. gyration: millimetres, how far out the weight sits when it pitches, yaws and
/// rolls. Per axle: spring N/m, damping N s/m, tilt N m/rad, tilt_damping N m s/rad, travel mm each way, tilt_max rad. axle_i and
/// drive_i kg m², stall N m at the wheels and free rad/s at two cells. body: points that can scrape, right half only: x, height, z
/// to the rear. The tank has no springs and gets its motor elsewhere, so those are 0.
pub struct Vehicle {
    id: str, name: str, about: str, size: Size, mass: f64, gyration: [f64; 3], axle: f64 = 0.0, axle_i: f64 = 0.0, spring: f64 = 0.0, damping: f64 = 0.0, tilt: f64 = 0.0, tilt_damping: f64 = 0.0
    travel: f64 = 0.0, tilt_max: f64 = 0.0, drive_i: f64 = 0.0, stall: f64 = 0.0, free: f64 = 0.0, mounts: Mounts = Mounts {}, body: Vec<[f64; 3]>
}
/// Every vehicle, in the order of the garage.
pub fn vehicles() -> [str; ${Object.keys(VEHICLES).length}] { ${names(Object.keys(VEHICLES))} }
/// The numbers of a vehicle as it comes; those of the pickup for a name that isn't there.
pub fn vehicle(id: str) -> Vehicle {
    match id {
`;
const keys = Object.keys(VEHICLES), last = (k) => (k === 'pickup' ? '_' : s(k));
for (const k of [...keys.filter((x) => x !== 'pickup'), 'pickup']) {
  const v = VEHICLES[k], z = v.size, f = (q) => q.map(([to, from]) => (v[from] === undefined ? '' : `, ${to}: ${n(v[from])}`)).join('');
  o += `        ${last(k)} => Vehicle {\n            id: ${s(k)}, name: ${s(v.name)}, about: ${s(v.about)}\n            size: Size { base: ${n(z.base)}, track: ${n(z.track)}, tyre: ${n(z.tyre)}, width: ${n(z.width)}, cg: ${n(z.cg)}, axle: ${n(z.axle)}, length: ${n(z.length)}${z.belt ? `, belt: ${n(z.belt)}` : ''} }\n            mass: ${n(v.mass)}, gyration: ${a(v.gyration)}${f([['axle', 'axle'], ['axle_i', 'axleI'], ['spring', 'spring'], ['damping', 'damping'], ['tilt', 'tilt'], ['tilt_damping', 'tiltDamping'], ['travel', 'travel'], ['tilt_max', 'tiltMax'], ['drive_i', 'driveI'], ['stall', 'stall'], ['free', 'free']])}\n`;
  if (v.mounts) o += `            mounts: Mounts { ${Object.entries(v.mounts).map(([q, l]) => `${q}: ${a(l)}`).join(', ')} }\n`;
  o += `            body: ${a(v.body)}\n        }\n`;
}
o += `    }
}

/// One choice of a part: what it is called and what it does.
pub struct Choice { id: str, label: str, about: str }
/// A part of the garage. \`only\` and \`not\` name the vehicles it is for or not for.
pub struct PartKind { id: str, label: str, only: Vec<str>, not: Vec<str>, options: Vec<Choice> }
/// What the garage offers, in its order. The usual option is \`stock\` or \`standard\`, or else the first.
pub fn parts() -> Vec<PartKind> {
    [
`;
for (const [id, p] of Object.entries(PARTS)) o += `        PartKind { id: ${s(id)}, label: ${s(p.label)}, only: ${names(p.only)}, not: ${names(p.not)}, options: [\n${Object.entries(p.options).map(([k, q]) => `            Choice { id: ${s(k)}, label: ${s(q.label)}, about: ${s(q.about)} }`).join('\n')}\n        ] }\n`;
o += `    ]
}
/// One colour or finish: how it is called and the CSS colour of its button ("" for the finishes).
pub struct Swatch { id: str, label: str, color: str }
/// Something to choose about the looks. \`list\`: a list of words rather than coloured buttons.
pub struct LookKind { id: str, label: str, list: bool, only: Vec<str>, not: Vec<str>, options: Vec<Swatch> }
pub fn looks() -> Vec<LookKind> {
    [
`;
for (const [id, p] of Object.entries(LOOKS)) o += `        LookKind { id: ${s(id)}, label: ${s(p.label)}, list: ${!!p.list}, only: ${names(p.only)}, not: ${names(p.not)}, options: [\n${Object.entries(p.options).map(([k, q]) => `            Swatch { id: ${s(k)}, label: ${s(q.label)}, color: ${s(q.color ?? '')} }`).join('\n')}\n        ] }\n`;
o += `    ]
}
/// How a vehicle comes: the choices of \`looks\` it starts with, and parts that belong to its look.
pub fn usual_looks(vehicle: str) -> Build {
    match vehicle {
`;
for (const k of keys) o += `        ${s(k)} => Build { picks: [${Object.entries(usualLooks(k)).map(([q, v]) => `(${s(q)}, ${s(v)})`).join(', ')}] }\n`;
o += `        _ => Build { picks: [("finish", "satin")] }\n    }\n}\n`;
writeFileSync(new URL('../src/tables.blood', import.meta.url), o);
