// Lot 5 : essais de reglage couleur de la piscine sans toucher aux fichiers : surcharge les jetons en memoire
// (src/art/tokens.js, meme module que le jeu) puis relance le match et capture le sol (zenith) et le dos du Knight.
// Usage : node tools/arenes/lot5-essais.mjs --out dossier --variants '[{"tag":"s18","sat":1.8}]' [--port 5196]
// Variantes : sat (decor.saturation), teinte (decor.teinte), expo (toneMappingExposure).
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const OUT = resolve(ROOT, opt('--out', 'reports/arenes-v1/assets-3d/lot5/essais'));
const PORT = +opt('--port', '5196');
const variants = JSON.parse(opt('--variants', '[{"tag":"base"}]'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const context = await browser.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
const page = await context.newPage();
await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&q=high`, { waitUntil: 'load', timeout: 120000 });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
let hooked = false;
for (const v of variants) {
  const dir = join(OUT, v.tag, '1600x900'); mkdirSync(dir, { recursive: true });
  await page.evaluate(async (v) => {
    const t = await import('/src/art/tokens.js');
    const d = t.maps.pool.decor;
    if (v.sat != null) d.saturation = v.sat;
    if (v.teinte) d.teinte = v.teinte;
    if (v.sortie != null) d.saturationSortie = v.sortie;
    if (v.expo != null) window.ctx.three.renderer.toneMappingExposure = v.expo;
    window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: false, split: false, map: 'pool' });
  }, v);
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
  await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
  await sleep(1500);
  await page.evaluate(() => {
    const three = window.ctx.three; three.setViewMode('solo', 0);
    if (!window.__hooked) { window.__hooked = true; window.__cam = null; three.onBeforeView((view) => { const c = window.__cam; if (!c) return; view.camera.position.set(...c.pos); view.camera.up.set(c.zen ? 0 : 0, c.zen ? 0 : 1, c.zen ? -1 : 0); view.camera.lookAt(...c.tgt); view.camera.updateMatrixWorld(true); }); }
    three.uiRoot.style.visibility = 'hidden';
    const cv = three.canvas;
    for (const el of document.body.children) if (!el.contains(cv)) el.style.display = 'none';
    for (let p = cv.parentElement; p && p !== document.body; p = p.parentElement) for (const el of p.children) if (!el.contains(cv) && el !== cv) el.style.display = 'none';
    const s = window.ctx.state; s.players[0].pos = [-9, -0.6, 0]; s.players[1].pos = [-5.5, -0.6, 0.0]; s.players[0].yaw = 0; s.players[1].yaw = 0;
  });
  await sleep(1200);
  const shoot = async (name, pos, tgt, zen) => {
    await page.evaluate(([p, t, z]) => { window.__cam = { pos: p, tgt: t, zen: z }; }, [pos, tgt, zen]);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
    await sleep(250);
    writeFileSync(join(dir, `${name}.png`), await page.screenshot({ type: 'png', timeout: 25000 }));
  };
  await shoot('perso_knight_dos', [-9 - 2.6, 0.9, -2.2], [-9, 0.45, 0], false);
  await shoot('perso_knight_face', [-9 + 2.6, 0.9, 2.2], [-9, 0.45, 0], false);
  await page.evaluate(() => { const s = window.ctx.state; s.players[0].pos = [-30, 5, 30]; s.players[1].pos = [-32, 5, 30]; });
  await sleep(500);
  await shoot('sol_zenith', [-7.25, 5, 0.001], [-7.25, -0.6, 0], true);
  console.log('variante', v.tag, 'ok');
}
await browser.close();
