// Boss vu par le joueur, dans le VRAI moteur, avec la caméra de combat normale (pas de gros plan) :
// téléphone en paysage 915×412, HUD tactile. Sert à juger la taille et la lisibilité d'un boss à l'échelle du jeu.
// Usage : node tools/bosses/phone-check.mjs <glb sans extension> [--port 5347]   (ex. bill-concept → /assets/bosses/bill-concept.glb)
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';

const nom = process.argv[2] ?? 'gary';
const OUT = `reports/bosses/moteur/${nom}`;
mkdirSync(OUT, { recursive: true });
const pi = process.argv.indexOf('--port');
const PORT = pi > 0 ? process.argv[pi + 1] : '5347';
const url = `http://localhost:${PORT}`;
const up = async () => { try { return (await fetch(url)).ok; } catch { return false; } };
let server;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', PORT, '--strictPort'], { stdio: 'ignore' });
  for (let i = 0; i < 60 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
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
// le héros marche vers le boss (visée verrouillée) : on voit le boss de près, comme en vrai combat
await page.evaluate(() => window.gameHooks.input(0, 'up', true));
for (let i = 0; i < 6; i++) {
  await page.waitForTimeout(i === 0 ? 1200 : 700);
  const d = await page.evaluate(() => { const p = window.gameState.players; return Math.hypot(p[0].pos[0] - p[1].pos[0], p[0].pos[2] - p[1].pos[2]); });
  if (d < 3.5) await page.evaluate(() => window.gameHooks.input(0, 'up', false));
  await page.screenshot({ path: `${OUT}/phone-${i}.png` });
  console.log(`phone-${i}: distance héros-boss ${d.toFixed(1)}`);
}
console.log('erreurs console :', errs.length ? errs.slice(0, 5) : 'aucune');
await browser.close();
server?.kill();
