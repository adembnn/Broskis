// Vérifie un boss dans le VRAI moteur : le GLB est chargé comme combattant 2 (modèle 'custom' + glbUrl),
// l'IA le fait courir, tirer, encaisser ; captures de la caméra rapprochée.
// Usage : node tools/bosses/engine-check.mjs <nom> [--scale 1.4]   (ex. gary → /assets/bosses/gary.glb)
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';

const nom = process.argv[2] ?? 'gary';
const OUT = `reports/bosses/moteur/${nom}`;
mkdirSync(OUT, { recursive: true });
// Port propre à chaque agent/worktree (sinon un serveur d'un autre worktree répond à la place) : --port 5331
const pi = process.argv.indexOf('--port');
const PORT = pi > 0 ? process.argv[pi + 1] : '5321';
const url = `http://localhost:${PORT}`;
// --dist : distance caméra-boss (4.2 par défaut, pour un boss à l'échelle du héros ; ~9 pour un boss x2,2) ; --h : hauteur de visée
const di = process.argv.indexOf('--dist');
const DIST = di > 0 ? Number(process.argv[di + 1]) : 4.2;
const hi = process.argv.indexOf('--h');
const HH = hi > 0 ? Number(process.argv[hi + 1]) : 1.1;
const up = async () => { try { return (await fetch(url)).ok; } catch { return false; } };
let server;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', PORT, '--strictPort'], { stdio: 'ignore' });
  for (let i = 0; i < 60 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
// Téléphone en paysage (HUD tactile, pas le HUD PC) : même contexte que reports/maquettes-bots/outil/rendre.mjs
const UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36';
const context = await browser.newContext({ viewport: { width: 915, height: 412 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: UA });
const page = await context.newPage();
const errs = [];
page.on('console', (m) => m.type() === 'error' && errs.push(m.text()));
page.on('pageerror', (e) => errs.push('pageerror: ' + e.message));
await page.goto(url, { waitUntil: 'load', timeout: 60000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 60000 });
await page.evaluate(async (nom) => {
  const { PERSOS } = await import('/src/gameplay/catalogue/persos.ts');
  const boss = { id: 'boss-' + nom, name: nom, model: 'custom', glbUrl: `/assets/bosses/${nom}.glb`, hpMax: 300, power: 8, agility: 3, trait: 'heavy', catchphrase: '' };
  window.gameHooks.startMatch({ fighters: [PERSOS[0], boss], vsAI: true, difficulty: 'medium', seed: 11 });
}, nom);
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 60000 });
await page.evaluate(({ DIST, HH }) => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.addSystem('bossCam', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0] - me[0], dz = foe[2] - me[2], l = Math.hypot(dx, dz) || 1;
    T.cameras[0].position.set(foe[0] - dx / l * DIST - dz / l * DIST * 0.31, foe[1] + HH * 1.36, foe[2] - dz / l * DIST + dx / l * DIST * 0.31);
    T.cameras[0].lookAt(foe[0], foe[1] + HH, foe[2]);
  }, 900);
}, { DIST, HH });
for (let i = 0; i < 6; i++) {
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${OUT}/frame-${i}.png` });
}
// mesures du boss dans la scène réelle : meshes visibles (≈ appels de dessin), triangles, textures (mémoire GPU estimée)
const mesure = await page.evaluate(() => {
  const scene = window.ctx.three.scene;
  let boss = null;
  scene.traverse((o) => { if (o.name && o.name.startsWith('fighter-boss-')) boss = o; });
  if (!boss) return null;
  let meshes = 0, tris = 0, shells = 0; const tex = new Set(); const mats = new Set();
  boss.traverse((o) => {
    if (!o.isMesh || !o.visible) return;
    meshes++;
    if (o.userData?.isOutline) shells++;
    const idx = o.geometry.index; tris += (idx ? idx.count : o.geometry.attributes.position.count) / 3;
    const m = o.material; if (m) { mats.add(m.uuid); if (m.map) tex.add(m.map); }
  });
  let vram = 0; for (const t of tex) { const im = t.image; if (im?.width) vram += im.width * im.height * 4 * 1.33; }
  const info = window.ctx.three.renderer?.info?.render;
  return { meshesVisibles: meshes, dontCoques: shells, triangles: Math.round(tris), materiaux: mats.size, textures: tex.size, vramMo: +(vram / 1048576).toFixed(1), sceneAppels: info?.calls, sceneTriangles: info?.triangles };
});
console.log('mesures boss :', JSON.stringify(mesure));
console.log('erreurs console :', errs.length ? errs.slice(0, 5) : 'aucune');
await browser.close();
server?.kill();
