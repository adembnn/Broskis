// Captures #30 : l'arme tenue dans la main, par catégorie et par pose.
// Usage : node tools/capture-grip.mjs [--url http://localhost:5173]
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const url = opt('--url', 'http://localhost:5173');
const OUT = 'reports/weapon-grip';
mkdirSync(OUT, { recursive: true });

async function up(u) { try { return (await fetch(u)).ok; } catch { return false; } }
let server;
if (!(await up(url))) {
  console.log('Serveur absent : lancement de Vite…');
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', '5173', '--strictPort'], { stdio: 'ignore' });
  for (let i = 0; i < 40 && !(await up(url)); i++) await new Promise((r) => setTimeout(r, 500));
}

const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
const logs = [];
page.on('console', (m) => m.type() === 'error' && logs.push(m.text()));
page.on('pageerror', (e) => logs.push(`pageerror: ${e.message}`));

await page.goto(url, { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });

await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: true, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.waitForTimeout(1200);

const cats = ['shield-pan', 'blaster-stapler', 'grenade-duck'];
const close = async (shot) => page.evaluate((s) => window.gameHooks.animCamera(0, s), shot);
const wide = async () => page.evaluate(() => window.gameHooks.animCamera(0, 'threeQuarter'));

for (let i = 0; i < 3; i++) {
  const name = cats[i];
  await page.evaluate((idx) => window.gameHooks.pickWeapon(idx), i);
  await page.waitForTimeout(500);
  // Idle, caméra rapprochée (threeQuarter) puis vue de jeu normale.
  await close('threeQuarter'); await page.waitForTimeout(400);
  await page.screenshot({ path: `${OUT}/${name}-idle-close.png` });
  await wide(); await page.waitForTimeout(400);
  await page.screenshot({ path: `${OUT}/${name}-idle-wide.png` });
  // Course (vue proche) : la main bouge, l'objet doit suivre.
  await close('side');
  await page.evaluate(() => window.gameHooks.input(0, 'right', true));
  await page.waitForTimeout(450);
  await page.screenshot({ path: `${OUT}/${name}-run.png` });
  await page.evaluate(() => window.gameHooks.input(0, 'right', false));
  // Charge : fire maintenu.
  await page.waitForTimeout(300);
  await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
  await page.waitForTimeout(600);
  await page.screenshot({ path: `${OUT}/${name}-charge.png` });
  await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
  await page.waitForTimeout(150);
  await page.screenshot({ path: `${OUT}/${name}-fire.png` });
  await page.waitForTimeout(1400); // rechargement : la main se vide puis l'objet revient
  // Garde (parry maintenu ~blocage).
  await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
  await page.waitForTimeout(300);
  await page.screenshot({ path: `${OUT}/${name}-guard.png` });
  await page.evaluate(() => window.gameHooks.input(0, 'parry', false));
  await page.waitForTimeout(600);
}

console.log(logs.length ? `ERREURS:\n${logs.join('\n')}` : 'aucune erreur console');
await browser.close();
server?.kill();
