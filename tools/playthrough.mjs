// Plays the whole game with real key presses, following the on-screen waypoint. node tools/playthrough.mjs [outdir]
import { open } from './play.mjs'; const out = process.argv[2] || '.', root = new URL('..', import.meta.url).pathname;
const o = await open(root); const p = o.page; await p.waitForFunction(() => !!window.__wk && !document.querySelector('#title').hidden); await p.click('#bNew'); await p.waitForTimeout(800);
const res = await p.evaluate(async () => {
  const w = __wk, ev = (t, k) => dispatchEvent(new KeyboardEvent(t, { key: k, bubbles: true })), tap = k => { ev('keydown', k); ev('keyup', k); }, wait = ms => new Promise(r => setTimeout(r, ms)), $ = q => document.querySelector(q);
  const G = () => w.G(), log = []; let step = -1, stepT = 0, throws = 0, faints = 0, minFood = 100, minWarm = 100, minHp = 100, stuck = 0, side = 0, sideT = 0, last = [0, 0], T = 0, deadline = performance.now() + 150000, hpWas = 100, toasts = {};
  new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => { const t = n.textContent; toasts[t] = (toasts[t] || 0) + 1; }))).observe($('#toasts'), { childList: true });
  const tick = n => { w.tick(n); T += n * .05; }; const move = (on, run) => { ev(on ? 'keydown' : 'keyup', 'w'); ev(on && run ? 'keydown' : 'keyup', 'Shift'); };
  let n = 0;
  while (performance.now() < deadline && !G().complete) {
    if (++n % 40 === 0) await wait(0);
    if (!$('#say').hidden) { move(false); tap('e'); await wait(5); continue; }
    if (G().step !== step) { log.push(`step ${step} done after ${Math.round(stepT)}s (day ${G().day}, ${(G().t * 24).toFixed(1)}h)`); step = G().step; stepT = 0; }
    const g0 = T; minFood = Math.min(minFood, G().food); minWarm = Math.min(minWarm, G().warm); minHp = Math.min(minHp, G().hp);
    if (G().food < 45 && G().inv.berry > 1) tap('h');
    if (w.MOBS.some(m => m.bind)) { move(false); tick(4); stepT += T - g0; continue; }
    if (step === 4 && G().inv.wood >= 6 && G().inv.stone >= 4) { move(false); tap('c'); await wait(30); const b = $('#mk_fire'); if (b && !b.disabled) b.click(); await wait(30); if (!$('#modal').hidden) tap('Escape'); await wait(30); w.cam.yaw += .9; move(true); tick(8); move(false); stepT += T - g0; continue; }
    if (G().inv.seed < 1 && G().inv.wood >= 2 && G().inv.berry >= 1 && step >= 3) { move(false); tap('c'); await wait(20); $('#mk_seed')?.click(); await wait(20); if (!$('#modal').hidden) tap('Escape'); await wait(20); }
    let goal = w.goal(), P = w.player.position; const needs = G().step >= 6 && (G().inv.berry < 2 || (G().inv.seed < 1 && G().inv.wood < 2));
    if (needs) { const k = G().inv.berry < 2 ? 'bush' : 'tree'; let b = 1e9; for (const r of w.RES) if (r.type === k && (k === 'bush' ? r.ripe : r.cd <= 0)) { const d = Math.hypot(r.x - P.x, r.z - P.z); if (d < b) { b = d; goal = r; } } }
    if (!goal) { move(false); tick(10); stepT += T - g0; continue; }
    const dx = goal.x - P.x, dz = goal.z - P.z, d = Math.hypot(dx, dz); w.cam.yaw = Math.atan2(-dx, -dz) + side; w.cam.pitch = .2;
    const prompt = $('#prompt') && !$('#prompt').hidden, kin = w.MOBS.find(m => m.wild && Math.hypot(m.x - goal.x, m.z - goal.z) < .3 && !needs);
    if (kin && kin.fed && d < 5) { move(false); w.cam.yaw = Math.atan2(-dx, -dz); tick(3); tap('f'); throws++; tick(14); }
    else if (prompt && ((f, t) => f && (f.m ? kin === f.m : Math.hypot(f.r.x - goal.x, f.r.z - goal.z) < .5))(w.focus())) { move(false); tap('e'); tick(3); if (G().step === 5 || (G().step === 6 && w.focus()?.r?.type === 'fire')) await wait(1100);  }
    else { move(true, d > 12 && G().sta > 25); tick(2); if (n % 12 === 0) { if (Math.hypot(P.x - last[0], P.z - last[1]) < .6) { side = side ? -side : (Math.random() < .5 ? 1.2 : -1.2); sideT = 25; } last = [P.x, P.z]; } if (sideT > 0 && --sideT === 0) side = 0; }
    if (G().hp >= 60 && hpWas < 3) faints++; hpWas = G().hp; stepT += T - g0;
  }
  move(false); const goalNow = w.goal(); return { complete: G().complete, step: G().step, gameMinutes: +(T / 60).toFixed(1), day: G().day, log, throws, faints, minFood: Math.round(minFood), minWarm: Math.round(minWarm), minHp: Math.round(minHp), friends: G().friends, lit: G().lit, inv: G().inv, team: G().team, goalNow, pos: w.player.position.toArray().map(Math.round), toasts };
});
console.log(JSON.stringify(res, null, 1)); await p.waitForTimeout(1500); await p.screenshot({ path: out + '/p_end.png' }); console.log('errors', o.errs); await o.close();
