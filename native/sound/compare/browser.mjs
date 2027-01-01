// Writes the scenes as numbers and as the browser version sounds.   node browser.mjs <folder> [strict] [scene ...]
import { build } from 'esbuild'; import { chromium } from 'playwright-core'; import { mkdirSync, writeFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
import { scenes, row } from './scenes.mjs';
const [out, ...rest] = process.argv.slice(2), exact = rest[0] === 'strict', only = exact ? rest.slice(1) : rest, here = fileURLToPath(new URL('.', import.meta.url)); mkdirSync(`${out}/scenes`, { recursive: true }); mkdirSync(`${out}/browser`, { recursive: true });
const js = (await build({ entryPoints: [`${here}browser.js`], bundle: true, write: false, format: 'iife', logLevel: 'error' })).outputFiles[0].text;
const browser = await chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] }), page = await browser.newPage(); page.on('pageerror', (e) => console.log('page:', e.message)); page.on('console', (m) => console.log('page:', m.text()));
await page.setContent('<p>'); await page.addScriptTag({ content: js });
for (const [name, c] of Object.entries(scenes)) { if (only.length && !only.includes(name)) continue; writeFileSync(`${out}/scenes/${name}.scene`, Buffer.from(row(c).buffer)); const r = await page.evaluate(([n, exact]) => play(n, 12345, exact), [name, exact]); writeFileSync(`${out}/browser/${name}.f32`, Buffer.from(r.data, 'base64')); console.log(name, `${(r.ms / c.s).toFixed(0)} ms for a second, with the updates`); }
await browser.close();
