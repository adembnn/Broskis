// Gymnase #13 lot K, integration moteur : charge `?map=gym` dans un vrai Chromium (Playwright), prouve le demarrage d'un match
// (startMatch({ split: true }) -> phase 'fight'), releve la console, les compteurs de rendu et prend les captures du moteur.
// Usage : node tools/arenes/gym-engine.mjs [proof|shots|tout] [--out reports/arenes-v1/assets-3d/lotK] [--port 5192]
// Lance son propre `vite` (dev) et l'arrete a la fin (seulement le PID lance ici). Aucun appel reseau, aucun LLM.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const args = process.argv.slice(2);
const MODE = args.find((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--'))) ?? 'tout';
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const OUT = join(ROOT, opt('--out', 'reports/arenes-v1/assets-3d/lotK'));
const PORT = +opt('--port', '5192');
const URL = `http://localhost:${PORT}/?map=gym&demo=1&q=${opt('--q', 'high')}`;
mkdirSync(OUT, { recursive: true });

const up = async () => { try { return (await fetch(`http://localhost:${PORT}/`)).ok; } catch { return false; } };
let server = null;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort'], { cwd: ROOT, stdio: 'ignore' });
  for (let i = 0; i < 120 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const log = [];
const res = {};

async function ouvrir(width, height) {
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') log.push(`${m.type()}: ${m.text().slice(0, 300)}`); });
  page.on('pageerror', (e) => log.push(`pageerror: ${String(e).slice(0, 300)}`));
  page.on('response', (r) => { if (r.status() >= 400) log.push(`http ${r.status()} ${r.url()}`); });
  await page.goto(URL, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
  return { context, page };
}
async function demarrer(page, opts) {
  await page.evaluate((o) => { window.gameHooks.setSeed(7); window.gameHooks.startMatch(o); }, opts);
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
  await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
  await sleep(1500);
}
async function placer(page, p0, p1) {
  await page.evaluate(([a, b]) => { const s = window.ctx.state; s.players[0].pos = a; s.players[1].pos = b; }, [p0, p1]);
  await sleep(4200);
}

if (MODE === 'proof' || MODE === 'tout') {
  const { context, page } = await ouvrir(1600, 900);
  await demarrer(page, { split: true });
  res.proof = await page.evaluate(() => {
    const r = window.ctx.three.renderer;
    // appels de dessin de l'ARENE seule (passe principale) : un par maillage ou BatchedMesh visible sous map-gym ; triangles = ce que contient chaque objet
    const g = window.ctx.three.scene.getObjectByName('map-gym'); let arena = 0, tri = 0; const noms = [];
    g.traverse((o) => { if ((o.isMesh || o.isBatchedMesh) && o.visible) { arena++; noms.push(o.name); if (!o.isBatchedMesh) tri += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3; } });
    return { phase: window.ctx.state.phase, mapId: window.ctx.state.mapId, mapInfo: window.__mapInfo?.(), url: location.search, arenaDraws: arena, arenaMeshes: noms, calls: r.info.render.calls, triangles: r.info.render.triangles, programs: r.info.programs?.length };
  });
  await sleep(1500);
  res.proof.apres = await page.evaluate(() => { const r = window.ctx.three.renderer; return { phase: window.ctx.state.phase, calls: r.info.render.calls, triangles: r.info.render.triangles }; });
  await page.screenshot({ path: join(OUT, 'preuve-split-1600.png') });
  await context.close();
}

if (MODE === 'casse' || MODE === 'tout') {
  // Casse testee par script : on tape chaque break_* (meme chemin qu'un coup : triggerProp), on compte les morceaux, la disparition du halo, les corps qui tombent et se posent.
  const { context, page } = await ouvrir(1600, 900);
  await demarrer(page, { split: true });
  const noms = ['chairrow0', 'chairrow1', 'chairrow2', 'crates', 'gradins_box', 'judges_table', 'merch', 'nigel_booth', 'soda'];
  const avant = await page.evaluate(() => ({ props: window.__mapProps().length, batches: window.__mapBatches() }));
  const rapport = {};
  for (const n of noms) {
    const id = `gym:break_${n}`;
    const pre = await page.evaluate((i) => window.__mapPiece(i), id);
    const nAvant = await page.evaluate(() => window.__mapProps().length);
    await page.evaluate((i) => window.__gymHit(i), id);
    await sleep(300);
    const post = await page.evaluate((i) => window.__mapPiece(i), id);
    const morceaux = await page.evaluate((i) => window.__mapProps().filter((p) => p.id.startsWith(i + '_p')), id);
    await sleep(3500);
    const repos = await page.evaluate((i) => window.__mapProps().filter((p) => p.id.startsWith(i + '_p')), id);
    const racine = await page.evaluate((i) => window.__mapProps().find((p) => p.id === i), id);
    rapport[n] = { pieceAvant: pre, pieceApres: post, morceaux: morceaux.length, y_apres_3_8s: repos.map((p) => +p.y.toFixed(2)), sous_le_sol: repos.filter((p) => p.y < -0.1).length, racineSupprimee: racine === undefined };
  }
  const apres = await page.evaluate(() => ({ props: window.__mapProps().length, batches: window.__mapBatches() }));
  // un 2e coup sur un objet deja casse ne doit rien changer
  const avant2 = await page.evaluate(() => window.__mapProps().length);
  await page.evaluate(() => window.__gymHit('gym:break_crates'));
  await sleep(300);
  const apres2 = await page.evaluate(() => window.__mapProps().length);
  res.casse = { avant, apres, rapport, deuxiemeCoup: { avant: avant2, apres: apres2 } };
  await page.evaluate(() => { window.ctx.three.uiRoot.style.visibility = 'hidden'; });
  await page.evaluate(() => { const s = window.ctx.state; s.players[0].pos = [8.5, 0, 4.5]; s.players[1].pos = [14, 0, 9]; });
  await sleep(4200);
  await page.screenshot({ path: join(OUT, 'moteur-09-casse.png') });
  await context.close();
}

if (MODE === 'shots' || MODE === 'tout') {
  const { context, page } = await ouvrir(1600, 900);
  await demarrer(page, { vsAI: true, difficulty: 'easy' });
  const RY = 1.13, SY = 1.2;
  const vues = [
    ['01-ring', [0, RY, -3.5], [0, RY, 3.5]],
    ['02-gradins', [-12, 0, -3], [-12, 0, -9]],
    ['03-scene', [-4, 0, 8.5], [3, SY, 13.2]],
    ['04-cote-ouest', [-11, 0, 0.5], [-15.5, 0, 2.5]],
    ['05-cote-est', [13, 0, 2.5], [16, 0, -2]],
    ['06-perso-devant-gradins', [-3, 0, -9.2], [4, 0, -9.4]],
    ['07-cordes', [-9.8, 0, 0], [-5.5, RY, 0]],
    ['08-coin-ring', [5.5, RY, 5.5], [-3, RY, -4]],
  ];
  for (const [nom, p0, p1] of vues) {
    await placer(page, p0, p1);
    await page.evaluate(() => { window.ctx.three.uiRoot.style.visibility = 'hidden'; });
    await page.screenshot({ path: join(OUT, `moteur-${nom}.png`) });
    await page.evaluate(() => { window.ctx.three.uiRoot.style.visibility = 'visible'; });
  }
  await context.close();
}

writeFileSync(join(OUT, 'gym-engine.json'), JSON.stringify({ res, console: log.slice(0, 40) }, null, 2));
console.log(JSON.stringify({ res, console: log.slice(0, 40) }, null, 2));
await browser.close();
server?.kill();
