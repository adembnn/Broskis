// Piscine #13, integration moteur : charge `?map=pool` dans un vrai Chromium (Playwright), verifie le chargement,
// les collisions (sol, marches, saut simple / double saut, pente, murs du grillage, accessoires) et prend des captures.
// Usage : node tools/arenes/pool-engine.mjs [shots|collisions|tout] [--out reports/arenes-v1/integration] [--port 5191]
// Lance son propre `vite` (dev) et l'arrete a la fin (seulement le PID lance ici). Aucun appel reseau, aucun LLM.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const args = process.argv.slice(2);
const MODE = args.find((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--'))) ?? 'tout';
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const OUT = join(ROOT, opt('--out', 'reports/arenes-v1/integration'));
const PORT = +opt('--port', '5191');
const URL = `http://localhost:${PORT}/?map=pool&demo=1&q=high`;
mkdirSync(OUT, { recursive: true });

const up = async () => { try { return (await fetch(`http://localhost:${PORT}/`)).ok; } catch { return false; } };
let server = null;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort'], { cwd: ROOT, stdio: 'ignore' });
  for (let i = 0; i < 80 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const log = [];
const resultats = {};

async function ouvrir(width, height, dsf = 1) {
  // 832 x 384 = le telephone (Galaxy A55, paysage, tactile) : on emule le tactile pour avoir l'interface mobile ; 1600 x 900 = bureau.
  const tel = width < 900;
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: dsf, isMobile: tel, hasTouch: tel });
  const page = await context.newPage();
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') log.push(`${m.type()}: ${m.text().slice(0, 300)}`); });
  page.on('pageerror', (e) => log.push(`pageerror: ${String(e).slice(0, 300)}`));
  page.on('response', (r) => { if (r.status() >= 400) log.push(`http ${r.status()} ${r.url()}`); });
  await page.goto(URL, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
  return { context, page };
}

async function demarrer(page, extra = {}) {
  await page.evaluate((e) => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', map: 'pool', ...e }); }, extra);
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
  await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
  await sleep(1500);
}

// Place les deux combattants (repere jeu : x est, y haut, z sud) ; le corps Rapier suit state.pos au pas suivant.
async function placer(page, p0, p1) {
  await page.evaluate(([a, b]) => { const s = window.ctx.state; s.players[0].pos = a; s.players[1].pos = b; }, [p0, p1]);
  await sleep(1800);
}

if (MODE === 'shots' || MODE === 'tout') {
  for (const [w, h, tag] of [[832, 384, '832x384'], [1600, 900, '1600']]) {
    const { context, page } = await ouvrir(w, h);
    await demarrer(page);
    // memes angles que les rendus Blender (reports/arenes-v1/piscine/) ; le jeu a une camera d'epaule, pas la camera libre de Blender
    for (const [nom, p0, p1] of [['combat1', [-8.5, -0.6, 2.6], [8.0, -1.2, -2.0]], ['combat3', [-3, -0.9, -4.5], [3.5, -1.2, -6.0]], ['combat2', [5, -1.2, 0.5], [9.5, -1.2, 2.5]]]) {
      await placer(page, p0, p1);
      await page.screenshot({ path: join(OUT, `moteur_${nom}_${tag}.png`) });                                   // avec l'interface du jeu
      await page.evaluate(() => { window.ctx.three.uiRoot.style.visibility = 'hidden'; });
      await page.screenshot({ path: join(OUT, `moteur_${nom}_${tag}_sans-hud.png`) });                          // decor seul, comparable a Blender
      await page.evaluate(() => { window.ctx.three.uiRoot.style.visibility = 'visible'; });
    }
    resultats[`info_${tag}`] = await page.evaluate(() => window.__mapInfo?.());
    await context.close();
  }
}

if (MODE === 'collisions' || MODE === 'tout') {
  const { context, page } = await ouvrir(832, 384);
  await demarrer(page);
  resultats.collisions = await page.evaluate(() => {
    const { world, RAPIER } = window.ctx.physics;
    const ray = (x, z, y0 = 4) => {
      const hit = world.castRay(new RAPIER.Ray({ x, y: y0, z }, { x: 0, y: -1, z: 0 }), 20, true, undefined, undefined, undefined, undefined,
        (c) => !c.isSensor() && c.parent()?.userData?.kind !== 'player');
      return hit ? +(y0 - hit.timeOfImpact).toFixed(3) : null;
    };
    // Hauteur du sol sous des points de la plage, du bassin, de la pente et des marches (cotes R-H).
    const pts = {
      plage_ouest: [-15, 0], plage_est: [15, 0], plage_nord: [0, 9.5], plage_sud: [0, -9.5],
      marche_1: [-12.2, 0], marche_2: [-11.7, 0], petit_bain: [-9, 0], pente_debut: [-4.9, 1], pente_milieu: [-1, 1], pente_fin: [2.9, 1], grand_bain: [9, 0],
      bord_nord_bassin_dehors: [0, 7.6], bord_nord_bassin_dedans: [0, 7.4],
    };
    const sol = Object.fromEntries(Object.entries(pts).map(([k, [x, z]]) => [k, ray(x, z)]));
    return { sol };
  });
  await context.close();
}

writeFileSync(join(OUT, 'pool-engine.json'), JSON.stringify({ resultats, console: log.slice(0, 40) }, null, 2));
console.log(JSON.stringify({ resultats, console: log.slice(0, 40) }, null, 2));
await browser.close();
server?.kill();
