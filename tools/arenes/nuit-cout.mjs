// Où part le coût de la passe de nuit : appels de dessin et triangles de la scène, avec et sans chaque morceau du rig. Usage : node tools/arenes/nuit-cout.mjs B [port]
import { chromium } from 'playwright';
const V = process.argv[2] ?? 'B', PORT = process.argv[3] ?? '5201';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await (await browser.newContext({ viewport: { width: 832, height: 384 }, isMobile: true, hasTouch: true })).newPage();
await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&fond=c4${V === 'ref' ? '' : '&nuit=' + V}`, { waitUntil: 'load' });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: false, split: false, map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
if (V !== 'ref') await page.waitForFunction(() => !!window.__nuitDecor, null, { timeout: 60000 });
await new Promise((r) => setTimeout(r, 2500));
const out = await page.evaluate(async () => {
  const r = window.ctx.three.renderer, sc = window.ctx.three.scene;
  r.info.autoReset = false;
  const mesure = async (nom) => { await new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(ok))); r.info.reset(); window.ctx.three.render(); return { nom, calls: r.info.render.calls, tris: r.info.render.triangles }; };
  const res = [await mesure('tout')];
  const rig = sc.getObjectByName('nuit-rig'); const dec = sc.getObjectByName('nuit-decor');
  const lumieres = []; sc.traverse((o) => { if (o.isLight) lumieres.push(o.type + (o.visible ? '' : '(cachée)') + (o.castShadow ? '+ombre' : '')); });
  if (dec) { dec.visible = false; res.push(await mesure('sans anneau de décor')); dec.visible = true; }
  if (rig) { rig.visible = false; res.push(await mesure('sans rig')); rig.visible = true; }
  const gros = []; sc.traverse((o) => { if (o.isMesh || o.isInstancedMesh) { const g = o.geometry; const t = (g.index ? g.index.count : g.attributes.position.count) / 3 * (o.isInstancedMesh ? o.count : 1); if (t > 3000) gros.push(`${o.name || o.type} ${Math.round(t)} tris ombre=${o.castShadow} vis=${o.visible}`); } });
  return { res, lumieres, gros, decor: window.__nuitDecor ?? null };
});
console.log(JSON.stringify(out, null, 1));
await browser.close();
