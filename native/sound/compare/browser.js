// Plays a scene with the real web/crawler-audio.js, but into memory. Runs in the page that browser.mjs opens.
import * as THREE from 'three';
import { createCrawlerAudio } from '../../../web/crawler-audio.js';
import { scenes, RATE, STEPS, DT } from './scenes.mjs';
const dice = (seed) => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** Chromium lags one or more blocks of 128 samples behind with a playback rate that glides, once it has been told a few
 *  times where to. That moves a loop by some samples, which nobody hears, but which hides every other difference when the
 *  two versions are taken from each other. Here the rate is worked out as the standard has it and set block by block. */
function strict() {
  const create = OfflineAudioContext.prototype.createBufferSource; OfflineAudioContext.prototype.createBufferSource = function () {
    const s = create.call(this), p = s.playbackRate, c = this; let now = null, at = 0;
    p.setTargetAtTime = (to, t, slow) => { const q = Math.round(c.currentTime * RATE / 128); now ??= p.value; if (s.glide) { now = s.glide.to + (now - s.glide.to) * Math.exp(-(q - at) * 128 / RATE / s.glide.slow); } at = q; s.glide = { to, slow }; for (let i = 1; i <= STEPS; i++) p.setValueAtTime(to + (now - to) * Math.exp(-i * 128 / RATE / slow), ((q + i) * 128 - 32) / RATE); return p; };
    return s; };
}
window.play = async (name, seed, exact) => {
  if (exact && !window.isStrict) { window.isStrict = true; strict(); }
  const c = scenes[name], frames = Math.floor(c.s / DT), off = new OfflineAudioContext(2, frames * STEPS * 128, RATE), L = c.land; window.AudioContext = function () { return off; }; off.resume2 = off.resume.bind(off); let going = false; off.resume = () => (going ? off.resume2() : Promise.resolve());
  const audio = createCrawlerAudio(); await audio.ready; Math.random = dice(seed); [audio.volume, audio.around, audio.engine] = c.volumes ?? [0.6, 0.6, 0.4]; audio.start(); await new Promise((r) => setTimeout(r, 20));
  const camera = { position: new THREE.Vector3(), quaternion: new THREE.Quaternion() }, park = { outdoor: !!L.outdoor, world: { sounds: { green: L.green, open: L.open, bog: L.bog, sea: L.sea } }, sounds: L, life: { wheels: null }, thin: (x) => thin.has(x) }, thin = new Set();
  const frame = (i) => {
    const { ear: e, truck: s, wheels, others, does } = c.at(i * DT, i); camera.position.set(...e.at); camera.quaternion.set(...e.quat); park.life.wheels = wheels.map((w) => ({ c: new THREE.Vector3(...w.at), on: !!w.on, under: w.under })); thin.clear(); for (const w of wheels) if (w.thin) thin.add(w.at[0]);
    if (does & 1) audio.click(); if (does & 2) audio.greet(true); if (does & 4) audio.greet(false); if (does & 8) audio.arm(); if (does & 16) audio.drown(); let looked = 0;
    audio.update({ ...s }, DT, { camera, onBoard: !!e.board, paused: !!e.paused, park, ceiling: (x, z, y) => (looked++ < s.roofs ? y + 0.5 : 9), lamps: !!s.lamps, tyre: s.tyre, free: s.free, travel: s.travel, cells: s.cells, tracks: !!s.tracks }); audio.others(others, camera, !!e.paused);
  };
  const next = (i) => { if (i < frames) off.suspend((i * STEPS * 128 - 64) / RATE).then(() => { if (Math.round(off.currentTime * RATE) !== i * STEPS * 128) throw new Error('out of step'); frame(i); next(i + 1); off.resume2(); }); };
  frame(0); next(1); going = true; const t0 = performance.now(), b = await off.startRendering(), l = b.getChannelData(0), r = b.getChannelData(1), o = new Float32Array(l.length * 2); for (let i = 0; i < l.length; i++) { o[2 * i] = l[i]; o[2 * i + 1] = r[i]; }
  const u = new Uint8Array(o.buffer); let t = ''; for (let i = 0; i < u.length; i += 32768) t += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return { ms: performance.now() - t0, data: btoa(t) };
};
