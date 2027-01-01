// The maps and the garage as the browser version has them, for the pictures of this menu: data.json, and the maps' cards as PNG.
//   node native/menu/tools/data.mjs <page.html> <out folder>
import { execFileSync } from 'node:child_process'; import { mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
const web = '../../../web', { DEFAULT_BUILD, PARTS, VEHICLES, partText, specOf } = await import(`${web}/vehicles.js`), { looksFor, usualLooks } = await import(`${web}/looks.js`);
const root = `${import.meta.dirname}/../../..`, [page, out] = process.argv.slice(2), worlds = JSON.parse(/id="worlds">([^<]*)</.exec(readFileSync(page, 'utf8'))[1]), HIGH = 1.5, DEG = Math.PI / 180; mkdirSync(out, { recursive: true });
const hex = (c) => { const all = [...c.matchAll(/#[0-9a-f]{3,6}/gi)].map((m) => (m[0].length === 4 ? '#' + [...m[0].slice(1)].map((x) => x + x).join('') : m[0])); return { colour: all[0] ?? '', colour2: all[1] ?? '' }; };
const maps = worlds.map((s) => {
  const from = [`${root}/assets/sites/${s.pre}_card.webp`].find(existsSync); let wide = 0;
  if (from) { wide = +execFileSync('python3', ['-c', 'import sys; from PIL import Image; i = Image.open(sys.argv[1]).convert("RGBA"); i.save(sys.argv[2]); print(i.width / i.height)', from, `${out}/${s.pre}.png`]).toString(); } else console.error('no card for', s.key);
  return { key: s.key, title: s.title, about: s.about, picture: from ? s.pre : '', wide };
});
const garage = (truck) => {
  const usual = DEFAULT_BUILD(truck), build = { ...usual, ...usualLooks(truck) }, full = specOf(truck, build), looks = [], parts = [], extras = [];
  for (const [id, p] of Object.entries(looksFor(truck))) looks.push({ id, label: p.label, about: '', kind: p.list ? 'list' : 'swatches', chosen: String(build[id]), choices: Object.entries(p.options).map(([k, o]) => ({ id: k, label: o.label, ...hex(o.color ?? '') })) });
  for (const [id, p] of Object.entries(PARTS)) {
    if (!(id in usual)) continue; const words = (k) => partText(id, k, truck), check = 'yes' in p.options;
    (check ? extras : parts).push({ id, label: p.label, kind: check ? 'check' : 'list', about: words(check ? 'yes' : build[id])?.about ?? '', chosen: check ? (build[id] === 'yes' || build[id] === true ? 'yes' : 'no') : String(build[id]), choices: Object.keys(p.options).map((k) => ({ id: k, label: words(k)?.label ?? k, colour: '', colour2: '' })) });
  }
  return { facts: [['Top speed', `${(full.topSpeed * 3.6 * HIGH).toFixed(1)} km/h`], ['Weight', `${Math.round(full.mass)} g`], ['Tips over at', `${Math.round(Math.atan(full.track * 1000 / full.cg) / DEG)}°`]].map(([label, value]) => ({ label, value })), standard: VEHICLES[truck].name.toLowerCase(), groups: [['Colours', looks], ['Parts', parts], ['Extras', extras]].filter(([t, l]) => t === 'Colours' || t === 'Parts' || l.length).map(([title, parts]) => ({ title, parts })) };
};
writeFileSync(`${out}/data.json`, JSON.stringify({ maps, trucks: Object.entries(VEHICLES).map(([key, v]) => ({ key, name: v.name, about: v.about })), garages: Object.fromEntries(Object.keys(VEHICLES).map((k) => [k, garage(k)])) }, null, 1));
