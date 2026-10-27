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
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.addSystem('bossCam', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0] - me[0], dz = foe[2] - me[2], l = Math.hypot(dx, dz) || 1;
    T.cameras[0].position.set(foe[0] - dx / l * 4.2 - dz / l * 1.3, foe[1] + 1.5, foe[2] - dz / l * 4.2 + dx / l * 1.3);
    T.cameras[0].lookAt(foe[0], foe[1] + 1.1, foe[2]);
  }, 900);
});
for (let i = 0; i < 6; i++) {
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${OUT}/frame-${i}.png` });
}
console.log('erreurs console :', errs.length ? errs.slice(0, 5) : 'aucune');
await browser.close();
server?.kill();
