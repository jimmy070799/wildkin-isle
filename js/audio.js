// All sound for Wildkin Isle: unlock, streamed-in music loops, ambience beds, creature voices and effects.
const LOOPS = { title: 80, day1: 76.8, day2: 68.5714, night: 64, bond: 30.9677, shrine: 36.3636, ending: 73.8461 }, PAD = .25;
const LEVEL = { title: .8, day1: .55, day2: .62, night: .75, bond: .62, shrine: .75, ending: .85 };
const load = (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : v === '1'; } catch { return d; } };
const keep = (k, v) => { try { localStorage.setItem(k, v ? '1' : '0'); } catch { } };
export const AU = { ctx: null, music: load('wk-mus', true), sound: load('wk-snd', true), want: null, cur: null };
let master, mus, snd, wet, noise, beds, analyser; const buffers = {}, pending = {}; const R = (a, b) => a + (b - a) * Math.random();

export function initAudio() {
  if (AU.ctx) return;
  const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
  let c; try { c = AU.ctx = new C(); } catch { return; }
  master = c.createGain(); master.gain.value = .9; const lim = c.createDynamicsCompressor(); lim.threshold.value = -10; lim.ratio.value = 8; lim.attack.value = .004; lim.release.value = .2; master.connect(lim); lim.connect(c.destination);
  analyser = c.createAnalyser(); analyser.fftSize = 2048; lim.connect(analyser);
  mus = c.createGain(); mus.gain.value = AU.music ? 1 : 0; mus.connect(master); snd = c.createGain(); snd.gain.value = AU.sound ? 1 : 0; snd.connect(master);
  noise = c.createBuffer(1, c.sampleRate * 3, c.sampleRate); { const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
  const v = c.createConvolver(), n = c.sampleRate * 1.6 | 0, ir = c.createBuffer(2, n, c.sampleRate); for (let k = 0; k < 2; k++) { const d = ir.getChannelData(k); let l = 0; for (let i = 0; i < n; i++) { l += .4 * ((Math.random() * 2 - 1) - l); d[i] = l * (1 - i / n) ** 3; } } v.buffer = ir; wet = c.createGain(); wet.gain.value = .5; wet.connect(v); v.connect(snd);
  const bed = (type, f, q) => { const s = c.createBufferSource(); s.buffer = noise; s.loop = true; const fl = c.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = c.createGain(); g.gain.value = 0; s.connect(fl); fl.connect(g); g.connect(snd); s.start(0, Math.random() * 2); return { fl, g }; };
  beds = { sea: bed('lowpass', 520, .3), hiss: bed('bandpass', 2600, .4), wind: bed('bandpass', 380, 1.2), leaf: bed('bandpass', 3400, .5), fire: bed('bandpass', 700, .5) };
  if (AU.want) { const w = AU.want; AU.want = null; music(w); }
}
// Browsers start audio paused, and phones pause it again after calls or tab switches: so every gesture tries to resume.
export function installUnlock() {
  try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch { }
  const go = () => { initAudio(); const c = AU.ctx; if (c && c.state !== 'running' && !document.hidden) c.resume().catch(() => { }); };
  for (const e of ['pointerup', 'touchend', 'click', 'keydown']) addEventListener(e, go, { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => { const c = AU.ctx; if (!c) return; (document.hidden ? c.suspend() : c.resume()).catch(() => { }); });
}
export function setMusic(on) { AU.music = on; keep('wk-mus', on); if (mus) mus.gain.setTargetAtTime(on ? 1 : 0, AU.ctx.currentTime, .12); if (on && AU.want) { const w = AU.want; AU.want = null; music(w); } }
export function setSound(on) { AU.sound = on; keep('wk-snd', on); if (snd) snd.gain.setTargetAtTime(on ? 1 : 0, AU.ctx.currentTime, .05); }
const LEGACY = () => { const c = AU.ctx; return b => new Promise((r, j) => c.decodeAudioData(b, r, j)); };
function fetchLoop(name) { return pending[name] ||= fetch(new URL(`../assets/music/${name}.mp3`, import.meta.url)).then(r => { if (!r.ok) throw r.status; return r.arrayBuffer(); }).then(LEGACY()).then(b => buffers[name] = b).catch(() => { setTimeout(() => delete pending[name], 15000); return null; }); }
// Ask for a track; it is downloaded on first use and crossfaded in.
export function music(name, fade = 2.5) {
  if (AU.want === name) return; AU.want = name; if (!AU.ctx || !AU.music) return;
  fetchLoop(name).then(b => {
    if (!b || AU.want !== name || AU.cur?.name === name) return; const c = AU.ctx, t = c.currentTime;
    fadeOut(fade); const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.loop = true; s.loopStart = PAD; s.loopEnd = PAD + LOOPS[name];
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(LEVEL[name], t + fade); s.connect(g); g.connect(mus); s.start(t, PAD); AU.cur = { name, s, g };
  });
}
function fadeOut(f) { const o = AU.cur; if (!o) return; const t = AU.ctx.currentTime; o.g.gain.cancelScheduledValues(t); o.g.gain.setValueAtTime(o.g.gain.value, t); o.g.gain.linearRampToValueAtTime(0, t + f); o.s.stop(t + f + .1); AU.cur = null; }
export function level() { if (!analyser) return 0; const d = new Float32Array(analyser.fftSize); analyser.getFloatTimeDomainData(d); return Math.sqrt(d.reduce((s, x) => s + x * x, 0) / d.length); }

// ---- building blocks ----
const ok = () => AU.ctx && AU.sound && AU.ctx.state === 'running';
function out(g, pan = 0, w = .15) { const c = AU.ctx; let n = g; if (c.createStereoPanner && pan) { n = c.createStereoPanner(); n.pan.value = Math.max(-1, Math.min(1, pan)); g.connect(n); } n.connect(snd); if (w) { const s = c.createGain(); s.gain.value = w; n.connect(s); s.connect(wet); } }
export function tone(f, d = .15, type = 'sine', v = .18, slide = 1, delay = 0, { pan = 0, w = .2, vib = 0, att = .008 } = {}) {
  if (!ok()) return; const c = AU.ctx, t = c.currentTime + delay, o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (slide !== 1) o.frequency.exponentialRampToValueAtTime(f * slide, t + d);
  if (vib) { const l = c.createOscillator(), lg = c.createGain(); l.frequency.value = vib; lg.gain.value = f * .05; l.connect(lg); lg.connect(o.frequency); l.start(t); l.stop(t + d); }
  g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + att); g.gain.exponentialRampToValueAtTime(.0005, t + d); o.connect(g); out(g, pan, w); o.start(t); o.stop(t + d + .05);
}
export function puff(f, d = .12, v = .3, { type = 'bandpass', q = 1, to = 0, delay = 0, pan = 0, w = .12, att = .003 } = {}) {
  if (!ok()) return; const c = AU.ctx, t = c.currentTime + delay, s = c.createBufferSource(), fl = c.createBiquadFilter(), g = c.createGain(); s.buffer = noise; fl.type = type; fl.Q.value = q; fl.frequency.setValueAtTime(f, t); if (to) fl.frequency.exponentialRampToValueAtTime(to, t + d);
  g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + att); g.gain.exponentialRampToValueAtTime(.0005, t + d); s.connect(fl); fl.connect(g); out(g, pan, w); s.start(t, Math.random() * 2); s.stop(t + d + .05);
}
const seq = (fs, gap, d, type, v, o) => fs.forEach((f, i) => tone(f, d, type, v, 1, i * gap, o));
export const SFX = {
  chop() { puff(1500, .05, .7, { q: .8 }); puff(420, .13, .8, { q: 2 }); tone(150, .16, 'triangle', .4, .6); puff(4200, .5, .1, { delay: .08, type: 'highpass' }); },
  rock() { puff(3200, .05, .5, { q: 2 }); tone(1850 * R(.94, 1.06), .16, 'sine', .13, .97); tone(2730, .1, 'sine', .07); puff(600, .16, .4, { delay: .02 }); for (let i = 0; i < 3; i++) puff(R(1500, 2600), .04, .12, { delay: .1 + i * .06, q: 5 }); },
  pick() { for (let i = 0; i < 3; i++) { puff(R(2500, 4200), .05, .16, { delay: i * .07, q: 1.5 }); tone(620 + i * 170, .09, 'sine', .15, 1.35, i * .07); } },
  throw() { puff(500, .28, .28, { to: 2600, q: 1.4 }); tone(330, .24, 'sine', .08, 2.4); },
  pulse(i = 1) { tone([440, 523, 659][i - 1] || 659, .3, 'triangle', .2); tone([880, 1046, 1318][i - 1] || 1318, .4, 'sine', .08, 1, .02, { w: .5 }); },
  win() { seq([587, 740, 880, 1175, 1480], .085, .45, 'triangle', .17, { w: .4 }); tone(2350, .8, 'sine', .05, 1, .4, { w: .7 }); },
  fail() { tone(392, .2, 'triangle', .15, .84); tone(311, .4, 'triangle', .14, .8, .17); puff(900, .25, .15, { delay: .05, to: 300 }); },
  eat() { for (let i = 0; i < 3; i++) puff(R(900, 1500), .06, .35, { delay: i * .11, q: 2.5 }); tone(300, .12, 'sine', .1, .6, .36); },
  craft() { for (let i = 0; i < 3; i++) { puff(1100, .05, .5, { delay: i * .13, q: 2 }); tone(240, .07, 'triangle', .2, .8, i * .13); } seq([784, 1175], .1, .35, 'triangle', .13, { w: .4 }); },
  shrine() { seq([294, 440, 587, 740, 880, 1175, 1480], .12, 1.4, 'sine', .12, { w: .8 }); tone(73, 2.4, 'sine', .4, 1, 0, { att: .3 }); puff(400, 1.8, .16, { to: 5000, att: .7, w: .6 }); },
  ui() { tone(1250, .05, 'sine', .08, 1.2); }, open() { puff(1800, .1, .12, { to: 3200 }); tone(660, .08, 'sine', .07, 1.3); }, close() { puff(2800, .09, .1, { to: 1400 }); tone(740, .08, 'sine', .06, .75); },
  talk() { for (let i = 0; i < 3; i++) tone(R(700, 1050), .11, 'sine', .045, R(.9, 1.2), i * .08, { w: .8 }); }, quest() { seq([587, 880, 1175], .1, .5, 'triangle', .11, { w: .5 }); },
  jump() { puff(700, .1, .12, { to: 1500 }); }, splash() { puff(1500, .28, .3, { to: 500, q: .6 }); tone(420, .1, 'sine', .07, .5); }, hurt() { tone(180, .5, 'sine', .3, .5); },
  chirp(pan = R(-.9, .9)) { const k = Math.random() * 3 | 0, f = R(2300, 3600); if (k === 0) for (let i = 0; i < 4; i++) tone(f, .06, 'sine', .035, 1.35, i * .1, { pan, w: .4 }); else if (k === 1) { tone(f, .16, 'sine', .035, .75, 0, { pan, w: .4 }); tone(f * .8, .2, 'sine', .035, 1.25, .2, { pan, w: .4 }); } else for (let i = 0; i < 7; i++) tone(f * (1 + (i % 2) * .18), .045, 'sine', .025, 1.05, i * .055, { pan, w: .4 }); },
  cricket(pan = R(-.9, .9)) { const f = R(3900, 4600); for (let k = 0; k < 3; k++) for (let i = 0; i < 4; i++) tone(f, .022, 'triangle', .02, 1, k * .3 + i * .034, { pan, w: .05 }); }, owl() { const pan = R(-.8, .8); tone(390, .28, 'sine', .06, .93, 0, { pan, w: .9 }); tone(370, .5, 'sine', .06, .88, .45, { pan, w: .9 }); },
  gull() { const pan = R(-.8, .8), f = R(1100, 1500); for (let i = 0; i < 3; i++) tone(f, .24, 'sawtooth', .012, .66, i * .3, { pan, w: .7, att: .04 }); },
  step(kind, run) { const v = run ? 1.25 : .85; if (kind === 'water') { puff(R(700, 1100), .16, .16 * v, { to: 400, q: .7 }); } else if (kind === 'sand') puff(R(1300, 1800), .1, .07 * v, { q: .6, att: .02 }); else if (kind === 'rock') { puff(R(2000, 2600), .035, .13 * v, { q: 1.5 }); tone(R(150, 180), .05, 'sine', .09 * v, .7); } else { puff(R(2400, 3600), .09, .055 * v, { q: .5, att: .012 }); tone(R(85, 105), .06, 'sine', .11 * v, .7); } },
};
// Each kind of kin has its own way of speaking. mood: 'hi' | 'happy' | 'scared'
export function voice(sp, mood = 'hi', dist = 0, pan = 0) {
  const k = Math.max(0, 1 - dist / 26) ** 1.5; if (k <= 0 || !ok()) return; const o = { pan, w: .3 }, h = mood === 'happy' ? 1.18 : mood === 'scared' ? 1.35 : R(.94, 1.06), n = mood === 'happy' ? 3 : 2;
  if (sp === 'moss') for (let i = 0; i < n; i++) { tone(520 * h * (1 + i * .12), .11, 'triangle', .15 * k, 1.5, i * .13, o); tone(1040 * h, .08, 'sine', .05 * k, 1.4, i * .13, o); }
  else if (sp === 'puddle') for (let i = 0; i < n; i++) { tone(190 * h, .17, 'sine', .28 * k, i % 2 ? 2.1 : 2.8, i * .2, { ...o, vib: 28 }); tone(620 * h, .07, 'sine', .08 * k, 1.8, i * .2 + .12, o); }
  else if (sp === 'ember') { tone(720 * h, .12, 'sawtooth', .05 * k, 1.55, 0, o); tone(1080 * h, .16, 'triangle', .11 * k, .62, .1, o); if (mood !== 'hi') { tone(820 * h, .1, 'sawtooth', .045 * k, 1.5, .28, o); tone(1180 * h, .16, 'triangle', .1 * k, .66, .36, o); } }
  else if (sp === 'thistle') { tone(392 * h, .5, 'sine', .14 * k, 1.34, 0, { ...o, vib: 6, w: .8, att: .08 }); tone(786 * h, .5, 'triangle', .03 * k, 1.34, 0, { ...o, w: .8, att: .08 }); tone(1570 * h, .7, 'sine', .03 * k, 1, .35, { ...o, w: 1 }); }
  else if (sp === 'glim') { [1568, 1976, 2349, 2637].slice(0, n + 1).forEach((f, i) => tone(f * h, .35, 'sine', .05 * k, 1, i * .07, { ...o, w: .9 })); puff(5200, .25, .03 * k, { q: 3, pan }); }
}
let tB = 0, phase = 0;
// e: {shore 0..1, high 0..1, forest 0..1, night 0..1, fire 0..1, live}
export function ambience(dt, e) {
  if (!AU.ctx || !beds) return; phase += dt; tB -= dt; if (tB > 0) return; tB = .12; const t = AU.ctx.currentTime, set = (p, v) => p.setTargetAtTime(v, t, .25);
  const sw = .5 + .5 * Math.sin(phase * .62), sw2 = .5 + .5 * Math.sin(phase * .62 - .9), gust = .55 + .3 * Math.sin(phase * .31) + .15 * Math.sin(phase * .83);
  set(beds.sea.g.gain, e.shore * (.12 + .26 * sw)); set(beds.hiss.g.gain, e.shore * .055 * sw2 ** 3); set(beds.wind.g.gain, (.02 + e.high * .2) * gust); set(beds.wind.fl.frequency, 300 + 260 * gust + e.high * 160); set(beds.leaf.g.gain, e.forest * .022 * gust); set(beds.fire.g.gain, e.fire * .1);
  if (e.fire > .1 && Math.random() < .5) puff(R(900, 3000), .03, .2 * e.fire * Math.random(), { q: 3 });
}
