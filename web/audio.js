// Engine sound built from the rotor and tail speeds the flight model reports.
export function createAudio() {
  let ctx = null, n = null, volume = 0.6;
  function start() {
    if (ctx) { ctx.resume(); return; }
    ctx = new AudioContext();
    const master = ctx.createGain(); master.gain.value = 0;
    const air = ctx.createBiquadFilter(); air.type = 'lowpass'; air.frequency.value = 9000;
    const comp = ctx.createDynamicsCompressor();
    air.connect(master); master.connect(comp); comp.connect(ctx.destination);
    const wave = (amps) => ctx.createPeriodicWave(new Float32Array(amps.length + 1), new Float32Array([0, ...amps]));
    const tone = (amps) => {
      const o = ctx.createOscillator(), g = ctx.createGain(); o.setPeriodicWave(wave(amps)); g.gain.value = 0; o.connect(g); g.connect(air); o.start(); return { o, g };
    };
    const len = ctx.sampleRate * 3, buf = ctx.createBuffer(1, len, ctx.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
    const noise = (type, f, q) => {
      const s = ctx.createBufferSource(); s.buffer = buf; s.loop = true;
      const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q;
      const g = ctx.createGain(); g.gain.value = 0; s.connect(b); b.connect(g); g.connect(air); s.start(); return { b, g };
    };
    const main = tone([1, 0.75, 0.5, 0.4, 0.28, 0.2, 0.14, 0.1, 0.07, 0.05]);
    const motor = tone([0.6, 0, 0.3, 0, 0.2]);
    const tail = tone([1, 0.6, 0.38, 0.22, 0.12, 0.08]);
    const wash = noise('bandpass', 900, 0.6);
    // The wash is chopped at blade-pass frequency, which gives the rotor its texture.
    const chop = ctx.createGain(); chop.gain.value = 0; main.o.connect(chop); chop.connect(wash.g.gain);
    const hiss = noise('highpass', 4200, 0.4);
    n = { master, air, main, motor, tail, wash, chop, hiss };
  }
  function update(s, dist, closing, paused) {
    if (!ctx || !n) return;
    const t = ctx.currentTime, set = (p, v, k = 0.03) => p.setTargetAtTime(v, t, k);
    const shift = 1 + Math.max(-20, Math.min(20, closing)) / 343;
    // The Tiny Twig's little propeller turns four times as fast as the rotor and has no tail.
    const plane = s.cfg_plane > 0.5, full = plane ? 1450 : 398;
    const r = s.rotor / full, tl = plane ? 0 : s.tail / 2600, load = plane ? 0.4 + s.throttle : Math.min(Math.abs(s.torque) / 0.022, 3);
    set(n.master.gain, paused ? 0 : volume * Math.min((plane ? 6 : 1.6) / Math.max(dist, 1.2), 1), 0.05);
    set(n.air.frequency, 14000 / (1 + dist * 0.05));
    set(n.main.o.frequency, Math.max((s.rotor / Math.PI) * shift, 1)); set(n.main.g.gain, 0.16 * r * r * (0.6 + 0.4 * load));
    set(n.motor.o.frequency, Math.max((s.rotor / (2 * Math.PI)) * (plane ? 7 : 14) * shift, 1)); set(n.motor.g.gain, 0.02 * Math.min(r * 2, 1) * (0.5 + 0.5 * load) * (s.in_hold > 0.5 ? 0.15 : 1));
    set(n.tail.o.frequency, Math.max((s.tail / Math.PI) * shift, 1), 0.015); set(n.tail.g.gain, 0.085 * tl * tl);
    const w = 0.1 * r * r * (0.5 + 0.5 * load) + s.vortex * 0.25 + (plane ? 0.0009 * s.airspeed * s.airspeed / Math.max(dist * 0.3, 1) : 0);
    set(n.wash.g.gain, w); set(n.chop.gain, w * 0.6); set(n.wash.b.frequency, 500 + 700 * Math.min(r, 1.2)); set(n.hiss.g.gain, 0.03 * r * r + 0.03 * tl * tl);
  }
  function burst(freq, q, gain, time, type = 'bandpass') {
    if (!ctx) return;
    const s = ctx.createBufferSource(), b = ctx.createBuffer(1, ctx.sampleRate * time, ctx.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.exp((-6 * i) / d.length);
    const f = ctx.createBiquadFilter(), g = ctx.createGain(); f.type = type; f.frequency.value = freq; f.Q.value = q; g.gain.value = gain * volume;
    s.buffer = b; s.connect(f); f.connect(g); g.connect(ctx.destination); s.start();
  }
  function chime(up) {
    if (!ctx) return;
    for (const [i, f] of (up ? [660, 880, 1320] : [880]).entries()) {
      const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime + i * 0.1;
      o.frequency.value = f; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.08 * volume, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.35);
      o.connect(g); g.connect(ctx.destination); o.start(t); o.stop(t + 0.4);
    }
  }
  return {
    start, update, chime,
    crash() { burst(1700, 0.7, 0.9, 0.35); burst(300, 0.8, 0.9, 0.25); setTimeout(() => burst(2400, 2, 0.4, 0.12), 130); setTimeout(() => burst(900, 1.5, 0.3, 0.12), 260); },
    touch(v) { burst(420, 1, Math.min(v * 0.35, 0.5), 0.09); },
    set volume(v) { volume = v; },
  };
}
