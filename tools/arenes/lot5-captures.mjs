// Lot 5 (piscine, #13) : captures moteur des combattants (arsenal par defaut) et d'un carre de sol nu, 1600x900 et 832x384.
// Usage : node tools/arenes/lot5-captures.mjs --out reports/arenes-v1/assets-3d/lot5/apres [--port 5196]
// Le sol : camera au zenith a 5 m, combattants hors champ ; la mesure de couleur se fait avec tools/arenes/lot5-mesures.py.
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const OUT = resolve(ROOT, opt('--out', 'reports/arenes-v1/assets-3d/lot5/apres'));
const PORT = +opt('--port', '5196');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const log = [];
for (const [w, h] of [[1600, 900], [832, 384]]) {
  const tel = w < 900;
  const context = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: tel, hasTouch: tel });
  const page = await context.newPage();
  page.on('console', (m) => { if (m.type() === 'error') log.push(m.text().slice(0, 200)); });
  page.on('pageerror', (e) => log.push(String(e).slice(0, 200)));
  await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&q=high`, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
  const dir = join(OUT, `${w}x${h}`); mkdirSync(dir, { recursive: true });
  const shoot = async (name, pos, tgt) => {
    await page.evaluate(([p, t]) => { window.__cam = { pos: p, tgt: t }; }, [pos, tgt]);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
    await sleep(250);
    const buf = await page.screenshot({ type: 'png', timeout: 25000 });
    if (buf.length < 40000) log.push(`image vide ${name}`);
    writeFileSync(join(dir, `${name}.png`), buf);
  };
  await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: false, split: false, map: 'pool' }); });
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
  await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
  await sleep(2000);
  await page.evaluate(() => {
    const three = window.ctx.three;
    three.setViewMode('solo', 0);
    window.__cam = null;
    three.onBeforeView((view) => { const c = window.__cam; if (!c) return; view.camera.position.set(...c.pos); view.camera.up.set(c.up ?? 0, c.up ? 0 : 1, 0); if (c.up) view.camera.up.set(0, 0, -1); view.camera.lookAt(...c.tgt); view.camera.updateMatrixWorld(true); });
    three.uiRoot.style.visibility = 'hidden';
    const cv = three.canvas;
    for (const el of document.body.children) if (!el.contains(cv)) el.style.display = 'none';
    for (let p = cv.parentElement; p && p !== document.body; p = p.parentElement) for (const el of p.children) if (!el.contains(cv) && el !== cv) el.style.display = 'none';
    const s = window.ctx.state; s.players[0].pos = [-9, -0.6, 0]; s.players[1].pos = [-5.5, -0.6, 0.0]; s.players[0].yaw = 0; s.players[1].yaw = 0;
  });
  await sleep(1500);
  await shoot('perso_knight_face', [-9 + 2.6, 0.9, 2.2], [-9, 0.45, 0]);
  await shoot('perso_knight_dos', [-9 - 2.6, 0.9, -2.2], [-9, 0.45, 0]);
  await shoot('perso_rogue_face', [-5.5 + 2.6, 0.9, 2.2], [-5.5, 0.45, 0]);
  await shoot('perso_rogue_dos', [-5.5 - 2.6, 0.9, -2.2], [-5.5, 0.45, 0]);
  await shoot('persos_duo_combat', [-7.25, 1.6, 4.2], [-7.25, 0.5, 0]);
  // sol nu : combattants envoyes loin, camera au zenith a 5 m sur le bassin (x -7, z 0)
  await page.evaluate(() => { const s = window.ctx.state; s.players[0].pos = [-30, 5, 30]; s.players[1].pos = [-32, 5, 30]; });
  await sleep(600);
  await shoot('sol_zenith', [-7.25, 5, 0.001], [-7.25, -0.6, 0]);
  await context.close();
}
console.log('fait ; erreurs console', log.length, log.slice(0, 5));
await browser.close();
