// Audit piscine : captures du vrai moteur (?map=pool) des combattants (Knight = P1, Rogue = P2, modèles par défaut) et des armes 3D du catalogue en main,
// caméra libre rapprochée, 832x384 et 1600x900. Le contour d'encre des personnages est celui que le moteur génère (coques `__encre`).
// Usage : node tools/arenes/audit-piscine-persos-moteur.mjs [--out dossier] [--port 5199]
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const OUT = join(ROOT, opt('--out', 'reports/arenes-v1/assets-3d/rendus-moteur'));
const PORT = +opt('--port', '5199');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const log = [];

for (const [w, h] of [[832, 384], [1600, 900]]) {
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
    await sleep(200);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92, timeout: 25000 });
    if (buf.length < 40000) log.push(`image vide ${name}`);          // page blanche (contexte WebGL perdu) : à refaire
    writeFileSync(join(dir, `${name}.jpg`), buf);
  };
  // 3 passes : combattants nus, puis armes 1-3, 4-6, 7-8 en main de P1
  const passes = [['persos', [0, 1, 2]], ['armesA', [0, 1, 2]], ['armesB', [3, 4, 5]], ['armesC', [6, 7, 7]]];
  let hooked = false;
  for (const [tag, idx] of passes) {
    await page.evaluate(async ([tag, idx]) => {
      const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
      const opts = { vsAI: false, split: false, map: 'pool' };
      if (tag !== 'persos') opts.weapons = [idx.map((i) => ARMES[i]), idx.map((i) => ARMES[i])];
      window.gameHooks.setSeed(7); window.gameHooks.startMatch(opts);
    }, [tag, idx]);
    await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
    await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
    await sleep(2000);
    await page.evaluate(() => {
      const three = window.ctx.three;
      three.setViewMode('solo', 0);
      if (!window.__hooked) { window.__hooked = true; window.__cam = null; three.onBeforeView((view) => { const c = window.__cam; if (!c) return; view.camera.position.set(...c.pos); view.camera.up.set(0, 1, 0); view.camera.lookAt(...c.tgt); view.camera.updateMatrixWorld(true); }); }
      three.uiRoot.style.visibility = 'hidden';
      const cv = three.canvas;
      for (const el of document.body.children) if (!el.contains(cv)) el.style.display = 'none';
      for (let p = cv.parentElement; p && p !== document.body; p = p.parentElement) for (const el of p.children) if (!el.contains(cv) && el !== cv) el.style.display = 'none';
      const s = window.ctx.state; s.players[0].pos = [-9, -0.6, 0]; s.players[1].pos = [-5.5, -0.6, 0.0]; s.players[0].yaw = 0; s.players[1].yaw = 0;
    });
    await sleep(1500);
    if (tag === 'persos') {
      // Knight (P1) de face puis de dos ; Rogue (P2) de face puis de dos
      await shoot('perso_knight_face', [-9 + 2.6, 0.9, 2.2], [-9, 0.45, 0]);
      await shoot('perso_knight_dos', [-9 - 2.6, 0.9, -2.2], [-9, 0.45, 0]);
      await shoot('perso_rogue_face', [-5.5 + 2.6, 0.9, 2.2], [-5.5, 0.45, 0]);
      await shoot('perso_rogue_dos', [-5.5 - 2.6, 0.9, -2.2], [-5.5, 0.45, 0]);
      await shoot('persos_duo_combat', [-7.25, 1.6, 4.2], [-7.25, 0.5, 0]);
    } else {
      for (let k = 0; k < 3; k++) {
        const wid = await page.evaluate(([k]) => { window.gameHooks.input(0, `weapon${k + 1}`, true); window.gameHooks.input(0, `weapon${k + 1}`, false); return window.ctx.state.players[0].weapons[k]?.model3d ?? null; }, [k]);
        await sleep(900);
        const nm = (wid || `slot${k}`).split('/').pop().replace('.glb', '');
        if (tag === 'armesC' && k === 2) continue;
        await shoot(`arme_main_${nm}`, [-9 + 1.5, 0.8, 1.2], [-9, 0.4, 0]);
      }
    }
  }
  await context.close();
}
console.log('fait ; erreurs console', log.length, log.slice(0, 5));
await browser.close();
