// Sound, phones, old saves, missing files, frame rate. node tools/verify.mjs outdir [webkit]
import { open, fps } from './play.mjs'; const out = process.argv[2] || '.', engine = process.argv[3] || 'chromium', root = new URL('..', import.meta.url).pathname;
const ready = p => p.waitForFunction(() => !!window.__wk && !document.querySelector('#title').hidden);
const peak = (p, ms = 2500) => p.evaluate(async ms => { let m = 0; const t = performance.now(); while (performance.now() - t < ms) { m = Math.max(m, __wk.audioLevel()); await new Promise(r => setTimeout(r, 40)); } return +m.toFixed(4); }, ms);
const section = async (name, fn) => { try { console.log('##', name, JSON.stringify(await fn())); } catch (e) { console.log('##', name, 'FAILED', e.message.slice(0, 300)); } };
const only = (process.argv[4] || '').split(',').filter(Boolean), want = k => !only.length || only.includes(k);
if (want('phone')) await section('phone portrait: audio + touch', async () => {
  const o = await open(root, { phone: true, engine }), p = o.page, r = {}; await ready(p); await p.waitForTimeout(1200); r.before = await p.evaluate(() => __wk.AU.ctx?.state ?? 'none'); await p.screenshot({ path: `${out}/v_${engine}_port_title.png` });
  await p.tap('#bNew'); await p.waitForTimeout(3500); r.state = await p.evaluate(() => __wk.AU.ctx?.state); r.titleOrDay = await peak(p); r.track = await p.evaluate(() => __wk.AU.cur?.name);
  await p.screenshot({ path: `${out}/v_${engine}_port_say.png` }); await p.evaluate(() => __wk.advance()); await p.waitForTimeout(700); await p.screenshot({ path: `${out}/v_${engine}_port_play.png` });
  r.fps = await fps(p); await p.tap('#bMenu'); await p.waitForTimeout(400); await p.tap('#bMus'); await p.tap('#bSnd'); await p.waitForTimeout(1200); r.muted = await peak(p, 1000); await p.tap('#bMus'); await p.tap('#bSnd'); await p.waitForTimeout(3000); r.unmuted = await peak(p); r.errs = o.errs; await o.close(); return r;
});
if (want('land')) await section('phone landscape + Chinese', async () => {
  const o = await open(root, { phone: true, landscape: true, engine }), p = o.page; await ready(p); await p.tap('#bLang'); await p.waitForTimeout(600); await p.screenshot({ path: `${out}/v_${engine}_land_title.png` }); await p.tap('#bNew'); await p.waitForTimeout(700); await p.evaluate(() => __wk.advance()); await p.waitForTimeout(800); await p.screenshot({ path: `${out}/v_${engine}_land_play.png` });
  await p.tap('#bCraft'); await p.waitForTimeout(500); await p.screenshot({ path: `${out}/v_${engine}_land_craft.png` }); const r = { errs: o.errs }; await o.close(); return r;
});
if (want('music')) await section('every track plays, per scene', async () => {
  const o = await open(root, { engine }), p = o.page, r = {}; await ready(p); await p.click('#bLang'); await p.click('#bLang'); await p.waitForTimeout(4500); r.title = [await p.evaluate(() => __wk.AU.cur?.name), await peak(p, 1500)]; await p.click('#bNew'); await p.waitForTimeout(500); await p.evaluate(() => __wk.advance());
  const scene = async (k, f) => { await p.evaluate(f); await p.waitForTimeout(6500); r[k] = [await p.evaluate(() => __wk.AU.cur?.name), await peak(p, 1500)]; };
  await scene('morning', () => __wk.set({ t: .35 })); await scene('afternoon', () => __wk.set({ t: .6 })); await scene('night', () => __wk.set({ t: .95 })); await scene('shrine', () => { const s = __wk.shrineObjs[1]; __wk.set({ t: .4 }); __wk.player.position.set(s.x + 5, 0, s.z + 5); }); r.errs = o.errs; await o.close(); return r;
});
if (want('save')) await section('save from the first release', async () => {
  const o = await open(root, { engine }), p = o.page; await ready(p);
  await p.evaluate(() => localStorage.setItem('wk-save', JSON.stringify({ v: 1, day: 3, t: .4, hp: 80, food: 60, warm: 90, sta: 100, inv: { wood: 7, stone: 5, berry: 4, seed: 2 }, team: ['moss', 'ember'], friends: { moss: 1, ember: 1 }, seen: { moss: true, ember: true }, lit: { moss: true }, fires: [[__wk.SPAWN[0] + 3, __wk.SPAWN[1]]], flags: { wood: true, stone: true, berry: true, fire: true, slept: true }, step: 6, pos: [...__wk.SPAWN], played: 900, complete: false })));
  await p.reload(); await ready(p); await p.click('#bNew'); await p.waitForTimeout(300); const confirm = await p.textContent('#bNew'), stillTitle = await p.isVisible('#title'); await p.click('#bCont'); await p.waitForTimeout(1500); await p.screenshot({ path: `${out}/v_${engine}_save.png` });
  const r = { confirm, stillTitle, ...(await p.evaluate(() => ({ day: __wk.G().day, wood: __wk.G().inv.wood, team: __wk.G().team, step: __wk.G().step, fires: __wk.FIRES.length, obj: document.querySelector('#obj')?.textContent }))), errs: o.errs }; await o.close(); return r;
});
if (want('fallback')) await section('models missing', async () => {
  const o = await open('about:blank'.replace('about:blank', root), { engine }), p = o.page; await p.route('**/*.glb', r => r.abort()); o.errs.length = 0; await p.reload(); await ready(p); await p.click('#bNew'); await p.waitForTimeout(700); await p.evaluate(() => __wk.advance()); await p.waitForTimeout(900); await p.screenshot({ path: `${out}/v_${engine}_fallback.png` }); const r = { pageErrors: o.errs.filter(e => e.startsWith('PAGEERROR')) }; await o.close(); return r;
});
if (want('fps')) await section('fps', async () => { const r = {}; for (const q of ['high', 'low']) { const o = await open(root, { engine }), p = o.page; await p.evaluate(q => localStorage.setItem('wk-q', q), q); await p.reload(); await ready(p); r[q + '_title'] = await fps(p); await p.click('#bNew'); await p.waitForTimeout(600); await p.evaluate(() => __wk.advance()); await p.waitForTimeout(1500); r[q + '_play'] = await fps(p, 4000); r[q + '_model'] = await p.evaluate(() => performance.getEntriesByType('resource').filter(e => /glb/.test(e.name)).map(e => e.name)[0]?.split('/').slice(-2)[0]); await p.screenshot({ path: `${out}/v_${engine}_${q}.png` }); await o.close(); } return r; });
