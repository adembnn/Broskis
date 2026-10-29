// Relève les caméras du jeu (matrice vue x projection, rectangle de chaque vue) aux 4 caps et aux 2 tailles, pour simuler la visibilité de points du décor (lampes) hors navigateur.
// Usage : node tools/arenes/nuit-cameras.mjs [port] [sortie.json]
import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';
const PORT = process.argv[2] ?? '5201', OUT = process.argv[3] ?? 'cameras.json';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const res = [];
for (const [w, h] of [[832, 384], [1600, 900]]) {
  const tel = w < 900;
  const page = await (await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: tel, hasTouch: tel })).newPage();
  await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&q=high&fond=c4`, { waitUntil: 'load' });
  await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
  await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: false, split: false, map: 'pool' }); });
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
  await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
  for (const cap of [0, 90, 180, 270]) {
    await page.evaluate((deg) => { const a = deg * Math.PI / 180, s = window.ctx.state; clearInterval(window.__figer); const poser = () => { s.players[0].pos = [0, -0.97, 0]; s.players[1].pos = [7 * Math.cos(a), -0.9, 7 * Math.sin(a)]; }; poser(); window.__figer = setInterval(poser, 30); }, cap);
    await new Promise((r) => setTimeout(r, 3500));
    const vues = await page.evaluate(() => window.ctx.three.views().filter((v) => v.visible !== false).map((v) => { const c = v.camera; c.updateMatrixWorld(true); const m = c.projectionMatrix.clone().multiply(c.matrixWorldInverse); return { player: v.player, x: v.x, y: v.y, width: v.width, height: v.height, pos: c.position.toArray(), vp: m.toArray() }; }));
    res.push({ w, h, cap, vues });
  }
  await page.close();
}
writeFileSync(OUT, JSON.stringify(res));
console.log('ok', res.length, res.map((r) => r.vues.length).join(','));
await browser.close();
