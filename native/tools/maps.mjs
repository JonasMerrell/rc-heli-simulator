// Which files each map of the game needs, read from the maps themselves; the list becomes maps.json.
//   node native/tools/maps.mjs <folder> [map …]      puts the game's data into a folder, for the program on a computer
import { existsSync, readFileSync, writeFileSync, readdirSync, mkdirSync, copyFileSync, rmSync } from 'node:fs'; import { gunzipSync } from 'node:zlib'; import { fileURLToPath } from 'node:url';
const ROOT = new URL('../..', import.meta.url).pathname; export const SITES = `${ROOT}assets/sites`, CRAFT = `${ROOT}native/craft/data/craft.bin`, THIN = `${ROOT}native/thin`;
/** Where a file of the list is: with the maps, or with the shapes that tools/thin.py made. */
export const place = (f) => (/_(thin\.bin|plants\d+\.webp)$/.test(f) ? `${THIN}/${f}` : `${SITES}/${f}`);

/** Every map: key, title, pre, about and its files; the park comes first, the others by name. */
export function maps(only = []) {
  const all = readdirSync(SITES).sort(), thin = existsSync(THIN) ? readdirSync(THIN).sort() : [], list = [];
  for (const f of all.filter((x) => x.endsWith('.bin'))) {
    const raw = gunzipSync(readFileSync(`${SITES}/${f}`)), head = raw.toString('utf8', 4, 4 + raw.readUInt32LE(0)); if (!head.startsWith('{"world":')) continue;
    const key = f.slice(0, -4), { pre, title, about, soils } = JSON.parse(head).world, files = new Set(); if (only.length && !only.includes(key)) continue;
    for (const x of all) if (x.startsWith(`${key}.`) || (pre !== 'park' && x.startsWith(`${pre}_`)) || ['light', 'cover', 'tone', 'moss', 'sky', 'card'].some((k) => x === `${pre}_${k}.webp`)) files.add(x);
    for (const [, t] of head.matchAll(/"tex":"([^"]+)"/g)) { files.add(`${t}.webp`); files.add(`${t}_n.webp`); } for (const s of soils) files.add(`${s.tex}.webp`);
    list.push({ key, title, pre, about, files: [...[...files].filter((x) => all.includes(x)), ...thin.filter((x) => x.startsWith(`${key}_`))] });
  }
  return list.sort((a, b) => (b.key === 'rocks') - (a.key === 'rocks') || a.title.localeCompare(b.title));
}
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [out, ...only] = process.argv.slice(2), list = maps(only), names = new Set(list.flatMap((m) => m.files)); mkdirSync(out, { recursive: true });
  for (const f of readdirSync(out)) if (/\.(webp|hdr|bin)$/.test(f) && !names.has(f)) rmSync(`${out}/${f}`);
  for (const f of names) copyFileSync(place(f), `${out}/${f}`); copyFileSync(CRAFT, `${out}/craft.bin`); writeFileSync(`${out}/maps.json`, JSON.stringify(list));
  console.log(`${out}: ${list.map((m) => m.key).join(', ')}, ${names.size + 2} files`);
}
