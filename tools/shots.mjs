// node tools/shots.mjs outdir : quick look at the game in several places
import { open, fps } from './play.mjs'; const out = process.argv[2], root = new URL('..', import.meta.url).pathname;
const o = await open(root); const p = o.page; await p.waitForFunction(() => !!window.__wk && !document.querySelector('#title').hidden, null, { timeout: 60000 }); await p.waitForTimeout(1500); await p.screenshot({ path: out + '/s_title.png' });
await p.click('#bNew'); await p.waitForTimeout(500); await p.evaluate(() => __wk.advance()); await p.waitForTimeout(1200); await p.screenshot({ path: out + '/s_spawn.png' });
const at = async (name, fn, ms = 900) => { await p.evaluate(fn); await p.waitForTimeout(ms); await p.screenshot({ path: out + '/s_' + name + '.png' }); };
await at('hero', () => { const w = __wk; w.cam.yaw = w.player.rotation.y + .5; w.cam.dist = 3.5; w.cam.pitch = .1; });
await at('shrine', () => { const w = __wk, s = w.shrineObjs[0]; w.player.position.set(s.x + 6, w.getH(s.x + 6, s.z + 6), s.z + 6); w.cam.yaw = .8; w.cam.dist = 7; w.cam.pitch = .25; w.G().team = ['moss']; w.lightShrine(s); }, 1500);
await at('forest', () => { const w = __wk, s = w.shrineObjs[3]; w.player.position.set(s.x + 9, 0, s.z + 9); w.cam.yaw = 2.5; w.cam.pitch = .2; });
await at('heart', () => { const w = __wk, [x, z] = w.HEART; w.player.position.set(x, 0, z + 16); w.cam.yaw = 0; w.cam.dist = 9; w.cam.pitch = .05; });
for (const sp of ['moss', 'puddle', 'ember', 'thistle', 'glim']) await at('kin_' + sp, `(()=>{const w=__wk; for(const m of w.MOBS) if(m.sp==='${sp}'&&m.wild){ m.x=w.player.position.x+Math.sin(w.cam.yaw)*1.6; m.z=w.player.position.z+Math.cos(w.cam.yaw)*1.6; m.hd=w.cam.yaw; m.st='idle'; m.t=9; m.calm=9; break; } w.cam.dist=5; w.cam.pitch=.25; })()`, 700);
console.log('fps', await fps(p), 'info', await p.evaluate(() => { const i = __wk.renderer.info; return [i.render.calls, i.render.triangles, i.memory.geometries]; })); console.log(o.errs); await o.close();
