// [lot 2] vues supplementaires (angles de margelle, plage, emplacement de la flaque) : meme moteur et memes reglages que audit-piscine-moteur.mjs.
// Usage : node tools/arenes/audit-piscine-lot2.mjs [--out dossier] [--port 5231] [--sizes 832x384,1600x900] [--only vue1,vue2]
// (en-tete d origine) Audit piscine (assets 3D) : une capture du VRAI moteur (?map=pool, Chromium/Playwright) par maillage unique du .glb, caméra libre posée devant l'objet,
// à 832x384 (téléphone en paysage) et 1600x900. Les combattants et les effets sont masqués, l'interface aussi : seul le décor tel que le moteur le montre.
// Usage : node tools/arenes/audit-piscine-moteur.mjs [--only nom1,nom2] [--out dossier] [--port 5199] [--sizes 832x384,1600x900] [--q high]
// Entrée : reports/arenes-v1/assets-3d/inventaire.json. Sortie : <out>/<WxH>/NNN_<nom>.jpg + vues d'ensemble. Aucun appel réseau, aucun LLM.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const OUT = join(ROOT, opt('--out', 'reports/arenes-v1/assets-3d/rendus-moteur'));
const PORT = +opt('--port', '5199');
const ONLY = new Set((opt('--only', '') || '').split(',').filter(Boolean));
const SIZES = (opt('--sizes', '832x384,1600x900')).split(',').map((s) => s.split('x').map(Number));
const Q = opt('--q', 'high');
const SKIP = args.includes('--skip-existing');

const up = async () => { try { return (await fetch(`http://localhost:${PORT}/`)).ok; } catch { return false; } };
let server = null;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort'], { cwd: ROOT, stdio: 'ignore' });
  for (let i = 0; i < 80 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const log = [];
const resume = [];

for (const [w, h] of SIZES) {
  const tel = w < 900;
  const dirOut = join(OUT, `${w}x${h}`); mkdirSync(dirOut, { recursive: true });
  let context = null, page = null, nShots = 0;
  // (Ré)ouvre le jeu : en 1600x900 le contexte WebGL finit par se perdre après ~5 prises (page blanche) : on rouvre régulièrement et on vérifie chaque image.
  const ouvrir = async () => {
    if (context) await context.close().catch(() => {});
    context = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: tel, hasTouch: tel });
    page = await context.newPage();
    page.on('console', (m) => { if (m.type() === 'error') log.push(`${m.type()}: ${m.text().slice(0, 200)}`); });
    page.on('pageerror', (e) => log.push(`pageerror: ${String(e).slice(0, 200)}`));
    await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&q=${Q}`, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
    await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', map: 'pool' }); });
    await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
    await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
    await sleep(2500);
    await page.evaluate(() => {
      const three = window.ctx.three;
      window.__cam = null;
      three.onBeforeView((view) => {
        const c = window.__cam; if (!c) return;
        view.camera.position.set(...c.pos); view.camera.up.set(0, 1, 0); view.camera.lookAt(...c.tgt); view.camera.updateMatrixWorld(true);
      });
      three.uiRoot.style.visibility = 'hidden';
      // bulles de l'animateur et tout calque HTML hors du canvas
      const cv = three.canvas;
      for (const el of document.body.children) if (!el.contains(cv)) el.style.display = 'none';
      for (let p = cv.parentElement; p && p !== document.body; p = p.parentElement) for (const el of p.children) if (!el.contains(cv) && el !== cv) el.style.display = 'none';
      for (const ch of three.scene.children) if (/^(fighter-|latk-)/.test(ch.name)) ch.visible = false;
      window.ctx.state.players[0].pos = [-9, -0.6, 0]; window.ctx.state.players[1].pos = [9, -1.2, 0];
    });
    nShots = 0;
  };
  const shoot = async (name, pos, tgt) => {
    for (let essai = 0; essai < 4; essai++) {
      try {
        if (!page || nShots >= 4) await ouvrir();
        await page.evaluate(([p, t]) => { window.__cam = { pos: p, tgt: t }; }, [pos, tgt]);
        await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
        await sleep(150);
        const buf = await page.screenshot({ type: 'jpeg', quality: 92, timeout: 25000 });
        nShots++;
        if (buf.length < 40000) { log.push(`image vide ${name} (${buf.length} o), essai ${essai + 1}`); nShots = 99; continue; }   // page blanche : on rouvre
        writeFileSync(join(dirOut, `${name}.jpg`), buf); return;
      } catch (e) { log.push(`capture ${name} essai ${essai + 1}: ${String(e).slice(0, 80)}`); nShots = 99; await sleep(1000); }
    }
    log.push(`ECHEC ${name}`);
  };
  await ouvrir();
  const SHOTS = {
    coin_nw_dedans: [[-8.5, 2.2, 3.2], [-12.6, 0.0, 7.6]],
    coin_nw_dehors: [[-15.4, 1.6, 10.3], [-12.6, 0.0, 7.6]],
    margelle_longueur: [[-2, 0.9, 4.2], [3, 0.0, 7.5]],
    plage_haut: [[0, 6.0, 7.2], [0, 0, 9.5]],
    plage_rasant: [[-16, 1.8, 9.4], [-4, 0, 9.2]],
    flaque_zone: [[3.0, 1.0, 1.4], [7.16, -1.19, 4.81]],
  };
  for (const [nm, [pos, tgt]] of Object.entries(SHOTS)) if (!ONLY.size || ONLY.has(nm)) await shoot(nm, pos, tgt);
  await context.close();
}
writeFileSync(join(OUT, 'console.json'), JSON.stringify(log.slice(0, 30), null, 1));
console.log('vues lot 2 faites ; erreurs console :', log.length);
await browser.close();
server?.kill();
