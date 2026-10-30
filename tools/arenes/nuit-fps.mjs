// Coût en images/seconde des morceaux de la passe de nuit (développement, q=high, 832x384 tactile). Usage : node tools/arenes/nuit-fps.mjs B [port]
import { chromium } from 'playwright';
const V = process.argv[2] ?? 'B', PORT = process.argv[3] ?? '5201';
const browser = await chromium.launch({ headless: false, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
const page = await (await browser.newContext({ viewport: { width: 832, height: 384 }, deviceScaleFactor: 2.8125, isMobile: true, hasTouch: true })).newPage();
await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&q=high&fond=c4${V === 'ref' ? '' : '&nuit=' + V}`, { waitUntil: 'load' });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: false, split: false, map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
if (V !== 'ref') await page.waitForFunction(() => !!window.__nuitDecor, null, { timeout: 60000 });
await new Promise((r) => setTimeout(r, 3000));
const fps = () => page.evaluate(() => new Promise((ok) => { const d = []; let l = performance.now(); const f = (t) => { d.push(t - l); l = t; if (d.length < 240) requestAnimationFrame(f); else { d.sort((a, b) => a - b); ok({ moy_ms: +(d.reduce((a, b) => a + b) / d.length).toFixed(2), p95_ms: +d[Math.floor(d.length * 0.95)].toFixed(1), max_ms: +d[d.length - 1].toFixed(1) }); } }; requestAnimationFrame(f); }));
const res = { base: await fps() };
if (V !== 'ref') {
  const tog = async (nom, avant, apres) => { await page.evaluate(avant); await fps(); res[nom] = await fps(); await page.evaluate(apres); await fps(); };   // une mesure d'échauffement (recompilation) avant la vraie
  await tog('sans_spots', () => { window.__sv = []; window.ctx.three.scene.traverse((o) => { if (o.isSpotLight) { window.__sv.push(o); o.visible = false; } }); }, () => { for (const o of window.__sv) o.visible = true; });
  await tog('sans_flaques', () => { window.__n = window.__nuit.u.uNuitPhareN.value; window.__nuit.u.uNuitPhareN.value = 0; }, () => { window.__nuit.u.uNuitPhareN.value = window.__n; });
  await tog('sans_faisceaux_ni_lampes', () => { window.__sh = []; window.ctx.three.scene.getObjectByName('nuit-rig').children.forEach((o) => { if (o.isMesh && (o.material.isShaderMaterial || o.isInstancedMesh)) { window.__sh.push(o); o.visible = false; } }); }, () => { for (const o of window.__sh) o.visible = true; });
  await tog('sans_anneau', () => { const d = window.ctx.three.scene.getObjectByName('nuit-decor'); if (d) d.visible = false; }, () => { const d = window.ctx.three.scene.getObjectByName('nuit-decor'); if (d) d.visible = true; });
}
console.log(V, JSON.stringify(res, null, 1));
await browser.close();
