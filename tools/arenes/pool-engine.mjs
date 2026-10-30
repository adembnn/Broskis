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
const URL = `http://localhost:${PORT}/?map=pool&demo=1&q=${opt('--q', 'high')}`;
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
    resultats[`info_${tag}`] = await page.evaluate(() => {
      const g = window.ctx.three.scene.getObjectByName('map-pool');
      let meshes = 0, tris = 0, encre = 0, piecesEncre = 0;
      g.traverse((o) => { if (o.isMesh) { meshes++; tris += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3; if (o.material.name === 'M_ink') encre++; } });
      for (const h of g.children) if (h.name.startsWith('piece-')) { let ink = false; h.traverse((o) => { if (o.isMesh && o.material.name === 'M_ink') ink = true; }); if (ink) piecesEncre++; }
      return { ...window.__mapInfo?.(), arene: { meshes, triangles: Math.round(tris), meshesEncre: encre, accessoiresAvecContourCuit: piecesEncre } };
    });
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
    // décor lointain : aucun collider (maisons, tours, gradins hors du grillage)
    const lointain = { maison_est: ray(46, 0, 30), tour: ray(95, 8, 40), gradins: ray(0, 13.5, 6), skyline_sud: ray(0, -40, 30) };
    return { sol, lointain };
  });
  // Marche réelle : le joueur 1 se déplace avec les vraies touches (physique, contrôleur de personnage). Adversaire immobile (P2 humain sans entrée).
  await page.evaluate(() => { window.gameHooks.startMatch({ split: true, vsAI: false, map: 'pool' }); });
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 });
  await sleep(800);
  const essai = (cfg) => page.evaluate(async (c) => {
    const st = window.ctx.state, h = window.gameHooks;
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    for (const a of ['up', 'down', 'left', 'right', 'jump']) h.input(0, a, false);
    st.players[0].pos = c.p0; st.players[1].pos = c.p1;
    await wait(2200);                                  // la caméra se cale sur l'axe vers l'adversaire
    const start = [...st.players[0].pos];
    h.input(0, c.dir, true);
    let pressed = 0, lastJump = -1e9, maxY = start[1]; const trace = [];
    const t0 = performance.now();
    while (performance.now() - t0 < c.ms) {
      const p = st.players[0].pos;
      maxY = Math.max(maxY, p[1]);
      if (c.trace && Math.abs((c.axis === 'z' ? p[2] : p[0]) - c.wall) < 1.6) trace.push([+(performance.now() - t0).toFixed(0), +(c.axis === 'z' ? p[2] : p[0]).toFixed(2), +p[1].toFixed(2)]);
      const near = c.axis === 'z' ? Math.abs(c.wall - p[2]) < 1.1 : Math.abs(c.wall - p[0]) < 1.1;
      if (near && pressed < c.jumps && performance.now() - lastJump > c.gap) { h.input(0, 'jump', true); await wait(60); h.input(0, 'jump', false); pressed++; lastJump = performance.now(); }
      await wait(16);
    }
    h.input(0, c.dir, false);
    await wait(300);
    return { depart: start.map((v) => +v.toFixed(2)), fin: st.players[0].pos.map((v) => +v.toFixed(2)), hauteurMax: +maxY.toFixed(2), sauts: pressed, trace: c.trace ? trace.filter((_, i) => i % 3 === 0) : undefined };
  }, cfg);
  const idle = (x, y, z) => [x, y, z];
  resultats.sorties = {
    petit_bain_saut_simple: await essai({ p0: idle(-9, -0.6, 5.5), p1: idle(-9, -0.6, -4), dir: 'down', axis: 'z', wall: 7.5, jumps: 1, gap: 400, ms: 4500 }),
    grand_bain_saut_simple: await essai({ p0: idle(9, -1.2, 5.5), p1: idle(9, -1.2, -4), dir: 'down', axis: 'z', wall: 7.5, jumps: 1, gap: 400, ms: 4500, trace: true }),
    grand_bain_double_saut: await essai({ p0: idle(9, -1.2, 5.5), p1: idle(9, -1.2, -4), dir: 'down', axis: 'z', wall: 7.5, jumps: 2, gap: 220, ms: 4500 }),
    marches_a_pied: await essai({ p0: idle(-9.5, -0.6, 0.5), p1: idle(6, -1.2, 0.5), dir: 'down', axis: 'x', wall: -12.5, jumps: 0, gap: 400, ms: 4500 }),
    grillage_est_double_saut: await essai({ p0: idle(14, 0, 0), p1: idle(-9, -0.6, 0), dir: 'down', axis: 'x', wall: 17.5, jumps: 3, gap: 220, ms: 4000 }),
    grillage_nord_double_saut: await essai({ p0: idle(-6, 0, 8.6), p1: idle(-6, 0, -4), dir: 'down', axis: 'z', wall: 11, jumps: 3, gap: 220, ms: 4000 }),
  };
  // Chariot K1 sur la pente : coup donné, il roule vers le grand bain (x croissant, y décroissant).
  await page.evaluate(() => { window.ctx.state.players[0].pos = [-11, -0.6, -7.2]; window.ctx.state.players[1].pos = [11, -1.2, 7.2]; });
  const suivi = [];
  const avant = await page.evaluate(() => window.__mapProps().find((p) => p.id === 'pool:phys_K1_cart'));
  await page.evaluate(() => window.__mapKick('pool:phys_K1_cart', 1.2, 0, 0));
  for (let i = 0; i < 8; i++) { await sleep(1000); suivi.push(await page.evaluate(() => { const p = window.__mapProps().find((q) => q.id === 'pool:phys_K1_cart'); return [p.x, p.y, p.z]; })); }
  resultats.chariot_K1 = { avant: [avant.x, avant.y, avant.z], chaque_seconde: suivi };
  await context.close();
}

writeFileSync(join(OUT, 'pool-engine.json'), JSON.stringify({ resultats, console: log.slice(0, 40) }, null, 2));
console.log(JSON.stringify({ resultats, console: log.slice(0, 40) }, null, 2));
await browser.close();
server?.kill();
