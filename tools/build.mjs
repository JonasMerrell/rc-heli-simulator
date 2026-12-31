// Builds the two apps, each one file with everything in it:
//   dist/heli-sim.html      the flight simulator: S1 Legend and Tiny Twig
//   dist/rock-crawler.html  the rock crawler game
// They share the physics in sim/ and most of web/, where CRAWLER tells which of the two is being built.
//   node tools/build.mjs [flight] [crawler]      both when none is named; SITES and PAGE are for trying things out
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync, mkdirSync, existsSync, readdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { gunzipSync } from 'node:zlib';
import { build } from 'esbuild';
import { layout } from './layout.mjs';

process.chdir(new URL('..', import.meta.url).pathname);
const APPS = {
  flight: { page: 'dist/heli-sim.html', entry: 'web/main.js', html: 'web/index.html', icon: 'assets/icon.svg', NAME: 'RC flight simulator' },
  crawler: { page: 'dist/rock-crawler.html', entry: 'web/drive.js', html: 'web/drive.html', icon: 'assets/crawler.svg', NAME: 'Rock Crawler' },
};
const SITES = process.env.SITES ?? 'assets/sites', asked = process.argv.slice(2), names = asked.length ? asked : Object.keys(APPS);
for (const n of names) if (!APPS[n]) throw new Error(`No app called ${n}. There are: ${Object.keys(APPS).join(', ')}`);
if (process.env.PAGE && names.length > 1) throw new Error('PAGE needs the name of one app');
mkdirSync('dist', { recursive: true });
const own = `${homedir()}/.blood/bin/blood`;
execFileSync(existsSync(own) ? own : 'blood', ['build', 'heli.export_step', '--target', 'wasm32-unknown-unknown', '--emit', 'cdylib', '-o', 'dist/heli.wasm'], { stdio: 'inherit' });

const b64 = (f) => readFileSync(f).toString('base64');
const font = (w) => `data:font/woff2;base64,${b64(`node_modules/@fontsource/barlow-semi-condensed/files/barlow-semi-condensed-latin-${w}-normal.woff2`)}`;
const css = (name) => (readFileSync('web/style.css', 'utf8') + (name === 'crawler' ? readFileSync('web/drive.css', 'utf8') : '')).replace('FONT400', font(400)).replace('FONT600', font(600));
const asset = (name, file, type) => `<script type="text/plain" id="a:${name}" data-type="${type}">${b64(file)}</script>`;

// Every map of the crawler is one .bin whose head tells its name and the pictures it needs; some of those it
// shares with other maps or with the flying sites. The park comes first, the others by name.
const files = readdirSync(SITES).sort(), worlds = [], pictures = new Set(), mapOnly = new Set();
for (const f of files.filter((x) => x.endsWith('.bin'))) {
  const raw = gunzipSync(readFileSync(`${SITES}/${f}`)), head = raw.toString('utf8', 4, 4 + raw.readUInt32LE(0)); if (!head.startsWith('{"world":')) continue;
  const key = f.slice(0, -4), { pre, title, about } = JSON.parse(head).world; worlds.push({ key, pre, title, about });
  for (const x of files) if (x.startsWith(`${key}.`) || (pre !== 'park' && x.startsWith(`${pre}_`)) || ['light', 'cover', 'tone', 'moss', 'sky', 'card'].some((k) => x === `${pre}_${k}.webp`)) { pictures.add(x); mapOnly.add(x); }
  for (const [, t] of head.matchAll(/"tex":"([^"]+)"/g)) { pictures.add(`${t}.webp`); pictures.add(`${t}_n.webp`); }
}
worlds.sort((a, b) => (b.key === 'rocks') - (a.key === 'rocks') || a.title.localeCompare(b.title));
const wanted = { crawler: (f) => f === 'world.json' || pictures.has(f), flight: (f) => !f.startsWith('park_') && !mapOnly.has(f) };

for (const name of names) {
  const app = APPS[name], page = process.env.PAGE ?? app.page;
  const js = await build({ entryPoints: [app.entry], bundle: true, format: 'esm', minify: true, write: false, target: 'es2022', legalComments: 'none', define: { CRAWLER: String(name === 'crawler') } });
  const assets = [
    `<script type="application/json" id="layout">${JSON.stringify(layout('sim/state.blood'))}</script>`,
    ...(name === 'crawler' ? [`<script type="application/json" id="worlds">${JSON.stringify(worlds)}</script>`] : []),
    asset('heli.wasm', 'dist/heli.wasm', 'application/wasm'),
    ...files.filter(wanted[name]).map((f) => asset(f, `${SITES}/${f}`, f.endsWith('.webp') ? 'image/webp' : 'application/octet-stream')),
  ].join('\n');
  let html = readFileSync(app.html, 'utf8');
  html = html.replaceAll('<!--NAME-->', app.NAME).replace('<!--ICON-->', () => `data:image/svg+xml;base64,${b64(app.icon)}`)
    .replace('/*STYLE*/', () => css(name)).replace('<!--ASSETS-->', () => assets)
    .replace('/*SCRIPT*/', () => js.outputFiles[0].text.replaceAll('</script', '<\\/script'));
  writeFileSync(page, html);
  console.log(`${page} ${(html.length / 1e6).toFixed(1)} MB, code ${(js.outputFiles[0].text.length / 1e6).toFixed(2)} MB`);
}
