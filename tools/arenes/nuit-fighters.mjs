// Inspecte les combattants dans le moteur : maillages, matériaux, coques de contour, projeteurs d'ombre, et la liste des projeteurs d'ombre par famille. Usage : node tools/arenes/nuit-fighters.mjs [D|ref] [port]
import { chromium } from 'playwright';
const V = process.argv[2] ?? 'D', PORT = process.argv[3] ?? '5201';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await (await browser.newContext({ viewport: { width: 832, height: 384 }, isMobile: true, hasTouch: true })).newPage();
await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&fond=c4${V === 'ref' ? '' : '&nuit=' + V}`, { waitUntil: 'load' });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => window.__mapInfo?.()?.loaded !== false, null, { timeout: 120000 });
await new Promise((r) => setTimeout(r, 3000));
const out = await page.evaluate(() => {
  const sc = window.ctx.three.scene; const res = { fighters: [], casters: {} };
  sc.traverse((o) => { if (o.name.startsWith('fighter-') && !o.name.includes('/') && o.parent) { const f = { name: o.name, parent: o.parent.name, meshes: 0, shells: 0, mats: {}, cast: 0 };
    o.traverse((c) => { if (!c.isMesh) return; if (c.userData.isOutline) f.shells++; else { f.meshes++; const t = c.material.type; f.mats[t] = (f.mats[t] || 0) + 1; if (c.castShadow) f.cast++; } }); res.fighters.push(f); } });
  sc.traverse((o) => { if ((o.isMesh) && o.castShadow && o.visible) { let k = o.name || o.type; let p = o; while (p && !p.name.startsWith('piece-') && !p.name.startsWith('fighter-')) p = p.parent; if (p) k = p.name.startsWith('piece-') ? 'piece-*' : 'fighter-*'; res.casters[k] = (res.casters[k] || 0) + 1; } });
  return res;
});
console.log(JSON.stringify(out, null, 1));
await browser.close();
