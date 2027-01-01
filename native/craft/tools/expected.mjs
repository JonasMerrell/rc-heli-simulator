// Writes src/specs_tests.blood: what the browser version says about every vehicle with many choices of parts, for `blood test`.
//   node native/craft/tools/expected.mjs
import { writeFileSync } from 'node:fs';
import { VEHICLES, PARTS, DEFAULT_BUILD, specOf, partText, fits } from '../../../web/vehicles.js';
import { looksFor, usualLooks } from '../../../web/looks.js';
const FIELDS = 'v_mass v_i_pitch v_i_yaw v_i_roll v_cg v_tyre v_row v_base v_track v_axle_y v_axle_m v_axle_i v_spring v_spring_c v_tilt_k v_tilt_c v_travel v_tilt_max v_drive_i v_stall v_free v_punch v_cells v_capacity v_rear_steer v_kind v_belt'.split(' ');
const REST = [['mass', 'mass'], ['cg', 'cg'], ['tyre', 'tyre'], ['base', 'base'], ['track', 'track'], ['width', 'width'], ['rise', 'rise'], ['topSpeed', 'top_speed'], ['cells', 'cells'], ['depth', 'depth']], GRIPS = Object.keys(specOf('pickup', {}).grips);
const left = Object.keys(specOf('pickup', {}).sim).filter((k) => !FIELDS.includes(k)); if (String(left.sort()) !== 'v_box,v_scrape,v_scrape_n') throw new Error(`new fields: ${left}`);
const text = (b) => Object.entries(b).map((q) => q.join('=')).sort().join(','), hash = (s) => { let h = 7; for (const c of Buffer.from(s)) h = (h * 31 + c) % 1000000007; return h; };
const rows = [], words = [];
for (const v of Object.keys(VEHICLES)) {
  const own = Object.entries(PARTS).filter(([p]) => fits(p, v)), builds = [{}, { motor: 'warp', nonsense: 'yes' }];
  for (let i = 0; i < 6; i++) builds.push(Object.fromEntries(own.map(([p, { options }], k) => { const o = Object.keys(options); return [p, o[(i + (i >> 1) * k) % o.length]]; })));
  for (const b of builds) {
    const s = specOf(v, b); if (s.sim.v_scrape.length !== 4 * s.sim.v_scrape_n) throw new Error('points');
    const n = [...FIELDS.map((k) => s.sim[k]), ...s.sim.v_box, ...s.box, ...REST.map(([k]) => s[k]), s.tracked ? 1 : 0, ...GRIPS.map((k) => s.grips[k]), s.sim.v_scrape_n, s.sim.v_scrape.reduce((sum, x, i) => sum + x * (1 + (i % 11)), 0)];
    rows.push(`    Row { vehicle: "${v}", build: "${text(b)}", n: [${n.map((x) => { const t = String(+x.toPrecision(15)); return /[.e]/.test(t) ? t.replace(/^(-?\d+)e/, '$1.0e') : `${t}.0`; }).join(', ')}] }`);
  }
  const parts = own.map(([p, { options }]) => Object.keys(options).map((o) => { const t = partText(p, o, v); return `${p}|${o}|${t.label}|${t.about}\n`; }).join('')).join('');
  words.push(`    Words { vehicle: "${v}", name: ${JSON.stringify(`${VEHICLES[v].name}: ${VEHICLES[v].about}`)}, comes: "${text(DEFAULT_BUILD(v))}", usual: "${text(usualLooks(v))}", looks: "${Object.keys(looksFor(v)).join(' ')}", parts: ${hash(parts)} }`);
}
writeFileSync(new URL('../src/specs_tests.blood', import.meta.url), `/// Specs against those of the browser version. Written by tools/expected.mjs from web/vehicles.js and web/looks.js.
namespace craft

struct Row { vehicle: str, build: str, n: Vec<f64> }
struct Words { vehicle: str, name: str, comes: str, usual: str, looks: str, parts: u64 }

fn told(list: str) -> Build {
    let b = Build.new()
    for q in list.split(",") { let i = q.find("=") ?? 0; if i > 0 { b.set(q[..i].clone(), q[i + 1..].clone()) } }
    b
}
fn all_of(s: Spec) -> Vec<f64> {
        let o: Vec<f64> = [${FIELDS.map((k) => `s.sim.${k}`).join(', ')}]
    for v in s.sim.v_box { o.push(v) }
    for v in s.box { o.push(v) }
    for v in [${REST.map(([, k]) => `s.${k}`).join(', ')}, if s.tracked { 1.0 } else { 0.0 }] { o.push(v) }
    for v in [${GRIPS.map((k) => `s.grips.${k}`).join(', ')}] { o.push(v) }
    let (sum, i) = (0.0f64, 0u64)
    for p in s.sim.v_scrape { for v in p { sum += v * (1 + i % 11).to_f64(); i += 1 } }
    o.push(s.sim.v_scrape.len().to_f64())
    o.push(sum)
    o
}

test "every vehicle drives as in the browser, with many parts" {
    let wrong: str = ""
    for r in rows() {
        let got = all_of(spec_of(r.vehicle, told(r.build)))
        assert got.len() == r.n.len()
        for i in 0..got.len() { if wrong == "" && !(std.f64.abs(got[i] - r.n[i]) <= 1e-12 * std.f64.max(1.0, std.f64.abs(r.n[i]))) { wrong = "\${r.vehicle} \${r.build} number \$i: \${got[i]}, not \${r.n[i]}" } }
    }
    assert wrong == ""
}
fn as_text(b: Build) -> str {
    let l = [ "\${q.0}=\${q.1}" for q in b.picks ]
    l.sort_by { a, b => a.cmp(b) }
    one_text(l, ",")
}
fn one_text(l: [str], by: str) -> str {
    let o: str = ""
    for i in 0..l.len() { o = if i == 0 { l[i].clone() } else { "\${o}\${by}\${l[i]}" } }
    o
}
test "the garage has the same words, parts and looks" {
    let n = 0u64
    for w in words() {
        assert as_text(default_build(w.vehicle)) == w.comes
        assert as_text(usual_looks(w.vehicle)) == w.usual
        assert one_text([q.id.clone() for q in looks_for(w.vehicle)], " ") == w.looks
        assert "\${vehicle(w.vehicle).name}: \${vehicle(w.vehicle).about}" == w.name
        let h = 7u64
        for p in parts() { if fits(p.id, w.vehicle) { for o in p.options {
            let t = part_text(p.id, o.id, w.vehicle)
            for c in std.bytes.of_str("\${p.id}|\${o.id}|\${t.label}|\${t.about}\\n") { h = (h * 31 + c.to_u64()) % 1000000007 }
        } } }
        assert h == w.parts
        n += 1
    }
    assert n == vehicles().len()
}
test "an unknown vehicle is the pickup" { assert spec_of("boat", Build.new()).mass == spec_of("pickup", Build.new()).mass }

fn rows() -> Vec<Row> { [
${rows.join('\n')}
] }
fn words() -> Vec<Words> { [
${words.join('\n')}
] }
`);
