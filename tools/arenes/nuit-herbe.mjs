// Contrôle « plus d'herbe, pas de sol non texturé » : la couleur de remplacement du gazon (uNuitBitume) devient magenta ; tout pixel magenta d'une capture est un endroit où le gazon
// du .glb serait encore visible (remplacé par un aplat, donc non texturé). Écrit herbe_<variante>_<taille>_cap<c>.png. Usage : node tools/arenes/nuit-herbe.mjs B [port] [dossier]
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
const V = process.argv[2] ?? 'B', PORT = process.argv[3] ?? '5201', OUT = process.argv[4] ?? 'reports/arenes-v1/nuit/herbe';
mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
for (const [w, h] of [[832, 384], [1600, 900]]) {
  const page = await (await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: w < 900, hasTouch: w < 900 })).newPage();
  await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&q=high&fond=c4&nuit=${V}`, { waitUntil: 'load' });
  await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
  await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: false, split: false, map: 'pool' }); });
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
  await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true && !!window.__nuitDecor, null, { timeout: 60000 });
  await page.evaluate(() => { window.ctx.three.uiRoot.style.visibility = 'hidden'; window.__nuit.u.uNuitBitume.value.set('#ff00ff'); });
  for (const cap of [0, 90, 180, 270]) {
    await page.evaluate((deg) => { const a = deg * Math.PI / 180, s = window.ctx.state; clearInterval(window.__figer); const poser = () => { s.players[0].pos = [0, -0.97, 0]; s.players[1].pos = [7 * Math.cos(a), -0.9, 7 * Math.sin(a)]; }; poser(); window.__figer = setInterval(poser, 30); }, cap);
    await new Promise((r) => setTimeout(r, 3200));
    await page.screenshot({ path: `${OUT}/herbe_${V}_${w}x${h}_cap${cap}.png` });
  }
  await page.close();
}
await browser.close();
