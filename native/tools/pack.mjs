// Puts the game for the browser into one file: the page, the host script, the game and everything it reads.
//   node native/tools/pack.mjs <out.html> [map …]      only these maps when any are named
import { readFileSync, writeFileSync } from 'node:fs'; import { build } from 'esbuild'; import { maps, place } from './maps.mjs';
process.chdir(new URL('..', import.meta.url).pathname); const [out, ...only] = process.argv.slice(2), list = maps(only), b64 = (b) => Buffer.from(b).toString('base64'), asset = (name, b) => `<script type="text/plain" id="a:${name}">${b64(b)}</script>`;
const js = await build({ entryPoints: ['host/main.js'], bundle: true, format: 'esm', minify: true, write: false, target: 'es2022' });
const assets = [asset('game.wasm', readFileSync('build/game.wasm')), asset('maps.json', JSON.stringify(list)), asset('craft.bin', readFileSync('craft/data/craft.bin')), ...[...new Set(list.flatMap((m) => m.files))].map((f) => asset(f, readFileSync(place(f))))].join('\n');
const html = readFileSync('host/index.html', 'utf8').replace('<html', () => `<!--\n${readFileSync('NOTICE.txt', 'utf8')}-->\n<html`).replace('<!--ICON-->', () => `data:image/svg+xml;base64,${b64(readFileSync('../assets/crawler.svg'))}`).replace('<!--ASSETS-->', () => assets).replace('/*SCRIPT*/', () => js.outputFiles[0].text.replaceAll('</script', '<\\/script'));
writeFileSync(out, html); console.log(`${out} ${(html.length / 1e6).toFixed(1)} MB, host ${(js.outputFiles[0].text.length / 1e3).toFixed(1)} kB`);
