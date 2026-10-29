// Où vont les appels de dessin de la piscine : objets visibles par famille (nom), avec et sans ombre portée, pour lister les gains possibles. Usage : node tools/arenes/nuit-appels.mjs [ref|D] [port]
import { chromium } from 'playwright';
const V = process.argv[2] ?? 'D', PORT = process.argv[3] ?? '5201';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await (await browser.newContext({ viewport: { width: 832, height: 384 }, isMobile: true, hasTouch: true })).newPage();
await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&fond=c4${V === 'ref' ? '' : '&nuit=' + V}`, { waitUntil: 'load' });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => window.__mapInfo?.()?.loaded !== false, null, { timeout: 120000 });
if (V !== 'ref') await page.waitForFunction(() => !!window.__nuitDecor, null, { timeout: 60000 });
await new Promise((r) => setTimeout(r, 4000));
const out = await page.evaluate(() => {
  const fam = {}; const add = (k, ombre) => { fam[k] ??= { objets: 0, ombre: 0 }; fam[k].objets++; if (ombre) fam[k].ombre++; };
  window.ctx.three.scene.traverse((o) => {
    if (!(o.isMesh || o.isPoints || o.isLine || o.isSprite) || !o.visible) return; for (let p = o.parent; p; p = p.parent) if (!p.visible) return;
    const n = (o.name || o.type).replace(/[-_ ]?\d+$/, '').replace(/^(piece-)(.*)$/, 'piece-*'); const m = n.startsWith('piece-') ? 'accessoires du décor (pièces physiques)' : n.startsWith('fighter') || n.includes('fighter') ? 'combattants (corps + 3 coques de contour)' : n.startsWith('pool-') ? n : n.startsWith('nuit-') ? n : n.startsWith('la-') || n.startsWith('lsky') ? n : n || o.type;
    add(m, o.castShadow);
  });
  return fam;
});
console.log(V, JSON.stringify(out, null, 1));
await browser.close();
