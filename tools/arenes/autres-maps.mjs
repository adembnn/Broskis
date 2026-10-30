// Fond 360 de la piscine (#13), critère « les autres maps sont inchangées » : captures de l'archipel, du galion et de la cuisine au MÊME cadrage,
// pour comparer deux versions du code (avant / après la modification de src/scene/maps/sky.ts).
// Usage : node tools/arenes/autres-maps.mjs --out <dossier> [--port 5193] [--url http://localhost:5193]
//   Lance `vite` (dev) dans le dossier courant si rien n'écoute sur le port ; l'arrête à la fin. À lancer depuis la racine de chaque version à comparer.
// Pour chaque map : <map>_complet.png (le jeu sans interface, monde gelé) et <map>_panorama.png (seul le panorama est visible : image identique octet pour octet
// si sky.ts n'a pas changé de comportement, le panorama étant statique). 832x384 tactile, densité 1.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const OUT = opt('--out', null); if (!OUT) { console.error('--out requis'); process.exit(2); }
const PORT = +opt('--port', '5193');
const BASE = opt('--url', `http://localhost:${PORT}`);
mkdirSync(OUT, { recursive: true });
const up = async () => { try { return (await fetch(`${BASE}/`)).ok; } catch { return false; } };
let server = null;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort'], { cwd: process.cwd(), stdio: 'ignore' });
  for (let i = 0; i < 80 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const erreurs = [];
for (const map of ['archipel', 'galion', 'cuisine']) {
  const context = await browser.newContext({ viewport: { width: 832, height: 384 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const page = await context.newPage();
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') erreurs.push(`${map}: ${m.type()}: ${m.text().slice(0, 200)}`); });
  page.on('pageerror', (e) => erreurs.push(`${map}: pageerror ${e}`));
  await page.goto(`${BASE}/?map=${map}&demo=1&q=high`, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
  await page.evaluate((m) => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', map: m }); }, map);
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
  await page.waitForFunction(() => !!window.ctx.three.scene.getObjectByName('lsky-panorama'), null, { timeout: 60000 });
  await sleep(2500);
  // Caméra posée à la main (la caméra de jeu suit les joueurs : d'une exécution à l'autre elle ne serait pas au même endroit) : (0 ; 3,6 ; 0) regardant vers (30 ; 6 ; 12).
  await page.evaluate(() => {
    window.ctx.three.uiRoot.style.visibility = 'hidden'; window.ctx.loop.timeScale = 0;
    const r0 = window.ctx.three.render;
    window.ctx.three.render = () => { for (const v of window.ctx.three.views()) { v.camera.position.set(0, 3.6, 0); v.camera.up.set(0, 1, 0); v.camera.lookAt(30, 6, 12); v.camera.updateMatrixWorld(true); } r0(); };
  });
  await sleep(600);
  await page.screenshot({ path: join(OUT, `${map}_complet.png`) });
  // panorama seul : tout le reste de la scène est caché (le panorama est un MeshBasicMaterial statique)
  await page.evaluate(() => {
    const sc = window.ctx.three.scene, pano = sc.getObjectByName('lsky-panorama');
    window.__caches = [];
    for (const o of sc.children) if (o !== pano && o.visible) { o.visible = false; window.__caches.push(o); }
  });
  await sleep(400);
  await page.screenshot({ path: join(OUT, `${map}_panorama.png`) });
  await context.close();
}
await browser.close();
server?.kill();
console.log(JSON.stringify({ out: OUT, erreurs: erreurs.slice(0, 20) }, null, 1));
